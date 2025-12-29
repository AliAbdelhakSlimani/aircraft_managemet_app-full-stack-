from .models import Client
from django.urls import path
from .views import add_a_user, LoginAPIView,CustomTokenObtainPairView,CustomTokenRefreshView,profile,modifier_profile,Dashboard,deconnexion,profile_phone, modifier_profile_phone,Dashboard_phone, deconnexion_phone,CustomTokenObtainPairView_phone,CustomTokenRefreshView_phone

urlpatterns = [
    path("ajouter_user/" , add_a_user),
    path('login/', LoginAPIView.as_view(), name='manual-login'), #pour moi pour comprendre 
    path('token/',CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path("profile/",profile),
    path("modifier_user/",modifier_profile),
    path("dashboard/",Dashboard),
    path("deconnexion/",deconnexion),
    path("profile_phone/",profile_phone),
    path("modifier_user_phone/",modifier_profile_phone),
    path("dashboard_phone/",Dashboard_phone),
    path("deconnexion_phone/",deconnexion_phone),  
    path("token_phone/",CustomTokenObtainPairView_phone.as_view(), name='token_obtain_pair_phone'),
    path("token_refresh_phone/",CustomTokenRefreshView_phone.as_view(), name='token_refresh_phone'),
]