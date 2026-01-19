"""
Main Controller Module
Orchestrates all agent modules
"""
import logging
from pathlib import Path
from typing import Dict, List
import json
from datetime import datetime

from agent.extractor import PDFExtractor
from agent.cleaner import TextCleaner
from agent.analyzer import ContentAnalyzer
from agent.generator import AnswerGenerator
from agent.keyword_agent import KeywordAgent
from agent.formatter import HTMLFormatter
from cloud_storage.manager import CloudStorageManager

logger = logging.getLogger(__name__)


class VTUStudentAgent:
    """Main orchestrator for VTU student agent"""
    
    def __init__(self, use_cloud=True):
        self.extractor = None
        self.cleaner = TextCleaner()
        self.analyzer = ContentAnalyzer()
        self.generator = AnswerGenerator()
        self.keyword_agent = KeywordAgent()
        self.formatter = HTMLFormatter()
        self.cloud_manager = CloudStorageManager(use_firebase=use_cloud)
        
        self.document_type = None
        self.extracted_text = None
        self.cleaned_text = None
        self.questions = []
        self.notes_sections = []
        self.answers = {}
        self.generated_html = None
        self.cloud_path = None
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        Main workflow: Process PDF and generate answers/notes
        """
        try:
            logger.info(f"Starting PDF processing: {pdf_path}")
            
            # Step 1: Extract PDF
            result = self._extract_pdf(pdf_path)
            if not result['success']:
                return result
            
            # Step 2: Detect document type
            self.document_type = self.extractor.detect_document_type()
            logger.info(f"Detected document type: {self.document_type}")
            
            # Step 3: Process based on document type
            if self.document_type == 'question_bank':
                result = self._process_question_bank()
            elif self.document_type == 'notes':
                result = self._process_notes()
            else:
                result = self._process_mixed()
            
            return result
        
        except Exception as e:
            logger.error(f"Error in PDF processing: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _extract_pdf(self, pdf_path: str) -> Dict:
        """Extract text from PDF"""
        try:
            self.extractor = PDFExtractor(pdf_path)
            
            if not self.extractor.is_valid:
                return {'success': False, 'error': 'Invalid PDF file'}
            
            self.extracted_text = self.extractor.extract_text()
            
            if not self.extracted_text:
                return {'success': False, 'error': 'Failed to extract text from PDF'}
            
            logger.info(f"Successfully extracted {len(self.extracted_text)} pages")
            
            return {
                'success': True,
                'pages_extracted': len(self.extracted_text),
                'metadata': self.extractor.metadata
            }
        
        except Exception as e:
            logger.error(f"PDF extraction error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _process_question_bank(self) -> Dict:
        """Process question bank PDF"""
        try:
            logger.info("Processing as question bank")
            
            # Clean text
            full_text = self.extractor.get_all_text()
            self.cleaned_text = self.cleaner.clean(full_text)
            
            # Extract and analyze questions
            self.questions = self.analyzer.analyze_questions(self.cleaned_text)
            stats = self.analyzer.get_question_statistics()
            
            logger.info(f"Extracted {len(self.questions)} questions")
            
            # Extract keywords
            keywords = self.keyword_agent.extract_keywords(self.cleaned_text)
            
            return {
                'success': True,
                'type': 'question_bank',
                'questions_count': len(self.questions),
                'statistics': stats,
                'keywords': keywords,
                'next_step': 'generate_answers'
            }
        
        except Exception as e:
            logger.error(f"Question bank processing error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _process_notes(self) -> Dict:
        """Process notes PDF"""
        try:
            logger.info("Processing as notes")
            
            # Clean text
            full_text = self.extractor.get_all_text()
            self.cleaned_text = self.cleaner.clean(full_text)
            
            # Extract sections (initially raw)
            self.notes_sections = self.cleaner.extract_notes_sections(self.cleaned_text)
            
            logger.info(f"Extracted {len(self.notes_sections)} raw sections")
            
            # Use AI to convert into high-quality HTML content
            full_notes_text = "\n".join(["\n".join(s.get('content', [])) for s in self.notes_sections])
            self.generated_html_body = self.generator.convert_notes_to_html_content(full_notes_text)
            
            return {
                'success': True,
                'type': 'notes',
                'sections_count': len(self.notes_sections),
                'next_step': 'format_and_upload'
            }
        
        except Exception as e:
            logger.error(f"Notes processing error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _process_mixed(self) -> Dict:
        """Process mixed content (both questions and notes)"""
        try:
            logger.info("Processing as mixed content")
            
            full_text = self.extractor.get_all_text()
            self.cleaned_text = self.cleaner.clean(full_text)
            
            # Extract both
            self.questions = self.analyzer.analyze_questions(self.cleaned_text)
            self.notes_sections = self.cleaner.extract_notes_sections(self.cleaned_text)
            
            return {
                'success': True,
                'type': 'mixed',
                'questions_count': len(self.questions),
                'sections_count': len(self.notes_sections),
            }
        
        except Exception as e:
            logger.error(f"Mixed content processing error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def generate_answers(self) -> Dict:
        """Generate answers for all extracted questions"""
        try:
            if not self.questions:
                return {'success': False, 'error': 'No questions to generate answers for'}
            
            logger.info(f"Generating answers for {len(self.questions)} questions")
            
            self.answers = self.generator.generate_batch_answers(self.questions)
            
            # Extract successful answers
            successful = sum(1 for a in self.answers.values() if not a.get('error'))
            
            logger.info(f"Successfully generated {successful} answers")
            
            return {
                'success': True,
                'total_answers': len(self.answers),
                'successful_answers': successful,
            }
        
        except Exception as e:
            logger.error(f"Answer generation error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def review_answers(self) -> Dict:
        """Return answers for user review"""
        try:
            if not self.answers:
                return {'success': False, 'error': 'No answers to review'}
            
            review_data = {
                'document_type': self.document_type,
                'total_questions': len(self.questions),
                'answers': self.answers,
            }
            
            return {
                'success': True,
                'review_data': review_data,
                'next_step': 'confirm_or_improve'
            }
        
        except Exception as e:
            logger.error(f"Error in review: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def improve_answer(self, question_num: int, feedback: str) -> Dict:
        """Improve specific answer based on feedback"""
        try:
            improved = self.generator.improve_answer(question_num, feedback)
            
            if not improved:
                return {'success': False, 'error': 'Failed to improve answer'}
            
            return {
                'success': True,
                'question_num': question_num,
                'improved_answer': improved['answer']
            }
        
        except Exception as e:
            logger.error(f"Error improving answer: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def format_and_upload(self, title: str = None, author: str = None) -> Dict:
        """Format content to HTML and upload to cloud"""
        try:
            logger.info("Formatting content and preparing for upload")
            
            metadata = {
                'title': title or 'VTU Study Material',
                'author': author or 'VTU Agent',
                'generated_date': datetime.now().isoformat(),
                'document_type': self.document_type,
            }
            
            # Format to HTML
            if self.answers:
                self.generated_html = self.formatter.format_answers_to_html(self.answers, metadata)
            elif hasattr(self, 'generated_html_body') and self.generated_html_body:
                # Use the AI-converted body
                self.generated_html = self.formatter.format_custom_content_to_html(self.generated_html_body, metadata)
            elif self.notes_sections:
                self.generated_html = self.formatter.format_notes_to_html(self.notes_sections, metadata)
            else:
                return {'success': False, 'error': 'No content to format'}
            
            # Save locally first
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            filename = f"{title.replace(' ', '_')}_answers.html" if title else 'study_material.html'
            local_path = output_dir / filename
            
            self.formatter.save_to_file(str(local_path))
            
            logger.info(f"HTML saved locally to {local_path}")
            
            return {
                'success': True,
                'local_path': str(local_path),
                'file_size': local_path.stat().st_size,
                'next_step': 'confirm_upload'
            }
        
        except Exception as e:
            logger.error(f"Error formatting content: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def upload_to_cloud(self, title: str = None) -> Dict:
        """Upload formatted HTML to cloud storage"""
        try:
            if not self.generated_html:
                return {'success': False, 'error': 'No HTML content to upload'}
            
            filename = f"{title.replace(' ', '_')}_answers.html" if title else 'study_material.html'
            local_path = Path('output') / filename
            cloud_path = f"student_materials/{self.document_type}/{filename}"
            
            # Upload file
            result = self.cloud_manager.upload_file(str(local_path), cloud_path)
            
            if result['success']:
                self.cloud_path = cloud_path
                
                # Save metadata
                metadata = {
                    'questions': len(self.questions),
                    'document_type': self.document_type,
                    'generated_date': datetime.now().isoformat(),
                }
                self.cloud_manager.create_metadata_file(cloud_path, metadata)
                
                logger.info(f"Successfully uploaded to {cloud_path}")
            
            return {
                'success': result['success'],
                'cloud_path': cloud_path,
                'url': result.get('url'),
                'error': result.get('error')
            }
        
        except Exception as e:
            logger.error(f"Cloud upload error: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def fetch_from_cloud(self, cloud_path: str) -> Dict:
        """Fetch and display content from cloud"""
        try:
            logger.info(f"Fetching {cloud_path} from cloud")
            
            local_path = Path('fetched') / Path(cloud_path).name
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            success = self.cloud_manager.download_file(cloud_path, str(local_path))
            
            if success:
                # Read the file
                with open(local_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                return {
                    'success': True,
                    'content': content,
                    'local_path': str(local_path),
                }
            else:
                return {'success': False, 'error': 'Failed to download file'}
        
        except Exception as e:
            logger.error(f"Error fetching from cloud: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def list_cloud_materials(self, prefix: str = 'student_materials') -> Dict:
        """List available study materials from cloud"""
        try:
            files = self.cloud_manager.list_files(prefix=prefix)
            
            return {
                'success': True,
                'materials': files,
                'total': len(files)
            }
        
        except Exception as e:
            logger.error(f"Error listing cloud materials: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def export_session(self, session_file: str) -> Dict:
        """Export current session to JSON"""
        try:
            session_data = {
                'document_type': self.document_type,
                'extracted_questions': len(self.questions),
                'generated_answers': len(self.answers),
                'cloud_path': self.cloud_path,
                'timestamp': datetime.now().isoformat(),
            }
            
            session_path = Path('sessions') / session_file
            session_path.parent.mkdir(exist_ok=True)
            
            with open(session_path, 'w') as f:
                json.dump(session_data, f, indent=2)
            
            return {
                'success': True,
                'session_path': str(session_path)
            }
        
        except Exception as e:
            logger.error(f"Error exporting session: {str(e)}")
            return {'success': False, 'error': str(e)}
