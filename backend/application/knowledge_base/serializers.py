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
    document_file_name = serializers.CharField(source='document.file_name', read_only=True)
    document_file_type = serializers.CharField(source='document.file_type', read_only=True)
    knowledge_base = serializers.IntegerField(source='document.knowledge_base_id', read_only=True)

    class Meta:
        model = IngestJob
        fields = '__all__'

class ChunkSerializer(CustomModelSerializer):
    class Meta:
        model = Chunk
        fields = '__all__'


class RetrievalSearchSerializer(serializers.Serializer):
    knowledge_base_id = serializers.IntegerField(required=True)
    query = serializers.CharField(required=True, allow_blank=False, trim_whitespace=True)
    top_k = serializers.IntegerField(required=False, default=5, min_value=1)

    def validate_knowledge_base_id(self, value):
        if not KnowledgeBase.objects.filter(id=value).exists():
            raise serializers.ValidationError("Invalid knowledge base ID.")
        return value

    def validate_top_k(self, value):
        from django.conf import settings

        max_top_k = getattr(settings, "RETRIEVAL_TOP_K_MAX", 20)
        if value > max_top_k:
            raise serializers.ValidationError(f"top_k must be less than or equal to {max_top_k}.")
        return value
