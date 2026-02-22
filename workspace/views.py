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
from .models import Team
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Team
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

    # 1. FOUNDERS -> The Business Console
    if user.role == 'FOUNDER':
        return reverse('founder_workspace')

    # 2. VISIONARIES -> Visionary Landing
    elif user.role == 'VISIONARY':
        return reverse('visionary_action_page')

    # 3. EXPERTS -> Expert Landing
    elif user.role == 'EXPERT':
        return reverse('expert_action_page')

    # 4. OTHERS -> Generic Dashboard
    else:
        return reverse('workspace_dashboard')


# ==============================================================================
# SECTION 1: DASHBOARDS & LANDING PAGES
# ==============================================================================

class FounderWorkspaceView(LoginRequiredMixin, TemplateView):
    """
    The Command Center specifically for FOUNDERS.
    """
    template_name = 'workspace/founder_workspace.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # 1. Fetch Founder Profile
        founder_profile = getattr(user, 'founder_profile', None)

        if founder_profile:
            context['challenges'] = founder_profile.challenges.all().order_by('-created')[:5]
            context['needs'] = founder_profile.needs.all().order_by('-created')[:5]
            context['company_name'] = founder_profile.company_name
        else:
            context['challenges'] = []
            context['needs'] = []
            context['company_name'] = "My Company"

        # 2. Shared Data - FIXED: memberships__user
        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        return context


class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """
    Generic/Fallback Workspace Dashboard.
    """
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        # FIXED: memberships__user
        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        context['my_requests'] = user.connection_applications.all().order_by('-created')
        return context


@login_required
def visionary_action_page(request):
    """
    Dashboard for Visionaries (Builders/Talent).
    """
    user = request.user

    # 3. Fetch Teams Logic (Integrated from Dashboard)
    # Filter: Teams where user is a member (implies Leader usually too if they are in memberships)
    # select_related('leader'): Optimizes DB hits if you display the Team Leader's name
    # distinct(): Prevents duplicate teams
    # order_by('-created'): Shows newest teams first
    my_teams = Team.objects.filter(
        memberships__user=user
    ).select_related('leader').distinct().order_by('-created')

    context = {
        'page_title': 'Visionary Workspace',

        # 1. Fetch Career Preferences (Using the related_name from models.py)
        'preferences': user.placement_preferences.all().order_by('-created'),

        # 2. Fetch Connection Requests (Using the related_name from models.py)
        'my_requests': user.connection_applications.all().order_by('-created'),

        # 3. Pass the fetched teams to context
        'my_teams': my_teams,
    }

    return render(request, 'workspace/visionary_action_page.html', context)
@login_required
def expert_action_page(request):
    """
    Dashboard for Experts (Mentors/Consultants).
    """
    user = request.user

    context = {
        'page_title': 'Expert Workspace',

        # 1. Consulting/Gig Availability (Reusing Preference Model)
        'preferences': user.placement_preferences.all().order_by('-created'),

        # 2. Connection Requests
        'my_requests': user.connection_applications.all().order_by('-created'),

        # 3. Advisory/Team Roles - FIXED: memberships__user
        'my_teams': Team.objects.filter(memberships__user=user).distinct(),
    }

    return render(request, 'workspace/expert_action_page.html', context)


# ==============================================================================
# SECTION 2: TEAM LOGIC (Creation, Joining, Managing)
# ==============================================================================

# 1. CREATE TEAM (PROPOSAL)
@login_required
def create_team_proposal(request):
    if request.method == 'POST':
        form = TeamProposalForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.leader = request.user
            team.status = Team.Status.PENDING  # Default to Pending Admin Review
            team.save()

            # Add leader as first member
            TeamMembership.objects.create(team=team, user=request.user, role=TeamMembership.Role.LEADER)

            messages.success(request, f"Team '{team.name}' proposal submitted! Admin will review it shortly.")

            # Smart Redirect based on Role
            return redirect(get_role_specific_dashboard(request.user))
    else:
        form = TeamProposalForm()

    return render(request, 'workspace/create_team.html', {'form': form})


