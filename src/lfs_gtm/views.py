"""The "Google Tag Manager" tab on the shop management page (registered in ``LfsGtmConfig.ready()``)."""

from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import QuerySet
from django.forms import BaseModelForm
from django.http import HttpResponse
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView
from lfs.core.signals import shop_changed
from lfs.manage.shop.views import ShopTabMixin

from lfs_gtm.forms import GtmSettingsForm
from lfs_gtm.models import GtmSettings


class GtmTabView(PermissionRequiredMixin, ShopTabMixin, UpdateView):
    """Shows and saves the default shop's container ID; stays on the tab after saving.

    django-lfs checks ``core.manage_shop`` before it calls the view; the view checks it again, so it is never
    reachable without it.
    """

    model = GtmSettings
    form_class = GtmSettingsForm
    tab_name = "gtm"
    permission_required = "core.manage_shop"

    def get_object(self, queryset: QuerySet[GtmSettings] | None = None) -> GtmSettings:
        """Return the default shop's settings; unsaved ones until the tab is saved for the first time."""
        shop = self.get_shop()
        return GtmSettings.objects.filter(shop=shop).first() or GtmSettings(shop=shop)

    def get_success_url(self) -> str:
        """Stay on the tab after saving."""
        return reverse("lfs_manage_shop_tab", kwargs={"key": self.tab_name})

    def form_valid(self, form: BaseModelForm) -> HttpResponse:
        """Save, clear the shop's caches so every page loads the new container, and confirm."""
        response = super().form_valid(form)
        shop_changed.send(self.object.shop)
        messages.success(self.request, _("Google Tag Manager settings have been saved."))
        return response
