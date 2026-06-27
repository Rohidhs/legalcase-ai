from app.services.ai.json_utils import parse_json_response
from app.services.ai.provider import LLMProvider
from app.services.ai.prompts.classification_prompts import (
    CLASSIFICATION_SYSTEM_PROMPT,
    build_classification_user_prompt,
)


class ClassificationResult:
    def __init__(self, category_name: str, subcategory_name: str, confidence: float, rationale: str):
        self.category_name = category_name
        self.subcategory_name = subcategory_name
        self.confidence = confidence
        self.rationale = rationale


class ClassificationAgent:
    """
    Classifies a case against the fixed category/subcategory taxonomy seeded
    in the database (see app/db/seed_data.py). The taxonomy is small and fixed
    enough that passing it directly in the prompt is more reliable than a RAG
    retrieval step — RAG is reserved for the larger, free-text knowledge base
    used by the Drafting and Procedure Guidance agents in Phase 4.
    """

    def __init__(self, provider: LLMProvider):
        self._provider = provider

    def run(
        self,
        case_title: str,
        case_description: str,
        known_facts: dict[str, str],
        available_categories: dict[str, list[str]],
    ) -> ClassificationResult:
        user_prompt = build_classification_user_prompt(
            case_title=case_title,
            case_description=case_description,
            known_facts=known_facts,
            available_categories=available_categories,
        )

        raw = self._provider.complete(
            messages=[
                {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
        )

        parsed = parse_json_response(raw)
        return ClassificationResult(
            category_name=parsed.get("category_name", "").strip(),
            subcategory_name=parsed.get("subcategory_name", "").strip(),
            confidence=float(parsed.get("confidence", 0.0) or 0.0),
            rationale=parsed.get("rationale", "").strip(),
        )
