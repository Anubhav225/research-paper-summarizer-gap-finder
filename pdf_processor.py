"""
pdf_processor.py  –  PDF text extraction using pdfplumber + PyPDF2 fallback.
"""
import io, re, logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import pdfplumber
    PDFPLUMBER_OK = True
except ImportError:
    PDFPLUMBER_OK = False

try:
    import PyPDF2
    PYPDF2_OK = True
except ImportError:
    PYPDF2_OK = False


def extract_text_from_pdf(file_bytes: bytes, filename: str = "doc.pdf") -> dict:
    result = {"text": "", "pages": 0, "method": "none", "error": None, "filename": filename}

    if PDFPLUMBER_OK:
        try:
            parts = []
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                pages = len(pdf.pages)
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        parts.append(t)
                    for tbl in (page.extract_tables() or []):
                        for row in tbl:
                            if row:
                                parts.append(" | ".join(str(c) if c else "" for c in row))
            text = "\n".join(parts)
            if text.strip():
                result.update({"text": _clean(text), "pages": pages, "method": "pdfplumber"})
                return result
        except Exception as e:
            logger.warning(f"pdfplumber failed for {filename}: {e}")

    if PYPDF2_OK:
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            pages = len(reader.pages)
            text = "\n".join(p.extract_text() or "" for p in reader.pages)
            if text.strip():
                result.update({"text": _clean(text), "pages": pages, "method": "PyPDF2"})
                return result
        except Exception as e:
            logger.warning(f"PyPDF2 failed for {filename}: {e}")

    result["error"] = "Could not extract text. The PDF may be scanned/image-based."
    return result


def _clean(text: str) -> str:
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)
    return text.strip()


def truncate_text_for_api(text: str, max_chars: int = 10000) -> str:
    if len(text) <= max_chars:
        return text
    front = int(max_chars * 0.65)
    back  = int(max_chars * 0.30)
    return text[:front] + "\n\n[...TRUNCATED...]\n\n" + text[-back:]


def get_word_count(text: str) -> int:
    return len(text.split()) if text else 0
