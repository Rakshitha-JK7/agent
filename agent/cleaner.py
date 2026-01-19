"""
Text Cleaner Module
Cleans and normalizes extracted text
"""
import re
import logging
from typing import List

logger = logging.getLogger(__name__)


class TextCleaner:
    """Clean and normalize text data"""
    
    def __init__(self):
        self.original_text = None
        self.cleaned_text = None
    
    def clean(self, text: str) -> str:
        """Apply all cleaning operations"""
        self.original_text = text
        
        # Apply cleaning steps
        text = self._remove_extra_whitespace(text)
        text = self._remove_special_characters(text)
        text = self._fix_encoding_issues(text)
        text = self._normalize_newlines(text)
        text = self._remove_page_numbers(text)
        text = self._clean_headers_footers(text)
        
        self.cleaned_text = text
        logger.info("Text cleaning completed")
        return text
    
    def _remove_extra_whitespace(self, text: str) -> str:
        """Remove extra spaces and tabs"""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Replace tabs with spaces
        text = re.sub(r'\t+', ' ', text)
        return text.strip()
    
    def _remove_special_characters(self, text: str) -> str:
        """Remove unwanted special characters while keeping necessary ones"""
        # Keep alphanumeric, basic punctuation, and line breaks
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        # Remove multiple dots
        text = re.sub(r'\.{2,}', '.', text)
        return text
    
    def _fix_encoding_issues(self, text: str) -> str:
        """Fix common encoding issues"""
        # Replace common problematic characters
        replacements = {
            '\u2018': "'",  # Left single quote
            '\u2019': "'",  # Right single quote
            '\u201c': '"',  # Left double quote
            '\u201d': '"',  # Right double quote
            '\u2013': '-',  # En dash
            '\u2014': '-',  # Em dash
            '\u2026': '...',  # Ellipsis
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text
    
    def _normalize_newlines(self, text: str) -> str:
        """Normalize line breaks"""
        # Replace multiple newlines with double newline (paragraph separator)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
    
    def _remove_page_numbers(self, text: str) -> str:
        """Remove page numbers from text"""
        # Remove standalone numbers at end of lines (page numbers)
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        # Remove page number patterns
        text = re.sub(r'Page\s*\d+|Pg\s*\d+', '', text, flags=re.IGNORECASE)
        return text
    
    def _clean_headers_footers(self, text: str) -> str:
        """Remove common headers and footers"""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip lines that look like headers/footers
            if len(line.strip()) > 5:  # Keep non-empty lines
                # Skip common header/footer patterns
                if not re.match(r'^(Chapter|Module|Part|Unit|Section)\s*\d+', line, re.IGNORECASE):
                    cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def extract_questions(self, text: str) -> List[str]:
        """Extract individual questions from text"""
        # Split by common question markers
        patterns = [
            r'Q\.\s*\d+[.)]',  # Q. 1.
            r'Q\)\s*\d+\)',     # Q) 1)
            r'Question\s*\d+',   # Question 1
            r'\d+\.\s+',         # 1.
        ]
        
        questions = []
        lines = text.split('\n')
        current_question = []
        
        for line in lines:
            # Check if line starts a new question
            is_question_start = any(re.match(pattern, line.strip()) for pattern in patterns)
            
            if is_question_start and current_question:
                questions.append('\n'.join(current_question).strip())
                current_question = [line]
            else:
                current_question.append(line)
        
        # Add last question
        if current_question:
            questions.append('\n'.join(current_question).strip())
        
        return [q for q in questions if q]  # Remove empty strings
    
    def extract_notes_sections(self, text: str) -> List[dict]:
        """Extract sections from notes"""
        sections = []
        current_section = None
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Check if it's a section heading
            if re.match(r'^(Chapter|Module|Unit|Section|Topic)\s*\d+', line, re.IGNORECASE):
                if current_section:
                    sections.append(current_section)
                current_section = {
                    'heading': line,
                    'content': []
                }
            elif current_section and line:
                current_section['content'].append(line)
        
        if current_section:
            sections.append(current_section)
        
        return sections
