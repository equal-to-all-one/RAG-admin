import os
from rest_framework import status, views
from rest_framework.decorators import action
from django.conf import settings
from application.knowledge_base.chat import ChatAskError, ask_knowledge_base
from application.knowledge_base.embeddings import EmbeddingError
from application.knowledge_base.models import KnowledgeBase, Document, DocumentVersion, IngestJob, Chunk
from application.knowledge_base.retrieval import search_knowledge_base_chunks
from application.knowledge_base.storage import delete_media_files, remove_media_dir
from application.knowledge_base.serializers import (
    ChatAskSerializer,
    KnowledgeBaseSerializer,
    DocumentSerializer,
    IngestJobSerializer,
    DocumentVersionSerializer,
    RetrievalSearchSerializer,
)
from application.knowledge_base.tasks import process_document_async
from dvadmin.utils.json_response import DetailResponse, ErrorResponse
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

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        documents = Document.objects.filter(knowledge_base=instance)
        file_paths = list(documents.values_list("file_path", flat=True))
        file_paths.extend(DocumentVersion.objects.filter(document__knowledge_base=instance).values_list("file_path", flat=True))
        upload_dir = os.path.join(settings.MEDIA_ROOT, "knowledge_base", str(instance.id))

        response = super().destroy(request, *args, **kwargs)
        delete_media_files(file_paths)
        remove_media_dir(upload_dir)
        return response

