from django.db import models
from django.utils import timezone


class AuditEntry(models.Model):
    """One action on one record. Entries are only ever added."""

    action = models.CharField(max_length=20)
    record_type = models.CharField(max_length=30)
    record_id = models.PositiveBigIntegerField()
    # Blank until there is a login to say who
    user_name = models.CharField(max_length=150, blank=True)
    at = models.DateTimeField(default=timezone.now)
    # {field: [old, new]} for price changes, otherwise empty
    changes = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["record_type", "record_id"], name="audit_record")
        ]

    def __str__(self):
        return f"{self.record_type} {self.record_id} {self.action}"
