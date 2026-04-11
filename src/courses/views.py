from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .permission import IsOwner
from .models import Course
from .serializers import *
# Create your views here.

class courses_viewset(ModelViewSet):
    queryset = Course.objects.all()
    permission_classes = [IsAuthenticated ,IsOwner]

    def get_serializer_class(self):
        if self.request.method in ['list', 'retrieve'] :
            return course_serializer_read
        return course_serializer_write