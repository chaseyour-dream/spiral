"""
Test script to verify PDF generation functionality
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from core.models import Valuation

# Check if there are any valuations
valuations = Valuation.objects.all()
print(f"Total valuations in database: {valuations.count()}")

if valuations.exists():
    print("\nValuations:")
    for val in valuations:
        print(f"  - ID: {val.id}, Client: {val.client_name}, Files: {val.files.count()}")
        print(f"    Market Rate: {val.market_rate_unit} - {val.market_rate_value}")
else:
    print("\nNo valuations found. Create one through the admin interface to test PDF generation.")

print("\nPDF generation endpoint: /valuation/valuations/<id>/generate-pdf/")
print("Make sure you're logged in as admin/staff to access this feature.")
