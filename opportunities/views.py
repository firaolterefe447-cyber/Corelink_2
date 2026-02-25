# opportunities/views.py

from django.urls import reverse_lazy
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView
from django.shortcuts import redirect

from .models import JobPost
from .forms import OpportunitySubmissionForm
from profiles.models import Company


class OpportunityCreateView(LoginRequiredMixin, CreateView):
    """
    Production-grade view to handle secure creation of opportunities.
    """
    model = JobPost
    form_class = OpportunitySubmissionForm
    template_name = 'opportunities/workspace/create_opportunity.html'
    success_url = reverse_lazy('opportunities:workspace_list')

    def get_form_kwargs(self):
        """Inject the currently logged-in user into the form for security checks."""
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        """
        Executes ONLY if the form passes validation. 
        We use transaction.atomic() to ensure database integrity.
        """
        with transaction.atomic():
            opportunity = form.save(commit=False)
            opportunity.posted_by = self.request.user

            # 1. Routing the Attribution Logic based on the 'post_as' selection
            post_as = form.cleaned_data.get('post_as')

            if post_as == 'USER':
                opportunity.company = None
                opportunity.is_official_admin_post = False

            elif post_as == 'OFFICIAL_ADMIN':
                opportunity.company = None
                opportunity.is_official_admin_post = True
                opportunity.status = JobPost.Status.ACTIVE  # Admins bypass the pending queue!

            elif post_as.startswith('COMPANY_'):
                company_id = post_as.split('_')[1]
                # Secure Fetch: Double checking they didn't inject a fake ID
                company = Company.objects.filter(id=company_id).first()
                if company:
                    opportunity.company = company
                else:
                    form.add_error('post_as', "Invalid company selection.")
                    return self.form_invalid(form)

            # 2. Force status to PENDING for regular users
            if not (self.request.user.role == 'ADMIN' or self.request.user.is_staff):
                opportunity.status = JobPost.Status.PENDING

            opportunity.save()

            # Save the ManyToMany relationships (Skills)
            form.save_m2m()

        messages.success(
            self.request,
            "🚀 Opportunity submitted successfully! It is currently PENDING Admin approval."
        )
        return super().form_valid(form)


# Make sure JobApplication is imported at the top of your opportunities/views.py!
from .models import JobPost, JobApplication


class WorkspaceOpportunityListView(LoginRequiredMixin, ListView):
    """
    Dashboard view for users to see the status of the jobs they posted AND tracked connections.
    """
    model = JobPost
    template_name = 'opportunities/workspace/my_opportunities.html'
    context_object_name = 'my_opportunities'

    def get_queryset(self):
        # 1. WHAT THEY POSTED: Only show jobs THIS user posted
        return JobPost.objects.filter(
            posted_by=self.request.user
        ).select_related('company', 'posted_by').order_by('-created_at')

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get a context
        context = super().get_context_data(**kwargs)

        # 2. WHAT THEY APPLIED TO: Pass the Tracked Connections to the HTML
        context['my_applications'] = JobApplication.objects.filter(
            applicant=self.request.user
        ).select_related('job', 'job__company', 'job__posted_by').order_by('-created_at')

        return context
# opportunities/views.py (Append this to the file)

from django.views.generic import ListView, DetailView
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Prefetch

from .models import JobPost, JobApplication


# ------------------------------------------------------------------------
# THE PUBLIC FEED (THE DECK)
# ------------------------------------------------------------------------
# opportunities/views.py

from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
from watson import search as watson  # Import the Magic Library

from .models import JobPost
from .forms import OpportunitySearchForm


class OpportunityFeedView(ListView):
    model = JobPost
    template_name = 'opportunities/public/feed.html'
    context_object_name = 'opportunities'
    paginate_by = 20

    def get_queryset(self):
        # 1. Start with the Base Queryset (Only Active Jobs)
        # We use select_related to prevent N+1 DB queries (Optimization)
        base_queryset = JobPost.objects.filter(status=JobPost.Status.ACTIVE).select_related(
            'posted_by', 'company'
        ).prefetch_related('required_skills')

        # 2. Get the Form Data
        form = OpportunitySearchForm(self.request.GET)

        # 3. Apply Filters ONLY if form is valid
        if form.is_valid():
            q = form.cleaned_data.get('q')
            location = form.cleaned_data.get('location')
            job_type = form.cleaned_data.get('job_type')
            days_posted = form.cleaned_data.get('days_posted')

            # --- A. MAGIC SEARCH (Text Relevance) ---
            if q:
                # watson.filter() automatically sorts by relevance!
                # It puts "Python Developer" (Title) above "We use python" (Description)
                base_queryset = watson.filter(base_queryset, q)
            else:
                # If no keyword, sort by newest first
                base_queryset = base_queryset.order_by('-created_at')

            # --- B. STRICT FILTERING (Metadata) ---
            if location:
                # Case-insensitive match for location
                base_queryset = base_queryset.filter(location__icontains=location)

            if job_type:
                base_queryset = base_queryset.filter(job_type=job_type)

            if days_posted:
                # Time travel logic: Calculate the date threshold
                cutoff_date = timezone.now() - timedelta(days=int(days_posted))
                base_queryset = base_queryset.filter(created_at__gte=cutoff_date)

        else:
            # Fallback if form is broken (rare)
            base_queryset = base_queryset.order_by('-created_at')

        return base_queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pass the form back to the template so inputs remain filled after searching
        context['search_form'] = OpportunitySearchForm(self.request.GET)
        return context
