from django.contrib import admin
from .models import PDFUpload, Question, Answer, StudyMaterial, ProcessingSession


@admin.register(PDFUpload)
class PDFUploadAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'document_type', 'status', 'questions_count', 'created_at']
    list_filter = ['document_type', 'status', 'created_at']
    search_fields = ['title', 'user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_number', 'pdf_upload', 'question_type', 'marks', 'difficulty']
    list_filter = ['question_type', 'difficulty', 'marks']
    search_fields = ['text', 'pdf_upload__title']


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['id', 'question', 'status', 'has_diagrams', 'created_at']
    list_filter = ['status', 'has_diagrams', 'created_at']
    search_fields = ['content', 'question__text']


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'material_type', 'is_public', 'views_count', 'created_at']
    list_filter = ['material_type', 'is_public', 'created_at']
    search_fields = ['title', 'user__username']


@admin.register(ProcessingSession)
class ProcessingSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'pdf_upload', 'total_questions', 'generated_answers', 'start_time']
    list_filter = ['start_time']
    search_fields = ['user__username', 'pdf_upload__title']
