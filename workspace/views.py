"""
Workspace Views
Handles the command centers, team management, and marketplace actions
for Founders, Visionaries, and Experts. Built with enterprise-grade
security mixins and role-based routing.
"""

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

# Local Imports
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    JoinRequest,
    PreferenceApplication,
    ConnectionRequest
)
from .forms import (
    BusinessChallengeForm,
    CompanyNeedForm,
    TeamProposalForm,
    JoinRequestForm,
    PreferenceApplicationForm,
    ConnectionRequestForm
)

# Initialize Logger
logger = logging.getLogger(__name__)
User = get_user_model()

class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Only allows the user who 'owns' the object to view/edit it.
    """
    def test_func(self):
        obj = self.get_object()
        # This assumes your model has a field named 'user' or 'founder'
        # Adjust 'user' to match the field name in your model (e.g., obj.founder.user)
        return obj.user == self.request.user
# ==============================================================================
# HELPER: ROLE-BASED REDIRECTION LOGIC
# ==============================================================================

def get_role_specific_dashboard(user):
    """
    Determines where to redirect the user based on their Role.
    Used in success_urls for shared forms (Teams, Requests, etc)
    and for generating 'Back' links in templates.
    """
    if not user.is_authenticated:
        return reverse('login')

    if user.role == 'FOUNDER':
        return reverse('founder_workspace')
    elif user.role == 'VISIONARY':
        return reverse('visionary_action_page')
    elif user.role == 'EXPERT':
        return reverse('expert_action_page')
    else:
        return reverse('workspace_dashboard')


# ==============================================================================
# SECTION 1: DASHBOARDS & LANDING PAGES
# ==============================================================================

class FounderWorkspaceView(LoginRequiredMixin, TemplateView):
    """
    The Command Center specifically for FOUNDERS.
    Now perfectly wired to the new Multi-Tenant Company Architecture.
    """
    template_name = 'workspace/founder_workspace.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # 1. Fetch the Company via the Bridge Table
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

        # 2. Shared Data (Project Teams)
        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        return context


class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """Generic/Fallback Workspace Dashboard."""
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        context['my_requests'] = user.connection_applications.all().order_by('-created_at')
        return context


@login_required
def visionary_action_page(request):
    """Dashboard for Visionaries (Builders/Talent)."""
    user = request.user
    my_teams = Team.objects.filter(
        memberships__user=user
    ).select_related('leader').distinct().order_by('-created_at')

    context = {
        'page_title': 'Visionary Workspace',
        'preferences': user.placement_preferences.all().order_by('-created_at'),
        'my_requests': user.connection_applications.all().order_by('-created_at'),
        'my_teams': my_teams,
    }
    return render(request, 'workspace/visionary_action_page.html', context)


@login_required
def expert_action_page(request):
    """Dashboard for Experts (Mentors/Consultants)."""
    user = request.user
    context = {
        'page_title': 'Expert Workspace',
        'preferences': user.placement_preferences.all().order_by('-created_at'),
        'my_requests': user.connection_applications.all().order_by('-created_at'),
        'my_teams': Team.objects.filter(memberships__user=user).distinct(),
    }
    return render(request, 'workspace/expert_action_page.html', context)


# ==============================================================================
# SECTION 2: TEAM LOGIC (Project Groups / Hackathons)
# ==============================================================================

@login_required
def create_team_proposal(request):
    """Creates a new Project Team or Hackathon Group."""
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
    """Public feed of all active teams seeking members."""
    teams = Team.objects.filter(status=Team.Status.APPROVED).order_by('-created_at')
    return render(request, 'workspace/team_nexus.html', {'teams': teams})


@login_required
def team_detail(request, team_id):
    """Detailed view of a team and application logic."""
    team = get_object_or_404(Team, id=team_id)
    is_member = TeamMembership.objects.filter(team=team, user=request.user).exists()
    has_pending_request = JoinRequest.objects.filter(
        team=team, applicant=request.user, status=JoinRequest.Status.PENDING
    ).exists()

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

    return render(request, 'workspace/team_detail.html', {
        'team': team,
        'is_member': is_member,
        'has_pending_request': has_pending_request,
        'form': form
    })


@login_required
def manage_team(request, team_id):
    """Ultimate management console for Team Leaders."""
    team = get_object_or_404(Team, id=team_id)

    # Security: Only the Leader can access this page
    if team.leader != request.user:
        messages.error(request, "Access Denied: You are not the leader of this unit.")
        return redirect('team_detail', team_id=team.id)

    pending_requests = team.join_requests.filter(status=JoinRequest.Status.PENDING).select_related('applicant')
    active_members = team.memberships.all().select_related('user')

    if request.method == 'POST':
        # A. TOGGLE RECRUITMENT STATUS
        if 'toggle_recruiting' in request.POST:
            team.is_recruiting = not team.is_recruiting
            team.save()
            status_msg = "OPEN 🟢" if team.is_recruiting else "CLOSED 🔴"
            messages.success(request, f"Recruitment channel is now {status_msg}")
            return redirect('manage_team', team_id=team.id)

        # B. HANDLE JOIN REQUESTS (Approve/Reject)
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

    return render(request, 'workspace/manage_team.html', {
        'team': team,
        'pending_requests': pending_requests,
        'active_members': active_members
    })


def nexus_feed(request):
    """
    The Nexus Feed: Displays all active users dynamically sorted by recent activity.
    """
    network_users = User.objects.filter(is_active=True).select_related(
        'visionary_profile', 'founder_profile', 'expert_profile'
    ).annotate(
        latest_signal=Coalesce(
            'visionary_profile__last_signal_update',
            'founder_profile__last_signal_update',
            'expert_profile__last_signal_update'
        )
    ).order_by('-latest_signal', '-date_joined')

    return render(request, 'workspace/nexus_feed.html', {'network_users': network_users})


# ==============================================================================
# SECTION 3: FOUNDER ACTIONS (Challenges & Needs)
# ==============================================================================

class BusinessChallengeCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_message = "Your challenge has been posted successfully."

    def form_valid(self, form):
        # SECURELY LINK TO INDEPENDENT COMPANY
        membership = self.request.user.company_memberships.filter(is_active=True).first()
        if membership:
            form.instance.company = membership.company
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be attached to an active Company to post a challenge.")
            return redirect('founder_workspace')

    def get_success_url(self):
        return reverse('founder_workspace')


class CompanyNeedCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Company need posted."

    def form_valid(self, form):
        # SECURELY LINK TO INDEPENDENT COMPANY
        membership = self.request.user.company_memberships.filter(is_active=True).first()
        if membership:
            form.instance.company = membership.company
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be attached to an active Company to post a need.")
            return redirect('founder_workspace')

    def get_success_url(self):
        return reverse('founder_workspace')


# ==============================================================================
# SECTION 4: MARKETPLACE ACTIONS (Talent/Expert)
# ==============================================================================

from django.urls import reverse


# (Keep your existing imports)

class PreferenceApplicationUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Preferences updated."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context

class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Your connection request has been submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


# ==============================================================================
# SECTION 5: SECURITY MIXIN (UPGRADED)
# ==============================================================================

class OwnerRequiredMixin(UserPassesTestMixin):
    """
    Enterprise-Grade Security Mixin.
    Ensures that only the owner of an object can Edit or Delete it.
    Now securely cross-checks Company Roles!
    """

    def test_func(self):
        obj = self.get_object()
        user = self.request.user

        # 1. Direct User Ownership (Preferences, Requests)
        if hasattr(obj, 'user') and obj.user == user:
            return True

        # 2. Team Leadership Ownership (Project Teams)
        if hasattr(obj, 'leader') and obj.leader == user:
            return True

        # 3. Company Ownership (Challenges, Needs)
        if hasattr(obj, 'company'):
            # Check if user is an OWNER or ADMIN of the company
            return user.company_memberships.filter(
                company=obj.company,
                is_active=True,
                role__in=['OWNER', 'ADMIN']
            ).exists()

        return False


# ==============================================================================
# SECTION 6: UPDATE & DELETE VIEWS
# ==============================================================================

# --- BUSINESS CHALLENGES ---
class BusinessChallengeUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_message = "Challenge updated successfully."

    def get_success_url(self): return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context


class BusinessChallengeDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = BusinessChallenge
    template_name = 'workspace/confirm_delete.html'
    success_message = "Challenge deleted."

    def get_success_url(self): return reverse('founder_workspace')


# --- COMPANY NEEDS ---
class CompanyNeedUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Job posting updated."

    def get_success_url(self): return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context


class CompanyNeedDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CompanyNeed
    template_name = 'workspace/confirm_delete.html'
    success_message = "Job posting removed."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context

class PreferenceApplicationDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = PreferenceApplication
    template_name = 'workspace/confirm_delete.html'
    success_message = "Application withdrawn."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)


# --- CONNECTION REQUESTS ---
from django.urls import reverse


class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Handles the 'Network' button for Visionaries/Experts.
    """
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Your connection request has been submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        user = self.request.user
        # Redirect based on specific roles (excluding Founder)
        if user.role == user.Role.VISIONARY:
            return reverse('visionary_action_page')
        elif user.role == user.Role.EXPERT:
            return reverse('expert_action_page')

        return reverse('workspace_dashboard')


class ConnectionRequestUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Request updated."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context
class ConnectionRequestDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = ConnectionRequest
    template_name = 'workspace/confirm_delete.html'
    success_message = "Request cancelled."

    def get_success_url(self): return get_role_specific_dashboard(self.request.user)
class PreferenceApplicationCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Preferences submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)
