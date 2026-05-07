from rest_framework import serializers
from application.knowledge_base.models import KnowledgeBase
from dvadmin.utils.serializers import CustomModelSerializer

class KnowledgeBaseSerializer(CustomModelSerializer):
    class Meta:
        model = KnowledgeBase
        fields = '__all__'
