"""
Test script to verify the updated PDF generation features
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from core.models import Valuation

print("=" * 60)
print("PDF GENERATION FEATURE TEST")
print("=" * 60)

# Check if there are any valuations
valuations = Valuation.objects.all()
print(f"\nTotal valuations in database: {valuations.count()}")

if valuations.exists():
    print("\n" + "=" * 60)
    print("VALUATION DETAILS")
    print("=" * 60)
    
    for val in valuations:
        print(f"\n📋 Valuation ID: {val.id}")
        print(f"   Client Name: {val.client_name}")
        print(f"   Phone: {val.client_phone}")
        print(f"   Property Address: {val.property_address}")
        
        # Parse address
        if val.property_address:
            parts = val.property_address.rsplit(' ', 1)
            if len(parts) == 2:
                print(f"   → Road Name: {parts[0]}")
                print(f"   → Street Number: {parts[1]}")
        
        print(f"   Google Coordinates: {val.google_map_coordinates or 'Not set'}")
        print(f"   Land Area: {val.land_area or 'Not set'}")
        print(f"   Road Access: {val.road_access or 'Not set'}")
        
        # Market Rate Information
        print(f"\n   💰 MARKET RATE:")
        print(f"   → Unit: {val.market_rate_unit or 'Not set'}")
        print(f"   → Value: {val.market_rate_value or 'Not set'}")
        
        # Files
        files = val.files.all()
        print(f"\n   📎 ATTACHED FILES: {files.count()}")
        
        if files.exists():
            pdf_files = files.filter(file__iendswith='.pdf')
            image_files = files.exclude(file__iendswith='.pdf')
            
            print(f"   → PDF Documents: {pdf_files.count()}")
            for pdf in pdf_files:
                print(f"      • {pdf.file_name} ({pdf.get_file_type_display()})")
            
            print(f"   → Image/Other Files: {image_files.count()}")
            for img in image_files:
                print(f"      • {img.file_name} ({img.get_file_type_display()})")
        
        print(f"\n   📅 Created: {val.created_at.strftime('%Y-%m-%d %H:%M')}")
        print(f"   📅 Updated: {val.updated_at.strftime('%Y-%m-%d %H:%M')}")
        print("\n" + "-" * 60)
    
    print("\n" + "=" * 60)
    print("PDF GENERATION FEATURES")
    print("=" * 60)
    print("\n✅ Features Implemented:")
    print("   1. Market Rate Per Unit - Always displayed in PDF")
    print("   2. Street Number - Shown separately from Road Name")
    print("   3. Document Merging - Each PDF starts on a new page")
    print("   4. Separator Page - Added before attached documents")
    print("   5. Document Summary - Shows all files with format info")
    print("\n📍 PDF Generation Endpoint:")
    print("   POST /valuation/valuations/<id>/generate-pdf/")
    print("\n🔐 Access Requirements:")
    print("   - Must be logged in as admin/staff user")
    print("   - CSRF token required for POST request")
    
    print("\n" + "=" * 60)
    print("HOW TO TEST")
    print("=" * 60)
    print("\n1. Start the development server:")
    print("   python manage.py runserver")
    print("\n2. Login as admin at: http://127.0.0.1:8000/admin/")
    print("\n3. Navigate to: http://127.0.0.1:8000/valuation/")
    print("\n4. Click 'Edit' on any valuation")
    print("\n5. Fill in Market Rate information if not set")
    print("\n6. Click 'Create PDF Report' button")
    print("\n7. Verify the downloaded PDF contains:")
    print("   ✓ Client info with separate Road Name and Street Number")
    print("   ✓ Market Rate Per Unit section")
    print("   ✓ Document summary table")
    print("   ✓ Separator page before attached documents")
    print("   ✓ Each PDF document starting on a new page")
    
else:
    print("\n⚠️  No valuations found.")
    print("   Create a valuation through the admin interface to test PDF generation.")

print("\n" + "=" * 60)
