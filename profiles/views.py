import logging
import django.utils.timezone
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponse, Http404
from django.template.loader import render_to_string
from .utils import optimize_for_web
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
    VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project, ProjectImage,
    FounderProfile, CompanyService, CompanyMilestone,
    ProjectGalleryImage, ServiceGalleryImage
)

# --- PROFILES DOMAIN (Forms) ---
from .forms import (
    ExpertBioForm, ExpertHeadlineForm, ExpertSkillForm, ExperienceForm,
    ProjectForm, JobPreferenceForm, ExpertCredentialForm, ExpertThoughtForm,
    VisionaryBioForm, LearningTargetForm, GrowthLogForm, VisionBlockForm, CertificationForm, VisionaryProjectForm, VisionaryProjectImageForm,
    FounderBioForm, CompanyServiceForm, CompanyMilestoneForm,CompanyNewsForm,

    FounderStatusForm ,
    ProjectGalleryImageForm, ExpertCVForm,FounderStatusForm
)



# --- OPERATIONS DOMAIN ---
from operations.models import AchievementClaim
from operations.forms import AchievementClaimForm

# Logger setup
logger = logging.getLogger(__name__)

# ==============================================================================
# 2. ENTITY CONFIGURATION (GENERIC CONTROLLER MAP)
# Warning: Do not change keys or ctx_names as templates rely on them.
# ==============================================================================
ENTITY_CONFIG = {
    # --- OPERATIONS ---
    # In views.py -> ENTITY_CONFIG
'claim': {
    'model': AchievementClaim,
    'form': AchievementClaimForm,
    'owner': 'user',
    'related_name': None,
    # Make sure this path matches the file you just created:
    'template': 'dashboard/partials/operations/claim_list.html',
    'ctx_name': 'claims',
    'is_user_ctx': False,
    'order_by': '-created_at' # Keeps newest at top
},



    # --- IDENTITY ---
    'social': {
        'model': UniversalSocialLink, 'form': UniversalSocialLinkForm, 'owner': 'user',
        'related_name': 'social_links', 'template': 'dashboard/partials/identity/social_list.html',
        'ctx_name': 'social_links', 'is_user_ctx': False
    },
    'contact': {
        'model': UniversalContactMethod, 'form': UniversalContactMethodForm, 'owner': 'user',
        'related_name': 'contact_methods', 'template': 'dashboard/partials/identity/contact_list.html',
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
   'growth_log': {
        'model': GrowthLog, 'form': GrowthLogForm, 'owner': 'profile', 'related_name': 'growth_logs',
        'template': 'dashboard/partials/visionary/log_list.html', 'ctx_name': 'logs', 'order_by': '-date'
    },
    'block': {
        'model': VisionBlock, 'form': VisionBlockForm, 'owner': 'profile', 'related_name': 'vision_blocks',
        'template': 'dashboard/partials/visionary/vision_blocks.html', 'ctx_name': 'blocks', 'order_by': 'order'
    },
    'cert': {
        'model': Certification, 'form': CertificationForm, 'owner': 'profile',
        'related_name': 'certifications', 'template': 'dashboard/partials/visionary/cert_list.html',
        'ctx_name': 'certifications', 'order_by': '-issue_date'
    },
    'vis_project': {
        'model': Project, 'form': VisionaryProjectForm, 'owner': 'profile',
        'related_name': 'projects', 'template': 'dashboard/partials/visionary/project_grid.html',
        'ctx_name': 'projects', 'order_by': '-created_at'
    },
    'vis_project_image': {
        'model': ProjectImage, 'form': VisionaryProjectImageForm, 'owner': 'project__profile',
        'related_name': None, 'template': 'dashboard/partials/visionary/project_grid.html'
    }}


# ==============================================================================
# 3. HELPER UTILITIES
# ==============================================================================

# ==============================================================================
# 3. HELPER UTILITIES
# ==============================================================================

# ==============================================================================
# 3. HELPER UTILITIES
# ==============================================================================

def get_active_profile(user):
    """Retrieves the correct profile object based on the user's role safely."""
    # Removed try/except to expose real DB errors instead of returning None silently
    if user.role == 'EXPERT':
        profile, _ = ExpertProfile.objects.get_or_create(user=user)
        return profile
    elif user.role == 'VISIONARY':
        profile, _ = VisionaryProfile.objects.get_or_create(user=user)
        return profile
    elif user.role == 'FOUNDER':
        profile, _ = FounderProfile.objects.get_or_create(user=user)
        return profile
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
    """
    # 1. Force Clean User Fetch to ensure session sync
    try:
        user = CustomUser.objects.get(pk=request.user.pk)
    except CustomUser.DoesNotExist:
        return redirect('logout')

    role = user.role

    # 2. CRASH-PROOF MEDIA URL RESOLUTION
    # We delegate strictly to the Model properties.
    # We do NOT use hardcoded fallbacks here anymore, preventing conflicts.
    avatar_url = user.get_avatar_url
    cover_image_url = user.get_cover_image_url




    # 4. COMMON CONTEXT
    common_context = {
        'user': user,
        'avatar_url': avatar_url,
        'cover_image_url': cover_image_url,
        'social_links': user.social_links.all(),
        'contact_methods': user.contact_methods.all(),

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
            'certifications': p.certifications.all().order_by('-issue_date'),
            'projects': p.projects.all().prefetch_related('gallery').order_by('-created_at'),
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

@login_required
@require_POST
def manage_entity_data(request, model_name, item_id=None):
    """
    Universal POST handler for Entity Management.
    """
    # 1. FORCE CLEAN USER FETCH
    user = get_object_or_404(CustomUser, pk=request.user.pk)

    # 2. GET PROFILE (Using the updated get_active_profile from previous step)
    profile = get_active_profile(user)

    # =========================================================
    # SPECIAL CASE: EXPERT CV UPLOAD
    # =========================================================
    if model_name == 'cv':
        expert_profile = get_object_or_404(ExpertProfile, user=user)
        form = ExpertCVForm(request.POST, request.FILES, instance=expert_profile)
        if form.is_valid():
            form.save()
            context = {'profile': expert_profile}
            card_html = render_to_string('dashboard/partials/expert/expert_cv_card.html', context, request=request)
            return HttpResponse(
                f'<div id="cv-section" hx-swap-oob="outerHTML">{card_html}</div><script>document.getElementById("generic-modal").classList.add("hidden");if(typeof lucide!=="undefined"){{lucide.createIcons();}}</script>')
        else:
            return render(request, 'dashboard/partials/modal_form_base.html',
                          {'form': form, 'title': 'Update Resume', 'target_url': 'cv', 'hx_target': '#modal-content',
                           'hx_swap': 'innerHTML'})

    # =========================================================
    # SPECIAL CASE: FOUNDER STATUS
    # =========================================================
    if model_name == 'status':
        if not hasattr(user, 'founder_profile'):
            return HttpResponse("Founder Profile not found", status=404)
        form = FounderStatusForm(request.POST, instance=user.founder_profile)
        if form.is_valid():
            form.save()
            context = {'profile': user.founder_profile}
            card_html = render_to_string('dashboard/partials/founder/status_card.html', context, request=request)
            return HttpResponse(
                f'<div id="founder-status-card" hx-swap-oob="outerHTML">{card_html}</div><script>document.getElementById("generic-modal").classList.add("hidden");</script>')
        return render(request, 'dashboard/partials/modal_form_base.html',
                      {'form': form, 'title': 'Update Status', 'target_url': 'status', 'hx_target': '#modal-content',
                       'hx_swap': 'innerHTML'})

    # =========================================================
    # CONFIG VALIDATION
    # =========================================================
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Configuration Error: Unknown Model", status=400)
    config = ENTITY_CONFIG[model_name]

    # =========================================================
    # SPECIAL CASE: GALLERIES
    # =========================================================
    if model_name in ['project_image', 'service_image', 'vis_project_image']:
        if model_name == 'vis_project_image':
            parent_obj = get_object_or_404(Project, id=request.GET.get('project_id'), profile=profile)
        elif model_name == 'project_image':
            parent_obj = get_object_or_404(ExpertProject, id=request.GET.get('project_id'), profile=profile)
        else:
            parent_obj = get_object_or_404(CompanyService, id=request.GET.get('service_id'), founder=profile)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            if model_name in ['vis_project_image', 'project_image']:
                img.project = parent_obj
            else:
                img.service = parent_obj
            img.save()

            if model_name == 'vis_project_image':
                ctx_qs = profile.projects.all().prefetch_related('gallery').order_by('-created_at')
            elif model_name == 'project_image':
                ctx_qs = profile.projects.all().prefetch_related('gallery').order_by('order')
            else:
                ctx_qs = profile.services.all().prefetch_related('gallery').order_by('order')

            return render(request, config['template'],
                          {'items': ctx_qs})  # Assuming generic key or specific key handled in template
        return HttpResponse("Gallery Upload Error", status=400)

    # =========================================================
    # OWNER RESOLUTION
    # =========================================================
    if config['owner'] == 'user':
        owner_obj = user
    elif config['owner'] in ['profile', 'founder', 'expert']:
        if not profile:
            # Emergency creation if get_active_profile somehow returned None
            return HttpResponse(f"Profile Missing: User {user.id} has role {user.role} but no profile.", status=400)
        owner_obj = profile
    elif config['owner'] == 'initiator':
        owner_obj = user
    else:
        owner_obj = user

    # FETCH INSTANCE (EDIT MODE)
    instance = None
    if item_id:
        filter_kwargs = {'id': item_id}
        if config['owner'] == 'user':
            filter_kwargs[config['owner']] = user
        else:
            filter_kwargs[config['owner']] = owner_obj
        instance = get_object_or_404(config['model'], **filter_kwargs)

    # =========================================================
    # SAVE HANDLER
    # =========================================================
    form = config['form'](request.POST, request.FILES, instance=instance)

    if form.is_valid():
        obj = form.save(commit=False)

        # --- FIX IS HERE: FORCE ASSIGNMENT ---
        # We assume ENTITY_CONFIG['owner'] matches the model field name (e.g., 'profile', 'user').
        # We do NOT use hasattr() because it returns False for unset ForeignKeys.
        field_name = config['owner']
        setattr(obj, field_name, owner_obj)

        obj.save()
        form.save_m2m()

        # CONTEXT PREPARATION
        context = {}
        if config.get('is_user_ctx'):
            context['user'] = user
        else:
            rel_name = config.get('related_name')
            if rel_name and hasattr(owner_obj, rel_name):
                queryset = getattr(owner_obj, rel_name).all()
            else:
                lookup = {config['owner']: owner_obj}
                queryset = config['model'].objects.filter(**lookup)

            if 'order_by' in config:
                queryset = queryset.order_by(config['order_by'])

            context[config.get('ctx_name', 'items')] = queryset

        return render(request, config['template'], context)

    # ERROR HANDLING
    target_map = {
        'skill': '#skill-list', 'project': '#project-list', 'service': '#service-list',
        'milestone': '#milestone-list', 'social': '#social-list', 'contact': '#contact-list',
        'claim': '#claim-list', 'cert': '#cert-list', 'target': '#target-list',
        'log': '#log-list', 'block': '#vision-blocks'
    }
    hx_target = target_map.get(model_name, '#modal-content')
    hx_swap = 'outerHTML' if hx_target != '#modal-content' else 'innerHTML'

    return render(request, 'dashboard/partials/modal_form_base.html', {
        'form': form, 'title': f"Error: {config['model']._meta.verbose_name}",
        'target_url': model_name, 'item_id': item_id,
        'hx_target': hx_target, 'hx_swap': hx_swap
    }, status=200)
@login_required
def get_dashboard_form(request, model_name, item_id=None):
    """
    Renders the Modal Form with dynamic HTMX targets and swap logic.
    Handles Expert CV, Founder Status, News Redirect, and Standard Entity Forms.
    """
    user = request.user

    # =========================================================
    # 1. CV FORM CONFIG (Expert Profile Special Case)
    # =========================================================
    if model_name == 'cv':
        profile = get_object_or_404(ExpertProfile, user=user)
        form = ExpertCVForm(instance=profile)

        return render(request, 'dashboard/partials/modal_form_base.html', {
            'form': form,
            'title': 'Update Resume / CV',
            'target_url': 'cv',
            'hx_target': '#cv-section',
            'hx_swap': 'outerHTML',  # CV Card needs full replacement
            'item_id': None,
        })

    # =========================================================
    # 2. FOUNDER: STATUS & PROTOCOLS (New Addition)
    # =========================================================
    if model_name == 'status':
        # Ensure user has a founder profile to avoid attribute errors
        if hasattr(user, 'founder_profile'):
            form = FounderStatusForm(instance=user.founder_profile)

            return render(request, 'dashboard/partials/modal_form_base.html', {
                'form': form,
                'title': 'Update Active Protocols',
                'target_url': 'status',
                # Ensure your dashboard HTML has a container with this ID for the swap to work
                'hx_target': '#founder-status-card',
                'hx_swap': 'outerHTML',
                'item_id': None,
            })
        else:
            return HttpResponse("Founder Profile not found", status=404)

    # =========================================================
    # 3. FOUNDER: NEWS REDIRECT (New Addition)
    # =========================================================
    if model_name == 'news':
        return redirect('news_create')

    # =========================================================
    # 4. STANDARD FORM CONFIG (Existing Logic)
    # =========================================================
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid Request", status=400)

    config = ENTITY_CONFIG[model_name]
    instance = None
    if item_id:
        instance = get_object_or_404(config['model'], id=item_id)

    FormClass = config['form']
    form = FormClass(instance=instance)

    # MAP: Models -> HTML Container IDs
    target_map = {
        'skill': '#skill-list',
        'project': '#project-list',
        'project_image': '#project-list',
        'exp': '#experience-list',
        'cred': '#credential-list',
        'thought': '#thought-list',
        'pref': '#preference-list',
        'target': '#target-list',
        'log': '#log-list',
        'block': '#vision-blocks',
        'cert': '#cert-list',

        'certification': '#cert-list',
        'vis_project': '#project-list',
        'vis_project_image': '#project-list',
        'service': '#service-list',
        'service_image': '#service-list',
        'milestone': '#milestone-list',
        'social': '#social-list',
        'contact': '#contact-list',

        'claim': '#claim-list'
    }

    # 1. Determine Target
    hx_target = target_map.get(model_name, '#modal-content')

    # 2. Determine Swap Strategy
    # If we are targeting the modal content (default), use innerHTML.
    # If we are targeting a List Container (e.g., #claim-list), use outerHTML
    # to prevent nesting the new list inside the old one.
    hx_swap = 'outerHTML' if hx_target != '#modal-content' else 'innerHTML'

    context = {
        'form': form,
        'title': f"{'Edit' if instance else 'Add'} {config['model']._meta.verbose_name}",
        'target_url': model_name,
        'item_id': item_id,
        'project_id': request.GET.get('project_id'),
        'service_id': request.GET.get('service_id'),
        'hx_target': hx_target,
        'hx_swap': hx_swap  # <-- Passed to template
    }

    # Kept as 'modal_form_base.html' to match your existing partials structure
    return render(request, 'dashboard/partials/modal_form_base.html', context)
@login_required
@require_POST
def delete_entity_item(request, model_name, item_id):
    """
    Universal Deletion Handler.
    Refreshes the specific list container via HTMX after deletion.
    """
    # 1. Configuration Validation
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid Configuration", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    # 2. Security Setup: Determine Owner & Filters
    filter_kwargs = {'id': item_id}
    # We need to determine the owner object for standard cases later
    owner_obj = None

    # Special handling for models linked directly to User vs Profile
    if model_name in ['claim', 'social', 'contact']:
        filter_kwargs['user'] = user
    else:
        # Standard Profile-linked entities (Skills, Projects, etc.)
        owner_obj = get_entity_owner(config, user, profile)
        filter_kwargs[config['owner']] = owner_obj

    # 3. Perform Deletion
    # We fetch the item securely to ensure the user owns it
    item = get_object_or_404(config['model'], **filter_kwargs)

    # Capture parent info for images before deletion (Edge case handling for Galleries)
    parent_obj = None
    if model_name == 'project_image':
        parent_obj = item.project
    elif model_name == 'service_image':
        parent_obj = item.service
    elif model_name == 'vis_project_image':
        parent_obj = item.project

    item.delete()

    # 4. Re-Fetch Data & Render Response (THE FIX APPLIED HERE)
    context = {}

    # --- Case B: Identity Items (Social/Contact) ---
    if model_name == 'social':
        context['social_links'] = user.social_links.all()
    elif model_name == 'contact':
        context['contact_methods'] = user.contact_methods.all()

    # --- Case C: Achievement Claims (FIXED) ---
    elif model_name == 'claim':
        # ERROR WAS HERE: Changed '-date_earned' to '-created_at'
        context['claims'] = config['model'].objects.filter(user=user).order_by('-created_at')

    # --- Case D: Gallery Images (Refresh parent list or gallery) ---
    elif model_name == 'project_image' and parent_obj:
        # Return the whole project list to refresh the gallery state properly
        context['projects'] = profile.projects.all().prefetch_related('gallery').order_by('order')
    elif model_name == 'vis_project_image' and parent_obj:
        context['projects'] = profile.projects.all().prefetch_related('gallery').order_by('-created_at')
    elif model_name == 'service_image' and parent_obj:
        context['services'] = profile.services.all().prefetch_related('gallery').order_by('order')

    # --- Case E: Standard Profile Entities (Skills, Experience, etc.) ---
    else:
        # Ensure owner_obj is set if it wasn't set in step 2
        if not owner_obj:
            owner_obj = get_entity_owner(config, user, profile)

        # Use 'related_name' if available for cleaner queries
        if config.get('related_name'):
            qs = getattr(owner_obj, config['related_name']).all()
        else:
            qs = config['model'].objects.filter(**{config['owner']: owner_obj})

        # Apply ordering if defined in config
        if config.get('order_by'):
            qs = qs.order_by(config['order_by'])

        # Dynamic context name from config (e.g., 'skills', 'projects')
        context[config.get('ctx_name', 'items')] = qs

    # 5. Return the rendered partial to update the list in the DOM
    return render(request, config['template'], context)
# ==============================================================================
# 6. IDENTITY & BIO UPDATES
# ==============================================================================

@login_required
def update_cv(request):
    profile = get_object_or_404(ExpertProfile, user=request.user)
    is_edit_mode = request.GET.get('mode') == 'edit'

    if request.method == "POST":
        if 'cv_file' in request.FILES:
            profile.cv_file = request.FILES['cv_file']
            profile.save()
            is_edit_mode = False

    context = {
        'profile': profile,
        'cv_edit_mode': is_edit_mode
    }
    # Ensure consistent path with dashboard views
    return render(request, 'dashboard/partials/expert/expert_cv_card.html', context)


@login_required
@require_POST
def update_avatar(request):
    """
    Updates the Avatar via HTMX.
    """
    user = request.user
    if request.method == 'POST' and request.FILES.get('avatar'):
        # 1. Update the avatar
        user.avatar = request.FILES['avatar']
        user.save()

        # 2. Re-fetch profile
        profile = get_active_profile(user)

        # 3. Get URLs from Model Properties (Crash-Proof)
        avatar_url = user.get_avatar_url
        cover_url = user.get_cover_image_url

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
    """
    user = request.user
    if request.method == 'POST' and request.FILES.get('cover_image'):
        # 1. Update the cover image
        user.cover_image = request.FILES['cover_image']
        user.save()

        # 2. Re-fetch profile
        profile = get_active_profile(user)

        # 3. Get URLs from Model Properties (Crash-Proof)
        avatar_url = user.get_avatar_url
        cover_url = user.get_cover_image_url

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
    Handles Bio/About Section Updates.
    """
    user = request.user
    profile = get_active_profile(user)

    if user.role == 'EXPERT':
        FormClass = ExpertBioForm
        template = 'dashboard/partials/expert/bio_section.html'
    elif user.role == 'VISIONARY':
        FormClass = VisionaryBioForm
        template = 'dashboard/partials/visionary/bio_section.html'
    else:
        FormClass = FounderBioForm
        template = 'dashboard/partials/founder/bio_section.html'

    if request.method == 'GET' and request.GET.get('mode') == 'edit':
        form = FormClass(instance=profile)
        return render(request, template, {'profile': profile, 'form': form, 'edit_mode': True})

    if request.method == 'POST':
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return render(request, template, {'profile': profile, 'edit_mode': False})

    return render(request, template, {'profile': profile, 'edit_mode': False})


# ==============================================================================
# 7. PUBLIC PROFILES
# ==============================================================================
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404

from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.db.models import Prefetch

# Import your models
from .models import (
     VisionaryProfile, ExpertProfile, FounderProfile,

    CompanyService, CompanyNews  # Ensure these are imported
)


def public_profile_view(request, identifier):
    """
    Renders public profiles based on Slug or CoreLink ID for all roles.
    Updated to support deep-linking for Founder News and Gallery optimization.
    """
    target_user = None

    # 1. Search for a slug in ALL profile types
    # (We use .first() to return None instead of raising 404 immediately)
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
        # 2. Fallback: Search by CoreLink ID if no slug matches
        # This will raise 404 if the ID doesn't exist either
        target_user = get_object_or_404(CustomUser, corelink_id=identifier)

        # --- AUTO-REDIRECT LOGIC ---
        # If user visits via ID (e.g., /p/FND-123), but a Slug exists (/p/tesla),
        # redirect them to the clean URL for SEO.
        found_slug = None
        if hasattr(target_user, 'visionary_profile') and target_user.visionary_profile.slug:
            found_slug = target_user.visionary_profile.slug
        elif hasattr(target_user, 'expert_profile') and target_user.expert_profile.slug:
            found_slug = target_user.expert_profile.slug
        elif hasattr(target_user, 'founder_profile') and target_user.founder_profile.slug:
            found_slug = target_user.founder_profile.slug

        if found_slug:
            return redirect('public_profile', identifier=found_slug)

    # --- Common Data Loading ---
    # Fetches social links and contact methods for ALL user types
    contact_methods = UniversalContactMethod.objects.filter(user=target_user).order_by('-created_at')
    social_links = UniversalSocialLink.objects.filter(user=target_user).order_by('order')

    # =========================================================
    # ROLE: EXPERT
    # =========================================================
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Expert',
            'contact_methods': contact_methods,
            'social_links': social_links,
            'headlines': profile.headlines.all(),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at'),
            'job_preferences': profile.job_preferences.filter(is_active=True),
        }
        return render(request, 'profiles/public_expert.html', context)

    # =========================================================
    # ROLE: FOUNDER (Business Page)
    # =========================================================
    if hasattr(target_user, 'founder_profile'):
        profile = target_user.founder_profile

        # 1. Services: Active only, sorted by order.
        services_qs = profile.services.filter(is_active=True).prefetch_related('gallery').order_by('order')

        # 2. Press/News: Published only, newest first.
        news_qs = profile.news_articles.filter(is_published=True).order_by('-published_date')

        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Founder',  # Used for internal logic, not display
            'contact_methods': contact_methods,
            'social_links': social_links,
            'milestones': profile.milestones.all().order_by('-year'),  # Chronological
            'services': services_qs,
            'news_list': news_qs,
        }
        return render(request, 'profiles/public_founder.html', context)
    # =========================================================
    # ROLE: VISIONARY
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
            'certifications': profile.certifications.all().order_by('-issue_date'),
            'projects': profile.projects.all().prefetch_related('gallery').order_by('-created_at'),
        }
        return render(request, 'profiles/public_visionary.html', context)

    # If user exists but has no profile attached
    raise Http404("Profile not found or incomplete.")


from django.urls import reverse  # <--- CRITICAL IMPORT

from django.urls import reverse
from django.template.loader import render_to_string
from django.http import HttpResponse


# ... (keep your other imports) ...

@login_required
def edit_profile(request):
    """
    HANDLES SETTINGS MODAL (Bio, Location, Headlines).
    """
    user = request.user
    profile = get_active_profile(user)

    # Select Form based on Role
    if user.role == 'VISIONARY':
        FormClass = VisionaryBioForm
    elif user.role == 'EXPERT':
        FormClass = ExpertBioForm
    else:
        FormClass = FounderBioForm

    if request.method == "POST":
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            form.save()

            # Determine which card to refresh
            if user.role == 'VISIONARY':
                template = 'dashboard/partials/visionary/id_card.html'
                target_id = "identity-section"
            else:
                # Everyone else uses the standard identity card
                template = 'dashboard/partials/identity/identity_card.html'
                target_id = "identity-section"

            context = {
                'user': user,
                'profile': profile,
                'avatar_url': user.get_avatar_url,
                'cover_image_url': user.get_cover_image_url,
                # Persist these lists so they don't disappear on refresh
                'social_links': user.social_links.all(),
                'contact_methods': user.contact_methods.all(),
            }

            card_html = render_to_string(template, context, request=request)

            # --- CRITICAL FIX IS HERE ---
            # Instead of trying to swap the modal DOM (which causes bugs),
            # we simply send a script to add the 'hidden' class.
            return HttpResponse(f"""
                <div id="{target_id}" hx-swap-oob="outerHTML">{card_html}</div>
                <script>
                    // 1. Close the modal forcefully
                    document.getElementById('generic-modal').classList.add('hidden');
                    // 2. Clear the form content (optional cleanup)
                    document.getElementById('modal-content').innerHTML = "";
                    // 3. Re-initialize icons
                    if(typeof lucide !== 'undefined') lucide.createIcons();
                </script>
            """)
    else:
        form = FormClass(instance=profile)

    return render(request, 'dashboard/partials/modal_form_base.html', {
        'form': form,
        'title': 'Edit Profile Settings',
        'submit_url': reverse('edit_profile'),  # Force post back to this view
        'button_text': 'Save Changes',
        'target_url': 'edit_profile',
        'hx_target': '#modal-content',
    })

# ==============================================================================
# EXISTING ENTITY_CONFIG (Ensure these keys exist as you had them)
# ==============================================================================
# No changes needed to ENTITY_CONFIG for: 'target', 'log', 'block', 'cert', 'vis_project'
# They are correctly mapped to your models.

# ==============================================================================
# SPECIFIC UPDATE VIEWS
# ==============================================================================

@login_required
def update_bio(request):
    """
    Handles Narrative Updates.
    GET: Returns the edit form or read-only view.
    POST: Saves the changes.
    """
    user = request.user
    profile = get_active_profile(user)

    # 1. Select Form and Template based on Role
    if user.role == 'VISIONARY':
        FormClass = VisionaryBioForm
        template = 'dashboard/partials/visionary/bio_section.html'
    elif user.role == 'EXPERT':
        FormClass = ExpertBioForm
        template = 'dashboard/partials/expert/bio_section.html'
    else:
        FormClass = FounderBioForm
        template = 'dashboard/partials/founder/bio_section.html'

    # 2. Handle POST (Save Changes)
    if request.method == 'POST':
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            # Return read-only view after successful save
            return render(request, template, {'profile': profile})

        # If invalid, return form with errors
        return render(request, template, {
            'profile': profile,
            'form': form,
            'edit_mode': True
        })

    # 3. Handle GET (Edit Button Click)
    # Check if we are requesting "Edit Mode"
    if request.GET.get('mode') == 'edit':
        form = FormClass(instance=profile)
        return render(request, template, {
            'profile': profile,
            'form': form,
            'edit_mode': True
        })

    # 4. Default GET (Read-Only / Cancel)
    return render(request, template, {'profile': profile})


from django.urls import reverse  # <--- Make sure this is imported at the top


@login_required
def update_status(request):
    profile = get_object_or_404(VisionaryProfile, user=request.user)

    class StatusForm(django.forms.ModelForm):
        class Meta:
            model = VisionaryProfile
            fields = ['right_now', 'current_search']
            widgets = {
                'right_now': django.forms.TextInput(attrs={'placeholder': 'e.g., Building the new API...'}),
            }

    if request.method == "POST":
        # Note: request.FILES is required because the template sets enctype="multipart/form-data"
        form = StatusForm(request.POST, request.FILES, instance=profile)

        if form.is_valid():
            form.save()
            return render(request, 'dashboard/partials/visionary/status_bar.html', {'profile': profile})
        else:
            # Errors will now properly render in the modal because we are in the correct view
            pass
    else:
        form = StatusForm(instance=profile)

    return render(request, 'dashboard/partials/modal_form_base.html', {
        'form': form,
        'title': 'Update Current Focus',

        # --- THE FIX ---
        # We explicitly tell the template where to POST.
        # This bypasses 'manage_entity_data' and sends it back to this view.
        'submit_url': reverse('update_status'),

        'target_url': 'update_status',  # Kept for reference/title logic
        'hx_target': '#status-section',
        'hx_swap': 'innerHTML'
    })


import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db import transaction
from django.contrib import messages
from django.utils.text import slugify

# INTERNAL IMPORTS
from .models import (
    FounderProfile, CompanyService, ServiceGalleryImage,
    CompanyNews, NewsGalleryImage, CompanyMilestone
)
from .forms import (
    FounderBioForm, FounderStatusForm,
    CompanyServiceForm, CompanyNewsForm,
    CompanyMilestoneForm
)
from accounts.models import UniversalSocialLink, UniversalContactMethod
from .forms import SocialLinkForm, ContactMethodForm


# ==============================================================================
# 1. FOUNDER SETTINGS
# ==============================================================================
class FounderSettingsView(LoginRequiredMixin, UpdateView):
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
        print("DEBUG: Founder Settings Form is Valid.")
        print(f"DEBUG: Files Received: {self.request.FILES}")

        # 1. Save Main Profile
        self.object = form.save()

        # 2. Save Status Form
        context = self.get_context_data()
        status_form = context['status_form']
        if status_form.is_valid():
            status_form.save()
            messages.success(self.request, "Settings updated.")
            return redirect(self.success_url)
        else:
            print(f"DEBUG: Status Form Errors: {status_form.errors}")
            return self.render_to_response(self.get_context_data(form=form))

    def form_invalid(self, form):
        print(f"DEBUG: Main Form Errors: {form.errors}")
        messages.error(self.request, "Update failed. Check errors.")
        return super().form_invalid(form)


# ==============================================================================
# 2. SERVICES
# ==============================================================================
class ServiceCreateView(LoginRequiredMixin, CreateView):
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def form_valid(self, form):
        with transaction.atomic():
            # Link the service to the user's profile
            form.instance.founder = self.request.user.founder_profile
            self.object = form.save()

            # Handle manual file uploads
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ServiceGalleryImage.objects.create(service=self.object, image=image)

        messages.success(self.request, "Service created successfully.")
        return redirect(self.success_url)


class ServiceUpdateView(LoginRequiredMixin, UpdateView):
    model = CompanyService
    form_class = CompanyServiceForm
    template_name = 'profiles/founder/pages/service_form.html'
    success_url = reverse_lazy('manage_services')

    def get_queryset(self):
        # Security: Users can only edit their own services
        return CompanyService.objects.filter(founder__user=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()

            # 1. Add new images if any were uploaded
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ServiceGalleryImage.objects.create(service=self.object, image=image)

            # 2. Handle deletions from the checkboxes in your template
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                # Ensure we only delete images belonging to THIS service (security)
                ServiceGalleryImage.objects.filter(
                    id__in=delete_ids,
                    service=self.object
                ).delete()

        messages.success(self.request, "Service updated successfully.")
        return redirect(self.success_url)
# ... (Keep ServiceList and ServiceDelete as is) ...
class ServiceListView(LoginRequiredMixin, ListView):
    model = CompanyService
    template_name = 'profiles/founder/pages/service_list.html'
    context_object_name = 'services'

    def get_queryset(self):
        return CompanyService.objects.filter(founder__user=self.request.user).order_by('order')


class ServiceDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyService
    success_url = reverse_lazy('manage_services')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return CompanyService.objects.filter(founder__user=self.request.user)


# ==============================================================================
# 3. NEWS
# ==============================================================================


class NewsCreateView(LoginRequiredMixin, CreateView):
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/founder/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def form_valid(self, form):
        with transaction.atomic():
            founder = self.request.user.founder_profile
            form.instance.founder = founder

            # Slug Generation
            if not form.instance.slug:
                base_slug = slugify(form.instance.title)
                # Adding a small hex suffix for uniqueness
                form.instance.slug = f"{base_slug}-{founder.user.id.hex[:4]}"

            self.object = form.save()

            # Gallery Management (Manual)
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                NewsGalleryImage.objects.create(news=self.object, image=image)

        messages.success(self.request, "News published successfully.")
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

            # 1. Add new gallery images
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                NewsGalleryImage.objects.create(news=self.object, image=image)

            # 2. Handle deletions
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                NewsGalleryImage.objects.filter(
                    id__in=delete_ids,
                    news=self.object
                ).delete()

        messages.success(self.request, "News updated successfully.")
        return redirect(self.success_url)

# ... (Keep NewsList, NewsDelete, NewsDetail as is) ...
class NewsListView(LoginRequiredMixin, ListView):
    model = CompanyNews
    template_name = 'profiles/founder/news/manage_list.html'
    context_object_name = 'news_list'

    def get_queryset(self):
        if hasattr(self.request.user, 'founder_profile'):
            return CompanyNews.objects.filter(founder=self.request.user.founder_profile)
        return CompanyNews.objects.none()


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

    def get_queryset(self):
        return CompanyNews.objects.all()


# ==============================================================================
# 4. OTHER VIEWS (Milestones, Network)
# ==============================================================================
# (Copy the Milestone/Network views from the previous message exactly)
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

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_contact'] = True
        return ctx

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

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['is_contact'] = True
        return ctx


class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = UniversalContactMethod
    success_url = reverse_lazy('manage_network')
    template_name = 'profiles/founder/pages/confirm_delete.html'

    def get_queryset(self):
        return UniversalContactMethod.objects.filter(user=self.request.user)



####========================EXPERT SPACE===================================######
# ==============================================================================
# EXPERT: PHASE 1 - SETTINGS & IDENTITY
# ==============================================================================

from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import ExpertProfile, ExpertHeadline
from .forms import ExpertBioForm, ExpertHeadlineForm, ExpertCVForm


# --- 1. SETTINGS (Bio, Location, CV) ---
class ExpertSettingsView(LoginRequiredMixin, UpdateView):
    model = ExpertProfile
    form_class = ExpertBioForm
    template_name = 'dashboard/expert/pages/settings.html'
    success_url = reverse_lazy('expert_settings')

    def get_object(self):
        # Automatically get the profile for the logged-in user
        return get_object_or_404(ExpertProfile, user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pass the CV form separately so we can render it in a different card
        if self.request.POST:
            context['cv_form'] = ExpertCVForm(self.request.POST, self.request.FILES, instance=self.object)
        else:
            context['cv_form'] = ExpertCVForm(instance=self.object)
        return context

    def form_valid(self, form):
        # 1. Save the Bio/Location (Main Form)
        self.object = form.save()

        # 2. Save the CV (Secondary Form)
        context = self.get_context_data()
        cv_form = context['cv_form']
        if cv_form.is_valid():
            cv_form.save()
            messages.success(self.request, "Profile & CV updated successfully.")
        else:
            messages.warning(self.request, "Profile saved, but CV had errors.")

        return super().form_valid(form)


# --- 2. HEADLINES (Your Titles) ---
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
# ==============================================================================
# EXPERT: PHASE 2 - RESUME ENGINE (SKILLS & EXPERIENCE)
# ==============================================================================

from .models import ExpertSkill, ExpertExperience
from .forms import ExpertSkillForm, ExperienceForm

# --- 1. SKILL MATRIX ---
class SkillListView(LoginRequiredMixin, ListView):
    model = ExpertSkill
    template_name = 'dashboard/expert/pages/skill_list.html'
    context_object_name = 'skills'

    def get_queryset(self):
        # Order by Level (Master -> Junior)
        return ExpertSkill.objects.filter(profile__user=self.request.user).order_by('level', 'name')

class SkillCreateView(LoginRequiredMixin, CreateView):
    model = ExpertSkill
    form_class = ExpertSkillForm
    template_name = 'dashboard/expert/pages/skill_form.html'
    success_url = reverse_lazy('manage_skills')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Skill added to matrix.")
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


# --- 2. EXPERIENCE TIMELINE ---
class ExperienceListView(LoginRequiredMixin, ListView):
    model = ExpertExperience
    template_name = 'dashboard/expert/pages/experience_list.html'
    context_object_name = 'experiences'

    def get_queryset(self):
        # Reverse chronological order
        return ExpertExperience.objects.filter(profile__user=self.request.user).order_by('-is_current', '-start_date')

class ExperienceCreateView(LoginRequiredMixin, CreateView):
    model = ExpertExperience
    form_class = ExperienceForm
    template_name = 'dashboard/expert/pages/experience_form.html'
    success_url = reverse_lazy('manage_experience')

    def form_valid(self, form):
        form.instance.profile = self.request.user.expert_profile
        messages.success(self.request, "Career history updated.")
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


# ==============================================================================
# EXPERT: PHASE 3 - PORTFOLIO & CREDENTIALS
# ==============================================================================

from django.db import transaction
from .models import ExpertProject, ProjectGalleryImage, ExpertCredential
from .forms import ProjectForm, ExpertCredentialForm


# --- 1. PROJECT PORTFOLIO (With Gallery) ---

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

            # Handle Gallery Images (name='gallery_images' in HTML)
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ProjectGalleryImage.objects.create(project=self.object, image=image)

        messages.success(self.request, "Project added to portfolio.")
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

            # 1. Add New Images
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ProjectGalleryImage.objects.create(project=self.object, image=image)

            # 2. Delete Selected Images (name='delete_images' in HTML)
            delete_ids = self.request.POST.getlist('delete_images')
            if delete_ids:
                ProjectGalleryImage.objects.filter(
                    id__in=delete_ids,
                    project=self.object
                ).delete()

        messages.success(self.request, "Project updated.")
        return redirect(self.success_url)


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = ExpertProject
    success_url = reverse_lazy('manage_projects')
    template_name = 'dashboard/expert/pages/confirm_delete.html'

    def get_queryset(self):
        return ExpertProject.objects.filter(profile__user=self.request.user)


# --- 2. CREDENTIAL VAULT (Certificates) ---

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
        messages.success(self.request, "Credential verified & added.")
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
# ==============================================================================
# EXPERT: PHASE 4 - NETWORK, THOUGHTS & PREFERENCES
# ==============================================================================

from accounts.models import UniversalSocialLink, UniversalContactMethod
from accounts.forms import UniversalSocialLinkForm, UniversalContactMethodForm
from .models import ExpertThought, JobPreference
from .forms import ExpertThoughtForm, JobPreferenceForm

# --- 1. NETWORK (Socials & Contacts) ---

class ExpertNetworkListView(LoginRequiredMixin, ListView):
    template_name = 'dashboard/expert/pages/network_list.html'
    context_object_name = 'socials'

    def get_queryset(self):
        return UniversalSocialLink.objects.filter(user=self.request.user).order_by('order')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contacts'] = UniversalContactMethod.objects.filter(user=self.request.user).order_by('-created_at')
        return context

# Social CRUD
class ExpertSocialCreateView(LoginRequiredMixin, CreateView):
    model = UniversalSocialLink
    form_class = UniversalSocialLinkForm
    template_name = 'dashboard/expert/pages/social_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Social link added.")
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

# Contact CRUD
class ExpertContactCreateView(LoginRequiredMixin, CreateView):
    model = UniversalContactMethod
    form_class = UniversalContactMethodForm
    template_name = 'dashboard/expert/pages/contact_form.html'
    success_url = reverse_lazy('expert_network')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Contact method added.")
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


# --- 2. THOUGHTS (Micro-Blog) ---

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


# --- 3. JOB PREFERENCES (Recruiter Signals) ---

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
        messages.success(self.request, "Work preference saved.")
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
# ==============================================================================
# VISIONARY: PHASE 1 - SETTINGS & IDENTITY
# ==============================================================================

from .models import VisionaryProfile, LearningTarget, GrowthLog, VisionBlock, Certification, Project, ProjectImage
from .forms import VisionaryBioForm, LearningTargetForm, GrowthLogForm, VisionBlockForm, CertificationForm, VisionaryProjectForm

# --- 1. SETTINGS (Bio, School, Focus) ---
class VisionarySettingsView(LoginRequiredMixin, UpdateView):
    model = VisionaryProfile
    form_class = VisionaryBioForm
    template_name = 'dashboard/visionary/pages/settings.html'
    success_url = reverse_lazy('visionary_settings')

    def get_object(self):
        return get_object_or_404(VisionaryProfile, user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Visionary profile updated.")
        return super().form_valid(form)


# ==============================================================================
# VISIONARY: PHASE 2 & 3 - LEARNING ENGINE & PORTFOLIO
# ==============================================================================

# --- 2. LEARNING TARGETS (Skills) ---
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
        messages.success(self.request, "Learning target added.")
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


# --- 3. GROWTH LOGS (Journal) ---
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
        messages.success(self.request, "Progress logged successfully.")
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


# --- 4. VISION BLOCKS (Essays/Manifestos) ---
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
        messages.success(self.request, "Vision block created.")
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


# --- 5. CERTIFICATIONS ---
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


# --- 6. PROJECTS (Portfolio with Gallery) ---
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

            # Handle Gallery Images
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ProjectImage.objects.create(project=self.object, file=image)

        messages.success(self.request, "Project created successfully.")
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

            # Add New Images
            images = self.request.FILES.getlist('gallery_images')
            for image in images:
                ProjectImage.objects.create(project=self.object, file=image)

            # Delete Selected Images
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