# content/models.py

import uuid
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from core.models import TimeStampedModel
from core.services import optimize_cover_image


# ==========================================
# 1. NEWS & UPDATES
# ==========================================

class NewsArticle(TimeStampedModel):
    """
    Table: content_newsarticle
    Handles Platform Updates, Insights, and Community News.
    """

    class Category(models.TextChoices):
        PLATFORM = 'PLATFORM', _('Platform Update')
        EVENT = 'EVENT', _('Community Event')
        INSIGHT = 'INSIGHT', _('Market Insight')
        SPOTLIGHT = 'SPOTLIGHT', _('Member Spotlight')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Content
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True, max_length=255)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.PLATFORM)

    # Visuals (High Res)
    cover_image = models.ImageField(upload_to='content/news_covers/', null=True, blank=True)

    # Story
    summary = models.TextField(max_length=300, help_text="Short teaser for the grid card.")
    body = models.TextField(help_text="Full content. Supports HTML/Markdown.")

    # Meta
    author_name = models.CharField(max_length=100, default="CoreLink Team")
    is_published = models.BooleanField(default=True)
    read_time = models.IntegerField(default=5, help_text="Minutes to read")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "News Article"
        verbose_name_plural = "News Articles"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title) + "-" + str(uuid.uuid4())[:4]

        if self.cover_image:
            try:
                optimized = optimize_cover_image(self.cover_image)
                if optimized:
                    self.cover_image = optimized
            except Exception:
                pass

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class NewsGalleryImage(TimeStampedModel):
    """
    Allows multiple images to be attached to a single News Article.
    """
    article = models.ForeignKey(
        NewsArticle,
        on_delete=models.CASCADE,
        related_name='gallery_images'
    )
    image = models.ImageField(upload_to='content/news_gallery/')
    caption = models.CharField(max_length=255, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Gallery Image"

    def save(self, *args, **kwargs):
        if self.image:
            try:
                optimized = optimize_cover_image(self.image)
                if optimized:
                    self.image = optimized
            except Exception:
                pass
        super().save(*args, **kwargs)


# ==========================================
# 2. NEXUS (KNOWLEDGE BASE)
# ==========================================

class NexusArticle(TimeStampedModel):
    """
    Table 26: CMS for Content (User Generated or Specific Authors).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class NexusGalleryImage(TimeStampedModel):
    """
    Table 27: Images for Nexus Articles.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nexus = models.ForeignKey(NexusArticle, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='public/nexus/')
    caption = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Image for {self.nexus.title}"