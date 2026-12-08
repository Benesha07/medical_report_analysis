from rest_framework.routers import DefaultRouter
from .views import MedicalKnowledgeViewSet

router = DefaultRouter()
router.register("", MedicalKnowledgeViewSet, basename="knowledge")

urlpatterns = router.urls
