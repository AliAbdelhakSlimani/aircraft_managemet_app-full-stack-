from django.db import models

class sexe(models.TextChoices):
    Male = "male"
    Female = "female"
    Other = "other"
    