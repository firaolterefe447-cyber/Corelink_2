import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from django.http import HttpResponse, HttpResponseForbidden, Http404
from django.db import transaction
from django.template.loader import render_to_string

# ==========================================
# 1. IMPORTS & DEPENDENCIES
# ==========================================

# --- ACCOUNTS DOMAIN ---
from accounts.models import CustomUser, UniversalSocialLink, UniversalContactMethod
from accounts.forms import UniversalSocialLinkForm, UniversalContactMethodForm
from accounts.services import generate_corelink_id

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
    ExpertApplicationForm, ExpertHeadlineForm, ExpertSkillForm, ExperienceForm,
    ProjectForm, JobPreferenceForm, ExpertCredentialForm, ExpertThoughtForm,
    VisionaryApplicationForm, LearningTargetForm, GrowthLogForm, VisionBlockForm,
    FounderApplicationForm, CompanyServiceForm, CompanyMilestoneForm,
    ProjectGalleryImageForm, ServiceGalleryImageForm
)
from workspace.models import TeamFormationRequest, SupportRequest
from workspace.forms import TeamFormationForm, SupportRequestForm
from operations.models import AchievementClaim
from operations.forms import AchievementClaimForm
# ==========================================
# 2. THE BRAIN: ENTITY CONFIGURATION
# ==========================================
# This dictionary maps the URL keyword (e.g., 'skill') to the logic required to handle it.
# It defines the Model, the Form, who owns it (User vs Profile), and where to render the list.

