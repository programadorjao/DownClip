from rest_framework import serializers
from .models import Platform, Video, DownloadRequest


class PlatformSerializer(serializers.ModelSerializer):

    class Meta:
        model = Platform
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "is_deleted"
        ]


class VideoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Video
        fields = "__all__"
        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at",
            "is_deleted"
        ]



class DownloadRequestSerializer(

    serializers.ModelSerializer
):
    video_info = serializers.SerializerMethodField()

    class Meta:
        model = DownloadRequest
        fields = [
            "id",
            "created_at",
            "updated_at",
            "is_deleted",
            "status",
            "file_url",
            "user",
            "video",
            "video_info",
        ]
        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at",
            "is_deleted"
        ]
    def get_video_info(self, obj):
        return {
            "title": obj.video.title,
            "original_url": obj.video.original_url,
            "platform": obj.video.platform.name,
        }
    def validate_video(self, video):
        user = self.context["request"].user

        if video.user != user:
            raise serializers.ValidationError(
                "Você não pode solicitar o download de um vídeo de outro usuário."
            )

        return video


from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password"
        ]

        read_only_fields = ["id"]

    def create(self, validated_data):

        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"]
        )

        return user
