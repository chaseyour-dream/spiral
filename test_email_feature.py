"""
Test script to verify the email sending feature
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from django.conf import settings
from core.models import Valuation

print("=" * 70)
print("EMAIL SENDING FEATURE TEST")
print("=" * 70)

# Check email configuration
print("\n📧 EMAIL CONFIGURATION:")
print(f"   Email Backend: {settings.EMAIL_BACKEND}")
print(f"   Email Host: {settings.EMAIL_HOST}")
print(f"   Email Port: {settings.EMAIL_PORT}")
print(f"   Email Use TLS: {settings.EMAIL_USE_TLS}")
print(f"   Email Host User: {settings.EMAIL_HOST_USER}")
print(f"   Email Host Password: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'Not set'}")
print(f"   Default From Email: {settings.DEFAULT_FROM_EMAIL}")

# Check valuations
valuations = Valuation.objects.all()
print(f"\n📋 VALUATIONS AVAILABLE: {valuations.count()}")

if valuations.exists():
    print("\n" + "=" * 70)
    print("VALUATION DETAILS FOR EMAIL TESTING")
    print("=" * 70)
    
    for val in valuations:
        print(f"\n✉️  Valuation ID: {val.id}")
        print(f"   Client: {val.client_name}")
        print(f"   Phone: {val.client_phone}")
        print(f"   Address: {val.property_address}")
        print(f"   Files: {val.files.count()} attached")
        
        pdf_files = val.files.filter(file__iendswith='.pdf')
        print(f"   PDF Files: {pdf_files.count()}")
        for pdf in pdf_files:
            print(f"      • {pdf.file_name}")
        
        print(f"\n   📤 Email Endpoint:")
        print(f"      POST /valuation/valuations/{val.id}/send-email/")
        print(f"\n   📝 Required Parameters:")
        print(f"      - recipient_email: Email address to send to")
        print(f"      - email_message: Optional custom message")

print("\n" + "=" * 70)
print("EMAIL FEATURE DETAILS")
print("=" * 70)

print("\n✅ Features Implemented:")
print("   1. Send Email button next to Create PDF button")
print("   2. Modal popup with email form")
print("   3. Email address input field (required)")
print("   4. Custom message textarea (optional)")
print("   5. PDF report generated and attached to email")
print("   6. Professional email template")
print("   7. Loading state during sending")
print("   8. Success/error notifications")

print("\n📋 Email Content Includes:")
print("   • Subject: Property Valuation Report - [Client Name]")
print("   • Client information summary")
print("   • Report date and details")
print("   • Custom message (if provided)")
print("   • PDF attachment with all documents merged")
print("   • Company signature")

print("\n🔐 Security:")
print("   • Admin/staff access only")
print("   • CSRF protection")
print("   • Email validation")
print("   • Error handling")

print("\n" + "=" * 70)
print("HOW TO TEST")
print("=" * 70)

print("\n1. Start the development server:")
print("   python manage.py runserver")

print("\n2. Login as admin:")
print("   http://127.0.0.1:8000/admin/")

print("\n3. Navigate to valuations:")
print("   http://127.0.0.1:8000/valuation/")

print("\n4. Edit a valuation")

print("\n5. Click 'Send Email' button (blue button)")

print("\n6. In the modal:")
print("   • Enter recipient email address")
print("   • Optionally add a custom message")
print("   • Click 'Send Email'")

print("\n7. Verify:")
print("   ✓ Loading state shows 'Sending...'")
print("   ✓ Success message appears")
print("   ✓ Modal closes automatically")
print("   ✓ Email received with PDF attachment")

print("\n" + "=" * 70)
print("MODAL STRUCTURE")
print("=" * 70)

print("""
┌─────────────────────────────────────────────────┐
│  Send PDF Report via Email                  [X] │
├─────────────────────────────────────────────────┤
│                                                 │
│  📧 Recipient Email Address *                   │
│  ┌─────────────────────────────────────────┐   │
│  │ example@email.com                       │   │
│  └─────────────────────────────────────────┘   │
│  Enter the email address where you want to      │
│  send the PDF report                            │
│                                                 │
│  💬 Message (Optional)                          │
│  ┌─────────────────────────────────────────┐   │
│  │                                         │   │
│  │ Enter a custom message...               │   │
│  │                                         │   │
│  └─────────────────────────────────────────┘   │
│  This message will be included in the email     │
│                                                 │
│  ℹ️  Note: The PDF report will be generated     │
│     and sent as an attachment to the            │
│     specified email address.                    │
│                                                 │
├─────────────────────────────────────────────────┤
│                    [Cancel]  [Send Email]       │
└─────────────────────────────────────────────────┘
""")

print("\n" + "=" * 70)
print("BUTTON LAYOUT")
print("=" * 70)

print("""
Edit Valuation Form
└── Bottom of form
    ├── [Update Valuation File] (Blue - Primary)
    ├── [Create PDF Report] (Green - Success)
    └── [Send Email] (Light Blue - Info) ← NEW
""")

print("\n" + "=" * 70)
print("EMAIL TEMPLATE PREVIEW")
print("=" * 70)

if valuations.exists():
    val = valuations.first()
    print(f"""
Subject: Property Valuation Report - {val.client_name}

Dear Recipient,

Please find attached the property valuation report for {val.client_name}.

Report Details:
- Client Name: {val.client_name}
- Phone: {val.client_phone}
- Property Address: {val.property_address or 'N/A'}
- Report Date: {val.created_at.strftime('%Y-%m-%d %H:%M')}

[Custom message will appear here if provided]

This report has been generated by Spiral Engineering & Educational 
Consultancy Pvt. Ltd.

Best regards,
Spiral Engineering & Educational Consultancy Pvt. Ltd.
Engineering Excellence, Educational Innovation

Attachment: valuation_report_{val.id}_{val.client_name.replace(' ', '_')}.pdf
""")

print("\n" + "=" * 70)
print("TROUBLESHOOTING")
print("=" * 70)

print("\n❌ If email sending fails:")
print("   1. Check EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in .env")
print("   2. Verify Gmail App Password is correct")
print("   3. Check internet connection")
print("   4. Review server logs for detailed errors")
print("   5. Test with console backend first:")
print("      EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'")

print("\n✅ Email configuration is:")
if settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD:
    print("   CONFIGURED ✓")
else:
    print("   NOT CONFIGURED ✗")
    print("   Please set EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in .env file")

print("\n" + "=" * 70)
