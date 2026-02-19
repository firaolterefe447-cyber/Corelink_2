import logging
from django.utils.text import slugify
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from accounts.models import CustomUser
from .forms import IdentityMediaForm
from django.views.decorators.http import require_POST
# ==============================================================================
# 1. IMPORTS: MODELS & FORMS
# ==============================================================================

# --- ACCOUNTS DOMAIN ---
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from accounts.forms import UniversalSocialLinkForm, UniversalContactMethodForm

# --- PROFILES: FOUNDER ---
from .models import (
    FounderProfile, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage, CompanyMilestone
)
from .forms import (
    FounderBioForm, FounderStatusForm, CompanyServiceForm,
    CompanyNewsForm, CompanyMilestoneForm
)

# --- PROFILES: EXPERT ---
from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ProjectGalleryImage, ExpertExperience,
    JobPreference, ExpertThought
)
from .forms import (
    ExpertBioForm, ExpertCVForm, ExpertHeadlineForm, ExpertSkillForm,
    ExperienceForm, ProjectForm, ExpertCredentialForm,
    ExpertThoughtForm, JobPreferenceForm
)

# --- PROFILES: VISIONARY ---
from .models import (
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    Certification, Project, ProjectImage
)
from .forms import (
    VisionaryBioForm, LearningTargetForm, GrowthLogForm,
    VisionBlockForm, CertificationForm, VisionaryProjectForm
)

# Shared Forms
from .forms import SocialLinkForm, ContactMethodForm

# Initialize Logger
logger = logging.getLogger(__name__)


# ==============================================================================
# 2. CORE DASHBOARD ROUTING
# ==============================================================================

@login_required
def dashboard_view(request):
    """
    Central Command Center.
    Routes the user to their specific dashboard template (Expert, Visionary, or Founder)
    and loads the necessary context data for that specific role.
    """
    try:
        user = CustomUser.objects.get(pk=request.user.pk)
    except CustomUser.DoesNotExist:
        return redirect('logout')

    # Common Context (Shared across all dashboards)
    common_context = {
        'user': user,
        'avatar_url': user.get_avatar_url,
        'cover_image_url': user.get_cover_image_url,
        'social_links': user.social_links.all(),
        'contact_methods': user.contact_methods.all(),
    }

    # --- EXPERT DASHBOARD ---
    if user.role == 'EXPERT':
        p, _ = ExpertProfile.objects.get_or_create(user=user)
        projects_qs = ExpertProject.objects.filter(profile=p).prefetch_related('gallery').order_by('order')

        context = {
            'profile': p,
            'headlines': p.headlines.all().order_by('-is_primary'),
            'skills': p.skills.all(),
            'experiences': p.experiences.all().order_by('-start_date'),
            'projects': projects_qs,
            'credentials': p.credentials.all().order_by('-year'),
            'thoughts': p.thoughts.all().order_by('-created_at'),
            'preferences': p.job_preferences.all(),
            **common_context
        }
        return render(request, 'dashboard/expert_main.html', context)

    # --- VISIONARY DASHBOARD ---
    elif user.role == 'VISIONARY':
        p, _ = VisionaryProfile.objects.get_or_create(user=user)
        context = {
            'profile': p,
            'targets': p.learning_targets.all(),
            'logs': p.growth_logs.all().order_by('-date'),
            'blocks': p.vision_blocks.all().order_by('order'),
            'certifications': p.certifications.all().order_by('-issue_date'),
            'projects': p.projects.all().prefetch_related('gallery').order_by('-created_at'),
            **common_context
        }
        return render(request, 'dashboard/visionary_main.html', context)

    # --- FOUNDER DASHBOARD ---
    elif user.role == 'FOUNDER':
        p, _ = FounderProfile.objects.get_or_create(user=user)
        services_qs = CompanyService.objects.filter(founder=p).prefetch_related('gallery').order_by('order')

        context = {
            'profile': p,
            'services': services_qs,
            'milestones': p.milestones.all().order_by('-year'),
            **common_context
        }
        return render(request, 'dashboard/founder_main.html', context)

    return redirect('/admin/')


