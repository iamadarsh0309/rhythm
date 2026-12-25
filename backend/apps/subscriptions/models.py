from django.db import models

from apps.workspaces.models import Workspace

from .plans import PLAN_LIMITS


class Subscription(models.Model):
    workspace = models.OneToOneField(
        Workspace, primary_key=True, on_delete=models.CASCADE, related_name="subscription"
    )
    plan = models.CharField(
        max_length=16, choices=[(slug, slug.title()) for slug in PLAN_LIMITS], default="free"
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(plan__in=tuple(PLAN_LIMITS)), name="subscription_known_plan"
            )
        ]
