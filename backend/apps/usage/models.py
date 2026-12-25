from django.conf import settings
from django.db import models


class RequestWindow(models.Model):
    """One reusable UTC minute bucket per user, not one row per minute."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, primary_key=True, on_delete=models.CASCADE
    )
    minute = models.PositiveBigIntegerField()
    requests = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(requests__gt=0), name="request_window_used")
        ]
