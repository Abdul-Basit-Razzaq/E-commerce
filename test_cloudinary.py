
import os
import django
from django.core.files.base import ContentFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from carts.models import Product

from django.conf import settings

def test_upload():
    print("Testing Image Upload...")
    print(f"CLOUDINARY_URL (env): {os.environ.get('CLOUDINARY_URL')}")
    print(f"DEFAULT_FILE_STORAGE: {getattr(settings, 'DEFAULT_FILE_STORAGE', 'Not Set')}")
    try:
        # Create a dummy image file
        content = b"fakeimagecontent"
        image_name = "test_image_debug.txt" # Using txt for simplicity, or should ideally be jpg
        
        # Create product
        p = Product(name="Debug Product", price=10.00, sku="DEBUG001")
        p.image.save(image_name, ContentFile(content))
        p.save()
        
        print(f"Product Created: {p.id}")
        print(f"Image Field URL: {p.image.url}")
        print(f"Image URL Field: {p.image_url}")
        
        if "cloudinary" in p.image.url:
            print("SUCCESS: Image URL contains 'cloudinary'")
        else:
            print("WARNING: Image URL does not seem to point to Cloudinary. Local?", p.image.url)

    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_upload()
