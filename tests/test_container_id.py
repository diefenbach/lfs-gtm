"""The tags read the container ID entered for the shop, not the removed setting ``GTM_ID``, and cache it."""

import pytest
from django.core.exceptions import ValidationError
from django.template import Context, Template
from django.test import override_settings

from lfs_gtm.models import GtmSettings

ALL_TAGS = Template(
    "{% load lfs_gtm_tags %}{% gtm_script %}{% gtm_noscript %}{% view_item_script snapshot %}"
    "{% purchase_script snapshot %}"
)
SNAPSHOT = {
    "order_id": "ORD-1",
    "currency": "EUR",
    "value": 10.0,
    "tax": 1.6,
    "shipping": 0.0,
    "line_items": [{"sku": "sku-1", "name": "Product 1", "price": 10.0, "quantity": 1}],
}


def render(source: str, **context) -> str:
    return Template("{% load lfs_gtm_tags %}" + source).render(Context(context))


def test_entered_container_id_is_loaded_by_script_and_noscript(container_id):
    html = render("{% gtm_script %}{% gtm_noscript %}")

    assert "'dataLayer','GTM-UNITTEST');" in html
    assert "ns.html?id=GTM-UNITTEST" in html


def test_nothing_renders_without_a_container_id(shop):
    html = render("{% gtm_script %}{% gtm_noscript %}{% view_item_script snapshot %}", snapshot=SNAPSHOT)

    assert html.strip() == ""


def test_nothing_renders_with_an_empty_container_id(shop):
    GtmSettings.objects.create(shop=shop, container_id="")

    assert ALL_TAGS.render(Context({"snapshot": SNAPSHOT})).strip() == ""


@override_settings(GTM_ID="GTM-FROMSETTINGS")
def test_setting_gtm_id_is_no_longer_read(shop):
    html = ALL_TAGS.render(Context({"snapshot": SNAPSHOT}))

    assert "GTM-FROMSETTINGS" not in html
    assert html.strip() == ""


def test_nothing_renders_before_the_shop_exists(db):
    assert ALL_TAGS.render(Context({"snapshot": SNAPSHOT})).strip() == ""


def test_container_id_given_to_the_tag_wins(shop):
    html = render('{% gtm_script "GTM-ARG" %}{% gtm_noscript "GTM-ARG" %}')

    assert "'dataLayer','GTM-ARG');" in html
    assert "ns.html?id=GTM-ARG" in html


def test_a_page_with_all_tags_queries_at_most_once_and_then_uses_the_cache(
    container_id, django_assert_max_num_queries, django_assert_num_queries
):
    with django_assert_max_num_queries(1):
        first = ALL_TAGS.render(Context({"snapshot": SNAPSHOT}))
    with django_assert_num_queries(0):
        second = ALL_TAGS.render(Context({"snapshot": SNAPSHOT}))

    assert 'id="purchase-event"' in first
    assert first == second


def test_missing_container_id_is_cached_too(shop, django_assert_num_queries):
    ALL_TAGS.render(Context({"snapshot": SNAPSHOT}))

    with django_assert_num_queries(0):
        assert ALL_TAGS.render(Context({"snapshot": SNAPSHOT})).strip() == ""


def test_changing_the_container_id_clears_the_cache(container_id):
    render("{% gtm_script %}")
    settings_row = GtmSettings.objects.get()
    settings_row.container_id = "GTM-CHANGED"
    settings_row.save()

    assert "'dataLayer','GTM-CHANGED');" in render("{% gtm_script %}")


def test_deleting_the_settings_clears_the_cache(container_id):
    render("{% gtm_script %}")
    GtmSettings.objects.all().delete()

    assert render("{% gtm_script %}").strip() == ""


@pytest.mark.parametrize("value", ["GTM-ABC123", "GTM-K9X2", ""])
def test_valid_container_ids(shop, value):
    GtmSettings(shop=shop, container_id=value).full_clean()


@pytest.mark.parametrize("value", ["G-ABC123", "UA-1234-1", "GTM-", "GTM-AB C", "gtm-abc", "GTM-AB_C", " GTM-ABC"])
def test_invalid_container_ids_are_rejected(shop, value):
    with pytest.raises(ValidationError) as error:
        GtmSettings(shop=shop, container_id=value).full_clean()

    assert "container_id" in error.value.message_dict
