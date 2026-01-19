"""
PDF Extractor Module
Extracts text and metadata from PDF files
"""
import PyPDF2
from pdf2image import convert_from_path
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract content from PDF files"""
    
    def __init__(self, pdf_path):
        self.pdf_path = Path(pdf_path)
        self.content = None
        self.metadata = None
        self.images = []
        self.is_valid = self._validate_pdf()
    
    def _validate_pdf(self):
        """Validate if PDF file exists and is readable"""
        if not self.pdf_path.exists():
            logger.error(f"PDF file not found: {self.pdf_path}")
            return False
        if not self.pdf_path.suffix.lower() == '.pdf':
            logger.error(f"File is not a PDF: {self.pdf_path}")
            return False
        return True
    
    def extract_text(self):
        """Extract all text from PDF"""
        if not self.is_valid:
            return None
        
        try:
            text_content = []
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                self.metadata = {
                    'total_pages': len(pdf_reader.pages),
                    'title': pdf_reader.metadata.title if pdf_reader.metadata else None,
                    'author': pdf_reader.metadata.author if pdf_reader.metadata else None,
                }
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    text_content.append({
                        'page': page_num + 1,
                        'content': text
                    })
            
            self.content = text_content
            logger.info(f"Successfully extracted text from {len(text_content)} pages")
            return text_content
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    def extract_images(self, output_dir='extracted_images'):
        """Extract images from PDF"""
        if not self.is_valid:
            return []
        
        try:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
            
            images = convert_from_path(str(self.pdf_path))
            image_paths = []
            
            for i, image in enumerate(images):
                image_path = output_path / f"page_{i+1}.png"
                image.save(str(image_path), 'PNG')
                image_paths.append(str(image_path))
            
            self.images = image_paths
            logger.info(f"Successfully extracted {len(image_paths)} images")
            return image_paths
        except Exception as e:
            logger.error(f"Error extracting images from PDF: {str(e)}")
            return []
    
    def get_page_text(self, page_num):
        """Get text from specific page"""
        if not self.content:
            self.extract_text()
        
        for page_data in self.content:
            if page_data['page'] == page_num:
                return page_data['content']
        return None
    
    def get_all_text(self):
        """Get all extracted text as single string"""
        if not self.content:
            self.extract_text()
        
        return '\n\n'.join([page['content'] for page in self.content])
    
    def detect_document_type(self):
        """Detect if PDF is question bank or notes"""
        text = self.get_all_text()
        if not text:
            return 'unknown'
        
        # Keywords for question bank detection
        question_keywords = ['Q.', 'Q)', 'Question', 'MCQ', 'answer:', 'choose', 'marks']
        notes_keywords = ['Chapter', 'Introduction', 'Definition', 'Concept', 'Theory']
        
        question_count = sum(1 for keyword in question_keywords if keyword.lower() in text.lower())
        notes_count = sum(1 for keyword in notes_keywords if keyword.lower() in text.lower())
        
        if question_count > notes_count:
            return 'question_bank'
        elif notes_count > question_count:
            return 'notes'
        else:
            return 'mixed'
