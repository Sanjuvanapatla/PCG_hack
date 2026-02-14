import unittest
from utils.chunker import Chunker

class TestChunker(unittest.TestCase):
    def setUp(self):
        self.chunker = Chunker()

    def test_chunking_clauses(self):
        mock_pages = [{
            "page": 1,
            "text": "1.1 Introduction\nThis is clause 1.1 content.\n1.2 Background\nMore content.",
            "method": "text_extraction"
        }]
        
        chunks = self.chunker.chunk_document(mock_pages, "doc_1")
        
        self.assertTrue(len(chunks) >= 4)
        
        # Check standard properties
        self.assertEqual(chunks[0]['clause_number'], '1.1')
        self.assertEqual(chunks[1]['text'], 'This is clause 1.1 content.')
        self.assertEqual(chunks[2]['clause_number'], '1.2')


    def test_chunking_sections(self):
         mock_pages = [{
            "page": 1,
            "text": "SECTION 1\nHeader content",
            "method": "text_extraction"
        }]
         chunks = self.chunker.chunk_document(mock_pages, "doc_1")
         # Second chunk should inherit section from the first line
         self.assertEqual(chunks[1]['section'], 'SECTION 1')

if __name__ == '__main__':
    unittest.main()
