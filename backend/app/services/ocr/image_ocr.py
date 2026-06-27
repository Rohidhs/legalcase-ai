import io

import pytesseract
from PIL import Image, ImageOps


def extract_text_from_image(content: bytes) -> str:
    image = Image.open(io.BytesIO(content))

    # Grayscale + autocontrast is a cheap, dependency-free preprocessing step
    # that measurably helps Tesseract on phone screenshots (the most common
    # real-world input here) without needing OpenCV.
    image = ImageOps.exif_transpose(image)  # respect phone camera orientation
    image = image.convert("L")
    image = ImageOps.autocontrast(image)

    return pytesseract.image_to_string(image).strip()
