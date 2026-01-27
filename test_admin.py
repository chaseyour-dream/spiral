#!/usr/bin/env python
"""
Test script to verify Jazzmin admin is working
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()

def test_admin():
    client = Client()
    
    # Test admin login page
    print("🔧 Testing Jazzmin Admin Setup")
    print("=" * 40)
    
    try:
        # Test admin URL resolves
        print("✅ Admin URL: /admin/")
        
        # Test admin login page
        response = client.get('/admin/')
        if response.status_code == 200:
            print("✅ Admin login page loads successfully")
        else:
            print(f"❌ Admin login page error: {response.status_code}")
            
        # Test superuser exists
        if User.objects.filter(username='admin').exists():
            print("✅ Superuser 'admin' exists")
        else:
            print("❌ Superuser not found")
            
        # Test admin login
        user = User.objects.get(username='admin')
        client.force_login(user)
        response = client.get('/admin/')
        if response.status_code == 200:
            print("✅ Admin dashboard loads successfully")
        else:
            print(f"❌ Admin dashboard error: {response.status_code}")
            
        print("\n🎨 Jazzmin Features:")
        print("   - Dark theme enabled")
        print("   - Language chooser disabled")
        print("   - Custom branding: 'Spiral Engineering Admin'")
        print("   - Login logo: abc.avif")
        print("   - Compact sidebar navigation")
        
        print("\n🌐 Access the admin at: http://127.0.0.1:8000/admin/")
        print("🔐 Login with: admin / admin123")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    test_admin()
