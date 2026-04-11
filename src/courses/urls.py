from rest_framework.routers import DefaultRouter
from .views import courses_viewset
r = DefaultRouter()

r.register(r'courses', courses_viewset)

urlpatterns = r.urls