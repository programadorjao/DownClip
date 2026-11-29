from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)

from .views import UserCreateView, download_video
from rest_framework.routers import DefaultRouter
from .views import (
    PlatformViewSet,
    VideoViewSet,
    DownloadRequestViewSet
)


router = DefaultRouter()

router.register(
    "platforms",
    PlatformViewSet,
    basename="platform"
)

router.register(
    "videos",
    VideoViewSet,
    basename="video"
)

router.register(
    "downloads",
    DownloadRequestViewSet,
    basename="download"
)

urlpatterns = [
    path(
    "register/",
    UserCreateView.as_view(),
    name="register"
    ),

    path(
    "download-video/",
    download_video,
    name="download-video"
    ),
    path(
        "token/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair"
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh"
    ),
] + router.urls