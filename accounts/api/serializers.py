"""
Accounts API Serializers
"""
from rest_framework import serializers
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'full_name', 'role', 'avatar', 'cover_image', 
                  'is_verified', 'is_public', 'current_location', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class SocialLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversalSocialLink
        fields = ['id', 'platform', 'url', 'order']


class ContactMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversalContactMethod
        fields = ['id', 'method_type', 'value', 'is_primary']


class UserProfileSerializer(serializers.ModelSerializer):
    social_links = SocialLinkSerializer(many=True, read_only=True)
    contact_methods = ContactMethodSerializer(many=True, read_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'full_name', 'role', 'avatar', 'cover_image',
                  'is_verified', 'is_public', 'current_location', 'social_links', 
                  'contact_methods', 'date_joined']
