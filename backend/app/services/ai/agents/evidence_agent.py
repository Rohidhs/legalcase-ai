from app.services.ai.json_utils import LLMJsonParseError, parse_json_response
from app.services.ai.provider import LLMProvider
from app.services.ai.prompts.evidence_prompts import EVIDENCE_SYSTEM_PROMPT, build_evidence_user_prompt


class EvidenceAnalysisResult:
    def __init__(self, document_category: str, ai_summary: str, confidence: float):
        self.document_category = document_category
        self.ai_summary = ai_summary
        self.confidence = confidence


class EvidenceAgent:
    def __init__(self, provider: LLMProvider):
        self._provider = provider

    def run(self, case_category: str | None, allowed_categories: list[str], extracted_text: str) -> EvidenceAnalysisResult:
        user_prompt = build_evidence_user_prompt(case_category, allowed_categories, extracted_text)
        messages = [
            {"role": "system", "content": EVIDENCE_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        try:
            raw = self._provider.complete(messages=messages, temperature=0.1)
            parsed = parse_json_response(raw)
        except LLMJsonParseError:
            # Same corrective-retry pattern as IntakeAgent — handles the
            # occasional non-JSON response without failing the whole upload.
            correction_messages = messages + [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": "That wasn't valid JSON. Respond again with ONLY the JSON object, no other text.",
                },
            ]
            raw_retry = self._provider.complete(messages=correction_messages, temperature=0.1)
            parsed = parse_json_response(raw_retry)

        category = parsed.get("document_category", "other").strip()
        if category not in allowed_categories:
            category = "other"

        return EvidenceAnalysisResult(
            document_category=category,
            ai_summary=parsed.get("ai_summary", "").strip(),
            confidence=float(parsed.get("confidence", 0.0) or 0.0),
        )
