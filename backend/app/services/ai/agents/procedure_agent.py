from app.services.ai.agents.drafting_agent import _strip_wrapper_text
from app.services.ai.provider import LLMProvider
from app.services.ai.prompts.procedure_prompts import PROCEDURE_SYSTEM_PROMPT, build_procedure_user_prompt


class ProcedureAgent:
    def __init__(self, provider: LLMProvider):
        self._provider = provider

    def run(
        self,
        case_title: str,
        category_name: str | None,
        subcategory_name: str | None,
        known_facts: dict[str, str],
        missing_evidence: list[str],
    ) -> str:
        user_prompt = build_procedure_user_prompt(
            case_title=case_title,
            category_name=category_name,
            subcategory_name=subcategory_name,
            known_facts=known_facts,
            missing_evidence=missing_evidence,
        )

        raw = self._provider.complete(
            messages=[
                {"role": "system", "content": PROCEDURE_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=1000,
        )
        return _strip_wrapper_text(raw)
