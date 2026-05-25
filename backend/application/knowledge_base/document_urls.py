from django.urls import include, path
from rest_framework.routers import DefaultRouter

from application.knowledge_base.views import DocumentViewSet

router = DefaultRouter()
router.register(r'', DocumentViewSet, basename='document')

urlpatterns = [
    path('', include(router.urls)),
]