ENTITY_CONFIG = {
# --- OPERATIONS (User Owned) ---
    'claim': {
        'model': AchievementClaim,
        'form': AchievementClaimForm,
        'owner': 'user',
        # Since your model didn't have related_name, Django calls it 'achievementclaim_set'
        'related_name': 'achievementclaim_set',
        'template': 'dashboard/partials/operations/claim_list.html',
        'ctx_name': 'claims',
        'is_user_ctx': False
    },
# --- WORKSPACE (User Owned) ---
    'team_req': {
        'model': TeamFormationRequest, 'form': TeamFormationForm,
        'owner': 'initiator', # Maps to user
        'related_name': 'team_requests', # You might need to add related_name='team_requests' to the model field in workspace/models.py or assume default
        'template': 'dashboard/partials/workspace/request_list.html', 'ctx_name': 'requests',
        'is_user_ctx': False # We will handle context manually
    },
    'support_req': {
        'model': SupportRequest, 'form': SupportRequestForm,
        'owner': 'user',
        'related_name': 'support_requests',
        'template': 'dashboard/partials/workspace/request_list.html', 'ctx_name': 'requests'
    },
    # --- IDENTITY (User Owned) ---
    'social': {
        'model': UniversalSocialLink, 'form': UniversalSocialLinkForm,
        'owner': 'user', 'related_name': 'social_links',
        'template': 'dashboard/partials/identity/social_contact_list.html', 'ctx_name': 'user', 'is_user_ctx': True
    },
    'contact': {
        'model': UniversalContactMethod, 'form': UniversalContactMethodForm,
        'owner': 'user', 'related_name': 'contact_methods',
        'template': 'dashboard/partials/identity/social_contact_list.html', 'ctx_name': 'user', 'is_user_ctx': True
    },

    # --- EXPERT (Profile Owned) ---
    'headline': {
        'model': ExpertHeadline, 'form': ExpertHeadlineForm,
        'owner': 'profile', 'related_name': 'headlines',
        'template': 'dashboard/partials/identity/identity_card.html', 'ctx_name': 'headlines'
    },
    'skill': {
        'model': ExpertSkill, 'form': ExpertSkillForm,
        'owner': 'profile', 'related_name': 'skills',
        'template': 'dashboard/partials/expert/skills_list.html', 'ctx_name': 'skills'
    },
    'project': {
        'model': ExpertProject, 'form': ProjectForm,
        'owner': 'profile', 'related_name': 'projects',
        'template': 'dashboard/partials/expert/project_list.html', 'ctx_name': 'projects',
        'order_by': 'order'
    },
    'project_image': {
        'model': ProjectGalleryImage, 'form': ProjectGalleryImageForm,
        'owner': 'project__profile',  # Check permission via project owner
        'related_name': None,  # Special handling
        'template': 'dashboard/partials/expert/project_list.html',
    },
    'exp': {
        'model': ExpertExperience, 'form': ExperienceForm,
        'owner': 'profile', 'related_name': 'experiences',
        'template': 'dashboard/partials/expert/experience_list.html', 'ctx_name': 'experiences',
        'order_by': '-start_date'
    },
    'cred': {
        'model': ExpertCredential, 'form': ExpertCredentialForm,
        'owner': 'profile', 'related_name': 'credentials',
        'template': 'dashboard/partials/expert/credential_list.html', 'ctx_name': 'credentials'
    },
    'thought': {
        'model': ExpertThought, 'form': ExpertThoughtForm,
        'owner': 'profile', 'related_name': 'thoughts',
        'template': 'dashboard/partials/expert/thought_list.html', 'ctx_name': 'thoughts',
        'order_by': '-created_at'
    },
    'pref': {
        'model': JobPreference, 'form': JobPreferenceForm,
        'owner': 'expert', 'related_name': 'job_preferences',  # Note: Model field is 'expert', not 'profile'
        'template': 'dashboard/partials/expert/preference_list.html', 'ctx_name': 'preferences'
    },

    # --- VISIONARY (Profile Owned) ---
    'target': {
        'model': LearningTarget, 'form': LearningTargetForm,
        'owner': 'profile', 'related_name': 'learning_targets',
        'template': 'dashboard/partials/visionary/target_list.html', 'ctx_name': 'targets'
    },
    'log': {
        'model': GrowthLog, 'form': GrowthLogForm,
        'owner': 'profile', 'related_name': 'growth_logs',
        'template': 'dashboard/partials/visionary/log_list.html', 'ctx_name': 'logs',
        'order_by': '-date'
    },
    'block': {
        'model': VisionBlock, 'form': VisionBlockForm,
        'owner': 'profile', 'related_name': 'vision_blocks',
        'template': 'dashboard/partials/visionary/vision_blocks.html', 'ctx_name': 'blocks',
        'order_by': 'order'
    },

    # --- FOUNDER (Profile Owned) ---
    'service': {
        'model': CompanyService, 'form': CompanyServiceForm,
        'owner': 'founder', 'related_name': 'services',  # Note: Model field is 'founder'
        'template': 'dashboard/partials/founder/service_list.html', 'ctx_name': 'services'
    },
    'service_image': {
        'model': ServiceGalleryImage, 'form': ServiceGalleryImageForm,
        'owner': 'service__founder',  # Permission check via founder profile
        'related_name': None,
        'template': 'dashboard/partials/founder/service_list.html',
    },
    'milestone': {
        'model': CompanyMilestone, 'form': CompanyMilestoneForm,
        'owner': 'profile', 'related_name': 'milestones',
        'template': 'dashboard/partials/founder/milestone_list.html', 'ctx_name': 'milestones',
        'order_by': '-year'
    },
}


# ==========================================
# 3. HELPER UTILITIES
# ==========================================

def get_active_profile(user):
    """Retrieves the correct profile object based on the user's role."""
    if user.role == 'EXPERT':
        return getattr(user, 'expert_profile', None)
    elif user.role == 'VISIONARY':
        return getattr(user, 'visionary_profile', None)
    elif user.role == 'FOUNDER':
        return getattr(user, 'founder_profile', None)
    return None


def get_entity_owner(config, user, profile):
    """Determines the parent object (User or Profile) for a specific entity type."""
    if config['owner'] == 'user':
        return user
    return profile


# ==========================================
# 4. DASHBOARD & ONBOARDING VIEWS
# ==========================================

