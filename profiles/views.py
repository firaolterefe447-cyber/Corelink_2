"""
Project Core_Link - Zero-Loss Structural Restoration
Role: Lead Systems Architect / AI Code Strategist
Status: Verified - Zero Logic Alteration, Complete Visual & Structural Reorganization.
"""

# ==============================================================================================================
# ███████████████████████████████  1. HEADER & UNIFIED IMPORTS  ████████████████████████████████████████████████
# ==============================================================================================================

import logging
from django.utils.text import slugify
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.core.exceptions import PermissionDenied
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Company
# Unified Models Imports
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from profiles.models import (
    FounderProfile, Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage, CompanyMilestone, CompanySocialLink, CompanyContactMethod,
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project, ProjectImage
)
# Retaining relative model imports strictly as found in original code to preserve non-interference rule
from .models import Company, CompanyMember, CompanyService

# Unified Forms Imports
from profiles.forms import (
    CompanyProfileUpdateForm, FounderPersonalUpdateForm, CompanyServiceForm,
    CompanyNewsForm, CompanyMilestoneForm, CompanySocialLinkForm, CompanyContactMethodForm,
    ExpertBioForm, ExpertCVForm, ExpertHeadlineForm, ExpertSkillForm,
    ExperienceForm, ProjectForm, ExpertCredentialForm, ExpertThoughtForm, JobPreferenceForm,
    VisionaryBioForm, LearningTargetForm, GrowthLogForm, VisionBlockForm, CertificationForm, VisionaryProjectForm,
    SocialLinkForm, ContactMethodForm, IdentityMediaForm
)
# Retaining relative form imports strictly as found in original code to preserve non-interference rule
from .forms import AddCompanyMemberForm

logger = logging.getLogger(__name__)


# ==============================================================================================================
# ██████████████████████████████  2. GLOBAL MIXINS & BASE CLASSES  ████████████████████████████████████████████
# ==============================================================================================================
"""
Foundation layer providing structural security and context injection across class-based views.
"""

class CompanyContextMixin:
    """
    Enterprise Security Mixin:
    Automatically fetches the user's active company and ensures they are an OWNER or ADMIN.
    """
    def get_company(self):
        membership = self.request.user.company_memberships.filter(
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        ).first()
        if not membership:
            raise PermissionDenied("You do not have administrative access to an active company.")
        return membership.company

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['company'] = self.get_company()
        return context


class CompanyAdminRequiredMixin(UserPassesTestMixin):
    """
    Refined Security: Only Owners and Admins get in.
    """
    def test_func(self):
        company = get_object_or_404(Company, slug=self.kwargs.get('slug'))
        return CompanyMember.objects.filter(
            company=company,
            user=self.request.user,
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        ).exists()


# ==============================================================================================================
# ██████████████████████████████████  3. THE ROUTING HUB  ██████████████████████████████████████████████████████
# ==============================================================================================================
"""
Central dashboard views and core entry points deciding where users and public visitors are routed.
"""

@login_required
def dashboard_view(request):
    """Central Command Center."""
    try:
        user = CustomUser.objects.get(pk=request.user.pk)
    except CustomUser.DoesNotExist:
        return redirect('logout')

    common_context = {
        'user': user,
        'avatar_url': user.get_avatar_url,
        'cover_image_url': user.get_cover_image_url,
        'social_links': user.social_links.all(),
        'contact_methods': user.contact_methods.all(),
    }

    if user.role == 'EXPERT':
        p, _ = ExpertProfile.objects.get_or_create(user=user)
        projects_qs = ExpertProject.objects.filter(profile=p).prefetch_related('gallery').order_by('order')
        context = {
            'profile': p, 'headlines': p.headlines.all().order_by('-is_primary'),
            'skills': p.skills.all(), 'experiences': p.experiences.all().order_by('-start_date'),
            'projects': projects_qs, 'credentials': p.credentials.all().order_by('-year'),
            'thoughts': p.thoughts.all().order_by('-created_at'), 'preferences': p.job_preferences.all(),
            **common_context
        }
        return render(request, 'dashboard/expert_main.html', context)

    elif user.role == 'VISIONARY':
        p, _ = VisionaryProfile.objects.get_or_create(user=user)
        context = {
            'profile': p, 'targets': p.learning_targets.all(), 'logs': p.growth_logs.all().order_by('-date'),
            'blocks': p.vision_blocks.all().order_by('order'),
            'certifications': p.certifications.all().order_by('-issue_date'),
            'projects': p.projects.all().prefetch_related('gallery').order_by('-created_at'),
            **common_context
        }
        return render(request, 'dashboard/visionary_main.html', context)

    elif user.role == 'FOUNDER':
        p, _ = FounderProfile.objects.get_or_create(user=user)

        # [FIXED LOGIC]: Get the company from the new CompanyMember table
        membership = user.company_memberships.filter(is_active=True).first()
        company = membership.company if membership else None

        services_qs = CompanyService.objects.none()
        milestones_qs = CompanyMilestone.objects.none()

        if company:
            # Query against the company, not the founder
            services_qs = CompanyService.objects.filter(company=company).prefetch_related('gallery').order_by('order')
            milestones_qs = CompanyMilestone.objects.filter(company=company).order_by('-year')

        context = {
            'profile': p,
            'company': company,  # Passed so dashboard can display company info
            'services': services_qs,
            'milestones': milestones_qs,
            **common_context
        }
        return render(request, 'dashboard/founder_main.html', context)

    return redirect('/admin/')


