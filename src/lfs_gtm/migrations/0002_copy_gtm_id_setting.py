"""Copy the container ID from the setting ``GTM_ID``, which lfs-gtm 1.x read, into the default shop once.

Live shops keep tracking after the upgrade; afterwards the setting is no longer read and can be removed. Nothing
happens when the setting is missing or empty or there is no shop yet. Reverting keeps the entered container ID.
"""

from django.apps.registry import Apps
from django.conf import settings
from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor


def copy_gtm_id_setting(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Store ``settings.GTM_ID`` as the container ID of the default shop (pk 1, else the first)."""
    gtm_id = getattr(settings, "GTM_ID", None)
    if not gtm_id:
        return
    Shop = apps.get_model("core", "Shop")
    shop = Shop.objects.filter(pk=1).first() or Shop.objects.order_by("pk").first()
    if shop is None:
        return
    GtmSettings = apps.get_model("lfs_gtm", "GtmSettings")
    GtmSettings.objects.get_or_create(shop=shop, defaults={"container_id": gtm_id})


class Migration(migrations.Migration):
    dependencies = [
        ("lfs_gtm", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(copy_gtm_id_setting, migrations.RunPython.noop),
    ]
