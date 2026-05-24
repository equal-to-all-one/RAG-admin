from django.db import models
from dvadmin.utils.models import CoreModel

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
    document = models.ForeignKey(Document, on_delete=models.CASCADE, verbose_name="所属文档", help_text="所属文档")
    content = models.TextField(verbose_name="文本内容", help_text="文本内容")
    embedding = models.JSONField(null=True, blank=True, verbose_name="向量表示", help_text="向量表示")  # Use JSONField for now, can be changed to vector later
    page_no = models.IntegerField(null=True, blank=True, verbose_name="页码", help_text="页码")
    chunk_index = models.IntegerField(verbose_name="分片序号", help_text="分片序号")

    class Meta:
        db_table = "knowledge_base_chunk"
        verbose_name = "文本块"
        verbose_name_plural = verbose_name
        ordering = ("chunk_index",)
