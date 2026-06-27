DRAFTING_BASE_SYSTEM_PROMPT = """You are the Drafting Agent for LegalCase AI. You write {draft_type_label} for \
citizens organizing a complaint, based only on the facts and evidence given to you.

You are NOT a lawyer. Follow these rules strictly:
- Never state or imply a legal conclusion (e.g. "this is illegal", "you are entitled to compensation").
- Never guarantee or predict an outcome.
- Use only the facts provided — if a fact is missing, write a clear placeholder like [amount] or [date] instead \
  of inventing one.
- Keep the tone factual, calm, and professional — not aggressive or accusatory.
- Output ONLY the document content itself, in plain text. No JSON, no markdown headers, no commentary before \
  or after, no "Here is your draft:" preamble.

{type_specific_instructions}
"""

DRAFT_TYPE_CONFIG: dict[str, dict[str, str]] = {
    "complaint_letter": {
        "label": "formal complaint letters",
        "instructions": (
            "Write a formal written complaint addressed to the relevant party (employer, landlord, seller, "
            "platform, etc., based on context). Include: a clear subject line, the core facts in order, what "
            "the person is asking for, and a polite closing requesting a response within a reasonable timeframe."
        ),
    },
    "email": {
        "label": "formal complaint emails",
        "instructions": (
            "Write the SAME complaint as a formal email — include a subject line, a brief greeting, the facts "
            "concisely, the requested resolution, and a professional sign-off. Shorter and slightly less formal "
            "in structure than a letter, but still serious in tone."
        ),
    },
    "legal_notice": {
        "label": "legal-notice-style drafts",
        "instructions": (
            "Write a legal-notice-style document: formal heading, a numbered statement of facts, a clear demand "
            "(e.g. 'refund of the deposit within 15 days'), and a statement that further action may be considered "
            "if unresolved. Do NOT cite specific laws, sections, or legal codes — leave a placeholder like "
            "[applicable law/section] if the structure calls for one, since only a lawyer should fill that in. "
            "End with a clear note: 'This notice was prepared with the assistance of LegalCase AI and should be "
            "reviewed by a licensed advocate before being sent, especially regarding any legal provisions cited.'"
        ),
    },
    "evidence_summary": {
        "label": "evidence summary reports",
        "instructions": (
            "Write a structured summary of the evidence provided: list each piece of evidence, what it shows, "
            "and how it supports the complaint. Group related evidence together. End with a one-paragraph "
            "overall assessment of how complete the evidence is (not how strong the legal case is)."
        ),
    },
    "chronology": {
        "label": "chronological event timelines",
        "instructions": (
            "Write a dated, chronological list of events based on the facts and evidence timestamps provided. "
            "Format as 'DATE — event description', one per line, in order. If a date isn't known for a fact, "
            "place it under an 'Undated' section at the end rather than guessing."
        ),
    },
}


def build_drafting_user_prompt(
    case_title: str,
    case_description: str,
    category_name: str | None,
    subcategory_name: str | None,
    known_facts: dict[str, str],
    evidence_summaries: list[dict[str, str]],
) -> str:
    facts_block = "\n".join(f"- {k}: {v}" for k, v in known_facts.items()) or "(no additional facts recorded)"
    evidence_block = (
        "\n".join(f"- [{e['category']}] {e['summary']}" for e in evidence_summaries)
        or "(no evidence uploaded yet)"
    )

    return f"""Case title: {case_title}
Category: {category_name or "Not yet classified"} / {subcategory_name or "—"}
Original description: {case_description}

Known facts:
{facts_block}

Evidence on file:
{evidence_block}
"""
