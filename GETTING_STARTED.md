# 🚀 VTU Student Agent - Getting Started Guide

## Quick Start (5 minutes)

### Prerequisites

- Python 3.9+ installed
- PDF file with questions
- Google API Key (already provided)

### Installation

#### Windows Users:

```cmd
1. Open Command Prompt in project folder
2. Run: setup.bat
3. Wait for installation to complete
4. Run: python manage.py runserver
5. Open: http://localhost:8000
```

#### macOS/Linux Users:

```bash
1. Open Terminal in project folder
2. Run: bash setup.sh
3. Wait for installation to complete
4. Run: python manage.py runserver
5. Open: http://localhost:8000
```

### Login Credentials

- **Username**: admin
- **Password**: admin123
- ⚠️ Change password after first login!

---

## 🎯 First Steps

### Step 1: Upload Your First PDF

1. Go to "Upload Question Bank" section
2. Click "Select PDF File"
3. Choose your question bank PDF
4. (Optional) Add a title
5. Click "Upload & Process"
6. Wait for processing (shows real-time status)

### Step 2: Review Extracted Questions

- See how many questions were found
- View question types and marks
- Click "View Questions" to see details

### Step 3: Generate Answers

1. Click "Generate Answers" button
2. Wait for AI to process (varies by count)
3. System creates VTU-style answers automatically
4. Each answer includes key points and structure

### Step 4: Review & Format

1. Click "Format & Review"
2. Answers convert to professional HTML
3. Preview the formatted document
4. Check styling and layout

### Step 5: Upload to Cloud

1. Click "Upload to Cloud"
2. Material saved to storage
3. View in "Generated Materials" section
4. Can be accessed from anywhere

### Step 6: Share & Download

1. Materials available in cloud
2. Click "View" to display
3. Use browser's Print function to save as PDF
4. Share link with others if set as public

---

## 📁 Project Folder Structure

```
vtu_local_agent/
├── input/           ← Put your PDFs here
├── output/          ← Generated HTML files
├── agent/           ← AI modules (don't edit)
├── materials/       ← Django app (API)
├── templates/       ← Web interface (index.html)
├── manage.py        ← Django command
├── requirements.txt ← Dependencies
└── .env            ← Configuration
```

---

## 🔧 Configuration

### Edit .env File

```ini
# Already set with defaults, but you can customize:

# Change Django secret (production only)
SECRET_KEY=your-secret-key

# Set debug mode
DEBUG=True  # Set to False in production

# Google API (already configured)
GOOGLE_API_KEY=AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ
```

---

## 🎨 Web Interface Features

### Dashboard

- Real-time processing status
- Progress indicators
- Success/error messages
- Statistics display

### Upload Section

- Drag-and-drop support
- File validation
- Title input
- Processing status

### Content Management

- Question extraction display
- Answer generation
- HTML formatting
- Cloud upload

### Material Browser

- View generated materials
- Search functionality
- Cloud storage browser
- View counter

---

## 💡 Pro Tips

### 1. **Question Bank Format**

Use PDFs with clearly formatted questions:

```
Q.1 What is TCP?
...answer points...

Q.2 Explain congestion control.
...more points...
```

### 2. **Batch Processing**

You can upload multiple PDFs:

1. Upload first PDF
2. Generate answers
3. Upload to cloud
4. Then upload next PDF
5. Repeat process

### 3. **Answer Improvement**

Found an answer isn't complete?

1. Click on the question
2. Provide specific feedback
3. Click "Improve"
4. AI regenerates with your input

### 4. **Sharing Materials**

To share generated content:

1. Click "Upload to Cloud"
2. Set "is_public" to true
3. Share the cloud path with others
4. They can fetch and view

### 5. **Offline Access**

Download HTML files locally:

1. Click "View" on any material
2. Use browser Print function
3. Save as PDF
4. Or download HTML directly

---

## 🔍 Troubleshooting

### Issue: "Port 8000 is in use"

```bash
# Try different port:
python manage.py runserver 8001
# Then access http://localhost:8001
```

### Issue: "PDF not processing"

1. Check if PDF is text-based (not scanned)
2. Verify PDF is not corrupted
3. Try with sample PDF first
4. Check file size

