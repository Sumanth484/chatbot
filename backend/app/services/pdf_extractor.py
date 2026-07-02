import fitz  # pymupdf
from io import BytesIO


def extract_text_from_pdf_bytes(data: bytes) -> str:
    """Extract text from PDF bytes using pymupdf (fitz).

    Returns concatenated text from all pages.
    """
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception:
        # fallback: try opening via BytesIO
        bio = BytesIO(data)
        doc = fitz.open(stream=bio.read(), filetype="pdf")

    texts = []
    for page in doc:
        try:
            t = page.get_text("text")
            if t:
                texts.append(t)
        except Exception:
            continue

    try:
        doc.close()
    except Exception:
        pass

    return "\n".join(texts)
