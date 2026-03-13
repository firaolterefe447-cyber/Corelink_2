"""
Network API Views
"""
from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from network.models import NetworkPost
from workspace.models import ChatMessage
from .serializers import NetworkPostSerializer, SearchResultSerializer, NexusFeedSerializer
from network.views import IndustrySearchProcessor, CustomUser


class NetworkPostListView(generics.ListAPIView):
    serializer_class = NetworkPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return NetworkPost.objects.filter(is_active=True).select_related('author').order_by('-created_at')[:50]


class MyNetworkPostsView(generics.ListCreateAPIView):
    serializer_class = NetworkPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return NetworkPost.objects.filter(author=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class NetworkPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = NetworkPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return NetworkPost.objects.filter(author=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def nexus_search(request):
    """Search API matching the original nexus_feed functionality"""
    raw_query = request.GET.get('q', '')
    role_filter = request.GET.get('role', 'ALL')
    
    # Get base users
    base_users = CustomUser.objects.filter(
        is_active=True, is_public=True, is_nexus_visible=True
    ).exclude(role__in=['ADMIN', 'FOUNDER']).select_related(
        'visionary_profile', 'expert_profile', 'founder_profile'
    )
    
    # Apply search if query exists
    if raw_query:
        (direct_string, semantic_string, loc_tags, skill_tags,
         min_experience, is_hiring, is_senior, is_junior) = IndustrySearchProcessor.process_omni_intent(raw_query)
        
        for loc in loc_tags:
            base_users = base_users.filter(
                Q(current_location__icontains=loc) |
                Q(visionary_profile__location__icontains=loc) |
                Q(expert_profile__location__icontains=loc)
            )
        
        for sk in skill_tags:
            base_users = base_users.filter(
                Q(expert_profile__skills__name__icontains=sk) |
                Q(visionary_profile__learning_targets__skill_name__icontains=sk)
            )
    
    if role_filter and role_filter != 'ALL':
        base_users = base_users.filter(role=role_filter)
    
    results = base_users.distinct()[:100]
    
    # Serialize results
    people_data = []
    for user in results:
        person_data = {
            'id': user.id,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'avatar': user.get_avatar_url() if hasattr(user, 'get_avatar_url') else None,
            'is_verified': user.is_verified,
            'current_location': user.current_location,
        }
        
        # Add role-specific data
        if user.role == 'EXPERT' and hasattr(user, 'expert_profile'):
            ep = user.expert_profile
            person_data.update({
                'headline': ep.headlines.first().title if ep.headlines.exists() else '',
                'bio_narrative': ep.bio_narrative,
                'skills': [s.name for s in ep.skills.all()[:5]],
                'admin_rating': ep.admin_rating,
            })
        elif user.role == 'VISIONARY' and hasattr(user, 'visionary_profile'):
            vp = user.visionary_profile
            person_data.update({
                'headline': vp.headline,
                'field_of_interest': vp.field_of_interest,
                'bio_narrative': vp.bio_narrative,
                'admin_rating': vp.admin_rating,
            })
        
        people_data.append(person_data)
    
    # Get posts
    posts = NetworkPost.objects.filter(is_active=True).select_related('author').order_by('-created_at')[:20]
    posts_data = NetworkPostSerializer(posts, many=True).data
    
    # Get unread count
    unread_count = ChatMessage.objects.filter(receiver=request.user, is_read=False).count()
    
    return Response({
        'people': people_data,
        'posts': posts_data,
        'search_query': raw_query,
        'current_role': role_filter,
        'unread_msg_count': unread_count,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_user_profile_by_username(request, username):
    """Get public profile by username/slug"""
    try:
        user = CustomUser.objects.get(username=username, is_public=True)
        
        if user.role == 'EXPERT' and hasattr(user, 'expert_profile'):
            from profiles.api.serializers import PublicExpertProfileSerializer
            serializer = PublicExpertProfileSerializer(user.expert_profile)
        elif user.role == 'VISIONARY' and hasattr(user, 'visionary_profile'):
            from profiles.api.serializers import PublicVisionaryProfileSerializer
            serializer = PublicVisionaryProfileSerializer(user.visionary_profile)
        else:
            return Response({'error': 'Profile not found'}, status=404)
        
        return Response(serializer.data)
    except CustomUser.DoesNotExist:
        return Response({'error': 'User not found'}, status=404)
