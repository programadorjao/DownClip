from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Platform, Video


User = get_user_model()


class DownClipAPITests(APITestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username="usuario1",
            password="Teste123456"
        )

        self.user2 = User.objects.create_user(
            username="usuario2",
            password="Teste123456"
        )

        self.platform = Platform.objects.create(
            name="TikTok",
            base_url="https://www.tiktok.com"
        )

        self.video1 = Video.objects.create(
            title="Vídeo do usuário 1",
            original_url="https://www.tiktok.com/video1",
            platform=self.platform,
            user=self.user1
        )

        self.video2 = Video.objects.create(
            title="Vídeo do usuário 2",
            original_url="https://www.tiktok.com/video2",
            platform=self.platform,
            user=self.user2
        )

    def test_videos_require_authentication(self):
        response = self.client.get("/api/v1/videos/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_user_only_sees_own_videos(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.get("/api/v1/videos/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["title"],
            "Vídeo do usuário 1"
        )

    def test_platform_soft_delete(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.delete(
            f"/api/v1/platforms/{self.platform.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Platform.objects.filter(id=self.platform.id).exists()
        )

        self.assertTrue(
            Platform.all_objects.filter(id=self.platform.id).exists()
        )
        
    def test_user_can_request_own_video_download(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post(
            "/api/v1/downloads/",
            {"video": self.video1.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_user_cannot_request_other_users_video(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post(
            "/api/v1/downloads/",
            {"video": self.video2.id},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )