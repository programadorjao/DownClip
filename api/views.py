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