def public_profile_view(request, identifier):
    """
    Universal Profile Router.
    Checks if the identifier belongs to a Company first, then falls back to Users.
    """
    # ==========================================
    # 1. IS IT A COMPANY SLUG?
    # ==========================================
    company = Company.objects.filter(slug=identifier).first()
    if company:
        # Pass it to the company view function defined above in your views.py
        return company_public_profile(request, slug=company.slug)

    # ==========================================
    # 2. IS IT A PERSONAL PROFILE SLUG?
    # ==========================================
    target_user = None
    v_prof = VisionaryProfile.objects.filter(slug=identifier).first()
    e_prof = ExpertProfile.objects.filter(slug=identifier).first()
    f_prof = FounderProfile.objects.filter(slug=identifier).first()

    if v_prof:
        target_user = v_prof.user
    elif e_prof:
        target_user = e_prof.user
    elif f_prof:
        target_user = f_prof.user
    else:
        # 3. FALLBACK: Search by CoreLink ID (e.g., VIS-2024-001)
        target_user = get_object_or_404(CustomUser, corelink_id=identifier)

        # SEO Redirect: If found by ID, redirect to their proper Slug
        found_slug = getattr(target_user.visionary_profile, 'slug', None) if hasattr(target_user,
                                                                                     'visionary_profile') else getattr(
            target_user.expert_profile, 'slug', None) if hasattr(target_user, 'expert_profile') else getattr(
            target_user.founder_profile, 'slug', None) if hasattr(target_user, 'founder_profile') else None
        if found_slug:
            return redirect('public_profile', identifier=found_slug)

    # Gather Universal Network Data
    contact_methods = UniversalContactMethod.objects.filter(user=target_user).order_by('-created_at')
    social_links = UniversalSocialLink.objects.filter(user=target_user).order_by('order')

    # Render Expert
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile
        return render(request, 'profiles/public_expert.html', {
            'profile': profile, 'user': target_user, 'role_title': 'Expert',
            'contact_methods': contact_methods, 'social_links': social_links,
            'headlines': profile.headlines.all(), 'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at'),
            'job_preferences': profile.job_preferences.filter(is_active=True),
        })

    # Render Visionary
    if hasattr(target_user, 'visionary_profile'):
        profile = target_user.visionary_profile
        return render(request, 'profiles/public_visionary.html', {
            'profile': profile, 'user': target_user, 'role_title': 'Visionary',
            'contact_methods': contact_methods, 'social_links': social_links,
            'targets': profile.learning_targets.all(), 'blocks': profile.vision_blocks.all().order_by('order'),
            'logs': profile.growth_logs.all().order_by('-date'),
            'certifications': profile.certifications.all().order_by('-issue_date'),
            'projects': profile.projects.all().prefetch_related('gallery').order_by('-created_at'),
        })

    # Render Founder (Redirects directly to their Company page)
    if hasattr(target_user, 'founder_profile'):
        membership = target_user.company_memberships.filter(is_active=True).first()
        if membership:
            # Route them to their company's beautiful page
            return redirect('public_profile', identifier=membership.company.slug)
        else:
            # Absolute fallback if a founder somehow has no company yet
            profile = target_user.founder_profile
            return render(request, 'profiles/public_founder.html', {
                'profile': profile, 'user': target_user, 'role_title': 'Founder',
                'contact_methods': contact_methods, 'social_links': social_links,
            })

    raise Http404("Profile not found.")


# ==============================================================================================================
# ████████████████████████████████  4. THE FOUNDER / COMPANY CLUSTER  ██████████████████████████████████████████
# ==============================================================================================================
"""
Contains all views for public company profiles, founder settings, services, news, milestones, and networks.
"""

def company_public_profile(request, slug):
    """Renders the public company page at /p/company-name/"""
    company = get_object_or_404(Company, slug=slug)
    team_members = company.members.filter(is_active=True).select_related('user')
    services = company.services.filter(is_active=True).order_by('order')

    context = {
        'company': company,
        'team_members': team_members,
        'services': services,
        'milestones': company.milestones.all().order_by('-year'),
        'news_list': company.news_articles.filter(is_published=True).order_by('-published_date'),
    }
    return render(request, 'profiles/pages/company_public.html', context)


@login_required
def company_edit_profile(request, slug):
    """Allows editing of the Company profile by authorized users."""
    company = get_object_or_404(Company, slug=slug)

    is_authorized = CompanyMember.objects.filter(
        company=company, user=request.user, is_active=True,
        role__in=[CompanyMember.Role.OWNER, CompanyMember.Role.ADMIN]
    ).exists()

    if not is_authorized:
        raise PermissionDenied("You do not have administrative access to this company.")

    if request.method == 'POST':
        form = CompanyProfileUpdateForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile updated successfully!")
            return redirect('company_public_profile', slug=company.slug)
    else:
        form = CompanyProfileUpdateForm(instance=company)

    return render(request, 'profiles/pages/company_edit.html', {'form': form, 'company': company})


