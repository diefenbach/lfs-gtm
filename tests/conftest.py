"""Fixtures shared by the tests: the LFS shop, a container ID entered for it, and an empty cache per test."""

import pytest
from django.core.cache import cache
from django.core.management import call_command
from lfs.core.models import Shop


@pytest.fixture(autouse=True)
def empty_cache():
    """The tests use a real cache; start each one without the entries of the previous one."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def shop(db) -> Shop:
    """The default shop, as ``lfs_init`` creates it in a new installation."""
    call_command("lfs_init")
    return Shop.objects.get(pk=1)


@pytest.fixture
def container_id(shop: Shop) -> str:
    """Enter ``GTM-UNITTEST`` as the shop's container ID, as the Google Tag Manager tab does."""
    from lfs_gtm.models import GtmSettings

    GtmSettings.objects.create(shop=shop, container_id="GTM-UNITTEST")
    return "GTM-UNITTEST"
