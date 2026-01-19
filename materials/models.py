"""
Materials app models
"""
from django.db import models
from django.contrib.auth.models import User

class PDFUpload(models.Model):
    """Store PDF uploads and their processing status"""
    
    DOCUMENT_TYPES = [
        ('question_bank', 'Question Bank'),
        ('notes', 'Study Notes'),
        ('mixed', 'Mixed Content'),
        ('unknown', 'Unknown'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('error', 'Error'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pdf_uploads')
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='pdfs/')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES, default='unknown')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    questions_count = models.IntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.document_type})"


class Question(models.Model):
    """Store extracted questions"""
    
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('True/False', 'True/False'),
        ('Short Answer', 'Short Answer'),
        ('Long Answer', 'Long Answer'),
        ('General', 'General'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]
    
    pdf_upload = models.ForeignKey(PDFUpload, on_delete=models.CASCADE, related_name='questions')
    question_number = models.IntegerField()
    text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    marks = models.IntegerField(default=10)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    topics = models.JSONField(default=list)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['question_number']
        unique_together = ['pdf_upload', 'question_number']
    
    def __str__(self):
        return f"Q{self.question_number}: {self.text[:50]}..."


class Answer(models.Model):
    """Store generated answers"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('generated', 'Generated'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    question = models.OneToOneField(Question, on_delete=models.CASCADE, related_name='answer')
    content = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    has_diagrams = models.BooleanField(default=False)
    structure_info = models.JSONField(default=dict)
    feedback = models.TextField(null=True, blank=True)
    improvements_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Answer to Q{self.question.question_number}"


class StudyMaterial(models.Model):
    """Store generated study materials (HTML files)"""
    
    MATERIAL_TYPES = [
        ('answers', 'Question Answers'),
        ('notes', 'Study Notes'),
        ('combined', 'Combined Material'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_materials')
    pdf_upload = models.ForeignKey(PDFUpload, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPES)
    content = models.TextField()
    html_file = models.FileField(upload_to='materials/')
    cloud_path = models.CharField(max_length=500, null=True, blank=True)
    is_public = models.BooleanField(default=False)
    views_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.material_type})"


class ProcessingSession(models.Model):
    """Track processing sessions"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    pdf_upload = models.OneToOneField(PDFUpload, on_delete=models.CASCADE)
    total_questions = models.IntegerField(default=0)
    processed_questions = models.IntegerField(default=0)
    generated_answers = models.IntegerField(default=0)
    session_data = models.JSONField(default=dict)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Session for {self.pdf_upload.title}"