def join_gate_view(request):
    """Renders the entry gate."""
    return render(request, 'profiles/join_gate.html')


@require_POST
def submit_application(request):
    """Atomic Onboarding Transaction."""
    role_raw = request.POST.get('role', '').lower()

    # --- PHONE FORMATTING LOGIC ---
    # Capture raw input, strip spaces
    phone_raw = request.POST.get('phone_number', '').strip()

    # If it starts with 9 and is 9 digits long, prepend +251
    if phone_raw.startswith('9') and len(phone_raw) == 9:
        phone = f"+251{phone_raw}"
    # If they typed it without the + but included 251
    elif phone_raw.startswith('251') and len(phone_raw) == 12:
        phone = f"+{phone_raw}"
    # Otherwise, use as is (assuming the validator will catch errors)
    else:
        phone = phone_raw
    # ------------------------------

    full_name = request.POST.get('full_name')
    password = request.POST.get('password')
    telegram_handle = request.POST.get('telegram_handle', '')

    role_map = {'student': 'VISIONARY', 'expert': 'EXPERT', 'founder': 'FOUNDER'}
    db_role = role_map.get(role_raw)

    # Use 'phone' (the formatted version) for validation and creation
    if not all([phone, full_name, password, db_role]):
        return HttpResponse('<div class="text-red-600">Missing fields</div>', status=400)

    try:
        with transaction.atomic():
            # Check uniqueness against the formatted number
            if CustomUser.objects.filter(phone_number=phone).exists():
                return HttpResponse('<div class="text-amber-600">Number already exists</div>', status=400)

            new_id = generate_corelink_id(db_role)
            user = CustomUser.objects.create_user(
                phone_number=phone,
                password=password,
                role=db_role,
                full_name=full_name,
                corelink_id=new_id,
                telegram_handle=telegram_handle
            )

            # Initialize Profile
            if db_role == 'EXPERT':
                form = ExpertApplicationForm(request.POST)
            elif db_role == 'VISIONARY':
                form = VisionaryApplicationForm(request.POST)
            else:
                form = FounderApplicationForm(request.POST)

            if form.is_valid():
                profile = form.save(commit=False)
                profile.user = user
                profile.save()

                # Auto-Headline for Expert
                if db_role == 'EXPERT':
                    ExpertHeadline.objects.create(
                        profile=profile,
                        title=request.POST.get('headline', 'Expert'),
                        is_primary=True
                    )

                return HttpResponse(f"""
                    <div class='text-center p-6 bg-white rounded-3xl border border-emerald-100'>
                        <h2 class='text-2xl font-black text-slate-900'>Success!</h2>
                        <p class='text-slate-500 mt-2'>Public ID: <span class='font-mono font-bold text-emerald-600'>{new_id}</span></p>
                        <p class='text-xs text-gray-400 mt-1'>Registered as: {phone}</p>
                        <p class='text-sm text-gray-500 mt-4'>Registration successful. Your account is pending verification.</p>
                        <div class='mt-6'>
                            <a href='/login/' class='px-8 py-3 bg-slate-900 text-white font-bold rounded-xl'>Login Now</a>
                        </div>
                    </div>
                """)
            else:
                return HttpResponse(f"<div class='text-red-600'>{form.errors.as_text()}</div>", status=400)

    except Exception as e:
        return HttpResponse(f"Error: {str(e)}", status=500)


