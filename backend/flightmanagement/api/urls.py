from .models import Client
from django.urls import path
from .views import add_a_user
urlpatterns = [
    path("ajouter_user/" , add_a_user),
]