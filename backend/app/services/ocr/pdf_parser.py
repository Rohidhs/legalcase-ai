import io

import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image

# If a PDF's extractable text is this thin relative to its page count, treat
# it as a scanned/image-based PDF and fall back to rendering pages + OCR.
_MIN_CHARS_PER_PAGE_BEFORE_OCR_FALLBACK = 20


def extract_text_from_pdf(content: bytes) -> str:
    text_parts: list[str] = []

    with pdfplumber.open(io.BytesIO(content)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")

    direct_text = "\n".join(text_parts).strip()

    if page_count == 0 or len(direct_text) >= _MIN_CHARS_PER_PAGE_BEFORE_OCR_FALLBACK * page_count:
        return direct_text

    # Likely a scanned PDF with little or no embedded text — render each page
    # to an image and OCR it instead.
    ocr_parts: list[str] = []
    doc = fitz.open(stream=content, filetype="pdf")
    try:
        for page in doc:
            pixmap = page.get_pixmap(dpi=200)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            ocr_parts.append(pytesseract.image_to_string(image))
    finally:
        doc.close()

    ocr_text = "\n".join(ocr_parts).strip()
    # Prefer whichever extraction actually produced more content.
    return ocr_text if len(ocr_text) > len(direct_text) else direct_text
