"""The "Google Tag Manager" tab on the shop management page: shows, validates and saves the container ID."""

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.template import Context, Template
from django.urls import reverse

from lfs_gtm.models import GtmSettings

TAB_URL = "/manage/shop/tabs/gtm/"


def render_gtm_script() -> str:
    return Template("{% load lfs_gtm_tags %}{% gtm_script %}").render(Context())


@pytest.fixture
def admin_client(client, shop):
    client.force_login(get_user_model().objects.create_superuser("admin", "admin@example.com", "x"))
    return client


def test_tab_is_listed_on_the_shop_page(admin_client):
    content = admin_client.get(reverse("lfs_manage_shop_data")).content.decode()

    assert f'href="{TAB_URL}"' in content
    assert "Google Tag Manager" in content


def test_tab_shows_the_entered_container_id(admin_client, container_id):
    content = admin_client.get(TAB_URL).content.decode()

    assert 'id="gtm-content"' in content
    assert 'name="container_id"' in content
    assert 'value="GTM-UNITTEST"' in content


def test_tab_shows_an_empty_form_before_anything_was_entered(admin_client):
    content = admin_client.get(TAB_URL).content.decode()

    assert 'name="container_id"' in content
    assert not GtmSettings.objects.exists()


def test_saving_stores_the_container_id_and_the_next_page_uses_it(admin_client):
    assert render_gtm_script().strip() == ""

    response = admin_client.post(TAB_URL, {"container_id": "GTM-NEW42"}, follow=True)

    assert response.redirect_chain == [(TAB_URL, 302)]
    assert "Google Tag Manager settings have been saved." in response.content.decode()
    assert GtmSettings.objects.get().container_id == "GTM-NEW42"
    assert "'dataLayer','GTM-NEW42');" in render_gtm_script()


def test_saving_clears_the_shops_caches_so_cached_pages_get_the_new_container(admin_client, container_id):
    """Pages and fragments LFS cached still hold the old container; LFS drops them on shop_changed."""
    cache.set("cached-page-with-the-old-container", "GTM-UNITTEST")

    admin_client.post(TAB_URL, {"container_id": "GTM-OTHER"})

    assert cache.get("cached-page-with-the-old-container") is None


def test_saving_changes_an_entered_container_id(admin_client, container_id):
    render_gtm_script()

    admin_client.post(TAB_URL, {"container_id": "GTM-OTHER"})

    assert GtmSettings.objects.get().container_id == "GTM-OTHER"
    assert "'dataLayer','GTM-OTHER');" in render_gtm_script()


def test_saving_an_empty_container_id_switches_gtm_off(admin_client, container_id):
    render_gtm_script()

    admin_client.post(TAB_URL, {"container_id": ""})

    assert render_gtm_script().strip() == ""


@pytest.mark.parametrize("value", ["UA-1234-1", "GTM-ab c", "G-ABC123"])
def test_an_invalid_container_id_is_rejected_and_not_saved(admin_client, container_id, value):
    response = admin_client.post(TAB_URL, {"container_id": value})

    assert response.status_code == 200
    assert "Enter a container ID like GTM-XXXXXXX" in response.content.decode()
    assert GtmSettings.objects.get().container_id == "GTM-UNITTEST"


def test_tab_is_refused_without_the_right_to_manage_the_shop(client, shop):
    client.force_login(get_user_model().objects.create_user("customer", "customer@example.com", "x"))

    assert client.get(TAB_URL).status_code == 403
    assert client.post(TAB_URL, {"container_id": "GTM-EVIL"}).status_code == 403
    assert not GtmSettings.objects.exists()
