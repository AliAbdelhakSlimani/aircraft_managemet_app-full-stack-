from rest_framework_simplejwt.tokens import AccessToken
from datetime import timedelta

class CustomAccessToken(AccessToken):
    """Custom token that expires after 24h and stores role info."""
    lifetime = timedelta(hours=24)