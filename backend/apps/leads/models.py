import uuid

from django.db import models

from apps.workspaces.models import Workspace, WorkspaceMember


class Source(models.TextChoices):
    WEBSITE = "Website"
    REFERRAL = "Referral"
    LINKEDIN = "LinkedIn"
    EVENT = "Event"
    OTHER = "Other"


class Status(models.TextChoices):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    LOST = "lost"


class Outcome(models.TextChoices):
    CONNECTED = "Connected"
    NO_ANSWER = "No answer"
    VOICEMAIL = "Voicemail"


LEAD_FIELDS = ("name", "email", "company", "phone", "source", "status")


def _request_constraints(resource, *scope):
    return [
        models.UniqueConstraint(
            fields=[*scope, "idempotency_key"],
            condition=models.Q(idempotency_key__isnull=False),
            name=f"{resource}_unique_request",
        ),
        models.CheckConstraint(
            condition=(
                models.Q(idempotency_key__isnull=True, request_fingerprint__isnull=True)
                | models.Q(idempotency_key__isnull=False, request_fingerprint__isnull=False)
            ),
            name=f"{resource}_request_pair",
        ),
    ]


class Lead(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(
        Workspace, on_delete=models.CASCADE, related_name="leads", db_index=False
    )
    owner = models.ForeignKey(
        WorkspaceMember, on_delete=models.SET_NULL, null=True, related_name="owned_leads"
    )
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    company = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    source = models.CharField(max_length=16, choices=Source, default=Source.OTHER)
    status = models.CharField(max_length=16, choices=Status, default=Status.NEW)
    version = models.PositiveBigIntegerField(default=1, editable=False)
    idempotency_key = models.UUIDField(null=True, editable=False)
    request_fingerprint = models.CharField(max_length=64, null=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["workspace", "-created_at", "-id"]),
            models.Index(fields=["workspace", "-updated_at", "-id"]),
            models.Index(fields=["workspace", "name", "id"]),
            models.Index(fields=["workspace", "status", "-created_at", "-id"]),
        ]
        constraints = [
            *_request_constraints("lead", "owner"),
            models.CheckConstraint(condition=models.Q(version__gte=1), name="lead_version"),
            models.CheckConstraint(condition=~models.Q(name=""), name="lead_nonempty_name"),
            models.CheckConstraint(
                condition=models.Q(source__in=Source.values), name="lead_source"
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=Status.values), name="lead_status"
            ),
        ]


class Call(models.Model):
    # The parent lead is the sole source of the call's workspace.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="calls", db_index=False)
    actor = models.ForeignKey(
        WorkspaceMember, on_delete=models.SET_NULL, null=True, related_name="logged_calls"
    )
    outcome = models.CharField(max_length=16, choices=Outcome)
    note = models.CharField(max_length=2000, blank=True)
    idempotency_key = models.UUIDField(null=True, editable=False)
    request_fingerprint = models.CharField(max_length=64, null=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["lead", "-created_at", "-id"])]
        constraints = [
            *_request_constraints("call", "actor", "lead"),
            models.CheckConstraint(
                condition=models.Q(outcome__in=Outcome.values), name="call_outcome"
            ),
        ]
