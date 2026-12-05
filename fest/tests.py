from io import BytesIO
import tempfile
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from .models import CommunityPhoto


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

    @override_settings(PHOTO_UPLOADS_OPEN=True)
    def test_local_test_flag_opens_upload_before_fest(self):
        response = self.client.get("/")
        self.assertContains(response, 'name="image"')
