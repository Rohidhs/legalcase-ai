from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.case_fact import CaseFact
from app.models.category import Category, Subcategory
from app.models.complaint_draft import ComplaintDraft
from app.models.document import Document
from app.models.document_analysis import DocumentAnalysis
from app.services.agent_log_service import log_agent_call
from app.services.ai.agents.classification_agent import ClassificationAgent
from app.services.ai.agents.drafting_agent import DraftingAgent
from app.services.ai.agents.evidence_agent import EvidenceAgent
from app.services.ai.agents.intake_agent import IntakeAgent
from app.services.ai.agents.procedure_agent import ProcedureAgent
from app.services.ai.provider import get_llm_provider
from app.services.evidence_checklist import all_known_document_categories, allowed_categories_for, compute_missing
from app.utils.exceptions import ConflictError


def _get_known_facts(db: Session, case_id) -> dict[str, str]:
    facts = db.scalars(select(CaseFact).where(CaseFact.case_id == case_id)).all()
    return {f.fact_key: f.fact_value for f in facts}


def _upsert_facts(db: Session, case_id, new_facts: dict[str, str]) -> None:
    if not new_facts:
        return
    existing = {f.fact_key: f for f in db.scalars(select(CaseFact).where(CaseFact.case_id == case_id)).all()}
    for key, value in new_facts.items():
        if not value:
            continue
        if key in existing:
            existing[key].fact_value = str(value)
        else:
            db.add(CaseFact(case_id=case_id, fact_key=key, fact_value=str(value), source="ai_extracted"))
    db.commit()


