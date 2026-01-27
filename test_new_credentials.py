#!/usr/bin/env python
"""
Test the new Gmail credentials directly
"""
import os
import django

# Load environment variables directly
os.environ['EMAIL_HOST_USER'] = 'oncampusjmc@gmail.com'
os.environ['EMAIL_HOST_PASSWORD'] = 'qzrsjsderpdbskhp'

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_new_credentials():
    try:
        print("🔧 Testing New Gmail Credentials")
        print("=" * 50)
        
        print(f"📧 Email: {settings.EMAIL_HOST_USER}")
        print(f"🔑 Password: {'*' * len(settings.EMAIL_HOST_PASSWORD)}")
        print(f"🌐 Host: {settings.EMAIL_HOST}")
        print(f"🔌 Port: {settings.EMAIL_PORT}")
        print(f"🔒 TLS: {settings.EMAIL_USE_TLS}")
        
        print("\n📤 Sending test email...")
        
        send_mail(
            subject='Test - New Credentials Working',
            message='''
This is a test email to verify the new Gmail credentials are working.

If you receive this email, the OTP password reset system should now work properly.

Best regards,
Spiral Engineering & Educational Consultancy Pvt. Ltd.
            ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['pariwartanpaudel@gmail.com'],
            fail_silently=False,
        )
        
        print("✅ Test email sent successfully!")
        print("🎉 New Gmail credentials are working!")
        print("\n🔄 Please restart the Django server:")
        print("1. Stop the current server (Ctrl+C)")
        print("2. Run: python manage.py runserver")
        print("3. Try the OTP password reset again")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔍 Troubleshooting:")
        print("1. Verify the app password is correct")
        print("2. Make sure 2-factor authentication is enabled")
        print("3. Check if 'Less secure app access' is allowed")
        print("4. Try generating a new app password")

if __name__ == '__main__':
    test_new_credentials()