def public_profile_view(request, identifier):
    """
    Renders the public-facing profile page.
    Supports lookup by Slug (SEO friendly) or CoreLink ID.
    """
    target_user = None

    # 1. Search for a slug in ALL profile types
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
        # 2. Fallback: Search by CoreLink ID
        target_user = get_object_or_404(CustomUser, corelink_id=identifier)

        # SEO Redirect: If accessed by ID but slug exists, redirect
        found_slug = None
        if hasattr(target_user, 'visionary_profile') and target_user.visionary_profile.slug:
            found_slug = target_user.visionary_profile.slug
        elif hasattr(target_user, 'expert_profile') and target_user.expert_profile.slug:
            found_slug = target_user.expert_profile.slug
        elif hasattr(target_user, 'founder_profile') and target_user.founder_profile.slug:
            found_slug = target_user.founder_profile.slug

        if found_slug:
            return redirect('public_profile', identifier=found_slug)

    # Common Data
    contact_methods = UniversalContactMethod.objects.filter(user=target_user).order_by('-created_at')
    social_links = UniversalSocialLink.objects.filter(user=target_user).order_by('order')

    # --- RENDER EXPERT ---
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile
        context = {
            'profile': profile, 'user': target_user, 'role_title': 'Expert',
            'contact_methods': contact_methods, 'social_links': social_links,
            'headlines': profile.headlines.all(),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at'),
            'job_preferences': profile.job_preferences.filter(is_active=True),
        }
        return render(request, 'profiles/public_expert.html', context)

    # --- RENDER FOUNDER ---
    if hasattr(target_user, 'founder_profile'):
        profile = target_user.founder_profile
        context = {
            'profile': profile, 'user': target_user, 'role_title': 'Founder',
            'contact_methods': contact_methods, 'social_links': social_links,
            'milestones': profile.milestones.all().order_by('-year'),
            'services': profile.services.filter(is_active=True).prefetch_related('gallery').order_by('order'),
            'news_list': profile.news_articles.filter(is_published=True).order_by('-published_date'),
        }
        return render(request, 'profiles/public_founder.html', context)

    # --- RENDER VISIONARY ---
    if hasattr(target_user, 'visionary_profile'):
        profile = target_user.visionary_profile
        context = {
            'profile': profile, 'user': target_user, 'role_title': 'Visionary',
            'contact_methods': contact_methods, 'social_links': social_links,
            'targets': profile.learning_targets.all(),
            'blocks': profile.vision_blocks.all().order_by('order'),
            'logs': profile.growth_logs.all().order_by('-date'),
            'certifications': profile.certifications.all().order_by('-issue_date'),
            'projects': profile.projects.all().prefetch_related('gallery').order_by('-created_at'),
        }
        return render(request, 'profiles/public_visionary.html', context)

    raise Http404("Profile not found.")


# ==============================================================================
# SHARED: ROBUST MEDIA MANAGER (Avatar & Cover)
# ==============================================================================
class IdentityMediaView(LoginRequiredMixin, UpdateView):
    """
    The Command Center for Visual Identity.
    """
    model = CustomUser
    form_class = IdentityMediaForm
    template_name = 'dashboard/shared/media_settings.html'
    success_url = reverse_lazy('media_manager')

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Visual identity updated.")
        return super().form_valid(form)


@login_required
@require_POST
def delete_media_asset(request, asset_type):
    """
    Robust deletion handler.
    asset_type: 'avatar' or 'cover'
    """
    user = request.user
    if asset_type == 'avatar':
        user.avatar.delete(save=False)  # Delete file
        user.avatar = None  # Clear DB field
        messages.info(request, "Avatar removed.")
    elif asset_type == 'cover':
        user.cover_image.delete(save=False)
        user.cover_image = None
        messages.info(request, "Cover image removed.")

    user.save()
    return redirect('media_manager')
# ==============================================================================
# ======================== 3. FOUNDER DOMAIN CLUSTER ===========================
# ==============================================================================

