from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse
from .permission import IsOwner
from .models import Course
from .serializers import *

@extend_schema_view(
    list=extend_schema(
        summary="Liste tous les cours",
        description="Retourne la liste de tous les cours. Accessible uniquement aux utilisateurs authentifiés.",
        tags=["Courses"],
        responses={
            200: course_serializer_read,
            401: OpenApiResponse(description="Non authentifié"),
        }
    ),
    retrieve=extend_schema(
        summary="Détail d'un cours",
        description="Retourne les détails d'un cours spécifique.",
        tags=["Courses"],
        responses={
            200: course_serializer_read,
            401: OpenApiResponse(description="Non authentifié"),
            404: OpenApiResponse(description="Cours introuvable"),
        }
    ),
    create=extend_schema(
        summary="Créer un cours",
        description="Crée un nouveau cours. L'utilisateur doit être authentifié.",
        tags=["Courses"],
        request=course_serializer_write,
        responses={
            201: course_serializer_read,
            400: OpenApiResponse(description="Données invalides"),
            401: OpenApiResponse(description="Non authentifié"),
        }
    ),
    update=extend_schema(
        summary="Modifier un cours",
        description="Modifie un cours existant. Réservé au propriétaire du cours.",
        tags=["Courses"],
        request=course_serializer_write,
        responses={
            200: course_serializer_read,
            400: OpenApiResponse(description="Données invalides"),
            401: OpenApiResponse(description="Non authentifié"),
            403: OpenApiResponse(description="Non autorisé - vous n'êtes pas le propriétaire"),
            404: OpenApiResponse(description="Cours introuvable"),
        }
    ),
    partial_update=extend_schema(
        summary="Modifier partiellement un cours",
        description="Modifie partiellement un cours existant. Réservé au propriétaire du cours.",
        tags=["Courses"],
        request=course_serializer_write,
        responses={
            200: course_serializer_read,
            400: OpenApiResponse(description="Données invalides"),
            401: OpenApiResponse(description="Non authentifié"),
            403: OpenApiResponse(description="Non autorisé - vous n'êtes pas le propriétaire"),
            404: OpenApiResponse(description="Cours introuvable"),
        }
    ),
    destroy=extend_schema(
        summary="Supprimer un cours",
        description="Supprime un cours. Réservé au propriétaire du cours.",
        tags=["Courses"],
        responses={
            204: OpenApiResponse(description="Cours supprimé avec succès"),
            401: OpenApiResponse(description="Non authentifié"),
            403: OpenApiResponse(description="Non autorisé - vous n'êtes pas le propriétaire"),
            404: OpenApiResponse(description="Cours introuvable"),
        }
    ),
)
class courses_viewset(ModelViewSet):
    queryset = Course.objects.all()
    permission_classes = [IsAuthenticated, IsOwner]

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return course_serializer_read
        return course_serializer_write