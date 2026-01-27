#!/usr/bin/env python
"""
Script to fix Gmail SMTP credentials for OTP password reset
"""

print("🔧 Gmail SMTP Authentication Error Fix")
print("=" * 50)

print("\n❌ The current Gmail credentials are not working.")
print("This usually happens when:")
print("1. The app password has expired")
print("2. Two-factor authentication settings changed")
print("3. Google account security settings were updated")

print("\n🔑 To fix this, you need to:")

print("\n1. Enable 2-factor authentication on your Gmail account:")
print("   - Go to https://myaccount.google.com/security")
print("   - Enable 2-Step Verification")

print("\n2. Generate a new App Password:")
print("   - Go to https://myaccount.google.com/apppasswords")
print("   - Select 'Mail' for the app")
print("   - Select 'Other (Custom name)' and name it 'Django App'")
print("   - Click 'Generate'")
print("   - Copy the 16-character password (without spaces)")

print("\n3. Update your .env file with the new credentials:")
print("   EMAIL_HOST_USER=your-email@gmail.com")
print("   EMAIL_HOST_PASSWORD=the-16-character-app-password")

print("\n📧 Current configuration:")
print("   EMAIL_HOST_USER = oncampusjmc@gmail.com")
print("   EMAIL_HOST_PASSWORD = [HIDDEN - needs update]")

print("\n⚠️  IMPORTANT:")
print("- Use the 16-character app password, NOT your regular Gmail password")
print("- The app password looks like: xxxx xxxx xxxx xxxx")
print("- Remove spaces when copying to .env file")

print("\n🔄 After updating .env:")
print("1. Restart the Django development server")
print("2. Try the password reset again")

print("\n📝 Alternative: Use a different email service")
print("If Gmail continues to have issues, consider:")
print("- Outlook/Hotmail SMTP")
print("- SendGrid API")
print("- Mailgun API")
print("- AWS SES")

print("\n" + "=" * 50)
print("Please generate a new app password and update the .env file.")
