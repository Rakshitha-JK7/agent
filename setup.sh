#!/bin/bash
# Setup script for Unix/Linux/macOS

echo "=========================================="
echo "VTU Student Agent - Setup Script"
echo "=========================================="

# Create directories
echo "Creating directories..."
mkdir -p input extracted output cloud_storage/student_materials logs static media sessions

# Create Python virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Setup environment
echo "Setting up environment..."
cp .env.example .env

# Django setup
echo "Setting up Django..."
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

# Create superuser
echo "Creating superuser..."
python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@vtu.local', 'admin123')
    print("Superuser created: admin / admin123")
else:
    print("Admin user already exists")
EOF

echo "=========================================="
echo "Setup completed successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your configuration"
echo "2. Run: python manage.py runserver"
echo "3. Visit: http://localhost:8000"
echo ""
