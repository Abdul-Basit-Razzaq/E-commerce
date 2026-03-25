"""
Simple test to upload a file and see what URL is generated
"""
import os
import sys
import django
from pathlib import Path
from io import BytesIO
from PIL import Image

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.storage import default_storage
from carts.models import Product, ProductCategory

# Create test image
def create_test_image(size=(400, 300), color='red'):
    image = Image.new('RGB', size, color=color)
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer

print("=" * 70)
print("Testing file storage backend")
print("=" * 70)
print(f"Storage backend: {default_storage.__class__}")
print(f"Storage backend path: {default_storage.__class__.__module__}")

# Test saving a file directly with the storage backend
test_image = create_test_image()
filename = default_storage.save('test_direct_storage.jpg', test_image)
url = default_storage.url(filename)

print(f"\nDirect storage test:")
print(f"Saved filename: {filename}")
print(f"URL: {url}")

# Check if file exists
exists = default_storage.exists(filename)
print(f"File exists in storage: {exists}")

# Get file size
if exists:
    size = default_storage.size(filename)
    print(f"File size: {size} bytes")

# Clean up
default_storage.delete(filename)
print(f"File deleted from storage")

# Now test with Product model
print("\n" + "=" * 70)
print("Testing with Product model")
print("=" * 70)

category, _ = ProductCategory.objects.get_or_create(
    slug='test-storage',
    defaults={'name': 'Test Storage'}
)

test_image2 = create_test_image(color='blue')
uploaded_file = SimpleUploadedFile(
    'product_storage_test.jpg',
    test_image2.read(),
    content_type='image/jpeg'
)

product = Product.objects.create(
    name='Storage Test Product',
    slug='storage-test-product',
    sku='STORE-TEST-001',
    category=category,
    price=29.99,
    stock=10,
    image=uploaded_file
)

print(f"Product created: {product.name}")
print(f"Image name: {product.image.name}")
print(f"Image URL: {product.image.url}")
print(f"Image URL type: {type(product.image.url)}")
print(f"Has 'cloudinary' in URL: {'cloudinary' in str(product.image.url)}")
print(f"Has 'res.cloudinary.com' in URL: {'res.cloudinary.com' in str(product.image.url)}")

# Check the actual file object
print(f"\nImage field details:")
print(f"Image field class: {product.image.__class__}")
print(f"Image storage class: {product.image.storage.__class__}")

# Try to get the actual Cloudinary URL
if hasattr(product.image, 'url'):
    full_url = product.image.url
    print(f"Full URL property: {full_url}")

# Cleanup
product.delete()
print(f"\nProduct deleted")
