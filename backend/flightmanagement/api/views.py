from tokenize import TokenError
from django.shortcuts import get_object_or_404
import jwt
from rest_framework.decorators import api_view ,APIView,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import ClientSerializer,flightcrewmemberSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Client,Flight,FlightCrewMember,Aircraft,CrewMember
from .enumerations import FlightStatus
from rest_framework import status
from datetime import datetime, timedelta
from datetime import datetime, timedelta
from django.utils import timezone
from .tokens import CustomAccessToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .serializers import CustomTokenObtainPairSerializer 
from rest_framework_simplejwt.tokens import AccessToken,RefreshToken
import os
import base64
import json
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
        #lahne juste aala ajoutit el 400 khater el lahne tnajjem tabeethli des données ghaltin walla zeda f fazert annou ykoun user mawjoud
        
        return Response(info.errors,status=status.HTTP_400_BAD_REQUEST)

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
@api_view(["GET"])
def profile(request):
    token=request.COOKIES.get("access_token")
    if(token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    try : 
        access_token_data = AccessToken(token)
        access_token_data.verify()
    except Exception as e:
        return Response({"error":"Access TOken is not valid"},status=status.HTTP_401_UNAUTHORIZED)
    try :
        #juste hattitha lenna bsh ncheki annou zeda waket e table matkounesh mawjouda yrajjaa erreur
        user = get_object_or_404(Client,pk=access_token_data.payload["user_id"])
    except Exception as e:
        return Response({"error": "server error","detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    data1=ClientSerializer(user)
    data1=data1.data
    #bel boucle hedhi juste baddelt el / ll \\ fel path mtee el image elli msajjel fel bd aala khater el path de directory elli jebtou b os.getcwd() les separateurs houma \\
    path_to_image=""
    for i in data1["image"]:
        if(i=="/"):
            path_to_image+="\\"
        else :
            path_to_image+=i
        
    if(os.path.exists(os.getcwd()+path_to_image)):
        image = open(os.getcwd()+path_to_image,"rb").read()
        data1["image"]="data:image/jpeg;base64,"+base64.b64encode(image).decode("utf-8")
    
    return Response({"data":data1},status=status.HTTP_200_OK)
@api_view(["PATCH"])
def modifier_profile(request):
    token=request.COOKIES.get("access_token")
    if(token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    else:
        try :
            access_token_data = AccessToken(token)
            access_token_data.verify()
        except TokenError as e:
            return Response({"error":"access token is not valid"},status=status.HTTP_401_UNAUTHORIZED)
        user=get_object_or_404(Client,pk=access_token_data.payload["user_id"])
        
        updated=[]#liste des updated fields
        try :
            if(user.first_name!=request.data["first_name"]):
                user.first_name=request.data["first_name"]
                updated.append("first_name")
        except Exception as e:
            print("user first name not found")
        try:
            if(user.last_name!=request.data["last_name"]):
                user.last_name=request.data["last_name"]
                updated.append("last_name")
        except Exception as e:
            print("user last name not found")
        try:    
            if(user.phone_number!=request.data["phone_number"]):
                user.phone_number=request.data["phone_number"]
                updated.append("phone_number")
        except Exception as e:
            print("user phone number not found")
        try:   
            if(user.sexe!=request.data["sexe"]):
                user.sexe=request.data["sexe"]
                updated.append("sexe")
        except Exception as e:
            print("user sexe not found")
        try:
            if(user.email!=request.data["email"]):
                user.email=request.data["email"]
                updated.append("email")
        except Exception as e:
            print("user email not found")
        try:
            if(request.data["password"]!=""):
                if(user.check_password(request.data["password"])):
                    user.set_password(request.data["new_password"])
                    updated.append("password")
                else:
                    return Response({"error":"old password is not correct"},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print("user password not found")
        try:
            if(user.username!=request.data["username"]):
                user.username=request.data["username"]
                updated.append("username")
        except Exception as e:
            print("user username not found")
        try:
            if(request.data["image"]):
                path_to_image="\\"
                for i in str(user.image):
                    if(i=='/'):
                        path_to_image+="\\"
                    else :
                        path_to_image+=i
                try:
                    os.remove(os.getcwd()+path_to_image)
                except Exception as e:
                    print("old image not found to be deleted",str(e))
                user.image=request.data["image"]
                updated.append("image")
        except Exception as e:
            print("user image not found  ",str(e))
        if(updated==[]):
            return Response({"detail":"no data to update"},status=status.HTTP_200_OK)
        user.save(update_fields=updated)
        return Response({"message":"profile updated successfully"},status=status.HTTP_200_OK)
@api_view(["GET"])
def Dashboard(request):
    access_token=request.COOKIES.get("access_token")
    if(access_token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        access_token_data=AccessToken(access_token)
        access_token_data.verify()
    except TokenError as e:
        return Response({"error":"Access Token is not valid"},status=status.HTTP_401_UNAUTHORIZED)
    try:
        #9aaed njib f scheduled flights ordered by departure time
        flight_queryset=Flight.objects.filter(status=FlightStatus.SCHEDULED).order_by("departure_time").values()
        flights_list=list(flight_queryset)
        #tawa bsh nhot les info elli nheb aalehom
        flight_list_reformed=[]
        for flight in flights_list :
            crew_members=[]
            try:
                flight_crew_member=FlightCrewMember.objects.all().filter(flight=flight["flight_number"])
                flight_crew_member=list(flight_crew_member)
                if(len(flight_crew_member)!=0):
                    for flight_crewmember in flight_crew_member:
                        flight_crewmemberSerializer_var=flightcrewmemberSerializer(flight_crewmember)
                        data_flight_crewmember=flight_crewmemberSerializer_var.data
                        #convert the crew member info to dict to be accessed by ncin
                        crew_member=CrewMember.objects.values("nom","prenom","role").filter(ncin=data_flight_crewmember["crew_member"])
                        crew_member=list(crew_member)
                        crew_members.append({
                            "nom":crew_member[0]["nom"],
                            "prenom":crew_member[0]["prenom"],
                            "role":crew_member[0]["role"],
                        })
                else:
                    crew_members.append("no flight crew member found for this flight")
                aircraft_max_places_max_cargo=Aircraft.objects.values("max_passengers","max_cargo_wieght").filter(pk=flight["aircraft_id"])
            except Exception as e:
                print("no flight_crew_member found for this flight",str(e))
            flight["crew_members"]=crew_members
            flight["max_passengers"]=aircraft_max_places_max_cargo[0]["max_passengers"] if aircraft_max_places_max_cargo else None
            flight["max_cargo_wieght"]=aircraft_max_places_max_cargo[0]["max_cargo_wieght"] if aircraft_max_places_max_cargo else None
            del flight["aircraft_id"]
            flight_list_reformed.append(flight)
        return Response({"scheduled_flights":flight_list_reformed},status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":"server error","detail":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    #naamel el classe de crewmember flight nwalli njib el les info de flight mel id elli f crewmember flight et kifkif fel crew member w naabeha wahdi e liste des dict et chaque dict howa les info mtte el flight plus info mtee el crewmember et nzid nzid el champ kaddeh feha total men el aircraft 
@api_view(["POST"])
def deconnexion(request):
    refresh_token=request.COOKIES.get("refresh_token")
    if(refresh_token==None):
        return Response({"error": "Refresh Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        refresh_token_data = RefreshToken(refresh_token)
        refresh_token_data.verify()
    except Exception as e:
        return Response({"error": "Refresh Token is not valid.","detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        refresh_token_data.blacklist()
    except TokenError as e:
        return Response({"error": "Refresh Token is already blacklisted.","detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
    responsevar=Response({"message":"logout successful"},status=status.HTTP_200_OK)
    responsevar.delete_cookie("access_token")
    responsevar.delete_cookie("refresh_token")
    return responsevar

@api_view(["POST"])
def deconnexion_phone(request):
    # NOUVELLE LIGNE : on récupère le refresh_token dans le body JSON
    refresh_token = request.data.get("refresh_token")

    # Le reste de ton code est 100 % identique
    if(refresh_token==None):
        return Response({"error": "Refresh Token not found in body."}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        refresh_token_data = RefreshToken(refresh_token)
        refresh_token_data.verify()
    except Exception as e:
        return Response({"error": "Refresh Token is not valid.","detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        refresh_token_data.blacklist()
    except TokenError as e:
        return Response({"error": "Refresh Token is already blacklisted.","detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
    
    responsevar=Response({"message":"logout successful"},status=status.HTTP_200_OK)
    # On ne supprime plus les cookies (ils n’existent plus côté mobile)
    # responsevar.delete_cookie("access_token")
    # responsevar.delete_cookie("refresh_token")
    return responsevar
@api_view(["GET"])
def Dashboard_phone(request):
    # CHANGEMENT ICI : on prend le token dans le header au lieu des cookies
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({"error": "Access Token not found in header."}, status=status.HTTP_401_UNAUTHORIZED)
    access_token = auth_header.split(' ')[1]
    # FIN DU CHANGEMENT

    if(access_token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    try :
        access_token_data=AccessToken(access_token)
        access_token_data.verify()
    except TokenError as e:
        return Response({"error":"Access Token is not valid"},status=status.HTTP_401_UNAUTHORIZED)
    try:
        #9aaed njib f scheduled flights ordered by departure time
        flight_queryset=Flight.objects.filter(status=FlightStatus.SCHEDULED).order_by("departure_time").values()
        flights_list=list(flight_queryset)
        #tawa bsh nhot les info elli nheb aalehom
        flight_list_reformed=[]
        for flight in flights_list :
            crew_members=[]
            try:
                flight_crew_member=FlightCrewMember.objects.all().filter(flight=flight["flight_number"])
                flight_crew_member=list(flight_crew_member)
                if(len(flight_crew_member)!=0):
                    for flight_crewmember in flight_crew_member:
                        flight_crewmemberSerializer_var=flightcrewmemberSerializer(flight_crewmember)
                        data_flight_crewmember=flight_crewmemberSerializer_var.data
                        #convert the crew member info to dict to be accessed by ncin
                        crew_member=CrewMember.objects.values("nom","prenom","role").filter(ncin=data_flight_crewmember["crew_member"])
                        crew_member=list(crew_member)
                        crew_members.append({
                            "nom":crew_member[0]["nom"],
                            "prenom":crew_member[0]["prenom"],
                            "role":crew_member[0]["role"],
                        })
                else:
                    crew_members.append("no flight crew member found for this flight")
                aircraft_max_places_max_cargo=Aircraft.objects.values("max_passengers","max_cargo_wieght").filter(pk=flight["aircraft_id"])
            except Exception as e:
                print("no flight_crew_member found for this flight",str(e))
            flight["crew_members"]=crew_members
            flight["max_passengers"]=aircraft_max_places_max_cargo[0]["max_passengers"] if aircraft_max_places_max_cargo else None
            flight["max_cargo_wieght"]=aircraft_max_places_max_cargo[0]["max_cargo_wieght"] if aircraft_max_places_max_cargo else None
            del flight["aircraft_id"]
            flight_list_reformed.append(flight)
        return Response({"scheduled_flights":flight_list_reformed},status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":"server error","detail":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
@api_view(["PATCH"])
def modifier_profile_phone(request):
    # CHANGEMENT ICI : on prend le token dans le header au lieu des cookies
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({"error": "Access Token not found in header."}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    # FIN DU CHANGEMENT

    if(token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    else:
        try :
            access_token_data = AccessToken(token)
            access_token_data.verify()
        except TokenError as e:
            return Response({"error":"access token is not valid"},status=status.HTTP_401_UNAUTHORIZED)
        user=get_object_or_404(Client,pk=access_token_data.payload["user_id"])
        
        updated=[]#liste des updated fields
        try :
            if(user.first_name!=request.data["first_name"]):
                user.first_name=request.data["first_name"]
                updated.append("first_name")
        except Exception as e:
            print("user first name not found")
        try:
            if(user.last_name!=request.data["last_name"]):
                user.last_name=request.data["last_name"]
                updated.append("last_name")
        except Exception as e:
            print("user last name not found")
        try:    
            if(user.phone_number!=request.data["phone_number"]):
                user.phone_number=request.data["phone_number"]
                updated.append("phone_number")
        except Exception as e:
            print("user phone number not found")
        try:   
            if(user.sexe!=request.data["sexe"]):
                user.sexe=request.data["sexe"]
                updated.append("sexe")
        except Exception as e:
            print("user sexe not found")
        try:
            if(user.email!=request.data["email"]):
                user.email=request.data["email"]
                updated.append("email")
        except Exception as e:
            print("user email not found")
        try:
            if(request.data["password"]!=""):
                if(user.check_password(request.data["password"])):
                    user.set_password(request.data["new_password"])
                    updated.append("password")
                else:
                    return Response({"error":"old password is not correct"},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print("user password not found")
        try:
            if(user.username!=request.data["username"]):
                user.username=request.data["username"]
                updated.append("username")
        except Exception as e:
            print("user username not found")
        try:
            if(request.data["image"]):
                path_to_image="\\"
                for i in str(user.image):
                    if(i=='/'):
                        path_to_image+="\\"
                    else :
                        path_to_image+=i
                try:
                    os.remove(os.getcwd()+path_to_image)
                except Exception as e:
                    print("old image not found to be deleted",str(e))
                user.image=request.data["image"]
                updated.append("image")
        except Exception as e:
            print("user image not found  ",str(e))
        if(updated==[]):
            return Response({"detail":"no data to update"},status=status.HTTP_200_OK)
        user.save(update_fields=updated)
        return Response({"message":"profile updated successfully"},status=status.HTTP_200_OK)
@api_view(["GET"])
def profile_phone(request):
    # CHANGEMENT ICI : on prend le token dans le header au lieu des cookies
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth_header or not auth_header.startswith('Bearer '):
        return Response({"error": "Access Token not found in header."}, status=status.HTTP_401_UNAUTHORIZED)
    token = auth_header.split(' ')[1]
    # FIN DU CHANGEMENT

    if(token==None):
        return Response({"error": "Access Token not found in cookies."}, status=status.HTTP_401_UNAUTHORIZED)
    try : 
        access_token_data = AccessToken(token)
        access_token_data.verify()
    except Exception as e:
        return Response({"error":"Access Token is not valid"},status=status.HTTP_401_UNAUTHORIZED)
    try :
        user = get_object_or_404(Client,pk=access_token_data.payload["user_id"])
    except Exception as e:
        return Response({"error": "server error","detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    data1=ClientSerializer(user)
    data1=data1.data
    path_to_image=""
    for i in data1["image"]:
        if(i=="/"):
            path_to_image+="\\"
        else :
            path_to_image+=i
        
    if(os.path.exists(os.getcwd()+path_to_image)):
        image = open(os.getcwd()+path_to_image,"rb").read()
        data1["image"]="data:image/jpeg;base64,"+base64.b64encode(image).decode("utf-8")
    
    return Response({"data":data1},status=status.HTTP_200_OK)
class CustomTokenObtainPairView_phone(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        # On laisse la logique parent générer les tokens normalement
        response = super().post(request, *args, **kwargs)

        # Si login réussi
        if response.status_code == 200:
            # Mise à jour last_login
            email = request.data.get("email")
            try:
                user = Client.objects.get(email=email)
                user.last_login = timezone.now()
                user.save(update_fields=["last_login"])
            except Client.DoesNotExist:
                pass  # normal si l'utilisateur n'existe pas (ne devrait pas arriver)

            # On récupère les tokens
            refresh_token = response.data['refresh']
            access_token = response.data['access']

            # ON NE MET PLUS RIEN DANS LES COOKIES
            # On renvoie tout dans le JSON → parfait pour mobile + localStorage
            return Response({
                "message": "login avec succès",
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user_id": user.id if 'user' in locals() else None,
            }, status=200)

        # Si erreur → on renvoie la réponse d'erreur telle quelle
        return response
class CustomTokenRefreshView_phone(TokenRefreshView):

    def post(self, request, *args, **kwargs):
        # On récupère le refresh_token depuis le body (pas les cookies)
        refresh_token = request.data.get("refresh_token")

        if not refresh_token:
            return Response(
                {"error": "Refresh Token manquant dans le body."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            # Vérifie que le token est valide
            old_refresh = RefreshToken(refresh_token)
            old_refresh.verify()
            old_refresh.check_blacklist()
        except TokenError as e:
            return Response(
                {"error": "Refresh Token invalide, expiré ou blacklisté", "detail": str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            user_id = old_refresh.payload["user_id"]
            user = Client.objects.get(pk=user_id)

            # Vérifie que le last_login n’est pas trop ancien (ta règle des 7 jours)
            if user.last_login + timedelta(days=7) < timezone.now():
                return Response(
                    {"error": "Session expirée (plus de 7 jours depuis la dernière connexion)."},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # Génère un NOUVEAU refresh token + access token
            new_refresh = RefreshToken.for_user(user)
            new_access = new_refresh.access_token

            # Optionnel : tu peux ajuster l’expiration du refresh token selon le temps restant
            time_since_login = (timezone.now() - user.last_login).total_seconds()
            remaining_seconds = timedelta(days=7).total_seconds() - time_since_login
            new_refresh.set_exp(lifetime=timedelta(seconds=remaining_seconds))

            # On renvoie tout dans le JSON → parfait pour mobile
            return Response({
                "message": "Token rafraîchi avec succès",
                "access_token": str(new_access),
                "refresh_token": str(new_refresh),
            }, status=status.HTTP_200_OK)

        except Client.DoesNotExist:
            return Response(
                {"error": "Utilisateur introuvable"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        except Exception as e:
            return Response(
                {"error": "Erreur serveur", "detail": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )