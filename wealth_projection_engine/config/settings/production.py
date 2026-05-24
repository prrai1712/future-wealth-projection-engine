"""Production settings (Railway, etc.)."""

import os

from .base import *  # noqa: F403

DEBUG = False

# Railway terminates TLS at the edge; trust X-Forwarded-Proto
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "False").lower() in (
    "true",
    "1",
    "yes",
)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Force PostgreSQL on Railway when DATABASE_URL is provided
if os.environ.get("DATABASE_URL"):
    USE_SQLITE = False  # noqa: F405
