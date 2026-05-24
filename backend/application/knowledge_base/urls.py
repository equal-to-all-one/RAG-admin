from rest_framework.routers import DefaultRouter
from application.knowledge_base.views import KnowledgeBaseViewSet, DocumentViewSet
from django.urls import path, include

router = DefaultRouter()
router.register(r'knowledge_base', KnowledgeBaseViewSet)
router.register(r'document', DocumentViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
