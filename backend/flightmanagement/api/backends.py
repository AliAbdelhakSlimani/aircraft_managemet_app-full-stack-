# accounts/backends.py
from django.contrib.auth.backends import ModelBackend
from .models import Client

# Custom authentication backend to authenticate users using their email and password fi blaset el username
class EmailModelBackend(ModelBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        
        # We try to find the user using the email field 
        # The input parameter 'email' will contain whatever the user typed in the login form.
        try:
            user = Client.objects.get(email=email)
        except Client.DoesNotExist:
            return None # User not found

        # If we found a user, check the password
        if user.check_password(password) :
            return user # Authentication successful