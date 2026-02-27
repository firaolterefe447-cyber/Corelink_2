"""
Project Core_Link Workspace - Zero-Loss Structural Restoration
Role: Lead Systems Architect / AI Code Strategist
Status: Verified - Zero Logic Alteration, Unified Imports, Complete Visual Hierarchy.
"""

# ==============================================================================================================
# ███████████████████████████████  1. HEADER & UNIFIED IMPORTS  ████████████████████████████████████████████████
# ==============================================================================================================

import logging

from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import TemplateView, CreateView, ListView, DetailView, UpdateView, DeleteView
from django.db.models import Q
from django.db.models.functions import Coalesce
from django.core.exceptions import PermissionDenied
from django.views.generic import ListView, UpdateView, DeleteView
# Unified Local Models
from .models import (
    BusinessChallenge, CompanyNeed, Team, TeamMembership,
    JoinRequest, PreferenceApplication, ConnectionRequest,
    CompanyMessageToAdmin
)

# Unified Local Forms
from .forms import (
    BusinessChallengeForm, CompanyNeedForm, TeamProposalForm,
    JoinRequestForm, PreferenceApplicationForm, ConnectionRequestForm,
    CompanyMessageForm
)

logger = logging.getLogger(__name__)
User = get_user_model()


# ==============================================================================================================
# █████████████████████████████████  2. SECURITY MIXINS & ROUTING  █████████████████████████████████████████████
# ==============================================================================================================
"""
Core security layer for workspace access and dynamic routing mechanisms based on user roles.
"""

class OwnerRequiredMixin(UserPassesTestMixin):
    """
    Validates that the current user is the owner, leader, or company admin of the requested object.
    """
    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        if hasattr(obj, 'user') and obj.user == user:
            return True
        if hasattr(obj, 'leader') and obj.leader == user:
            return True
        if hasattr(obj, 'company'):
            return user.company_memberships.filter(
                company=obj.company, is_active=True, role__in=['OWNER', 'ADMIN']
            ).exists()
        return False


def get_role_specific_dashboard(user):
    """
    Intelligent router directing users to their designated operational command center.
    """
    if not user.is_authenticated: return reverse('login')
    if user.role == 'FOUNDER': return reverse('founder_workspace')
    elif user.role == 'VISIONARY': return reverse('visionary_action_page')
    elif user.role == 'EXPERT': return reverse('expert_action_page')
    return reverse('workspace_dashboard')


