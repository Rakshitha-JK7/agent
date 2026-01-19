@echo off
REM Setup script for Windows

echo ==========================================
echo VTU Student Agent - Setup Script for Windows
echo ==========================================

REM Create directories
echo Creating directories...
if not exist "input" mkdir input
if not exist "extracted" mkdir extracted
if not exist "output" mkdir output
if not exist "cloud_storage\student_materials" mkdir cloud_storage\student_materials
if not exist "logs" mkdir logs
if not exist "static" mkdir static
if not exist "media" mkdir media
if not exist "sessions" mkdir sessions

REM Create Python virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Setup environment
echo Setting up environment...
copy .env.example .env

REM Django setup
echo Setting up Django...
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

REM Create superuser
echo Creating superuser...
python manage.py shell < setup_superuser.py

echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env with your configuration
echo 2. Run: python manage.py runserver
echo 3. Visit: http://localhost:8000
echo.
pause
