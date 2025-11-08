from .models import Client
from django.urls import path
from .views import add_a_user, LoginAPIView, TokenObtainPairView,CustomTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path("ajouter_user/" , add_a_user),
    path('login/', LoginAPIView.as_view(), name='manual-login'),
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]