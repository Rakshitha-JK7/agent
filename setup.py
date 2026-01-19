"""
Setup and initialization script for VTU Student Agent
Run this script once to set up the entire system
"""

import os
import sys
import subprocess
from pathlib import Path
import shutil

PROJECT_ROOT = Path(__file__).parent


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        'input',
        'extracted',
        'output',
        'cloud_storage/student_materials',
        'logs',
        'static',
        'media',
        'sessions',
        'materials/migrations',
    ]
    
    for directory in directories:
        dir_path = PROJECT_ROOT / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}")


def install_dependencies():
    """Install Python dependencies"""
    print_header("Installing Python Dependencies")
    
    requirements_file = PROJECT_ROOT / 'requirements.txt'
    
    if requirements_file.exists():
        print("Installing packages from requirements.txt...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)])
        print("✓ Dependencies installed successfully")
    else:
        print("⚠ requirements.txt not found")


def setup_django():
    """Setup Django project"""
    print_header("Setting Up Django")
    
    os.chdir(PROJECT_ROOT)
    
    # Create migrations
    print("Creating migrations...")
    subprocess.check_call([sys.executable, 'manage.py', 'makemigrations'])
    print("✓ Migrations created")
    
    # Apply migrations
    print("\nApplying migrations...")
    subprocess.check_call([sys.executable, 'manage.py', 'migrate'])
    print("✓ Migrations applied")
    
    # Collect static files
    print("\nCollecting static files...")
    subprocess.check_call([sys.executable, 'manage.py', 'collectstatic', '--noinput'])
    print("✓ Static files collected")


def create_superuser():
    """Create Django superuser"""
    print_header("Creating Superuser")
    
    os.chdir(PROJECT_ROOT)
    
    print("Creating default admin user...")
    try:
        from django.contrib.auth.models import User
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@vtu.local', 'admin123')
            print("✓ Superuser created (username: admin, password: admin123)")
            print("  ⚠ Change password in production!")
        else:
            print("✓ Admin user already exists")
    except Exception as e:
        print(f"Note: Superuser creation skipped (run 'python manage.py createsuperuser')")


def setup_env_file():
    """Setup environment file"""
    print_header("Setting Up Environment Variables")
    
    env_file = PROJECT_ROOT / '.env'
    env_example = PROJECT_ROOT / '.env.example'
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("✓ Created .env file from .env.example")
        print("  Please edit .env with your configuration")
    elif env_file.exists():
        print("✓ .env file already exists")
    else:
        print("⚠ No .env file found. Creating default...")
        default_env = """SECRET_KEY=django-insecure-your-secret-key-change-this
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

GOOGLE_API_KEY=AIzaSyCJNMWF4MH4C38LbbkT3z2d1yxrxvMWNoQ

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
"""
        env_file.write_text(default_env)
        print("✓ Created default .env file")


def create_fixtures():
    """Create sample data fixtures"""
    print_header("Creating Sample Data")
    
    fixture_file = PROJECT_ROOT / 'materials/fixtures/sample_data.json'
    fixture_file.parent.mkdir(parents=True, exist_ok=True)
    
    sample_data = """[
  {
    "model": "auth.user",
    "pk": 1,
    "fields": {
      "username": "testuser",
      "email": "test@vtu.local",
      "first_name": "Test",
      "last_name": "User",
      "password": "pbkdf2_sha256$260000$salt$hash",
      "is_active": true,
      "is_staff": false,
      "is_superuser": false
    }
  }
]
"""
    fixture_file.write_text(sample_data)
    print("✓ Sample data fixture created")


def print_next_steps():
    """Print next steps"""
    print_header("Setup Complete!")
    
    print("""
Next Steps:
-----------

1. Edit Configuration:
   - Edit .env file with your settings
   - Update GOOGLE_API_KEY if needed
   - Configure Firebase credentials (optional)

2. Start Development Server:
   python manage.py runserver

3. Access the Application:
   - Web Interface: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin
   - API Endpoint: http://localhost:8000/api/

4. Login Credentials:
   - Username: admin
   - Password: admin123
   ⚠ Change password immediately!

5. Upload a PDF:
   - Place your PDF in the input/ folder
   - Use the web interface to upload and process

6. Documentation:
   - See README.md for detailed information
   - See quickstart.py for API examples

Troubleshooting:
----------------
- If you encounter issues, check logs/ directory
- Review Django admin panel for data verification
- Ensure all dependencies are installed correctly

Support:
--------
For more information, see README.md
""")


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("  VTU Student Agent - Setup & Installation")
    print("  Version 1.0.0")
    print("="*60)
    
    try:
        # Step 1: Create directories
        create_directories()
        
        # Step 2: Setup environment
        setup_env_file()
        
        # Step 3: Install dependencies
        print_header("Dependencies")
        print("Note: Install dependencies manually or run:")
        print("  pip install -r requirements.txt")
        
        # Step 4: Setup Django
        print_header("Django Setup")
        print("\nNote: Run the following commands manually:")
        print("  python manage.py makemigrations")
        print("  python manage.py migrate")
        print("  python manage.py createsuperuser")
        print("  python manage.py collectstatic")
        
        # Step 5: Print next steps
        print_next_steps()
        
    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Ensure Python 3.9+ is installed")
        print("  2. Check your internet connection")
        print("  3. Try running setup commands manually")
        sys.exit(1)


if __name__ == '__main__':
    main()
