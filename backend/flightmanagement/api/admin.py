from django.contrib import admin
from .models import Client, Aircraft, Sensor, Certification, CrewMember, Flight, FlightCrewMember,certificationCrewMember
# Register your models here.
admin.site.register(Client)
admin.site.register(Aircraft)
admin.site.register(Sensor)
admin.site.register(Certification)
admin.site.register(CrewMember)
admin.site.register(Flight)
admin.site.register(FlightCrewMember)
admin.site.register(certificationCrewMember)