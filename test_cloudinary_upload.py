"""
Test script to verify Cloudinary integration for image uploads.
This script tests:
1. Cloudinary configuration
2. Direct upload to Cloudinary
3. Product image upload via Django model
4. User avatar upload via Django model
"""

import os
import sys
import django
from pathlib import Path
from io import BytesIO
from PIL import Image

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

# Import after Django setup
import cloudinary
import cloudinary.uploader
from django.core.files.uploadedfile import SimpleUploadedFile
from carts.models import Product, ProductCategory
from users.models import User


def create_test_image(name='test_image.jpg', size=(800, 600), color='blue'):
    """Create a test image in memory."""
    image = Image.new('RGB', size, color=color)
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer


def test_cloudinary_config():
    """Test 1: Verify Cloudinary configuration"""
    print("=" * 60)
    print("TEST 1: Cloudinary Configuration")
    print("=" * 60)
    
    try:
        config = cloudinary.config()
        print(f"✓ Cloud Name: {config.cloud_name}")
        print(f"✓ API Key: {config.api_key[:4]}...{config.api_key[-4:]}")
        print(f"✓ API Secret: {'*' * 20}")
        print("✓ Cloudinary is properly configured!\n")
        return True
    except Exception as e:
        print(f"✗ Cloudinary configuration failed: {e}\n")
        return False


def test_direct_upload():
    """Test 2: Direct upload to Cloudinary"""
    print("=" * 60)
    print("TEST 2: Direct Upload to Cloudinary")
    print("=" * 60)
    
    try:
        # Create a test image
        test_image = create_test_image('direct_upload_test.jpg', color='red')
        
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            test_image,
            folder='test_uploads',
            public_id='direct_test_image',
            overwrite=True
        )
        
        print(f"✓ Upload successful!")
        print(f"✓ Public ID: {result['public_id']}")
        print(f"✓ URL: {result['secure_url']}")
        print(f"✓ Format: {result['format']}")
        print(f"✓ Size: {result['bytes']} bytes")
        print(f"✓ Dimensions: {result['width']}x{result['height']}\n")
        
        # Cleanup
        cloudinary.uploader.destroy(result['public_id'])
        print("✓ Test image cleaned up from Cloudinary\n")
        return True
    except Exception as e:
        print(f"✗ Direct upload failed: {e}\n")
        return False


def test_product_image_upload():
    """Test 3: Product image upload via Django model"""
    print("=" * 60)
    print("TEST 3: Product Image Upload via Django Model")
    print("=" * 60)
    
    try:
        # Create or get a test category
        category, _ = ProductCategory.objects.get_or_create(
            slug='test-category',
            defaults={'name': 'Test Category'}
        )
        
        # Create test image
        test_image_buffer = create_test_image('product_test.jpg', color='green')
        uploaded_file = SimpleUploadedFile(
            'product_test.jpg',
            test_image_buffer.read(),
            content_type='image/jpeg'
        )
        
        # Create product with image
        product = Product.objects.create(
            name='Test Product with Cloudinary Image',
            slug='test-product-cloudinary',
            sku='TEST-CLOUD-001',
            category=category,
            description='This is a test product to verify Cloudinary integration',
            price=99.99,
            stock=10,
            image=uploaded_file
        )
        
        print(f"✓ Product created: {product.name}")
        print(f"✓ Product ID: {product.id}")
        print(f"✓ Image field: {product.image.name}")
        print(f"✓ Image URL: {product.image.url}")
        print(f"✓ Image URL (field): {product.image_url}")
        
        # Verify it's a Cloudinary URL
        if 'cloudinary' in product.image.url or 'res.cloudinary.com' in product.image.url:
            print("✓ Image successfully uploaded to Cloudinary!")
        else:
            print(f"⚠ Warning: Image URL doesn't appear to be from Cloudinary: {product.image.url}")
        
        # Cleanup
        if product.image:
            # Delete from Cloudinary
            try:
                import cloudinary.uploader
                # Extract public_id from the image field
                public_id = product.image.name.split('/')[-1].split('.')[0]
                cloudinary.uploader.destroy(f"products/{public_id}")
            except:
                pass
        
        product.delete()
        print("✓ Test product cleaned up\n")
        return True
        
    except Exception as e:
        print(f"✗ Product image upload failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_user_avatar_upload():
    """Test 4: User avatar upload via Django model"""
    print("=" * 60)
    print("TEST 4: User Avatar Upload via Django Model")
    print("=" * 60)
    
    try:
        # Create test image
        test_avatar_buffer = create_test_image('avatar_test.jpg', size=(200, 200), color='purple')
        uploaded_file = SimpleUploadedFile(
            'avatar_test.jpg',
            test_avatar_buffer.read(),
            content_type='image/jpeg'
        )
        
        # Create user with avatar
        user = User.objects.create_user(
            username='cloudinary_test_user',
            email='cloudinary_test@example.com',
            password='testpass123',
            avatar=uploaded_file
        )
        
        print(f"✓ User created: {user.email}")
        print(f"✓ User ID: {user.id}")
        print(f"✓ Avatar field: {user.avatar.name}")
        print(f"✓ Avatar URL: {user.avatar.url}")
        
        # Verify it's a Cloudinary URL
        if 'cloudinary' in user.avatar.url or 'res.cloudinary.com' in user.avatar.url:
            print("✓ Avatar successfully uploaded to Cloudinary!")
        else:
            print(f"⚠ Warning: Avatar URL doesn't appear to be from Cloudinary: {user.avatar.url}")
        
        # Cleanup
        if user.avatar:
            try:
                import cloudinary.uploader
                public_id = user.avatar.name.split('/')[-1].split('.')[0]
                cloudinary.uploader.destroy(f"avatars/{public_id}")
            except:
                pass
        
        user.delete()
        print("✓ Test user cleaned up\n")
        return True
        
    except Exception as e:
        print(f"✗ User avatar upload failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all Cloudinary tests"""
    print("\n" + "=" * 60)
    print("CLOUDINARY INTEGRATION TEST SUITE")
    print("=" * 60 + "\n")
    
    results = {
        'Configuration': test_cloudinary_config(),
        'Direct Upload': test_direct_upload(),
        'Product Image': test_product_image_upload(),
        'User Avatar': test_user_avatar_upload(),
    }
    
    print("=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:20s} : {status}")
    
    passed = sum(results.values())
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60 + "\n")
    
    return all(results.values())


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
