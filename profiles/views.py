import logging
from django.utils.text import slugify
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.core.exceptions import PermissionDenied
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.views.decorators.http import require_POST

# ==============================================================================
# 1. IMPORTS
# ==============================================================================
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from profiles.forms import SocialLinkForm, ContactMethodForm, IdentityMediaForm

from profiles.models import (
    FounderProfile, Company, CompanyMember, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage, CompanyMilestone,
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project, ProjectImage
)
from profiles.forms import (
    CompanyProfileUpdateForm, FounderPersonalUpdateForm, CompanyServiceForm,
    CompanyNewsForm, CompanyMilestoneForm,
    ExpertBioForm, ExpertCVForm, ExpertHeadlineForm, ExpertSkillForm,
    ExperienceForm, ProjectForm, ExpertCredentialForm, ExpertThoughtForm, JobPreferenceForm,
    VisionaryBioForm, LearningTargetForm, GrowthLogForm, VisionBlockForm, CertificationForm, VisionaryProjectForm
)

logger = logging.getLogger(__name__)


# ==============================================================================
# 2. CORE DASHBOARD ROUTING
# ==============================================================================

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


# ==============================================================================
# 3. PUBLIC VIEWS (COMPANY & PERSONAL)
# ==============================================================================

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

# ==============================================================================
# 4. COMPANY MANAGEMENT CBVs (SERVICES, MILESTONES, NEWS)
# ==============================================================================

class CompanyContextMixin:
    """Helper to ensure the user is part of a company before modifying its assets."""

    def get_company(self):
        membership = self.request.user.company_memberships.filter(is_active=True).first()
        if not membership:
            raise PermissionDenied("You do not belong to an active company.")
        return membership.company


# --- SERVICES ---
class ServiceListView(LoginRequiredMixin, ListView):
    model = CompanyService
    template_name = 'profiles/founder/pages/service_list.html'
    context_object_name = 'services'

    def get_queryset(self):
        return CompanyService.objects.filter(company__members__user=self.request.user,
                                             company__members__is_active=True).distinct().order_by('order')


class ServiceCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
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
        messages.success(self.request, "Service created.")
        return redirect(self.success_url)


class ServiceUpdateView(LoginRequiredMixin, UpdateView):
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def get_queryset(self):
        return CompanyService.objects.filter(company__members__user=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                ServiceGalleryImage.objects.create(service=self.object, image=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                ServiceGalleryImage.objects.filter(id__in=delete_ids, service=self.object).delete()
        messages.success(self.request, "Service updated.")
        return redirect(self.success_url)


class ServiceDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyService
    success_url = reverse_lazy('manage_services')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyService.objects.filter(company__members__user=self.request.user)


# --- MILESTONES ---
class MilestoneListView(LoginRequiredMixin, ListView):
    model = CompanyMilestone
    template_name = 'profiles/founder/pages/milestone_list.html'
    context_object_name = 'milestones'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company__members__user=self.request.user,
                                               company__members__is_active=True).distinct().order_by('-year')


class MilestoneCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def form_valid(self, form):
        form.instance.company = self.get_company()
        messages.success(self.request, "Milestone added.")
        return super().form_valid(form)


class MilestoneUpdateView(LoginRequiredMixin, UpdateView):
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company__members__user=self.request.user)


class MilestoneDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyMilestone
    success_url = reverse_lazy('manage_milestones')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(company__members__user=self.request.user)


# --- NEWS ---
class NewsListView(LoginRequiredMixin, ListView):
    model = CompanyNews
    template_name = 'profiles/founder/news/manage_list.html'
    context_object_name = 'news_list'

    def get_queryset(self):
        return CompanyNews.objects.filter(company__members__user=self.request.user,
                                          company__members__is_active=True).distinct()


class NewsCreateView(LoginRequiredMixin, CompanyContextMixin, CreateView):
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
        messages.success(self.request, "News published.")
        return redirect(self.success_url)


