"""
Workspace API Serializers
"""
from rest_framework import serializers
from workspace.models import Team, TeamMembership, JoinRequest, ChatMessage
from accounts.models import CustomUser


class UserMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'full_name', 'avatar', 'role']


class TeamMembershipSerializer(serializers.ModelSerializer):
    user = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = TeamMembership
        fields = ['id', 'user', 'role', 'joined_at']


class TeamSerializer(serializers.ModelSerializer):
    leader = UserMinimalSerializer(read_only=True)
    member_count = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()
    is_leader = serializers.SerializerMethodField()
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'slug', 'mission', 'team_type', 'status',
                  'leader', 'created_at', 'member_count', 'is_member', 'is_leader']
    
    def get_member_count(self, obj):
        return obj.memberships.count()
    
    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return TeamMembership.objects.filter(team=obj, user=request.user).exists()
        return False
    
    def get_is_leader(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.leader == request.user
        return False


class TeamDetailSerializer(serializers.ModelSerializer):
    leader = UserMinimalSerializer(read_only=True)
    members = TeamMembershipSerializer(many=True, read_only=True, source='memberships')
    is_leader = serializers.SerializerMethodField()
    has_pending_request = serializers.SerializerMethodField()
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'slug', 'mission', 'team_type', 'status',
                  'leader', 'members', 'created_at', 'is_leader', 'has_pending_request']
    
    def get_is_leader(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.leader == request.user
        return False
    
    def get_has_pending_request(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return JoinRequest.objects.filter(
                team=obj, 
                applicant=request.user,
                status='PENDING'
            ).exists()
        return False


class JoinRequestSerializer(serializers.ModelSerializer):
    applicant = UserMinimalSerializer(read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    
    class Meta:
        model = JoinRequest
        fields = ['id', 'applicant', 'team', 'team_name', 'message', 'status', 'created_at']


class ChatMessageSerializer(serializers.ModelSerializer):
    sender = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = ChatMessage
        fields = ['id', 'sender', 'content', 'is_read', 'created_at']


class WorkspaceDashboardSerializer(serializers.Serializer):
    my_teams = TeamSerializer(many=True)
    my_requests = JoinRequestSerializer(many=True)
    my_opportunities = serializers.SerializerMethodField()
    my_applications = serializers.SerializerMethodField()
    unread_count = serializers.IntegerField()
    
    def get_my_opportunities(self, obj):
        from opportunities.models import JobPost
        from opportunities.api.serializers import JobPostMinimalSerializer
        jobs = JobPost.objects.filter(posted_by=obj['user']).order_by('-created_at')[:5]
        return JobPostMinimalSerializer(jobs, many=True).data
    
    def get_my_applications(self, obj):
        from opportunities.models import JobApplication
        from opportunities.api.serializers import JobApplicationSerializer
        applications = JobApplication.objects.filter(applicant=obj['user']).order_by('-created_at')[:5]
        return JobApplicationSerializer(applications, many=True).data
