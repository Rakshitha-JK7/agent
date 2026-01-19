"""
URL routing for materials app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PDFUploadViewSet, QuestionViewSet, AnswerViewSet, 
    StudyMaterialViewSet, ProcessingSessionViewSet, index,
    login_view, demo_login_view
)

router = DefaultRouter()
router.register(r'pdfs', PDFUploadViewSet, basename='pdf-upload')
router.register(r'questions', QuestionViewSet, basename='question')
router.register(r'answers', AnswerViewSet, basename='answer')
router.register(r'materials', StudyMaterialViewSet, basename='study-material')
router.register(r'sessions', ProcessingSessionViewSet, basename='processing-session')

urlpatterns = [
    path('login/', login_view, name='login'),
    path('demo-login/', demo_login_view, name='demo-login'),
    path('', include(router.urls)),
]

# Root URL for the application
app_name = 'materials'
