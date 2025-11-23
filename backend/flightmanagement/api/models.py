from django.db import models
from django.contrib.auth.models import AbstractUser
from .enumerations import sexe,type_of_aircraft,status_aircraft,sensor_type,sensor_status,role,FlightStatus
from datetime import datetime,timedelta
from django.core.validators import MinValueValidator,MaxValueValidator,RegexValidator
#lorsque je herite de AbstractUser il y'a plusieurs choses que se fait par exemples il y'a des champs qui se générent auto comme Mail alors soyez prudent dans la nomination
#il y'a aussi le champ de password qui se génére auto et détécte le champs password en la requete
#la fonction save permet de hacher le mot de passe s'il n'est pas
class Client(AbstractUser):
    first_name = models.CharField(max_length=100)  # Renamed from Name to first_name to match AbstractUser
    phone_number = models.IntegerField(null=True, blank=True)  # Renamed for consistency
    email = models.EmailField(unique=True)  # Renamed from Email to email to avoid conflict
    image = models.ImageField(upload_to='profile_images/', )
    sexe = models.CharField(choices=sexe.choices)

    def save(self, *args, **kwargs):
        
        if self.password and not self.password.startswith(('pbkdf2_sha256$', 'argon2$', 'bcrypt$')):
            self.set_password(self.password)
        super().save(*args, **kwargs)

class Aircraft(models.Model):
    aircraft_type = models.CharField(max_length=100,choices=type_of_aircraft.choices,default=type_of_aircraft.other)
    manufacturer = models.CharField(max_length=100,default="")
    max_passengers=models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=False, null=False)
    max_cargo_wieght=models.DecimalField(max_digits=5,decimal_places=2,validators=[MinValueValidator(0)], blank=False, null=False)
    fuel_capacity=models.DecimalField(max_digits=5,decimal_places=2,validators=[MinValueValidator(0)], blank=False, null=False)
    max_speed=models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=False, null=False)
    status=models.CharField(choices=status_aircraft.choices,default="active", blank=False, null=False)
    last_maintenance_date=models.DateField(validators=[MaxValueValidator(datetime.now())],default=datetime.now())
    next_maintenance_date=models.DateField(validators=[MinValueValidator(datetime.now()+timedelta(days=1))], blank=False, null=False)
class Sensor(models.Model):
    name=models.CharField(max_length=100,default="")
    sensor_type=models.CharField(max_length=100,choices=sensor_type.choices,default=sensor_type.other)
    aircraft=models.ForeignKey(Aircraft,on_delete=models.SET_NULL , blank=True,null=True)
    accuracy=models.DecimalField(max_digits=5,decimal_places=2,validators=[MinValueValidator(0),MaxValueValidator(100)],default=0)
    status=models.CharField(choices=sensor_status.choices , default="active")
    last_callibration=models.DateTimeField(validators=[MaxValueValidator(datetime.now())])
    next_callibration=models.DateTimeField(validators=[MinValueValidator(datetime.now()+timedelta(days=1))], blank=False, null=False)

class Certification(models.Model):
    name=models.CharField(max_length=100, blank=False, null=False)
    issuing_authority=models.CharField(max_length=100, blank=False, null=False)
    valid_from=models.DateField(validators=[MaxValueValidator(datetime.now())])
    valid_until=models.DateField(validators=[MinValueValidator(datetime.now())], blank=False, null=False)
class CrewMember(models.Model):
    ncin=models.CharField(max_length=8,unique=True,primary_key=True,validators=[
            RegexValidator(
                regex=r'^.{8}$',
                message='This field must contain exactly 8 characters.',
                code='invalid_length')])#jebtha mel internet bsh nkhali e champ exactement 8 chars
    role=models.CharField(max_length=100,choices=role.choices,default=role.other)
    hire_date=models.DateField(default=datetime.now())
    certification=models.ManyToManyField(Certification,related_name='crew_members')
    total_flight_hours = models.PositiveIntegerField(validators=[MinValueValidator(0)],default=0)
    phone_number = models.CharField(max_length=20,default="")
    emergency_phone = models.CharField(max_length=20, blank=False, null=False)
    is_active = models.BooleanField(default=True)
    unavailability_dates=models.JSONField(default=list,blank=True)
class Flight(models.Model):
    flight_number=models.CharField(max_length=20,unique=True,primary_key=True)
    departure_airport=models.CharField(max_length=10, blank=False, null=False)
    arrival_airport=models.CharField(max_length=10, blank=False, null=False)
    departure_time=models.DateTimeField(validators=[MaxValueValidator(datetime.now())],default=datetime.now())
    arrival_time=models.DateTimeField(validators=[MinValueValidator(datetime.now())], blank=False, null=False)
    duration_hours=models.DecimalField(max_digits=5,decimal_places=2, blank=False, null=False)
    distance_km=models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=False, null=False)
    altitude_max=models.PositiveIntegerField(validators=[MinValueValidator(0)],default=0)
    status=models.CharField(choices=FlightStatus.choices,default=FlightStatus.SCHEDULED)
    #relationship between flight and aircraft many to one
    aircraft=models.ForeignKey(Aircraft,on_delete=models.SET_NULL,
                                related_name='aircraft_flights',null=True, blank=True)
    #relationship between flight and creaw member many to many
    crew_members=models.ManyToManyField(CrewMember,related_name='flights')