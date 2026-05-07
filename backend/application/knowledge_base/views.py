from rest_framework import viewsets
from application.knowledge_base.models import KnowledgeBase
from application.knowledge_base.serializers import KnowledgeBaseSerializer
from dvadmin.utils.viewset import CustomModelViewSet

class KnowledgeBaseViewSet(CustomModelViewSet):
    """
    知识库管理
    """
    queryset = KnowledgeBase.objects.all()
    serializer_class = KnowledgeBaseSerializer
    create_serializer_class = KnowledgeBaseSerializer
    update_serializer_class = KnowledgeBaseSerializer
    filter_fields = ['name', 'status']
    search_fields = ['name']
