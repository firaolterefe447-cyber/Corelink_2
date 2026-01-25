from django.db import models
from django.conf import settings
from core.models import TimeStampedModel
import uuid

class NexusArticle(TimeStampedModel):
    """
    Table 26: CMS for Content.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    is_published = models.BooleanField(default=False)

class NexusGalleryImage(TimeStampedModel):
    """
    Table 27: Images for Articles.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nexus = models.ForeignKey(NexusArticle, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='public/nexus/')
    caption = models.CharField(max_length=200, blank=True)

class SiteMediaAsset(TimeStampedModel):
    """
    Table 30: Managed Assets (Sliders, Banners).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    zone_slug = models.CharField(max_length=100) # e.g. HOME_HERO
    title = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to='public/assets/')
    target_link = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

class SiteTextAsset(models.Model):
    """
    Table 31: Managed Text (Headlines).
    """
    key = models.CharField(max_length=100, primary_key=True)
    content = models.TextField()
    description = models.CharField(max_length=255, blank=True)
    is_rich_text = models.BooleanField(default=False)