from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import NexusArticle, NexusGalleryImage, SiteMediaAsset, SiteTextAsset

class NexusImageInline(admin.TabularInline):
    model = NexusGalleryImage
    extra = 1

@admin.register(NexusArticle)
class NexusArticleAdmin(ModelAdmin):
    list_display = ['title', 'author', 'is_published', 'created_at']
    list_filter = ['is_published']
    inlines = [NexusImageInline]

@admin.register(SiteMediaAsset)
class SiteMediaAssetAdmin(ModelAdmin):
    list_display = ['title', 'zone_slug', 'order', 'is_active']
    list_filter = ['zone_slug', 'is_active']
    ordering = ['zone_slug', 'order']

@admin.register(SiteTextAsset)
class SiteTextAssetAdmin(ModelAdmin):
    list_display = ['key', 'description']
    search_fields = ['key', 'content']