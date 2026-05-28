import os
import shutil
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from application.knowledge_base.embeddings import (
    EmbeddingError,
    FakeEmbeddingProvider,
    OpenAICompatibleEmbeddingProvider,
    EmbeddingDimensionError,
    EmbeddingStorageDimensionError,
    get_embedding_provider,
    validate_storage_dimension,
    validate_embedding_dimensions,
)
from application.knowledge_base.chat_providers import ChatProviderError
from application.knowledge_base.models import Chunk, Conversation, Document, DocumentVersion, IngestJob, KnowledgeBase, Message
from application.knowledge_base.storage import resolve_media_path
from application.knowledge_base.tasks import embed_document_chunks_async, process_document_async


class DocumentUploadApiTests(APITestCase):
    def setUp(self):
        self.media_root = tempfile.mkdtemp()
        self.user = get_user_model().objects.create(
            username="upload-tester",
            name="Upload Tester",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)
        self.client.defaults["HTTP_USER_AGENT"] = "RAGAdminUploadApiTests/1.0"
        self.knowledge_base = KnowledgeBase.objects.create(
            name="Upload Test KB",
            description="Knowledge base used by upload API regression tests.",
            creator=self.user,
        )

    def tearDown(self):
        shutil.rmtree(self.media_root, ignore_errors=True)

    def _run_upload_task_inline(self, job_id):
        # Keep API tests deterministic without requiring a live Celery worker.
        return process_document_async.apply(args=(job_id,))

    def test_upload_txt_creates_document_job_version_and_chunks(self):
        with override_settings(MEDIA_ROOT=self.media_root):
            upload = SimpleUploadedFile(
                "upload-test.txt",
                b"First paragraph for ingestion.\n\nSecond paragraph for chunking.",
                content_type="text/plain",
            )

            with patch("application.knowledge_base.views.process_document_async.delay", side_effect=self._run_upload_task_inline) as delay_mock, patch(
                "application.knowledge_base.tasks.embed_document_chunks_async.delay"
            ):
                response = self.client.post(
                    "/api/documents/upload/",
                    {"knowledge_base_id": self.knowledge_base.id, "file": upload},
                    format="multipart",
                )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], 2000)
        self.assertEqual(response.data["data"]["file_name"], "upload-test.txt")
        delay_mock.assert_called_once()

        document = Document.objects.get(file_name="upload-test.txt")
        job = IngestJob.objects.get(document=document)
        self.assertEqual(job.status, "completed")
        self.assertTrue(DocumentVersion.objects.filter(document=document).exists())
        self.assertGreaterEqual(Chunk.objects.filter(document=document).count(), 1)

    def test_status_and_versions_return_dvadmin_envelopes(self):
        document = Document.objects.create(
            knowledge_base=self.knowledge_base,
            file_name="envelope.txt",
            file_type="txt",
            file_path="knowledge_base/envelope.txt",
            creator=self.user,
        )
        IngestJob.objects.create(document=document, status="completed", creator=self.user)
        DocumentVersion.objects.create(
            document=document,
            version_no="1.0",
            version_desc="Initial upload",
            file_path="knowledge_base/envelope.txt",
            creator=self.user,
        )

        status_response = self.client.get(f"/api/documents/{document.id}/status/")
        versions_response = self.client.get(f"/api/documents/{document.id}/versions/")

        self.assertEqual(status_response.status_code, status.HTTP_200_OK)
        self.assertEqual(status_response.data["code"], 2000)
        self.assertEqual(status_response.data["data"][0]["status"], "completed")
        self.assertEqual(versions_response.status_code, status.HTTP_200_OK)
        self.assertEqual(versions_response.data["code"], 2000)
        self.assertEqual(versions_response.data["data"][0]["version_no"], "1.0")

    def test_upload_rejects_unsupported_extension_with_error_envelope(self):
        upload = SimpleUploadedFile(
            "unsupported.exe",
            b"not a supported document",
            content_type="application/octet-stream",
        )

        response = self.client.post(
            "/api/documents/upload/",
            {"knowledge_base_id": self.knowledge_base.id, "file": upload},
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 400)
        self.assertIn("not allowed", response.data["msg"])


