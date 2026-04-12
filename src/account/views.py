from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, me_serializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from .tokens import ActivationToken
from rest_framework_simplejwt.exceptions import TokenError
from .models import ActivationTokenTracking
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

User = get_user_model()

@extend_schema(
    summary="Créer un utilisateur",
    description="Crée un nouveau compte utilisateur. Un email d'activation sera envoyé.",
    tags=["Authentication"],
    request=UserSerializer,
    responses={
        201: UserSerializer,
        400: OpenApiResponse(description="Données invalides"),
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def createUser(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Activer un compte",
    description="Active le compte utilisateur via le token reçu par email.",
    tags=["Authentication"],
    parameters=[
        OpenApiParameter(
            name="token",
            location=OpenApiParameter.PATH,
            description="Token d'activation reçu par email",
            type=OpenApiTypes.STR,
        )
    ],
    responses={
        200: OpenApiResponse(description="Compte activé avec succès, retourne les tokens JWT"),
        400: OpenApiResponse(description="Token déjà utilisé ou invalide"),
    }
)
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
        else:
            return Response({"message": "This token is already used"}, status=status.HTTP_400_BAD_REQUEST)

    except TokenError as e:
        return Response({"error": "This token is invalid"}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Mon profil",
    description="Retourne les informations de l'utilisateur connecté.",
    tags=["Users"],
    responses={
        200: me_serializer,
        401: OpenApiResponse(description="Non authentifié"),
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    serializer = me_serializer(request.user)
    return Response(serializer.data)


@extend_schema(
    summary="Suspendre un utilisateur",
    description="Suspend le compte d'un utilisateur. Réservé aux admins.",
    tags=["Admin"],
    parameters=[
        OpenApiParameter(
            name="uid",
            location=OpenApiParameter.PATH,
            description="UUID de l'utilisateur à suspendre",
            type=OpenApiTypes.STR,
        )
    ],
    responses={
        200: OpenApiResponse(description="Utilisateur suspendu avec succès"),
        401: OpenApiResponse(description="Non authentifié"),
        403: OpenApiResponse(description="Non autorisé - admin requis"),
        404: OpenApiResponse(description="Utilisateur introuvable"),
    }
)
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def suspend_user(request, uid):
    user = get_object_or_404(User, uid=uid)
    user.is_suspend = True
    user.save()
    return Response({"message": f"{uid} a été suspendu"})


@extend_schema(
    summary="Réactiver un utilisateur",
    description="Lève la suspension d'un utilisateur. Réservé aux admins.",
    tags=["Admin"],
    parameters=[
        OpenApiParameter(
            name="uid",
            location=OpenApiParameter.PATH,
            description="UUID de l'utilisateur à réactiver",
            type=OpenApiTypes.STR,
        )
    ],
    responses={
        200: OpenApiResponse(description="Utilisateur réactivé avec succès"),
        401: OpenApiResponse(description="Non authentifié"),
        403: OpenApiResponse(description="Non autorisé - admin requis"),
        404: OpenApiResponse(description="Utilisateur introuvable"),
    }
)
@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def unsuspend_user(request, uid):
    user = get_object_or_404(User, uid=uid)
    user.is_suspend = False
    user.save()
    return Response({"message": f"{uid} n'est plus suspendu"})


@extend_schema(
    summary="Ajouter un enseignant",
    description="Crée un compte enseignant. Réservé aux admins.",
    tags=["Admin"],
    request=UserSerializer,
    responses={
        201: UserSerializer,
        400: OpenApiResponse(description="Données invalides"),
        401: OpenApiResponse(description="Non authentifié"),
        403: OpenApiResponse(description="Non autorisé - admin requis"),
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def add_teacher(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)