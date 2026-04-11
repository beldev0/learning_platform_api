from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, me_serializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from .tokens import ActivationToken
from rest_framework_simplejwt.exceptions import TokenError
from .models import ActivationTokenTracking
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()
# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def createUser(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def verifyAccount(request, token):
    try:
        token = ActivationToken(token)
        jti = token['jti']
        email = token['email']

        user = User.objects.get(email=email)
        user.is_active = True
        user.save()

        tracking_row = ActivationTokenTracking.objects.get(jti=jti)
        if tracking_row.is_active:
            tracking_row.is_active = False
            tracking_row.save()
            refresh = RefreshToken(user)
            return Response({
                "message": "Your account is successfully activated",
                "user": user,
                "tokens": {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
                }, status=status.HTTP_200_OK)
        else :
            return Response({"message": "This token is already used"}, status=status.HTTP_400_BAD_REQUEST)

    except TokenError as e:
        return Response({"error": "This token is invalid"}, status=status.HTTP_400_BAD_REQUEST)
    


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    serializer = me_serializer(request.user)
    return Response(serializer.data)