@login_required
def company_media_manage(request, slug):
    # Ensure user has access to this specific company (Security Check)
    company = get_object_or_404(Company, slug=slug, members__user=request.user)

    if request.method == 'POST':
        # Check if the user is uploading a Logo
        if 'logo' in request.FILES:
            company.logo = request.FILES['logo']
            company.save()
            return JsonResponse({'status': 'success', 'message': 'Logo updated successfully.'})

        # Check if the user is uploading a Cover Image
        elif 'cover_image' in request.FILES:
            company.cover_image = request.FILES['cover_image']
            company.save()
            return JsonResponse({'status': 'success', 'message': 'Cover updated successfully.'})

        # Handle Image Removal
        elif request.POST.get('action') == 'remove_logo':
            company.logo.delete(save=True)
            return JsonResponse({'status': 'success', 'message': 'Logo removed.'})

        elif request.POST.get('action') == 'remove_cover':
            company.cover_image.delete(save=True)
            return JsonResponse({'status': 'success', 'message': 'Cover removed.'})

        return JsonResponse({'status': 'error', 'message': 'Invalid request.'}, status=400)

    # Render Template
    context = {
        'company': company
    }
    return render(request, 'profiles/pages/company_media.html', context)
class FounderSettingsView(LoginRequiredMixin, UpdateView):
    """Handles personal profile settings specific to Founders."""
    model = FounderProfile
    form_class = FounderPersonalUpdateForm
    template_name = 'profiles/founder/pages/settings.html'
    success_url = reverse_lazy('founder_settings')

    def get_object(self): return get_object_or_404(FounderProfile, user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Personal settings updated.")
        return super().form_valid(form)


# ------------------------------------------------------------------------------
# COMPANY SERVICES
# ------------------------------------------------------------------------------
class ServiceListView(LoginRequiredMixin, CompanyContextMixin, ListView):
    """Lists company services for administrative views."""
    model = CompanyService
    template_name = 'profiles/founder/pages/service_list.html'
    context_object_name = 'services'

    def get_queryset(self):
        return CompanyService.objects.filter(company=self.get_company()).order_by('order')

class ServiceCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    """Deploys new services to the company's enterprise profile."""
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.company = self.get_company()
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ServiceGalleryImage.objects.create(service=self.object, image=image)
        messages.success(self.request, "Service deployed to enterprise profile.")
        return redirect(self.success_url)

class ServiceUpdateView(LoginRequiredMixin, CompanyContextMixin, UpdateView):
    """Updates configurations for an existing company service."""
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def get_queryset(self):
        return CompanyService.objects.filter(company=self.get_company())

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ServiceGalleryImage.objects.create(service=self.object, image=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                ServiceGalleryImage.objects.filter(id__in=delete_ids, service=self.object).delete()
        messages.success(self.request, "Service configurations updated.")
        return redirect(self.success_url)

class ServiceDeleteView(LoginRequiredMixin, CompanyContextMixin, DeleteView):
    """Removes a service from the company's enterprise profile."""
    model = CompanyService
    success_url = reverse_lazy('manage_services')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyService.objects.filter(company=self.get_company())


# ------------------------------------------------------------------------------
# COMPANY MILESTONES (TIMELINE)
# ------------------------------------------------------------------------------
class MilestoneListView(LoginRequiredMixin, CompanyContextMixin, ListView):
    """Lists historical timeline milestones for the company."""
    model = CompanyMilestone
    template_name = 'profiles/founder/pages/milestone_list.html'
    context_object_name = 'milestones'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company=self.get_company()).order_by('-year')

class MilestoneCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    """Adds a new timeline milestone to the company."""
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def form_valid(self, form):
        form.instance.company = self.get_company()
        messages.success(self.request, "Timeline milestone added.")
        return super().form_valid(form)

class MilestoneUpdateView(LoginRequiredMixin, CompanyContextMixin, UpdateView):
    """Updates an existing timeline milestone."""
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company=self.get_company())

class MilestoneDeleteView(LoginRequiredMixin, CompanyContextMixin, DeleteView):
    """Removes a milestone from the company's historical timeline."""
    model = CompanyMilestone
    success_url = reverse_lazy('manage_milestones')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company=self.get_company())


# ------------------------------------------------------------------------------
# COMPANY NEWS & PRESS
# ------------------------------------------------------------------------------
class NewsListView(LoginRequiredMixin, CompanyContextMixin, ListView):
    """Lists all press releases and news entries for the company."""
    model = CompanyNews
    template_name = 'profiles/founder/news/manage_list.html'
    context_object_name = 'news_list'

    def get_queryset(self):
        return CompanyNews.objects.filter(company=self.get_company()).order_by('-published_date')

class NewsCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    """Publishes a new press release for the company."""
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/founder/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def form_valid(self, form):
        with transaction.atomic():
            company = self.get_company()
            form.instance.company = company
            if not form.instance.slug:
                base_slug = slugify(form.instance.title)
                form.instance.slug = f"{base_slug}-{company.id.hex[:4]}"
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                NewsGalleryImage.objects.create(news=self.object, image=image)
        messages.success(self.request, "Press release published.")
        return redirect(self.success_url)

