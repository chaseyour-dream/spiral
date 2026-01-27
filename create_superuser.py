#!/usr/bin/env python
"""
Script to create Django superuser for Jazzmin admin
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command

User = get_user_model()

def create_superuser():
    try:
        # Check if superuser already exists
        if User.objects.filter(username='admin').exists():
            print("👤 Superuser 'admin' already exists!")
            return
        
        # Create superuser
        User.objects.create_superuser(
            username='admin',
            email='admin@spiralengineering.com',
            password='admin123'
        )
        
        print("✅ Superuser created successfully!")
        print("🔐 Login credentials:")
        print("   Username: admin")
        print("   Password: admin123")
        print("   Email: admin@spiralengineering.com")
        print("\n🌐 Admin URL: http://127.0.0.1:8000/admin/")
        
    except Exception as e:
        print(f"❌ Error creating superuser: {e}")

if __name__ == '__main__':
    create_superuser()
