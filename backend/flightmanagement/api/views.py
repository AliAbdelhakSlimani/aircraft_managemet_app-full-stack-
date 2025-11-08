from django.shortcuts import render
from rest_framework.decorators import api_view ,APIView,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import ClientSerializer
from .models import Client
from rest_framework import status
from datetime import datetime
from django.utils import timezone
from .tokens import CustomAccessToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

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

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Standard JWT Login with refresh tokens and role added."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data['role'] = "Normal_user"
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer