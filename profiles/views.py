import logging
import django.utils.timezone
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponse, Http404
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
    NewsGalleryFormSet,
    FounderStatusForm ,
    ProjectGalleryImageForm, ServiceGalleryImageForm, ExpertCVForm,FounderStatusForm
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
    - Handles CV Uploads (OOB Swap).
    - Handles Founder Status Updates (OOB Swap).
    - Handles Image Galleries (Project/Service).
    - Handles Standard Entities (Claims, Skills, News, etc.) via ENTITY_CONFIG.
    """
    user = request.user

    # helper to safely get profile if not passed (assumes get_active_profile exists)
    profile = get_active_profile(user)

    # =========================================================
    # 1. SPECIAL CASE: EXPERT CV UPLOAD
    # =========================================================
    if model_name == 'cv':
        # Ensure we are getting the expert profile specifically
        expert_profile = get_object_or_404(ExpertProfile, user=user)
        form = ExpertCVForm(request.POST, request.FILES, instance=expert_profile)

        if form.is_valid():
            form.save()
            # Render card and return OOB swap
            context = {'profile': expert_profile}
            card_html = render_to_string('dashboard/partials/expert/expert_cv_card.html', context, request=request)

            response_html = f"""
            <div id="cv-section" hx-swap-oob="outerHTML">
                {card_html}
            </div>
            <script>
                document.getElementById('generic-modal').classList.add('hidden');
                if (typeof lucide !== 'undefined') {{ lucide.createIcons(); }}
            </script>
            """
            return HttpResponse(response_html)
        else:
            return render(request, 'dashboard/partials/modal_form_base.html', {
                'form': form, 'title': 'Update Resume / CV', 'target_url': 'cv',
                'hx_target': '#modal-content', 'hx_swap': 'innerHTML', 'item_id': None,
            })

    # =========================================================
    # 2. SPECIAL CASE: FOUNDER STATUS (New Addition)
    # =========================================================
    if model_name == 'status':
        if not hasattr(user, 'founder_profile'):
            return HttpResponse("Founder Profile not found", status=404)

        founder_profile = user.founder_profile
        form = FounderStatusForm(request.POST, instance=founder_profile)

        if form.is_valid():
            form.save()
            # Render the Status Card and OOB Swap it
            # Assuming you have a partial for the status card
            context = {'profile': founder_profile}
            card_html = render_to_string('dashboard/partials/founder/status_card.html', context, request=request)

            response_html = f"""
            <div id="founder-status-card" hx-swap-oob="outerHTML">
                {card_html}
            </div>
            <script>
                document.getElementById('generic-modal').classList.add('hidden');
            </script>
            """
            return HttpResponse(response_html)
        else:
            return render(request, 'dashboard/partials/modal_form_base.html', {
                'form': form, 'title': 'Update Active Protocols', 'target_url': 'status',
                'hx_target': '#modal-content', 'hx_swap': 'innerHTML', 'item_id': None,
            })

    # =========================================================
    # 3. CONFIG VALIDATION & SETUP
    # =========================================================
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Configuration Error: Unknown Model", status=400)

    config = ENTITY_CONFIG[model_name]

    # =========================================================
    # 4. SPECIAL CASE: IMAGE GALLERIES
    # =========================================================
    if model_name in ['project_image', 'service_image', 'vis_project_image']:
        # Determine parent logic
        if model_name == 'vis_project_image':
            parent_id = request.GET.get('project_id')
            parent_obj = get_object_or_404(Project, id=parent_id, profile=profile)
        elif model_name == 'project_image':
            parent_id = request.GET.get('project_id')
            parent_obj = get_object_or_404(ExpertProject, id=parent_id, profile=profile)
        else:
            parent_id = request.GET.get('service_id')
            parent_obj = get_object_or_404(CompanyService, id=parent_id, founder=profile)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)

            # Assign parent based on model type
            if model_name == 'vis_project_image' or model_name == 'project_image':
                img.project = parent_obj
            else:
                img.service = parent_obj
            img.save()

            # Render specific gallery list - ADDED .distinct() TO FIX DUPLICATION
            if model_name == 'vis_project_image':
                ctx_key = 'projects'
                ctx_queryset = profile.projects.all().prefetch_related('gallery').order_by('-created_at').distinct()
            elif model_name == 'project_image':
                ctx_key = 'projects'
                ctx_queryset = profile.projects.all().prefetch_related('gallery').order_by('order').distinct()
            else:
                ctx_key = 'services'
                ctx_queryset = profile.services.all().prefetch_related('gallery').order_by('order').distinct()

            return render(request, config['template'], {ctx_key: ctx_queryset})
        return HttpResponse("Gallery Upload Error", status=400)

    # =========================================================
    # 5. OWNER RESOLUTION & INSTANCE FETCHING
    # =========================================================
    # Resolve the 'owner_obj' based on config['owner'] string
    if config['owner'] == 'user':
        owner_obj = user
    elif config['owner'] in ['profile', 'founder', 'expert']:
        owner_obj = profile
    elif config['owner'] == 'initiator':
        owner_obj = user
    else:
        # Fallback for complex relationships or direct use
        owner_obj = user

    # Fetch Instance if editing (Handling item_id)
    instance = None
    if item_id:
        filter_kwargs = {'id': item_id}

        # Security check: ensure item belongs to user/profile
        # Note: Some models might rely on 'profile', others on 'user'
        if config['owner'] == 'user' or config['owner'] == 'initiator':
            filter_kwargs[config['owner']] = user
        else:
            filter_kwargs[config['owner']] = owner_obj

        # Dynamically fetch the object using the model in config
        instance = get_object_or_404(config['model'], **filter_kwargs)

    # =========================================================
    # 6. STANDARD GENERIC HANDLER
    # =========================================================
    # Instantiate the form (Edit or Create)
    form = config['form'](request.POST, request.FILES, instance=instance)

    if form.is_valid():
        obj = form.save(commit=False)

        # Assign owner dynamically based on config (if not already handled by form)
        if hasattr(obj, config['owner']):
            setattr(obj, config['owner'], owner_obj)

        obj.save()

        # ManyToMany handling (needed if form has m2m fields and commit=False)
        form.save_m2m()

        # --- PREPARE CONTEXT FOR RENDER ---
        context = {}

        # A. If the config requires specific User context (e.g. for permission checks in template)
        if config.get('is_user_ctx'):
            context['user'] = user

        # B. Standard List Retrieval (to refresh the list via HTMX)
        else:
            # 1. Try to get data via Reverse Relationship (e.g., profile.skills.all())
            rel_name = config.get('related_name')

            if rel_name and hasattr(owner_obj, rel_name):
                queryset = getattr(owner_obj, rel_name).all()
            else:
                # 2. Fallback: Direct Filter (e.g., Skill.objects.filter(profile=profile))
                lookup = {config['owner']: owner_obj}
                queryset = config['model'].objects.filter(**lookup)

            # 3. Apply Ordering
            if 'order_by' in config:
                queryset = queryset.order_by(config['order_by'])

            # 4. Set context variable name (defaults to 'items')
            ctx_name = config.get('ctx_name', 'items')
            context[ctx_name] = queryset

        # Return the updated list fragment
        return render(request, config['template'], context)

    # =========================================================
    # 7. ERROR HANDLING
    # =========================================================
    # If form is invalid, return the form with errors (usually replacing the modal content)
    # We must re-construct context to render the form correctly
    target_url = model_name

    # Map models to correct target IDs for re-rendering logic if needed
    # (Matches get_dashboard_form logic)
    target_map = {
        'skill': '#skill-list', 'project': '#project-list', 'service': '#service-list',
        'milestone': '#milestone-list', 'social': '#social-list', 'contact': '#contact-list',
        'claim': '#claim-list', 'cert': '#cert-list'
    }
    hx_target = target_map.get(model_name, '#modal-content')
    hx_swap = 'outerHTML' if hx_target != '#modal-content' else 'innerHTML'

    return render(request, 'dashboard/partials/modal_form_base.html', {
        'form': form,
        'title': f"Error: {config['model']._meta.verbose_name}",
        'target_url': target_url,
        'item_id': item_id,
        'hx_target': hx_target,
        'hx_swap': hx_swap
    }, status=200)  # HTMX often handles 200 better for form re-renders than 400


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


def public_profile_view(request, identifier):
    """
    Renders public profiles based on Slug or CoreLink ID for all roles.
    Updated to support Expert and Founder slugs with automatic redirection.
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
        # 2. Fallback: Search by CoreLink ID if no slug matches
        target_user = get_object_or_404(CustomUser, corelink_id=identifier)

        # --- AUTO-REDIRECT LOGIC ---
        # If user visits via ID, but a Slug exists, redirect them to the clean URL
        found_slug = None
        if hasattr(target_user, 'visionary_profile'):
            found_slug = target_user.visionary_profile.slug
        elif hasattr(target_user, 'expert_profile'):
            found_slug = target_user.expert_profile.slug
        elif hasattr(target_user, 'founder_profile'):
            found_slug = target_user.founder_profile.slug

        if found_slug:
            return redirect('public_profile', identifier=found_slug)

    # --- Common Data Loading (Original Logic preserved) ---
    contact_methods = UniversalContactMethod.objects.filter(user=target_user).order_by('-created_at')
    social_links = UniversalSocialLink.objects.filter(user=target_user).order_by('order')

    # --- Profile Type Routing ---

    # EXPERT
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

    # FOUNDER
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

    # VISIONARY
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

    raise Http404("Profile not found")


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


