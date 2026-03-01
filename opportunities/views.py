# opportunities/views.py

from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseForbidden
from django.utils import timezone
from datetime import timedelta
from watson import search as watson

from .models import JobPost, JobApplication
from .forms import OpportunitySubmissionForm, OpportunitySearchForm

# Assuming Project is in profiles.models based on your Challenge logic
from profiles.models import Company, CompanyMember, Project


# ==============================================================================
# HELPER: DRY PERMISSION CHECKER
# ==============================================================================
def can_manage_job(user, job):
    """Unified security check to prevent repeated code across recruiter views."""
    is_admin = getattr(user, 'role', None) == 'ADMIN' or user.is_staff
    if is_admin or job.posted_by == user:
        return True
    if job.company:
        return CompanyMember.objects.filter(
            user=user, company=job.company, role__in=['OWNER', 'ADMIN'], is_active=True
        ).exists()
    return False


# ==============================================================================
# 1. CREATION & MANAGEMENT (THE WORKSPACE)
# ==============================================================================

class OpportunityCreateView(LoginRequiredMixin, CreateView):
    model = JobPost
    form_class = OpportunitySubmissionForm
    template_name = 'opportunities/workspace/create_opportunity.html'
    success_url = reverse_lazy('opportunities:workspace_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            opportunity = form.save(commit=False)
            opportunity.posted_by = self.request.user
            is_admin = getattr(self.request.user, 'role', None) == 'ADMIN' or self.request.user.is_staff

            post_as = form.cleaned_data.get('post_as')

            if post_as == 'USER':
                opportunity.company = None
                opportunity.is_official_admin_post = False
            elif post_as == 'OFFICIAL_ADMIN':
                opportunity.company = None
                opportunity.is_official_admin_post = True
                opportunity.status = JobPost.Status.ACTIVE
            elif post_as.startswith('COMPANY_'):
                company_id = post_as.split('_')[1]
                company = Company.objects.filter(id=company_id).first()
                if company:
                    opportunity.company = company
                else:
                    form.add_error('post_as', "Invalid company selection.")
                    return self.form_invalid(form)

            if opportunity.external_url:
                opportunity.is_external = True

            # Force pending for non-admins to prevent spam
            if not is_admin:
                opportunity.status = JobPost.Status.PENDING

            opportunity.save()
            form.save_m2m()

        messages.success(self.request, "🚀 Opportunity submitted successfully!")
        return super().form_valid(form)


class WorkspaceOpportunityListView(LoginRequiredMixin, ListView):
    model = JobPost
    template_name = 'opportunities/workspace/my_opportunities.html'
    context_object_name = 'my_opportunities'

    def get_queryset(self):
        # Sort by most recent changes in the workspace
        return JobPost.objects.filter(posted_by=self.request.user).select_related('company').order_by('-updated_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['my_applications'] = JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related('job').order_by('-created_at')
        return context


class OpportunityUpdateView(LoginRequiredMixin, UpdateView):
    model = JobPost
    form_class = OpportunitySubmissionForm
    template_name = 'opportunities/workspace/create_opportunity.html'
    success_url = reverse_lazy('opportunities:workspace_list')
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        is_admin = getattr(self.request.user, 'role', None) == 'ADMIN' or self.request.user.is_staff
        if is_admin:
            return JobPost.objects.all()
        return JobPost.objects.filter(posted_by=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit_mode'] = True
        return context


class OpportunityDeleteView(LoginRequiredMixin, DeleteView):
    model = JobPost
    template_name = 'opportunities/workspace/opportunity_confirm_delete.html'
    success_url = reverse_lazy('opportunities:workspace_list')
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        is_admin = getattr(self.request.user, 'role', None) == 'ADMIN' or self.request.user.is_staff
        if is_admin:
            return JobPost.objects.all()
        return JobPost.objects.filter(posted_by=self.request.user)


# ==============================================================================
# 2. PUBLIC FEED & DISCOVERY
# ==============================================================================

class OpportunityFeedView(ListView):
    model = JobPost
    template_name = 'opportunities/public/feed.html'
    context_object_name = 'opportunities'
    paginate_by = 20

    def get_queryset(self):
        # 1. Base QuerySet (No ordering yet)
        base_queryset = JobPost.objects.filter(
            status=JobPost.Status.ACTIVE
        ).select_related(
            'posted_by', 'company'
        ).prefetch_related(
            'required_skills'
        )

        form = OpportunitySearchForm(self.request.GET)
        has_search_query = False

        if form.is_valid():
            q = form.cleaned_data.get('q')
            location = form.cleaned_data.get('location')
            job_type = form.cleaned_data.get('job_type')
            days_posted = form.cleaned_data.get('days_posted')
            is_remote = form.cleaned_data.get('is_remote')

            # 🧠 2. SEARCH TEXT (Watson applies Relevance Ranking)
            if q:
                base_queryset = watson.filter(base_queryset, q)
                has_search_query = True

            # Standard Filters
            if location:
                base_queryset = base_queryset.filter(location__icontains=location)
            if job_type:
                base_queryset = base_queryset.filter(job_type=job_type)
            if is_remote:
                base_queryset = base_queryset.filter(is_remote=True)
            if days_posted:
                cutoff_date = timezone.now() - timedelta(days=int(days_posted))
                base_queryset = base_queryset.filter(published_at__gte=cutoff_date)

        # 🚀 3. THE HYBRID RETURN LOGIC
        if has_search_query:
            return base_queryset
        else:
            return base_queryset.order_by('-published_at', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = OpportunitySearchForm(self.request.GET)
        return context


class OpportunityDetailView(DetailView):
    model = JobPost
    template_name = 'opportunities/public/detail.html'
    context_object_name = 'job'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return JobPost.objects.filter(status=JobPost.Status.ACTIVE).select_related(
            'posted_by', 'company'
        ).prefetch_related('required_skills')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # Use the thread-safe method from our newly upgraded models.py
        obj.increment_view()
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            # Check if user already applied
            context['has_applied'] = JobApplication.objects.filter(
                job=self.object, applicant=self.request.user
            ).exists()

            # 🔥 CRITICAL FIX: Pass the user's projects to the template so they can attach them for Challenge Mode!
            context['my_projects'] = Project.objects.filter(profile__user=self.request.user)

        return context


# ==============================================================================
# 3. APPLICATION LOGIC (THE LINK)
# ==============================================================================

@login_required
@require_POST
def link_profile_action(request, slug):
    """
    Handles internal applications and Challenge Mode logic.
    """
    job = get_object_or_404(JobPost, slug=slug, status=JobPost.Status.ACTIVE)

    if job.posted_by == request.user:
        messages.error(request, "You cannot apply to your own post.")
        return redirect('opportunities:detail', slug=slug)

    # 1. Capture Pitch (Updated to 2000 chars)
    pitch_note = request.POST.get('cover_note', '').strip()[:2000]

    # 2. Handle Attached Project (Challenge Mode)
    attached_project_id = request.POST.get('attached_project')
    attached_project = None

    if attached_project_id:
        attached_project = Project.objects.filter(id=attached_project_id, profile__user=request.user).first()

    # 3. Strict Challenge Validation
    if job.requires_challenge and not attached_project:
        messages.error(request, "❌ This role requires you to attach a specific Project as Proof of Work.")
        return redirect('opportunities:detail', slug=slug)

    # 4. Create Application safely
    try:
        with transaction.atomic():
            application, created = JobApplication.objects.get_or_create(
                job=job,
                applicant=request.user,
                defaults={
                    'status': JobApplication.Status.LINKED,
                    'cover_note': pitch_note,
                    'attached_project': attached_project
                }
            )

        if created:
            messages.success(request, "⚡ Application Submitted Successfully!")
        else:
            messages.info(request, "You have already applied for this role.")

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    return redirect('opportunities:detail', slug=slug)


@login_required
def track_external_application(request, slug):
    """
    Tracks clicks on 'Apply Externally' buttons and safely redirects.
    """
    job = get_object_or_404(JobPost, slug=slug)

    if job.external_url:
        # Optionally, log external clicks as pseudo-applications for metrics:
        if not JobApplication.objects.filter(job=job, applicant=request.user).exists():
            JobApplication.objects.create(
                job=job, applicant=request.user, status=JobApplication.Status.LINKED, cover_note="Redirected Externally"
            )
        return redirect(job.external_url)

    return redirect('opportunities:detail', slug=slug)


# ==============================================================================
# 4. RECRUITER DASHBOARD
# ==============================================================================

class ApplicantBoardView(LoginRequiredMixin, ListView):
    model = JobApplication
    template_name = 'opportunities/workspace/applicant_board.html'
    context_object_name = 'applications'

    def dispatch(self, request, *args, **kwargs):
        self.job = get_object_or_404(JobPost, slug=self.kwargs['slug'])

        if not can_manage_job(request.user, self.job):
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return JobApplication.objects.filter(job=self.job).select_related(
            'applicant', 'attached_project'
        ).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['job'] = self.job
        context['total_linked'] = self.get_queryset().count()
        return context


@login_required
@require_POST
def update_application_status(request, application_id):
    """
    Note: application_id is safe here because it refers to the JobApplication ID, not the JobPost.
    Redirect uses job.slug.
    """
    application = get_object_or_404(JobApplication, pk=application_id)
    job = application.job

    if not can_manage_job(request.user, job):
        return HttpResponseForbidden()

    new_status = request.POST.get('status')
    if new_status in dict(JobApplication.Status.choices):
        application.status = new_status
        application.save(update_fields=['status'])

        if new_status == 'SHORTLISTED':
            messages.success(request,
                             f"⭐ {application.applicant.get_full_name() or application.applicant.username} Shortlisted")
        elif new_status == 'REJECTED':
            messages.info(request, "Application Rejected")

    return redirect('opportunities:applicant_board', slug=job.slug)


@login_required
def inspect_applicant_profile(request, application_id):
    """
    Marks application as VIEWED when the recruiter clicks to see the profile.
    application_id refers to the JobApplication ID. Redirects use job.slug or user profile absolute url.
    """
    application = get_object_or_404(JobApplication, pk=application_id)
    job = application.job

    if can_manage_job(request.user, job) and application.status == JobApplication.Status.LINKED:
        application.status = JobApplication.Status.VIEWED
        application.save(update_fields=['status'])

    # Safely route to applicant's profile
    if hasattr(application.applicant, 'get_absolute_url'):
        return redirect(application.applicant.get_absolute_url())
    else:
        messages.success(request, f"Reviewing {application.applicant.username}'s application.")
        return redirect('opportunities:applicant_board', slug=job.slug)