class ExtractionError(Exception):
    pass


def extract_text_from_pdf(file_obj, max_pages=20):
    """Return raw text from a PDF file-like object using pdfplumber."""
    import pdfplumber
    try:
        file_obj.seek(0)
        with pdfplumber.open(file_obj) as pdf:
            pages = [(p.extract_text() or "") for p in pdf.pages[:max_pages]]
    except Exception as exc:  # corrupted / encrypted PDFs
        raise ExtractionError("Could not read this PDF. It may be corrupted or password-protected.") from exc
    text = "\n".join(pages).strip()
    if len(text) < 50:
        raise ExtractionError("No readable text found. Scanned/image-only PDFs are not supported yet.")
    return text
