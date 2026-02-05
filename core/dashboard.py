# core/dashboard.py
from django.utils.translation import gettext_lazy as _
from accounts.models import CustomUser, ApplicationRequest, CommunityContributor
from profiles.models import ExpertProfile

def dashboard_callback(request, context):
    # 1. Calculate Stats
    total_users = CustomUser.objects.count()
    experts = CustomUser.objects.filter(role="EXPERT").count()
    pending_apps = ApplicationRequest.objects.filter(status="PENDING").count()
    volunteers = CommunityContributor.objects.filter(is_contacted=False).count()

    context.update({
        "kpi": [
            {
                "title": _("Total Network"),
                "metric": total_users,
                "chart": [experts, total_users],
            },
            {
                "title": _("Experts"),
                "metric": experts,
                "metric_class": "text-emerald-600",
                "footer": _("Verified Talent"),
            },
            {
                "title": _("Pending Applications"),
                "metric": pending_apps,
                "metric_class": "text-amber-600",
                "footer": _("Requires Review"),
            },
        ],
        "navigation": [
            {
                "title": _("Review Applications"),
                "link": "/admin/accounts/applicationrequest/?status__exact=PENDING",
                "icon": "inventory",
            },
            {
                "title": _("System Settings"),
                "link": "/admin/accounts/customuser/",
                "icon": "settings",
            },
        ]
    })
    return context