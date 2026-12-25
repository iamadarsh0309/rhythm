from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.core.demo import seed_demo
from apps.leads.models import Lead
from apps.workspaces.models import Role
from services.workspaces import add_member

from ._prospects import NORTHSTAR, SUMMIT, prospects


def _add_demo_team(workspace):
    users = get_user_model().objects
    for login, given, family, role in (
        ("jules", "Jules", "Park", Role.MANAGER),
        ("casey", "Casey", "Lane", Role.SALESPERSON),
    ):
        if not users.filter(username=login).exists():
            user = users.create_user(
                username=login, first_name=given, last_name=family, password="demo-local"
            )
            add_member(workspace, user, role=role)


class Command(BaseCommand):
    help = "Create two isolated local demo workspaces without resetting existing records."

    @transaction.atomic
    def handle(self, *args, **options):
        for username, first, last, workspace, plan, rows in (
            ("alex", "Alex", "Morgan", "Northstar", "free", NORTHSTAR),
            ("sam", "Sam", "Rivera", "Summit", "starter", SUMMIT),
        ):
            created = seed_demo(
                username=username,
                password="demo-local",
                leads=list(prospects(rows)),
                first_name=first,
                last_name=last,
                workspace_name=workspace,
                plan=plan,
            )
            if created:
                # Spread the fictional examples over several days for date sorting.
                now = timezone.now()
                leads = list(
                    Lead.objects.filter(owner__user__username=username).order_by("created_at")
                )
                for i, lead in enumerate(leads):
                    lead.created_at = lead.updated_at = now - timedelta(hours=i * 19 + 1)
                Lead.objects.bulk_update(leads, ["created_at", "updated_at"])
                if username == "sam":
                    # Never grant a demo manager access to an existing workspace.
                    _add_demo_team(
                        get_user_model().objects.get(username=username).membership.workspace
                    )
            self.stdout.write(f"{workspace}: {'created' if created else 'unchanged'}")
