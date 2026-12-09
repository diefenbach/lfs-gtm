"""The shop's GTM settings can also be seen and changed in Django's admin."""

from django.contrib.auth import get_user_model
from django.template import Context, Template

from lfs_gtm.models import GtmSettings


def test_admin_lists_and_changes_the_container_id(client, container_id):
    client.force_login(get_user_model().objects.create_superuser("admin", "admin@example.com", "x"))
    row = GtmSettings.objects.get()
    Template("{% load lfs_gtm_tags %}{% gtm_script %}").render(Context())

    assert "GTM-UNITTEST" in client.get("/admin/lfs_gtm/gtmsettings/").content.decode()
    client.post(f"/admin/lfs_gtm/gtmsettings/{row.pk}/change/", {"shop": row.shop_id, "container_id": "GTM-ADMIN"})

    assert GtmSettings.objects.get().container_id == "GTM-ADMIN"
    assert "GTM-ADMIN" in Template("{% load lfs_gtm_tags %}{% gtm_script %}").render(Context())
