import logging
import django.utils.timezone
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.http import HttpResponse, HttpResponseForbidden, Http404
from django.db import transaction
from django.template.loader import render_to_string

# ==============================================================================
# 1. IMPORTS & DEPENDENCIES
# ==============================================================================

# --- ACCOUNTS DOMAIN ---
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from accounts.forms import UniversalSocialLinkForm, UniversalContactMethodForm

# --- PROFILES DOMAIN (Models) ---
from .models import (
    ExpertProfile, ExpertHeadline, ExpertSkill, ExpertCredential,
    ExpertProject, ExpertExperience, JobPreference, ExpertThought,
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock,
    FounderProfile, CompanyService, CompanyMilestone,
    ProjectGalleryImage, ServiceGalleryImage
)

# --- PROFILES DOMAIN (Forms) ---
from .forms import (
    ExpertBioForm, ExpertHeadlineForm, ExpertSkillForm, ExperienceForm,
    ProjectForm, JobPreferenceForm, ExpertCredentialForm, ExpertThoughtForm,
    VisionaryBioForm, LearningTargetForm, GrowthLogForm, VisionBlockForm,
    FounderBioForm, CompanyServiceForm, CompanyMilestoneForm,
    ProjectGalleryImageForm, ServiceGalleryImageForm,ExpertCVForm,
)

# --- WORKSPACE DOMAIN ---
from workspace.models import TeamFormationRequest, SupportRequest
from workspace.forms import TeamFormationForm, SupportRequestForm

# --- OPERATIONS DOMAIN ---
from operations.models import AchievementClaim
from operations.forms import AchievementClaimForm

# Logger setup for production debugging
logger = logging.getLogger(__name__)

