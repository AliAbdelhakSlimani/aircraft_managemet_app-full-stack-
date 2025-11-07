from rest_framework import serializers
from .models import Client
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'  # Includes username, email from AbstractUser
        extra_kwargs = {
            'email': {'required': True},  # Use 'email' to match AbstractUser
            'password': {'write_only': True, 'required': True},
        }

    def create(self, validated_data):
        request = self.context.get('request')
        image = validated_data.pop('image', None) if not request else request.FILES.get('image')
        user = Client(
            username=validated_data.get('username', ''),  # Ensure username is provided or defaulted
            email=validated_data.get('email', ''),  # Match request 'email'
            first_name=validated_data.get('first_name', ''),  # Map to first_name
            last_name=validated_data.get('last_name', ''),  # Map to last_name
            phone_number=validated_data.get('phone_number'),  # Map to phone_number
            sexe=validated_data.get('sexe', 'other'),
        )
        user.set_password(validated_data['password'])
        if image:
            user.image = image
        user.save()
        return user
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Standard JWT Login with refresh tokens and role added."""
    username_field = Client.EMAIL_FIELD
    def validate(self ,attrs):
        # Override to use email instead of username
        credentials = {
            'email': attrs.get('email'),
            'password': attrs.get('password')
        }
        return super().validate(credentials)
    def get_token(cls ,user):
        token=super().get_token(user)
        token.access_token['role']="Normal_user"
        return token