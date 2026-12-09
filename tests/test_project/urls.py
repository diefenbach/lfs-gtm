"""URLs for the add-on's tests: the shop, its management interface, where the GTM tab lives, and the admin."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("lfs.core.urls")),
    path("manage/", include("lfs.manage.urls")),
    path("admin/", admin.site.urls),
]