# --- FOUNDER: Settings & Status ---
class FounderSettingsView(LoginRequiredMixin, UpdateView):
    """Manages Founder Bio, Basic Info, and Status Updates."""
    model = FounderProfile
    form_class = FounderBioForm
    template_name = 'profiles/founder/pages/settings.html'
    success_url = reverse_lazy('founder_settings')

    def get_object(self):
        return get_object_or_404(FounderProfile, user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['status_form'] = FounderStatusForm(self.request.POST, instance=self.object)
        else:
            context['status_form'] = FounderStatusForm(instance=self.object)
        return context

    def form_valid(self, form):
        self.object = form.save()
        context = self.get_context_data()
        status_form = context['status_form']
        if status_form.is_valid():
            status_form.save()
            messages.success(self.request, "Settings updated.")
            return redirect(self.success_url)
        else:
            return self.render_to_response(self.get_context_data(form=form))


# --- FOUNDER: Services ---
class ServiceListView(LoginRequiredMixin, ListView):
    model = CompanyService
    template_name = 'profiles/founder/pages/service_list.html'
    context_object_name = 'services'

    def get_queryset(self):
        return CompanyService.objects.filter(founder__user=self.request.user).order_by('order')


class ServiceCreateView(LoginRequiredMixin, CreateView):
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.founder = self.request.user.founder_profile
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
        return CompanyService.objects.filter(founder__user=self.request.user)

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
        return CompanyService.objects.filter(founder__user=self.request.user)


# --- FOUNDER: News ---
class NewsListView(LoginRequiredMixin, ListView):
    model = CompanyNews
    template_name = 'profiles/founder/news/manage_list.html'
    context_object_name = 'news_list'

    def get_queryset(self):
        return CompanyNews.objects.filter(founder__user=self.request.user) if hasattr(self.request.user,
                                                                                      'founder_profile') else CompanyNews.objects.none()


class NewsCreateView(LoginRequiredMixin, CreateView):
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/founder/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def form_valid(self, form):
        with transaction.atomic():
            founder = self.request.user.founder_profile
            form.instance.founder = founder
            if not form.instance.slug:
                base_slug = slugify(form.instance.title)
                form.instance.slug = f"{base_slug}-{founder.user.id.hex[:4]}"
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
        return CompanyNews.objects.filter(founder__user=self.request.user)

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
        return CompanyNews.objects.filter(founder__user=self.request.user)


class NewsDetailView(DetailView):
    model = CompanyNews
    template_name = 'profiles/founder/news/detail.html'
    context_object_name = 'article'
    query_pk_and_slug = True


# --- FOUNDER: Milestones ---
class MilestoneListView(LoginRequiredMixin, ListView):
    model = CompanyMilestone
    template_name = 'profiles/founder/pages/milestone_list.html'
    context_object_name = 'milestones'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(profile__user=self.request.user).order_by('-year')


class MilestoneCreateView(LoginRequiredMixin, CreateView):
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def form_valid(self, form):
        form.instance.profile = self.request.user.founder_profile
        return super().form_valid(form)


class MilestoneUpdateView(LoginRequiredMixin, UpdateView):
    model = CompanyMilestone
    form_class = CompanyMilestoneForm
    template_name = 'profiles/founder/pages/milestone_form.html'
    success_url = reverse_lazy('manage_milestones')

    def get_queryset(self):
        return CompanyMilestone.objects.filter(profile__user=self.request.user)


class MilestoneDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyMilestone
    success_url = reverse_lazy('manage_milestones')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyMilestone.objects.filter(profile__user=self.request.user)


# --- FOUNDER: Network ---
class NetworkListView(LoginRequiredMixin, ListView):
    template_name = 'profiles/founder/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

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

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)


class SocialDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalSocialLink
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user)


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

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)


# ==============================================================================
# ========================= 4. EXPERT DOMAIN CLUSTER ===========================
# ==============================================================================

# --- EXPERT: Settings & CV ---
class ExpertSettingsView(LoginRequiredMixin, UpdateView):
    """Manages Expert Bio, Location, and CV Upload."""
    model = ExpertProfile
    form_class = ExpertBioForm
    template_name = 'dashboard/expert/pages/settings.html'
    success_url = reverse_lazy('expert_settings')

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
    form_class = UniversalSocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social added.")
        return super().form_valid(form)


class ExpertSocialUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalSocialLink
    form_class = UniversalSocialLinkForm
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
    form_class = UniversalContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact added.")
        return super().form_valid(form)


class ExpertContactUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalContactMethod
    form_class = UniversalContactMethodForm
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
    success_url = reverse_lazy('visionary_settings')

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
    form_class = UniversalSocialLinkForm
    template_name = 'dashboard/visionary/pages/social_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social link added.")
        return super().form_valid(form)

class VisionarySocialUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalSocialLink
    form_class = UniversalSocialLinkForm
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
    form_class = UniversalContactMethodForm
    template_name = 'dashboard/visionary/pages/contact_form.html'
    success_url = reverse_lazy('visionary_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact method added.")
        return super().form_valid(form)

class VisionaryContactUpdateView(LoginRequiredMixin, UpdateView):
    model = UniversalContactMethod
    form_class = UniversalContactMethodForm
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