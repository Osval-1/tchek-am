from .base import *  # noqa: F403

DEBUG = False
SECRET_KEY = "test-only-key"
ALLOWED_HOSTS = ["testserver", "localhost"]
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
TASKS_EAGER = True
OBJECT_STORE_BACKEND = "memory"
MESSAGING_CHANNEL = "fake"
# The safeguard tests switch this on; everything else sees the bare channel.
CHANNEL_SAFEGUARDS = False
AI_BACKEND = "fake"
EMBEDDER_BACKEND = "fake"
SPEECH_BACKEND = "fake"
WEB_SEARCH_BACKEND = ["fake"]
WEB_SEARCH_BUDGETS = {"fake": 1000}
SERPAPI_API_KEY = ""
GOOGLE_VISION_API_KEY = ""
WAHA_WEBHOOK_HMAC_SECRET = "test-webhook-secret"
REPORTER_KEY_SECRET = "test-reporter-key"
# Fast and per-test isolated; base/prod use the shared DatabaseCache.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
