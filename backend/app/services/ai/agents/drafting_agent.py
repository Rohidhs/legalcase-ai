from app.services.ai.provider import LLMProvider
from app.services.ai.prompts.drafting_prompts import (
    DRAFT_TYPE_CONFIG,
    DRAFTING_BASE_SYSTEM_PROMPT,
    build_drafting_user_prompt,
)


class UnknownDraftTypeError(ValueError):
    pass


class DraftingAgent:
    def __init__(self, provider: LLMProvider):
        self._provider = provider

    def run(
        self,
        draft_type: str,
        case_title: str,
        case_description: str,
        category_name: str | None,
        subcategory_name: str | None,
        known_facts: dict[str, str],
        evidence_summaries: list[dict[str, str]],
    ) -> str:
        if draft_type not in DRAFT_TYPE_CONFIG:
            raise UnknownDraftTypeError(f"Unknown draft_type: {draft_type!r}")

        config = DRAFT_TYPE_CONFIG[draft_type]
        system_prompt = DRAFTING_BASE_SYSTEM_PROMPT.format(
            draft_type_label=config["label"], type_specific_instructions=config["instructions"]
        )
        user_prompt = build_drafting_user_prompt(
            case_title=case_title,
            case_description=case_description,
            category_name=category_name,
            subcategory_name=subcategory_name,
            known_facts=known_facts,
            evidence_summaries=evidence_summaries,
        )

        raw = self._provider.complete(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=1500,
        )
        return _strip_wrapper_text(raw)


def _strip_wrapper_text(text: str) -> str:
    """Drafts are meant to be plain text, but models occasionally wrap output
    in a markdown code fence anyway despite instructions — strip it if present."""
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.split("\n")
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        stripped = "\n".join(lines).strip()
    return stripped
