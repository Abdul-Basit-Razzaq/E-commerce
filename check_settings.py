import os
import sys
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.conf import settings

print("=" * 60)
print("Django Settings Check")
print("=" * 60)
print(f"DEFAULT_FILE_STORAGE: {settings.DEFAULT_FILE_STORAGE}")
print(f"CLOUDINARY_STORAGE: {getattr(settings, 'CLOUDINARY_STORAGE', 'Not set')}")
print(f"MEDIA_URL: {settings.MEDIA_URL}")
print(f"CLOUDINARY_URL set: {bool(os.getenv('CLOUDINARY_URL'))}")
