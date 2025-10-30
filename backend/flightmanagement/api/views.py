from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import ClientSerializer

@api_view(["POST"])
def add_a_user(request):
    info = ClientSerializer(data=request.data, context={'request': request})
    if info.is_valid():
        info.save()
        return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
    else:
        print(info.errors)
        return Response(info.errors, status=status.HTTP_400_BAD_REQUEST)