from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db import transaction
from django.utils.text import slugify
from django.contrib import messages
from .models import FounderProfile, CompanyNews
from .forms import CompanyNewsForm, NewsGalleryFormSet


# ==============================================================================
# FOUNDER NEWS MANAGEMENT (DASHBOARD)
# ==============================================================================

class ManageNewsListView(LoginRequiredMixin, ListView):
    """List all news articles created by the logged-in founder."""
    model = CompanyNews
    template_name = 'profiles/news/manage_list.html'
    context_object_name = 'news_list'

    def get_queryset(self):
        # Safety: Ensure user has a founder profile
        if hasattr(self.request.user, 'founder_profile'):
            return CompanyNews.objects.filter(founder=self.request.user.founder_profile)
        return CompanyNews.objects.none()


class NewsCreateView(LoginRequiredMixin, CreateView):
    """Create a new article and upload gallery images."""
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['gallery_formset'] = NewsGalleryFormSet(self.request.POST, self.request.FILES)
        else:
            data['gallery_formset'] = NewsGalleryFormSet()
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        gallery_formset = context['gallery_formset']

        with transaction.atomic():
            # 1. Attach to Founder Profile
            founder = get_object_or_404(FounderProfile, user=self.request.user)
            form.instance.founder = founder

            # 2. Auto-generate Slug if missing
            if not form.instance.slug:
                form.instance.slug = slugify(form.instance.title) + f"-{founder.user.id}"

            self.object = form.save()

            # 3. Save Gallery Images
            if gallery_formset.is_valid():
                gallery_formset.instance = self.object
                gallery_formset.save()

        messages.success(self.request, "News article published!")
        return super().form_valid(form)


