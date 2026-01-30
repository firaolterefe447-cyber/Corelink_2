# core/models.py

import uuid
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

# ==========================================
# 0. Abstract Base Classes
# ==========================================

class TimeStampedModel(models.Model):
    """
    An abstract base class model that provides self-updating
    'created_at' and 'updated_at' fields.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# ==========================================
# 1. Site Assets (Managed Content)
# ==========================================

class SiteMediaAsset(TimeStampedModel):
    """
    Table 30: Managed Assets (Sliders, Banners).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    zone_slug = models.CharField(max_length=100)  # e.g. HOME_HERO
    title = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='public/assets/')
    target_link = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['zone_slug', 'order']

    def __str__(self):
        return f"{self.zone_slug} - {self.title or 'Untitled'}"


class SiteTextAsset(models.Model):
    """
    Table 31: Managed Text (Headlines, Static Text Blocks).
    """
    key = models.CharField(max_length=100, primary_key=True)
    content = models.TextField()
    description = models.CharField(max_length=255, blank=True)
    is_rich_text = models.BooleanField(default=False)

    def __str__(self):
        return self.key