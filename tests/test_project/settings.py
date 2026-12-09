"""Settings for the add-on's tests: LFS with its required apps, plus lfs_cookie_consent and lfs_gtm."""

from lfs.settings import LFS_APPS

SECRET_KEY = "test-only"
ALLOWED_HOSTS = ["testserver"]
SITE_ID = 1
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
# A real cache, so the tests see that the container ID is cached and that saving the tab clears it.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
INSTALLED_APPS = [*LFS_APPS, "lfs_cookie_consent", "lfs_gtm"]
MIDDLEWARE = [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]
ROOT_URLCONF = "tests.test_project.urls"
STATIC_URL = "static/"
STATIC_ROOT = "/tmp/lfs-gtm-tests/static"
MEDIA_ROOT = "/tmp/lfs-gtm-tests/media"
STATICFILES_FINDERS = ["django.contrib.staticfiles.finders.AppDirectoriesFinder", "compressor.finders.CompressorFinder"]
COMPRESS_ENABLED = False
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "lfs.core.context_processors.main",
            ]
        },
    }
]
USE_TZ = True
LANGUAGE_CODE = "en"
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
REVIEWS_IS_MODERATED = False
