from django.db import models
from django.contrib.auth import get_user_model
import uuid
User =  get_user_model()

def rename_file(instance, filename):
    ext = filename.split('.')[-1].lower()
    return f"courses/{uuid.uuid4().hex}.{ext}"

# Create your models here.
class Course(models.Model):
    title = models.CharField(max_length=255)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE) 
    created_at = models.DateField(auto_now_add=True)
    cover = models.ImageField(upload_to=rename_file)