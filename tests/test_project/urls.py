"""URLs for the add-on's tests: the shop and its management interface, where the GTM tab lives."""

from django.urls import include, path

urlpatterns = [
    path("", include("lfs.core.urls")),
    path("manage/", include("lfs.manage.urls")),
]
