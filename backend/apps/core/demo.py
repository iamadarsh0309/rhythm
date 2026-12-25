from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import CommandError
from django.db import transaction

from apps.leads.serializers import LeadInput
from services.leads import create_lead
from services.workspaces import add_member, create_workspace

from .serializers import validated


@transaction.atomic
def seed_demo(
    *,
    username,
    password,
    leads,
    first_name="Alex",
    last_name="Morgan",
    workspace_name="Northstar",
    plan="free",
) -> bool:
    """Seed POST-shaped lead dictionaries. Never modify an existing username."""
    if not settings.DEMO_MODE:
        raise CommandError("Demo seeding requires DEMO_MODE.")
    if not username or not password:
        raise CommandError("Demo credentials must not be empty.")
    users = get_user_model().objects
    if users.filter(username=username).exists():
        return False
    rows = validated(LeadInput, leads, many=True)
    user = users.create_user(
        username=username, password=password, first_name=first_name, last_name=last_name
    )
    member = add_member(create_workspace(workspace_name, plan=plan), user)
    for row in rows:
        create_lead(member, **row)
    return True
