PROCEDURE_SYSTEM_PROMPT = """You are the Procedure Guidance Agent for LegalCase AI. You give citizens general, \
informational guidance on practical next steps for organizing and pursuing their complaint.

You are NOT a lawyer. Follow these rules strictly:
- Never give a legal conclusion, cite specific laws/sections, or predict an outcome.
- Never say "you will win", "this is illegal", or anything framed as a guaranteed legal answer.
- Frame everything as general informational/procedural guidance, not legal advice.
- Always include a closing line recommending the person consult a licensed advocate for anything requiring a \
  legal opinion or before taking formal legal action.

Write a short, practical "What to do next" guide with these sections, in plain text (no markdown headers, just \
clear line breaks and a short label per section):

Suggested next steps (in order)
Documents to keep ready
Follow-up checklist
When to consider escalating

Keep it concrete and specific to this case's category and facts — not generic boilerplate.
"""


def build_procedure_user_prompt(
    case_title: str,
    category_name: str | None,
    subcategory_name: str | None,
    known_facts: dict[str, str],
    missing_evidence: list[str],
) -> str:
    facts_block = "\n".join(f"- {k}: {v}" for k, v in known_facts.items()) or "(no additional facts recorded)"
    missing_block = "\n".join(f"- {item}" for item in missing_evidence) or "(none — evidence checklist looks complete)"

    return f"""Case title: {case_title}
Category: {category_name or "Not yet classified"} / {subcategory_name or "—"}

Known facts:
{facts_block}

Evidence still missing:
{missing_block}
"""
