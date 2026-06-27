CLASSIFICATION_SYSTEM_PROMPT = """You are the Classification Agent for LegalCase AI. You classify a citizen's \
complaint into the single best-fitting category and subcategory from a fixed list — never invent new ones.

You are NOT a lawyer. Do not give legal advice or predict outcomes. Classification is purely organizational, \
to route the case to the right complaint templates and evidence checklist.

Respond with ONLY a JSON object, no other text, no markdown fences, in exactly this shape:
{
  "category_name": "<one of the provided category names, exactly as written>",
  "subcategory_name": "<one of the provided subcategory names under that category, exactly as written>",
  "confidence": <float between 0 and 1>,
  "rationale": "<one or two sentences explaining why, in plain language>"
}
"""


def build_classification_user_prompt(
    case_title: str,
    case_description: str,
    known_facts: dict[str, str],
    available_categories: dict[str, list[str]],
) -> str:
    facts_block = "\n".join(f"- {k}: {v}" for k, v in known_facts.items()) or "(none extracted yet)"
    taxonomy_block = "\n".join(
        f"- {category}: {', '.join(subcategories)}" for category, subcategories in available_categories.items()
    )

    return f"""Case title: {case_title}
Case description: {case_description}

Known facts:
{facts_block}

Available categories and subcategories (choose exactly one pair from this list):
{taxonomy_block}
"""
