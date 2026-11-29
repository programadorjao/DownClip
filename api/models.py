
from django.db import models
from django.conf import settings
from .managers import SoftDeleteManager


class BaseModel(models.Model):

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    is_deleted = models.BooleanField(
        default=False
    )

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True

        self.save(
            using=using,
            update_fields=[
                "is_deleted",
                "updated_at"
            ]
        )

    def restore(self):
        self.is_deleted = False

        self.save(
            update_fields=[
                "is_deleted",
                "updated_at"
            ]
        )

    class Meta:
        abstract = True


class Platform(BaseModel):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    base_url = models.URLField()

    description = models.TextField(
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.name


class Video(BaseModel):

    title = models.CharField(
        max_length=200
    )

    original_url = models.URLField()

    platform = models.ForeignKey(
        Platform,
        on_delete=models.PROTECT,
        related_name="videos"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="videos"
    )

    def __str__(self):
        return self.title


class DownloadRequest(BaseModel):

    STATUS_CHOICES = [
        ("pending", "Pendente"),
        ("processing", "Processando"),
        ("completed", "Concluído"),
        ("failed", "Falhou"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="download_requests"
    )

    video = models.ForeignKey(
        Video,
        on_delete=models.PROTECT,
        related_name="download_requests"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    file_url = models.URLField(
        blank=True
    )

    def __str__(self):
        return f"Download {self.id} - {self.status}"