# ------------------------------------------------------------------------
# THE DETAIL PAGE (THE GRAVITY WELL)
# ------------------------------------------------------------------------
from django.db.models import F
from django.views.generic import DetailView
from .models import JobPost, JobApplication


class OpportunityDetailView(DetailView):
    """
    Displays the Cover Image, Description, and Attribution securely
    while tracking view counts.
    """
    model = JobPost
    template_name = 'opportunities/public/detail.html'
    context_object_name = 'job'

    def get_queryset(self):
        # Security: Users can only view details of ACTIVE jobs via direct URL
        # Performance: select_related/prefetch_related reduces database hits
        return JobPost.objects.filter(status=JobPost.Status.ACTIVE).select_related(
            'posted_by', 'company'
        ).prefetch_related('required_skills')

    def get_object(self, queryset=None):
        # 1. Retrieve the object based on get_queryset filtering
        obj = super().get_object(queryset)

        # 2. Increment the view count securely at the database level.
        # This avoids race conditions and ensures the count is accurate.
        JobPost.objects.filter(pk=obj.pk).update(views_count=F('views_count') + 1)

        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Check if the logged-in user has already applied
        has_applied = False
        if self.request.user.is_authenticated:
            has_applied = JobApplication.objects.filter(
                job=self.object,
                applicant=self.request.user
            ).exists()

        context['has_applied'] = has_applied
        return context

# opportunities/views.py
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import JobPost, JobApplication

@login_required
@require_POST
def link_profile_action(request, pk):
    """
    Handles standard 1-click links AND Challenge Pitches.
    """
    job = get_object_or_404(JobPost, pk=pk, status=JobPost.Status.ACTIVE)

    # 1. Prevent creators from applying to their own posts
    if job.posted_by == request.user:
        messages.error(request, "You cannot apply to an opportunity you posted.")
        return redirect('opportunities:detail', pk=pk)

    # 2. Capture the Pitch/Cover Note (if they submitted one)
    # We slice [:280] to ensure it fits in the database securely like a Tweet.
    pitch_note = request.POST.get('cover_note', '').strip()[:280]

    # 3. Create the Link
    application, created = JobApplication.objects.get_or_create(
        job=job,
        applicant=request.user,
        defaults={
            'status': JobApplication.Status.LINKED,
            'cover_note': pitch_note  # Save the Pitch!
        }
    )

    if created:
        job.applications_count += 1
        job.save(update_fields=['applications_count'])
        messages.success(request, f"⚡ Success! Your profile & pitch were sent to the creator.")
    else:
        messages.info(request, "You have already linked your profile to this opportunity.")

    return redirect('opportunities:detail', pk=pk)
from django.core.exceptions import PermissionDenied
from django.views.generic import ListView
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden

# Assuming CompanyMember is in profiles.models
from profiles.models import CompanyMember


