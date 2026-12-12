"""LFS's cookie banner: lfs-gtm declares that Google Tag Manager needs consent, so the shop asks for it."""

import re

from django.urls import reverse

BANNER = 'id="lcc-cookie-banner"'


def _analytics_row(html: str) -> str:
    """Return the row of the settings dialog with the analytics toggle, or "" when the dialog has none."""
    for row in re.split(r'class="lcc-toggle-row"', html)[1:]:
        if 'id="lcc-analytics-toggle"' in row:
            return row
    return ""


def test_shop_page_shows_the_banner_and_lists_gtm_under_analytics(client, container_id):
    html = client.get(reverse("lfs_shop_view")).content.decode()

    assert html.count(BANNER) == 1
    assert "Google Tag Manager" in _analytics_row(html)
    # GTM sets no advertising cookies of its own, so the dialog does not offer that category for it.
    assert 'id="lcc-advertising-toggle"' not in html
