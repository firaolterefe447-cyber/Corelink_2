"""
Opportunities API Views
"""
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from opportunities.models import JobPost, JobApplication
from .serializers import (
    JobPostSerializer, JobPostDetailSerializer, JobApplicationSerializer,
    JobApplicationCreateSerializer
)


class JobPostListView(generics.ListAPIView):
    serializer_class = JobPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['created_at', 'deadline']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = JobPost.objects.filter(status='ACTIVE')
        
        # Filter by job type
        job_type = self.request.query_params.get('job_type')
        if job_type:
            queryset = queryset.filter(job_type=job_type)
        
        # Filter by location type
        location_type = self.request.query_params.get('location_type')
        if location_type:
            queryset = queryset.filter(location_type=location_type)
        
        # Filter by experience level
        experience = self.request.query_params.get('experience')
        if experience:
            queryset = queryset.filter(experience_level=experience)
        
        return queryset.select_related('posted_by')


class JobPostDetailView(generics.RetrieveAPIView):
    serializer_class = JobPostDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'
    queryset = JobPost.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class MyJobPostsView(generics.ListCreateAPIView):
    serializer_class = JobPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobPost.objects.filter(posted_by=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(posted_by=self.request.user)


class MyJobPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = JobPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobPost.objects.filter(posted_by=self.request.user)


class JobApplicationCreateView(generics.CreateAPIView):
    serializer_class = JobApplicationCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        job = get_object_or_404(JobPost, slug=self.kwargs.get('slug'), status='ACTIVE')
        
        # Check if already applied
        if JobApplication.objects.filter(job=job, applicant=self.request.user).exists():
            raise serializers.ValidationError("Already applied to this job")
        
        serializer.save(job=job, applicant=self.request.user)


class MyApplicationsView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related('job', 'applicant').order_by('-created_at')


class JobApplicantsView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        job = get_object_or_404(JobPost, slug=self.kwargs.get('slug'))
        
        # Only job poster can see applicants
        if job.posted_by != self.request.user:
            return JobApplication.objects.none()
        
        return JobApplication.objects.filter(
            job=job
        ).select_related('applicant').order_by('-created_at')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_application_status(request, application_id):
    """Update application status (accept/reject)"""
    application = get_object_or_404(JobApplication, id=application_id)
    
    # Only job poster can update status
    if application.job.posted_by != request.user:
        return Response({'error': 'Permission denied'}, status=403)
    
    new_status = request.data.get('status')
    if new_status not in ['ACCEPTED', 'REJECTED', 'SHORTLISTED']:
        return Response({'error': 'Invalid status'}, status=400)
    
    application.status = new_status
    application.save()
    
    return Response({'status': new_status})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def opportunities_feed(request):
    """Get opportunities feed with filters"""
    role_filter = request.query_params.get('role', 'ALL')
    job_type = request.query_params.get('job_type')
    location_type = request.query_params.get('location_type')
    
    # Get active jobs
    jobs = JobPost.objects.filter(status='ACTIVE')
    
    # Apply filters
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    if location_type:
        jobs = jobs.filter(location_type=location_type)
    
    jobs = jobs.select_related('posted_by').order_by('-created_at')[:50]
    
    # Get user's applications
    my_apps = JobApplication.objects.filter(
        applicant=request.user
    ).select_related('job').order_by('-created_at')
    
    # Get user's posted jobs
    my_jobs = JobPost.objects.filter(
        posted_by=request.user
    ).order_by('-created_at')
    
    return Response({
        'jobs': JobPostSerializer(jobs, many=True).data,
        'my_applications': JobApplicationSerializer(my_apps, many=True).data,
        'my_jobs': JobPostSerializer(my_jobs, many=True).data,
        'filters': {
            'job_types': JobPost.JOB_TYPE_CHOICES,
            'location_types': JobPost.LOCATION_TYPE_CHOICES,
            'experience_levels': JobPost.EXPERIENCE_CHOICES,
        },
        'current_role': request.user.role,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def applicant_board(request, slug):
    """Get applicant board for a job"""
    job = get_object_or_404(JobPost, slug=slug)
    
    if job.posted_by != request.user:
        return Response({'error': 'Permission denied'}, status=403)
    
    applications = JobApplication.objects.filter(
        job=job
    ).select_related('applicant').order_by('-created_at')
    
    return Response({
        'job': JobPostSerializer(job).data,
        'applications': JobApplicationSerializer(applications, many=True).data,
        'counts': {
            'total': applications.count(),
            'pending': applications.filter(status='PENDING').count(),
            'accepted': applications.filter(status='ACCEPTED').count(),
            'rejected': applications.filter(status='REJECTED').count(),
        }
    })
