import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import TemplateView, CreateView, ListView, DetailView, UpdateView, DeleteView

# Local Imports
from .models import (
    BusinessChallenge,
    CompanyNeed,
    Team,
    TeamMembership,
    PreferenceApplication,
    ConnectionRequest
)
from .forms import (
    BusinessChallengeForm,
    CompanyNeedForm,
    TeamForm,
    TeamMembershipForm,
    PreferenceApplicationForm,
    ConnectionRequestForm
)

# Initialize Logger
logger = logging.getLogger(__name__)


# ==============================================================================
# HELPER: ROLE-BASED REDIRECTION LOGIC
# ==============================================================================
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()

def nexus_feed(request):
    """
    The Nexus Feed: Displays all active users with their 'Right Now' status.
    We use select_related to grab Visionary, Founder, and Expert profiles
    in a single database query for speed.
    """
    network_users = User.objects.filter(is_active=True).select_related(
        'visionary_profile',
        'founder_profile',
        'expert_profile'
    ).order_by('-date_joined')[:100]  # Get latest 100 active users

    context = {
        'network_users': network_users
    }
    return render(request, 'workspace/nexus_feed.html', context)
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

        # 2. Shared Data
        context['my_teams'] = Team.objects.filter(members__user=user).distinct()
        return context


class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """
    Generic/Fallback Workspace Dashboard.
    """
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['my_teams'] = Team.objects.filter(members__user=user).distinct()
        context['my_requests'] = user.connection_applications.all().order_by('-created')
        return context


@login_required
def visionary_action_page(request):
    """
    Dashboard for Visionaries (Builders/Talent).
    """
    user = request.user

    context = {
        'page_title': 'Visionary Workspace',

        # 1. Fetch Career Preferences (Using the related_name from models.py)
        'preferences': user.placement_preferences.all().order_by('-created'),

        # 2. Fetch Connection Requests (Using the related_name from models.py)
        'my_requests': user.connection_applications.all().order_by('-created'),

        # 3. Fetch Teams (Where the user is a member)
        'my_teams': Team.objects.filter(members__user=user).distinct(),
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

        # 3. Advisory/Team Roles
        'my_teams': Team.objects.filter(members__user=user).distinct(),
    }

    return render(request, 'workspace/expert_action_page.html', context)
# ==============================================================================
# SECTION 2: FOUNDER ACTIONS (Challenges & Needs)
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
# SECTION 3: TEAM ACTIONS (Shared)
# ==============================================================================

class TeamCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Team
    form_class = TeamForm
    template_name = 'workspace/Form_team.html'
    success_message = "Team created successfully!"

    def form_valid(self, form):
        form.instance.creator = self.request.user
        response = super().form_valid(form)
        # Add creator as a FOUNDER member
        TeamMembership.objects.create(
            team=self.object,
            user=self.request.user,
            role="Creator",
            category=TeamMembership.RoleCategory.FOUNDER
        )
        return response

    def get_success_url(self):
        # Redirects to the specific dashboard for that user type upon completion
        return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        # Passes 'back_url' to the template so the "Return to Workspace" link is dynamic
        context = super().get_context_data(**kwargs)
        context['back_url'] = get_role_specific_dashboard(self.request.user)
        return context


class TeamMembershipCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = TeamMembership
    form_class = TeamMembershipForm
    template_name = 'workspace/submit_team_membership.html'
    success_message = "You have successfully joined the team."

    def dispatch(self, request, *args, **kwargs):
        self.team = get_object_or_404(Team, id=kwargs.get('team_id'))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.team = self.team
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


class TeamListView(LoginRequiredMixin, ListView):
    model = Team
    template_name = 'workspace/team_list.html'
    ordering = ['-created']


class TeamDetailView(LoginRequiredMixin, DetailView):
    model = Team
    template_name = 'workspace/team_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        team = self.get_object()
        context['user_is_member'] = team.members.filter(user=self.request.user).exists()
        return context


# ==============================================================================
# SECTION 4: MARKETPLACE ACTIONS (Talent/Expert)
# ==============================================================================

class PreferenceApplicationCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Handles the 'Career' button for Visionaries.
    """
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_message = "Your career preferences have been saved."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        # Redirect back to the Visionary Dashboard
        return reverse('visionary_action_page')

class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Handles the 'Network' button for Visionaries.
    """
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Your connection request has been submitted."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        # Redirect back to the Visionary Dashboard
        return reverse('visionary_action_page')

class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Used by anyone to request an intro.
    """
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_message = "Request received."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


# ==============================================================================
# SECURITY MIXIN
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
        if hasattr(obj, 'creator') and obj.creator == user:
            return True

        # 2. Company Ownership (Challenges, Needs)
        if hasattr(obj, 'company') and hasattr(user, 'founder_profile'):
            return obj.company == user.founder_profile

        return False


# ==============================================================================
# SECTION 5: UPDATE & DELETE VIEWS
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


# --- TEAMS ---
class TeamUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Team
    form_class = TeamForm
    template_name = 'workspace/Form_team.html'
    success_message = "Team details updated."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit'] = True
        # Ensure back button goes to correct dashboard during edit too
        context['back_url'] = get_role_specific_dashboard(self.request.user)
        return context


class TeamDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Team
    template_name = 'workspace/confirm_delete.html'
    success_message = "Team disbanded."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


# --- TEAM MEMBERSHIPS (Leave/Edit Role) ---
class TeamMembershipUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
    model = TeamMembership
    form_class = TeamMembershipForm
    template_name = 'workspace/submit_team_membership.html'
    success_message = "Role updated."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


class TeamMembershipDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    """
    Used for a user to 'Leave' a team.
    """
    model = TeamMembership
    template_name = 'workspace/confirm_delete.html'
    success_message = "You have left the team."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


# --- PREFERENCE APPLICATIONS ---
class PreferenceApplicationUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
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


class PreferenceApplicationDeleteView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, DeleteView):
    model = PreferenceApplication
    template_name = 'workspace/confirm_delete.html'
    success_message = "Application withdrawn."

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)


# --- CONNECTION REQUESTS ---
class ConnectionRequestUpdateView(LoginRequiredMixin, OwnerRequiredMixin, SuccessMessageMixin, UpdateView):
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

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)
# In workspace/views.py



    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return get_role_specific_dashboard(self.request.user)