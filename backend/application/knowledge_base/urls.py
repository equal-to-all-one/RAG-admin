from rest_framework.routers import DefaultRouter
from application.knowledge_base.views import KnowledgeBaseViewSet
from django.urls import path, include

router = DefaultRouter()
router.register(r'knowledge_base', KnowledgeBaseViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
