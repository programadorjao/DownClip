from django.contrib import admin
from .models import Platform, Video, DownloadRequest


@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "is_active", "is_deleted")
    list_filter = ("is_active", "is_deleted")
    search_fields = ("name",)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "platform", "user", "is_deleted")
    list_filter = ("platform", "is_deleted")
    search_fields = ("title",)


@admin.register(DownloadRequest)
class DownloadRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "video", "status", "is_deleted")
    list_filter = ("status", "is_deleted")