class NewsUpdateView(LoginRequiredMixin, UpdateView):
    """Edit article and modify gallery."""
    model = CompanyNews
    form_class = CompanyNewsForm
    template_name = 'profiles/news/form.html'
    success_url = reverse_lazy('manage_news_list')

    def get_queryset(self):
        # Security: Only allow editing own news
        return CompanyNews.objects.filter(founder__user=self.request.user)

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['gallery_formset'] = NewsGalleryFormSet(self.request.POST, self.request.FILES, instance=self.object)
        else:
            data['gallery_formset'] = NewsGalleryFormSet(instance=self.object)
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        gallery_formset = context['gallery_formset']

        with transaction.atomic():
            self.object = form.save()
            if gallery_formset.is_valid():
                gallery_formset.save()

        messages.success(self.request, "Article updated.")
        return super().form_valid(form)


class NewsDeleteView(LoginRequiredMixin, DeleteView):
    model = CompanyNews
    template_name = 'profiles/news/confirm_delete.html'
    success_url = reverse_lazy('manage_news_list')

    def get_queryset(self):
        return CompanyNews.objects.filter(founder__user=self.request.user)


# ==============================================================================
# PUBLIC NEWS VIEWS
# ==============================================================================

class NewsDetailView(DetailView):
    """Public view for a single news article."""
    model = CompanyNews
    template_name = 'profiles/news/detail.html'
    context_object_name = 'article'
    query_pk_and_slug = True

    def get_queryset(self):
        # Public only sees published news
        return CompanyNews.objects.filter(is_published=True)