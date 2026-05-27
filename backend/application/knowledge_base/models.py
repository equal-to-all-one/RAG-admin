from django.db import models
from django.utils import timezone
from dvadmin.utils.models import CoreModel

try:
    from pgvector.django import VectorField
except ImportError:
    VectorField = None

class KnowledgeBase(CoreModel):
    name = models.CharField(max_length=255, verbose_name="知识库名称", help_text="知识库名称")
    description = models.TextField(null=True, blank=True, verbose_name="描述", help_text="描述")
    visibility = models.IntegerField(default=1, verbose_name="可见范围", help_text="可见范围")
    status = models.IntegerField(default=1, verbose_name="状态", help_text="状态")

    class Meta:
        db_table = "knowledge_base"
        verbose_name = "知识库"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)

class Document(CoreModel):
    knowledge_base = models.ForeignKey(KnowledgeBase, on_delete=models.CASCADE, verbose_name="所属知识库", help_text="所属知识库")
    file_name = models.CharField(max_length=255, verbose_name="文件名", help_text="文件名")
    file_type = models.CharField(max_length=50, verbose_name="文件类型", help_text="文件类型")
    file_path = models.CharField(max_length=500, verbose_name="存储路径", help_text="存储路径")
    status = models.IntegerField(default=1, verbose_name="文档状态", help_text="文档状态")

    class Meta:
        db_table = "knowledge_base_document"
        verbose_name = "文档"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)

class DocumentVersion(CoreModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, verbose_name="所属文档", help_text="所属文档")
    version_no = models.CharField(max_length=50, verbose_name="版本号", help_text="版本号")
    version_desc = models.TextField(null=True, blank=True, verbose_name="版本说明", help_text="版本说明")
    file_path = models.CharField(max_length=500, verbose_name="版本文件存储路径", help_text="版本文件存储路径")

    class Meta:
        db_table = "knowledge_base_document_version"
        verbose_name = "文档版本"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)

class IngestJob(CoreModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, verbose_name="关联文档", help_text="关联文档")
    status = models.CharField(max_length=50, default="pending", verbose_name="任务状态", help_text="任务状态")
    started_at = models.DateTimeField(null=True, blank=True, verbose_name="开始时间", help_text="开始时间")
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name="结束时间", help_text="结束时间")
    error_message = models.TextField(null=True, blank=True, verbose_name="错误信息", help_text="错误信息")

    class Meta:
        db_table = "knowledge_base_ingest_job"
        verbose_name = "解析任务"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)

class Chunk(CoreModel):
    EMBEDDING_STATUS_CHOICES = (
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    )

    document = models.ForeignKey(Document, on_delete=models.CASCADE, verbose_name="所属文档", help_text="所属文档")
    content = models.TextField(verbose_name="文本内容", help_text="文本内容")
    embedding = models.JSONField(null=True, blank=True, verbose_name="向量表示", help_text="向量表示")
    if VectorField:
        embedding_vector = VectorField(dimensions=1024, null=True, blank=True, verbose_name="向量表示", help_text="向量表示")
    else:
        embedding_vector = models.JSONField(null=True, blank=True, verbose_name="向量表示", help_text="向量表示")
    embedding_status = models.CharField(
        max_length=50,
        choices=EMBEDDING_STATUS_CHOICES,
        default="pending",
        verbose_name="向量状态",
        help_text="向量状态",
    )
    embedding_error = models.TextField(null=True, blank=True, verbose_name="向量错误", help_text="向量错误")
    embedding_model = models.CharField(max_length=255, null=True, blank=True, verbose_name="向量模型", help_text="向量模型")
    embedding_dimension = models.IntegerField(null=True, blank=True, verbose_name="向量维度", help_text="向量维度")
    embedded_at = models.DateTimeField(null=True, blank=True, verbose_name="向量生成时间", help_text="向量生成时间")
    page_no = models.IntegerField(null=True, blank=True, verbose_name="页码", help_text="页码")
    chunk_index = models.IntegerField(verbose_name="分片序号", help_text="分片序号")

    def mark_embedding_completed(self, vector, model_name):
        # Keep the JSON field as a temporary compatibility copy while pgvector is the retrieval source of truth.
        self.embedding_vector = vector
        self.embedding = vector
        self.embedding_model = model_name
        self.embedding_dimension = len(vector)
        self.embedding_status = "completed"
        self.embedding_error = ""
        self.embedded_at = timezone.now()

    class Meta:
        db_table = "knowledge_base_chunk"
        verbose_name = "文本块"
        verbose_name_plural = verbose_name
        ordering = ("chunk_index",)


class Conversation(CoreModel):
    knowledge_base = models.ForeignKey(KnowledgeBase, on_delete=models.CASCADE, verbose_name="知识库", help_text="知识库")
    title = models.CharField(max_length=255, verbose_name="标题", help_text="标题")
    provider = models.CharField(max_length=50, null=True, blank=True, verbose_name="提供商", help_text="提供商")
    model = models.CharField(max_length=255, null=True, blank=True, verbose_name="模型", help_text="模型")

    class Meta:
        db_table = "knowledge_base_conversation"
        verbose_name = "对话"
        verbose_name_plural = verbose_name
        ordering = ("-update_datetime",)


class Message(CoreModel):
    ROLE_CHOICES = (
        ("user", "User"),
        ("assistant", "Assistant"),
    )
    STATUS_CHOICES = (
        ("completed", "Completed"),
        ("failed", "Failed"),
    )

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages", verbose_name="对话", help_text="对话")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name="角色", help_text="角色")
    content = models.TextField(verbose_name="内容", help_text="内容")
    citations = models.JSONField(default=list, blank=True, verbose_name="引用", help_text="引用")
    provider = models.CharField(max_length=50, null=True, blank=True, verbose_name="提供商", help_text="提供商")
    model = models.CharField(max_length=255, null=True, blank=True, verbose_name="模型", help_text="模型")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed", verbose_name="状态", help_text="状态")
    error_message = models.TextField(null=True, blank=True, verbose_name="错误信息", help_text="错误信息")
    prompt_tokens = models.IntegerField(null=True, blank=True, verbose_name="提示词Token", help_text="提示词Token")
    completion_tokens = models.IntegerField(null=True, blank=True, verbose_name="回答Token", help_text="回答Token")
    total_tokens = models.IntegerField(null=True, blank=True, verbose_name="总Token", help_text="总Token")

    class Meta:
        db_table = "knowledge_base_message"
        verbose_name = "消息"
        verbose_name_plural = verbose_name
        ordering = ("create_datetime",)