### Issue: "API connection error"

1. Check internet connection
2. Verify Google API key in .env
3. Check API quota in Google Cloud Console
4. Wait a moment and retry

### Issue: "Database error"

```bash
# Reset database:
python manage.py migrate
python manage.py createsuperuser
```

### Issue: "Static files not loading"

```bash
# Collect static files:
python manage.py collectstatic
```

---

## 📊 Understanding the System

### Processing Pipeline

```
Your PDF
    ↓
Extractor (reads text)
    ↓
Cleaner (fixes format)
    ↓
Analyzer (finds questions)
    ↓
Generator (creates answers)
    ↓
Formatter (creates HTML)
    ↓
Cloud Manager (uploads)
    ↓
Your answer HTML
```

### Answer Quality

The AI generates answers based on:

- Question text
- Marks (10 marks = comprehensive)
- Question type (MCQ/Short/Long)
- Topics identified
- VTU syllabus standards

---

## 🌐 Web Interface Overview

### Main Screen Sections

#### Top Left: Upload Box

- Upload PDFs
- See processing status
- View real-time progress

#### Top Right: Content Info

- Document type (Question Bank/Notes)
- Questions found
- Total marks
- View questions button

#### Bottom: Generated Materials

- Your created materials
- Number of views
- Download/view options

#### Cloud Materials

- Materials in cloud
- Public/shared materials
- Search and filter

---

## 📱 Mobile Access

The system works on mobile browsers:

1. Access http://yourserver:8000 from phone
2. Interface adapts to screen size
3. Upload and process normally
4. View materials on mobile
5. Share links with others

---

## 🔐 Security Reminders

⚠️ **Important:**

- Change default admin password
- Don't commit .env to version control
- Set DEBUG=False in production
- Use HTTPS in production
- Backup database regularly

---

## 📞 Need Help?

### Check Documentation

- **README.md** - Full project documentation
- **DOCUMENTATION.md** - Complete API docs
- **quickstart.py** - Code examples

### Common Commands

```bash
# Start server
python manage.py runserver

# Check database
python manage.py shell

# Create backup
python manage.py dumpdata > backup.json

# Reset database
python manage.py migrate --reset
```

### Check Logs

```bash
# View logs
cat logs/django.log

# Follow logs
tail -f logs/django.log
```

---

## 🎓 Example Workflow

### Complete Example:

```
1. Have a PDF: "CN_Questions.pdf"
2. Open http://localhost:8000
3. Login with admin / admin123
4. Upload "CN_Questions.pdf"
5. Wait for processing (shows: "15 questions found")
6. Click "Generate Answers"
7. Wait for generation (AI creates 15 answers)
8. Review in "Generated Materials"
9. Click "Format & Review"
10. Click "Upload to Cloud"
11. Share link with classmates
12. They can view from any device
```

---

## 🚀 Next Steps

1. **Customize Settings** → Edit .env
2. **Add Your PDFs** → Place in input/
3. **Generate Content** → Process PDFs
4. **Setup Cloud** → Configure Firebase (optional)
5. **Deploy** → Use production settings
6. **Share** → Make materials public
7. **Monitor** → Check analytics

---

## 💻 Command Cheat Sheet

```bash
# Activate environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Run server
python manage.py runserver

# Create admin
python manage.py createsuperuser

# Database
python manage.py migrate      # Apply migrations
python manage.py makemigrations # Create migrations

# Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic

# Backup data
python manage.py dumpdata > backup.json

# Restore data
python manage.py loaddata backup.json
```

---

## 📈 Performance Tips

- Process PDFs sequentially
- Don't upload huge PDFs (100+ pages)
- Regular database cleanup
- Clear old sessions
- Archive completed materials
- Monitor disk space

---

## 🎉 You're Ready!

Your VTU Student Agent is now ready to use. Start by:

1. Uploading your first PDF
2. Generating answers
3. Reviewing results
4. Uploading to cloud
5. Sharing with others

**Happy Learning! 📚**

---

**Version**: 1.0.0  
**Last Updated**: January 17, 2026  
**Support**: Check README.md and DOCUMENTATION.md
