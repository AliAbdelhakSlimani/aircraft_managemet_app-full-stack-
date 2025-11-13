from tokenize import TokenError
from django.shortcuts import render
import jwt
from rest_framework.decorators import api_view ,APIView,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import ClientSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Client
from rest_framework import status
from datetime import datetime, timedelta
from django.utils import timezone
from .tokens import CustomAccessToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .serializers import CustomTokenObtainPairSerializer 
from rest_framework_simplejwt.tokens import AccessToken,RefreshToken
#from django.contrib.auth import authenticate , login
# Create your views here.

@api_view(["POST"])
@permission_classes([AllowAny])  # ← Public
def add_a_user(request):
    info = ClientSerializer(data=request.data , context = {'request':request}) #this in the context we added to capture the file 
    if(info.is_valid()):
        try : 
            user = Client.objects.get(email=info.validated_data["email"])
        except :
            info.save()
            return Response({"status":status.HTTP_201_CREATED, "user" : info.data},status=status.HTTP_201_CREATED)
            
    else :
        return Response(info.errors)

class LoginAPIView(APIView):
    """Login that returns a 24h token + role info (custom version)."""

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        if not email or not password:
            return Response({'error': 'Email and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # try to find the user by email
            user = Client.objects.get(email=email)
        except Client.DoesNotExist:
            return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)

        # Check the password manually
        if not user.check_password(password):
            return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)
        user.last_login=datetime.now()
        user.save(update_fields=["last_login"])
        # Create a token valid for 24 hours
        token = CustomAccessToken.for_user(user)

        #  Add user role & id in token payload
        token['role'] = "Normal_user"

        # Send token and user info back
        return Response({
            'token': str(token),
            'expires_in': 24 * 60 * 60,
            'user': ClientSerializer(user).data
        })
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    def post(self,request , *args,**kwargs):
        response = super().post(request , *args , **kwargs)
        #maamltsh e try khater c deja handled fel parent class
        if(response.status_code == 200):
            user = Client.objects.get(email = request.data.get("email"))
            user.last_login=timezone.now()  #lahne el moment el date wakteh aamalt el creation mte3 el token
            user.save(update_fields=["last_login"])
            
            RefreshToken_str= response.data['refresh']
            print(RefreshToken_str)
            AccessToken_str = response.data["access"]
            responsevar =Response({"message":"login avec succées"})
            responsevar.set_cookie(
                key = 'refresh_token',
                value = RefreshToken_str,
                httponly = True,
                max_age = timedelta(days=7).total_seconds(),
                secure = False,  # nbaddelha true fel production
                samesite = 'Lax'  
            )
            responsevar.set_cookie(
                key="access_token",
                value = AccessToken_str,
                httponly = True,
                max_age = timedelta(hours=24).total_seconds(),
                secure = False,  # nbaddelha true fel production
                samesite = 'Lax'
            )
        
        return responsevar
class CustomTokenRefreshView(TokenRefreshView):

    def post(self , request , *args , **kwargs):
        refresh_token = request.COOKIES.get("refresh_token")
        if(refresh_token == None):
            return Response({"error ": "Refresh Token not found in cookies." } ,status = status.HTTP_401_UNAUTHORIZED)
        try : 
            refresh_token_data = RefreshToken(refresh_token)
            refresh_token_data.verify()
        except Exception as e:
            return Response({"error": "Refresh Token has expired. or its invalid","detail" : str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        try :
            refresh_token_data.check_blacklist()
        except TokenError as e:
            return Response({"error": "Refresh Token is blacklisted. et c'est un tentative de hack","detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        #lezemni ngued el validate method besh twalli tekbelli el refresh token sous format d'une objet RefreshToken besh hedhi tekhdem 
        try:
            user_obj = Client.objects.get(pk = refresh_token_data['user_id'])
            refresh_token_str = str(RefreshToken().for_user(user_obj))
            refresh_token_obj = RefreshToken(refresh_token_str)
            access_token_str = str(refresh_token_obj.access_token)
            #for the expiration handling based on the rest time for refreshed token to be alive
            if(user_obj.last_login+ timedelta(days=7) < timezone.now()):
                return Response({"error": "Refresh Token has expired based on last login."}, status=status.HTTP_401_UNAUTHORIZED)
            else : 
                time_since_login = (timezone.now() - user_obj.last_login ).total_seconds()
                remaining_duration = timedelta(days=7).total_seconds() - time_since_login
                expiration_datetime = timezone.now() + timedelta(seconds=remaining_duration)
                refresh_token_obj.payload["exp"] = datetime.timestamp(expiration_datetime)
                print('hedhi ', remaining_duration/60)
                print("---------",refresh_token_obj.payload)
                print("----",datetime.timestamp(expiration_datetime)/60)
                refresh_token_str = str(refresh_token_obj)
                print("---------",refresh_token_str)
                responsevar = Response({"message":"Token refreshed successfully."})
                responsevar.set_cookie(
                    key = "refresh_token",
                    value = refresh_token_str,
                    httponly = True,
                    max_age = timedelta(days=7).total_seconds(),
                    secure = False,  # nbaddelha true fel production
                    samesite = 'Lax'
                )
                responsevar .set_cookie(
                    key = "access_token",
                    value = access_token_str,
                    httponly = True,
                    max_age = timedelta(hours=24).total_seconds(),
                    secure = False,  # nbaddelha true fel production
                    samesite = 'Lax'
                )
                return responsevar
        except Exception as e :
            Response({"detail":str(e)},status=status.HTTP_401_UNAUTHORIZED)