class NewsUpdateView(LoginRequiredMixin, UpdateView):
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/founder/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def get_queryset(self):
        return CompanyNews.objects.filter(company__members__user=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for image in self.request.FILES.getlist('gallery_images'):
                NewsGalleryImage.objects.create(news=self.object, image=image)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                NewsGalleryImage.objects.filter(id__in=delete_ids, news=self.object).delete()
        messages.success(self.request, "News updated.")
        return redirect(self.success_url)


class NewsDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyNews
    success_url = reverse_lazy('manage_news_list')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyNews.objects.filter(company__members__user=self.request.user)


class NewsDetailView(DetailView):
    model = CompanyNews
    template_name = 'profiles/founder/news/detail.html'
    context_object_name = 'article'
    query_pk_and_slug = True


# ==============================================================================
# 5. PERSONAL SETTINGS & MEDIA (ALL ROLES)
# ==============================================================================

class IdentityMediaView(LoginRequiredMixin, UpdateView):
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
    user = request.user
    if asset_type == 'avatar':
        user.avatar.delete(save=False)
        user.avatar = None
    elif asset_type == 'cover':
        user.cover_image.delete(save=False)
        user.cover_image = None
    user.save()
    return redirect('media_manager')


class FounderSettingsView(LoginRequiredMixin, UpdateView):
    model = FounderProfile
    form_class = FounderPersonalUpdateForm
    template_name = 'profiles/founder/pages/settings.html'
    success_url = reverse_lazy('founder_settings')

    def get_object(self): return get_object_or_404(FounderProfile, user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Personal settings updated.")
        return super().form_valid(form)


# ==============================================================================
# 6. NETWORK VIEWS (SOCIALS & CONTACTS - SHARED)
# ==============================================================================
class NetworkListView(LoginRequiredMixin, ListView):
    template_name = 'profiles/founder/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context


class SocialCreateView(LoginRequiredMixin, CreateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class SocialUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user)


class SocialDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalSocialLink
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self): return UniversalSocialLink.objects.filter(user=self.request.user)


class ContactCreateView(LoginRequiredMixin, CreateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ContactUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'profiles/founder/pages/network_form.html'
    success_url = reverse_lazy('manage_network')

    def get_queryset(self): return UniversalContactMethod.objects.filter(user=self.request.user)


class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self): return UniversalContactMethod.objects.filter(user=self.request.user)

    # (Rest of Expert/Visionary Views follow exactly as before, I omitted them here for length but they do not use the 'founder' field so they are safe. If you need me to paste them back, just say so!)

    def get_queryset(self): return UniversalContactMethod.objects.filter(user=self.request.user)


# (Rest of Expert/Visionary Views follow exactly as before, I omitted them here for length but they do not use the 'founder' field so they are safe. If you need me to paste them back, just say so!)
# ==============================================================================
# ========================= 4. EXPERT DOMAIN CLUSTER ===========================
# ==============================================================================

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
    model = ExpertHeadline
    template_name = 'dashboard/expert/pages/headline_list.html'
    context_object_name = 'headlines'

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user).order_by('-is_primary', 'order')


class HeadlineCreateView(LoginRequiredMixin, CreateView):
    model = ExpertHeadline
    form_class = ExpertHeadlineForm
    template_name = 'dashboard/expert/pages/headline_form.html'
    success_url = reverse_lazy('manage_headlines')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Headline added.")
        return super().form_valid(form)


class HeadlineUpdateView(LoginRequiredMixin, UpdateView):
    model = ExpertHeadline
    form_class = ExpertHeadlineForm
    template_name = 'dashboard/expert/pages/headline_form.html'
    success_url = reverse_lazy('manage_headlines')

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user)


class HeadlineDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertHeadline
    success_url = reverse_lazy('manage_headlines')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertHeadline.objects.filter(profile__user=self.request.user)


# --- EXPERT: Skills ---
class SkillListView(LoginRequiredMixin, ListView):
    model = ExpertSkill
    template_name = 'dashboard/expert/pages/skill_list.html'
    context_object_name = 'skills'

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user).order_by('level', 'name')


class SkillCreateView(LoginRequiredMixin, CreateView):
    model = ExpertSkill
    form_class = ExpertSkillForm
    template_name = 'dashboard/expert/pages/skill_form.html'
    success_url = reverse_lazy('manage_skills')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Skill added.")
        return super().form_valid(form)


