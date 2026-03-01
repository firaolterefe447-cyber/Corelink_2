# opportunities/admin.py

from django.contrib import admin
from django import forms
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.db.models import Count
from django.shortcuts import redirect
from django.contrib import messages

from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display, action

from .models import Skill, JobPost, JobApplication


# ==============================================================================
# 1. THE RAPID DATA ENTRY FORM (COLD START SOLVER)
# ==============================================================================
class RapidJobPostAdminForm(forms.ModelForm):
    """
    Custom form designed to pre-fill data for Admins doing massive copy-paste
    sessions from Telegram and LinkedIn to solve the Cold Start problem.
    """

    class Meta:
        model = JobPost
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Make internal relations optional so they don't block saving
        if 'posted_by' in self.fields: self.fields['posted_by'].required = False
        if 'company' in self.fields: self.fields['company'].required = False

        # IF CREATING A NEW JOB (Not editing an existing one)
        if not self.instance.pk:
            # Assume it's an external job by default to save clicks
            self.initial['is_external'] = True
            self.initial['is_open_ended'] = True
            self.initial['status'] = JobPost.Status.ACTIVE  # Auto-publish!
            self.initial['source_name'] = 'Telegram / LinkedIn'
            self.initial['location'] = 'Addis Ababa'
            self.initial['level'] = JobPost.ExperienceLevel.ANY # Default level


# ==============================================================================
# 2. SKILL TAXONOMY & AI ALIASES
# ==============================================================================
@admin.register(Skill)
class SkillAdmin(ModelAdmin):
    list_display = ('name', 'category', 'usage_count', 'slug')
    list_filter = ('category',)
    search_fields = ('name', 'category', 'ai_aliases')
    ordering = ('name',)

    # Removed slug from readonly_fields so admins can manually tweak URLs if desired
    readonly_fields = ()

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'category')
        }),
        (_('🤖 AI Taxonomy'), {
            'fields': ('ai_aliases',),
            'description': "JSON list of synonyms (e.g. ['ReactJS', 'React.js']) so the AI knows they are the same.",
        }),
    )

    @display(description="Jobs Linked")
    def usage_count(self, obj):
        return getattr(obj, 'opportunity_count', 0)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(opportunity_count=Count('opportunities'))


# ==============================================================================
# 3. APPLICATION INLINE (THE GRAVITY LINK)
# ==============================================================================
class JobApplicationInline(TabularInline):
    model = JobApplication
    extra = 0
    can_delete = False
    show_change_link = True

    # Exposing the AI score and the CoreLink attached project
    readonly_fields = ('applicant', 'match_score_display', 'status_badge', 'created_at')
    fields = ('applicant', 'status', 'status_badge', 'match_score_display', 'cover_note', 'attached_project',
              'created_at')

    # Expands the cover_note input to a readable text box
    formfield_overrides = {
        forms.CharField: {'widget': forms.Textarea(attrs={'rows': 2, 'cols': 40})},
    }

    @display(description=_("Status"),
             label={"LINKED": "info", "VIEWED": "neutral", "SHORTLISTED": "warning", "HIRED": "success",
                    "REJECTED": "danger"})
    def status_badge(self, obj):
        return obj.status

    @display(description=_("🤖 AI Match"))
    def match_score_display(self, obj):
        color = "text-green-600" if obj.match_score > 80 else "text-orange-500" if obj.match_score > 50 else "text-red-600"
        return format_html('<span class="font-bold {}">{}%</span>', color, round(obj.match_score, 1))


