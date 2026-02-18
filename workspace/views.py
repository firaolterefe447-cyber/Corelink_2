import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import TemplateView, CreateView, ListView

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
from django.views.generic import DetailView, ListView
from .models import Team
# Initialize Logger
logger = logging.getLogger(__name__)


# ==============================================================================
# SECTION 1: DASHBOARD & NAVIGATION
# ==============================================================================

class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """
    Main Workspace Dashboard.
    Acts as the central hub for Founders, Visionaries, and Talents.
    """
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Example: Pass counts to the dashboard for quick stats
        context['my_teams_count'] = user.team_memberships.count()
        context['my_requests_count'] = user.connection_applications.count()

        return context


@login_required
def visionary_action_page(request):
    """
    Renders the Visionary-specific Action Page.
    Allows Visionaries to select between building a team, finding a job, or mentorship.
    """
    return render(request, 'workspace/visionary_action_page.html', {
        'page_title': 'Visionary Workspace'
    })


# ==============================================================================
# SECTION 2: BUSINESS CHALLENGES & NEEDS (FOUNDERS)
# ==============================================================================

class BusinessChallengeCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Allows a Founder to post a new Business Challenge.
    """
    model = BusinessChallenge
    form_class = BusinessChallengeForm
    template_name = 'workspace/submit_business_challenge.html'
    success_url = reverse_lazy('workspace:workspace_dashboard')
    success_message = "Your challenge has been posted successfully."

    def form_valid(self, form):
        # Automatically link to the user's FounderProfile
        # Note: Ensure the User model has a OneToOne or ForeignKey to FounderProfile
        if hasattr(self.request.user, 'founder_profile'):
            form.instance.company = self.request.user.founder_profile
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be a Founder to post a challenge.")
            return redirect('workspace:workspace_dashboard')


class CompanyNeedCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Allows a Founder to post a specific Company Need (Job/Role).
    """
    model = CompanyNeed
    form_class = CompanyNeedForm
    template_name = 'workspace/submit_company_need.html'
    success_url = reverse_lazy('workspace:workspace_dashboard')
    success_message = "Company need posted. Talents will be matched shortly."

    def form_valid(self, form):
        if hasattr(self.request.user, 'founder_profile'):
            form.instance.company = self.request.user.founder_profile
            return super().form_valid(form)
        else:
            messages.error(self.request, "You must be a Founder to post a need.")
            return redirect('workspace:workspace_dashboard')


# ==============================================================================
# SECTION 3: TEAMS & COLLABORATION
# ==============================================================================

class TeamCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Creates a new Team (Startup, Project, Hackathon).
    The user creating it is automatically set as the 'creator'.
    """
    model = Team
    form_class = TeamForm
    template_name = 'workspace/Form_team.html'
    success_url = reverse_lazy('workspace_dashboard')
    success_message = "Team '%(name)s' created successfully!"

    def form_valid(self, form):
        form.instance.creator = self.request.user
        response = super().form_valid(form)

        # Optional: Automatically add the creator as a 'FOUNDER' member of the team
        TeamMembership.objects.create(
            team=self.object,
            user=self.request.user,
            role="Creator",
            category=TeamMembership.RoleCategory.FOUNDER
        )
        return response


class TeamMembershipCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Adds a user to an existing Team.
    Expects 'team_id' in the URL kwargs.
    """
    model = TeamMembership
    form_class = TeamMembershipForm
    template_name = 'workspace/submit_team_membership.html'
    success_message = "You have successfully joined the team."

    def dispatch(self, request, *args, **kwargs):
        # Ensure the team actually exists before loading the form
        self.team = get_object_or_404(Team, id=kwargs.get('team_id'))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.team = self.team
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        # Redirect back to the Team Detail page (assuming you have one)
        # If not, redirect to dashboard
        return reverse_lazy('workspace:workspace_dashboard')


# ==============================================================================
# SECTION 4: MARKETPLACE & NETWORKING
# ==============================================================================

class PreferenceApplicationCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Talent (Expert/Student) application for the availability pool.
    """
    model = PreferenceApplication
    form_class = PreferenceApplicationForm
    template_name = 'workspace/submit_preference_application.html'
    success_url = reverse_lazy('workspace:workspace_dashboard')
    success_message = "Your preferences have been saved. We will contact you with matches."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ConnectionRequestCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Concierge service request (e.g., Intro to Investor).
    """
    model = ConnectionRequest
    form_class = ConnectionRequestForm
    template_name = 'workspace/submit_connection_request.html'
    success_url = reverse_lazy('workspace:workspace_dashboard')
    success_message = "Request received. An admin will review it shortly."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class TeamListView(LoginRequiredMixin, ListView):
    model = Team
    template_name = 'workspace/team_list.html'
    ordering = ['-created'] # Show newest first

class TeamDetailView(LoginRequiredMixin, DetailView):
    model = Team
    template_name = 'workspace/team_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        team = self.get_object()
        # Check if the current user is already a member
        context['user_is_member'] = team.members.filter(user=self.request.user).exists()
        return context