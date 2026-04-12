from rest_framework import serializers
from account.serializers import me_serializer
from .models import Course

class course_serializer_read(serializers.ModelSerializer):
    teacher = me_serializer()
    class Meta :
        model = Course
        fields = ['id', 'title', 'teacher', 'created_at', 'cover']

class course_serializer_write(serializers.ModelSerializer):
    class Meta :
        model = Course
        fields = ['title', 'teacher', 'cover']
