"""
Management command to create test data with images
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from carts.models import Product, ProductCategory
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test data with sample products and images'

    def create_test_image(self, color='blue', size=(400, 300)):
        """Create a test image"""
        image = Image.new('RGB', size, color=color)
        buffer = BytesIO()
        image.save(buffer, format='JPEG')
        buffer.seek(0)
        return buffer

    def handle(self, *args, **options):
        self.stdout.write("Creating test data...")
        
        # Create admin user if doesn't exist
        admin_email = 'admin@test.com'
        if not User.objects.filter(email=admin_email).exists():
            admin = User.objects.create_superuser(
                username='admin',
                email=admin_email,
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created admin user: {admin_email} / admin123'))
        else:
            self.stdout.write(f'Admin user already exists: {admin_email}')
        
        # Create regular user if doesn't exist
        user_email = 'user@test.com'
        if not User.objects.filter(email=user_email).exists():
            user = User.objects.create_user(
                username='testuser',
                email=user_email,
                password='user123',
                first_name='Test',
                last_name='User',
                is_active=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created test user: {user_email} / user123'))
        else:
            self.stdout.write(f'Test user already exists: {user_email}')
        
        # Create category
        category, created = ProductCategory.objects.get_or_create(
            slug='electronics',
            defaults={'name': 'Electronics'}
        )
        if created:
            self.stdout.write(self.style.SUCCESS('✓ Created category: Electronics'))
        
        # Create products with images
        products_data = [
            {'name': 'Laptop', 'price': 999.99, 'color': 'blue', 'sku': 'LAP-001'},
            {'name': 'Mouse', 'price': 29.99, 'color': 'red', 'sku': 'MOU-001'},
            {'name': 'Keyboard', 'price': 79.99, 'color': 'green', 'sku': 'KEY-001'},
        ]
        
        for item in products_data:
            slug = item['name'].lower()
            if not Product.objects.filter(slug=slug).exists():
                # Create test image
                test_image = self.create_test_image(color=item['color'])
                uploaded_file = SimpleUploadedFile(
                    f'{slug}.jpg',
                    test_image.read(),
                    content_type='image/jpeg'
                )
                
                product = Product.objects.create(
                    name=item['name'],
                    slug=slug,
                    sku=item['sku'],
                    category=category,
                    description=f'This is a test {item["name"].lower()} product',
                    price=item['price'],
                    stock=10,
                    image=uploaded_file
                )
                self.stdout.write(self.style.SUCCESS(f'✓ Created product: {product.name} with image'))
            else:
                self.stdout.write(f'Product already exists: {item["name"]}')
        
        self.stdout.write(self.style.SUCCESS('\n✓ Test data created successfully!'))
        self.stdout.write('\nYou can now:')
        self.stdout.write('1. Login as admin: admin@test.com / admin123')
        self.stdout.write('2. Login as user: user@test.com / user123')
        self.stdout.write('3. View products at http://127.0.0.1:8000/')
