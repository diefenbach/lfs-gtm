"""The shop's Google Tag Manager settings, entered in the "Google Tag Manager" tab of the shop management."""

from django.conf import settings
from django.core.cache import cache
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Case, IntegerField, Value, When
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from lfs.core.models import Shop

CACHE_KEY = f"{settings.CACHE_MIDDLEWARE_KEY_PREFIX}-lfs-gtm-container-id"


class GtmSettings(models.Model):
    """The Google Tag Manager settings of a shop; without a container ID no GTM tag renders anything."""

    shop = models.OneToOneField(Shop, verbose_name=_("Shop"), related_name="gtm_settings", on_delete=models.CASCADE)
    container_id = models.CharField(
        _("Container ID"),
        max_length=20,
        blank=True,
        validators=[
            RegexValidator(
                r"^GTM-[A-Z0-9]+$",
                message=_("Enter a container ID like GTM-XXXXXXX: GTM- followed by capital letters and digits."),
            )
        ],
        help_text=_("The ID of your Google Tag Manager container, e.g. GTM-XXXXXXX. Leave it empty to switch GTM off."),
    )

    class Meta:
        verbose_name = _("Google Tag Manager settings")
        verbose_name_plural = _("Google Tag Manager settings")

    def __str__(self) -> str:
        return self.container_id or "-"


def get_container_id() -> str:
    """Return the default shop's container ID, or ``""`` when none is entered.

    The value is cached (also when it is empty), so a page costs at most one query; saving or deleting the settings
    clears the cache. Like ``lfs.core.utils.get_default_shop``, the shop with pk 1 is the default shop, else the first.
    """
    container_id = cache.get(CACHE_KEY)
    if container_id is None:
        default_shop_first = Case(When(shop_id=1, then=Value(0)), default=Value(1), output_field=IntegerField())
        container_id = (
            GtmSettings.objects.order_by(default_shop_first, "shop_id").values_list("container_id", flat=True).first()
            or ""
        )
        cache.set(CACHE_KEY, container_id)
    return container_id


@receiver(post_save, sender=GtmSettings, dispatch_uid="lfs_gtm_settings_saved")
@receiver(post_delete, sender=GtmSettings, dispatch_uid="lfs_gtm_settings_deleted")
def _clear_cached_container_id(sender: type[GtmSettings], **kwargs: object) -> None:
    """Make the next page render the changed container ID."""
    cache.delete(CACHE_KEY)
