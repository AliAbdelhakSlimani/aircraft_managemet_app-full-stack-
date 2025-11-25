from rest_framework import serializers
from .models import Client,FlightCrewMember
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer,TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken,AccessToken

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'  
        extra_kwargs = {
            'email': {'required': True},  # Use 'email' to match AbstractUser
            'password': {'write_only': True, 'required': True},
        }

    def create(self, validated_data):
        request = self.context.get('request')
        image = validated_data.pop('image', None) if not request else request.FILES.get('image')
        user = Client(
            username=validated_data.get('username', ' '),  # Ensure username is provided or defaulted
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
    username_field = Client.EMAIL_FIELD
    #hedhi leyya ena juste njarreb beha f fazet aw bsh nhotha f commentaire
    """
    def validate(self, attrs):
        data = super().validate(attrs)

        object_access=AccessToken(data['access'])
        object_refresh=RefreshToken(data['refresh'])

        object_access["role"]="Normal_user"

        if("user_id" in object_refresh):
            del object_refresh.payload["user_id"]
        print(object_refresh.payload)
        print(object_access.payload)
        return {
            'access': str(object_access),
            'refresh': str(object_refresh),
}"""
class flightcrewmemberSerializer(serializers.ModelSerializer):
    class Meta:
        model=FlightCrewMember
        fields='__all__'
