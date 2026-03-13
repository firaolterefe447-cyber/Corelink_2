"""
Opportunities API Serializers
"""
from rest_framework import serializers
from opportunities.models import JobPost, JobApplication
from accounts.models import CustomUser


class JobPostMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobPost
        fields = ['id', 'title', 'slug', 'job_type', 'status', 'created_at', 'applications_count']


class JobPostSerializer(serializers.ModelSerializer):
    posted_by_name = serializers.CharField(source='posted_by.full_name', read_only=True)
    posted_by_avatar = serializers.CharField(source='posted_by.get_avatar_url', read_only=True)
    
    class Meta:
        model = JobPost
        fields = ['id', 'title', 'slug', 'description', 'requirements', 'benefits',
                  'job_type', 'location_type', 'location', 'salary_range',
                  'experience_level', 'status', 'deadline', 'posted_by', 'posted_by_name',
                  'posted_by_avatar', 'applications_count', 'created_at', 'updated_at']
        read_only_fields = ['posted_by', 'applications_count', 'slug']


class JobApplicationSerializer(serializers.ModelSerializer):
    applicant_name = serializers.CharField(source='applicant.full_name', read_only=True)
    applicant_avatar = serializers.CharField(source='applicant.get_avatar_url', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    
    class Meta:
        model = JobApplication
        fields = ['id', 'job', 'job_title', 'applicant', 'applicant_name', 'applicant_avatar',
                  'cover_letter', 'resume_url', 'status', 'created_at', 'updated_at']
        read_only_fields = ['applicant', 'job']


class JobApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ['cover_letter', 'resume_url']


class JobPostDetailSerializer(serializers.ModelSerializer):
    posted_by_name = serializers.CharField(source='posted_by.full_name', read_only=True)
    posted_by_avatar = serializers.CharField(source='posted_by.get_avatar_url', read_only=True)
    posted_by_verified = serializers.BooleanField(source='posted_by.is_verified', read_only=True)
    applications = serializers.SerializerMethodField()
    
    class Meta:
        model = JobPost
        fields = ['id', 'title', 'slug', 'description', 'requirements', 'benefits',
                  'job_type', 'location_type', 'location', 'salary_range',
                  'experience_level', 'status', 'deadline', 'posted_by', 'posted_by_name',
                  'posted_by_avatar', 'posted_by_verified', 'applications_count',
                  'applications', 'created_at', 'updated_at']
    
    def get_applications(self, obj):
        # Only show applications to job poster
        request = self.context.get('request')
        if request and request.user == obj.posted_by:
            apps = JobApplication.objects.filter(job=obj).order_by('-created_at')
            return JobApplicationSerializer(apps, many=True).data
        return []


class FeedResponseSerializer(serializers.Serializer):
    jobs = JobPostSerializer(many=True)
    my_applications = JobApplicationSerializer(many=True)
    my_jobs = JobPostSerializer(many=True)
    filters = serializers.DictField()
    current_role = serializers.CharField()
