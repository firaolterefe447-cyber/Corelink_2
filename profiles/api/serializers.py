"""
Profiles API Serializers
"""
from rest_framework import serializers
from profiles.models import (
    FounderProfile, Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage, CompanyMilestone, CompanySocialLink, CompanyContactMethod,
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project, ProjectImage
)


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name', 'slug', 'logo', 'sector', 'description', 'website', 
                  'founded_year', 'team_size', 'email', 'location', 'verified']


class CompanyDetailSerializer(serializers.ModelSerializer):
    members = serializers.SerializerMethodField()
    services = serializers.SerializerMethodField()
    milestones = serializers.SerializerMethodField()
    
    class Meta:
        model = Company
        fields = ['id', 'name', 'slug', 'logo', 'sector', 'description', 'website',
                  'founded_year', 'team_size', 'email', 'location', 'verified',
                  'members', 'services', 'milestones']
    
    def get_members(self, obj):
        members = CompanyMember.objects.filter(company=obj, is_active=True)
        return CompanyMemberSerializer(members, many=True).data
    
    def get_services(self, obj):
        services = CompanyService.objects.filter(company=obj)
        return CompanyServiceSerializer(services, many=True).data
    
    def get_milestones(self, obj):
        milestones = CompanyMilestone.objects.filter(company=obj).order_by('-year')
        return CompanyMilestoneSerializer(milestones, many=True).data


class CompanyMemberSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_avatar = serializers.CharField(source='user.get_avatar_url', read_only=True)
    
    class Meta:
        model = CompanyMember
        fields = ['id', 'user', 'user_name', 'user_avatar', 'role', 'job_title', 'is_active']


class CompanyServiceSerializer(serializers.ModelSerializer):
    gallery = serializers.SerializerMethodField()
    
    class Meta:
        model = CompanyService
        fields = ['id', 'title', 'description', 'icon', 'order', 'gallery']
    
    def get_gallery(self, obj):
        images = ServiceGalleryImage.objects.filter(service=obj)
        return ServiceGalleryImageSerializer(images, many=True).data


class ServiceGalleryImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceGalleryImage
        fields = ['id', 'image', 'caption', 'order']


class CompanyMilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyMilestone
        fields = ['id', 'title', 'description', 'year', 'icon']


# Expert Profile Serializers
class ExpertHeadlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertHeadline
        fields = ['id', 'title', 'is_primary']


class ExpertSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertSkill
        fields = ['id', 'name', 'proficiency']


class ExpertCredentialSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertCredential
        fields = ['id', 'title', 'issuer', 'year', 'url']


class ProjectGalleryImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectGalleryImage
        fields = ['id', 'image', 'caption']


class ExpertProjectSerializer(serializers.ModelSerializer):
    gallery = ProjectGalleryImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = ExpertProject
        fields = ['id', 'title', 'description', 'role', 'technologies', 'url', 
                  'start_date', 'end_date', 'order', 'gallery']


class ExpertExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertExperience
        fields = ['id', 'company_name', 'role_title', 'description', 
                  'start_date', 'end_date', 'is_current', 'location']


class JobPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobPreference
        fields = ['id', 'target_role_title', 'seeking', 'value_proposition',
                  'preferred_location', 'status', 'created_at']


class ExpertThoughtSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpertThought
        fields = ['id', 'content', 'created_at']


class ExpertProfileSerializer(serializers.ModelSerializer):
    headlines = ExpertHeadlineSerializer(many=True, read_only=True)
    skills = ExpertSkillSerializer(many=True, read_only=True)
    credentials = ExpertCredentialSerializer(many=True, read_only=True)
    projects = ExpertProjectSerializer(many=True, read_only=True)
    experiences = ExpertExperienceSerializer(many=True, read_only=True)
    job_preferences = JobPreferenceSerializer(many=True, read_only=True)
    thoughts = ExpertThoughtSerializer(many=True, read_only=True)
    
    class Meta:
        model = ExpertProfile
        fields = ['id', 'bio_narrative', 'cv_summary', 'years_experience',
                  'collaboration_status', 'admin_rating', 'headlines', 'skills',
                  'credentials', 'projects', 'experiences', 'job_preferences', 'thoughts']


# Visionary Profile Serializers
class LearningTargetSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningTarget
        fields = ['id', 'skill_name', 'target_level', 'deadline', 'status']


class GrowthLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrowthLog
        fields = ['id', 'title', 'description', 'date', 'impact_score']


class VisionBlockSerializer(serializers.ModelSerializer):
    class Meta:
        model = VisionBlock
        fields = ['id', 'title', 'content', 'order', 'icon']


class CertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certification
        fields = ['id', 'title', 'issuer', 'issue_date', 'expiry_date', 'credential_url']


class VisionaryProjectSerializer(serializers.ModelSerializer):
    gallery = ProjectGalleryImageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Project
        fields = ['id', 'title', 'description', 'status', 'start_date', 
                  'target_completion', 'created_at', 'gallery']


class VisionaryProfileSerializer(serializers.ModelSerializer):
    learning_targets = LearningTargetSerializer(many=True, read_only=True)
    growth_logs = GrowthLogSerializer(many=True, read_only=True)
    vision_blocks = VisionBlockSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)
    projects = VisionaryProjectSerializer(many=True, read_only=True)
    
    class Meta:
        model = VisionaryProfile
        fields = ['id', 'bio_narrative', 'headline', 'current_title', 'field_of_interest',
                  'location', 'right_now', 'collaboration_status', 'admin_rating',
                  'learning_targets', 'growth_logs', 'vision_blocks', 
                  'certifications', 'projects']


# Founder Profile Serializer
class FounderProfileSerializer(serializers.ModelSerializer):
    companies = serializers.SerializerMethodField()
    
    class Meta:
        model = FounderProfile
        fields = ['id', 'bio_narrative', 'vision_statement', 'admin_rating', 'companies']
    
    def get_companies(self, obj):
        from profiles.models import CompanyMember
        memberships = CompanyMember.objects.filter(
            user=obj.user, 
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        )
        companies = [m.company for m in memberships]
        return CompanySerializer(companies, many=True).data


# Public Profile Serializers
class PublicExpertProfileSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    headlines = ExpertHeadlineSerializer(many=True, read_only=True)
    skills = ExpertSkillSerializer(many=True, read_only=True)
    projects = ExpertProjectSerializer(many=True, read_only=True)
    experiences = ExpertExperienceSerializer(many=True, read_only=True)
    credentials = ExpertCredentialSerializer(many=True, read_only=True)
    
    class Meta:
        model = ExpertProfile
        fields = ['bio_narrative', 'cv_summary', 'years_experience', 'admin_rating',
                  'user', 'headlines', 'skills', 'projects', 'experiences', 'credentials']
    
    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'full_name': obj.user.full_name,
            'avatar': obj.user.get_avatar_url(),
            'is_verified': obj.user.is_verified,
            'social_links': [
                {'platform': link.platform, 'url': link.url}
                for link in obj.user.social_links.all()
            ]
        }


class PublicVisionaryProfileSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    vision_blocks = VisionBlockSerializer(many=True, read_only=True)
    projects = VisionaryProjectSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)
    
    class Meta:
        model = VisionaryProfile
        fields = ['bio_narrative', 'headline', 'current_title', 'field_of_interest',
                  'location', 'right_now', 'admin_rating', 'user', 'vision_blocks',
                  'projects', 'certifications']
    
    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'full_name': obj.user.full_name,
            'avatar': obj.user.get_avatar_url(),
            'is_verified': obj.user.is_verified,
        }
