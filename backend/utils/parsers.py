"""Resume parser for PDF and DOCX files."""
try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader
import docx
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parse resume from PDF or DOCX format."""
    
    @staticmethod
    def extract_text_from_pdf(file_path: Path) -> str:
        """Extract text from PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            logger.info(f"✅ Extracted {len(text)} chars from PDF")
            return text.strip()
        except Exception as e:
            logger.error(f"❌ PDF extraction failed: {e}")
            raise
    
    @staticmethod
    def extract_text_from_docx(file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            logger.info(f"✅ Extracted {len(text)} chars from DOCX")
            return text.strip()
        except Exception as e:
            logger.error(f"❌ DOCX extraction failed: {e}")
            raise
    
    @classmethod
    def parse_resume(cls, file_path: str) -> str:
        """
        Parse resume from file path.
        
        Args:
            file_path: Path to resume (PDF or DOCX)
            
        Returns:
            Extracted text content
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        
        suffix = path.suffix.lower()
        
        if suffix == '.pdf':
            return cls.extract_text_from_pdf(path)
        elif suffix in ['.docx', '.doc']:
            return cls.extract_text_from_docx(path)
        elif suffix == '.txt':
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file format: {suffix}. Use PDF, DOCX, or TXT.")


# Convenience function
def parse_resume(file_path: str) -> str:
    """Parse resume file and return text."""
    return ResumeParser.parse_resume(file_path)
