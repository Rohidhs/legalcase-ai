import io

from docx import Document as DocxDocument


def extract_text_from_docx(content: bytes) -> str:
    doc = DocxDocument(io.BytesIO(content))

    parts: list[str] = [p.text for p in doc.paragraphs if p.text.strip()]

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)

    return "\n".join(parts).strip()
