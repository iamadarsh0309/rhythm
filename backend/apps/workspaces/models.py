import uuid

from django.conf import settings
from django.db import models


class Workspace(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160)


class Role(models.TextChoices):
    SALESPERSON = "salesperson"
    MANAGER = "manager"


class WorkspaceMember(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="members")
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership"
    )
    role = models.CharField(max_length=16, choices=Role, default=Role.SALESPERSON)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(role__in=Role.values), name="member_role"),
        ]

    def visible_leads(self):
        """Apply the workspace boundary before granting any team access."""
        from apps.leads.models import Lead

        leads = Lead.objects.filter(workspace_id=self.workspace_id)
        if self.role == Role.MANAGER:
            return leads
        return leads.filter(owner=self)

    @property
    def display_name(self):
        return self.user.get_full_name() or self.user.get_username()