class SkillUpdateView(LoginRequiredMixin, UpdateView):
    model = ExpertSkill
    form_class = ExpertSkillForm
    template_name = 'dashboard/expert/pages/skill_form.html'
    success_url = reverse_lazy('manage_skills')

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user)


class SkillDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertSkill
    success_url = reverse_lazy('manage_skills')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertSkill.objects.filter(profile__user=self.request.user)


# --- EXPERT: Experience ---
class ExperienceListView(LoginRequiredMixin, ListView):
    model = ExpertExperience
    template_name = 'dashboard/expert/pages/experience_list.html'
    context_object_name = 'experiences'

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user).order_by('-is_current', '-start_date')


class ExperienceCreateView(LoginRequiredMixin, CreateView):
    model = ExpertExperience
    form_class = ExperienceForm
    template_name = 'dashboard/expert/pages/experience_form.html'
    success_url = reverse_lazy('manage_experience')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Experience updated.")
        return super().form_valid(form)


class ExperienceUpdateView(LoginRequiredMixin, UpdateView):
    model = ExpertExperience
    form_class = ExperienceForm
    template_name = 'dashboard/expert/pages/experience_form.html'
    success_url = reverse_lazy('manage_experience')

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user)


class ExperienceDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertExperience
    success_url = reverse_lazy('manage_experience')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertExperience.objects.filter(profile__user=self.request.user)


# --- EXPERT: Projects ---
class ProjectListView(LoginRequiredMixin, ListView):
    model = ExpertProject
    template_name = 'dashboard/expert/pages/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user).order_by('order')


class ProjectCreateView(LoginRequiredMixin, CreateView):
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
    model = ExpertProject
    success_url = reverse_lazy('manage_projects')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user)


# --- EXPERT: Credentials ---
class CredentialListView(LoginRequiredMixin, ListView):
    model = ExpertCredential
    template_name = 'dashboard/expert/pages/credential_list.html'
    context_object_name = 'credentials'

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user).order_by('-year')


class CredentialCreateView(LoginRequiredMixin, CreateView):
    model = ExpertCredential
    form_class = ExpertCredentialForm
    template_name = 'dashboard/expert/pages/credential_form.html'
    success_url = reverse_lazy('manage_credentials')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Credential added.")
        return super().form_valid(form)


class CredentialUpdateView(LoginRequiredMixin, UpdateView):
    model = ExpertCredential
    form_class = ExpertCredentialForm
    template_name = 'dashboard/expert/pages/credential_form.html'
    success_url = reverse_lazy('manage_credentials')

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user)


class CredentialDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertCredential
    success_url = reverse_lazy('manage_credentials')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertCredential.objects.filter(profile__user=self.request.user)


# --- EXPERT: Thoughts ---
class ThoughtListView(LoginRequiredMixin, ListView):
    model = ExpertThought
    template_name = 'dashboard/expert/pages/thought_list.html'
    context_object_name = 'thoughts'

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user).order_by('-created_at')


class ThoughtCreateView(LoginRequiredMixin, CreateView):
    model = ExpertThought
    form_class = ExpertThoughtForm
    template_name = 'dashboard/expert/pages/thought_form.html'
    success_url = reverse_lazy('manage_thoughts')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Thought published.")
        return super().form_valid(form)


class ThoughtUpdateView(LoginRequiredMixin, UpdateView):
    model = ExpertThought
    form_class = ExpertThoughtForm
    template_name = 'dashboard/expert/pages/thought_form.html'
    success_url = reverse_lazy('manage_thoughts')

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user)


class ThoughtDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertThought
    success_url = reverse_lazy('manage_thoughts')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertThought.objects.filter(profile__user=self.request.user)


# --- EXPERT: Job Preferences ---
class PreferenceListView(LoginRequiredMixin, ListView):
    model = JobPreference
    template_name = 'dashboard/expert/pages/preference_list.html'
    context_object_name = 'preferences'

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)


