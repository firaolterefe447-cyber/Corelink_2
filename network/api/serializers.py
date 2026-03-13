"""
Network API Serializers
"""
from rest_framework import serializers
from network.models import NetworkPost
from accounts.models import CustomUser


class UserSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'full_name', 'avatar', 'role', 'current_location', 'is_verified']


class NetworkPostSerializer(serializers.ModelSerializer):
    author = UserSearchSerializer(read_only=True)
    
    class Meta:
        model = NetworkPost
        fields = ['id', 'author', 'title', 'content', 'post_type', 
                  'is_active', 'created_at', 'updated_at']


class SearchResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
    email = serializers.CharField()
    role = serializers.CharField()
    avatar = serializers.CharField()
    is_verified = serializers.BooleanField()
    current_location = serializers.CharField()
    headline = serializers.CharField(required=False)
    field_of_interest = serializers.CharField(required=False)
    bio_narrative = serializers.CharField(required=False)
    skills = serializers.ListField(required=False)
    admin_rating = serializers.IntegerField(required=False)
    absolute_score = serializers.FloatField(required=False)


class NexusFeedSerializer(serializers.Serializer):
    people = SearchResultSerializer(many=True)
    posts = NetworkPostSerializer(many=True)
    search_query = serializers.CharField()
    current_role = serializers.CharField()
    unread_msg_count = serializers.IntegerField()
