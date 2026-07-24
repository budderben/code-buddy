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

    def test_pdf_extraction(self):
        summarizer = PDFSummarizer()
        # Create temporary valid PDF file
        pdf_bytes = (
            b"%PDF-1.4\n"
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources 4 0 R /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n"
            b"4 0 obj\n<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>\nendobj\n"
            b"5 0 obj\n<< /Length 54 >>\nstream\nBT\n/F1 24 Tf\n100 700 Td\n(Clean PDF Test Content) Tj\nET\nendstream\nendobj\n"
            b"xref\n0 6\n0000000000 65535 f \n"
            b"trailer\n<< /Size 6 /Root 1 0 R >>\n%%EOF\n"
        )
        pdf_path = "tests/temp_test.pdf"
        with open(pdf_path, "wb") as f:
            f.write(pdf_bytes)

        try:
            res = summarizer.extract_pdf_text(pdf_path)
            self.assertTrue(res["success"])
            self.assertIn("Clean PDF Test Content", res["full_text"])
            self.assertNotIn("/FlateDecode", res["full_text"])
            self.assertNotIn("xref", res["full_text"])
        finally:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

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
