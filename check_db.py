import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spiral_consultancy.settings')
django.setup()

from core.models import ValuationFile

# Check all files
print("=== All ValuationFile Records ===")
files = ValuationFile.objects.all().order_by('-id')

for f in files:
    print(f"\nID: {f.id}")
    print(f"file_name: {f.file_name}")
    print(f"file_type: {f.file_type}")
    print(f"file path: {f.file.name if f.file else 'No file'}")
    print(f"file URL: {f.file.url if f.file else 'No file'}")
    print(f"client_name: {f.client_name}")
    print("-" * 50)

print(f"\nTotal files: {files.count()}")
