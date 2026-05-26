import os
from celery import shared_task
from celery.exceptions import SoftTimeLimitExceeded
from django.utils import timezone
import logging

from application.knowledge_base.models import IngestJob, Chunk
from application.knowledge_base.parsers import (
    extract_from_pdf, 
    extract_from_docx, 
    extract_from_txt, 
    chunk_text_with_context
)

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, default_retry_delay=180, soft_time_limit=600, time_limit=900)
def process_document_async(self, job_id):
    try:
        job = IngestJob.objects.get(id=job_id)
    except IngestJob.DoesNotExist:
        logger.error(f"IngestJob {job_id} not found.")
        return f"Job {job_id} not found."
    
    document = job.document
    
    # Mark as processing
    job.status = 'processing'
    job.started_at = timezone.now()
    job.save(update_fields=['status', 'started_at'])
    
    # The file path in database might be relative or media specific, we assume it's absolute or relative to cwd here.
    # In Django, typically file_path is relative to MEDIA_ROOT. We should ensure it points to real file.
    from django.conf import settings
    
    # Simple check if file_path is absolute, if not prepend mapping (this depends on upload view logic)
    # The design says it saves to MEDIA_ROOT. 
    file_path = document.file_path
    if not os.path.isabs(file_path) and not os.path.exists(file_path):
        file_path = os.path.join(settings.MEDIA_ROOT, file_path)
    
    try:
        # Determine extraction strategy
        ext = os.path.splitext(file_path)[1].lower()
        
        paragraphs = []
        if ext == '.pdf':
            def progress_callback(current_page, total_pages):
                logger.info(f"Job {job_id} PDF processing: page {current_page}/{total_pages}")
            paragraphs = extract_from_pdf(file_path, progress_callback=progress_callback)
        elif ext == '.docx':
            paragraphs = extract_from_docx(file_path)
        elif ext in ['.txt', '.md']:
            paragraphs = extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
            
        # Chunk text
        chunks = chunk_text_with_context(paragraphs)
        
        # Save chunks
        chunk_objects = [
            Chunk(
                document=document,
                content=c.get("text"),
                page_no=c.get("page_num"),
                chunk_index=c.get("chunk_index"),
                creator=job.creator,
                dept_belong_id=job.dept_belong_id,
            ) for c in chunks
        ]
        
        # Clear old chunks if any
        Chunk.objects.filter(document=document).delete()
        Chunk.objects.bulk_create(chunk_objects)
        
        # Mark as completed
        job.status = 'completed'
        job.finished_at = timezone.now()
        job.save(update_fields=['status', 'finished_at'])
        
        return f"Successfully processed job {job_id} with {len(chunks)} chunks."
        
    except SoftTimeLimitExceeded as e:
        job.status = 'failed'
        job.error_message = 'Task exceeded soft time limit.'
        job.finished_at = timezone.now()
        job.save(update_fields=['status', 'error_message', 'finished_at'])
        logger.error(f"Job {job_id} timed out.")
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        job.status = 'failed'
        job.error_message = str(e)
        job.finished_at = timezone.now()
        job.save(update_fields=['status', 'error_message', 'finished_at'])
        logger.error(f"Job {job_id} failed: {tb}")
        try:
            self.retry(exc=e)
        except self.MaxRetriesExceededError:
            pass
        return str(e)
