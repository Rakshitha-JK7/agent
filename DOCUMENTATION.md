# VTU Student Agent - Complete Documentation

## 📚 Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Usage Guide](#usage-guide)
6. [API Documentation](#api-documentation)
7. [Database Schema](#database-schema)
8. [Advanced Topics](#advanced-topics)
9. [Troubleshooting](#troubleshooting)
10. [Deployment](#deployment)

---

## Overview

**VTU Student Agent** is an AI-powered system designed to help students and educators with VTU (Visvesvaraya Technological University) exam preparation. It automates the process of:

- Extracting questions from PDF question banks
- Generating comprehensive 10-mark VTU-style answers using Google AI
- Formatting answers into professional HTML documents
- Managing and uploading study materials to cloud storage
- Allowing students to fetch and review materials

### Architecture

```
PDF Input → Extraction → Cleaning → Analysis → AI Generation → Formatting → Cloud Storage → User Interface
```

**Technology Stack:**

- **Backend**: Django 4.2 + Django REST Framework
- **Database**: SQLite (default) / PostgreSQL (production)
- **AI**: Google Generative AI (Gemini)
- **Cloud**: Firebase Storage / AWS S3 / Local Storage
- **Frontend**: HTML5 + Vanilla JavaScript
- **Python**: 3.9+

---

## Features

### ✨ Core Features

#### 1. **PDF Processing**

```
✓ Extract text from multi-page PDFs
✓ Auto-detect document type (Question Bank/Notes/Mixed)
✓ Extract page metadata
✓ Handle encoding issues
✓ Support for image extraction
```

#### 2. **Intelligent Question Analysis**

```
✓ Extract individual questions
✓ Detect question type (MCQ, Short Answer, Long Answer)
✓ Identify marks and difficulty level
✓ Extract related topics
✓ Generate content statistics
```

#### 3. **AI Answer Generation**

```
✓ Generate VTU-style 10-mark answers
✓ Support for diagram descriptions
✓ Include key points and examples
✓ Improve answers based on feedback
✓ Preserve answer quality for all question types
```

#### 4. **Professional Formatting**

```
✓ Convert to responsive HTML
✓ Apply professional styling
✓ Support print layout
✓ Include navigation and TOC
✓ Mobile-friendly design
```

#### 5. **Cloud Storage Management**

```
✓ Upload to Firebase/AWS/Local storage
✓ Download from cloud
✓ List available materials
✓ Create metadata files
✓ Track file history
```

#### 6. **Web Interface**

```
✓ Intuitive drag-and-drop upload
✓ Real-time processing status
✓ Answer review before upload
✓ Cloud material browser
✓ Multi-user support
```

---

## Installation

### Prerequisites

```
- Python 3.9 or higher
- pip (Python package manager)
- 2GB free disk space
- Internet connection (for Google API)
```

### Step-by-Step Installation

#### 1. **Clone/Download Project**

```bash
cd vtu_local_agent
```

#### 2. **Create Virtual Environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. **Install Dependencies**

```bash
pip install -r requirements.txt
```

#### 4. **Configure Environment**

```bash
cp .env.example .env
# Edit .env with your settings
```

#### 5. **Initialize Database**

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # Create admin user
```

#### 6. **Create Required Directories**

```bash
python manage.py shell
>>> import os
>>> folders = ['input', 'extracted', 'output', 'logs']
>>> [os.makedirs(f, exist_ok=True) for f in folders]
>>> exit()
```

#### 7. **Run Development Server**

```bash
python manage.py runserver
```

Access the application at: **http://localhost:8000**

---

## Configuration

### Environment Variables (.env)

```ini
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Google API
GOOGLE_API_KEY=AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ

# Database
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# Firebase (optional)
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_BUCKET=your-bucket.appspot.com
```

### Django Settings

Key settings in `student_agent/settings.py`:

```python
# Agent Settings
AGENT_SETTINGS = {
    'MAX_QUESTIONS_PER_BATCH': 50,
    'UPLOAD_FOLDER': 'input',
    'OUTPUT_FOLDER': 'output',
    'EXTRACTED_FOLDER': 'extracted',
    'USE_CLOUD_STORAGE': True,
}

# REST Framework
REST_FRAMEWORK = {
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'rest_framework.filters.SearchFilter',
    ],
}
```

---

## Usage Guide

### Web Interface Workflow

#### **Step 1: Upload PDF**

1. Navigate to "Upload Question Bank" section
2. Click file input and select your PDF
3. (Optional) Add a title
4. Click "Upload & Process"

**Supported PDF Types:**

- Question banks (with numbered questions)
- Study notes (chapter-based)
- Mixed content (both Q&A and notes)

#### **Step 2: Review Extracted Content**

- Automatic detection of document type
- View question count and total marks
- Click "View Questions" to see extracted questions
- Check document analysis and statistics

#### **Step 3: Generate Answers**

1. Click "Generate Answers" button
2. Wait for AI to process questions (varies by quantity)
3. System generates VTU-style 10-mark answers
4. Review generated content in modal

#### **Step 4: Format & Review**

1. Click "Format & Review" button
2. Answers are converted to professional HTML
3. Preview includes TOC, navigation, styling
4. Verify all content before uploading

#### **Step 5: Upload to Cloud**

1. Click "Upload to Cloud" button
2. Material is saved to cloud storage
3. Metadata created for tracking
4. Material appears in "Generated Materials" section

#### **Step 6: Access from Cloud**

1. Go to "Available Study Materials" section
2. Browse or search for materials
3. Click "View" to fetch and display HTML
4. Can download or print directly from browser

### Command Line Usage

```python
from agent.controller import VTUStudentAgent

# Initialize agent
agent = VTUStudentAgent(use_cloud=True)

# Process PDF
result = agent.process_pdf('input/sample.pdf')
if result['success']:
    print(f"Found {result['questions_count']} questions")

# Generate answers
agent.generate_answers()

# Format and upload
agent.format_and_upload(title='Sample Answers')
agent.upload_to_cloud(title='Sample Answers')

# Fetch from cloud
content = agent.fetch_from_cloud('student_materials/question_bank/sample.html')
```

---

## API Documentation

### Base URL

```
http://localhost:8000/api/
```

### Authentication

```
Optional: Token authentication
Headers: Authorization: Bearer {token}
```

### Endpoints

#### **PDF Upload & Processing**

**Upload PDF**

```http
POST /api/pdfs/
Content-Type: multipart/form-data

{
  "file": <file>,
  "title": "Computer Networks Module 3"
}

Response:
{
  "id": 1,
  "title": "Computer Networks Module 3",
  "status": "pending",
  "questions_count": 0
}
```

**Process PDF**

```http
POST /api/pdfs/{id}/process/

Response:
{
  "success": true,
  "document_type": "question_bank",
  "questions_count": 15,
  "statistics": {
    "total_marks": 150,
    "type_distribution": {...}
  }
}
```

**Generate Answers**

```http
POST /api/pdfs/{id}/generate_answers/

Response:
{
  "success": true,
  "total_answers": 15,
  "successful_answers": 15
}
```

**Format & Upload**

```http
POST /api/pdfs/{id}/format_and_upload/
Content-Type: application/json

{
  "title": "CN Module 3 - Answers",
  "is_public": true
}

Response:
{
  "success": true,
  "material_id": 5,
  "cloud_path": "student_materials/...",
  "url": "https://..."
}
```

#### **Questions**

**List Questions**

```http
GET /api/questions/?pdf_upload={pdf_id}

Response:
{
  "count": 15,
  "results": [
    {
      "id": 1,
      "question_number": 1,
      "text": "What is TCP?",
      "question_type": "Long Answer",
      "marks": 10,
      "difficulty": "Medium"
    },
    ...
  ]
}
```

#### **Answers**

**Get Answer**

```http
GET /api/answers/{id}/

Response:
{
  "id": 1,
  "content": "TCP (Transmission Control Protocol) is...",
  "status": "generated",
  "has_diagrams": true
}
```

**Improve Answer**

```http
POST /api/answers/{id}/improve/
Content-Type: application/json

{
  "feedback": "Add more information about congestion control"
}

Response:
{
  "success": true,
  "improved_answer": "TCP (Transmission Control Protocol)...",
  "improvements_count": 1
}
```

#### **Study Materials**

**List Materials**

```http
GET /api/materials/

Response:
{
  "count": 5,
  "results": [
    {
      "id": 1,
      "title": "CN Module 3 - Answers",
      "material_type": "answers",
      "is_public": true,
      "views_count": 10
    },
    ...
  ]
}
```

**Fetch from Cloud**

```http
POST /api/materials/{id}/fetch_from_cloud/

Response:
{
  "success": true,
  "content": "<html>...",
  "local_path": "fetched/cn_module3.html"
}
```

---

## Database Schema

### Models

#### **PDFUpload**

```python
Fields:
- user (ForeignKey → User)
- title (CharField)
- file (FileField)
- document_type (Choice)
- status (Choice: pending, processing, completed, error)
- questions_count (IntegerField)
- error_message (TextField)
- created_at (DateTimeField)
- updated_at (DateTimeField)
```

#### **Question**

```python
Fields:
- pdf_upload (ForeignKey → PDFUpload)
- question_number (IntegerField)
- text (TextField)
- question_type (Choice)
- marks (IntegerField)
- difficulty (Choice: Easy, Medium, Hard)
- topics (JSONField)
- created_at (DateTimeField)
```

#### **Answer**

```python
Fields:
- question (OneToOneField → Question)
- content (TextField)
- status (Choice)
- has_diagrams (BooleanField)
- structure_info (JSONField)
- feedback (TextField)
- improvements_count (IntegerField)
- created_at, updated_at (DateTimeField)
```

#### **StudyMaterial**

```python
Fields:
- user (ForeignKey → User)
- pdf_upload (ForeignKey → PDFUpload)
- title (CharField)
- material_type (Choice)
- content (TextField)
- html_file (FileField)
- cloud_path (CharField)
- is_public (BooleanField)
- views_count (IntegerField)
- created_at, updated_at (DateTimeField)
```

#### **ProcessingSession**

```python
Fields:
- user (ForeignKey → User)
- pdf_upload (OneToOneField → PDFUpload)
- total_questions (IntegerField)
- processed_questions (IntegerField)
- generated_answers (IntegerField)
- session_data (JSONField)
- start_time, end_time (DateTimeField)
```

---

## Advanced Topics

### Custom Answer Generation

```python
from agent.generator import AnswerGenerator

generator = AnswerGenerator()

# Custom prompt
custom_prompt = """
Generate a VTU-style answer for a 10-mark question.
Focus on: Practical examples and diagrams
Format: Numbered points with explanations
"""

# Would require modification of generator.py
```

### Batch Processing

```python
# Process multiple PDFs
pdfs = ['file1.pdf', 'file2.pdf', 'file3.pdf']
for pdf in pdfs:
    agent = VTUStudentAgent()
    result = agent.process_pdf(pdf)
    if result['success']:
        agent.generate_answers()
        agent.format_and_upload()
        agent.upload_to_cloud()
```

### Firebase Setup

```bash
# Install Firebase admin SDK
pip install firebase-admin

# Create service account
# Download JSON from Firebase Console → Settings → Service Accounts

# Set environment variables
export FIREBASE_CREDENTIALS_PATH="path/to/credentials.json"
```

### Performance Optimization

```python
# Cache settings
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Database optimization
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'CONN_MAX_AGE': 600,
    }
}
```

---

## Troubleshooting

### Common Issues

#### **1. "ModuleNotFoundError: No module named 'google'"**

```bash
Solution: pip install google-generativeai
```

#### **2. "Django settings error"**

```bash
Solution: Ensure DJANGO_SETTINGS_MODULE is set
export DJANGO_SETTINGS_MODULE=student_agent.settings
```

#### **3. "PDF extraction fails"**

```
Check:
- PDF is not corrupted
- PDF is text-based (not scanned image)
- File has read permissions
- Try with sample PDF first
```

#### **4. "Google API quota exceeded"**

```
Solution:
- Check API usage in Google Cloud Console
- Upgrade billing account
- Implement rate limiting
```

#### **5. "Cloud upload fails"**

```
Check:
- Internet connectivity
- Firebase credentials are valid
- Bucket permissions
- Storage space available
```

### Debug Mode

```python
# Enable detailed logging
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('agent')

# Check logs
tail -f logs/django.log
```

---

## Deployment

### Production Checklist

- [ ] Change SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Use PostgreSQL database
- [ ] Configure ALLOWED_HOSTS
- [ ] Setup HTTPS/SSL
- [ ] Configure Firebase production credentials
- [ ] Setup email backend
- [ ] Enable CSRF protection
- [ ] Configure CORS properly
- [ ] Setup backups

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput
RUN python manage.py migrate

EXPOSE 8000

CMD ["gunicorn", "student_agent.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Heroku Deployment

```bash
# Create Procfile
web: gunicorn student_agent.wsgi

# Deploy
heroku create vtu-agent
git push heroku main
```

### AWS EC2 Deployment

```bash
# Update system
sudo apt update && sudo apt upgrade

# Install dependencies
sudo apt install python3-pip python3-venv

# Setup Django
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run with Gunicorn
gunicorn student_agent.wsgi:application --bind 0.0.0.0:8000
```

---

**Last Updated**: January 17, 2026
**Version**: 1.0.0
**Python**: 3.9+
**Django**: 4.2.0
