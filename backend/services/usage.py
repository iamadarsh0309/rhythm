from time import time

from django.db import connection
from django.db.models import Case, F, Q, When

from apps.leads.models import Lead
from apps.subscriptions.models import Subscription
from apps.subscriptions.plans import PLAN_LIMITS
from apps.usage.models import RequestWindow
from apps.workspaces.models import WorkspaceMember

CAPACITY_MODELS = {"users": WorkspaceMember, "leads": Lead}


class PlanLimit(Exception):
    pass


class RateLimited(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after


def _used(workspace_id, resource):
    return CAPACITY_MODELS[resource].objects.filter(workspace_id=workspace_id).count()


def usage_for(member):
    plan = member.workspace.subscription.plan
    return {
        "plan": plan,
        "limits": PLAN_LIMITS[plan],
        "used": {key: _used(member.workspace_id, key) for key in CAPACITY_MODELS},
    }


def check_capacity(workspace_id, resource):
    """Call first in the insert transaction. The resource rows are the accounting ledger."""
    subscription = Subscription.objects.filter(workspace_id=workspace_id)
    if connection.vendor == "sqlite":
        # SQLite ignores FOR UPDATE. Take the write lock before reading the count.
        subscription.update(plan=F("plan"))
    plan = subscription.select_for_update().get().plan
    if _used(workspace_id, resource) >= PLAN_LIMITS[plan][resource]:
        raise PlanLimit(f"Workspace {resource} limit reached.")


def consume_request(member):
    """Charge authenticated attempts, even if the subsequent domain operation fails."""
    limit = PLAN_LIMITS[member.workspace.subscription.plan]["requests_per_minute"]
    minute, second = divmod(int(time()), 60)
    if limit == 0:
        raise RateLimited(60 - second)

    # A single conditional UPDATE serializes increments and rollover across workers.
    # A slow request from an earlier minute must not roll a newer window backwards.
    available = RequestWindow.objects.filter(user_id=member.user_id).filter(
        Q(minute__lt=minute) | Q(minute=minute, requests__lt=limit)
    )

    def increment():
        return available.update(
            requests=Case(When(minute=minute, then=F("requests") + 1), default=1),
            minute=minute,
        )

    if increment():
        return
    # The first two requests can both miss the UPDATE. The unique user key
    # selects a single creator; the other worker retries the guarded increment.
    window, created = RequestWindow.objects.get_or_create(
        user_id=member.user_id, defaults={"minute": minute, "requests": 1}
    )
    if created:
        return
    full = window.minute == minute and window.requests >= limit
    if window.minute > minute or full or not increment():
        raise RateLimited(60 - second)
