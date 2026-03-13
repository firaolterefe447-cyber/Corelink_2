"""
Create test data for local testing
Run with: python manage.py shell < create_test_data.py
Or: python create_test_data.py
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from accounts.models import CustomUser
from profiles.models import ExpertProfile, VisionaryProfile, FounderProfile

def create_test_users():
    """Create test users for all roles"""
    print("🧪 Creating test users...")
    
    users_data = [
        {
            'email': 'expert@test.com',
            'password': 'testpass123',
            'full_name': 'Test Expert User',
            'role': 'EXPERT',
        },
        {
            'email': 'visionary@test.com',
            'password': 'testpass123',
            'full_name': 'Test Visionary User',
            'role': 'VISIONARY',
        },
        {
            'email': 'founder@test.com',
            'password': 'testpass123',
            'full_name': 'Test Founder User',
            'role': 'FOUNDER',
        },
    ]
    
    created_users = []
    
    for data in users_data:
        user, created = CustomUser.objects.get_or_create(
            email=data['email'],
            defaults={
                'full_name': data['full_name'],
                'role': data['role'],
                'is_active': True,
            }
        )
        
        if created:
            user.set_password(data['password'])
            user.save()
            print(f"  ✅ Created {data['role']}: {data['email']} / {data['password']}")
            
            # Create profile
            if data['role'] == 'EXPERT':
                ExpertProfile.objects.get_or_create(
                    user=user,
                    defaults={'bio_narrative': f'Bio for {data["full_name"]}'}
                )
            elif data['role'] == 'VISIONARY':
                VisionaryProfile.objects.get_or_create(
                    user=user,
                    defaults={'bio_narrative': f'Bio for {data["full_name"]}'}
                )
            elif data['role'] == 'FOUNDER':
                FounderProfile.objects.get_or_create(
                    user=user,
                    defaults={'bio_narrative': f'Bio for {data["full_name"]}'}
                )
        else:
            print(f"  ⚠️  User already exists: {data['email']}")
        
        created_users.append(user)
    
    return created_users

if __name__ == '__main__':
    print("=" * 50)
    print("Core_Link Test Data Creator")
    print("=" * 50)
    print()
    
    users = create_test_users()
    
    print()
    print("=" * 50)
    print("✅ Test data created successfully!")
    print()
    print("Test Accounts:")
    print("  Expert:    expert@test.com / testpass123")
    print("  Visionary: visionary@test.com / testpass123")
    print("  Founder:   founder@test.com / testpass123")
    print()
    print("You can now login to the Next.js frontend with these accounts.")
    print("=" * 50)