# ------------------------------------------------------------------------
# THE CREATOR DASHBOARD (APPLICANT BOARD)
# ------------------------------------------------------------------------
class ApplicantBoardView(LoginRequiredMixin, ListView):
    """
    The secure Kanban/List view for creators to review linked profiles.
    """
    model = JobApplication
    template_name = 'opportunities/workspace/applicant_board.html'
    context_object_name = 'applications'

    def dispatch(self, request, *args, **kwargs):
        # 1. SECURITY GATE: Fetch the job
        self.job = get_object_or_404(JobPost, pk=self.kwargs['pk'])

        # 2. AUTHORIZATION CHECK: Who is allowed to see these applicants?
        is_authorized = False

        if request.user.role == 'ADMIN' or request.user.is_staff:
            is_authorized = True  # Platform Admins have master access

        elif self.job.company:
            # If it's a company job, check if user is an OWNER or ADMIN of that company
            is_authorized = CompanyMember.objects.filter(
                user=request.user,
                company=self.job.company,
                role__in=['OWNER', 'ADMIN'],
                is_active=True
            ).exists()

        elif self.job.posted_by == request.user:
            # If it's a personal/collab post, only the creator can see it
            is_authorized = True

        if not is_authorized:
            raise PermissionDenied("You do not have clearance to view this pipeline.")

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        # PERFORMANCE: select_related the applicant user model so we don't hit the DB
        # 50 times to get 50 profile pictures.
        return JobApplication.objects.filter(job=self.job).select_related(
            'applicant'
        ).order_by('-match_score', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['job'] = self.job
        # Analytics for the dashboard
        context['total_linked'] = self.get_queryset().count()
        context['shortlisted_count'] = self.get_queryset().filter(status='SHORTLISTED').count()
        return context


# ------------------------------------------------------------------------
# THE PIPELINE ACTION (UPDATE STATUS)
# ------------------------------------------------------------------------
@login_required
@require_POST
def update_application_status(request, application_id):
    """
    Moves an applicant from LINKED -> SHORTLISTED -> REJECTED.
    """
    application = get_object_or_404(JobApplication, pk=application_id)
    job = application.job

    # 1. RE-VERIFY AUTHORIZATION (Never trust the frontend)
    is_authorized = False
    if request.user.role == 'ADMIN' or request.user.is_staff:
        is_authorized = True
    elif job.company:
        is_authorized = CompanyMember.objects.filter(
            user=request.user, company=job.company, role__in=['OWNER', 'ADMIN'], is_active=True
        ).exists()
    elif job.posted_by == request.user:
        is_authorized = True

    if not is_authorized:
        return HttpResponseForbidden("Unauthorized action.")

    # 2. GET THE NEW STATUS FROM THE FORM
    new_status = request.POST.get('status')

    # 3. VALIDATE AND UPDATE
    if new_status in dict(JobApplication.Status.choices):
        application.status = new_status
        application.save(update_fields=['status'])

        # UI Feedback
        if new_status == 'SHORTLISTED':
            messages.success(request, f"⭐ {application.applicant.full_name} has been Shortlisted!")
            # [FUTURE AI HOOK]: Trigger Email/Telegram notification to the applicant here
        elif new_status == 'REJECTED':
            messages.info(request, f"❌ {application.applicant.full_name} was removed from the pipeline.")

    return redirect('opportunities:applicant_board', pk=job.pk)


# opportunities/views.py
from django.views.generic.edit import UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.messages.views import SuccessMessageMixin


class OpportunityUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """Secure view to edit an existing opportunity."""
    model = JobPost
    form_class = OpportunitySubmissionForm
    template_name = 'opportunities/workspace/create_opportunity.html'  # We reuse the create template!
    success_message = "🚀 Opportunity updated successfully!"

    # Change this to whatever your workspace URL name actually is!
    success_url = reverse_lazy('visionary_action_page')

    def get_queryset(self):
        # SECURITY GATE: A user can only fetch and edit jobs THEY posted.
        if self.request.user.role == 'ADMIN' or self.request.user.is_staff:
            return JobPost.objects.all()  # Admins can edit anything
        return JobPost.objects.filter(posted_by=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_edit_mode'] = True  # Let the template know we are editing
        return context


class OpportunityDeleteView(LoginRequiredMixin, DeleteView):
    """Secure view to delete an opportunity."""
    model = JobPost
    template_name = 'opportunities/workspace/opportunity_confirm_delete.html'

    # Change this to whatever your workspace URL name actually is!
    success_url = reverse_lazy('visionary_action_page')

    def get_queryset(self):
        # SECURITY GATE: A user can only delete jobs THEY posted.
        if self.request.user.role == 'ADMIN' or self.request.user.is_staff:
            return JobPost.objects.all()
        return JobPost.objects.filter(posted_by=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.info(self.request, "🗑️ Opportunity permanently deleted.")
        return super().delete(request, *args, **kwargs)


@login_required
def inspect_applicant_profile(request, application_id):
    """
    Smart Redirect: Marks the application as 'VIEWED' exactly when
    the Creator clicks to look at the candidate's CoreLink profile.
    """
    application = get_object_or_404(JobApplication, pk=application_id)

    # Only update status if it is currently 'LINKED'
    if application.status == JobApplication.Status.LINKED:
        application.status = JobApplication.Status.VIEWED
        application.save(update_fields=['status'])

    # Redirect securely to the candidate's public profile
    return redirect(application.applicant.get_absolute_url())