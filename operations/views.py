from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model

# Import Models
from profiles.models import ExpertProfile, VisionaryProfile, FounderProfile

User = get_user_model()


# --- PART 1: THE INSPECTOR VIEW ---

@staff_member_required
def inspect_user(request, user_id):
    """
    Renders the FRONTEND dashboard templates, but populated with
    the TARGET USER'S data, wrapping it in the Inspector Context.
    """
    target_user = get_object_or_404(User, pk=user_id)

    context = {
        'target_user': target_user,
        'is_inspector': True,  # Triggers the God Bar in base.html
    }

    if target_user.role == 'EXPERT':
        profile = get_object_or_404(ExpertProfile, user=target_user)
        # Populate context exactly like profiles.views.dashboard_view
        context.update({
            'profile': profile,
            'headlines': profile.headlines.all(),
            'skills': profile.skills.all(),
            'experiences': profile.experiences.all().order_by('-start_date'),
            'projects': profile.projects.all(),
            'credentials': profile.credentials.all(),
            'thoughts': profile.thoughts.all().order_by('-created_at'),
            'preferences': profile.job_preferences.all()
        })
        return render(request, 'dashboard/expert_main.html', context)

    elif target_user.role == 'VISIONARY':
        profile = get_object_or_404(VisionaryProfile, user=target_user)
        context.update({
            'profile': profile,
            'targets': profile.learning_targets.all(),
            'logs': profile.growth_logs.all().order_by('-date'),
            'blocks': profile.vision_blocks.all().order_by('order')
        })
        return render(request, 'dashboard/visionary_main.html', context)

    elif target_user.role == 'FOUNDER':
        profile = get_object_or_404(FounderProfile, user=target_user)
        context.update({
            'profile': profile,
            'services': profile.services.all(),
            'milestones': profile.milestones.all().order_by('-year')
        })
        return render(request, 'dashboard/founder_main.html', context)

    return HttpResponse("Unknown Role", status=400)


# --- PART 2: THE POOL BROWSER ---

from django.shortcuts import render, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model




@staff_member_required
def ops_pool_browser(request, role_type):
    """
    Dynamic Browser: Handles Experts, Visionaries, and Founders
    based on the button clicked in Admin.
    """
    # 1. Map URL string to Database Value
    role_map = {
        'expert': 'EXPERT',
        'visionary': 'VISIONARY',
        'founder': 'FOUNDER'
    }

    # 2. Get the DB value (Default to EXPERT if error)
    db_role = role_map.get(role_type.lower(), 'EXPERT')

    # 3. Fetch Users
    users = User.objects.filter(role=db_role).select_related(
        'expert_profile', 'visionary_profile', 'founder_profile'
    )

    # 4. Context for Template
    context = {
        'users': users,
        'role_title': role_type.capitalize(),  # e.g. "Expert"
        'total_count': users.count()
    }

    return render(request, 'ops/pool_browser.html', context)


# ... keep your inspect_user, toggle_verify, and toggle_active views below ...

# --- PART 3: HTMX ACTIONS (GOD BAR) ---

@staff_member_required
@require_POST
def toggle_verify(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    user.is_verified = not user.is_verified
    user.save()

    # Return the button HTML with updated state
    status_color = "bg-emerald-500/20 text-emerald-400 border-emerald-500/50" if user.is_verified else "bg-slate-800 text-slate-400 border-slate-700"
    label = "Verified" if user.is_verified else "Unverified"

    return HttpResponse(f"""
        <button hx-post="/ops/toggle-verify/{user.id}/" hx-swap="outerHTML"
                class="flex items-center gap-2 px-4 py-2 rounded-xl font-bold transition-all {status_color} border">
            <i data-lucide="badge-check" class="h-4 w-4"></i> {label}
        </button>
    """)


@staff_member_required
@require_POST
def toggle_active(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    user.is_active = not user.is_active
    user.save()

    status_color = "bg-blue-500/20 text-blue-400 border-blue-500/50" if user.is_active else "bg-red-500/20 text-red-400 border-red-500/50"
    label = "Active" if user.is_active else "Banned"

    return HttpResponse(f"""
        <button hx-post="/ops/toggle-active/{user.id}/" hx-swap="outerHTML"
                class="flex items-center gap-2 px-4 py-2 rounded-xl font-bold transition-all {status_color} border">
            <i data-lucide="power" class="h-4 w-4"></i> {label}
        </button>
    """)


# operations/views.py

from django.shortcuts import render, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.http import HttpResponse
from django.contrib.auth import get_user_model
from profiles.models import ExpertSkill, ExpertCredential

User = get_user_model()


# --- 1. UNIVERSAL RATING SYSTEM ---
@staff_member_required
@require_POST
@staff_member_required
@require_POST
def update_rating(request, user_id, rating_value):
    target_user = get_object_or_404(User, pk=user_id)

    # Identify the correct profile
    if target_user.role == 'EXPERT':
        profile = target_user.expert_profile
    elif target_user.role == 'VISIONARY':
        profile = target_user.visionary_profile
    else:
        # Founders or others (Fallback)
        return render(request, 'ops/partials/rating_stars.html', {
            'target_user': target_user,
            'current_rating': 0, 'is_inspector': True
        })

    # --- TOGGLE LOGIC ---
    # Get the field name dynamically based on role
    field_name = 'admin_rating' if target_user.role == 'EXPERT' else 'star_tier'
    current_val = getattr(profile, field_name)

    # If Admin clicks the SAME rating that already exists, RESET to 0 (Revoke)
    # Otherwise, set to the new value.
    if current_val == rating_value:
        new_rating = 0
    else:
        new_rating = rating_value

    # Save
    setattr(profile, field_name, new_rating)
    profile.save()

    return render(request, 'ops/partials/rating_stars.html', {
        'target_user': target_user,
        'current_rating': new_rating,
        'is_inspector': True
    })
    #--- 2. APPROVAL SYSTEM (SKILLS & CREDENTIALS) ---
@staff_member_required
@require_POST
# operations/views.py

def toggle_cluster_item_status(request, model_type, item_id):
    """
    Toggles between VERIFIED and PENDING status.
    Acts as both 'Approve' and 'Disapprove'.
    """
    context = {'is_inspector': True}  # Ensure buttons stay visible after swap

    if model_type == 'skill':
        item = get_object_or_404(ExpertSkill, id=item_id)
        # Toggle Logic
        if item.admin_status == 'VERIFIED':
            item.admin_status = 'PENDING'
        else:
            item.admin_status = 'VERIFIED'
        item.save()

        context['skills'] = item.profile.skills.all()
        return render(request, 'dashboard/partials/expert/skills_list.html', context)

    elif model_type == 'cred':
        item = get_object_or_404(ExpertCredential, id=item_id)
        # Toggle Logic
        if item.admin_status == 'VERIFIED':
            item.admin_status = 'PENDING'
        else:
            item.admin_status = 'VERIFIED'
        item.save()

        context['credentials'] = item.profile.credentials.all()
        return render(request, 'dashboard/partials/expert/credential_list.html', context)

    return HttpResponse("Invalid Type", status=400)