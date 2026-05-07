from __future__ import annotations

from pathlib import Path

from app.core.logging import logger


def parse_file(path: Path, mime: str = "") -> str:
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            return _parse_pdf(path)
        if suffix in {".docx", ".doc"}:
            return _parse_docx(path)
        if suffix in {".xlsx", ".xls"}:
            return _parse_xlsx(path)
        if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
            return _ocr_image(path)
        if suffix in {".txt", ".md"}:
            return path.read_text(encoding="utf-8", errors="ignore")
        if "pdf" in mime:
            return _parse_pdf(path)
        return path.read_bytes().decode("utf-8", errors="ignore")
    except Exception as e:
        logger.warning("parse_file failed for {}: {}", path, e)
        return ""


def _parse_pdf(path: Path) -> str:
    import fitz  # PyMuPDF

    out: list[str] = []
    with fitz.open(path) as doc:
        for pg in doc:
            txt = pg.get_text("text") or ""
            if not txt.strip():
                # OCR fallback for scanned pages
                pix = pg.get_pixmap(dpi=200)
                from io import BytesIO

                from PIL import Image

                img = Image.open(BytesIO(pix.tobytes("png")))
                txt = _ocr_pil(img)
            out.append(txt)
    return "\n\n".join(out).strip()


def _parse_docx(path: Path) -> str:
    from docx import Document

    d = Document(path)
    parts: list[str] = []
    for p in d.paragraphs:
        if p.text.strip():
            parts.append(p.text)
    for t in d.tables:
        for row in t.rows:
            cells = [c.text.strip() for c in row.cells]
            parts.append(" | ".join(cells))
    return "\n".join(parts)


def _parse_xlsx(path: Path) -> str:
    from openpyxl import load_workbook

    wb = load_workbook(path, data_only=True, read_only=True)
    parts: list[str] = []
    for sheet in wb.sheetnames:
        ws = wb[sheet]
        parts.append(f"# Sheet: {sheet}")
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            if any(cells):
                parts.append("\t".join(cells))
    return "\n".join(parts)


def _ocr_image(path: Path) -> str:
    from PIL import Image

    img = Image.open(path)
    return _ocr_pil(img)


def _ocr_pil(img) -> str:
    try:
        import pytesseract

        return pytesseract.image_to_string(img, lang="eng")
    except Exception as e:
        logger.debug("OCR unavailable: {}", e)
        return ""