class NewsUpdateView(LoginRequiredMixin, CompanyContextMixin, UpdateView):
    """Updates an existing press release for the company."""
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/founder/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def get_queryset(self):
        return CompanyNews.objects.filter(company=self.get_company())

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                NewsGalleryImage.objects.create(news=self.object, image=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                NewsGalleryImage.objects.filter(id__in=delete_ids, news=self.object).delete()
        messages.success(self.request, "Press release updated.")
        return redirect(self.success_url)

class NewsDetailView(DetailView):
    """Public view for reading a specific company press release or news article."""
    model = CompanyNews
    # UPDATE THIS LINE TO MATCH YOUR ACTUAL FOLDER STRUCTURE:
    template_name = 'profiles/founder/news/detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        # Ensure only published news can be viewed publicly
        return CompanyNews.objects.filter(is_published=True)
class NewsDeleteView(LoginRequiredMixin, CompanyContextMixin, DeleteView):
    """Removes a press release from the company's records."""
    model = CompanyNews
    success_url = reverse_lazy('manage_news_list')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyNews.objects.filter(company=self.get_company())


# ------------------------------------------------------------------------------
# COMPANY NETWORK (SOCIAL & CONTACTS)
# ------------------------------------------------------------------------------
class CompanyNetworkListView(LoginRequiredMixin, CompanyContextMixin, ListView):
    """Lists enterprise-level social links and contact methods."""
    template_name = 'profiles/founder/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return CompanySocialLink.objects.filter(company=self.get_company()).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = CompanyContactMethod.objects.filter(company=self.get_company()).order_by('-created_at')
        return context

class CompanySocialCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    """Adds a social network link to the company profile."""
    model = CompanySocialLink
    form_class = CompanySocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.company = self.get_company()
        messages.success(self.request, "Company social link added.")
        return super().form_valid(form)

class CompanySocialUpdateView(LoginRequiredMixin, CompanyContextMixin, UpdateView):
    """Updates a company social link."""
    model = CompanySocialLink
    form_class = CompanySocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')
    def get_queryset(self): return CompanySocialLink.objects.filter(company=self.get_company())

class CompanySocialDeleteView(LoginRequiredMixin, CompanyContextMixin, DeleteView):
    """Removes a company social link."""
    model = CompanySocialLink
    template_name = 'profiles/founder/pages/confirm_delete.html'
    success_url = reverse_lazy('manage_network')
    def get_queryset(self): return CompanySocialLink.objects.filter(company=self.get_company())

class CompanyContactCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    """Adds a contact method to the company profile."""
    model = CompanyContactMethod
    form_class = CompanyContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.company = self.get_company()
        messages.success(self.request, "Company contact method added.")
        return super().form_valid(form)

class CompanyContactUpdateView(LoginRequiredMixin, CompanyContextMixin, UpdateView):
    """Updates a company contact method."""
    model = CompanyContactMethod
    form_class = CompanyContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')
    def get_queryset(self): return CompanyContactMethod.objects.filter(company=self.get_company())

class CompanyContactDeleteView(LoginRequiredMixin, CompanyContextMixin, DeleteView):
    """Removes a company contact method."""
    model = CompanyContactMethod
    template_name = 'profiles/founder/pages/confirm_delete.html'
    success_url = reverse_lazy('manage_network')
    def get_queryset(self): return CompanyContactMethod.objects.filter(company=self.get_company())


# ==============================================================================================================
# ████████████████████████████████████  5. THE EXPERT CLUSTER  █████████████████████████████████████████████████
# ==============================================================================================================
"""
Contains all views and operations native to the Expert role (Bio, Skills, Projects, Network, etc.).
"""

# --- EXPERT: Settings & CV ---
class ExpertSettingsView(LoginRequiredMixin, UpdateView):
    """Manages Expert Bio, Location, and CV Upload."""
    model = ExpertProfile
    form_class = ExpertBioForm
    template_name = 'dashboard/expert/pages/settings.html'
    success_url = reverse_lazy('dashboard')

    def get_object(self):
        return get_object_or_404(ExpertProfile, user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['cv_form'] = ExpertCVForm(self.request.POST, self.request.FILES, instance=self.object)
        else:
            context['cv_form'] = ExpertCVForm(instance=self.object)
        return context

    def form_valid(self, form):
        self.object = form.save()
        context = self.get_context_data()
        cv_form = context['cv_form']
        if cv_form.is_valid():
            cv_form.save()
            messages.success(self.request, "Profile & CV updated.")
        else:
            messages.warning(self.request, "Profile saved, but CV had errors.")
        return super().form_valid(form)


# --- EXPERT: Headlines ---
class HeadlineListView(LoginRequiredMixin, ListView):
    """Lists expert profile headlines."""
    model = ExpertHeadline
    template_name = 'dashboard/expert/pages/headline_list.html'
    context_object_name = 'headlines'

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user).order_by('-is_primary', 'order')

class HeadlineCreateView(LoginRequiredMixin, CreateView):
    """Adds a new headline to the expert profile."""
    model = ExpertHeadline
    form_class = ExpertHeadlineForm
    template_name = 'dashboard/expert/pages/headline_form.html'
    success_url = reverse_lazy('manage_headlines')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Headline added.")
        return super().form_valid(form)

class HeadlineUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing expert headline."""
    model = ExpertHeadline
    form_class = ExpertHeadlineForm
    template_name = 'dashboard/expert/pages/headline_form.html'
    success_url = reverse_lazy('manage_headlines')

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user)

class HeadlineDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert headline."""
    model = ExpertHeadline
    success_url = reverse_lazy('manage_headlines')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user)


# --- EXPERT: Skills ---
class SkillListView(LoginRequiredMixin, ListView):
    """Lists expert technical and soft skills."""
    model = ExpertSkill
    template_name = 'dashboard/expert/pages/skill_list.html'
    context_object_name = 'skills'

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user).order_by('level', 'name')

class SkillCreateView(LoginRequiredMixin, CreateView):
    """Adds a new skill to the expert profile."""
    model = ExpertSkill
    form_class = ExpertSkillForm
    template_name = 'dashboard/expert/pages/skill_form.html'
    success_url = reverse_lazy('manage_skills')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Skill added.")
        return super().form_valid(form)

class SkillUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an expert skill."""
    model = ExpertSkill
    form_class = ExpertSkillForm
    template_name = 'dashboard/expert/pages/skill_form.html'
    success_url = reverse_lazy('manage_skills')

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user)

class SkillDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert skill."""
    model = ExpertSkill
    success_url = reverse_lazy('manage_skills')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user)


# --- EXPERT: Experience ---
class ExperienceListView(LoginRequiredMixin, ListView):
    """Lists professional experiences of an expert."""
    model = ExpertExperience
    template_name = 'dashboard/expert/pages/experience_list.html'
    context_object_name = 'experiences'

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user).order_by('-is_current', '-start_date')

class ExperienceCreateView(LoginRequiredMixin, CreateView):
    """Adds a new professional experience to the expert profile."""
    model = ExpertExperience
    form_class = ExperienceForm
    template_name = 'dashboard/expert/pages/experience_form.html'
    success_url = reverse_lazy('manage_experience')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Experience updated.")
        return super().form_valid(form)

class ExperienceUpdateView(LoginRequiredMixin, UpdateView):
    """Updates a professional experience block."""
    model = ExpertExperience
    form_class = ExperienceForm
    template_name = 'dashboard/expert/pages/experience_form.html'
    success_url = reverse_lazy('manage_experience')

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user)

class ExperienceDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a professional experience block."""
    model = ExpertExperience
    success_url = reverse_lazy('manage_experience')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user)


# --- EXPERT: Projects ---
class ProjectListView(LoginRequiredMixin, ListView):
    """Lists portfolio projects belonging to an expert."""
    model = ExpertProject
    template_name = 'dashboard/expert/pages/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user).order_by('order')

class ProjectCreateView(LoginRequiredMixin, CreateView):
    """Adds a new project to the expert portfolio."""
    model = ExpertProject
    form_class = ProjectForm
    template_name = 'dashboard/expert/pages/project_form.html'
    success_url = reverse_lazy('manage_projects')

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.profile = self.request.user.expert_profile
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ProjectGalleryImage.objects.create(project=self.object, image=image)
        messages.success(self.request, "Project added.")
        return redirect(self.success_url)

class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing expert portfolio project."""
    model = ExpertProject
    form_class = ProjectForm
    template_name = 'dashboard/expert/pages/project_form.html'
    success_url = reverse_lazy('manage_projects')

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ProjectGalleryImage.objects.create(project=self.object, image=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                ProjectGalleryImage.objects.filter(id__in=delete_ids, project=self.object).delete()
        messages.success(self.request, "Project updated.")
        return redirect(self.success_url)

class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert portfolio project."""
    model = ExpertProject
    success_url = reverse_lazy('manage_projects')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user)


# --- EXPERT: Credentials ---
class CredentialListView(LoginRequiredMixin, ListView):
    """Lists credentials and certifications for an expert."""
    model = ExpertCredential
    template_name = 'dashboard/expert/pages/credential_list.html'
    context_object_name = 'credentials'

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user).order_by('-year')

class CredentialCreateView(LoginRequiredMixin, CreateView):
    """Adds a new credential to the expert profile."""
    model = ExpertCredential
    form_class = ExpertCredentialForm
    template_name = 'dashboard/expert/pages/credential_form.html'
    success_url = reverse_lazy('manage_credentials')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Credential added.")
        return super().form_valid(form)

class CredentialUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an expert credential."""
    model = ExpertCredential
    form_class = ExpertCredentialForm
    template_name = 'dashboard/expert/pages/credential_form.html'
    success_url = reverse_lazy('manage_credentials')

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user)

class CredentialDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert credential."""
    model = ExpertCredential
    success_url = reverse_lazy('manage_credentials')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user)


# --- EXPERT: Thoughts ---
class ThoughtListView(LoginRequiredMixin, ListView):
    """Lists published thoughts/articles by an expert."""
    model = ExpertThought
    template_name = 'dashboard/expert/pages/thought_list.html'
    context_object_name = 'thoughts'

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user).order_by('-created_at')

class ThoughtCreateView(LoginRequiredMixin, CreateView):
    """Publishes a new thought/article."""
    model = ExpertThought
    form_class = ExpertThoughtForm
    template_name = 'dashboard/expert/pages/thought_form.html'
    success_url = reverse_lazy('manage_thoughts')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Thought published.")
        return super().form_valid(form)

class ThoughtUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an expert thought/article."""
    model = ExpertThought
    form_class = ExpertThoughtForm
    template_name = 'dashboard/expert/pages/thought_form.html'
    success_url = reverse_lazy('manage_thoughts')

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user)

class ThoughtDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert thought/article."""
    model = ExpertThought
    success_url = reverse_lazy('manage_thoughts')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user)


# --- EXPERT: Job Preferences ---
class PreferenceListView(LoginRequiredMixin, ListView):
    """Lists current job preferences for an expert."""
    model = JobPreference
    template_name = 'dashboard/expert/pages/preference_list.html'
    context_object_name = 'preferences'

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)

class PreferenceCreateView(LoginRequiredMixin, CreateView):
    """Adds a new job preference."""
    model = JobPreference
    form_class = JobPreferenceForm
    template_name = 'dashboard/expert/pages/preference_form.html'
    success_url = reverse_lazy('manage_preferences')

    def form_valid(self, form):
        form.instance.expert = self.request.user.expert_profile
        messages.success(self.request, "Preference saved.")
        return super().form_valid(form)

class PreferenceUpdateView(LoginRequiredMixin, UpdateView):
    """Updates a job preference."""
    model = JobPreference
    form_class = JobPreferenceForm
    template_name = 'dashboard/expert/pages/preference_form.html'
    success_url = reverse_lazy('manage_preferences')

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)

class PreferenceDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a job preference."""
    model = JobPreference
    success_url = reverse_lazy('manage_preferences')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)