class KnowledgeBaseDeletionCleanupTests(APITestCase):
    def setUp(self):
        self.media_root = tempfile.mkdtemp()
        self.user = get_user_model().objects.create(
            username="kb-delete-tester",
            name="KB Delete Tester",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)
        self.client.defaults["HTTP_USER_AGENT"] = "RAGAdminKnowledgeBaseDeleteTests/1.0"

    def tearDown(self):
        shutil.rmtree(self.media_root, ignore_errors=True)

    def test_delete_knowledge_base_removes_descendants_and_uploaded_media(self):
        knowledge_base = KnowledgeBase.objects.create(name="Delete Cleanup KB", creator=self.user)
        upload_dir = os.path.join(self.media_root, "knowledge_base", str(knowledge_base.id))
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, "cleanup.txt")
        with open(file_path, "w", encoding="utf-8") as handle:
            handle.write("delete cleanup test")
        with open(os.path.join(upload_dir, "older-orphan.txt"), "w", encoding="utf-8") as handle:
            handle.write("file left by previous delete behavior")
        stored_file_path = os.path.join("knowledge_base", str(knowledge_base.id), "cleanup.txt")

        document = Document.objects.create(
            knowledge_base=knowledge_base,
            file_name="cleanup.txt",
            file_type="txt",
            file_path=stored_file_path,
            creator=self.user,
        )
        # Initial versions currently share the same stored file path as their parent document.
        DocumentVersion.objects.create(
            document=document,
            version_no="1.0",
            version_desc="Initial upload",
            file_path=stored_file_path,
            creator=self.user,
        )
        IngestJob.objects.create(document=document, status="completed", creator=self.user)
        Chunk.objects.create(document=document, content="cleanup chunk", chunk_index=0, creator=self.user)
        conversation = Conversation.objects.create(
            knowledge_base=knowledge_base,
            title="Cleanup chat",
            creator=self.user,
        )
        Message.objects.create(conversation=conversation, role="user", content="cleanup?", creator=self.user)

        with override_settings(MEDIA_ROOT=self.media_root):
            response = self.client.delete(f"/api/knowledge_base/{knowledge_base.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(KnowledgeBase.objects.filter(id=knowledge_base.id).exists())
        self.assertFalse(Document.objects.filter(id=document.id).exists())
        self.assertFalse(DocumentVersion.objects.filter(document_id=document.id).exists())
        self.assertFalse(IngestJob.objects.filter(document_id=document.id).exists())
        self.assertFalse(Chunk.objects.filter(document_id=document.id).exists())
        self.assertFalse(Conversation.objects.filter(id=conversation.id).exists())
        self.assertFalse(Message.objects.filter(conversation_id=conversation.id).exists())
        self.assertFalse(os.path.exists(file_path))
        self.assertFalse(os.path.exists(upload_dir))


class KnowledgeBaseStoragePathTests(APITestCase):
    def test_resolve_media_path_accepts_media_prefixed_and_media_relative_paths(self):
        media_root = tempfile.mkdtemp()
        try:
            with override_settings(MEDIA_ROOT=media_root):
                self.assertEqual(
                    resolve_media_path(os.path.join("knowledge_base", "1", "doc.txt")),
                    os.path.join(media_root, "knowledge_base", "1", "doc.txt"),
                )

            relative_media_root = "media"
            with override_settings(MEDIA_ROOT=relative_media_root):
                media_root_abs = os.path.abspath(relative_media_root)
                self.assertEqual(
                    resolve_media_path(os.path.join("media", "knowledge_base", "1", "doc.txt")),
                    os.path.join(media_root_abs, "knowledge_base", "1", "doc.txt"),
                )
        finally:
            shutil.rmtree(media_root, ignore_errors=True)


class IngestJobMonitoringApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(
            username="job-monitor",
            name="Job Monitor",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)
        self.client.defaults["HTTP_USER_AGENT"] = "RAGAdminIngestJobTests/1.0"
        self.knowledge_base = KnowledgeBase.objects.create(name="Monitored KB", creator=self.user)
        self.other_knowledge_base = KnowledgeBase.objects.create(name="Other KB", creator=self.user)
        self.document = Document.objects.create(
            knowledge_base=self.knowledge_base,
            file_name="policy-guide.txt",
            file_type="txt",
            file_path="knowledge_base/policy-guide.txt",
            creator=self.user,
        )
        self.other_document = Document.objects.create(
            knowledge_base=self.other_knowledge_base,
            file_name="other.txt",
            file_type="txt",
            file_path="knowledge_base/other.txt",
            creator=self.user,
        )
        IngestJob.objects.create(document=self.document, status="failed", error_message="parse failed", creator=self.user)
        IngestJob.objects.create(document=self.document, status="completed", creator=self.user)
        IngestJob.objects.create(document=self.other_document, status="failed", creator=self.user)

    def test_ingest_jobs_filter_by_knowledge_base_and_include_document_context(self):
        response = self.client.get(f"/api/ingest_jobs/?knowledge_base={self.knowledge_base.id}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 2000)
        self.assertEqual(response.data["total"], 2)
        self.assertEqual({row["document_file_name"] for row in response.data["data"]}, {"policy-guide.txt"})
        self.assertEqual(response.data["data"][0]["knowledge_base"], self.knowledge_base.id)

    def test_ingest_jobs_filter_by_status_and_file_name(self):
        response = self.client.get(
            f"/api/ingest_jobs/?knowledge_base={self.knowledge_base.id}&status=failed&file_name=policy"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 2000)
        self.assertEqual(response.data["total"], 1)
        self.assertEqual(response.data["data"][0]["status"], "failed")
        self.assertEqual(response.data["data"][0]["error_message"], "parse failed")


class EmbeddingPipelineTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(
            username="embedding-tester",
            name="Embedding Tester",
            is_staff=True,
            is_superuser=True,
        )
        self.knowledge_base = KnowledgeBase.objects.create(name="Embedding KB", creator=self.user)
        self.document = Document.objects.create(
            knowledge_base=self.knowledge_base,
            file_name="embedding.txt",
            file_type="txt",
            file_path="knowledge_base/embedding.txt",
            creator=self.user,
        )

    def test_fake_provider_is_deterministic_and_dimensioned(self):
        provider = FakeEmbeddingProvider(dimension=4)

        first = provider.embed_texts(["same text"])[0]
        second = provider.embed_texts(["same text"])[0]

        self.assertEqual(first, second)
        self.assertEqual(len(first), 4)

    def test_dimension_validation_rejects_wrong_size(self):
        with self.assertRaises(EmbeddingDimensionError):
            validate_embedding_dimensions([[0.1, 0.2]], expected_dimension=3)

    def test_storage_dimension_validation_rejects_migration_mismatch(self):
        with self.assertRaises(EmbeddingStorageDimensionError):
            validate_storage_dimension(expected_dimension=768, storage_dimension=1024)

    @override_settings(
        EMBEDDING_PROVIDER="dashscope",
        EMBEDDING_DASHSCOPE_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1",
        EMBEDDING_DASHSCOPE_API_KEY="test-key",
        EMBEDDING_MODEL="text-embedding-v4",
        EMBEDDING_DIMENSION=1024,
        EMBEDDING_TIMEOUT=30,
    )
    def test_dashscope_provider_uses_openai_compatible_adapter(self):
        provider = get_embedding_provider()

        self.assertIsInstance(provider, OpenAICompatibleEmbeddingProvider)
        self.assertEqual(provider.api_base_url, "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.assertEqual(provider.model, "text-embedding-v4")
        self.assertEqual(provider.dimension, 1024)

    @override_settings(
        EMBEDDING_PROVIDER="fake",
        EMBEDDING_MODEL="fake-test-model",
        EMBEDDING_DIMENSION=1024,
        EMBEDDING_VECTOR_STORAGE_DIMENSION=1024,
        EMBEDDING_BATCH_SIZE=2,
    )
    def test_embedding_task_saves_vectors_and_status(self):
        Chunk.objects.create(document=self.document, content="Alpha text", chunk_index=0, creator=self.user)
        Chunk.objects.create(document=self.document, content="Beta text", chunk_index=1, creator=self.user)

        result = embed_document_chunks_async.apply(args=(self.document.id,))

        self.assertTrue(result.successful())
        chunks = list(Chunk.objects.filter(document=self.document).order_by("chunk_index"))
        self.assertEqual([chunk.embedding_status for chunk in chunks], ["completed", "completed"])
        self.assertEqual([chunk.embedding_model for chunk in chunks], ["fake-test-model", "fake-test-model"])
        self.assertEqual([chunk.embedding_dimension for chunk in chunks], [1024, 1024])
        self.assertEqual(len(chunks[0].embedding), 1024)
        self.assertIsNotNone(chunks[0].embedding_vector)

    @override_settings(
        EMBEDDING_PROVIDER="fake",
        EMBEDDING_MODEL="fake-test-model",
        EMBEDDING_DIMENSION=5,
        EMBEDDING_VECTOR_STORAGE_DIMENSION=1024,
        EMBEDDING_BATCH_SIZE=1,
    )
    def test_embedding_task_records_dimension_failure(self):
        chunk = Chunk.objects.create(document=self.document, content="Failure text", chunk_index=0, creator=self.user)

        with patch("application.knowledge_base.tasks.get_embedding_provider") as provider_factory:
            provider_factory.return_value.embed_texts.return_value = [[0.1, 0.2]]
            result = embed_document_chunks_async.apply(args=(self.document.id,))

        chunk.refresh_from_db()
        self.assertTrue(result.successful())
        self.assertEqual(chunk.embedding_status, "failed")
        self.assertIn("does not match pgvector storage dimension", chunk.embedding_error)


@override_settings(
    EMBEDDING_PROVIDER="fake",
    EMBEDDING_MODEL="fake-test-model",
    EMBEDDING_DIMENSION=1024,
    EMBEDDING_VECTOR_STORAGE_DIMENSION=1024,
    RETRIEVAL_TOP_K_MAX=20,
)
class RetrievalSearchApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(
            username="retrieval-tester",
            name="Retrieval Tester",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)
        self.client.defaults["HTTP_USER_AGENT"] = "RAGAdminRetrievalTests/1.0"
        self.knowledge_base = KnowledgeBase.objects.create(name="Retrieval KB", creator=self.user)
        self.other_knowledge_base = KnowledgeBase.objects.create(name="Other Retrieval KB", creator=self.user)
        self.document = Document.objects.create(
            knowledge_base=self.knowledge_base,
            file_name="retrieval.txt",
            file_type="txt",
            file_path="knowledge_base/retrieval.txt",
            creator=self.user,
        )
        self.other_document = Document.objects.create(
            knowledge_base=self.other_knowledge_base,
            file_name="other-retrieval.txt",
            file_type="txt",
            file_path="knowledge_base/other-retrieval.txt",
            creator=self.user,
        )
        self.provider = FakeEmbeddingProvider(dimension=1024)

    def _completed_chunk(self, document, content, chunk_index):
        chunk = Chunk.objects.create(document=document, content=content, chunk_index=chunk_index, creator=self.user)
        chunk.mark_embedding_completed(self.provider.embed_texts([content])[0], "fake-test-model")
        chunk.save(update_fields=[
            "embedding",
            "embedding_vector",
            "embedding_status",
            "embedding_error",
            "embedding_model",
            "embedding_dimension",
            "embedded_at",
            "update_datetime",
        ])
        return chunk

    def test_retrieval_search_orders_results_by_similarity(self):
        target = self._completed_chunk(self.document, "target policy answer", 0)
        self._completed_chunk(self.document, "unrelated operational note", 1)

        response = self.client.post(
            "/api/retrieval/search/",
            {"knowledge_base_id": self.knowledge_base.id, "query": "target policy answer", "top_k": 2},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 2000)
        self.assertEqual(len(response.data["data"]), 2)
        self.assertEqual(response.data["data"][0]["chunk_id"], target.id)
        self.assertEqual(response.data["data"][0]["document_file_name"], "retrieval.txt")
        self.assertEqual(response.data["data"][0]["knowledge_base_id"], self.knowledge_base.id)
        self.assertEqual(response.data["data"][0]["distance"], 0.0)
        self.assertEqual(response.data["data"][0]["score"], 1.0)

    def test_retrieval_filters_knowledge_base_and_unavailable_embeddings(self):
        expected = self._completed_chunk(self.document, "scoped answer", 0)
        self._completed_chunk(self.other_document, "scoped answer", 0)
        Chunk.objects.create(document=self.document, content="pending answer", chunk_index=1, creator=self.user)
        failed = Chunk.objects.create(document=self.document, content="failed answer", chunk_index=2, creator=self.user)
        failed.embedding_status = "failed"
        failed.embedding_error = "provider failed"
        failed.save(update_fields=["embedding_status", "embedding_error", "update_datetime"])

        response = self.client.post(
            "/api/retrieval/search/",
            {"knowledge_base_id": self.knowledge_base.id, "query": "scoped answer", "top_k": 5},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["chunk_id"] for row in response.data["data"]], [expected.id])

    def test_retrieval_validates_required_fields_empty_query_and_top_k(self):
        missing_response = self.client.post("/api/retrieval/search/", {"query": "hello"}, format="json")
        empty_response = self.client.post(
            "/api/retrieval/search/",
            {"knowledge_base_id": self.knowledge_base.id, "query": "   "},
            format="json",
        )
        top_k_response = self.client.post(
            "/api/retrieval/search/",
            {"knowledge_base_id": self.knowledge_base.id, "query": "hello", "top_k": 21},
            format="json",
        )

        self.assertEqual(missing_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(empty_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(top_k_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(missing_response.data["code"], 400)
        self.assertIn("knowledge_base_id", missing_response.data["data"])
        self.assertIn("query", empty_response.data["data"])
        self.assertIn("top_k", top_k_response.data["data"])

    def test_retrieval_provider_failure_returns_error_without_mutating_chunks(self):
        chunk = self._completed_chunk(self.document, "stable stored chunk", 0)

        with patch("application.knowledge_base.retrieval.get_embedding_provider") as provider_factory:
            provider_factory.return_value.embed_texts.side_effect = EmbeddingError("provider unavailable")
            response = self.client.post(
                "/api/retrieval/search/",
                {"knowledge_base_id": self.knowledge_base.id, "query": "stable stored chunk"},
                format="json",
            )

        chunk.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
        self.assertEqual(response.data["code"], 400)
        self.assertEqual(chunk.embedding_status, "completed")
        self.assertEqual(chunk.embedding_error, "")


@override_settings(
    EMBEDDING_PROVIDER="fake",
    EMBEDDING_MODEL="fake-test-model",
    EMBEDDING_DIMENSION=1024,
    EMBEDDING_VECTOR_STORAGE_DIMENSION=1024,
    CHAT_PROVIDER="fake",
    CHAT_MODEL="qwen-test",
    RETRIEVAL_TOP_K_MAX=20,
)
class ChatAskApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(
            username="chat-tester",
            name="Chat Tester",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)
        self.client.defaults["HTTP_USER_AGENT"] = "RAGAdminChatTests/1.0"
        self.knowledge_base = KnowledgeBase.objects.create(name="Chat KB", creator=self.user)
        self.other_knowledge_base = KnowledgeBase.objects.create(name="Other Chat KB", creator=self.user)
        self.document = Document.objects.create(
            knowledge_base=self.knowledge_base,
            file_name="chat.txt",
            file_type="txt",
            file_path="knowledge_base/chat.txt",
            creator=self.user,
        )
        self.provider = FakeEmbeddingProvider(dimension=1024)

    def _completed_chunk(self, content, chunk_index=0):
        chunk = Chunk.objects.create(document=self.document, content=content, chunk_index=chunk_index, creator=self.user)
        chunk.mark_embedding_completed(self.provider.embed_texts([content])[0], "fake-test-model")
        chunk.save(update_fields=[
            "embedding",
            "embedding_vector",
            "embedding_status",
            "embedding_error",
            "embedding_model",
            "embedding_dimension",
            "embedded_at",
            "update_datetime",
        ])
        return chunk

    def test_chat_ask_returns_answer_citations_and_persists_messages(self):
        chunk = self._completed_chunk("Refund policy allows returns within 30 days.", 0)

        response = self.client.post(
            "/api/chat/ask/",
            {"knowledge_base_id": self.knowledge_base.id, "question": "What is the refund policy?", "top_k": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 2000)
        data = response.data["data"]
        self.assertIn("Fake Qwen answer", data["answer"])
        self.assertEqual(data["model"], "qwen-test")
        self.assertEqual(data["citations"][0]["chunk_id"], chunk.id)
        self.assertTrue(Conversation.objects.filter(id=data["conversation_id"]).exists())
        self.assertEqual(Message.objects.filter(conversation_id=data["conversation_id"]).count(), 2)
        self.assertEqual(Message.objects.get(id=data["assistant_message_id"]).citations[0]["chunk_id"], chunk.id)

    def test_chat_ask_continues_existing_conversation(self):
        self._completed_chunk("Warranty lasts one year.", 0)
        conversation = Conversation.objects.create(
            knowledge_base=self.knowledge_base,
            title="Warranty",
            provider="fake",
            model="qwen-test",
            creator=self.user,
        )

        response = self.client.post(
            "/api/chat/ask/",
            {
                "knowledge_base_id": self.knowledge_base.id,
                "conversation_id": conversation.id,
                "question": "How long is the warranty?",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["conversation_id"], conversation.id)
        self.assertEqual(Message.objects.filter(conversation=conversation).count(), 2)

    def test_chat_ask_empty_context_returns_success_without_citations(self):
        response = self.client.post(
            "/api/chat/ask/",
            {"knowledge_base_id": self.knowledge_base.id, "question": "Anything here?"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["citations"], [])
        self.assertIn("not have enough document context", response.data["data"]["answer"])
        self.assertEqual(Message.objects.filter(conversation_id=response.data["data"]["conversation_id"]).count(), 2)

    def test_chat_ask_validates_request(self):
        missing_response = self.client.post("/api/chat/ask/", {"question": "hello"}, format="json")
        empty_response = self.client.post(
            "/api/chat/ask/",
            {"knowledge_base_id": self.knowledge_base.id, "question": "   "},
            format="json",
        )
        top_k_response = self.client.post(
            "/api/chat/ask/",
            {"knowledge_base_id": self.knowledge_base.id, "question": "hello", "top_k": 21},
            format="json",
        )
        wrong_conversation = Conversation.objects.create(
            knowledge_base=self.other_knowledge_base,
            title="Wrong KB",
            creator=self.user,
        )
        conversation_response = self.client.post(
            "/api/chat/ask/",
            {
                "knowledge_base_id": self.knowledge_base.id,
                "conversation_id": wrong_conversation.id,
                "question": "hello",
            },
            format="json",
        )

        self.assertEqual(missing_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(empty_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(top_k_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(conversation_response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_chat_provider_failure_persists_failed_assistant_message(self):
        self._completed_chunk("Escalation support is available.", 0)

        with patch("application.knowledge_base.chat.get_chat_provider") as provider_factory:
            provider_factory.return_value.complete.side_effect = ChatProviderError("qwen unavailable")
            response = self.client.post(
                "/api/chat/ask/",
                {"knowledge_base_id": self.knowledge_base.id, "question": "How to escalate?"},
                format="json",
            )

        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
        self.assertEqual(response.data["code"], 400)
        conversation_id = response.data["data"]["conversation_id"]
        assistant_id = response.data["data"]["assistant_message_id"]
        self.assertEqual(Message.objects.filter(conversation_id=conversation_id).count(), 2)
        assistant = Message.objects.get(id=assistant_id)
        self.assertEqual(assistant.status, "failed")
        self.assertIn("qwen unavailable", assistant.error_message)
