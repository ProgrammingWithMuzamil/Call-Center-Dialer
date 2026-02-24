"""
Authentication backend so users (including superuser) can log in with email + password.
"""
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model


class EmailAuthBackend(ModelBackend):
    """Authenticate using email and password instead of username."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        if username is None or password is None:
            return None
        raw = username.strip()
        if not raw:
            return None
        # Try email first (login form sends email in "username" field)
        user = None
        try:
            user = User.objects.get(email__iexact=raw)
        except User.DoesNotExist:
            try:
                user = User.objects.get(username=raw)
            except User.DoesNotExist:
                return None
        if user.check_password(password):
            return user
        return None
