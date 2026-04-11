from django.db import models
from django.contrib.auth import get_user_model

User =  get_user_model()
# Create your models here.
class Course(models.Model):
    title = models.CharField(max_length=255)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE) 
    created_at = models.DateField(auto_now_add=True)