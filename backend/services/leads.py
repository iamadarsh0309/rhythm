import hashlib
import json

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import APIException

from apps.leads.models import LEAD_FIELDS, Call

from .usage import PlanLimit, check_capacity

SORT_FIELDS = ("name", "created_at", "updated_at")
SORTS = (*SORT_FIELDS, *(f"-{field}" for field in SORT_FIELDS))
MAX_PAGE_SIZE = 100


class VersionConflict(APIException):
    status_code = 409
    default_code = "version_conflict"
    default_detail = "This lead has changed. Reload it before editing."


class IdempotencyConflict(APIException):
    status_code = 409
    default_code = "idempotency_conflict"
    default_detail = "This Idempotency-Key was used with different data."


def _leads(member, *extra_fields):
    return (
        member.visible_leads()
        .select_related("owner__user")
        .only(
            *LEAD_FIELDS,
            *extra_fields,
            "version",
            "created_at",
            "updated_at",
            "owner__user__username",
            "owner__user__first_name",
            "owner__user__last_name",
        )
    )


def lead_page(member, *, q="", status="", page=1, page_size=25, sort="-created_at"):
    if sort not in SORTS or page < 1 or not 1 <= page_size <= MAX_PAGE_SIZE:
        raise ValueError("Invalid lead page.")
    queryset = _leads(member)
    if status:
        queryset = queryset.filter(status=status)
    if q:
        queryset = queryset.filter(
            Q(name__icontains=q) | Q(company__icontains=q) | Q(email__icontains=q)
        )
    count = queryset.count()
    start = (page - 1) * page_size
    tie_breaker = "-id" if sort.startswith("-") else "id"
    rows = queryset.order_by(sort, tie_breaker)[start : start + page_size] if start < count else []
    return rows, count


def lead_detail(member, lead_id):
    lead = get_object_or_404(_leads(member), pk=lead_id)
    calls = (
        lead.calls.select_related("actor__user")
        .only(
            "lead_id",
            "created_at",
            "outcome",
            "note",
            "actor__user__username",
            "actor__user__first_name",
            "actor__user__last_name",
        )
        .order_by("-created_at", "-id")[:25]
    )
    return lead, calls


def _check_fields(fields):
    if not fields or not fields.keys() <= set(LEAD_FIELDS):
        raise ValueError("Expected writable lead fields.")


def _fingerprint(fields):
    # Hash the validated inputs, not the resource, which may subsequently be edited.
    data = json.dumps(fields, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def _replay(resource, fingerprint):
    if resource.request_fingerprint != fingerprint:
        raise IdempotencyConflict()
    return resource


def create_lead(member, *, idempotency_key=None, **fields):
    _check_fields(fields)
    if idempotency_key is not None:
        fingerprint = _fingerprint(fields)
        prior = _leads(member, "request_fingerprint").filter(
            owner=member, idempotency_key=idempotency_key
        )
        if lead := prior.first():
            return _replay(lead, fingerprint)
        fields.update(idempotency_key=idempotency_key, request_fingerprint=fingerprint)

    try:
        with transaction.atomic():
            check_capacity(member.workspace_id, "leads")
            return member.visible_leads().create(
                workspace_id=member.workspace_id, owner=member, **fields
            )
    except (PlanLimit, IntegrityError):
        # A concurrent creator may have won the unique key or taken the last slot
        # while we waited for the subscription lock. Recheck after rollback.
        if idempotency_key is not None and (lead := prior.first()):
            return _replay(lead, fingerprint)
        raise


class LeadWrite:
    """Resolve access once, before a detail handler parses the body or key."""

    def __init__(self, member, lead_id):
        self.member = member
        self.lead = get_object_or_404(_leads(member), pk=lead_id)

    def update(self, *, version, **fields):
        _check_fields(fields)
        if type(version) is not int or version < 1:
            raise ValueError("Expected a positive integer version.")
        target = self.member.visible_leads().filter(pk=self.lead.pk, version=version)
        changes = {**fields, "version": version + 1, "updated_at": timezone.now()}
        if self.lead.version != version or not target.update(**changes):
            raise VersionConflict()
        # The CAS committed exactly these values. A refresh could see a later edit.
        for key, value in changes.items():
            setattr(self.lead, key, value)
        return self.lead

    def log_call(self, *, outcome, note, idempotency_key=None):
        fields = {"outcome": outcome, "note": note}
        if idempotency_key is None:
            return Call.objects.create(lead=self.lead, actor=self.member, **fields)

        fingerprint = _fingerprint(fields)
        call, created = Call.objects.get_or_create(
            lead=self.lead,
            actor=self.member,
            idempotency_key=idempotency_key,
            defaults={**fields, "request_fingerprint": fingerprint},
        )
        if created:
            return call
        # The authenticated actor is already loaded and part of the lookup.
        call.actor = self.member
        return _replay(call, fingerprint)


def update_lead(member, lead_id, *, version, **fields):
    return LeadWrite(member, lead_id).update(version=version, **fields)


def log_call(member, lead_id, *, outcome, note, idempotency_key=None):
    return LeadWrite(member, lead_id).log_call(
        outcome=outcome, note=note, idempotency_key=idempotency_key
    )
