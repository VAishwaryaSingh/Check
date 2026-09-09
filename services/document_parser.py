import io

def _extract_text_pdf(file_bytes):
    import pdfplumber
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text.strip()

def _extract_text_image(file_bytes):
    from PIL import Image
    import pytesseract
    img = Image.open(io.BytesIO(file_bytes))
    return pytesseract.image_to_string(img)

def _extract_text_scanned_pdf(file_bytes):
    from pdf2image import convert_from_bytes
    import pytesseract
    pages = convert_from_bytes(file_bytes, dpi=200)
    return "\n".join(pytesseract.image_to_string(p) for p in pages)

def _extract_text_docx(file_bytes):
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

def _extract_text_csv(file_bytes):
    try:
        return file_bytes.decode("utf-8", errors="replace")
    except Exception:
        return ""

def _extract_text_excel(file_bytes, ext):
    import pandas as pd
    try:
        xf = io.BytesIO(file_bytes)
        sheets = pd.read_excel(xf, sheet_name=None, engine="openpyxl" if ext == "xlsx" else None)
        parts = []
        for sheet_name, df in sheets.items():
            parts.append(f"--- Sheet: {sheet_name} ---")
            parts.append(df.to_string(index=False, max_rows=200))
        return "\n".join(parts)
    except Exception:
        return ""

def extract_text(file_bytes, filename):
    if not file_bytes:
        return ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "pdf"

    if ext == "pdf":
        try:
            text = _extract_text_pdf(file_bytes)
        except Exception:
            text = ""
        if len(text.strip()) < 30:
            try:
                text = _extract_text_scanned_pdf(file_bytes)
            except Exception:
                pass
        return text

    if ext in ("png", "jpg", "jpeg", "tiff", "bmp"):
        try:
            return _extract_text_image(file_bytes)
        except Exception:
            return ""

    if ext == "docx":
        try:
            return _extract_text_docx(file_bytes)
        except Exception:
            return ""

    if ext == "csv":
        return _extract_text_csv(file_bytes)

    if ext in ("xlsx", "xls"):
        return _extract_text_excel(file_bytes, ext)

    return ""