class DocumentViewSet(CustomModelViewSet):
    """
    文档管理
    """
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    create_serializer_class = DocumentSerializer
    update_serializer_class = DocumentSerializer
    filter_fields = ['knowledge_base', 'status', 'file_name']
    search_fields = ['file_name']

    def destroy(self, request, *args, **kwargs):
        """
        级联删除：删除 Document 时，同时删除 IngestJob、Chunk 等。
        在 Django ORM 的 on_delete=models.CASCADE 约束下数据库层面会级联，
        但如果是 CustomModelViewSet (或者 SoftDelete)，需要确保相关记录被逻辑/物理删除。
        """
        instance = self.get_object()
        # 清理关联的任务和文本块 (在 ORM CASCADE 下是自动的，但如果是物理文件需要主动清理)
        # TODO: 主动清理物理文件
        if instance.file_path and os.path.exists(instance.file_path):
            os.remove(instance.file_path)
            
        versions = DocumentVersion.objects.filter(document=instance)
        for version in versions:
            if version.file_path and os.path.exists(version.file_path):
                os.remove(version.file_path)
                
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['post'])
    def upload(self, request):
        """
        文档上传
        """
        file = request.FILES.get('file')
        kb_id = request.data.get('knowledge_base_id')
        
        if not file:
            return ErrorResponse(msg="No file uploaded.", status=status.HTTP_400_BAD_REQUEST)
            
        if not kb_id:
            return ErrorResponse(msg="knowledge_base_id is required.", status=status.HTTP_400_BAD_REQUEST)
            
        # 大小检验 (50 MB)
        if file.size > 50 * 1024 * 1024:
            return ErrorResponse(msg="File size exceeds 50MB limit.", status=status.HTTP_400_BAD_REQUEST)
            
        # 扩展名检验 (PDF, DOCX, Markdown, TXT)
        allowed_extensions = ['.pdf', '.docx', '.md', '.txt']
        ext = os.path.splitext(file.name)[1].lower()
        if ext not in allowed_extensions:
            return ErrorResponse(
                msg=f"File extension {ext} not allowed. Please upload PDF, DOCX, MD, or TXT files.",
                status=status.HTTP_400_BAD_REQUEST,
            )
            
        # 获取 knowledge_base
        try:
            kb = KnowledgeBase.objects.get(id=kb_id)
        except KnowledgeBase.DoesNotExist:
            return ErrorResponse(msg="Invalid knowledge base ID.", status=status.HTTP_400_BAD_REQUEST)
            
        # 保存文件
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'knowledge_base', str(kb_id))
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.name)
        
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
                
        # 数据库中保存记录
        doc = Document.objects.create(
            knowledge_base=kb,
            file_name=file.name,
            file_type=ext.lstrip('.'),
            file_path=file_path,
            status=1,  # e.g., 1 for uploaded/pending
            creator=request.user
        )
        
        doc_version = DocumentVersion.objects.create(
            document=doc,
            version_no="1.0",
            version_desc="Initial upload",
            file_path=file_path,
            creator=request.user
        )
        
        ingest_job = IngestJob.objects.create(
            document=doc,
            status='pending',
            creator=request.user,
            dept_belong_id=getattr(request.user, 'dept_id', None)
        )
        
        # Queue parsing after the upload transaction creates document, version, and job rows.
        process_document_async.delay(ingest_job.id)
        
        return DetailResponse(data=DocumentSerializer(doc).data, msg="Upload created", status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        """
        获取当前文档的任务处理状态
        """
        instance = self.get_object()
        jobs = IngestJob.objects.filter(document=instance).order_by('-create_datetime')
        # The dashboard reads the newest job first to show the current ingest state.
        return DetailResponse(data=IngestJobSerializer(jobs, many=True).data)

    @action(detail=True, methods=['get'])
    def versions(self, request, pk=None):
        """
        获取文档历史版本列表
        """
        instance = self.get_object()
        versions = DocumentVersion.objects.filter(document=instance).order_by('-create_datetime')
        # Versions are returned newest first so users can inspect the active upload history quickly.
        return DetailResponse(data=DocumentVersionSerializer(versions, many=True).data)


class IngestJobViewSet(CustomModelViewSet):
    """
    Ingestion job monitoring across documents and knowledge bases.
    """
    queryset = IngestJob.objects.select_related('document', 'document__knowledge_base').all()
    serializer_class = IngestJobSerializer
    filter_fields = ['status', 'document']
    search_fields = ['document__file_name', 'error_message']

    def get_queryset(self):
        queryset = super().get_queryset()
        knowledge_base = self.request.query_params.get('knowledge_base')
        file_name = self.request.query_params.get('file_name')
        status_value = self.request.query_params.get('status')
        document = self.request.query_params.get('document')

        if knowledge_base:
            queryset = queryset.filter(document__knowledge_base_id=knowledge_base)
        if document:
            queryset = queryset.filter(document_id=document)
        if status_value:
            queryset = queryset.filter(status=status_value)
        if file_name:
            queryset = queryset.filter(document__file_name__icontains=file_name)
        return queryset.order_by('-create_datetime')


class RetrievalSearchView(views.APIView):
    """
    Semantic chunk retrieval for one knowledge base.
    """

    def post(self, request):
        serializer = RetrievalSearchSerializer(data=request.data)
        if not serializer.is_valid():
            return ErrorResponse(data=serializer.errors, msg="Invalid retrieval request.", status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        try:
            results = search_knowledge_base_chunks(
                knowledge_base_id=data["knowledge_base_id"],
                query=data["query"],
                top_k=data["top_k"],
            )
        except EmbeddingError as exc:
            return ErrorResponse(msg=str(exc), status=status.HTTP_502_BAD_GATEWAY)
        except Exception as exc:
            return ErrorResponse(msg=f"Retrieval search failed: {exc}", status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return DetailResponse(data=[result.__dict__ for result in results])


class ChatAskView(views.APIView):
    """
    Grounded Q&A over retrieved knowledge-base chunks.
    """

    def post(self, request):
        serializer = ChatAskSerializer(data=request.data)
        if not serializer.is_valid():
            return ErrorResponse(data=serializer.errors, msg="Invalid chat request.", status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        try:
            result = ask_knowledge_base(
                user=request.user,
                knowledge_base_id=data["knowledge_base_id"],
                question=data["question"],
                top_k=data["top_k"],
                conversation_id=data.get("conversation_id"),
            )
        except (ChatAskError, EmbeddingError) as exc:
            return ErrorResponse(
                data={
                    "conversation_id": getattr(exc, "conversation_id", None),
                    "assistant_message_id": getattr(exc, "assistant_message_id", None),
                },
                msg=str(exc),
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception as exc:
            return ErrorResponse(msg=f"Chat ask failed: {exc}", status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return DetailResponse(data=result.__dict__)
