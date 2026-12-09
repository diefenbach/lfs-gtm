"""Django admin: the shop's Google Tag Manager settings (usually edited in the shop management's GTM tab)."""

from django.contrib import admin

from lfs_gtm.models import GtmSettings


@admin.register(GtmSettings)
class GtmSettingsAdmin(admin.ModelAdmin):
    """Lists each shop with its container ID."""

    list_display = ("shop", "container_id")
