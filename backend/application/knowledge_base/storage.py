import os
import shutil

from django.conf import settings


def resolve_media_path(file_path, require_media_root=True):
    media_root = os.path.abspath(settings.MEDIA_ROOT)
    if os.path.isabs(file_path):
        candidate = os.path.abspath(file_path)
    else:
        direct_candidate = os.path.abspath(file_path)
        try:
            is_already_media_path = os.path.commonpath([media_root, direct_candidate]) == media_root
        except ValueError:
            is_already_media_path = False
        # Stored rows may contain either "media/..." from the current upload code
        # or "knowledge_base/..." as a MEDIA_ROOT-relative path.
        candidate = direct_candidate if is_already_media_path else os.path.abspath(os.path.join(media_root, file_path))

    if not require_media_root:
        return candidate

    try:
        if os.path.commonpath([media_root, candidate]) != media_root:
            return None
    except ValueError:
        return None
    return candidate


def delete_media_files(file_paths):
    # File paths can be duplicated between Document and its initial DocumentVersion.
    for file_path in sorted({path for path in file_paths if path}):
        safe_path = resolve_media_path(file_path)
        if safe_path and os.path.isfile(safe_path):
            try:
                os.remove(safe_path)
            except OSError:
                pass


def remove_media_dir(directory_path):
    safe_path = resolve_media_path(directory_path)
    if safe_path and os.path.isdir(safe_path):
        try:
            # Each knowledge-base directory is private to that KB and may contain old orphaned uploads.
            shutil.rmtree(safe_path)
        except OSError:
            pass
