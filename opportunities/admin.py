from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.db.models import Count

# --- UNFOLD IMPORTS ---
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display, action

from .models import Skill, JobPost, JobApplication


# ==========================================
# 1. CUSTOM FORMS (To fix required fields)
# ==========================================
class JobPostAdminForm(forms.ModelForm):
    class Meta:
        model = JobPost
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make these optional in the Admin form so you don't get red errors
        # when creating an Official Admin Post
        if 'posted_by' in self.fields:
            self.fields['posted_by'].required = False
        if 'company' in self.fields:
            self.fields['company'].required = False


# ==========================================
# 2. INLINES
# ==========================================
class JobApplicationInline(TabularInline):
    model = JobApplication
    extra = 0
    # Unfold makes TabularInlines look like beautiful data tables
    readonly_fields = ('applicant', 'match_score_display', 'status_badge', 'created_at')
    fields = ('applicant', 'status_badge', 'match_score_display', 'cover_note', 'created_at')
    can_delete = False
    show_change_link = True

    @display(
        description=_("Status"),
        label={
            "LINKED": "info",
            "VIEWED": "neutral",
            "SHORTLISTED": "warning",
            "REJECTED": "danger",
            "HIRED": "success",
        },
    )
    def status_badge(self, obj):
        return obj.status

    @display(description=_("Match"))
    def match_score_display(self, obj):
        color = "text-green-600" if obj.match_score > 80 else "text-orange-500" if obj.match_score > 50 else "text-red-600"
        return format_html('<span class="font-bold {}">{}%</span>', color, round(obj.match_score, 1))


# ==========================================
# 3. MODEL ADMINS
# ==========================================
@admin.register(Skill)
class SkillAdmin(ModelAdmin):  # Inherit from Unfold's ModelAdmin
    list_display = ('name', 'usage_count', 'id')
    search_fields = ('name',)
    ordering = ('name',)

    @display(description="Opportunities Linked")
    def usage_count(self, obj):
        return getattr(obj, 'opportunity_count', 0)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(opportunity_count=Count('opportunities'))


@admin.register(JobPost)
class JobPostAdmin(ModelAdmin):  # Inherit from Unfold's ModelAdmin
    form = JobPostAdminForm
    inlines = [JobApplicationInline]

    list_display = (
        'title',
        'company_or_user',
        'status_badge',
        'job_type_badge',
        'is_remote',
        'applications_count',
        'created_at'
    )
    list_filter = (
        'status',
        'job_type',
        'is_remote',
        'is_official_admin_post',
    )
    search_fields = (
        'title',
        'description',
        'location',
    )

    # Using raw_id_fields opens a nice Unfold modal for selection
    raw_id_fields = ('posted_by', 'company')
    filter_horizontal = ('required_skills',)

    # --- UNFOLD FIELDSETS (Side-by-Side Layout) ---
    # Putting fields in tuples like ('posted_by', 'company') puts them next
    # to each other, making the form look MUCH cleaner and less messy!
    fieldsets = (
        (_('Attribution & Ownership'), {
            'fields': (
                ('posted_by', 'company'),
                'is_official_admin_post'
            ),
            'description': "Leave 'Posted by' and 'Company' blank for Official Platform Posts."
        }),
        (_('Visuals & Content'), {
            'fields': (
                'title',
                'cover_image',
                'description'
            ),
        }),
        (_('Opportunity Metadata'), {
            'fields': (
                ('job_type', 'status'),
                ('is_remote', 'location'),
                'compensation_text'
            ),
        }),
        (_('AI & Matching Matrix'), {
            'fields': ('required_skills',),
            'classes': ('tab',),  # Works beautifully with Unfold if tabs are enabled
        }),
        (_('System Analytics (Read-Only)'), {
            'fields': (
                ('views_count', 'applications_count'),
                ('created_at', 'updated_at')
            ),
            'classes': ('collapse',),
        }),
    )

    readonly_fields = ('id', 'views_count', 'applications_count', 'created_at', 'updated_at')
    actions = ['approve_jobs', 'reject_jobs', 'close_jobs']

    # --- AUTO ASSIGN ADMIN ---
    def save_model(self, request, obj, form, change):
        if getattr(obj, 'posted_by_id', None) is None:
            obj.posted_by = request.user
        super().save_model(request, obj, form, change)

    # --- UNFOLD NATIVE UI DECORATORS ---

    @display(description="Author / Attribution")
    def company_or_user(self, obj):
        if obj.is_official_admin_post:
            # Using Tailwind classes native to Unfold
            return format_html('<span class="text-purple-600 font-bold">★ Core Admin</span>')
        elif obj.company:
            return format_html('<span class="text-blue-600 font-semibold">🏢 {}</span>', obj.company.name)
        return format_html('<span class="text-gray-500">👤 {}</span>', obj.posted_by)

    # Unfold Native Badge!
    @display(
        description=_("Status"),
        label={
            "DRAFT": "neutral",
            "PENDING": "warning",
            "ACTIVE": "success",
            "REJECTED": "danger",
            "CLOSED": "neutral",
        },
    )
    def status_badge(self, obj):
        return obj.status

    @display(description=_("Job Type"), label=True)
    def job_type_badge(self, obj):
        return obj.job_type

    # --- ACTIONS ---
    @action(description="🟢 Approve selected posts (Set Active)")
    def approve_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.ACTIVE)

    @action(description="🔴 Reject selected posts")
    def reject_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.REJECTED)

    @action(description="🔒 Close selected posts")
    def close_jobs(self, request, queryset):
        queryset.update(status=JobPost.Status.CLOSED)


@admin.register(JobApplication)
class JobApplicationAdmin(ModelAdmin):  # Inherit from Unfold's ModelAdmin
    list_display = ('applicant', 'job', 'status_badge', 'match_score_display', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('applicant__email', 'job__title', 'cover_note')

    raw_id_fields = ('job', 'applicant')

    readonly_fields = ('id', 'created_at', 'updated_at')

    fieldsets = (
        (_('The Link'), {
            'fields': (('job', 'applicant'), 'status')
        }),
        (_('Applicant Context'), {
            'fields': ('cover_note', 'match_score')
        }),
        (_('System'), {
            'fields': (('created_at', 'updated_at'),),
            'classes': ('collapse',),
        }),
    )

    @display(description=_("Match"))
    def match_score_display(self, obj):
        # Tailwind classes for Unfold
        color = "text-green-600" if obj.match_score > 80 else "text-orange-500" if obj.match_score > 50 else "text-red-600"
        return format_html('<span class="font-bold {}">{}%</span>', color, round(obj.match_score, 1))

    @display(
        description=_("Status"),
        label={
            "LINKED": "info",
            "VIEWED": "neutral",
            "SHORTLISTED": "warning",
            "REJECTED": "danger",
            "HIRED": "success",
        },
    )
    def status_badge(self, obj):
        return obj.status