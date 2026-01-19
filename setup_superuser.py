"""
Initialize Django and create superuser
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_agent.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@vtu.local', 'admin123')
    print("✓ Superuser created: admin / admin123")
    print("⚠ Change password in production!")
else:
    print("✓ Admin user already exists")
