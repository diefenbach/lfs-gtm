"""Upgrading keeps live shops tracking: the data migration copies the old setting ``GTM_ID`` into the shop once."""

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import override_settings
from lfs.core.models import Country, Shop

from lfs_gtm.models import GtmSettings

BEFORE = [("lfs_gtm", "0001_initial")]
AFTER = [("lfs_gtm", "0002_copy_gtm_id_setting")]

pytestmark = pytest.mark.django_db(transaction=True)


def migrate(target: list[tuple[str, str]]) -> None:
    executor = MigrationExecutor(connection)
    executor.loader.build_graph()
    executor.migrate(target)


@pytest.fixture
def shop_before_upgrade() -> Shop:
    """A shop that runs lfs-gtm 1.x: the settings table exists, no row is in it yet."""
    migrate(BEFORE)
    country = Country.objects.create(code="de", name="Deutschland")
    return Shop.objects.create(name="LFS", from_email="shop@example.com", default_country=country)


@override_settings(GTM_ID="GTM-LIVE123")
def test_copies_the_setting_into_the_default_shop(shop_before_upgrade):
    migrate(AFTER)

    assert list(GtmSettings.objects.values_list("shop_id", "container_id")) == [(shop_before_upgrade.pk, "GTM-LIVE123")]


@pytest.mark.parametrize("setting", [{}, {"GTM_ID": ""}, {"GTM_ID": None}])
def test_does_nothing_without_the_setting(shop_before_upgrade, setting, settings):
    if hasattr(settings, "GTM_ID"):
        del settings.GTM_ID
    for name, value in setting.items():
        setattr(settings, name, value)

    migrate(AFTER)

    assert not GtmSettings.objects.exists()


@override_settings(GTM_ID="GTM-LIVE123")
def test_does_nothing_without_a_shop():
    migrate(BEFORE)

    migrate(AFTER)

    assert not GtmSettings.objects.exists()


@override_settings(GTM_ID="GTM-LIVE123")
def test_reverting_keeps_the_entered_container_id(shop_before_upgrade):
    migrate(AFTER)

    migrate(BEFORE)

    assert GtmSettings.objects.get().container_id == "GTM-LIVE123"
