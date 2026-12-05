import mimetypes
import os
import posixpath
import uuid
from io import BytesIO
from urllib.parse import quote

from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import File
from django.core.files.storage import Storage
from django.core.files.utils import validate_file_name
from django.utils.deconstruct import deconstructible
from vercel.blob import sync as blob


@deconstructible
class VercelBlobStorage(Storage):
    def get_available_name(self, name, max_length=None):
        directory, filename = posixpath.split(name)
        stem, extension = posixpath.splitext(filename)
        filename = f"{stem}_{uuid.uuid4().hex}{extension}"
        name = posixpath.join(directory, filename) if directory else filename
        if max_length and len(name) > max_length:
            raise SuspiciousFileOperation(
                f"Generated Blob name exceeds max_length ({max_length})."
            )
        return name

    def _save(self, name, content):
        validate_file_name(name, allow_relative_path=True)
        if hasattr(content, "seek"):
            content.seek(0)
        content_type = (
            getattr(content, "content_type", None)
            or mimetypes.guess_type(name)[0]
            or "application/octet-stream"
        )
        result = blob.put_blob(
            name,
            content,
            access="public",
            content_length=content.size,
            content_type=content_type,
        )
        return result.pathname

    def _open(self, name, mode="rb"):
        if mode != "rb":
            raise ValueError("Vercel Blob files can only be opened in binary read mode.")
        result = blob.get_blob(name, access="public")
        return File(BytesIO(result.body), name=posixpath.basename(name))

    def url(self, name):
        if name.startswith(("https://", "http://")):
            return name
        store_id = os.environ.get("BLOB_STORE_ID")
        if not store_id:
            return blob.head_blob(name).url
        return f"https://{store_id}.public.blob.vercel-storage.com/{quote(name, safe='/')}"

    def delete(self, name):
        blob.delete_blob(name)

    def size(self, name):
        return blob.head_blob(name).size
