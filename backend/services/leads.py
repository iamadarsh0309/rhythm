from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404

from apps.leads.models import LEAD_FIELDS, Call, Lead

from .usage import check_capacity

SORT_FIELDS = ("name", "created_at", "updated_at")
SORTS = (*SORT_FIELDS, *(f"-{field}" for field in SORT_FIELDS))
MAX_PAGE_SIZE = 100


def _leads(member):
    return (
        Lead.objects.filter(workspace_id=member.workspace_id)
        .select_related("owner__user")
        .only(
            *LEAD_FIELDS,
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


@transaction.atomic
def create_lead(member, **fields):
    _check_fields(fields)
    check_capacity(member.workspace_id, "leads")
    return Lead.objects.create(workspace_id=member.workspace_id, owner=member, **fields)


def update_lead(member, lead_id, **fields):
    _check_fields(fields)
    lead = get_object_or_404(_leads(member), pk=lead_id)
    for key, value in fields.items():
        setattr(lead, key, value)
    # Only update submitted columns, preserving unrelated concurrent edits.
    lead.save(update_fields=(*fields, "updated_at"))
    return lead


def log_call(member, lead_id, *, outcome, note):
    lead = get_object_or_404(Lead, workspace_id=member.workspace_id, pk=lead_id)
    return Call.objects.create(lead=lead, actor=member, outcome=outcome, note=note)
