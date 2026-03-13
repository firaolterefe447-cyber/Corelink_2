"""
Workspace API Views
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from workspace.models import Team, TeamMembership, JoinRequest, ChatMessage
from .serializers import (
    TeamSerializer, TeamDetailSerializer, TeamMembershipSerializer,
    JoinRequestSerializer, ChatMessageSerializer
)


class TeamListView(generics.ListAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Team.objects.filter(status='APPROVED').order_by('-created_at')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class MyTeamsView(generics.ListAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Team.objects.filter(
            memberships__user=self.request.user
        ).order_by('-created_at')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class TeamDetailView(generics.RetrieveAPIView):
    serializer_class = TeamDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'
    queryset = Team.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class TeamCreateView(generics.CreateAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        team = serializer.save(leader=self.request.user, status='PENDING')
        TeamMembership.objects.create(
            team=team,
            user=self.request.user,
            role='LEADER'
        )


class TeamUpdateView(generics.UpdateAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'slug'
    
    def get_queryset(self):
        return Team.objects.filter(leader=self.request.user)


class JoinRequestCreateView(generics.CreateAPIView):
    serializer_class = JoinRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        team = get_object_or_404(Team, slug=self.kwargs.get('slug'))
        
        # Check if already a member
        if TeamMembership.objects.filter(team=team, user=self.request.user).exists():
            raise serializers.ValidationError("Already a member of this team")
        
        # Check if already has pending request
        if JoinRequest.objects.filter(team=team, applicant=self.request.user, status='PENDING').exists():
            raise serializers.ValidationError("Request already pending")
        
        serializer.save(team=team, applicant=self.request.user)


class TeamJoinRequestsView(generics.ListAPIView):
    serializer_class = JoinRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        team = get_object_or_404(Team, slug=self.kwargs.get('slug'))
        if team.leader != self.request.user:
            return JoinRequest.objects.none()
        return JoinRequest.objects.filter(team=team, status='PENDING')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def handle_join_request(request, request_id, action):
    """Accept or reject a join request"""
    join_request = get_object_or_404(JoinRequest, id=request_id)
    
    # Only team leader can handle requests
    if join_request.team.leader != request.user:
        return Response({'error': 'Permission denied'}, status=403)
    
    if action == 'accept':
        join_request.status = 'ACCEPTED'
        join_request.save()
        
        # Create membership
        TeamMembership.objects.create(
            team=join_request.team,
            user=join_request.applicant,
            role='MEMBER'
        )
        return Response({'status': 'accepted'})
    
    elif action == 'reject':
        join_request.status = 'REJECTED'
        join_request.save()
        return Response({'status': 'rejected'})
    
    return Response({'error': 'Invalid action'}, status=400)


class MyJoinRequestsView(generics.ListAPIView):
    serializer_class = JoinRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JoinRequest.objects.filter(
            applicant=self.request.user
        ).order_by('-created_at')


class ChatMessageListView(generics.ListAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        team = get_object_or_404(Team, slug=self.kwargs.get('slug'))
        
        # Only team members can see messages
        if not TeamMembership.objects.filter(team=team, user=self.request.user).exists():
            return ChatMessage.objects.none()
        
        return ChatMessage.objects.filter(team=team).order_by('-created_at')[:50]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def expert_workspace_dashboard(request):
    """Expert workspace dashboard data"""
    user = request.user
    
    my_teams = Team.objects.filter(memberships__user=user).distinct()
    my_requests = JoinRequest.objects.filter(applicant=user).order_by('-created_at')
    unread_count = ChatMessage.objects.filter(receiver=user, is_read=False).count()
    
    return Response({
        'my_teams': TeamSerializer(my_teams, many=True, context={'request': request}).data,
        'my_requests_count': my_requests.count(),
        'unread_messages': unread_count,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def visionary_workspace_dashboard(request):
    """Visionary workspace dashboard data"""
    user = request.user
    
    my_teams = Team.objects.filter(memberships__user=user).distinct()
    my_requests = JoinRequest.objects.filter(applicant=user).order_by('-created_at')
    
    return Response({
        'my_teams': TeamSerializer(my_teams, many=True, context={'request': request}).data,
        'my_requests': JoinRequestSerializer(my_requests, many=True).data,
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_messages_read(request):
    """Mark all messages as read"""
    ChatMessage.objects.filter(receiver=request.user, is_read=False).update(is_read=True)
    return Response({'status': 'messages marked as read'})
