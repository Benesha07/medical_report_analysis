from rest_framework import viewsets, permissions, filters
from .models import MedicalKnowledge
from .serializers import MedicalKnowledgeSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_authenticated and getattr(request.user, "is_admin", False)


class MedicalKnowledgeViewSet(viewsets.ModelViewSet):
    """
    GET (list/retrieve) — any logged-in user, used by the extraction engine
    and the "What is X?" chatbot lookups.
    POST/PUT/PATCH/DELETE — admins only, used by the Admin > Knowledge Base screen.
    """
    queryset = MedicalKnowledge.objects.all()
    serializer_class = MedicalKnowledgeSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["test_name", "category"]
