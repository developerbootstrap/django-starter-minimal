import os

os.environ.setdefault("SECRET_KEY", "test-only-key-long-enough-for-hs256-signing")

from core.settings import *

SECURE_SSL_REDIRECT = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
# No collectstatic in tests, so let WhiteNoise look files up on demand.
WHITENOISE_AUTOREFRESH = True
