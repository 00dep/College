from io import BytesIO
import os
import tempfile
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.core.exceptions import ImproperlyConfigured
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from build_vercel import main as vercel_build
from .models import CommunityPhoto
from .storage import VercelBlobStorage


class VercelBuildTests(TestCase):
    @patch.dict(
        os.environ,
        {
            "DJANGO_SUPERUSER_USERNAME": "",
            "DJANGO_SUPERUSER_EMAIL": "",
            "DJANGO_SUPERUSER_PASSWORD": "",
        },
    )
    @patch("build_vercel.call_command")
    def test_build_runs_migrations_without_admin_credentials(self, call_command):
        vercel_build()

        call_command.assert_called_once_with("migrate", interactive=False)

    @patch.dict(
        os.environ,
        {
            "DJANGO_SUPERUSER_USERNAME": "admin",
            "DJANGO_SUPERUSER_EMAIL": "",
            "DJANGO_SUPERUSER_PASSWORD": "",
        },
    )
    @patch("build_vercel.call_command")
    def test_build_rejects_incomplete_admin_credentials(self, call_command):
        with self.assertRaises(ImproperlyConfigured):
            vercel_build()


class VercelBlobStorageTests(TestCase):
    @patch("fest.storage.blob.put_blob")
    def test_saves_public_blob_and_uses_sdk_delivery_url(self, put_blob):
        public_url = "https://store.public.blob.vercel-storage.com/gallery/fest-unique.png"
        put_blob.return_value = SimpleNamespace(url=public_url)
        image = SimpleUploadedFile("fest.png", b"image bytes", content_type="image/png")

        storage = VercelBlobStorage()
        stored_name = storage.save("gallery/fest.png", image)

        self.assertEqual(stored_name, public_url)
        self.assertEqual(put_blob.call_args.kwargs["access"], "public")
        self.assertEqual(put_blob.call_args.kwargs["content_type"], "image/png")
        self.assertEqual(storage.url(stored_name), public_url)

    @patch("fest.storage.blob.head_blob")
    def test_resolves_real_public_url_for_saved_blob_path(self, head_blob):
        public_url = "https://real-store.public.blob.vercel-storage.com/gallery/fest.png"
        head_blob.return_value = SimpleNamespace(url=public_url)

        self.assertEqual(VercelBlobStorage().url("gallery/fest.png"), public_url)
        head_blob.assert_called_once_with("gallery/fest.png")

    @patch("fest.storage.blob.head_blob")
    def test_existing_delivery_urls_do_not_require_blob_lookup(self, head_blob):
        public_url = "https://store.public.blob.vercel-storage.com/gallery/fest.png"

        self.assertEqual(VercelBlobStorage().url(public_url), public_url)
        head_blob.assert_not_called()


class CommunityPhotoUploadTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        media_settings = override_settings(MEDIA_ROOT=self.media_dir.name)
        media_settings.enable()
        self.addCleanup(media_settings.disable)

    @staticmethod
    def photo_file():
        image_buffer = BytesIO()
        Image.new("RGB", (1, 1), color="red").save(image_buffer, format="PNG")
        return SimpleUploadedFile(
            "fest.png", image_buffer.getvalue(), content_type="image/png"
        )

    def test_upload_is_not_available_before_fest(self):
        response = self.client.get("/")
        self.assertContains(response, "Photo uploads open after the fest")
        self.assertNotContains(response, 'name="image"')

        with patch(
            "fest.views.timezone.now",
            return_value=datetime(2026, 12, 9, 23, 59, tzinfo=ZoneInfo("Asia/Kolkata")),
        ):
            response = self.client.post(
                "/", {"action": "upload_photo", "image": self.photo_file()}
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(CommunityPhoto.objects.count(), 0)

    def test_photo_is_published_immediately_after_fest_starts(self):
        with patch(
            "fest.views.timezone.now",
            return_value=datetime(2026, 12, 10, 10, 0, tzinfo=ZoneInfo("Asia/Kolkata")),
        ):
            response = self.client.post(
                "/",
                {
                    "action": "upload_photo",
                    "image": self.photo_file(),
                },
            )

        self.assertRedirects(response, "/#memories")
        photo = CommunityPhoto.objects.get()
        self.assertEqual(photo.caption, "")

        gallery_response = self.client.get("/")
        self.assertContains(gallery_response, photo.image.url)
        self.assertContains(gallery_response, f"{photo.image.url}?download=1")

    def test_homepage_shows_one_day_one_stage_and_contact_details(self):
        response = self.client.get("/")

        self.assertContains(response, 'data-count="1">1</b><span>DAYS</span>')
        self.assertContains(response, 'data-count="1">1</b><span>STAGES</span>')
        self.assertContains(response, 'href="tel:9083835446"')
        self.assertContains(response, "deeproy.space@yahoo.com")

    @override_settings(PHOTO_UPLOADS_OPEN=True)
    def test_local_test_flag_opens_upload_before_fest(self):
        response = self.client.get("/")
        self.assertContains(response, 'name="image"')
