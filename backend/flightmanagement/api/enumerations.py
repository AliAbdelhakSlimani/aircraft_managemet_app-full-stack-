from django.db import models

class sexe(models.TextChoices):
    Male = "male"
    Female = "female"
    Other = "other"
class type_of_aircraft(models.TextChoices):
    comm="commercial"
    private="private"
    cargo="cargo"
    military="military"
    other="other"
class status_aircraft(models.TextChoices):
    active="active"
    inactive="inactive"
    maintenance="maintenance"
class sensor_type(models.TextChoices):
    temperature="temperature"
    humidity="humidity"
    pressure="pressure"
    speedometer="speedometer"
    other="other"
class sensor_status(models.TextChoices):
    active="active"
    inactive="inactive"
    maintenance="maintenance"
class role(models.TextChoices):
    pilot="Pilot",
    engineer="Engineer",
    copilot="Copilot",
    hotesse="hotesse"
    steward="steward"
    other="other"
class FlightStatus(models.TextChoices):
    SCHEDULED = 'SCHED', 'Scheduled'
    BOARDING = 'BOARD', 'Boarding'
    IN_FLIGHT = 'INFLT', 'In Flight'
    DELAYED = 'DELAY', 'Delayed'
    CANCELLED = 'CANC', 'Cancelled'
    ARRIVED = 'ARRVD', 'Arrived'
