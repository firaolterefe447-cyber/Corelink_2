from django.db import models

class TimeStampedModel(models.Model):
    """
    An Abstract Base Class that adds created_at and updated_at fields.
    Every model in the system will inherit from this.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True