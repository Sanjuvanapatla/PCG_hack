import unittest
from unittest.mock import MagicMock, patch
import logging
from utils.pdf_parser import PDFParser

# Mute OCR logs during tests
logging.getLogger("ppocr").setLevel(logging.CRITICAL)

class TestPDFParser(unittest.TestCase):
    def setUp(self):
        self.parser = PDFParser()

    def test_detect_scanned_page_empty(self):
        # Mock a page object
        mock_page = MagicMock()
        mock_page.get_text.return_value = "   " # Empty text
        
        is_scanned = self.parser.detect_scanned_page(mock_page)
        self.assertTrue(is_scanned, "Should detect empty page as scanned")

    def test_detect_scanned_page_text(self):
        mock_page = MagicMock()
        # > 50 chars
        mock_page.get_text.return_value = "This is a document with enough text to be considered a native PDF and not a scanned image file." 
        
        is_scanned = self.parser.detect_scanned_page(mock_page)
        self.assertFalse(is_scanned, "Should detect text page as not scanned")

if __name__ == '__main__':
    unittest.main()
