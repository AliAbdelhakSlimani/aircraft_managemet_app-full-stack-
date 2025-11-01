from rest_framework import serializers
from .models import Client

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
            username=validated_data.get('username', ' '),  # Ensure username is provided or defaulted
            email=validated_data.get('email', ''),  # Match request 'email'
            name=validated_data.get('Name', ''),  # Match request key
            last_name=validated_data.get('LastName', ''),  # Match request key
            phone_number=validated_data.get('PhoneNumber'),  # Map to phone_number
            sexe=validated_data.get('sexe', ''),  # Match request key
        )
        user.set_password(validated_data['password'])
        if image:
            user.image = image
        user.save()
        return user
