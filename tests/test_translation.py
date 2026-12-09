"""The GTM tab speaks German in a German shop management."""

from django.contrib.auth import get_user_model
from django.utils import translation


def test_tab_is_german(client, shop):
    client.force_login(get_user_model().objects.create_superuser("admin", "admin@example.com", "x"))

    with translation.override("de"):
        page = client.get("/manage/shop/tabs/gtm/").content.decode()
        saved = client.post("/manage/shop/tabs/gtm/", {"container_id": "GTM-ABC"}, follow=True).content.decode()
        invalid = client.post("/manage/shop/tabs/gtm/", {"container_id": "ABC"}).content.decode()

    assert "Container-ID" in page
    assert "Leer lassen, um GTM auszuschalten." in page
    assert "Die Google-Tag-Manager-Einstellungen wurden gespeichert." in saved
    assert "Geben Sie eine Container-ID wie GTM-XXXXXXX ein" in invalid
