from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response
from .serializers import ClientSerializer
from .models import Client
# Create your views here.

@api_view(["POST"])
@permission_classes([AllowAny])  # ← Public
def add_a_user(request):
    info = ClientSerializer(data=request.data , context = {'request':request}) #this in the context we added to capture the file 
    if(info.is_valid()):
        info.save()
        return Response(status=200)
    else :
        return Response(info.errors , status=400)
    