@login_required
def dashboard_view(request):
    """Main Dashboard Router."""
    user = request.user
    role = user.role

    if role == 'EXPERT':
        p, _ = ExpertProfile.objects.get_or_create(user=user)
        return render(request, 'dashboard/expert_main.html', {
            'profile': p,
            'headlines': p.headlines.all().order_by('-is_primary'),
            'skills': p.skills.all(),
            'experiences': p.experiences.all().order_by('-start_date'),
            'projects': p.projects.all().order_by('order'),
            'credentials': p.credentials.all().order_by('-year'),
            'thoughts': p.thoughts.all().order_by('-created_at'),
            'preferences': p.job_preferences.all()
        })
    elif role == 'VISIONARY':
        p, _ = VisionaryProfile.objects.get_or_create(user=user)
        return render(request, 'dashboard/visionary_main.html', {
            'profile': p,
            'targets': p.learning_targets.all(),
            'logs': p.growth_logs.all().order_by('-date'),
            'blocks': p.vision_blocks.all().order_by('order')
        })
    elif role == 'FOUNDER':
        p, _ = FounderProfile.objects.get_or_create(user=user)
        return render(request, 'dashboard/founder_main.html', {
            'profile': p,
            'services': p.services.all().order_by('order'),
            'milestones': p.milestones.all().order_by('-year')
        })

    return redirect('/admin/')


# ==========================================
# 5. UNIFIED DATA MANAGEMENT (The Magic)
# ==========================================

@login_required
@login_required
def get_dashboard_form(request, model_name, item_id=None):
    """
    Renders the Modal Form.
    Includes the 'hx_target' logic to ensure the UI updates the correct box
    for Experts, Visionaries, and Founders without refreshing the page.
    """
    # 1. Validation
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid Request: Model not found in configuration.", status=400)

    config = ENTITY_CONFIG[model_name]

    # 2. Fetch specific IDs for Gallery logic (Project or Service images)
    project_id = request.GET.get('project_id')
    service_id = request.GET.get('service_id')

    # 3. Fetch Instance (if Editing)
    instance = None
    if item_id:
        # Note: We use the base model config to find the object
        instance = get_object_or_404(config['model'], id=item_id)

    # 4. Initialize Form
    FormClass = config['form']
    form = FormClass(instance=instance)

    # 5. THE TARGET MAP (The Brain of the Operation)
    # Maps the URL 'model_name' to the HTML 'id' in the dashboard templates.
    target_map = {
        # --- EXPERT DASHBOARD ---
        'skill': '#skill-list',  # Updates Tech Stack
        'project': '#project-list',  # Updates Portfolio
        'project_image': '#project-list',  # Updates Portfolio (after image add)
        'exp': '#experience-list',  # Updates Experience
        'cred': '#credential-list',  # Updates Education
        'thought': '#thought-list',  # Updates Insights
        'pref': '#preference-list',  # Updates Job Targets

        # --- VISIONARY DASHBOARD ---
        'target': '#target-list',  # Updates Learning Targets
        'log': '#log-list',  # Updates Growth Journal
        'block': '#vision-blocks',  # Updates The Master Plan (Manifesto)

        # --- FOUNDER DASHBOARD ---
        'service': '#service-list',  # Updates Services
        'service_image': '#service-list',  # Updates Services (after image add)
        'milestone': '#milestone-list',  # Updates Timeline

        # --- SHARED (All Roles) ---
        'social': '#social-contact-list',  # Updates Identity Card Links
        'contact': '#social-contact-list' , # Updates Identity Card Contacts
        'team_req': '#workspace-list',
        'support_req': '#workspace-list',
        'claim': '#claim-list',
    }

    # Determine the target ID (fallback to #modal-content if undefined to prevent crash)
    hx_target = target_map.get(model_name, '#modal-content')

    # 6. Render Context
    context = {
        'form': form,
        'title': f"{'Edit' if instance else 'Add'} {config['model']._meta.verbose_name}",
        'target_url': model_name,
        'item_id': item_id,
        'project_id': project_id,  # For Project Gallery
        'service_id': service_id,  # For Service Gallery
        'hx_target': hx_target  # PASSING THE TARGET ID
    }
    return render(request, 'dashboard/partials/modal_form_base.html', context)


