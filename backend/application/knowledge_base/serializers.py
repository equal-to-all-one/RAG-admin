from rest_framework import serializers
from application.knowledge_base.models import KnowledgeBase, Document, DocumentVersion, IngestJob, Chunk
from dvadmin.utils.serializers import CustomModelSerializer

class KnowledgeBaseSerializer(CustomModelSerializer):
    class Meta:
        model = KnowledgeBase
        fields = '__all__'

class DocumentSerializer(CustomModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'

class DocumentVersionSerializer(CustomModelSerializer):
    class Meta:
        model = DocumentVersion
        fields = '__all__'

class IngestJobSerializer(CustomModelSerializer):
    class Meta:
        model = IngestJob
        fields = '__all__'

class ChunkSerializer(CustomModelSerializer):
    class Meta:
        model = Chunk
        fields = '__all__'
