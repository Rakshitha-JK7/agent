# VTU Student Agent - AI Question Bank Processor

A sophisticated AI-powered system that automatically processes PDF question banks and study notes, generates VTU-style 10-mark answers, and manages them through a cloud-enabled web interface.

## Features

✨ **Core Capabilities:**

- 📄 **PDF Processing**: Extract questions from PDF question banks and notes
- 🤖 **AI Answer Generation**: Generate comprehensive VTU-style 10-mark answers using Google Generative AI
- 📊 **Content Analysis**: Analyze and categorize questions by type, difficulty, and marks
- 🎨 **HTML Formatting**: Convert answers to professional, print-ready HTML
- ☁️ **Cloud Storage**: Upload and fetch materials from cloud storage (Firebase/AWS S3)
- 📱 **Web Interface**: Django REST API with interactive frontend
- 👥 **User Management**: Multi-user support with Django authentication

## Project Structure

```
vtu_local_agent/
├── input/                      # PDF input files
├── extracted/                  # Extracted text from PDFs
├── output/                     # Generated HTML files
├── cloud_storage/              # Local cloud storage fallback
├── agent/                      # Core agent modules
│   ├── extractor.py           # PDF text extraction
│   ├── cleaner.py             # Text cleaning & preprocessing
│   ├── analyzer.py            # Content analysis & question extraction
│   ├── generator.py           # Answer generation using Google API
│   ├── keyword_agent.py       # Keyword extraction & indexing
│   ├── formatter.py           # HTML formatting
│   └── controller.py          # Main orchestrator
├── materials/                  # Django app for materials management
│   ├── models.py              # Database models
│   ├── views.py               # API views
│   ├── serializers.py         # REST serializers
│   ├── urls.py                # URL routing
│   └── admin.py               # Django admin configuration
├── student_agent/             # Django project settings
│   ├── settings.py            # Django configuration
│   ├── urls.py                # Main URL routing
│   ├── wsgi.py                # WSGI configuration
│   └── asgi.py                # ASGI configuration
├── templates/                 # HTML templates
│   └── index.html             # Main interface
├── static/                    # Static files (CSS, JS)
├── db_insert/                 # Database import scripts
│   └── import_to_django.py   # Script to import data
├── requirements.txt           # Python dependencies
├── manage.py                  # Django management
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### 1. Prerequisites

- Python 3.9+
- pip or conda
- PostgreSQL (optional, SQLite is default)
- Firebase account (optional, local storage available)

### 2. Clone & Setup

```bash
# Navigate to project directory
cd vtu_local_agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# Required settings:
# - GOOGLE_API_KEY=AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ
# - Firebase credentials (optional)
# - Database configuration
# - Django secret key
```

### 4. Database Setup

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Create necessary directories
mkdir -p logs cloud_storage/student_materials
```

### 5. Run Server

```bash
# Development server
python manage.py runserver

# Server will be available at http://localhost:8000
# Admin panel: http://localhost:8000/admin
# API endpoint: http://localhost:8000/api/
```

## Usage

### Web Interface

1. **Upload PDF**
   - Click "Upload Question Bank" section
   - Select a PDF file
   - Optionally add a title
   - Click "Upload & Process"

2. **View Extracted Content**
   - Document type will be identified (Question Bank/Notes/Mixed)
   - View number of questions and total marks
   - Click "View Questions" to see details

3. **Generate Answers**
   - Click "Generate Answers" button
   - Wait for AI to generate VTU-style answers
   - View generation progress

4. **Format & Upload**
   - Click "Format & Review" to create HTML
   - Click "Upload to Cloud" to save to cloud storage
   - View in "Generated Materials" section

5. **Fetch from Cloud**
   - Browse "Available Study Materials"
   - Click "View" to fetch and display

### API Endpoints

#### PDF Upload

```bash
POST /api/pdfs/
GET /api/pdfs/
GET /api/pdfs/{id}/
POST /api/pdfs/{id}/process/
POST /api/pdfs/{id}/generate_answers/
POST /api/pdfs/{id}/format_and_upload/
```

#### Questions

```bash
GET /api/questions/
GET /api/questions/{id}/
```

#### Answers

```bash
GET /api/answers/
GET /api/answers/{id}/
POST /api/answers/{id}/improve/
```

#### Study Materials

```bash
GET /api/materials/
POST /api/materials/
POST /api/materials/{id}/fetch_from_cloud/
GET /api/materials/list_available/
```

### Command Line Usage

```python
from agent.controller import VTUStudentAgent

# Initialize agent
agent = VTUStudentAgent(use_cloud=True)

# Process PDF
result = agent.process_pdf('input/cn_module3.pdf')

# Generate answers
agent.generate_answers()

# Format and upload
agent.format_and_upload(title='CN Module 3')
agent.upload_to_cloud(title='CN Module 3')

# Fetch from cloud
content = agent.fetch_from_cloud('student_materials/question_bank/CN_Module_3_answers.html')
```

