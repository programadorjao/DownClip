from django.db import models
from django.utils import timezone


class SoftDeleteQuerySet(models.QuerySet):

    def delete(self):
        return self.update(
            is_deleted=True,
            updated_at=timezone.now()
        )

    def hard_delete(self):
        return super().delete()

    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class SoftDeleteManager(
    models.Manager.from_queryset(SoftDeleteQuerySet)
):

    def get_queryset(self):
        return super().get_queryset().filter(
            is_deleted=False
        )
