"""
Core_Link views module.
Core security layer for workspace access and dynamic routing mechanisms based on user roles.
"""
import uuid

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.http import HttpResponse
from django.db.models import Q, Max
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView, ListView

from opportunities.models import JobPost, JobApplication
from profiles.models import (
    VisionaryProfile, ExpertProfile, FounderProfile,
    Company, CompanyService, CompanyMilestone,
    BusinessChallenge, CompanyNeed
)
from .models import Team, JoinRequest, TeamMembership, ChatMessage
from .forms import (
    TeamProposalForm, JoinRequestForm,
    BusinessChallengeForm, CompanyNeedForm,
    PreferenceApplicationForm, ConnectionRequestForm,
    CompanyMessageForm
)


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
    if not user.is_authenticated:
        return reverse('login')
    if user.role == 'FOUNDER':
        return reverse('founder_workspace')
    elif user.role == 'VISIONARY':
        return reverse('visionary_action_page')
    elif user.role == 'EXPERT':
        return reverse('expert_action_page')
    return reverse('workspace_dashboard')


class WorkspaceDashboardView(LoginRequiredMixin, TemplateView):
    """Fallback / Universal Dashboard."""
    template_name = 'workspace/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['my_teams'] = Team.objects.filter(memberships__user=user).distinct()
        context['my_requests'] = user.connection_applications.all().order_by('-created_at')

        context['my_opportunities'] = JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at')

        context['my_applications'] = JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at')

        return context


class FounderWorkspaceView(LoginRequiredMixin, TemplateView):
    """Company Profile and Brand Management for Founders."""
    template_name = 'workspace/founder_workspace.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        p, _ = FounderProfile.objects.get_or_create(user=user)

        membership = user.company_memberships.filter(is_active=True).first()
        company = membership.company if membership else None

        services_qs = CompanyService.objects.none()
        milestones_qs = CompanyMilestone.objects.none()

        if company:
            services_qs = CompanyService.objects.filter(company=company).prefetch_related('gallery').order_by('order')
            milestones_qs = CompanyMilestone.objects.filter(company=company).order_by('-year')

        context['profile'] = p
        context['company'] = company
        context['services'] = services_qs
        context['milestones'] = milestones_qs

        return context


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
        'my_opportunities': JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at'),
        'my_applications': JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at'),
    }
    return render(request, 'workspace/visionary_action_page.html', context)


@login_required
def expert_action_page(request):
    """Primary operational console for Experts."""
    user = request.user

    context = {
        'page_title': 'Expert Workspace',
        'preferences': user.placement_preferences.all().order_by('-created_at'),
        'my_requests': user.connection_applications.all().order_by('-created_at'),
        'my_teams': Team.objects.filter(memberships__user=user).distinct(),
        'my_opportunities': JobPost.objects.filter(
            posted_by=user
        ).select_related('company', 'posted_by').order_by('-created_at'),
        'my_applications': JobApplication.objects.filter(
            applicant=user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at'),
    }
    return render(request, 'workspace/expert_action_page.html', context)

