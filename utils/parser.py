import pdfplumber
import docx
import io
import os

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts all text pages from PDF bytes using pdfplumber."""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            text_pages = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_pages.append(text)
            return "\n\n".join(text_pages).strip()
    except Exception as e:
        raise RuntimeError(f"Error extracting text from PDF: {str(e)}")

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts all text paragraphs from DOCX bytes using python-docx."""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [para.text for para in doc.paragraphs]
        return "\n".join(paragraphs).strip()
    except Exception as e:
        raise RuntimeError(f"Error extracting text from DOCX: {str(e)}")

def parse_uploaded_file(file_name: str, file_bytes: bytes) -> str:
    """Determines extension and extracts raw text."""
    ext = os.path.splitext(file_name.lower())[1]
    if ext == '.pdf':
        return extract_text_from_pdf(file_bytes)
    elif ext in ('.docx', '.doc'):
        return extract_text_from_docx(file_bytes)
    elif ext in ('.txt', '.md', '.markdown'):
        return file_bytes.decode('utf-8', errors='ignore')
    else:
        raise ValueError(f"Unsupported document format: {ext}")
