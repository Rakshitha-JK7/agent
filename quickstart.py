"""
Quick start guide for VTU Student Agent
"""

# Step 1: Install dependencies
# pip install -r requirements.txt

# Step 2: Configure environment
# cp .env.example .env
# Edit .env with your settings

# Step 3: Setup database
# python manage.py makemigrations
# python manage.py migrate
# python manage.py createsuperuser

# Step 4: Run development server
# python manage.py runserver

# Step 5: Open browser
# Navigate to http://localhost:8000

# QUICK API EXAMPLES:

import requests
import json

BASE_URL = 'http://localhost:8000/api'

# Login (if authentication required)
auth_headers = {
    'Authorization': 'Bearer your-token-here'
}

# Upload PDF
def upload_pdf(pdf_file_path, title):
    with open(pdf_file_path, 'rb') as f:
        files = {'file': f}
        data = {'title': title}
        response = requests.post(f'{BASE_URL}/pdfs/', files=files, data=data, headers=auth_headers)
    return response.json()

# Process PDF
def process_pdf(pdf_id):
    response = requests.post(f'{BASE_URL}/pdfs/{pdf_id}/process/', headers=auth_headers)
    return response.json()

# Generate Answers
def generate_answers(pdf_id):
    response = requests.post(f'{BASE_URL}/pdfs/{pdf_id}/generate_answers/', headers=auth_headers)
    return response.json()

# Format and Upload
def format_and_upload(pdf_id, title, is_public=False):
    data = {'title': title, 'is_public': is_public}
    response = requests.post(
        f'{BASE_URL}/pdfs/{pdf_id}/format_and_upload/',
        json=data,
        headers=auth_headers
    )
    return response.json()

# Get Questions
def get_questions(pdf_id):
    response = requests.get(f'{BASE_URL}/questions/?pdf_upload={pdf_id}', headers=auth_headers)
    return response.json()

# Get Materials
def get_materials():
    response = requests.get(f'{BASE_URL}/materials/', headers=auth_headers)
    return response.json()

# Fetch from Cloud
def fetch_from_cloud(material_id):
    response = requests.post(
        f'{BASE_URL}/materials/{material_id}/fetch_from_cloud/',
        headers=auth_headers
    )
    return response.json()

# Example workflow:
if __name__ == '__main__':
    print("VTU Student Agent - Quick Start")
    print("=" * 50)
    
    # 1. Upload
    print("1. Uploading PDF...")
    result = upload_pdf('input/cn_module3.pdf', 'Computer Networks Module 3')
    pdf_id = result.get('id')
    print(f"   PDF ID: {pdf_id}")
    
    # 2. Process
    print("\n2. Processing PDF...")
    result = process_pdf(pdf_id)
    print(f"   Questions: {result.get('questions_count')}")
    print(f"   Type: {result.get('document_type')}")
    
    # 3. Generate Answers
    print("\n3. Generating Answers...")
    result = generate_answers(pdf_id)
    print(f"   Generated: {result.get('successful_answers')}")
    
    # 4. Format and Upload
    print("\n4. Formatting and Uploading...")
    result = format_and_upload(pdf_id, 'CN Module 3 Answers')
    print(f"   Cloud Path: {result.get('cloud_path')}")
    
    # 5. Get Materials
    print("\n5. Fetching Materials...")
    result = get_materials()
    print(f"   Total Materials: {len(result.get('results', []))}")
    
    print("\n" + "=" * 50)
    print("Workflow completed!")