# ==============================================================================
# 4. THE MASTER JOB ADMIN (OPTIMIZED FOR SPEED & GOD-MODE)
# ==============================================================================
@admin.register(JobPost)
class JobPostAdmin(ModelAdmin):
    """
    Highly optimized for Rapid-Posting and managing complex internal/external roles.
    Fully un-restricted so Admins can manually edit metrics, timestamps, and slugs.
    """
    form = RapidJobPostAdminForm
    inlines = [JobApplicationInline]

    # 🚀 MAGIC FEATURE: "Save as New" button for ultra-fast data entry
    save_as = True

    list_display = (
        'title',
        'company_or_user',
        'status_badge',
        'job_type_badge',
        'level_badge',  # Added Level Badge
        'is_external',
        'views_count',
        'applications_count',
        'published_at'
    )

    # Allow instant toggling of external/remote status from the list
    list_editable = ('is_external',)

    list_filter = (
        'status', 'source_name', 'is_external', 'job_type', 'level', 'is_remote', 'requires_challenge'
    )
    search_fields = (
        'title', 'description', 'external_company_name', 'location'
    )

    autocomplete_fields = ('posted_by', 'company')
    filter_horizontal = ('required_skills',)

    # --- THE SIMPLIFIED & UNRESTRICTED FIELDSETS ---
    fieldsets = (
        (_('⚡ 1. The Quick Drop (Job Core Info)'), {
            'fields': (
                'status',
                'title',
                'description',
                ('job_type', 'level', 'location', 'is_remote'), # Added 'level' inline
            ),
            'description': "Set the primary job information and text payload here."
        }),
        (_('🏢 2. External / Internal Attribution'), {
            'fields': (
                'is_external',
                ('external_company_name', 'external_url'),
                'external_company_logo',
                ('company', 'posted_by', 'is_official_admin_post'),
                'source_name',
            ),
            'description': "Link external URLs or associate with registered platform Companies/Users."
        }),
        (_('⏳ 3. Timing & URLs'), {
            'fields': (
                ('deadline_date', 'deadline_text', 'is_open_ended'),
                ('published_at', 'slug'),
            ),
            'description': "Control deadlines and exactly when the post went live. URL slug can be manually tweaked here."
        }),
        (_('💰 4. Financials (Optional)'), {
            'fields': (
                'compensation_text',
                ('salary_min', 'salary_max'),
            ),
        }),
        (_('🖼️ 5. Branding & Skills'), {
            'fields': (
                'cover_image',
                'required_skills',
            ),
        }),
        (_('🏆 6. CoreLink Innovation (Challenge Mode)'), {
            'fields': (
                'requires_challenge',
                'challenge_description',
            ),
        }),
        (_('⚙️ 7. System, Metrics & AI (Fully Editable)'), {
            'fields': (
                ('views_count', 'applications_count'),
                'ai_metadata',
            ),
            'description': "⚠️ GOD MODE: You can manually override views and application counts here to simulate platform traction.",
            'classes': ('collapse',),  # Only collapse this highly-technical bottom section
        }),
    )

    # Completely cleared readonly_fields so Admin can edit timestamps, counts, and slugs manually!
    readonly_fields = ()

    actions =['approve_jobs', 'reject_jobs', 'close_jobs', 'mark_as_telegram']
    actions_row = ['make_live_button', 'close_job_button']

    def save_model(self, request, obj, form, change):
        if getattr(obj, 'posted_by_id', None) is None:
            obj.posted_by = request.user

        if not change:  # If NEW
            if not obj.company and not obj.is_external:
                obj.is_official_admin_post = True

            if obj.status == JobPost.Status.ACTIVE and not obj.published_at:
                obj.published_at = timezone.now()

        super().save_model(request, obj, form, change)

    @display(description="Company")
    def company_or_user(self, obj):
        if obj.external_company_name:
            return format_html('<span class="text-amber-600 font-bold">{}</span>', obj.external_company_name)
        elif obj.company:
            return format_html('<span class="text-blue-600 font-bold">🏢 {}</span>', obj.company.name)
        return format_html('<span class="text-purple-600">★ Core Admin</span>')

    @display(description=_("Status"),
             label={"DRAFT": "neutral", "PENDING": "warning", "ACTIVE": "success", "REJECTED": "danger",
                    "CLOSED": "neutral"})
    def status_badge(self, obj):
        return obj.status

    @display(description=_("Job Type"), label=True)
    def job_type_badge(self, obj):
        return obj.job_type

    @display(description=_("Level"), label=True)
    def level_badge(self, obj):
        return obj.level

    # =========================================================================
    # 🚀 1-CLICK ROW ACTION METHODS
    # =========================================================================
    @action(description="🟢 LIVE")
    def make_live_button(self, request, object_id):
        job = self.get_object(request, object_id)
        if job and job.status != JobPost.Status.ACTIVE:
            job.status = JobPost.Status.ACTIVE
            if not job.published_at:
                job.published_at = timezone.now()
            job.save()
            messages.success(request, f"🚀 '{job.title}' is now LIVE on the platform!")
        return redirect(request.META.get('HTTP_REFERER', 'admin:opportunities_jobpost_changelist'))

    @action(description="🔒 CLOSE")
    def close_job_button(self, request, object_id):
        job = self.get_object(request, object_id)
        if job and job.status != JobPost.Status.CLOSED:
            job.status = JobPost.Status.CLOSED
            job.save()
            messages.warning(request, f"🔒 '{job.title}' has been closed.")
        return redirect(request.META.get('HTTP_REFERER', 'admin:opportunities_jobpost_changelist'))

    # =========================================================================
    # 📦 BULK ACTION METHODS
    # =========================================================================
    @action(description="🟢 Set Selected Live (Active)")
    def approve_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.ACTIVE, published_at=timezone.now())

    @action(description="🔴 Reject Selected")
    def reject_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.REJECTED)

    @action(description="🔒 Close Selected")
    def close_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.CLOSED)

    @action(description="📱 Mark Source as Telegram")
    def mark_as_telegram(self, request, queryset):
        queryset.update(source_name="Telegram")


# ==============================================================================
# 5. GLOBAL APPLICATION ADMIN (THE GRAVITY LINK OVERSIGHT)
# ==============================================================================
@admin.register(JobApplication)
class JobApplicationAdmin(ModelAdmin):
    """
    A master view of every Gravity Link created across the platform.
    """
    list_display = ('applicant', 'job', 'status_badge', 'match_score_display', 'has_project_attached', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('applicant__username', 'applicant__first_name', 'job__title', 'job__external_company_name')
    autocomplete_fields = ('job', 'applicant', 'attached_project')

    # Completely editable, no restrictions!
    readonly_fields = ()

    fieldsets = (
        (_('Applicant & Job'), {
            'fields': (('applicant', 'job'), 'status')
        }),
        (_('The Pitch & Proof'), {
            'fields': ('cover_note', 'attached_project')
        }),
        (_('🤖 AI Insights (Editable)'), {
            'fields': (('match_score', 'ai_analysis'),),
            'description': "AI-generated reasoning for candidate fit. Admins can manually override the score if needed.",
        }),
    )

    @display(description=_("Status"),
             label={"LINKED": "info", "VIEWED": "neutral", "SHORTLISTED": "warning", "HIRED": "success",
                    "REJECTED": "danger"})
    def status_badge(self, obj):
        return obj.status

    @display(description=_("🤖 AI Score"))
    def match_score_display(self, obj):
        color = "text-green-600" if obj.match_score > 80 else "text-orange-500" if obj.match_score > 50 else "text-red-600"
        return format_html('<span class="font-bold {}">{}%</span>', color, round(obj.match_score, 1))

    @display(description=_("Proof of Work"), boolean=True)
    def has_project_attached(self, obj):
        return bool(obj.attached_project)