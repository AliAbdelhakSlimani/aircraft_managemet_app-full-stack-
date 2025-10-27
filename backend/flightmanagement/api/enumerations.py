from django.db import models

class sexe(models.TextChoices):
    homme = "M" , "Male"
    femme = "F" , "Female"
    