"""
Unit tests for AI modules: OCR, PDF Summarization, Document Search, Image Captioning, Motivation.
"""
import unittest
import os
from ai.ocr.ocr_engine import OCREngine
from ai.pdf_summary.pdf_summarizer import PDFSummarizer
from ai.document_search.doc_search_engine import DocumentSearchEngine
from ai.image_caption.image_captioner import ImageCaptioner
from ai.motivation.motivation_manager import MotivationManager

class TestAIModules(unittest.TestCase):
    def test_ocr_engine(self):
        engine = OCREngine()
        dummy_file = "tests/test_ocr.txt"
        with open(dummy_file, "w") as f:
            f.write("OCR Test Content")
        res = engine.export_results("OCR Test Content", dummy_file, "txt")
        self.assertTrue(res)
        if os.path.exists(dummy_file):
            os.remove(dummy_file)

    def test_pdf_summarizer(self):
        summarizer = PDFSummarizer()
        summary = summarizer.generate_summary("This is a sample PDF text content for test.", summary_style="Executive Summary")
        self.assertIn("summary", summary)

    def test_document_search(self):
        engine = DocumentSearchEngine()
        res = engine.search("test")
        self.assertIsInstance(res, list)

    def test_image_captioner(self):
        captioner = ImageCaptioner()
        # Test missing image handling
        res = captioner.analyze_image("nonexistent.png")
        self.assertFalse(res["success"])

    def test_motivation_manager(self):
        manager = MotivationManager()
        msg = manager.get_daily_message("coding")
        self.assertIn("quote", msg)

if __name__ == "__main__":
    unittest.main()