@login_required
@require_POST
def manage_entity_data(request, model_name, item_id=None):
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Configuration Error", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    # --- 1. SPECIAL HANDLING: IMAGES (PROJECTS/SERVICES) ---
    if model_name == 'project_image':
        project_id = request.GET.get('project_id') or request.POST.get('project_id')
        project = get_object_or_404(ExpertProject, id=project_id, profile=profile)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            img.project = project
            img.save()
            return render(request, config['template'], {'projects': profile.projects.all().order_by('order')})
        return HttpResponse(f"Error: {form.errors}", status=400)

    elif model_name == 'service_image':
        service_id = request.GET.get('service_id') or request.POST.get('service_id')
        service = get_object_or_404(CompanyService, id=service_id, founder=profile)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            img.service = service
            img.save()
            return render(request, config['template'], {'services': profile.services.all().order_by('order')})
        return HttpResponse(f"Error: {form.errors}", status=400)

    # --- SETUP FOR STANDARD & WORKSPACE LOGIC ---
    owner_obj = get_entity_owner(config, user, profile)
    instance = None
    if item_id:
        filter_kwargs = {'id': item_id}
        # Workspace models use 'user' or 'initiator' instead of profile-based owner
        if model_name == 'team_req':
            filter_kwargs['initiator'] = user
        elif model_name == 'support_req':
            filter_kwargs['user'] = user
        else:
            filter_kwargs[config['owner']] = owner_obj

        instance = get_object_or_404(config['model'], **filter_kwargs)

    # --- 2. WORKSPACE HANDLING ---
    if model_name == 'team_req':
        form = config['form'](request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.initiator = user
            obj.save()
            requests = list(user.team_requests.all()) + list(user.support_requests.all())
            return render(request, config['template'], {'requests': requests})
        return HttpResponse(f"Error: {form.errors}", status=400)

    if model_name == 'support_req':
        form = config['form'](request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = user
            obj.agreement_at = django.utils.timezone.now()
            obj.save()
            requests = list(user.team_requests.all()) + list(user.support_requests.all())
            return render(request, config['template'], {'requests': requests})
        return HttpResponse(f"Error: {form.errors}", status=400)

    # --- 3. STANDARD LOGIC (SKILLS, PROJECTS, ETC.) ---
    form = config['form'](request.POST, request.FILES, instance=instance)

    if form.is_valid():
        obj = form.save(commit=False)
        setattr(obj, config['owner'], owner_obj)
        obj.save()

        # Fetch Fresh List
        related_mgr = getattr(owner_obj, config['related_name'])
        queryset = related_mgr.all()
        if 'order_by' in config:
            queryset = queryset.order_by(config['order_by'])

        context = {}
        if config.get('is_user_ctx'):
            context['user'] = user
        else:
            context[config['ctx_name']] = queryset

        return render(request, config['template'], context)

    return HttpResponse(f"<div class='text-red-600 font-bold'>Error: {form.errors.as_text()}</div>", status=400)
@login_required
@require_POST
def delete_entity_item(request, model_name, item_id):
    """
    Universal Deletion Handler.
    """
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)
    owner_obj = get_entity_owner(config, user, profile)

    # Secure Deletion
    filter_kwargs = {'id': item_id}
    filter_kwargs[config['owner']] = owner_obj

    item = get_object_or_404(config['model'], **filter_kwargs)
    item.delete()

    return HttpResponse("")  # HTMX will simply remove the element from DOM


# ==========================================
# 6. SPECIFIC PROFILE UPDATES (Bio, Avatar)
# ==========================================

@login_required
@require_POST

def update_avatar(request):
    """
    Sovereign Identity Protocol: Handles 512x512 cropped blobs.
    Dynamically renders the role-specific Identity Card for instant sync.
    """
    if request.FILES.get('avatar'):
        user = request.user
        user.avatar = request.FILES['avatar']
        user.save()  # Triggers the CustomUser save() logic (WebP & resizing)

        # Retrieve active profile context
        profile = get_active_profile(user)

        context = {
            'user': user,
            'profile': profile,
            # Fetch headlines ONLY if the user is an expert
            'headlines': profile.headlines.all() if hasattr(profile, 'headlines') else None
        }

        # Render the FULL partial so the sidebar updates perfectly
        return render(request, 'dashboard/partials/identity/identity_card.html', context)

    return HttpResponse("Protocol Failure", status=400)

@login_required
def update_bio(request):
    """
    Handles Bio/Narrative Updates.
    Supports ?mode=edit (GET) and Save (POST).
    Dynamic based on User Role.
    """
    user = request.user
    profile = get_active_profile(user)

    # Determine which form to use
    if user.role == 'EXPERT':
        FormClass = ExpertApplicationForm
        template = 'dashboard/partials/expert/bio_section.html'
    elif user.role == 'VISIONARY':
        FormClass = VisionaryApplicationForm
        template = 'dashboard/partials/visionary/bio_section.html'
    else:
        FormClass = FounderApplicationForm
        template = 'dashboard/partials/founder/bio_section.html'

    # 1. Edit Mode (Return Form)
    if request.method == 'GET' and request.GET.get('mode') == 'edit':
        form = FormClass(instance=profile)
        return render(request, template, {'profile': profile, 'form': form, 'edit_mode': True})

    # 2. Save Mode (Return View)
    if request.method == 'POST':
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return render(request, template, {'profile': profile, 'edit_mode': False})

    return render(request, template, {'profile': profile, 'edit_mode': False})


# ==========================================
# PUBLIC PROFILE CONTROLLER (The Universal Engine)
# ==========================================

def public_profile_view(request, identifier):
    """
    Handles: /p/EXP-26-001/ OR /p/Tigist-Mengistu/
    """
    target_user = None

    # 1. Smart Lookup
    try:
        target_user = CustomUser.objects.get(corelink_id=identifier)
    except CustomUser.DoesNotExist:
        clean_name = identifier.replace('-', ' ')
        target_user = CustomUser.objects.filter(full_name__iexact=clean_name).first()

    if not target_user:
        return HttpResponse(
            '<div style="height:100vh; display:flex; align-items:center; justify-content:center; color:#666;">404 | Profile Not Found</div>',
            status=404)

    # --- 2. ROLE DISPATCHER ---

    # === A. EXPERT PROFILE ===
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile

        # --- SMART VISIBILITY LOGIC (The Fix) ---
        if request.user == target_user:
            # 1. OWNER: Sees Everything (Public, Family, Private)
            thoughts_list = profile.thoughts.all().order_by('-created_at')
        elif request.user.is_authenticated:
            # 2. MEMBER: Sees Public + Family
            thoughts_list = profile.thoughts.filter(visibility__in=['PUBLIC', 'FAMILY']).order_by('-created_at')
        else:
            # 3. STRANGER: Sees ONLY Public
            thoughts_list = profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at')
        # ----------------------------------------

        context = {
            'profile': profile,
            'user': target_user,
            'headlines': profile.headlines.all().order_by('-is_primary'),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': thoughts_list,  # <--- Now uses the filtered list
            'preferences': profile.job_preferences.filter(is_active=True),
        }
        return render(request, 'profiles/public_expert.html', context)

    # === B. VISIONARY PROFILE ===
    elif hasattr(target_user, 'visionary_profile'):
        profile = target_user.visionary_profile
        context = {
            'profile': profile,
            'user': target_user,
            'targets': profile.learning_targets.all(),
            'logs': profile.growth_logs.all().order_by('-date'),
            'blocks': profile.vision_blocks.all().order_by('order'),
        }
        return render(request, 'profiles/public_visionary.html', context)

    # === C. FOUNDER PROFILE ===
    elif hasattr(target_user, 'founder_profile'):
        profile = target_user.founder_profile
        context = {
            'profile': profile,
            'user': target_user,
            'services': profile.services.filter(is_active=True).order_by('order'),
            'milestones': profile.milestones.all().order_by('-year'),
        }
        return render(request, 'profiles/public_founder.html', context)

    return HttpResponse("Profile Inactive", status=404)