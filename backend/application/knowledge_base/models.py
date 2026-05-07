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
