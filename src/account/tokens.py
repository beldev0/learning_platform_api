from rest_framework_simplejwt.tokens import Token
from datetime import timedelta
from django.contrib.auth import get_user_model
from .models import ActivationTokenTracking
User = get_user_model()


class ActivationToken(Token):
    token_type = 'Activation'
    lifetime = timedelta(minutes=15)

def createInvitation(user=None, id=None):
    if id:
        user = User.objects.get(uid=id)

    token = ActivationToken()
    token['email'] = user.email
    jti = token['jti']
    ActivationTokenTracking.objects.create(jti=jti, user=user)

    return str(token)
 
