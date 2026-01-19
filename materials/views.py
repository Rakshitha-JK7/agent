"""
Views for materials app
"""
import os
import logging
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction
from django.shortcuts import render
from pathlib import Path

from .models import PDFUpload, Question, Answer, StudyMaterial, ProcessingSession
from .serializers import (PDFUploadSerializer, QuestionSerializer, AnswerSerializer, 
                          StudyMaterialSerializer, ProcessingSessionSerializer)
from agent.controller import VTUStudentAgent

logger = logging.getLogger(__name__)


def index(request):
    """Serve the main index.html page"""
    return render(request, 'index.html')


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Login endpoint - returns authentication token"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Please provide username and password'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(username=username, password=password)
    
    if not user:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    # Get or create token
    token, created = Token.objects.get_or_create(user=user)
    
    return Response({
        'success': True,
        'token': token.key,
        'user_id': user.id,
        'username': user.username
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def demo_login_view(request):
    """Demo login - use demo credentials without validation"""
    # Create or get demo user
    demo_user, created = User.objects.get_or_create(
        username='demo',
        defaults={'email': 'demo@localhost', 'first_name': 'Demo', 'last_name': 'User'}
    )
    
    # Get or create token
    token, created = Token.objects.get_or_create(user=demo_user)
    
    return Response({
        'success': True,
        'token': token.key,
        'user_id': demo_user.id,
        'username': demo_user.username,
        'message': 'Logged in as demo user'
    })


class PDFUploadViewSet(viewsets.ModelViewSet):
    """Upload and manage PDF files"""
    serializer_class = PDFUploadSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return PDFUpload.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Process PDF and extract questions"""
        pdf_upload = self.get_object()
        
        try:
            # Update status
            pdf_upload.status = 'processing'
            pdf_upload.save()
            
            # Initialize agent
            agent = VTUStudentAgent(use_cloud=True)
            
            # Get file path
            file_path = pdf_upload.file.path
            
            # Process PDF
            result = agent.process_pdf(file_path)
            
            if not result['success']:
                pdf_upload.status = 'error'
                pdf_upload.error_message = result.get('error', 'Unknown error')
                pdf_upload.save()
                
                return Response(
                    {'error': result.get('error', 'Failed to process PDF')},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Save document type
            pdf_upload.document_type = agent.document_type
            
            # Save questions to database
            if agent.questions:
                with transaction.atomic():
                    for q in agent.questions:
                        Question.objects.create(
                            pdf_upload=pdf_upload,
                            question_number=q['number'],
                            text=q['text'],
                            question_type=q['type'],
                            marks=q['marks'],
                            difficulty=q['difficulty'],
                            topics=q['topics']
                        )
                
                pdf_upload.questions_count = len(agent.questions)
                pdf_upload.status = 'completed'
            else:
                pdf_upload.status = 'completed'
            
            pdf_upload.save()
            
            # Create processing session
            ProcessingSession.objects.create(
                user=request.user,
                pdf_upload=pdf_upload,
                total_questions=len(agent.questions),
                session_data={
                    'document_type': agent.document_type,
                    'statistics': result.get('statistics', {}),
                    'keywords': result.get('keywords', [])
                }
            )
            
            return Response({
                'success': True,
                'document_type': agent.document_type,
                'questions_count': len(agent.questions),
                'statistics': result.get('statistics', {}),
            })
        
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            pdf_upload.status = 'error'
            pdf_upload.error_message = str(e)
            pdf_upload.save()
            
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def generate_answers(self, request, pk=None):
        """Generate answers for all questions in PDF"""
        pdf_upload = self.get_object()
        
        try:
            # Get questions
            questions = Question.objects.filter(pdf_upload=pdf_upload)
            
            if not questions.exists():
                return Response(
                    {'error': 'No questions found. Process PDF first.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Initialize agent
            agent = VTUStudentAgent(use_cloud=True)
            
            # Create question objects for generator
            question_list = []
            for q in questions:
                question_list.append({
                    'number': q.question_number,
                    'text': q.text,
                    'type': q.question_type,
                    'marks': q.marks,
                    'topics': q.topics,
                })
            
            agent.questions = question_list
            
            # Generate answers
            result = agent.generate_answers()
            
            if not result['success']:
                return Response(result, status=status.HTTP_400_BAD_REQUEST)
            
            # Save answers to database
            with transaction.atomic():
                for q_num, answer_data in agent.answers.items():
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
                        continue
            
            # Update session
            session = ProcessingSession.objects.get(pdf_upload=pdf_upload)
            session.processed_questions = len(agent.answers)
            session.generated_answers = sum(1 for a in agent.answers.values() if not a.get('error'))
            session.save()
            
            return Response({
                'success': True,
                'total_answers': result['total_answers'],
                'successful_answers': result['successful_answers'],
            })
        
        except Exception as e:
            logger.error(f"Error generating answers: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def format_and_upload(self, request, pk=None):
        """Format answers to HTML and upload to cloud"""
        pdf_upload = self.get_object()
        
        try:
            # Get answers
            questions = Question.objects.filter(pdf_upload=pdf_upload)
            answers = Answer.objects.filter(question__pdf_upload=pdf_upload)
            
            if not answers.exists():
                return Response(
                    {'error': 'No answers found. Generate answers first.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Initialize agent
            agent = VTUStudentAgent(use_cloud=True)
            
            # Build answers dictionary
            answers_dict = {}
            for answer in answers:
                answers_dict[answer.question.question_number] = {
                    'number': answer.question.question_number,
                    'question': answer.question.text,
                    'marks': answer.question.marks,
                    'type': answer.question.question_type,
                    'answer': answer.content,
                    'topics': answer.question.topics,
                    'has_diagrams': answer.has_diagrams,
                    'structure': answer.structure_info,
                }
            
            agent.answers = answers_dict
            agent.document_type = pdf_upload.document_type
            
            # Format to HTML
            title = request.data.get('title', pdf_upload.title)
            result = agent.format_and_upload(title=title)
            
            if not result['success']:
                return Response(result, status=status.HTTP_400_BAD_REQUEST)
            
            # Upload to cloud
            upload_result = agent.upload_to_cloud(title=title)
            
            if not upload_result['success']:
                return Response(upload_result, status=status.HTTP_400_BAD_REQUEST)
            
            # Save to database
            html_file = Path('output') / f"{title.replace(' ', '_')}_answers.html"
            
            # Determine material type
            material_type = 'answers'
            if pdf_upload.document_type == 'notes':
                material_type = 'notes'
            
            study_material = StudyMaterial.objects.create(
                user=request.user,
                pdf_upload=pdf_upload,
                title=title,
                material_type=material_type,
                content=agent.generated_html,
                html_file=str(html_file),
                cloud_path=upload_result.get('cloud_path'),
                is_public=request.data.get('is_public', False),
            )
            
            return Response({
                'success': True,
                'material_id': study_material.id,
                'cloud_path': upload_result.get('cloud_path'),
                'url': upload_result.get('url'),
            })
        
        except Exception as e:
            logger.error(f"Error formatting and uploading: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class QuestionViewSet(viewsets.ReadOnlyModelViewSet):
    """View questions from uploaded PDFs"""
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Question.objects.filter(pdf_upload__user=self.request.user)


class AnswerViewSet(viewsets.ModelViewSet):
    """View and update answers"""
    serializer_class = AnswerSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Answer.objects.filter(question__pdf_upload__user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def improve(self, request, pk=None):
        """Improve answer based on feedback"""
        answer = self.get_object()
        feedback = request.data.get('feedback', '')
        
        if not feedback:
            return Response(
                {'error': 'Feedback is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            agent = VTUStudentAgent()
            
            # Get the question
            question = answer.question
            
            # Add answer to agent's answers dict
            agent.answers[question.question_number] = {
                'number': question.question_number,
                'question': question.text,
                'answer': answer.content,
                'marks': question.marks,
            }
            
            # Improve answer
            improved = agent.improve_answer(question.question_number, feedback)
            
            if not improved:
                return Response(
                    {'error': 'Failed to improve answer'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Update answer
            answer.content = improved['answer']
            answer.feedback = feedback
            answer.improvements_count += 1
            answer.save()
            
            return Response({
                'success': True,
                'improved_answer': improved['answer'],
                'improvements_count': answer.improvements_count,
            })
        
        except Exception as e:
            logger.error(f"Error improving answer: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class StudyMaterialViewSet(viewsets.ModelViewSet):
    """Manage study materials"""
    serializer_class = StudyMaterialSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return StudyMaterial.objects.all()
        return StudyMaterial.objects.filter(user=user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def fetch_from_cloud(self, request, pk=None):
        """Fetch material from cloud storage"""
        material = self.get_object()
        
        if not material.cloud_path:
            return Response(
                {'error': 'No cloud path found for this material'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            agent = VTUStudentAgent()
            result = agent.fetch_from_cloud(material.cloud_path)
            
            if result['success']:
                # Increment view count
                material.views_count += 1
                material.save()
                
                return Response({
                    'success': True,
                    'content': result['content'],
                    'local_path': result['local_path'],
                })
            else:
                return Response(result, status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
            logger.error(f"Error fetching from cloud: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def list_available(self, request):
        """List available public materials"""
        try:
            agent = VTUStudentAgent()
            result = agent.list_cloud_materials()
            
            return Response(result)
        
        except Exception as e:
            logger.error(f"Error listing materials: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ProcessingSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """View processing sessions"""
    serializer_class = ProcessingSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ProcessingSession.objects.filter(user=self.request.user)