## Configuration

### Google API Key

```python
# In .env file
GOOGLE_API_KEY=AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ
```

### Cloud Storage Options

**Firebase (Production)**

```python
# .env
FIREBASE_PROJECT_ID=your-project
FIREBASE_PRIVATE_KEY=your-key
```

**Local Storage (Development)**

```python
# Default fallback, no configuration needed
```

**AWS S3 (Optional)**

```python
# .env
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_STORAGE_BUCKET_NAME=your-bucket
```

## Module Details

### 1. Extractor (`agent/extractor.py`)

- Extracts text from PDF pages
- Detects document type (Question Bank/Notes)
- Extracts images and metadata
- Handles multiple pages

### 2. Cleaner (`agent/cleaner.py`)

- Removes extra whitespace
- Fixes encoding issues
- Normalizes text
- Extracts questions and sections

### 3. Analyzer (`agent/analyzer.py`)

- Extracts individual questions
- Detects question type (MCQ, Short Answer, etc.)
- Extracts marks and difficulty level
- Identifies related topics
- Generates statistics

### 4. Generator (`agent/generator.py`)

- Uses Google Generative AI (Gemini)
- Generates VTU-style 10-mark answers
- Handles diagram descriptions
- Supports answer improvement via feedback

### 5. Keyword Agent (`agent/keyword_agent.py`)

- Extracts important keywords
- Creates keyword index
- Identifies technical terms
- Generates key phrases

### 6. Formatter (`agent/formatter.py`)

- Converts answers to HTML
- Applies professional styling
- Supports responsive design
- Print-friendly format

### 7. Cloud Manager (`cloud_storage/manager.py`)

- Uploads files to cloud
- Downloads from cloud
- Lists available materials
- Creates metadata files

### 8. Controller (`agent/controller.py`)

- Orchestrates all modules
- Manages workflow
- Handles sessions
- Exports data

## Database Models

### PDFUpload

- Stores uploaded PDF information
- Tracks processing status
- Counts questions
- Records metadata

### Question

- Stores extracted questions
- Records type, marks, difficulty
- Links to parent PDF
- Stores associated topics

### Answer

- Stores AI-generated answers
- Tracks approval status
- Records feedback
- Counts improvements

### StudyMaterial

- Stores formatted HTML files
- Links to PDF upload
- Tracks cloud path
- Counts views

### ProcessingSession

- Tracks processing progress
- Records timestamps
- Stores session metadata

## Advanced Features

### Answer Improvement

```python
# Improve answer based on feedback
agent.improve_answer(question_num=1, feedback="Add more explanation about TCP congestion control")
```

### Batch Processing

```python
# Generate answers for multiple questions
answers = agent.generate_batch_answers(question_list)
```

### Content Export

```python
# Export answers in different formats
text_format = agent.generator.export_answers(format='text')
json_format = agent.generator.export_answers(format='dict')
```

## Troubleshooting

### PDF Extraction Issues

- Ensure PDF is not corrupted
- Check file permissions
- Verify PDF is text-based (not scanned image)

### Answer Generation Errors

- Verify Google API key is correct
- Check internet connection
- Review question text for proper formatting

### Cloud Upload Issues

- Check Firebase credentials
- Verify bucket permissions
- Ensure network connectivity

### Database Errors

- Run migrations: `python manage.py migrate`
- Check database connection
- Verify user permissions

## Performance Tips

1. **Batch Processing**: Process multiple PDFs sequentially for better resource usage
2. **Caching**: Answers are cached after generation
3. **Indexing**: Keyword index speeds up material lookup
4. **Cloud Storage**: Use local storage for development, Firebase for production

## Security Considerations

⚠️ **Important Security Notes:**

- Change default secret key in production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Set `DEBUG=False` in production
- Use strong database passwords
- Restrict API access with authentication
- Validate all file uploads

## API Rate Limits

- Google API: Limited by quota (check console)
- Cloud Storage: Depends on provider
- Database: PostgreSQL recommended for production

## License

This project is for educational purposes.

## Support

For issues and questions:

1. Check troubleshooting section
2. Review logs in `logs/` directory
3. Check Django admin panel for data verification
4. Verify all dependencies are installed

## Future Enhancements

- [ ] Multi-language support
- [ ] Advanced diagram generation
- [ ] Student quiz functionality
- [ ] Performance analytics
- [ ] Mobile app integration
- [ ] Real-time collaboration
- [ ] Exam scheduling
- [ ] Answer templates
- [ ] Plagiarism detection

## Version History

**v1.0** (Current)

- Initial release
- PDF processing
- AI answer generation
- Cloud integration
- Django REST API
- Web interface

---

**Last Updated**: January 17, 2026
**Python Version**: 3.9+
**Django Version**: 4.2.0