# --- EXPERT: Network (Socials & Contacts) ---
class ExpertNetworkListView(LoginRequiredMixin, ListView):
    """Lists network connectivity data for an expert."""
    template_name = 'dashboard/expert/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context

class ExpertSocialCreateView(LoginRequiredMixin, CreateView):
    """Adds a social link to the expert network profile."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social added.")
        return super().form_valid(form)

class ExpertSocialUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an expert social link."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

class ExpertSocialDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert social link."""
    model = UniversalSocialLink
    success_url = reverse_lazy('expert_network')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

class ExpertContactCreateView(LoginRequiredMixin, CreateView):
    """Adds a contact method to the expert network profile."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact added.")
        return super().form_valid(form)

class ExpertContactUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an expert contact method."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)

class ExpertContactDeleteView(LoginRequiredMixin, DeleteView):
    """Removes an expert contact method."""
    model = UniversalContactMethod
    success_url = reverse_lazy('expert_network')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


# ==============================================================================================================
# █████████████████████████████████  6. THE VISIONARY CLUSTER  █████████████████████████████████████████████████
# ==============================================================================================================
"""
Contains all views and operations native to the Visionary role (Targets, Logs, Certs, etc.).
"""

# --- VISIONARY: Settings ---
class VisionarySettingsView(LoginRequiredMixin, UpdateView):
    """Manages Visionary Bio and Mission Statements."""
    model = VisionaryProfile
    form_class = VisionaryBioForm
    template_name = 'dashboard/visionary/pages/settings.html'
    success_url = reverse_lazy('dashboard')

    def get_object(self):
        return get_object_or_404(VisionaryProfile, user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Profile updated.")
        return super().form_valid(form)


# --- VISIONARY: Learning Targets ---
class TargetListView(LoginRequiredMixin, ListView):
    """Lists educational or growth targets for a visionary."""
    model = LearningTarget
    template_name = 'dashboard/visionary/pages/target_list.html'
    context_object_name = 'targets'

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user).order_by('-progress_bar')

class TargetCreateView(LoginRequiredMixin, CreateView):
    """Adds a new learning target."""
    model = LearningTarget
    form_class = LearningTargetForm
    template_name = 'dashboard/visionary/pages/target_form.html'
    success_url = reverse_lazy('visionary_targets')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Target added.")
        return super().form_valid(form)

class TargetUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing learning target."""
    model = LearningTarget
    form_class = LearningTargetForm
    template_name = 'dashboard/visionary/pages/target_form.html'
    success_url = reverse_lazy('visionary_targets')

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user)

class TargetDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a learning target."""
    model = LearningTarget
    success_url = reverse_lazy('visionary_targets')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Growth Logs ---
class LogListView(LoginRequiredMixin, ListView):
    """Lists progress logs documenting a visionary's growth."""
    model = GrowthLog
    template_name = 'dashboard/visionary/pages/log_list.html'
    context_object_name = 'logs'

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user).order_by('-date')

class LogCreateView(LoginRequiredMixin, CreateView):
    """Creates a new growth log entry."""
    model = GrowthLog
    form_class = GrowthLogForm
    template_name = 'dashboard/visionary/pages/log_form.html'
    success_url = reverse_lazy('visionary_logs')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Log added.")
        return super().form_valid(form)

class LogUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing growth log entry."""
    model = GrowthLog
    form_class = GrowthLogForm
    template_name = 'dashboard/visionary/pages/log_form.html'
    success_url = reverse_lazy('visionary_logs')

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user)

class LogDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a growth log entry."""
    model = GrowthLog
    success_url = reverse_lazy('visionary_logs')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Vision Blocks ---
class BlockListView(LoginRequiredMixin, ListView):
    """Lists structural blocks outlining the visionary's long-term plan."""
    model = VisionBlock
    template_name = 'dashboard/visionary/pages/block_list.html'
    context_object_name = 'blocks'

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user).order_by('order')

class BlockCreateView(LoginRequiredMixin, CreateView):
    """Adds a new structural block to the visionary plan."""
    model = VisionBlock
    form_class = VisionBlockForm
    template_name = 'dashboard/visionary/pages/block_form.html'
    success_url = reverse_lazy('visionary_blocks')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Block created.")
        return super().form_valid(form)

class BlockUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing structural block."""
    model = VisionBlock
    form_class = VisionBlockForm
    template_name = 'dashboard/visionary/pages/block_form.html'
    success_url = reverse_lazy('visionary_blocks')

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user)

class BlockDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a structural block from the visionary plan."""
    model = VisionBlock
    success_url = reverse_lazy('visionary_blocks')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Certifications ---
class CertListView(LoginRequiredMixin, ListView):
    """Lists earned certifications for a visionary."""
    model = Certification
    template_name = 'dashboard/visionary/pages/cert_list.html'
    context_object_name = 'certs'

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user).order_by('-issue_date')

class CertCreateView(LoginRequiredMixin, CreateView):
    """Adds an earned certification to the visionary profile."""
    model = Certification
    form_class = CertificationForm
    template_name = 'dashboard/visionary/pages/cert_form.html'
    success_url = reverse_lazy('visionary_certs')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Certification added.")
        return super().form_valid(form)

class CertUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing certification entry."""
    model = Certification
    form_class = CertificationForm
    template_name = 'dashboard/visionary/pages/cert_form.html'
    success_url = reverse_lazy('visionary_certs')

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user)

class CertDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a certification from the visionary profile."""
    model = Certification
    success_url = reverse_lazy('visionary_certs')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Projects ---
class VisProjectListView(LoginRequiredMixin, ListView):
    """Lists active/past projects spearheaded by a visionary."""
    model = Project
    template_name = 'dashboard/visionary/pages/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return Project.objects.filter(profile__user=self.request.user).order_by('-created_at')

class VisProjectCreateView(LoginRequiredMixin, CreateView):
    """Adds a new project to the visionary portfolio."""
    model = Project
    form_class = VisionaryProjectForm
    template_name = 'dashboard/visionary/pages/project_form.html'
    success_url = reverse_lazy('visionary_projects')

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.profile = self.request.user.visionary_profile
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ProjectImage.objects.create(project=self.object, file=image)
        messages.success(self.request, "Project created.")
        return redirect(self.success_url)

class VisProjectUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing visionary project."""
    model = Project
    form_class = VisionaryProjectForm
    template_name = 'dashboard/visionary/pages/project_form.html'
    success_url = reverse_lazy('visionary_projects')

    def get_queryset(self):
        return Project.objects.filter(profile__user=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ProjectImage.objects.create(project=self.object, file=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                ProjectImage.objects.filter(id__in=delete_ids, project=self.object).delete()
        messages.success(self.request, "Project updated.")
        return redirect(self.success_url)

class VisProjectDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a visionary project from the portfolio."""
    model = Project
    success_url = reverse_lazy('visionary_projects')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return Project.objects.filter(profile__user=self.request.user)


# --- VISIONARY: NETWORK MANAGEMENT (Socials & Contacts) ---
class VisionaryNetworkListView(LoginRequiredMixin, ListView):
    """Lists social networking links and contact paths for the visionary."""
    template_name = 'dashboard/visionary/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context

class VisionarySocialCreateView(LoginRequiredMixin, CreateView):
    """Adds a new social link for the visionary network."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/visionary/pages/social_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social link added.")
        return super().form_valid(form)

class VisionarySocialUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing visionary social link."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/visionary/pages/social_form.html'
    success_url = reverse_lazy('visionary_network')

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

class VisionarySocialDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a visionary social link."""
    model = UniversalSocialLink
    success_url = reverse_lazy('visionary_network')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

class VisionaryContactCreateView(LoginRequiredMixin, CreateView):
    """Adds a new contact method to the visionary network."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/visionary/pages/contact_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact method added.")
        return super().form_valid(form)

class VisionaryContactUpdateView(LoginRequiredMixin, UpdateView):
    """Updates an existing visionary contact method."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/visionary/pages/contact_form.html'
    success_url = reverse_lazy('visionary_network')

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)

class VisionaryContactDeleteView(LoginRequiredMixin, DeleteView):
    """Removes a visionary contact method."""
    model = UniversalContactMethod
    success_url = reverse_lazy('visionary_network')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


# ==============================================================================================================
# █████████████████████████████  7. THE OPERATIONS / ADMIN CLUSTER  ████████████████████████████████████████████
# ==============================================================================================================
"""
Staff-facing inspection tools, elevated privileges, and management controls (e.g., Company Dashboards, Teams).
"""

class CompanyDashboardView(LoginRequiredMixin, CompanyAdminRequiredMixin, DetailView):
    """
    1. THE SWITCHBOARD (The Manager Dashboard)
    Operational oversight for company admins.
    """
    model = Company
    template_name = 'profiles/pages/company_admin_dashboard.html'
    context_object_name = 'company'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add stats for Abebe's company dashboard
        context['member_count'] = self.object.members.filter(is_active=True).count()
        context['service_count'] = self.object.services.count()
        context['recent_news'] = self.object.news_articles.all()[:3]
        return context


@login_required
def company_team_manage(request, slug):
    """
    Highly secure console for Company Owners to manage their team.
    [NOTE: This is Version 1 of this logic block from the original code - preserved per mandate]
    """
    company = get_object_or_404(Company, slug=slug)

    # SECURITY GATE: Only the OWNER can manage the team.
    is_owner = CompanyMember.objects.filter(
        company=company, user=request.user, is_active=True, role=CompanyMember.Role.OWNER
    ).exists()

    if not is_owner:
        raise PermissionDenied("Only the Company Owner can manage the team.")

    if request.method == 'POST':
        form = AddCompanyMemberForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['user_identifier']

            # 1. Find the target user securely
            target_user = CustomUser.objects.filter(
                Q(phone_number=identifier) | Q(corelink_id=identifier)
            ).first()

            if not target_user:
                messages.error(request, "Could not find a user with that Phone Number or CoreLink ID.")
            else:
                # 2. Check if they are already in the company
                existing_member = CompanyMember.objects.filter(company=company, user=target_user).first()

                if existing_member:
                    # Reactivate if they were previously removed
                    existing_member.is_active = True
                    existing_member.role = form.cleaned_data['role']
                    existing_member.job_title = form.cleaned_data['job_title']
                    existing_member.save()
                    messages.success(request, f"Updated access for {target_user.full_name}.")
                else:
                    # Create new member
                    CompanyMember.objects.create(
                        company=company,
                        user=target_user,
                        role=form.cleaned_data['role'],
                        job_title=form.cleaned_data['job_title'],
                        is_active=True
                    )
                    messages.success(request, f"Successfully added {target_user.full_name} to the company!")
            return redirect('company_team_manage', slug=company.slug)
    else:
        form = AddCompanyMemberForm()

    # Get active team members, sorted by role (OWNER first)
    team = company.members.filter(is_active=True).select_related('user').order_by('role')

    return render(request, 'profiles/pages/company_team.html', {
        'company': company,
        'team': team,
        'form': form
    })


