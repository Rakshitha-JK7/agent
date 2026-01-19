"""
Serializers for materials app
"""
from rest_framework import serializers
from .models import PDFUpload, Question, Answer, StudyMaterial, ProcessingSession


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'pdf_upload', 'question_number', 'text', 'question_type', 'marks', 'difficulty', 'topics']
        read_only_fields = ['question_number']


class AnswerSerializer(serializers.ModelSerializer):
    question_details = QuestionSerializer(source='question', read_only=True)
    
    class Meta:
        model = Answer
        fields = ['id', 'question', 'question_details', 'content', 'status', 'has_diagrams', 'feedback', 'created_at', 'updated_at']


class PDFUploadSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    
    class Meta:
        model = PDFUpload
        fields = ['id', 'title', 'file', 'document_type', 'status', 'questions_count', 'questions', 'error_message', 'created_at']
        read_only_fields = ['document_type', 'status', 'questions_count', 'error_message']


class StudyMaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyMaterial
        fields = ['id', 'title', 'material_type', 'html_file', 'cloud_path', 'is_public', 'views_count', 'created_at']
        read_only_fields = ['cloud_path', 'views_count']


class ProcessingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessingSession
        fields = ['id', 'pdf_upload', 'total_questions', 'processed_questions', 'generated_answers', 'start_time', 'end_time']
        read_only_fields = ['start_time', 'end_time']
