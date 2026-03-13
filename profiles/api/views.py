"""
Profiles API Views
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from profiles.models import (
    FounderProfile, Company, CompanyMember, CompanyService,
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project
)
from .serializers import (
    CompanySerializer, CompanyDetailSerializer, CompanyMemberSerializer,
    ExpertProfileSerializer, VisionaryProfileSerializer, FounderProfileSerializer,
    ExpertProjectSerializer, ExpertExperienceSerializer, JobPreferenceSerializer,
    LearningTargetSerializer, GrowthLogSerializer, CertificationSerializer,
    VisionBlockSerializer, PublicExpertProfileSerializer, PublicVisionaryProfileSerializer
)


# Company Views
class CompanyListView(generics.ListAPIView):
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Company.objects.filter(is_active=True)


class CompanyDetailView(generics.RetrieveAPIView):
    serializer_class = CompanyDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'
    queryset = Company.objects.all()


class CompanyAdminDashboardView(generics.RetrieveAPIView):
    serializer_class = CompanyDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'
    
    def get_queryset(self):
        user = self.request.user
        return Company.objects.filter(
            members__user=user,
            members__is_active=True,
            members__role__in=['OWNER', 'ADMIN']
        )


class CompanyTeamView(generics.ListAPIView):
    serializer_class = CompanyMemberSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        company_slug = self.kwargs.get('slug')
        return CompanyMember.objects.filter(
            company__slug=company_slug,
            is_active=True
        ).select_related('user')


# Expert Profile Views
class ExpertProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ExpertProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return profile


class ExpertDashboardView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        if user.role != 'EXPERT':
            return Response({'error': 'Not an expert user'}, status=403)
        
        profile, _ = ExpertProfile.objects.get_or_create(user=user)
        
        # Get companies user manages
        managed_companies = Company.objects.filter(
            members__user=user,
            members__is_active=True,
            members__role__in=['OWNER', 'ADMIN']
        )
        
        return Response({
            'profile': ExpertProfileSerializer(profile).data,
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'avatar': user.get_avatar_url(),
                'cover_image': user.get_cover_image_url(),
                'is_verified': user.is_verified,
                'is_public': user.is_public,
            },
            'managed_companies': CompanySerializer(managed_companies, many=True).data,
            'has_company_access': managed_companies.exists()
        })


# Visionary Profile Views
class VisionaryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = VisionaryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        return profile


class VisionaryDashboardView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        if user.role != 'VISIONARY':
            return Response({'error': 'Not a visionary user'}, status=403)
        
        profile, _ = VisionaryProfile.objects.get_or_create(user=user)
        managed_companies = Company.objects.filter(
            members__user=user,
            members__is_active=True,
            members__role__in=['OWNER', 'ADMIN']
        )
        
        return Response({
            'profile': VisionaryProfileSerializer(profile).data,
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'avatar': user.get_avatar_url(),
                'cover_image': user.get_cover_image_url(),
                'is_verified': user.is_verified,
                'is_public': user.is_public,
            },
            'managed_companies': CompanySerializer(managed_companies, many=True).data,
            'has_company_access': managed_companies.exists()
        })


# Founder Profile Views
class FounderProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = FounderProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, _ = FounderProfile.objects.get_or_create(user=self.request.user)
        return profile


class FounderDashboardView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        if user.role != 'FOUNDER':
            return Response({'error': 'Not a founder user'}, status=403)
        
        profile, _ = FounderProfile.objects.get_or_create(user=user)
        
        # Get companies with full details
        memberships = CompanyMember.objects.filter(
            user=user,
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        ).select_related('company')
        
        companies = []
        for membership in memberships:
            company_data = CompanyDetailSerializer(membership.company).data
            company_data['my_role'] = membership.role
            companies.append(company_data)
        
        return Response({
            'profile': FounderProfileSerializer(profile).data,
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'role': user.role,
                'avatar': user.get_avatar_url(),
                'cover_image': user.get_cover_image_url(),
                'is_verified': user.is_verified,
                'is_public': user.is_public,
            },
            'companies': companies,
            'has_company_access': len(companies) > 0
        })


# Public Profile Views
class PublicExpertProfileView(generics.RetrieveAPIView):
    serializer_class = PublicExpertProfileSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'user__username'
    lookup_url_kwarg = 'username'
    queryset = ExpertProfile.objects.filter(user__is_public=True)


class PublicVisionaryProfileView(generics.RetrieveAPIView):
    serializer_class = PublicVisionaryProfileSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'user__username'
    lookup_url_kwarg = 'username'
    queryset = VisionaryProfile.objects.filter(user__is_public=True)


# CRUD Views for Related Models
class ExpertProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpertProjectSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return ExpertProject.objects.filter(profile=profile).order_by('order')
    
    def perform_create(self, serializer):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class ExpertProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExpertProjectSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return ExpertProject.objects.filter(profile=profile)


class ExpertExperienceListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpertExperienceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return ExpertExperience.objects.filter(profile=profile).order_by('-start_date')
    
    def perform_create(self, serializer):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class JobPreferenceListCreateView(generics.ListCreateAPIView):
    serializer_class = JobPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return JobPreference.objects.filter(profile=profile)
    
    def perform_create(self, serializer):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class JobPreferenceDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = JobPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = ExpertProfile.objects.get_or_create(user=self.request.user)
        return JobPreference.objects.filter(profile=profile)


# Visionary CRUD Views
class LearningTargetListCreateView(generics.ListCreateAPIView):
    serializer_class = LearningTargetSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        return LearningTarget.objects.filter(profile=profile)
    
    def perform_create(self, serializer):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class GrowthLogListCreateView(generics.ListCreateAPIView):
    serializer_class = GrowthLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        return GrowthLog.objects.filter(profile=profile).order_by('-date')
    
    def perform_create(self, serializer):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class VisionBlockListCreateView(generics.ListCreateAPIView):
    serializer_class = VisionBlockSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        return VisionBlock.objects.filter(profile=profile).order_by('order')
    
    def perform_create(self, serializer):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


class CertificationListCreateView(generics.ListCreateAPIView):
    serializer_class = CertificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        return Certification.objects.filter(profile=profile).order_by('-issue_date')
    
    def perform_create(self, serializer):
        profile, _ = VisionaryProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)


# Unified Profile Update Endpoint
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_my_profile(request):
    user = request.user
    
    if user.role == 'EXPERT':
        profile, _ = ExpertProfile.objects.get_or_create(user=user)
        serializer = ExpertProfileSerializer(profile)
    elif user.role == 'VISIONARY':
        profile, _ = VisionaryProfile.objects.get_or_create(user=user)
        serializer = VisionaryProfileSerializer(profile)
    elif user.role == 'FOUNDER':
        profile, _ = FounderProfile.objects.get_or_create(user=user)
        serializer = FounderProfileSerializer(profile)
    else:
        return Response({'error': 'Unknown role'}, status=400)
    
    return Response({
        'role': user.role,
        'profile': serializer.data,
        'user': {
            'id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'avatar': user.get_avatar_url(),
            'cover_image': user.get_cover_image_url(),
        }
    })
