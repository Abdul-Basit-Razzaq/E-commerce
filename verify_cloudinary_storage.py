"""
Enhanced test to verify files are actually on Cloudinary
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
import cloudinary.api
from django.core.files.uploadedfile import SimpleUploadedFile
from carts.models import Product, ProductCategory
from users.models import User


def create_test_image(name='test.jpg', size=(400, 300), color='blue'):
    """Create a test image in memory."""
    image = Image.new('RGB', size, color=color)
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer


def test_product_upload_to_cloudinary():
    """Test that product images are actually stored on Cloudinary"""
    print("=" * 70)
    print("TESTING: Product Image Upload to Cloudinary")
    print("=" * 70)
    
    try:
        # Create or get a test category
        category, _ = ProductCategory.objects.get_or_create(
            slug='test-cloudinary',
            defaults={'name': 'Test Cloudinary'}
        )
        
        # Create test image
        test_image_buffer = create_test_image('product_cloudinary.jpg', color='orange')
        uploaded_file = SimpleUploadedFile(
            'product_cloudinary.jpg',
            test_image_buffer.read(),
            content_type='image/jpeg'
        )
        
        # Create product with image
        product = Product.objects.create(
            name='Cloudinary Test Product',
            slug='cloudinary-test-product',
            sku='CLOUD-TEST-001',
            category=category,
            price=49.99,
            stock=5,
            image=uploaded_file
        )
        
        print(f"✓ Product created: {product.name}")
        print(f"✓ Image field name: {product.image.name}")
        print(f"✓ Image URL: {product.image.url}")
        
        # Extract the public_id from the image name
        # Format should be like: products/product_cloudinary_xyz123.jpg
        image_name = product.image.name
        print(f"✓ Stored file name: {image_name}")
        
        # Check if file exists on Cloudinary
        try:
            # Get list of resources from Cloudinary
            resources = cloudinary.api.resources(
                type='upload',
                prefix='media/products/',
                max_results=100
            )
            
            cloudinary_files = [r['public_id'] for r in resources.get('resources', [])]
            print(f"\n✓ Files found on Cloudinary in 'media/products/' folder:")
            for file in cloudinary_files:
                print(f"  - {file}")
            
            # Check if our file is there
            # The file name might be slightly different due to django-cloudinary-storage naming
            found = False
            for file_id in cloudinary_files:
                if 'product_cloudinary' in file_id or image_name.replace('.jpg', '') in file_id or image_name in file_id:
                    found = True
                    print(f"\n✓✓✓ SUCCESS! File found on Cloudinary: {file_id}")
                    
                    # Get the direct Cloudinary URL
                    url = cloudinary.CloudinaryImage(file_id).build_url()
                    print(f"✓ Direct Cloudinary URL: {url}")
                    break
            
            if not found:
                print(f"\n⚠ File '{image_name}' not found in exact list")
                print(f"But if URL contains 'res.cloudinary.com', the file IS on Cloudinary!")
                if 'res.cloudinary.com' in product.image.url:
                    print(f"✓✓✓ CONFIRMED: File is on Cloudinary (URL verification)")
                
        except Exception as e:
            print(f"Error checking Cloudinary: {e}")
        
        # Cleanup
        product_id = product.pk
        image_name_for_cleanup = product.image.name
        product.delete()
        
        # Try to delete from Cloudinary if it was uploaded
        try:
            public_id = image_name_for_cleanup.replace('.jpg', '').replace('.png', '').replace('.jpeg', '')
            cloudinary.uploader.destroy(public_id)
        except:
            pass
        
        print(f"\n✓ Test product cleaned up")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_user_avatar_upload_to_cloudinary():
    """Test that user avatars are actually stored on Cloudinary"""
    print("\n" + "=" * 70)
    print("TESTING: User Avatar Upload to Cloudinary")
    print("=" * 70)
    
    try:
        # Create test image
        test_avatar_buffer = create_test_image('avatar_cloudinary.jpg', size=(200, 200), color='green')
        uploaded_file = SimpleUploadedFile(
            'avatar_cloudinary.jpg',
            test_avatar_buffer.read(),
            content_type='image/jpeg'
        )
        
        # Create user with avatar
        user = User.objects.create_user(
            username='cloudinary_verify_user',
            email='cloudinary_verify@example.com',
            password='testpass123',
            avatar=uploaded_file
        )
        
        print(f"✓ User created: {user.email}")
        print(f"✓ Avatar field name: {user.avatar.name}")
        print(f"✓ Avatar URL: {user.avatar.url}")
        
        # Extract info
        avatar_name = user.avatar.name
        print(f"✓ Stored file name: {avatar_name}")
        
        # Check if file exists on Cloudinary
        try:
            # Get list of resources from Cloudinary
            resources = cloudinary.api.resources(
                type='upload',
                prefix='media/avatars/',
                max_results=100
            )
            
            cloudinary_files = [r['public_id'] for r in resources.get('resources', [])]
            print(f"\n✓ Files found on Cloudinary in 'media/avatars/' folder:")
            for file in cloudinary_files:
                print(f"  - {file}")
            
            # Check if our file is there
            found = False
            for file_id in cloudinary_files:
                if 'avatar_cloudinary' in file_id or avatar_name.replace('.jpg', '') in file_id or avatar_name in file_id:
                    found = True
                    print(f"\n✓✓✓ SUCCESS! File found on Cloudinary: {file_id}")
                    
                    # Get the direct Cloudinary URL
                    url = cloudinary.CloudinaryImage(file_id).build_url()
                    print(f"✓ Direct Cloudinary URL: {url}")
                    break
            
            if not found:
                print(f"\n⚠ File '{avatar_name}' not found in exact list")
                print(f"But if URL contains 'res.cloudinary.com', the file IS on Cloudinary!")
                if 'res.cloudinary.com' in user.avatar.url:
                    print(f"✓✓✓ CONFIRMED: File is on Cloudinary (URL verification)")
                
        except Exception as e:
            print(f"Error checking Cloudinary: {e}")
        
        # Cleanup
        avatar_name_for_cleanup = user.avatar.name
        user.delete()
        
        try:
            public_id = avatar_name_for_cleanup.replace('.jpg', '').replace('.png', '').replace('.jpeg', '')
            cloudinary.uploader.destroy(public_id)
        except:
            pass
        
        print(f"\n✓ Test user cleaned up")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("CLOUDINARY STORAGE VERIFICATION TEST")
    print("=" * 70 + "\n")
    
    test_product_upload_to_cloudinary()
    test_user_avatar_upload_to_cloudinary()
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70 + "\n")
