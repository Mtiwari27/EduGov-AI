from io import BytesIO
from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}


def load_uploaded_document(filename: str, content: bytes) -> list[dict]:
    """Extract readable text from one uploaded file, preserving page metadata where possible."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix or 'unknown'}")
    if not content:
        raise ValueError("The uploaded file is empty.")

    pages = []
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(content))
        if reader.is_encrypted:
            try:
                if reader.decrypt("") == 0:
                    raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.")
            except Exception as exc:
                raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.") from exc
        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append({"text": text, "source": filename, "page": page_number, "file_type": suffix[1:]})
    elif suffix == ".docx":
        from docx import Document as DocxDocument
        document = DocxDocument(BytesIO(content))
        parts = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                if any(cells):
                    parts.append(" | ".join(cells))
        text = "\n".join(parts).strip()
        if text:
            pages.append({"text": text, "source": filename, "page": None, "file_type": "docx"})
    else:
        try:
            text = content.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            text = content.decode("utf-8", errors="replace").strip()
        if text:
            pages.append({"text": text, "source": filename, "page": None, "file_type": suffix.lstrip(".")})

    if not pages:
        if suffix == ".pdf":
            raise ValueError("No selectable text was found. This may be a scanned PDF; OCR support is not included yet.")
        raise ValueError("No readable text was found in this document.")
    return pages
