from app.core.logging import get_logger
from app.services.ocr.docx_parser import extract_text_from_docx
from app.services.ocr.image_ocr import extract_text_from_image
from app.services.ocr.pdf_parser import extract_text_from_pdf

logger = get_logger(__name__)

# Cap how much extracted text we keep — long documents (50+ page agreements)
# would otherwise blow up LLM context and cost for the Evidence Analysis Agent.
# This is plenty for classification/summary purposes; the full text is still
# stored, just truncated at the point of use, not at extraction.
MAX_EXTRACTED_TEXT_CHARS = 20_000


def extract_text(extension: str, content: bytes) -> str:
    try:
        if extension == "pdf":
            text = extract_text_from_pdf(content)
        elif extension == "docx":
            text = extract_text_from_docx(content)
        elif extension in ("jpg", "jpeg", "png"):
            text = extract_text_from_image(content)
        else:
            return ""
    except Exception as exc:
        # A parsing failure shouldn't block the upload — the document is still
        # saved and can be analyzed manually; just log it and return empty text.
        logger.error("Text extraction failed for .%s file: %s", extension, exc)
        return ""

    return text[:MAX_EXTRACTED_TEXT_CHARS]
