"""App configuration: declares GTM's consent need to LFS's cookie banner and registers the shop management tab."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class LfsGtmConfig(AppConfig):
    """Google Tag Manager for LFS; the container ID is entered in the shop management."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "lfs_gtm"
    verbose_name = "LFS Google Tag Manager"
    # LFS's cookie banner (lfs.cookie_consent) is shown and lists GTM under analytics only because of this.
    lfs_consent = [{"category": "analytics", "name": "Google Tag Manager"}]

    def ready(self) -> None:
        """Add the "Google Tag Manager" tab, where the container ID is entered, to the shop management page."""
        from lfs.manage.shop.tabs import ShopTab, register_shop_tab

        from lfs_gtm.views import GtmTabView

        register_shop_tab(
            ShopTab(
                key="gtm",
                label=_("Google Tag Manager"),
                view=GtmTabView.as_view(),
                template="lfs_gtm/manage/tab.html",
            )
        )
