"""
OCR / text-extraction layer.

Strategy:
- .txt          -> read directly
- .pdf          -> try native text extraction (pdfplumber). If a page has
                   little/no extractable text (i.e. it's a scanned image),
                   rasterize that page with PyMuPDF and run Tesseract on it.
- .jpg/.png/... -> run Tesseract directly via pytesseract.

This keeps native/digital PDFs fast and accurate, while still supporting
scanned/photographed reports without a separate code path.
"""
import io
import logging

import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)

MIN_CHARS_TO_SKIP_OCR = 20  # if a PDF page yields fewer chars than this, treat it as scanned


def extract_text(file_path: str, extension: str) -> str:
    extension = extension.lower()
    if extension == ".txt":
        return _extract_txt(file_path)
    if extension == ".pdf":
        return _extract_pdf(file_path)
    if extension in (".jpg", ".jpeg", ".png"):
        return _extract_image(file_path)
    raise ValueError(f"Unsupported file type: {extension}")


def _extract_txt(file_path: str) -> str:
    with open(file_path, "r", errors="ignore") as f:
        return f.read()


def _extract_image(file_path: str) -> str:
    image = Image.open(file_path)
    return pytesseract.image_to_string(image)


def _extract_pdf(file_path: str) -> str:
    text_chunks = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_number, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                if len(page_text.strip()) >= MIN_CHARS_TO_SKIP_OCR:
                    text_chunks.append(page_text)
                else:
                    # Likely a scanned/image-only page -> OCR it.
                    ocr_text = _ocr_pdf_page(file_path, page_number)
                    text_chunks.append(ocr_text)
    except Exception:
        logger.exception("pdfplumber failed, falling back to full-document OCR")
        return _ocr_entire_pdf(file_path)

    return "\n".join(text_chunks)


def _ocr_pdf_page(file_path: str, page_number: int) -> str:
    doc = fitz.open(file_path)
    page = doc.load_page(page_number)
    pix = page.get_pixmap(dpi=300)
    image = Image.open(io.BytesIO(pix.tobytes("png")))
    doc.close()
    return pytesseract.image_to_string(image)


def _ocr_entire_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    chunks = []
    for page in doc:
        pix = page.get_pixmap(dpi=300)
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        chunks.append(pytesseract.image_to_string(image))
    doc.close()
    return "\n".join(chunks)
