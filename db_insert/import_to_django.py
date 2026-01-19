"""
Django Import Script
Imports generated answers and study materials to Django database
"""
import os
import django
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_agent.settings')
django.setup()

from django.contrib.auth.models import User
from materials.models import PDFUpload, Question, Answer, StudyMaterial
from agent.controller import VTUStudentAgent
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DjangoImporter:
    """Import data to Django models"""
    
    def __init__(self):
        self.agent = VTUStudentAgent()
        self.user = self._get_or_create_default_user()
    
    def _get_or_create_default_user(self):
        """Get or create default user for imports"""
        try:
            return User.objects.get(username='admin')
        except User.DoesNotExist:
            return User.objects.create_superuser('admin', 'admin@vtu.local', 'admin123')
    
    def import_pdf_and_process(self, pdf_path: str, title: str = None):
        """Import PDF, process it, and save to database"""
        try:
            pdf_file = Path(pdf_path)
            if not pdf_file.exists():
                logger.error(f"PDF file not found: {pdf_path}")
                return None
            
            # Process PDF with agent
            result = self.agent.process_pdf(pdf_path)
            
            if not result['success']:
                logger.error(f"Failed to process PDF: {result.get('error')}")
                return None
            
            # Create PDFUpload record
            pdf_upload = PDFUpload.objects.create(
                user=self.user,
                title=title or pdf_file.stem,
                file=pdf_path,
                document_type=self.agent.document_type,
                status='completed',
                questions_count=len(self.agent.questions)
            )
            
            # Import questions
            for question in self.agent.questions:
                Question.objects.create(
                    pdf_upload=pdf_upload,
                    question_number=question['number'],
                    text=question['text'],
                    question_type=question['type'],
                    marks=question['marks'],
                    difficulty=question['difficulty'],
                    topics=question['topics']
                )
            
            logger.info(f"Successfully imported {len(self.agent.questions)} questions")
            
            return pdf_upload
        
        except Exception as e:
            logger.error(f"Error importing PDF: {str(e)}")
            return None
    
    def import_answers(self, pdf_upload_id: int):
        """Generate and import answers for a PDF"""
        try:
            pdf_upload = PDFUpload.objects.get(id=pdf_upload_id)
            
            # Get questions
            questions = Question.objects.filter(pdf_upload=pdf_upload)
            
            if not questions.exists():
                logger.error("No questions found")
                return False
            
            # Prepare questions for agent
            question_list = []
            for q in questions:
                question_list.append({
                    'number': q.question_number,
                    'text': q.text,
                    'type': q.question_type,
                    'marks': q.marks,
                    'topics': q.topics,
                })
            
            self.agent.questions = question_list
            
            # Generate answers
            result = self.agent.generate_answers()
            
            if not result['success']:
                logger.error("Failed to generate answers")
                return False
            
            # Import answers to database
            for q_num, answer_data in self.agent.answers.items():
                try:
                    question = questions.get(question_number=q_num)
                    Answer.objects.update_or_create(
                        question=question,
                        defaults={
                            'content': answer_data.get('answer', ''),
                            'status': 'generated',
                            'has_diagrams': answer_data.get('has_diagrams', False),
                            'structure_info': answer_data.get('structure', {}),
                        }
                    )
                except Question.DoesNotExist:
                    logger.warning(f"Question {q_num} not found")
            
            logger.info(f"Successfully imported {len(self.agent.answers)} answers")
            
            return True
        
        except Exception as e:
            logger.error(f"Error importing answers: {str(e)}")
            return False
    
    def import_html_material(self, html_path: str, pdf_upload_id: int = None, 
                            title: str = None, is_public: bool = False):
        """Import generated HTML material"""
        try:
            html_file = Path(html_path)
            if not html_file.exists():
                logger.error(f"HTML file not found: {html_path}")
                return None
            
            # Read HTML content
            with open(html_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Get PDF upload if specified
            pdf_upload = None
            if pdf_upload_id:
                try:
                    pdf_upload = PDFUpload.objects.get(id=pdf_upload_id)
                except PDFUpload.DoesNotExist:
                    logger.warning(f"PDFUpload with id {pdf_upload_id} not found")
            
            # Create StudyMaterial
            material = StudyMaterial.objects.create(
                user=self.user,
                pdf_upload=pdf_upload,
                title=title or html_file.stem,
                material_type='answers',
                content=content,
                html_file=html_path,
                is_public=is_public,
            )
            
            logger.info(f"Successfully imported HTML material: {material.title}")
            
            return material
        
        except Exception as e:
            logger.error(f"Error importing HTML: {str(e)}")
            return None


def main():
    """Main import function"""
    importer = DjangoImporter()
    
    # Example usage:
    # 1. Import PDF
    pdf_path = 'input/cn_module3.pdf'
    if Path(pdf_path).exists():
        pdf_upload = importer.import_pdf_and_process(pdf_path, title='Computer Networks Module 3')
        
        if pdf_upload:
            # 2. Generate and import answers
            importer.import_answers(pdf_upload.id)
            
            # 3. Import HTML material if available
            html_path = 'output/cn_module3_answers.html'
            if Path(html_path).exists():
                importer.import_html_material(html_path, pdf_upload.id, 
                                            title='CN Module 3 - Answers',
                                            is_public=True)
    
    logger.info("Import process completed")


if __name__ == '__main__':
    main()
