from django.urls import path
from .views import *

urlpatterns =  [
    path('auth/register/', createUser),
    path('auth/verify/<str:token>/', verifyAccount),
]