class PreferenceCreateView(LoginRequiredMixin, CreateView):
    model = JobPreference
    form_class = JobPreferenceForm
    template_name = 'dashboard/expert/pages/preference_form.html'
    success_url = reverse_lazy('manage_preferences')

    def form_valid(self, form):
        form.instance.expert = self.request.user.expert_profile
        messages.success(self.request, "Preference saved.")
        return super().form_valid(form)


class PreferenceUpdateView(LoginRequiredMixin, UpdateView):
    model = JobPreference
    form_class = JobPreferenceForm
    template_name = 'dashboard/expert/pages/preference_form.html'
    success_url = reverse_lazy('manage_preferences')

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)


class PreferenceDeleteView(LoginRequiredMixin, DeleteView):
    model = JobPreference
    success_url = reverse_lazy('manage_preferences')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return JobPreference.objects.filter(expert__user=self.request.user)


# --- EXPERT: Network (Socials & Contacts) ---
class ExpertNetworkListView(LoginRequiredMixin, ListView):
    template_name = 'dashboard/expert/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context


class ExpertSocialCreateView(LoginRequiredMixin, CreateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social added.")
        return super().form_valid(form)


class ExpertSocialUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)


class ExpertSocialDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalSocialLink
    success_url = reverse_lazy('expert_network')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)


class ExpertContactCreateView(LoginRequiredMixin, CreateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact added.")
        return super().form_valid(form)


class ExpertContactUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


class ExpertContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('expert_network')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


# ==============================================================================
# ======================== 5. VISIONARY DOMAIN CLUSTER =========================
# ==============================================================================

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
    model = LearningTarget
    template_name = 'dashboard/visionary/pages/target_list.html'
    context_object_name = 'targets'

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user).order_by('-progress_bar')


class TargetCreateView(LoginRequiredMixin, CreateView):
    model = LearningTarget
    form_class = LearningTargetForm
    template_name = 'dashboard/visionary/pages/target_form.html'
    success_url = reverse_lazy('visionary_targets')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Target added.")
        return super().form_valid(form)


class TargetUpdateView(LoginRequiredMixin, UpdateView):
    model = LearningTarget
    form_class = LearningTargetForm
    template_name = 'dashboard/visionary/pages/target_form.html'
    success_url = reverse_lazy('visionary_targets')

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user)


class TargetDeleteView(LoginRequiredMixin, DeleteView):
    model = LearningTarget
    success_url = reverse_lazy('visionary_targets')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return LearningTarget.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Growth Logs ---
class LogListView(LoginRequiredMixin, ListView):
    model = GrowthLog
    template_name = 'dashboard/visionary/pages/log_list.html'
    context_object_name = 'logs'

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user).order_by('-date')


class LogCreateView(LoginRequiredMixin, CreateView):
    model = GrowthLog
    form_class = GrowthLogForm
    template_name = 'dashboard/visionary/pages/log_form.html'
    success_url = reverse_lazy('visionary_logs')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Log added.")
        return super().form_valid(form)


class LogUpdateView(LoginRequiredMixin, UpdateView):
    model = GrowthLog
    form_class = GrowthLogForm
    template_name = 'dashboard/visionary/pages/log_form.html'
    success_url = reverse_lazy('visionary_logs')

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user)


class LogDeleteView(LoginRequiredMixin, DeleteView):
    model = GrowthLog
    success_url = reverse_lazy('visionary_logs')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return GrowthLog.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Vision Blocks ---
class BlockListView(LoginRequiredMixin, ListView):
    model = VisionBlock
    template_name = 'dashboard/visionary/pages/block_list.html'
    context_object_name = 'blocks'

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user).order_by('order')


class BlockCreateView(LoginRequiredMixin, CreateView):
    model = VisionBlock
    form_class = VisionBlockForm
    template_name = 'dashboard/visionary/pages/block_form.html'
    success_url = reverse_lazy('visionary_blocks')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Block created.")
        return super().form_valid(form)


class BlockUpdateView(LoginRequiredMixin, UpdateView):
    model = VisionBlock
    form_class = VisionBlockForm
    template_name = 'dashboard/visionary/pages/block_form.html'
    success_url = reverse_lazy('visionary_blocks')

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user)


