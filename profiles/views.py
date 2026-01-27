import logging
import django.utils.timezone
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

# --- WORKSPACE DOMAIN ---
from workspace.models import TeamFormationRequest, SupportRequest
from workspace.forms import TeamFormationForm, SupportRequestForm

# --- OPERATIONS DOMAIN ---
from operations.models import AchievementClaim
from operations.forms import AchievementClaimForm

# ==========================================
# 2. ENTITY CONFIGURATION
# ==========================================
ENTITY_CONFIG = {
    # --- OPERATIONS ---
    'claim': {'model': AchievementClaim, 'form': AchievementClaimForm, 'owner': 'user',
              'related_name': 'achievementclaim_set', 'template': 'dashboard/partials/operations/claim_list.html',
              'ctx_name': 'claims', 'is_user_ctx': False},

    # --- WORKSPACE ---
    'team_req': {'model': TeamFormationRequest, 'form': TeamFormationForm, 'owner': 'initiator',
                 'template': 'dashboard/partials/workspace/request_list.html', 'is_user_ctx': False},
    'support_req': {'model': SupportRequest, 'form': SupportRequestForm, 'owner': 'user',
                    'template': 'dashboard/partials/workspace/request_list.html', 'is_user_ctx': False},

    # --- IDENTITY ---
    'social': {'model': UniversalSocialLink, 'form': UniversalSocialLinkForm, 'owner': 'user',
               'related_name': 'social_links', 'template': 'dashboard/partials/identity/social_contact_list.html',
               'ctx_name': 'social_links', 'is_user_ctx': False},
    'contact': {'model': UniversalContactMethod, 'form': UniversalContactMethodForm, 'owner': 'user',
                'related_name': 'contact_methods', 'template': 'dashboard/partials/identity/social_contact_list.html',
                'ctx_name': 'contact_methods', 'is_user_ctx': False},

    # --- EXPERT ---
    'headline': {'model': ExpertHeadline, 'form': ExpertHeadlineForm, 'owner': 'profile', 'related_name': 'headlines',
                 'template': 'dashboard/partials/identity/identity_card.html', 'ctx_name': 'headlines'},
    'skill': {'model': ExpertSkill, 'form': ExpertSkillForm, 'owner': 'profile', 'related_name': 'skills',
              'template': 'dashboard/partials/expert/skills_list.html', 'ctx_name': 'skills'},
    'project': {'model': ExpertProject, 'form': ProjectForm, 'owner': 'profile', 'related_name': 'projects',
                'template': 'dashboard/partials/expert/project_list.html', 'ctx_name': 'projects', 'order_by': 'order'},
    'project_image': {'model': ProjectGalleryImage, 'form': ProjectGalleryImageForm, 'owner': 'project__profile',
                      'related_name': None, 'template': 'dashboard/partials/expert/project_list.html'},
    'exp': {'model': ExpertExperience, 'form': ExperienceForm, 'owner': 'profile', 'related_name': 'experiences',
            'template': 'dashboard/partials/expert/experience_list.html', 'ctx_name': 'experiences',
            'order_by': '-start_date'},
    'cred': {'model': ExpertCredential, 'form': ExpertCredentialForm, 'owner': 'profile', 'related_name': 'credentials',
             'template': 'dashboard/partials/expert/credential_list.html', 'ctx_name': 'credentials'},
    'thought': {'model': ExpertThought, 'form': ExpertThoughtForm, 'owner': 'profile', 'related_name': 'thoughts',
                'template': 'dashboard/partials/expert/thought_list.html', 'ctx_name': 'thoughts',
                'order_by': '-created_at'},
    'pref': {'model': JobPreference, 'form': JobPreferenceForm, 'owner': 'expert', 'related_name': 'job_preferences',
             'template': 'dashboard/partials/expert/preference_list.html', 'ctx_name': 'preferences'},

    # --- VISIONARY ---
    'target': {'model': LearningTarget, 'form': LearningTargetForm, 'owner': 'profile',
               'related_name': 'learning_targets', 'template': 'dashboard/partials/visionary/target_list.html',
               'ctx_name': 'targets'},
    'log': {'model': GrowthLog, 'form': GrowthLogForm, 'owner': 'profile', 'related_name': 'growth_logs',
            'template': 'dashboard/partials/visionary/log_list.html', 'ctx_name': 'logs', 'order_by': '-date'},
    'block': {'model': VisionBlock, 'form': VisionBlockForm, 'owner': 'profile', 'related_name': 'vision_blocks',
              'template': 'dashboard/partials/visionary/vision_blocks.html', 'ctx_name': 'blocks', 'order_by': 'order'},

    # --- FOUNDER ---
    'service': {'model': CompanyService, 'form': CompanyServiceForm, 'owner': 'founder', 'related_name': 'services',
                'template': 'dashboard/partials/founder/service_list.html', 'ctx_name': 'services'},
    'service_image': {'model': ServiceGalleryImage, 'form': ServiceGalleryImageForm, 'owner': 'service__founder',
                      'related_name': None, 'template': 'dashboard/partials/founder/service_list.html'},
    'milestone': {'model': CompanyMilestone, 'form': CompanyMilestoneForm, 'owner': 'profile',
                  'related_name': 'milestones', 'template': 'dashboard/partials/founder/milestone_list.html',
                  'ctx_name': 'milestones', 'order_by': '-year'},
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
    phone_raw = request.POST.get('phone_number', '').strip()

    if phone_raw.startswith('9') and len(phone_raw) == 9:
        phone = f"+251{phone_raw}"
    elif phone_raw.startswith('251') and len(phone_raw) == 12:
        phone = f"+{phone_raw}"
    else:
        phone = phone_raw

    full_name = request.POST.get('full_name')
    password = request.POST.get('password')
    telegram_handle = request.POST.get('telegram_handle', '')

    role_map = {'student': 'VISIONARY', 'expert': 'EXPERT', 'founder': 'FOUNDER'}
    db_role = role_map.get(role_raw)

    if not all([phone, full_name, password, db_role]):
        return HttpResponse('<div class="text-red-600">Missing fields</div>', status=400)

    try:
        with transaction.atomic():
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
    """
    Main Dashboard Router.
    CRITICAL FIX: Pre-calculates avatar_url and cover_image_url to prevent recursion in templates.
    """
    # 1. Force Clean User Fetch
    try:
        user = CustomUser.objects.get(pk=request.user.pk)
    except CustomUser.DoesNotExist:
        return redirect('logout')

    role = user.role

    # 2. CALCULATE AVATAR URL (SAFE)
    try:
        # Use model property if available, otherwise manual check
        if hasattr(user, 'get_avatar_url'):
            avatar_url = user.get_avatar_url
        elif user.avatar and hasattr(user.avatar, 'url'):
            avatar_url = user.avatar.url
        else:
            avatar_url = "/static/img/default-avatar.webp"
    except Exception:
        avatar_url = "/static/img/default-avatar.webp"

    # 3. CALCULATE COVER URL (SAFE) - ADDED
    try:
        # Use model property if available, otherwise manual check
        if hasattr(user, 'get_cover_image_url'):
            cover_image_url = user.get_cover_image_url
        elif user.cover_image and hasattr(user.cover_image, 'url'):
            cover_image_url = user.cover_image.url
        else:
            cover_image_url = "/static/img/default-cover.webp"
    except Exception:
        cover_image_url = "/static/img/default-cover.webp"

    # 4. WORKSPACE REQUESTS
    team_reqs = TeamFormationRequest.objects.filter(initiator=user)
    supp_reqs = SupportRequest.objects.filter(user=user)
    combined_requests = list(team_reqs) + list(supp_reqs)
    combined_requests.sort(key=lambda x: getattr(x, 'created_at', ''), reverse=True)

    # 5. COMMON CONTEXT
    common_context = {
        'user': user,
        'avatar_url': avatar_url,        # <--- PASS THIS STRING TO TEMPLATE
        'cover_image_url': cover_image_url, # <--- ADDED THIS
        'social_links': user.social_links.all(),
        'contact_methods': user.contact_methods.all(),
        'requests': combined_requests,
    }

    # 6. ROLE DISPATCH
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

    return redirect('/admin/')


# ==========================================
# 5. DATA MANAGEMENT & FORMS
# ==========================================

@login_required
@require_POST
def manage_entity_data(request, model_name, item_id=None):
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Configuration Error", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    # --- 1. SPECIAL HANDLING: IMAGES ---
    if model_name in ['project_image', 'service_image']:
        parent_id = request.GET.get('project_id') if model_name == 'project_image' else request.GET.get('service_id')
        parent_model = ExpertProject if model_name == 'project_image' else CompanyService
        parent_field = 'profile' if model_name == 'project_image' else 'founder'

        # Secure fetch ensuring ownership
        kwargs = {'id': parent_id, parent_field: profile}
        parent_obj = get_object_or_404(parent_model, **kwargs)

        form = config['form'](request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            if model_name == 'project_image':
                img.project = parent_obj
            else:
                img.service = parent_obj
            img.save()

            # Return fresh list
            if model_name == 'project_image':
                return render(request, config['template'],
                              {'projects': profile.projects.all().prefetch_related('gallery').order_by('order')})
            else:
                return render(request, config['template'],
                              {'services': profile.services.all().prefetch_related('gallery').order_by('order')})
        return HttpResponse("Form Error", status=400)

    # --- SETUP FOR STANDARD & WORKSPACE LOGIC ---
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

    # --- 2. WORKSPACE HANDLING ---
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

    # --- 3. STANDARD LOGIC ---
    form = config['form'](request.POST, request.FILES, instance=instance)

    if form.is_valid():
        obj = form.save(commit=False)
        if model_name == 'claim':
            obj.user = user
        else:
            setattr(obj, config['owner'], owner_obj)
        obj.save()

        # Fetch Fresh List
        context = {}
        if config['template'] == 'dashboard/partials/identity/social_contact_list.html':
            context['social_links'] = user.social_links.all()
            context['contact_methods'] = user.contact_methods.all()
        else:
            related_mgr = getattr(owner_obj, config['related_name'])
            queryset = related_mgr.all()
            if 'order_by' in config:
                queryset = queryset.order_by(config['order_by'])

            if config.get('is_user_ctx'):
                context['user'] = user
            else:
                context[config['ctx_name']] = queryset

        return render(request, config['template'], context)

    return HttpResponse(f"<div class='text-red-600 font-bold'>Error: {form.errors.as_text()}</div>", status=400)


@login_required
def get_dashboard_form(request, model_name, item_id=None):
    """
    Renders the Modal Form with the correct HTMX Target ID.
    """
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid Request", status=400)

    config = ENTITY_CONFIG[model_name]

    instance = None
    if item_id:
        instance = get_object_or_404(config['model'], id=item_id)

    FormClass = config['form']
    form = FormClass(instance=instance)

    # THE CRITICAL MAP (Matches HTML IDs)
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
        'service': '#service-list',
        'service_image': '#service-list',
        'milestone': '#milestone-list',
        'social': '#social-contact-list',
        'contact': '#social-contact-list',
        'team_req': '#workspace-list',
        'support_req': '#workspace-list',
        'claim': '#claim-list'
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
    """Universal Deletion Handler."""
    if model_name not in ENTITY_CONFIG:
        return HttpResponse("Invalid", status=400)

    config = ENTITY_CONFIG[model_name]
    user = request.user
    profile = get_active_profile(user)

    filter_kwargs = {'id': item_id}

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




@login_required
@require_POST
@login_required
@require_POST
def update_avatar(request):
    user = request.user
    if request.method == 'POST' and request.FILES.get('avatar'):
        # 1. Update the avatar
        user.avatar = request.FILES['avatar']
        user.save()

        # 2. Re-fetch profile to ensure data is fresh
        profile = get_active_profile(user)

        # 3. Get the absolute latest URLs (using crash-proof logic)
        avatar_url = user.get_avatar_url if hasattr(user, 'get_avatar_url') else (
            "/static/img/default.webp" if not user.avatar else user.avatar.url)

        # Ensure cover url is also passed so it doesn't disappear on re-render
        cover_url = user.get_cover_image_url if hasattr(user, 'get_cover_image_url') else (
            "/static/img/default-cover.webp")

        context = {
            'user': user,
            'profile': profile,
            'avatar_url': avatar_url,
            'cover_image_url': cover_url,  # Added to context
        }
        # Return the template fragment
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
        FormClass = ExpertApplicationForm
        template = 'dashboard/partials/expert/bio_section.html'
    elif user.role == 'VISIONARY':
        FormClass = VisionaryApplicationForm
        template = 'dashboard/partials/visionary/bio_section.html'
    else:
        FormClass = FounderApplicationForm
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


def public_profile_view(request, identifier):
    # Find user by corelink_id
    target_user = get_object_or_404(CustomUser, corelink_id=identifier)

    # 1. HANDLE EXPERT
    if hasattr(target_user, 'expert_profile'):
        profile = target_user.expert_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Expert',
            'headlines': profile.headlines.all(),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all().order_by('order'),
            'credentials': profile.credentials.all().order_by('-year'),
            'thoughts': profile.thoughts.filter(visibility='PUBLIC').order_by('-created_at'),
        }
        return render(request, 'profiles/public_expert.html', context)

    # 2. HANDLE FOUNDER
    elif hasattr(target_user, 'founder_profile'):
        profile = target_user.founder_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Founder',
            'milestones': profile.milestones.all().order_by('-year'),
            'services': profile.services.all().order_by('order'),
        }
        return render(request, 'profiles/public_founder.html', context)

    # 3. HANDLE VISIONARY (FIXED ATTRIBUTE NAMES)
    elif hasattr(target_user, 'visionary_profile'):
        profile = target_user.visionary_profile
        context = {
            'profile': profile,
            'user': target_user,
            'role_title': 'Visionary',
            # Fixed from .targets to .learning_targets
            'targets': profile.learning_targets.all(),
            # Fixed from .blocks to .vision_blocks
            'blocks': profile.vision_blocks.all().order_by('order'),
            # Fixed from .logs to .growth_logs
            'logs': profile.growth_logs.all().order_by('-date'),
        }
        return render(request, 'profiles/public_visionary.html', context)

    raise Http404("Profile not found")
@login_required
@require_POST
def update_cover(request):
    """
    Handles Cover Image Updates via HTMX.
    """
    user = request.user
    if request.method == 'POST' and request.FILES.get('cover_image'):
        # 1. Update the cover image
        user.cover_image = request.FILES['cover_image']
        user.save()

        # 2. Re-fetch profile
        profile = get_active_profile(user)

        # 3. Get the absolute latest URLs
        avatar_url = user.get_avatar_url if hasattr(user, 'get_avatar_url') else ("/static/img/default.webp")
        cover_url = user.get_cover_image_url if hasattr(user, 'get_cover_image_url') else ("/static/img/default-cover.webp" if not user.cover_image else user.cover_image.url)

        context = {
            'user': user,
            'profile': profile,
            'avatar_url': avatar_url,     # Needed for identity card
            'cover_image_url': cover_url, # The updated value
        }
        # Return the template fragment (Identity Card contains both Avatar and Cover)
        return render(request, 'dashboard/partials/identity/identity_card.html', context)

    return HttpResponse(status=400)