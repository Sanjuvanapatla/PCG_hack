import fitz  # PyMuPDF
from .ocr_engine import ocr_engine
import logging

logger = logging.getLogger(__name__)


class PDFParser:
    def __init__(self):
        pass

    def detect_scanned_page(self, page):
        """
        Check if a page is likely scanned based on text coverage.
        """
        text = page.get_text()
        if not text.strip():
            return True
        return len(text) < 50

    def _extract_text_blocks_with_bboxes(self, page):
        """
        Extract text blocks with bounding boxes from a PyMuPDF page.
        Returns list of {"text": str, "bbox": [x0, y0, x1, y1]}
        """
        blocks = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)["blocks"]
        text_blocks = []
        for block in blocks:
            if block["type"] == 0:  # Text block
                block_text = ""
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        block_text += span["text"]
                    block_text += "\n"
                block_text = block_text.strip()
                if block_text:
                    text_blocks.append({
                        "text": block_text,
                        "bbox": list(block["bbox"])
                    })
        return text_blocks

    def extract_text(self, file_bytes: bytes):
        """
        Extract text from PDF bytes using PyMuPDF + Gemini Vision OCR fallback.

        Returns a list of dicts:
        {
            'page': int,
            'text': str,
            'method': str,
            'blocks': [{"text": str, "bbox": [x0,y0,x1,y1]}],
            'gemini_layout': {...} or None
        }
        """
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        extracted_pages = []

        for page_num, page in enumerate(doc):
            logger.info(f"Processing page {page_num + 1}")

            text = page.get_text()
            method = "text_extraction"
            blocks = self._extract_text_blocks_with_bboxes(page)
            gemini_layout = None

            if self.detect_scanned_page(page):
                logger.info(f"Page {page_num + 1} seems scanned. Using Gemini Vision OCR.")

                # Render page to PNG bytes for Gemini
                pix = page.get_pixmap(dpi=200)
                img_bytes = pix.tobytes("png")

                ocr_result = ocr_engine.perform_ocr(img_bytes, mime_type="image/png")
                ocr_text = ocr_result.get("text", "")
                gemini_layout = ocr_result.get("layout", None)

                if ocr_text.strip():
                    text = ocr_text
                    method = "gemini_ocr"
                    # For scanned pages, create synthetic blocks from OCR text
                    page_rect = page.rect
                    blocks = [{
                        "text": ocr_text,
                        "bbox": [page_rect.x0, page_rect.y0, page_rect.x1, page_rect.y1]
                    }]
            else:
                # For digital pages with enough text, still run Gemini for layout understanding
                # on pages that have complex structure (tables, signatures, etc.)
                # Only do this if the page has significant content
                if len(text) > 200:
                    try:
                        pix = page.get_pixmap(dpi=150)
                        img_bytes = pix.tobytes("png")
                        ocr_result = ocr_engine.perform_ocr(img_bytes, mime_type="image/png")
                        gemini_layout = ocr_result.get("layout", None)
                    except Exception as e:
                        logger.warning(f"Gemini layout analysis failed for page {page_num + 1}: {e}")

            extracted_pages.append({
                "page": page_num + 1,
                "text": text,
                "method": method,
                "blocks": blocks,
                "gemini_layout": gemini_layout
            })

        return extracted_pages


pdf_parser = PDFParser()
