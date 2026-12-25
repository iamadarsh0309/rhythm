from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.core.demo import seed_demo
from apps.leads.models import Lead

from ._prospects import NORTHSTAR, SUMMIT, prospects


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
            self.stdout.write(f"{workspace}: {'created' if created else 'unchanged'}")