# 2. TEAM NEXUS (PUBLIC FEED)
def team_nexus(request):
    # Only show APPROVED teams
    teams = Team.objects.filter(status=Team.Status.APPROVED).order_by('-created')
    return render(request, 'workspace/team_nexus.html', {'teams': teams})


# 3. TEAM DETAIL & JOIN REQUEST
@login_required
def team_detail(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # Check if user is already a member
    is_member = TeamMembership.objects.filter(team=team, user=request.user).exists()
    # Check if user has a pending request
    has_pending_request = JoinRequest.objects.filter(team=team, applicant=request.user,
                                                     status=JoinRequest.Status.PENDING).exists()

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


# 4. MANAGE TEAM (FOR LEADERS)
@login_required
def manage_team(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # Security: Only leader can manage
    if team.leader != request.user:
        return redirect('team_nexus')

    pending_requests = team.join_requests.filter(status=JoinRequest.Status.PENDING)

    if request.method == 'POST':
        # CHECK FOR TOGGLE RECRUITING ACTION
        if 'toggle_recruiting' in request.POST:
            team.is_recruiting = not team.is_recruiting
            team.save()
            status_msg = "Open" if team.is_recruiting else "Closed"
            messages.success(request, f"Recruitment status updated to: {status_msg}")
            return redirect('manage_team', team_id=team.id)

        # CHECK FOR APPROVE/REJECT ACTION
        if 'action' in request.POST:
            req_id = request.POST.get('request_id')
            action = request.POST.get('action')

            join_req = get_object_or_404(JoinRequest, id=req_id, team=team)

            if action == 'approve':
                join_req.status = JoinRequest.Status.APPROVED
                join_req.save()
                TeamMembership.objects.create(team=team, user=join_req.applicant)
                messages.success(request, f"Welcome {join_req.applicant.first_name}!")

            elif action == 'reject':
                join_req.status = JoinRequest.Status.REJECTED
                join_req.save()
                messages.info(request, "Request rejected.")

            return redirect('manage_team', team_id=team.id)

    return render(request, 'workspace/manage_team.html', {
        'team': team,
        'pending_requests': pending_requests
    })


# 5. NEXUS FEED (USER DIRECTORY)
from django.shortcuts import render
from django.db.models.functions import Coalesce
from django.contrib.auth import get_user_model

User = get_user_model()

def nexus_feed(request):
    """
    The Nexus Feed: Displays all active users with their 'Currently' status.
    We use Coalesce to find the exact timestamp they last updated their profile,
    ensuring the most active users stay at the very top of the feed!
    """
    network_users = User.objects.filter(is_active=True).select_related(
        'visionary_profile',
        'founder_profile',
        'expert_profile'
    ).annotate(
        latest_signal=Coalesce(
            'visionary_profile__last_signal_update',
            'founder_profile__last_signal_update',
            'expert_profile__last_signal_update'
        )
    ).order_by('-latest_signal', '-date_joined')  # Sort by newest signal first

    context = {
        'network_users': network_users
    }
    return render(request, 'workspace/nexus_feed.html', context)

# ==============================================================================
# SECTION 3: FOUNDER ACTIONS (Challenges & Needs)
# ==============================================================================

class BusinessChallengeCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_message = "Your challenge has been posted successfully."

    def form_valid(self, form):
        if hasattr(self.request.user, 'founder_profile'):
            form.instance.company = self.request.user.founder_profile
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be a Founder to post a challenge.")
            return redirect('founder_workspace')

    def get_success_url(self):
        # Founders always go back to founder workspace
        return reverse('founder_workspace')


class CompanyNeedCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Company need posted."

    def form_valid(self, form):
        if hasattr(self.request.user, 'founder_profile'):
            form.instance.company = self.request.user.founder_profile
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be a Founder to post a need.")
            return redirect('founder_workspace')

    def get_success_url(self):
        # Founders always go back to founder workspace
        return reverse('founder_workspace')


# ==============================================================================
# SECTION 4: MARKETPLACE ACTIONS (Talent/Expert)
# ==============================================================================

from django.urls import reverse


# (Keep your existing imports)

class PreferenceApplicationCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Handles the 'Career' button for Visionaries & Experts.
    """
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Your career preferences have been saved."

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


class PreferenceApplicationUpdateView(LoginRequiredMixin,  SuccessMessageMixin, UpdateView):
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Preferences updated."

    def get_success_url(self):
        user = self.request.user
        # Redirect based on specific roles (excluding Founder)
        if user.role == user.Role.VISIONARY:
            return reverse('visionary_action_page')
        elif user.role == user.Role.EXPERT:
            return reverse('expert_action_page')

        return reverse('workspace_dashboard')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context



# ==============================================================================
# SECTION 5: SECURITY MIXIN
# ==============================================================================

class OwnerRequiredMixin(UserPassesTestMixin):
    """
    Ensures that only the owner of an object can Edit or Delete it.
    """

    def test_func(self):
        obj = self.get_object()
        user = self.request.user

        # 1. Direct User Ownership (Preferences, Requests, Teams)
        if hasattr(obj, 'user') and obj.user == user:
            return True
        if hasattr(obj, 'leader') and obj.leader == user:  # Changed from creator to leader based on Model
            return True

        # 2. Company Ownership (Challenges, Needs)
        if hasattr(obj, 'company') and hasattr(user, 'founder_profile'):
            return obj.company == user.founder_profile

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

    def get_success_url(self):
        return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context


class BusinessChallengeDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = BusinessChallenge
    template_name = 'workspace/confirm_delete.html'
    success_message = "Challenge deleted."

    def get_success_url(self):
        return reverse('founder_workspace')


# --- COMPANY NEEDS ---
class CompanyNeedUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_message = "Job posting updated."

    def get_success_url(self):
        return reverse('founder_workspace')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context


class CompanyNeedDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = CompanyNeed
    template_name = 'workspace/confirm_delete.html'
    success_message = "Job posting removed."

    def get_success_url(self):
        return reverse('founder_workspace')




    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context


class PreferenceApplicationDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = PreferenceApplication
    template_name = 'workspace/confirm_delete.html'
    success_message = "Application withdrawn."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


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


class ConnectionRequestUpdateView(LoginRequiredMixin,  SuccessMessageMixin, UpdateView):
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Request updated."

    def get_success_url(self):
        user = self.request.user
        # Redirect based on specific roles (excluding Founder)
        if user.role == user.Role.VISIONARY:
            return reverse('visionary_action_page')
        elif user.role == user.Role.EXPERT:
            return reverse('expert_action_page')

        return reverse('workspace_dashboard')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        return context
class ConnectionRequestDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = ConnectionRequest
    template_name = 'workspace/confirm_delete.html'
    success_message = "Request cancelled."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


@login_required
def manage_team(request, team_id):
    team = get_object_or_404(Team, id=team_id)

    # SECURITY: Only the Leader can access this page
    if team.leader != request.user:
        messages.error(request, "Access Denied: You are not the leader of this unit.")
        return redirect('team_detail', team_id=team.id)

    # Get Data
    pending_requests = team.join_requests.filter(status=JoinRequest.Status.PENDING).select_related('applicant')
    active_members = team.memberships.all().select_related('user')

    # HANDLE FORM SUBMISSIONS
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
            action = request.POST.get('action')  # 'approve' or 'reject'

            # Verify the request belongs to this team
            join_req = get_object_or_404(JoinRequest, id=req_id, team=team)

            if action == 'approve':
                # 1. Update Request Status
                join_req.status = JoinRequest.Status.APPROVED
                join_req.save()

                # 2. Add to Team Roster
                # Check if already a member to prevent duplicates
                if not TeamMembership.objects.filter(team=team, user=join_req.applicant).exists():
                    TeamMembership.objects.create(
                        team=team,
                        user=join_req.applicant,
                        role=TeamMembership.Role.MEMBER
                    )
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