"""Records are never removed: deleting one hides it."""

from django.db import models
from django.utils import timezone

# For unique constraints: a deleted record doesn't hold on to its values
LIVE = models.Q(deleted_at__isnull=True)


class LiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(LIVE)


class SoftDeleteModel(models.Model):
    deleted_at = models.DateTimeField(null=True, blank=True, editable=False)

    # The default: related managers like invoice.duty_slips skip deleted rows too
    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.save(update_fields=["deleted_at"])
