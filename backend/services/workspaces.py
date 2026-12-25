from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.subscriptions.models import Subscription
from apps.subscriptions.plans import PLAN_LIMITS
from apps.workspaces.models import Role, Workspace, WorkspaceMember

from .usage import check_capacity


def membership_for(user):
    try:
        return WorkspaceMember.objects.select_related("user", "workspace__subscription").get(
            user_id=user.pk, workspace__subscription__isnull=False
        )
    except WorkspaceMember.DoesNotExist:
        raise PermissionDenied("Workspace membership required.") from None


@transaction.atomic
def create_workspace(name, plan="free"):
    if plan not in PLAN_LIMITS:
        raise ValueError("Unknown subscription plan.")
    workspace = Workspace.objects.create(name=name)
    Subscription.objects.create(workspace=workspace, plan=plan)
    return workspace


@transaction.atomic
def add_member(workspace, user, *, role=Role.SALESPERSON):
    if role not in Role.values:
        raise ValueError("Unknown workspace role.")
    check_capacity(workspace.pk, "users")
    return WorkspaceMember.objects.create(workspace=workspace, user=user, role=role)