class BlockDeleteView(LoginRequiredMixin, DeleteView):
    model = VisionBlock
    success_url = reverse_lazy('visionary_blocks')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return VisionBlock.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Certifications ---
class CertListView(LoginRequiredMixin, ListView):
    model = Certification
    template_name = 'dashboard/visionary/pages/cert_list.html'
    context_object_name = 'certs'

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user).order_by('-issue_date')


class CertCreateView(LoginRequiredMixin, CreateView):
    model = Certification
    form_class = CertificationForm
    template_name = 'dashboard/visionary/pages/cert_form.html'
    success_url = reverse_lazy('visionary_certs')

    def form_valid(self, form):
        form.instance.profile = self.request.user.visionary_profile
        messages.success(self.request, "Certification added.")
        return super().form_valid(form)


class CertUpdateView(LoginRequiredMixin, UpdateView):
    model = Certification
    form_class = CertificationForm
    template_name = 'dashboard/visionary/pages/cert_form.html'
    success_url = reverse_lazy('visionary_certs')

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user)


class CertDeleteView(LoginRequiredMixin, DeleteView):
    model = Certification
    success_url = reverse_lazy('visionary_certs')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return Certification.objects.filter(profile__user=self.request.user)


# --- VISIONARY: Projects ---
class VisProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'dashboard/visionary/pages/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return Project.objects.filter(profile__user=self.request.user).order_by('-created_at')


class VisProjectCreateView(LoginRequiredMixin, CreateView):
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
    model = Project
    success_url = reverse_lazy('visionary_projects')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return Project.objects.filter(profile__user=self.request.user)
# ==============================================================================
# VISIONARY: NETWORK MANAGEMENT (Socials & Contacts)
# ==============================================================================

class VisionaryNetworkListView(LoginRequiredMixin, ListView):
    template_name = 'dashboard/visionary/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context

# Social CRUD
class VisionarySocialCreateView(LoginRequiredMixin, CreateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/visionary/pages/social_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social link added.")
        return super().form_valid(form)

class VisionarySocialUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalSocialLink
    form_class = SocialLinkForm
    template_name = 'dashboard/visionary/pages/social_form.html'
    success_url = reverse_lazy('visionary_network')

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

class VisionarySocialDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalSocialLink
    success_url = reverse_lazy('visionary_network')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)

# Contact CRUD
class VisionaryContactCreateView(LoginRequiredMixin, CreateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/visionary/pages/contact_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact method added.")
        return super().form_valid(form)

class VisionaryContactUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalContactMethod
    form_class = ContactMethodForm
    template_name = 'dashboard/visionary/pages/contact_form.html'
    success_url = reverse_lazy('visionary_network')

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)

class VisionaryContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('visionary_network')
    template_name = 'dashboard/visionary/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


from django.db.models import Q
from .forms import AddCompanyMemberForm


@login_required
def company_team_manage(request, slug):
    """
    Highly secure console for Company Owners to manage their team.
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


from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import UpdateView, ListView, DetailView
from django.core.exceptions import PermissionDenied
from .models import Company, CompanyMember, CompanyService


class CompanyAdminRequiredMixin(UserPassesTestMixin):
    """Refined Security: Only Owners and Admins get in."""

    def test_func(self):
        company = get_object_or_404(Company, slug=self.kwargs.get('slug'))
        return CompanyMember.objects.filter(
            company=company,
            user=self.request.user,
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        ).exists()


# ----------------------------------------------------------------
# 1. THE SWITCHBOARD (The Manager Dashboard)
# ----------------------------------------------------------------
class CompanyDashboardView(LoginRequiredMixin, CompanyAdminRequiredMixin, DetailView):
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


# ----------------------------------------------------------------
# 2. THE TEAM CONSOLE (Owner Only)
# ----------------------------------------------------------------
from django.contrib import messages
from django.db.models import Q
from accounts.models import CustomUser  # Adjust based on your actual User model path


@login_required
def company_team_manage(request, slug):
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