# ==============================================================================
# 2. ENTITY CONFIGURATION (GENERIC CONTROLLER MAP)
# Warning: Do not change keys or ctx_names as templates rely on them.
# ==============================================================================
ENTITY_CONFIG = {
    # --- OPERATIONS ---
    'claim': {
        'model': AchievementClaim, 'form': AchievementClaimForm, 'owner': 'user',
        'related_name': 'achievementclaim_set', 'template': 'dashboard/partials/operations/claim_list.html',
        'ctx_name': 'claims', 'is_user_ctx': False
    },

    # --- WORKSPACE ---
    'team_req': {
        'model': TeamFormationRequest, 'form': TeamFormationForm, 'owner': 'initiator',
        'template': 'dashboard/partials/workspace/request_list.html', 'is_user_ctx': False
    },
    'support_req': {
        'model': SupportRequest, 'form': SupportRequestForm, 'owner': 'user',
        'template': 'dashboard/partials/workspace/request_list.html', 'is_user_ctx': False
    },

    # --- IDENTITY ---
    'social': {
        'model': UniversalSocialLink, 'form': UniversalSocialLinkForm, 'owner': 'user',
        'related_name': 'social_links', 'template': 'dashboard/partials/identity/social_contact_list.html',
        'ctx_name': 'social_links', 'is_user_ctx': False
    },
    'contact': {
        'model': UniversalContactMethod, 'form': UniversalContactMethodForm, 'owner': 'user',
        'related_name': 'contact_methods', 'template': 'dashboard/partials/identity/social_contact_list.html',
        'ctx_name': 'contact_methods', 'is_user_ctx': False
    },

    # --- EXPERT ---
    'headline': {
        'model': ExpertHeadline, 'form': ExpertHeadlineForm, 'owner': 'profile', 'related_name': 'headlines',
        'template': 'dashboard/partials/identity/identity_card.html', 'ctx_name': 'headlines'
    },
    'skill': {
        'model': ExpertSkill, 'form': ExpertSkillForm, 'owner': 'profile', 'related_name': 'skills',
        'template': 'dashboard/partials/expert/skills_list.html', 'ctx_name': 'skills'
    },
    'project': {
        'model': ExpertProject, 'form': ProjectForm, 'owner': 'profile', 'related_name': 'projects',
        'template': 'dashboard/partials/expert/project_list.html', 'ctx_name': 'projects', 'order_by': 'order'
    },
    'project_image': {
        'model': ProjectGalleryImage, 'form': ProjectGalleryImageForm, 'owner': 'project__profile',
        'related_name': None, 'template': 'dashboard/partials/expert/project_list.html'
    },
    'exp': {
        'model': ExpertExperience, 'form': ExperienceForm, 'owner': 'profile', 'related_name': 'experiences',
        'template': 'dashboard/partials/expert/experience_list.html', 'ctx_name': 'experiences',
        'order_by': '-start_date'
    },
    'cred': {
        'model': ExpertCredential, 'form': ExpertCredentialForm, 'owner': 'profile', 'related_name': 'credentials',
        'template': 'dashboard/partials/expert/credential_list.html', 'ctx_name': 'credentials'
    },
    'thought': {
        'model': ExpertThought, 'form': ExpertThoughtForm, 'owner': 'profile', 'related_name': 'thoughts',
        'template': 'dashboard/partials/expert/thought_list.html', 'ctx_name': 'thoughts',
        'order_by': '-created_at'
    },
    'pref': {
        'model': JobPreference, 'form': JobPreferenceForm, 'owner': 'expert', 'related_name': 'job_preferences',
        'template': 'dashboard/partials/expert/preference_list.html', 'ctx_name': 'preferences'
    },

    # --- VISIONARY ---
    'target': {
        'model': LearningTarget, 'form': LearningTargetForm, 'owner': 'profile',
        'related_name': 'learning_targets', 'template': 'dashboard/partials/visionary/target_list.html',
        'ctx_name': 'targets'
    },
    'log': {
        'model': GrowthLog, 'form': GrowthLogForm, 'owner': 'profile', 'related_name': 'growth_logs',
        'template': 'dashboard/partials/visionary/log_list.html', 'ctx_name': 'logs', 'order_by': '-date'
    },
    'block': {
        'model': VisionBlock, 'form': VisionBlockForm, 'owner': 'profile', 'related_name': 'vision_blocks',
        'template': 'dashboard/partials/visionary/vision_blocks.html', 'ctx_name': 'blocks', 'order_by': 'order'
    },

    # --- FOUNDER ---
    'service': {
        'model': CompanyService, 'form': CompanyServiceForm, 'owner': 'founder', 'related_name': 'services',
        'template': 'dashboard/partials/founder/service_list.html', 'ctx_name': 'services'
    },
    'service_image': {
        'model': ServiceGalleryImage, 'form': ServiceGalleryImageForm, 'owner': 'service__founder',
        'related_name': None, 'template': 'dashboard/partials/founder/service_list.html'
    },
    'milestone': {
        'model': CompanyMilestone, 'form': CompanyMilestoneForm, 'owner': 'profile',
        'related_name': 'milestones', 'template': 'dashboard/partials/founder/milestone_list.html',
        'ctx_name': 'milestones', 'order_by': '-year'
    },
}


# ==============================================================================
# 3. HELPER UTILITIES
# ==============================================================================

def get_active_profile(user):
    """Retrieves the correct profile object based on the user's role safely."""
    try:
        if user.role == 'EXPERT':
            return getattr(user, 'expert_profile', None)
        elif user.role == 'VISIONARY':
            return getattr(user, 'visionary_profile', None)
        elif user.role == 'FOUNDER':
            return getattr(user, 'founder_profile', None)
    except Exception:
        return None
    return None


def get_entity_owner(config, user, profile):
    """Determines the parent object (User or Profile) for a specific entity type."""
    if config['owner'] == 'user':
        return user
    return profile


# ==============================================================================
# 4. DASHBOARD & ONBOARDING VIEWS
# ==============================================================================

