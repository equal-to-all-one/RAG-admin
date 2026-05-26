import shutil
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from application.knowledge_base.models import Chunk, Document, DocumentVersion, IngestJob, KnowledgeBase
from application.knowledge_base.tasks import process_document_async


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

            with patch(
                "application.knowledge_base.views.process_document_async.delay",
                side_effect=self._run_upload_task_inline,
            ) as delay_mock:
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
