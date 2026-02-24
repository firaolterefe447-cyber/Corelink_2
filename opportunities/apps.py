# opportunities/apps.py

from django.apps import AppConfig


class OpportunitiesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'opportunities'

    def ready(self):
        # 1. CONNECT THE SIGNALS
        import opportunities.signals

        # 2. CONNECT THE SEARCH ENGINE (Watson)
        # This tells Watson to watch the JobPost model
        try:
            from watson import search as watson
            from .models import JobPost

            # We index the Title, Description, and Location
            watson.register(
                JobPost.objects.filter(status='ACTIVE'),
                fields=("title", "description", "location", "compensation_text")
            )
        except ImportError:
            # This prevents errors if you haven't installed watson yet
            pass