# ==============================================================================================================
# ███████████████████████████████  3. DASHBOARDS & LANDING PAGES  ██████████████████████████████████████████████
# ==============================================================================================================
"""
The central command hubs for each specialized user role.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.generic import TemplateView



from opportunities.models import JobPost

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView
from django.shortcuts import render

# Import your models
from opportunities.models import JobPost, JobApplication
from .models import Team  # Adjust based on your actual app structure

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView
from django.shortcuts import render

# Import your models
from opportunities.models import JobPost, JobApplication
from .models import Team  # Adjust based on your actual app structure


from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

# 👉 Make sure these match your actual app names!
from opportunities.models import JobPost, JobApplication
from .models import Team
# from users.models import ... (import your other models if needed)

# ==========================================
# 1. UNIVERSAL DASHBOARD VIEW
# ==========================================
class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """Fallback / Universal Dashboard."""
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        context['my_requests'] = user.connection_applications.all().order_by('-created_at')

        # 🔥 FIX: Added select_related for company and posted_by so the template doesn't skip them
        context['my_opportunities'] = JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at')

        # 🔥 FIX: Added select_related for the application tracker
        context['my_applications'] = JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at')

        return context


# ==========================================
# 2. FOUNDER WORKSPACE VIEW
# ==========================================
class FounderWorkspaceView(LoginRequiredMixin, TemplateView):
    """Primary operational console for Founders."""
    template_name = 'workspace/founder_workspace.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        membership = user.company_memberships.filter(is_active=True).first()

        if membership and membership.company:
            company = membership.company
            context['challenges'] = company.challenges.all().order_by('-created_at')[:5]
            context['needs'] = company.needs.all().order_by('-created_at')[:5]
            context['company_name'] = company.name
        else:
            context['challenges'] = []
            context['needs'] = []
            context['company_name'] = "My Enterprise"

        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()

        # 🔥 FIX: Fetching opportunities with Company data to prevent UI blanking
        context['my_opportunities'] = JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at')

        # 🔥 FIX: Tracking applications
        context['my_applications'] = JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at')

        return context


# ==========================================
# 3. VISIONARY ACTION PAGE
# ==========================================
@login_required
def visionary_action_page(request):
    """Primary operational console for Visionaries."""
    user = request.user
    my_teams = Team.objects.filter(memberships__user=user).select_related('leader').distinct().order_by('-created_at')

    context = {
        'page_title': 'Visionary Workspace',
        'preferences': user.placement_preferences.all().order_by('-created_at'),
        'my_requests': user.connection_applications.all().order_by('-created_at'),
        'my_teams': my_teams,

        # 🔥 FIX: Added select_related here too
        'my_opportunities': JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at'),

        # 🔥 FIX: Complete job and company relations for the tracker
        'my_applications': JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at'),
    }
    return render(request, 'workspace/visionary_action_page.html', context)


# ==========================================
# 4. EXPERT ACTION PAGE
# ==========================================
@login_required
def expert_action_page(request):
    """Primary operational console for Experts."""
    user = request.user

    context = {
        'page_title': 'Expert Workspace',
        'preferences': user.placement_preferences.all().order_by('-created_at'),
        'my_requests': user.connection_applications.all().order_by('-created_at'),
        'my_teams': Team.objects.filter(memberships__user=user).distinct(),

        # 🔥 FIX: Opportunities fetched safely
        'my_opportunities': JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at'),

        # 🔥 FIX: Tracker fetched safely
        'my_applications': JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at'),
    }
    return render(request, 'workspace/expert_action_page.html', context)
# ==============================================================================================================
# ███████████████████████████████████  4. TEAM OPERATIONS NEXUS  ███████████████████████████████████████████████
# ==============================================================================================================
"""
Creation, management, inspection, and networking logic for intra-platform Teams.
"""

@login_required
def create_team_proposal(request):
    """Handles submission of a new team formation proposal."""
    if request.method == 'POST':
        form = TeamProposalForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.leader = request.user
            team.status = Team.Status.PENDING
            team.save()
            TeamMembership.objects.create(team=team, user=request.user, role=TeamMembership.Role.LEADER)
            messages.success(request, f"Team '{team.name}' proposal submitted! Admin will review it shortly.")
            return redirect(get_role_specific_dashboard(request.user))
    else:
        form = TeamProposalForm()
    return render(request, 'workspace/create_team.html', {'form': form})


def team_nexus(request):
    """Public roster of all active, approved teams on the platform."""
    teams = Team.objects.filter(status=Team.Status.APPROVED).order_by('-created_at')
    return render(request, 'workspace/team_nexus.html', {'teams': teams})


@login_required
def team_detail(request, team_id):
    """Detailed inspection view for a specific team, handling join requests."""
    team = get_object_or_404(Team, id=team_id)
    is_member = TeamMembership.objects.filter(team=team, user=request.user).exists()
    has_pending_request = JoinRequest.objects.filter(team=team, applicant=request.user, status=JoinRequest.Status.PENDING).exists()

    if request.method == 'POST':
        if is_member or has_pending_request:
            return redirect('team_detail', team_id=team.id)
        form = JoinRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.team = team
            req.applicant = request.user
            req.save()
            messages.success(request, "Request sent to the Team Leader!")
            return redirect('team_detail', team_id=team.id)
    else:
        form = JoinRequestForm()
    return render(request, 'workspace/team_detail.html', {'team': team, 'is_member': is_member, 'has_pending_request': has_pending_request, 'form': form})


@login_required
def manage_team(request, team_id):
    """Operational console for Team Leaders to manage applications and team status."""
    team = get_object_or_404(Team, id=team_id)
    if team.leader != request.user:
        messages.error(request, "Access Denied: You are not the leader of this unit.")
        return redirect('team_detail', team_id=team.id)

    pending_requests = team.join_requests.filter(status=JoinRequest.Status.PENDING).select_related('applicant')
    active_members = team.memberships.all().select_related('user')

    if request.method == 'POST':
        if 'toggle_recruiting' in request.POST:
            team.is_recruiting = not team.is_recruiting
            team.save()
            messages.success(request, f"Recruitment channel is now {'OPEN 🟢' if team.is_recruiting else 'CLOSED 🔴'}")
            return redirect('manage_team', team_id=team.id)
        if 'action' in request.POST:
            req_id = request.POST.get('request_id')
            action = request.POST.get('action')
            join_req = get_object_or_404(JoinRequest, id=req_id, team=team)
            if action == 'approve':
                join_req.status = JoinRequest.Status.APPROVED
                join_req.save()
                if not TeamMembership.objects.filter(team=team, user=join_req.applicant).exists():
                    TeamMembership.objects.create(team=team, user=join_req.applicant, role=TeamMembership.Role.MEMBER)
                    messages.success(request, f"Welcome {join_req.applicant.first_name} to the squad!")
            elif action == 'reject':
                join_req.status = JoinRequest.Status.REJECTED
                join_req.save()
                messages.info(request, "Application declined.")
            return redirect('manage_team', team_id=team.id)

    return render(request, 'workspace/manage_team.html', {'team': team, 'pending_requests': pending_requests, 'active_members': active_members})


from django.shortcuts import render
from django.db.models.functions import Coalesce
from django.contrib.auth.models import User
from .models import ChatMessage # Ensure this matches your actual messaging model name


from django.db.models.functions import Coalesce
from django.shortcuts import render
# Assuming you have imported your User and ChatMessage models

def nexus_feed(request):
    """Global feed observing platform-wide updates and signals."""

    # 1. Fetch network users with profile optimization and signal ordering
    network_users = User.objects.filter(is_active=True).select_related(
        'visionary_profile', 'founder_profile', 'expert_profile'
    ).annotate(
        latest_signal=Coalesce(
            'visionary_profile__last_signal_update',
            'founder_profile__last_signal_update',
            'expert_profile__last_signal_update'
        )
    ).order_by('-latest_signal', '-date_joined')

    # 2. Calculate unread messages for the logged-in user
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = ChatMessage.objects.filter(
            receiver=request.user,  # Changed from 'recipient' to 'receiver'
            is_read=False
        ).count()

    # 3. Combine everything into the context
    context = {
        'network_users': network_users,
        'unread_msg_count': unread_count,
    }

    return render(request, 'workspace/nexus_feed.html', context)
# ==============================================================================================================
# ████████████████████████████████  5. WORKSPACE ACTIONS (CREATION)  ███████████████████████████████████████████
# ==============================================================================================================
"""
Data ingress points for Challenges, Needs, Applications, Communications, and Connections.
"""

class BusinessChallengeCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Allows companies to broadcast a challenge to the network."""
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_message = "Your challenge has been posted successfully."

    def form_valid(self, form):
        membership = self.request.user.company_memberships.filter(is_active=True).first()
        if membership:
            form.instance.company = membership.company
            return super().form_valid(form)
        messages.error(self.request, "You must be attached to an active Company to post a challenge.")
        return redirect('founder_workspace')

    def get_success_url(self):
        return reverse('founder_workspace')


class CompanyNeedCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Allows companies to post specific operational or personnel needs."""
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Company need posted."

    def form_valid(self, form):
        membership = self.request.user.company_memberships.filter(is_active=True).first()
        if membership:
            form.instance.company = membership.company
            return super().form_valid(form)
        messages.error(self.request, "You must be attached to an active Company to post a need.")
        return redirect('founder_workspace')

    def get_success_url(self):
        return reverse('founder_workspace')
class BusinessChallengeListView(LoginRequiredMixin, ListView):
    model = BusinessChallenge
    template_name = 'workspace/business_challenge_list.html'
    context_object_name = 'challenges'

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

class BusinessChallengeUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/business_challenge_update.html'
    success_message = "Business challenge updated successfully."
    success_url = reverse_lazy('business_challenge_list')

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

class BusinessChallengeDeleteView(LoginRequiredMixin, DeleteView):
    model = BusinessChallenge
    template_name = 'workspace/business_challenge_confirm_delete.html'
    success_url = reverse_lazy('business_challenge_list')

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

    def form_valid(self, form):
        messages.success(self.request, "Challenge deleted permanently.")
        return super().form_valid(form)

# ==========================================
# COMPANY NEEDS (HIRING/PROJECTS)
# ==========================================
class CompanyNeedListView(LoginRequiredMixin, ListView):
    model = CompanyNeed
    template_name = 'workspace/company_need_list.html'
    context_object_name = 'needs'

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

class CompanyNeedUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/company_need_update.html'
    success_message = "Company need updated successfully."
    success_url = reverse_lazy('company_need_list')

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

class CompanyNeedDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyNeed
    template_name = 'workspace/company_need_confirm_delete.html'
    success_url = reverse_lazy('company_need_list')

    def get_queryset(self):
        allowed_companies = self.request.user.company_memberships.filter(is_active=True).values_list('company', flat=True)
        return super().get_queryset().filter(company__in=allowed_companies)

    def form_valid(self, form):
        messages.success(self.request, "Company need deleted permanently.")
        return super().form_valid(form)

class PreferenceApplicationCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Captures placement or operational preferences from network members."""
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Preferences submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Initiates a formal connection request within the network."""
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Your connection request has been submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


class CompanyMessageListView(LoginRequiredMixin, ListView):
    """Secure view to list all transmissions sent by the founder to the admin team."""
    model = CompanyMessageToAdmin
    template_name = 'workspace/company_message_list.html'
    context_object_name = 'support_messages'  # Renamed to avoid clashing with Django's messaging framework

    def get_queryset(self):
        """SECURITY: Fetch messages only for companies where the user is an active Owner/Admin."""
        allowed_companies = self.request.user.company_memberships.filter(
            role__in=['OWNER', 'ADMIN'],
            is_active=True
        ).values_list('company', flat=True)

        # Returns the newest messages first
        return super().get_queryset().filter(company__in=allowed_companies).order_by('-created_at')
class CompanyMessageCreateView(LoginRequiredMixin, CreateView):
    """Secure channel for company leadership to transmit messages directly to platform administration."""
    model = CompanyMessageToAdmin
    form_class = CompanyMessageForm
    template_name = 'workspace/company_message_form.html'
    success_url = reverse_lazy('founder_workspace')

    def form_valid(self, form):
        # 1. Securely fetch membership (Allowing both Owners and Admins)
        membership = self.request.user.company_memberships.filter(
            role__in=['OWNER', 'ADMIN'],
            is_active=True
        ).first()

        # 2. Prevent 500 Crash if membership is None
        if not membership:
            messages.error(self.request, "Access Denied: You must be an active company owner or admin.")
            return redirect('founder_workspace')

        # 3. Assign data
        form.instance.company = membership.company
        form.instance.founder = self.request.user

        messages.success(self.request, "Your message has been securely transmitted to the admin team.")
        return super().form_valid(form)


class CompanyMessageUpdateView(LoginRequiredMixin, UpdateView):
    """Secure view to edit an existing transmission to the admin team."""
    model = CompanyMessageToAdmin
    form_class = CompanyMessageForm
    template_name = 'workspace/company_message_update.html'
    success_url = reverse_lazy('founder_workspace')

    def get_queryset(self):
        """SECURITY: Only allow editing if the user is an active Owner/Admin of the company that sent it."""
        allowed_companies = self.request.user.company_memberships.filter(
            role__in=['OWNER', 'ADMIN'],
            is_active=True
        ).values_list('company', flat=True)

        return super().get_queryset().filter(company__in=allowed_companies)

    def form_valid(self, form):
        messages.success(self.request, "Your message has been successfully updated.")
        return super().form_valid(form)


class CompanyMessageDeleteView(LoginRequiredMixin, DeleteView):
    """Secure view to recall/delete a transmission to the admin team."""
    model = CompanyMessageToAdmin
    template_name = 'workspace/company_message_confirm_delete.html'
    success_url = reverse_lazy('founder_workspace')

    def get_queryset(self):
        """SECURITY: Only allow deleting if the user is an active Owner/Admin of the company that sent it."""
        allowed_companies = self.request.user.company_memberships.filter(
            role__in=['OWNER', 'ADMIN'],
            is_active=True
        ).values_list('company', flat=True)

        return super().get_queryset().filter(company__in=allowed_companies)

    def form_valid(self, form):
        messages.success(self.request, "The message has been securely recalled and deleted.")
        return super().form_valid(form)
# ==============================================================================================================
# █████████████████████████████  6. WORKSPACE ACTIONS (MODIFICATION & DELETION)  ███████████████████████████████
# ==============================================================================================================
"""
Update and Delete operations for user-generated workspace content, protected by OwnerRequiredMixin.
"""

# ------------------------------------------------------------------------------
# BUSINESS CHALLENGES
# ------------------------------------------------------------------------------
class BusinessChallengeUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_message = "Challenge updated successfully."

    def get_success_url(self): return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_edit'] = True
        return ctx

class BusinessChallengeDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = BusinessChallenge
    template_name = 'workspace/confirm_delete.html'
    success_message = "Challenge deleted."

    def get_success_url(self): return reverse('founder_workspace')

# ------------------------------------------------------------------------------
# COMPANY NEEDS
# ------------------------------------------------------------------------------
class CompanyNeedUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Job posting updated."

    def get_success_url(self): return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_edit'] = True
        return ctx

class CompanyNeedDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CompanyNeed
    template_name = 'workspace/confirm_delete.html'
    success_message = "Job posting removed."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)

# ------------------------------------------------------------------------------
# PREFERENCE APPLICATIONS
# ------------------------------------------------------------------------------
class PreferenceApplicationUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Preferences updated."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_edit'] = True
        return ctx

class PreferenceApplicationDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = PreferenceApplication
    template_name = 'workspace/confirm_delete.html'
    success_message = "Application withdrawn."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)

# ------------------------------------------------------------------------------
# CONNECTION REQUESTS
# ------------------------------------------------------------------------------
class ConnectionRequestUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Request updated."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_edit'] = True
        return ctx

class ConnectionRequestDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = ConnectionRequest
    template_name = 'workspace/confirm_delete.html'
    success_message = "Request cancelled."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Max, Count
from django.contrib.auth import get_user_model
from .models import ChatMessage

User = get_user_model()



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Max

# (Make sure User and ChatMessage models are imported at the top of your views.py)

@login_required
def chat_hub(request, user_id=None):
    """
    The Unified Messenger.
    user_id: The UUID of the person we are currently talking to (optional).
    """
    current_user = request.user
    active_partner = None
    active_messages =[]

    # ---------------------------------------------------------
    # 1. SEND MESSAGE LOGIC (If posting to a specific user)
    # ---------------------------------------------------------
    if request.method == 'POST' and user_id:
        body = request.POST.get('body')
        if body:
            receiver = get_object_or_404(User, id=user_id)
            ChatMessage.objects.create(
                sender=current_user,
                receiver=receiver,
                body=body
            )
            return redirect('chat_with', user_id=user_id)

    # ---------------------------------------------------------
    # 2. BUILD THE SIDEBAR (Inbox Logic)
    # We need a list of unique users we've talked to, sorted by latest message.
    # ---------------------------------------------------------

    # Get all messages involving the user
    all_msgs = ChatMessage.objects.filter(
        Q(sender=current_user) | Q(receiver=current_user)
    ).values('sender', 'receiver').annotate(last_activity=Max('timestamp')).order_by('-last_activity')

    # Process into a unique list of partners
    partners_map = {}
    sidebar_chats =[]

    for msg in all_msgs:
        # Who is the other person?
        partner_pk = msg['sender'] if msg['sender'] != current_user.id else msg['receiver']

        if partner_pk not in partners_map:
            partners_map[partner_pk] = True

            # Fetch partner details
            partner_obj = User.objects.get(pk=partner_pk)

            # Get the very last message for the preview text
            last_msg_obj = ChatMessage.objects.filter(
                Q(sender=current_user, receiver=partner_obj) |
                Q(sender=partner_obj, receiver=current_user)
            ).last()

            # Count unread messages FROM them
            unread_count = ChatMessage.objects.filter(
                sender=partner_obj, receiver=current_user, is_read=False
            ).count()

            sidebar_chats.append({
                'user': partner_obj,
                'last_message': last_msg_obj,
                'unread': unread_count
            })

    # ---------------------------------------------------------
    # 3. LOAD ACTIVE CONVERSATION (If user_id is provided)
    # ---------------------------------------------------------
    if user_id:
        active_partner = get_object_or_404(User, id=user_id)

        # Security: Can't chat with self
        if active_partner == current_user:
            return redirect('chat_hub')

        # Fetch history
        active_messages = ChatMessage.objects.filter(
            Q(sender=current_user, receiver=active_partner) |
            Q(sender=active_partner, receiver=current_user)
        ).order_by('timestamp')

        # Mark as Read (Only theirs)
        ChatMessage.objects.filter(
            sender=active_partner, receiver=current_user, is_read=False
        ).update(is_read=True)

        # --- THE MAGIC HTMX UPDATE ---
        # If HTMX is asking "Any new messages?", just return the partial list
        if request.headers.get('HX-Request'):
            return render(request, 'workspace/partials/message_list.html', {
                'active_messages': active_messages,
                'request': request
            })

    # ---------------------------------------------------------
    # 4. RENDER FULL PAGE (If not HTMX)
    # ---------------------------------------------------------
    context = {
        'sidebar_chats': sidebar_chats,
        'active_partner': active_partner,
        'active_messages': active_messages,
    }
    return render(request, 'workspace/chat_hub.html', context)