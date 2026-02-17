from django.shortcuts import render
from django.views.generic import CreateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy

from .models import TeamFormationRequest, SupportRequest
from .forms import TeamRequestForm, SupportRequestForm


# 1. Dashboard – View all user requests
class WorkspaceDashboardView(LoginRequiredMixin, ListView):
    template_name = 'workspace/dashboard.html'
    context_object_name = 'team_requests'

    def get_queryset(self):
        return TeamFormationRequest.objects.filter(
            initiator=self.request.user
        ).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['support_requests'] = SupportRequest.objects.filter(
            user=self.request.user
        ).order_by('-created_at')
        return context


# 2. Create Team Formation Request
class TeamRequestCreateView(LoginRequiredMixin, CreateView):
    model = TeamFormationRequest
    form_class = TeamRequestForm
    template_name = 'workspace/team_form.html'

    # FIXED: Removed 'workspace:' and updated to a unique name
    success_url = reverse_lazy('workspace_dashboard')

    def form_valid(self, form):
        form.instance.initiator = self.request.user
        return super().form_valid(form)


# 3. Create Support Request
class SupportRequestCreateView(LoginRequiredMixin, CreateView):
    model = SupportRequest
    form_class = SupportRequestForm
    template_name = 'workspace/support_form.html'

    # FIXED: Removed 'workspace:' and updated to a unique name
    success_url = reverse_lazy('workspace_dashboard')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)