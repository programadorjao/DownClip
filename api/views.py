from rest_framework import generics
from rest_framework.permissions import AllowAny
from .serializers import UserSerializer
from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from .models import Platform, Video, DownloadRequest
from .serializers import (
    PlatformSerializer,
    VideoSerializer,
    DownloadRequestSerializer
)
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

import os
import tempfile
from urllib.parse import urlparse

import yt_dlp

from django.http import FileResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

@method_decorator(cache_page(60), name="list")
class PlatformViewSet(viewsets.ModelViewSet):

    queryset = Platform.objects.all()
    serializer_class = PlatformSerializer
    pagination_class = PageNumberPagination
    search_fields = ["name", "description"]
    filter_backends = [SearchFilter]




class VideoViewSet(viewsets.ModelViewSet):

    serializer_class = VideoSerializer

    def get_queryset(self):
        return Video.objects.filter(
            user=self.request.user
        ).select_related(
            "platform", "user"
        ).order_by("id")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DownloadRequestViewSet(
    viewsets.ModelViewSet
):

    serializer_class = DownloadRequestSerializer

    def get_queryset(self):
        return DownloadRequest.objects.filter(
            user=self.request.user
        ).select_related("video", "user")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UserCreateView(generics.CreateAPIView):

    serializer_class = UserSerializer

    permission_classes = [AllowAny]


@api_view(["POST"])
@permission_classes([AllowAny])
def download_video(request):
    url = request.data.get("url", "").strip()

    if not url:
        return Response(
            {"error": "Informe o link do vídeo."},
            status=status.HTTP_400_BAD_REQUEST
        )

    parsed_url = urlparse(url)
    hostname = (parsed_url.hostname or "").lower()

    allowed_domains = [
        "tiktok.com",
        "instagram.com",
    ]

    if parsed_url.scheme not in ["http", "https"]:
        return Response(
            {"error": "Link inválido."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in allowed_domains
    ):
        return Response(
            {"error": "Apenas links do TikTok e Instagram são aceitos."},
            status=status.HTTP_400_BAD_REQUEST
        )

    temp_dir = tempfile.mkdtemp()

    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": os.path.join(temp_dir, "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 20,
        "max_filesize": 100 * 1024 * 1024,
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(url, download=True)
            file_path = downloader.prepare_filename(info)

        if not os.path.exists(file_path):
            files = os.listdir(temp_dir)

            if not files:
                raise FileNotFoundError("Vídeo não encontrado.")

            file_path = os.path.join(temp_dir, files[0])


        if request.user.is_authenticated:
            if "tiktok.com" in hostname:
                platform_name = "TikTok"
                platform_url = "https://www.tiktok.com/"
            else:
                platform_name = "Instagram"
                platform_url = "https://www.instagram.com/"

            platform, created = Platform.objects.get_or_create(
                name=platform_name,
                defaults={
                    "base_url": platform_url,
                    "description": f"Plataforma {platform_name}"
                }
            )

            video, created = Video.objects.get_or_create(
                user=request.user,
                original_url=url,
                defaults={
                    "title": info.get("title") or info.get("id") or "Vídeo",
                    "platform": platform
                }
            )

            DownloadRequest.objects.create(
                user=request.user,
                video=video,
                status="completed"
            )

        response = FileResponse(
            open(file_path, "rb"),
            as_attachment=True,
            filename=os.path.basename(file_path)
        )

        response._resource_closers.append(
            lambda: __import__("shutil").rmtree(
                temp_dir,
                ignore_errors=True
            )
        )

        return response

    except Exception:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

        return Response(
            {
                "error": (
                    "Não foi possível baixar este vídeo. "
                    "Verifique se o link é público e válido."
                )
            },
            status=status.HTTP_400_BAD_REQUEST
        )