@login_required
def dashboard_view(request):
    """
    Main Dashboard Router.
    Pre-calculates secure URLs for Avatar and Cover images to prevent template recursion crashes.
    """
    # 1. Force Clean User Fetch to ensure session sync
    try:
        user = CustomUser.objects.get(pk=request.user.pk)
    except CustomUser.DoesNotExist:
        return redirect('logout')

    role = user.role

    # 2. CRASH-PROOF MEDIA URL RESOLUTION
    # We use the @property getters defined in models.py which handle exceptions internally
    avatar_url = getattr(user, 'get_avatar_url', "/static/img/defaults/avatar_placeholder.webp")
    cover_image_url = getattr(user, 'get_cover_image_url', "/static/img/defaults/cover_placeholder.webp")

    # 3. WORKSPACE REQUESTS (Aggregated)
    team_reqs = TeamFormationRequest.objects.filter(initiator=user)
    supp_reqs = SupportRequest.objects.filter(user=user)

    # Merge and Sort (Newest first)
    combined_requests = list(team_reqs) + list(supp_reqs)
    combined_requests.sort(key=lambda x: getattr(x, 'created_at', ''), reverse=True)

    # 4. COMMON CONTEXT
    common_context = {
        'user': user,
        'avatar_url': avatar_url,  # Pre-calculated string
        'cover_image_url': cover_image_url,  # Pre-calculated string
        'social_links': user.social_links.all(),
        'contact_methods': user.contact_methods.all(),
        'requests': combined_requests,
    }

    # 5. ROLE DISPATCH
    if role == 'EXPERT':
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

    elif role == 'VISIONARY':
        p, _ = VisionaryProfile.objects.get_or_create(user=user)
        context = {
            'profile': p,
            'targets': p.learning_targets.all(),
            'logs': p.growth_logs.all().order_by('-date'),
            'blocks': p.vision_blocks.all().order_by('order'),
            **common_context
        }
        return render(request, 'dashboard/visionary_main.html', context)

    elif role == 'FOUNDER':
        p, _ = FounderProfile.objects.get_or_create(user=user)
        services_qs = CompanyService.objects.filter(founder=p).prefetch_related('gallery').order_by('order')

        context = {
            'profile': p,
            'services': services_qs,
            'milestones': p.milestones.all().order_by('-year'),
            **common_context
        }
        return render(request, 'dashboard/founder_main.html', context)

    # Fallback if role is undefined or Admin
    return redirect('/admin/')


# ==============================================================================
# 5. DATA MANAGEMENT & FORMS (GENERIC CONTROLLER)
# ==============================================================================

from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
import django.utils.timezone


@login_required
@require_POST
def manage_entity_data(request, model_name, item_id=None):
    """
    Universal POST handler.
    Correctly handles CV Uploads using OOB Swaps and Error Re-rendering.
    """

    # =========================================================
    # 1. CV UPLOAD HANDLING
    # =========================================================
    if model_name == 'cv':
        profile = get_object_or_404(ExpertProfile, user=request.user)
        form = ExpertCVForm(request.POST, request.FILES, instance=profile)

        if form.is_valid():
            form.save()

            # --- SUCCESS CASE ---
            # 1. Render the new Dashboard Card
            context = {'profile': profile}
            card_html = render_to_string('dashboard/partials/expert/expert_cv_card.html', context, request=request)

            # 2. Return Response with Logic:
            # - Update #cv-section (OOB)
            # - Close Modal (Script)
            response_html = f"""
            <!-- OOB Swap: Updates the card on the dashboard background -->
            <div id="cv-section" hx-swap-oob="outerHTML">
                {card_html}
            </div>

            <!-- Close Modal Script -->
            <script>
                document.getElementById('generic-modal').classList.add('hidden');
                lucide.createIcons();
            </script>
            """
            return HttpResponse(response_html)

        else:
            # --- ERROR CASE ---
            # Re-render the form inside the modal so user sees "File too big" or "Required"
            return render(request, 'dashboard/partials/modal_form_base.html', {
                'form': form,
                'title': 'Update Resume / CV',
                'target_url': 'cv',
                'hx_target': '#modal-content',  # Keep response inside modal to show errors
                'item_id': None,
            })

    # =========================================================
    # 2. STANDARD ENTITY HANDLING
    # =========================================================
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Configuration Error", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    # --- IMAGE GALLERIES ---
    if model_name in ['project_image', 'service_image']:
        is_project = (model_name == 'project_image')
        parent_id = request.GET.get('project_id') if is_project else request.GET.get('service_id')
        parent_model = ExpertProject if is_project else CompanyService
        parent_field = 'profile' if is_project else 'founder'

        kwargs = {'id': parent_id, parent_field: profile}
        parent_obj = get_object_or_404(parent_model, **kwargs)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            if is_project:
                img.project = parent_obj
            else:
                img.service = parent_obj
            img.save()

            if is_project:
                return render(request, config['template'],
                              {'projects': profile.projects.all().prefetch_related('gallery').order_by('order')})
            else:
                return render(request, config['template'],
                              {'services': profile.services.all().prefetch_related('gallery').order_by('order')})
        return HttpResponse("Form Error", status=400)

    owner_obj = get_entity_owner(config, user, profile)
    instance = None
    if item_id:
        filter_kwargs = {'id': item_id}
        if model_name == 'team_req':
            filter_kwargs['initiator'] = user
        elif model_name in ['support_req', 'claim']:
            filter_kwargs['user'] = user
        else:
            filter_kwargs[config['owner']] = owner_obj
        instance = get_object_or_404(config['model'], **filter_kwargs)

    # --- WORKSPACE REQUESTS ---
    if model_name == 'team_req':
        form = config['form'](request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.initiator = user
            obj.save()
            reqs = list(TeamFormationRequest.objects.filter(initiator=user)) + list(
                SupportRequest.objects.filter(user=user))
            reqs.sort(key=lambda x: getattr(x, 'created_at', ''), reverse=True)
            return render(request, config['template'], {'requests': reqs})
        return HttpResponse(f"Error: {form.errors}", status=400)

    if model_name == 'support_req':
        form = config['form'](request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = user
            obj.agreement_at = django.utils.timezone.now()
            obj.save()
            reqs = list(TeamFormationRequest.objects.filter(initiator=user)) + list(
                SupportRequest.objects.filter(user=user))
            reqs.sort(key=lambda x: getattr(x, 'created_at', ''), reverse=True)
            return render(request, config['template'], {'requests': reqs})
        return HttpResponse(f"Error: {form.errors}", status=400)

    # --- STANDARD ITEMS ---
    form = config['form'](request.POST, request.FILES, instance=instance)
    if form.is_valid():
        obj = form.save(commit=False)
        if model_name == 'claim':
            obj.user = user
        else:
            setattr(obj, config['owner'], owner_obj)
        obj.save()

        context = {}
        if config['template'] == 'dashboard/partials/identity/social_contact_list.html':
            context['social_links'] = user.social_links.all()
            context['contact_methods'] = user.contact_methods.all()
        else:
            related_mgr = getattr(owner_obj, config['related_name'])
            queryset = related_mgr.all()
            if 'order_by' in config: queryset = queryset.order_by(config['order_by'])
            if config.get('is_user_ctx'):
                context['user'] = user
            else:
                context[config['ctx_name']] = queryset
        return render(request, config['template'], context)

    # Return Errors to Modal
    return HttpResponse(f"<div class='text-red-600 font-bold p-4'>Error: {form.errors.as_text()}</div>", status=400)


@login_required
def get_dashboard_form(request, model_name, item_id=None):
    """
    Renders the Modal Form.
    """
    # =========================================================
    # 1. CV FORM CONFIG
    # =========================================================
    if model_name == 'cv':
        profile = get_object_or_404(ExpertProfile, user=request.user)
        form = ExpertCVForm(instance=profile)

        return render(request, 'dashboard/partials/modal_form_base.html', {
            'form': form,
            'title': 'Update Resume / CV',
            'target_url': 'cv',
            # IMPORTANT: Target the modal itself so errors render there.
            # Success will use OOB swap to update the dashboard.
            'hx_target': '#modal-content',
            'item_id': None,
        })

    # =========================================================
    # 2. STANDARD FORM CONFIG
    # =========================================================
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid Request", status=400)

    config = ENTITY_CONFIG[model_name]
    instance = None
    if item_id:
        instance = get_object_or_404(config['model'], id=item_id)

    FormClass = config['form']
    form = FormClass(instance=instance)

    target_map = {
        'skill': '#skill-list', 'project': '#project-list', 'project_image': '#project-list',
        'exp': '#experience-list', 'cred': '#credential-list', 'thought': '#thought-list',
        'pref': '#preference-list', 'target': '#target-list', 'log': '#log-list',
        'block': '#vision-blocks', 'service': '#service-list', 'service_image': '#service-list',
        'milestone': '#milestone-list', 'social': '#social-contact-list', 'contact': '#social-contact-list',
        'team_req': '#workspace-list', 'support_req': '#workspace-list', 'claim': '#claim-list'
    }

    hx_target = target_map.get(model_name, '#modal-content')

    context = {
        'form': form,
        'title': f"{'Edit' if instance else 'Add'} {config['model']._meta.verbose_name}",
        'target_url': model_name,
        'item_id': item_id,
        'project_id': request.GET.get('project_id'),
        'service_id': request.GET.get('service_id'),
        'hx_target': hx_target
    }
    return render(request, 'dashboard/partials/modal_form_base.html', context)
@login_required
@require_POST
def delete_entity_item(request, model_name, item_id):
    """
    Universal Deletion Handler.
    Returns empty 200 OK so HTMX removes the element from DOM.
    """
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    filter_kwargs = {'id': item_id}

    # Security: Ensure user owns the item being deleted
    if model_name == 'team_req':
        filter_kwargs['initiator'] = user
    elif model_name == 'support_req':
        filter_kwargs['user'] = user
    elif model_name == 'claim':
        filter_kwargs['user'] = user
    else:
        owner_obj = get_entity_owner(config, user, profile)
        filter_kwargs[config['owner']] = owner_obj

    item = get_object_or_404(config['model'], **filter_kwargs)
    item.delete()

    return HttpResponse("")


# ==============================================================================
# 6. IDENTITY & BIO UPDATES
# ==============================================================================
@login_required
def update_cv(request):
    profile = get_object_or_404(ExpertProfile, user=request.user)

    # Check if we are entering edit mode via GET param
    is_edit_mode = request.GET.get('mode') == 'edit'

    if request.method == "POST":
        # HANDLE FILE UPLOAD
        if 'cv_file' in request.FILES:
            profile.cv_file = request.FILES['cv_file']
            profile.save()
            # Turn off edit mode after save
            is_edit_mode = False

    context = {
        'profile': profile,
        'cv_edit_mode': is_edit_mode
    }

    return render(request, 'partials/expert_cv_card.html', context)
@login_required
@require_POST
def update_avatar(request):
    """
    Updates the Avatar via HTMX.
    Returns the 'Identity Card' partial which includes both Avatar and Cover.
    """
    user = request.user
    if request.method == 'POST' and request.FILES.get('avatar'):
        # 1. Update the avatar
        user.avatar = request.FILES['avatar']
        user.save()

        # 2. Re-fetch profile to ensure data is fresh
        profile = get_active_profile(user)

        # 3. Get the absolute latest URLs (using crash-proof logic)
        avatar_url = getattr(user, 'get_avatar_url', "/static/img/defaults/avatar_placeholder.webp")
        cover_url = getattr(user, 'get_cover_image_url', "/static/img/defaults/cover_placeholder.webp")

        context = {
            'user': user,
            'profile': profile,
            'avatar_url': avatar_url,
            'cover_image_url': cover_url,
        }
        return render(request, 'dashboard/partials/identity/identity_card.html', context)

    return HttpResponse(status=400)


@login_required
@require_POST
def update_cover(request):
    """
    Updates the Cover Image via HTMX.
    Returns the 'Identity Card' partial.
    """
    user = request.user
    if request.method == 'POST' and request.FILES.get('cover_image'):
        # 1. Update the cover image
        user.cover_image = request.FILES['cover_image']
        user.save()

        # 2. Re-fetch profile
        profile = get_active_profile(user)

        # 3. Get the absolute latest URLs
        avatar_url = getattr(user, 'get_avatar_url', "/static/img/defaults/avatar_placeholder.webp")
        cover_url = getattr(user, 'get_cover_image_url', "/static/img/defaults/cover_placeholder.webp")

        context = {
            'user': user,
            'profile': profile,
            'avatar_url': avatar_url,
            'cover_image_url': cover_url,
        }
        return render(request, 'dashboard/partials/identity/identity_card.html', context)

    return HttpResponse(status=400)


@login_required
def update_bio(request):
    """
    Handles Bio/About Section Updates (Inline Editing).
    """
    user = request.user
    profile = get_active_profile(user)

    # Determine Form and Template based on Role
    if user.role == 'EXPERT':
        FormClass = ExpertBioForm
        template = 'dashboard/partials/expert/bio_section.html'
    elif user.role == 'VISIONARY':
        FormClass = VisionaryBioForm
        template = 'dashboard/partials/visionary/bio_section.html'
    else:
        FormClass = FounderBioForm
        template = 'dashboard/partials/founder/bio_section.html'

    # GET Request: Enter Edit Mode
    if request.method == 'GET' and request.GET.get('mode') == 'edit':
        form = FormClass(instance=profile)
        return render(request, template, {'profile': profile, 'form': form, 'edit_mode': True})

    # POST Request: Save and Return Read-Only View
    if request.method == 'POST':
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return render(request, template, {'profile': profile, 'edit_mode': False})

    # Default: Return Read-Only View
    return render(request, template, {'profile': profile, 'edit_mode': False})


# ==============================================================================
# 7. PUBLIC PROFILES
# ==============================================================================

def public_profile_view(request, identifier):
    """
    Renders public profiles based on CoreLink ID.
    Fixed to ensure UniversalContactMethod and Social links are passed correctly.
    """
    # 1. Find user by corelink_id (Public Badge ID)
    target_user = get_object_or_404(CustomUser, corelink_id=identifier)

    # =========================================================
    # 2. FETCH UNIVERSAL DATA (Contact & Socials)
    # =========================================================
    # Explicitly fetch these to ensure they are available in context
    contact_methods = UniversalContactMethod.objects.filter(user=target_user).order_by('-created_at')
    social_links = UniversalSocialLink.objects.filter(user=target_user).order_by('order')

    # =========================================================
    # 3. HANDLE EXPERT PROFILE
    # =========================================================
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Expert',
            # Pass the fetched universal data to the template
            'contact_methods': contact_methods,
            'social_links': social_links,
            # Expert specific data
            'headlines': profile.headlines.all(),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at'),
            # Preferences
            'job_preferences': profile.job_preferences.filter(is_active=True),
        }
        return render(request, 'profiles/public_expert.html', context)

    # =========================================================
    # 4. HANDLE FOUNDER PROFILE
    # =========================================================
    elif hasattr(target_user, 'founder_profile'):
        profile = target_user.founder_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Founder',
            'contact_methods': contact_methods,
            'social_links': social_links,
            'milestones': profile.milestones.all().order_by('-year'),
            'services': profile.services.all().order_by('order'),
        }
        return render(request, 'profiles/public_founder.html', context)

    # =========================================================
    # 5. HANDLE VISIONARY PROFILE
    # =========================================================
    elif hasattr(target_user, 'visionary_profile'):
        profile = target_user.visionary_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Visionary',
            'contact_methods': contact_methods,
            'social_links': social_links,
            'targets': profile.learning_targets.all(),
            'blocks': profile.vision_blocks.all().order_by('order'),
            'logs': profile.growth_logs.all().order_by('-date'),
        }
        return render(request, 'profiles/public_visionary.html', context)

    raise Http404("Profile not found")