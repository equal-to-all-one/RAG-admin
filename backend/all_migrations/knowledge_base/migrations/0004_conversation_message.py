from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('knowledge_base', '0003_chunk_embedding_vector'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Conversation',
            fields=[
                ('id', models.BigAutoField(help_text='Id', primary_key=True, serialize=False, verbose_name='Id')),
                ('description', models.CharField(blank=True, help_text='描述', max_length=255, null=True, verbose_name='描述')),
                ('modifier', models.CharField(blank=True, help_text='修改人', max_length=255, null=True, verbose_name='修改人')),
                ('dept_belong_id', models.CharField(blank=True, help_text='数据归属部门', max_length=255, null=True, verbose_name='数据归属部门')),
                ('update_datetime', models.DateTimeField(auto_now=True, help_text='修改时间', null=True, verbose_name='修改时间')),
                ('create_datetime', models.DateTimeField(auto_now_add=True, help_text='创建时间', null=True, verbose_name='创建时间')),
                ('title', models.CharField(help_text='标题', max_length=255, verbose_name='标题')),
                ('provider', models.CharField(blank=True, help_text='提供商', max_length=50, null=True, verbose_name='提供商')),
                ('model', models.CharField(blank=True, help_text='模型', max_length=255, null=True, verbose_name='模型')),
                ('creator', models.ForeignKey(db_constraint=False, help_text='创建人', null=True, on_delete=django.db.models.deletion.SET_NULL, related_query_name='creator_query', to=settings.AUTH_USER_MODEL, verbose_name='创建人')),
                ('knowledge_base', models.ForeignKey(help_text='知识库', on_delete=django.db.models.deletion.CASCADE, to='knowledge_base.knowledgebase', verbose_name='知识库')),
            ],
            options={
                'verbose_name': '对话',
                'verbose_name_plural': '对话',
                'db_table': 'knowledge_base_conversation',
                'ordering': ('-update_datetime',),
            },
        ),
        migrations.CreateModel(
            name='Message',
            fields=[
                ('id', models.BigAutoField(help_text='Id', primary_key=True, serialize=False, verbose_name='Id')),
                ('description', models.CharField(blank=True, help_text='描述', max_length=255, null=True, verbose_name='描述')),
                ('modifier', models.CharField(blank=True, help_text='修改人', max_length=255, null=True, verbose_name='修改人')),
                ('dept_belong_id', models.CharField(blank=True, help_text='数据归属部门', max_length=255, null=True, verbose_name='数据归属部门')),
                ('update_datetime', models.DateTimeField(auto_now=True, help_text='修改时间', null=True, verbose_name='修改时间')),
                ('create_datetime', models.DateTimeField(auto_now_add=True, help_text='创建时间', null=True, verbose_name='创建时间')),
                ('role', models.CharField(choices=[('user', 'User'), ('assistant', 'Assistant')], help_text='角色', max_length=20, verbose_name='角色')),
                ('content', models.TextField(help_text='内容', verbose_name='内容')),
                ('citations', models.JSONField(blank=True, default=list, help_text='引用', verbose_name='引用')),
                ('provider', models.CharField(blank=True, help_text='提供商', max_length=50, null=True, verbose_name='提供商')),
                ('model', models.CharField(blank=True, help_text='模型', max_length=255, null=True, verbose_name='模型')),
                ('status', models.CharField(choices=[('completed', 'Completed'), ('failed', 'Failed')], default='completed', help_text='状态', max_length=20, verbose_name='状态')),
                ('error_message', models.TextField(blank=True, help_text='错误信息', null=True, verbose_name='错误信息')),
                ('prompt_tokens', models.IntegerField(blank=True, help_text='提示词Token', null=True, verbose_name='提示词Token')),
                ('completion_tokens', models.IntegerField(blank=True, help_text='回答Token', null=True, verbose_name='回答Token')),
                ('total_tokens', models.IntegerField(blank=True, help_text='总Token', null=True, verbose_name='总Token')),
                ('conversation', models.ForeignKey(help_text='对话', on_delete=django.db.models.deletion.CASCADE, related_name='messages', to='knowledge_base.conversation', verbose_name='对话')),
                ('creator', models.ForeignKey(db_constraint=False, help_text='创建人', null=True, on_delete=django.db.models.deletion.SET_NULL, related_query_name='creator_query', to=settings.AUTH_USER_MODEL, verbose_name='创建人')),
            ],
            options={
                'verbose_name': '消息',
                'verbose_name_plural': '消息',
                'db_table': 'knowledge_base_message',
                'ordering': ('create_datetime',),
            },
        ),
    ]
