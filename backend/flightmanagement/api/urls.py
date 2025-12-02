from .models import Client
from django.urls import path
from .views import add_a_user, LoginAPIView,CustomTokenObtainPairView,CustomTokenRefreshView,profile,modifier_profile,Dashboard,deconnexion, ImportFullDatasetView

urlpatterns = [
    path("ajouter_user/" , add_a_user),
    path('login/', LoginAPIView.as_view(), name='manual-login'), #pour moi pour comprendre 
    path('token/',CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path("profile/",profile),
    path("modifier_user/",modifier_profile),
    path("dashboard/",Dashboard),
    path("deconnexion/",deconnexion),
    path('import-full/', ImportFullDatasetView.as_view(), name='import-full'),
]