@login_required
@require_POST
def company_team_remove(request, slug, member_id):
    """Securely revokes access for a team member."""
    company = get_object_or_404(Company, slug=slug)

    # SECURITY GATE: Only OWNER can remove people
    is_owner = CompanyMember.objects.filter(
        company=company, user=request.user, is_active=True, role=CompanyMember.Role.OWNER
    ).exists()

    if not is_owner:
        raise PermissionDenied("Only the Company Owner can revoke access.")

    # Find the member record
    member = get_object_or_404(CompanyMember, id=member_id, company=company)

    # Prevent the owner from deleting themselves
    if member.user == request.user:
        messages.error(request, "You cannot remove yourself. Transfer ownership first.")
    else:
        # Soft delete: Turn off active status and change role to Alumni
        member.is_active = False
        member.role = CompanyMember.Role.ALUMNI
        member.save()
        messages.success(request, f"Revoked access for {member.user.full_name}.")

    return redirect('company_team_manage', slug=company.slug)


@login_required
def company_team_manage(request, slug):
    """
    2. THE TEAM CONSOLE (Owner Only)
    [NOTE: This is Version 2 of this logic block from the original code - preserved strictly per non-interference mandate]
    """
    company = get_object_or_404(Company, slug=slug)

    # 1. Security Check
    membership = CompanyMember.objects.filter(
        company=company, user=request.user, is_active=True, role=CompanyMember.Role.OWNER
    ).first()

    if not membership:
        raise PermissionDenied("Only the Owner can manage the team.")

    if request.method == 'POST':
        form = AddCompanyMemberForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['user_identifier']
            role = form.cleaned_data['role']
            job_title = form.cleaned_data['job_title']

            # 2. FIND THE USER (Search by Phone OR CoreLink ID)
            target_user = CustomUser.objects.filter(
                Q(phone_number=identifier) | Q(corelink_id=identifier)
            ).first()

            if not target_user:
                messages.error(request, f"User with ID/Phone '{identifier}' not found.")
            else:
                # 3. CREATE OR UPDATE MEMBERSHIP
                member, created = CompanyMember.objects.update_or_create(
                    company=company,
                    user=target_user,
                    defaults={
                        'role': role,
                        'job_title': job_title,
                        'is_active': True
                    }
                )
                if created:
                    messages.success(request, f"{target_user.full_name} added to team!")
                else:
                    messages.success(request, f"Updated permissions for {target_user.full_name}.")

            # This redirect causes the 302 in your logs
            return redirect('company_team_manage', slug=slug)
    else:
        form = AddCompanyMemberForm()

    team = company.members.filter(is_active=True).select_related('user')

    return render(request, 'profiles/pages/company_team.html', {
        'company': company,
        'team': team,
        'form': form
    })


# ==============================================================================================================
# ███████████████████████████████████  8. THE SHARED UTILITIES  ████████████████████████████████████████████████
# ==============================================================================================================
"""
Media management, universal networking controllers, and helper endpoints shared across all roles.
"""

class IdentityMediaView(LoginRequiredMixin, UpdateView):
    """Universal mechanism to manage a user's avatar and cover imagery."""
    model = CustomUser
    form_class = IdentityMediaForm
    template_name = 'dashboard/shared/media_settings.html'
    success_url = reverse_lazy('media_manager')

    def get_object(self): return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Visual identity updated.")
        return super().form_valid(form)


@login_required
@require_POST
def delete_media_asset(request, asset_type):
    """Direct deletion endpoint for universal media resources."""
    user = request.user
    if asset_type == 'avatar':
        user.avatar.delete(save=False)
        user.avatar = None
    elif asset_type == 'cover':
        user.cover_image.delete(save=False)
        user.cover_image = None
    user.save()
    return redirect('media_manager')


class NetworkListView(LoginRequiredMixin, ListView):
    """Universal controller displaying user networking paths and social accounts."""
    template_name = 'profiles/founder/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context


class SocialCreateView(LoginRequiredMixin, CreateView):
    """Universal logic to add a personal social link."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class SocialUpdateView(LoginRequiredMixin, UpdateView):
    """Universal logic to update a personal social link."""
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user)


class SocialDeleteView(LoginRequiredMixin, DeleteView):
    """Universal logic to delete a personal social link."""
    model = UniversalSocialLink
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user)


class ContactCreateView(LoginRequiredMixin, CreateView):
    """Universal logic to add a personal contact mechanism."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ContactUpdateView(LoginRequiredMixin, UpdateView):
    """Universal logic to update a personal contact mechanism."""
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def get_queryset(self): return UniversalContactMethod.objects.filter(user=self.request.user)


# ------------------------------------------------------------------------------
# UNIVERSAL CONTACT MANAGEMENT: DELETE
# ------------------------------------------------------------------------------
class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        """
        Secures the operation by ensuring users can only delete
        contact methods belonging to their own account.
        """
        return UniversalContactMethod.objects.filter(user=self.request.user)