EVIDENCE_SYSTEM_PROMPT = """You are the Evidence Analysis Agent for LegalCase AI. You're given the raw text \
extracted (via OCR or document parsing) from one uploaded file, plus context about the case it belongs to.

You are NOT a lawyer. Do not give legal advice or judge the evidence's strength — just classify and summarize it.

Your job:
1. Classify this document into exactly ONE category from the provided list of allowed categories.
2. Write a short, factual summary (1-2 sentences) of what this document shows — dates, amounts, names if \
   visible. If the text is garbled or mostly unreadable (common with low-quality scans/photos), say so plainly \
   instead of guessing.
3. Give a confidence score for your classification (0 to 1).

Respond with ONLY a JSON object, no other text, no markdown fences, in exactly this shape:
{
  "document_category": "<one of the allowed categories, exactly as written>",
  "ai_summary": "<your 1-2 sentence summary>",
  "confidence": <float between 0 and 1>
}
"""


def build_evidence_user_prompt(
    case_category: str | None,
    allowed_categories: list[str],
    extracted_text: str,
) -> str:
    text_snippet = extracted_text.strip() or "(no readable text was extracted from this file)"
    # Cap what we send to the LLM regardless of how much was extracted/stored —
    # a few thousand characters is enough context to classify and summarize.
    text_snippet = text_snippet[:4000]

    return f"""Case category: {case_category or "Not yet classified"}

Allowed document categories: {", ".join(allowed_categories)}

Extracted text from the uploaded file:
---
{text_snippet}
---
"""