class CaseOrchestrator:
    """
    Thin coordination layer between API routes and the individual agents.
    Routes never call agents directly — they go through here so that fact
    persistence and agent_logs entries happen consistently regardless of
    which endpoint triggered the agent.
    """

    def __init__(self, db: Session):
        self.db = db
        self._provider = get_llm_provider()

    def run_intake_turn(self, case: Case, conversation_history: list[dict[str, str]], latest_message: str) -> dict:
        known_facts = _get_known_facts(self.db, case.id)
        agent = IntakeAgent(self._provider)

        input_payload = {
            "case_id": str(case.id),
            "known_facts": known_facts,
            "conversation_history": conversation_history,
            "latest_message": latest_message,
        }
        try:
            result = agent.run(
                case_title=case.title,
                case_description=case.description,
                known_facts=known_facts,
                conversation_history=conversation_history,
                latest_message=latest_message,
            )
        except Exception as exc:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="IntakeAgent",
                input_payload=input_payload,
                output_payload=None,
                status="error",
                error_message=str(exc),
            )
            raise

        _upsert_facts(self.db, case.id, result.extracted_facts)

        output_payload = {
            "extracted_facts": result.extracted_facts,
            "reply": result.reply,
            "is_complete": result.is_complete,
        }
        log_agent_call(
            self.db, case_id=case.id, agent_name="IntakeAgent", input_payload=input_payload, output_payload=output_payload
        )

        if result.is_complete and case.status == "intake":
            case.status = "classified"  # tentatively advance; classify endpoint confirms category
            self.db.commit()

        return output_payload

    def run_classification(self, case: Case) -> Case:
        known_facts = _get_known_facts(self.db, case.id)

        categories = self.db.scalars(select(Category)).all()
        taxonomy = {c.name: [s.name for s in c.subcategories] for c in categories}

        agent = ClassificationAgent(self._provider)
        input_payload = {
            "case_id": str(case.id),
            "known_facts": known_facts,
            "taxonomy": taxonomy,
        }
        try:
            result = agent.run(
                case_title=case.title,
                case_description=case.description,
                known_facts=known_facts,
                available_categories=taxonomy,
            )
        except Exception as exc:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="ClassificationAgent",
                input_payload=input_payload,
                output_payload=None,
                status="error",
                error_message=str(exc),
            )
            raise

        category = self.db.scalar(select(Category).where(Category.name == result.category_name))
        subcategory = None
        if category:
            subcategory = self.db.scalar(
                select(Subcategory).where(
                    Subcategory.category_id == category.id, Subcategory.name == result.subcategory_name
                )
            )

        if not category or not subcategory:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="ClassificationAgent",
                input_payload=input_payload,
                output_payload={"raw_result": vars(result)},
                status="error",
                error_message=(
                    f"Model returned category={result.category_name!r}, "
                    f"subcategory={result.subcategory_name!r}, which don't match the seeded taxonomy."
                ),
            )
            raise ConflictError(
                detail="Couldn't confidently classify this case against known categories. Try adding more details first."
            )

        case.category_id = category.id
        case.subcategory_id = subcategory.id
        case.classification_confidence = result.confidence
        case.classification_rationale = result.rationale
        case.status = "classified"
        self.db.commit()
        self.db.refresh(case)

        log_agent_call(
            self.db,
            case_id=case.id,
            agent_name="ClassificationAgent",
            input_payload=input_payload,
            output_payload={
                "category": category.name,
                "subcategory": subcategory.name,
                "confidence": result.confidence,
                "rationale": result.rationale,
            },
        )

        self._reanalyze_existing_evidence(case)
        return case

    def _reanalyze_existing_evidence(self, case: Case) -> None:
        """
        Documents uploaded before the case was classified were analyzed
        without knowing the case's category, so the Evidence Analysis Agent
        had to choose from every category's checklist keys combined — which
        can produce a generic match (e.g. "communication_record") instead of
        the category-specific one (e.g. "scam_message_screenshot") that the
        checklist actually checks against. Re-running analysis now, with the
        category known, fixes this without needing to re-upload anything —
        the original extracted text is already stored, so this doesn't
        re-run OCR, just the classification step.
        """
        existing_documents = self.db.scalars(
            select(Document).where(Document.case_id == case.id)
        ).all()

        for document in existing_documents:
            if document.analysis is None or not document.analysis.extracted_text:
                continue
            try:
                self.run_evidence_analysis(case, document, document.analysis.extracted_text, _is_reanalysis=True)
            except Exception:
                # Best-effort — a single document's re-analysis failing shouldn't
                # block classification from having already succeeded.
                continue

    def run_evidence_analysis(
        self, case: Case, document: Document, extracted_text: str, _is_reanalysis: bool = False
    ) -> DocumentAnalysis:
        case_category_name = case.category.name if case.category else None
        allowed_categories = allowed_categories_for(case_category_name)

        agent = EvidenceAgent(self._provider)
        input_payload = {
            "document_id": str(document.id),
            "case_category": case_category_name,
            "extracted_text_length": len(extracted_text),
            "is_reanalysis": _is_reanalysis,
        }
        try:
            result = agent.run(
                case_category=case_category_name,
                allowed_categories=allowed_categories,
                extracted_text=extracted_text,
            )
        except Exception as exc:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="EvidenceAgent",
                input_payload=input_payload,
                output_payload=None,
                status="error",
                error_message=str(exc),
            )
            raise

        if _is_reanalysis and document.analysis is not None:
            analysis = document.analysis
            analysis.document_category = result.document_category
            analysis.ai_summary = result.ai_summary
            analysis.confidence = result.confidence
        else:
            analysis = DocumentAnalysis(
                document_id=document.id,
                extracted_text=extracted_text,
                document_category=result.document_category,
                ai_summary=result.ai_summary,
                confidence=result.confidence,
            )
            self.db.add(analysis)

        self.db.commit()
        self.db.refresh(analysis)

        log_agent_call(
            self.db,
            case_id=case.id,
            agent_name="EvidenceAgent",
            input_payload=input_payload,
            output_payload={
                "document_category": result.document_category,
                "ai_summary": result.ai_summary,
                "confidence": result.confidence,
            },
        )
        return analysis

    def run_drafting(self, case: Case, draft_type: str) -> ComplaintDraft:
        known_facts = _get_known_facts(self.db, case.id)
        evidence_summaries = self._get_evidence_summaries(case.id)

        agent = DraftingAgent(self._provider)
        input_payload = {
            "case_id": str(case.id),
            "draft_type": draft_type,
            "known_facts": known_facts,
            "evidence_count": len(evidence_summaries),
        }
        try:
            content = agent.run(
                draft_type=draft_type,
                case_title=case.title,
                case_description=case.description,
                category_name=case.category.name if case.category else None,
                subcategory_name=case.subcategory.name if case.subcategory else None,
                known_facts=known_facts,
                evidence_summaries=evidence_summaries,
            )
        except Exception as exc:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="DraftingAgent",
                input_payload=input_payload,
                output_payload=None,
                status="error",
                error_message=str(exc),
            )
            raise

        existing_count = self.db.scalar(
            select(func.count(ComplaintDraft.id)).where(
                ComplaintDraft.case_id == case.id, ComplaintDraft.draft_type == draft_type
            )
        ) or 0

        draft = ComplaintDraft(
            case_id=case.id,
            draft_type=draft_type,
            content=content,
            version=existing_count + 1,
            is_user_edited=False,
        )
        self.db.add(draft)
        self.db.commit()
        self.db.refresh(draft)

        log_agent_call(
            self.db,
            case_id=case.id,
            agent_name="DraftingAgent",
            input_payload=input_payload,
            output_payload={"draft_id": str(draft.id), "content_length": len(content)},
        )
        return draft

    def run_procedure_guidance(self, case: Case) -> ComplaintDraft:
        known_facts = _get_known_facts(self.db, case.id)
        category_name = case.category.name if case.category else None

        found_categories = self._get_found_evidence_categories(case.id)
        missing_items = compute_missing(category_name, found_categories)
        missing_labels = [item["label"] for item in missing_items]

        agent = ProcedureAgent(self._provider)
        input_payload = {"case_id": str(case.id), "known_facts": known_facts, "missing_evidence": missing_labels}
        try:
            content = agent.run(
                case_title=case.title,
                category_name=category_name,
                subcategory_name=case.subcategory.name if case.subcategory else None,
                known_facts=known_facts,
                missing_evidence=missing_labels,
            )
        except Exception as exc:
            log_agent_call(
                self.db,
                case_id=case.id,
                agent_name="ProcedureAgent",
                input_payload=input_payload,
                output_payload=None,
                status="error",
                error_message=str(exc),
            )
            raise

        existing_count = self.db.scalar(
            select(func.count(ComplaintDraft.id)).where(
                ComplaintDraft.case_id == case.id, ComplaintDraft.draft_type == "procedure_guidance"
            )
        ) or 0

        draft = ComplaintDraft(
            case_id=case.id,
            draft_type="procedure_guidance",
            content=content,
            version=existing_count + 1,
            is_user_edited=False,
        )
        self.db.add(draft)
        self.db.commit()
        self.db.refresh(draft)

        log_agent_call(
            self.db,
            case_id=case.id,
            agent_name="ProcedureAgent",
            input_payload=input_payload,
            output_payload={"draft_id": str(draft.id), "content_length": len(content)},
        )
        return draft

    def _get_evidence_summaries(self, case_id) -> list[dict[str, str]]:
        documents = self.db.scalars(select(Document).where(Document.case_id == case_id)).all()
        return [
            {"category": doc.analysis.document_category or "other", "summary": doc.analysis.ai_summary}
            for doc in documents
            if doc.analysis and doc.analysis.ai_summary
        ]

    def _get_found_evidence_categories(self, case_id) -> set[str]:
        documents = self.db.scalars(select(Document).where(Document.case_id == case_id)).all()
        return {
            doc.analysis.document_category
            for doc in documents
            if doc.analysis and doc.analysis.document_category and doc.analysis.document_category != "other"
        }
