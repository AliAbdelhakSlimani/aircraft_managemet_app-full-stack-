from django.db import models
from django.contrib.auth.models import AbstractUser
from .enumerations import sexe

#lorsque je herite de AbstractUser il y'a plusieurs choses que se fait par exemples il y'a des champs qui se générent auto comme Mail alors soyez prudent dans la nomination
#il y'a aussi le champ de password qui se génére auto et détécte le champs password en la requete
#la fonction save permet de hacher le mot de passe s'il n'est pas
class Client(AbstractUser):
    name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    username = models.CharField(max_length=150, unique=True)  # Ensure username is unique
    phone_number = models.IntegerField(null=True, blank=True)  # Renamed for consistency
    email = models.EmailField(unique=True)  # Renamed from Email to email to avoid conflict
    registration = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='profile_images/', )
    sexe = models.CharField(choices=sexe.choices, max_length=1)

    def save(self, *args, **kwargs):
        
        if self.password and not self.password.startswith(('pbkdf2_sha256$', 'argon2$', 'bcrypt$')):
            self.set_password(self.password)
        super().save(*args, **kwargs)

