from tokenize import TokenError
from django.shortcuts import get_object_or_404
import jwt
from rest_framework.decorators import api_view ,APIView,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import ClientSerializer,flightcrewmemberSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Certification, Client,Flight,FlightCrewMember,Aircraft,CrewMember, certificationCrewMember
from .enumerations import FlightStatus, role, type_of_aircraft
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
import csv
from io import StringIO
from django.db import transaction
from rest_framework.permissions import IsAuthenticated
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

class ImportFullDatasetView(APIView):

    @transaction.atomic
    def post(self, request):
        # --- Auth manuelle ---
        access_token = request.COOKIES.get("access_token")
        if not access_token:
            return Response({"error": "Token manquant"}, status=401)
        try:
            token = AccessToken(access_token)
            request.user = Client.objects.get(id=token['user_id'])
        except Exception:
            return Response({"error": "Token invalide"}, status=401)

        csv_content = request.data.get("content")
        if not csv_content:
            return Response({"error": "Pas de contenu"}, status=400)

        sections = self._split_into_sections(csv_content)
        print("SECTIONS DÉTECTÉES :", [k.split(',')[0] for k in sections.keys()])

        report = {
            "aircraft": 0, "crew": 0, "certifications": 0,
            "flights": 0, "assignments": 0, "crew_certs": 0,
            "errors": []
        }

        # ==== 1. AIRCRAFT ====
        header1 = "aircraft_type,manufacturer,max_passengers,max_cargo_wieght,fuel_capacity,max_speed,status,last_maintenance_date,next_maintenance_date"
        for row in sections.get(header1, []):
            try:
                Aircraft.objects.create(
                    aircraft_type=row["aircraft_type"],
                    manufacturer=row["manufacturer"],
                    max_passengers=int(row["max_passengers"]),
                    max_cargo_wieght=float(row["max_cargo_wieght"]),
                    fuel_capacity=float(row["fuel_capacity"]),
                    max_speed=int(row["max_speed"]),
                    status=row["status"],
                    last_maintenance_date=row["last_maintenance_date"],
                    next_maintenance_date=row["next_maintenance_date"],
                )
                report["aircraft"] += 1
            except Exception as e:
                report["errors"].append(f"Aircraft: {str(e)}")

        # ==== 2. CREW ====
        header2 = "ncin,nom,prenom,role,hire_date,total_flight_hours,phone_number,emergency_phone,is_active"
        crew_map = {}
        for row in sections.get(header2, []):
            try:
                crew = CrewMember.objects.create(
                    ncin=row["ncin"],
                    nom=row["nom"],
                    prenom=row["prenom"],
                    role=row["role"],
                    hire_date=row["hire_date"] or None,
                    total_flight_hours=int(row.get("total_flight_hours", 0)),
                    phone_number=row["phone_number"],
                    emergency_phone=row["emergency_phone"],
                    is_active=row.get("is_active", "true").lower() == "true"
                )
                crew_map[row["ncin"]] = crew
                report["crew"] += 1
            except Exception as e:
                report["errors"].append(f"Crew {row['ncin']}: {str(e)}")

        # ==== 3. CERTIFICATIONS ====
        header3 = "name,issuing_authority,validity_start_date,validity_end_date"
        cert_map = {}
        for row in sections.get(header3, []):
            try:
                cert = Certification.objects.create(
                    name=row["name"],
                    issuing_authority=row["issuing_authority"],
                    valid_from=row["validity_start_date"],
                    valid_until=row["validity_end_date"],
                )
                cert_map[row["name"]] = cert
                report["certifications"] += 1
            except Exception as e:
                report["errors"].append(f"Cert {row['name']}: {str(e)}")

        # ==== 4. FLIGHTS ====
        header4 = "flight_number,departure_airport,arrival_airport,departure_time,arrival_time,duration_hours,distance_km,altitude_max,status,aircraft_type"
        flight_map = {}
        aircraft_map = {a.aircraft_type: a for a in Aircraft.objects.all()}
        for row in sections.get(header4, []):
            try:
                flight = Flight.objects.create(
                    flight_number=row["flight_number"],
                    departure_airport=row["departure_airport"],
                    arrival_airport=row["arrival_airport"],
                    departure_time=row["departure_time"],
                    arrival_time=row["arrival_time"],
                    duration_hours=float(row["duration_hours"]),
                    distance_km=int(row["distance_km"]),
                    altitude_max=int(row.get("altitude_max", 0)),
                    status=row["status"],
                    aircraft=aircraft_map.get(row["aircraft_type"])
                )
                flight_map[row["flight_number"]] = flight
                report["flights"] += 1
            except Exception as e:
                report["errors"].append(f"Flight {row['flight_number']}: {str(e)}")

        # ==== 5. ASSIGNMENTS ====
        header5 = "flight_number,crew_ncin,role"
        for row in sections.get(header5, []):
            try:
                FlightCrewMember.objects.create(
                    flight=flight_map[row["flight_number"]],
                    crew_member=crew_map[row["crew_ncin"]],
                    role=row["role"]
                )
                report["assignments"] += 1
            except Exception as e:
                report["errors"].append(f"Assign {row['flight_number']}-{row['crew_ncin']}: {str(e)}")

        # ==== 6. CREW CERTIFS ====
        header6 = "crew_ncin,name"
        for row in sections.get(header6, []):
            try:
                certificationCrewMember.objects.create(
                    crew_member=crew_map[row["crew_ncin"]],
                    certification=cert_map[row["name"]]
                )
                report["crew_certs"] += 1
            except Exception as e:
                report["errors"].append(f"Cert crew {row['crew_ncin']}: {str(e)}")

        return Response({
            "success": len(report["errors"]) == 0,
            "message": "Import terminé !",
            "details": report
        }, status=201)

    def _split_into_sections(self, content):
        sections = {}
        current_header = None
        current_lines = []

        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                if current_header and current_lines:
                    reader = csv.DictReader(current_lines)
                    sections[current_header] = list(reader)
                current_lines = []
                current_header = None
                continue

            if ',' in line and current_header is None:
                current_header = line
                current_lines = [line]
            elif current_header:
                current_lines.append(line)

        if current_header and current_lines:
            reader = csv.DictReader(current_lines)
            sections[current_header] = list(reader)

        return sections