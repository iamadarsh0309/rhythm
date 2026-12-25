from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connections, transaction
from django.test import TestCase, TransactionTestCase, skipUnlessDBFeature
from rest_framework.test import APIClient

from apps.leads.models import Call, Lead
from apps.subscriptions.models import Subscription
from apps.subscriptions.plans import PLAN_LIMITS
from services.leads import LeadWrite, VersionConflict, create_lead
from services.usage import PlanLimit, RateLimited, consume_request, usage_for
from services.workspaces import add_member, create_workspace, membership_for

from .models import RequestWindow

USAGE = "/api/v1/usage/"
LEADS = "/api/v1/leads/"


class CapacityTests(TestCase):
    client_class = APIClient

    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.user = users.create_user(username="alex")
        cls.second = users.create_user(username="river")
        cls.third = users.create_user(username="jay")
        cls.workspace = create_workspace("Northstar")
        cls.member = add_member(cls.workspace, cls.user)

    def test_seats_boundary_and_single_workspace_per_user(self):
        other = create_workspace("Moonstone")
        with self.assertRaises(IntegrityError):
            add_member(other, self.user)
        self.assertEqual(membership_for(self.user).workspace, self.workspace)
        add_member(self.workspace, self.second)
        with self.assertRaises(PlanLimit):
            add_member(self.workspace, self.third)
        add_member(other, self.third)
        self.assertEqual(self.workspace.members.count(), 2)
        self.assertEqual(other.members.count(), 1)

    @patch.dict(PLAN_LIMITS["free"], leads=1)
    def test_lead_boundary_shared_by_members_and_usage(self):
        add_member(self.workspace, self.second)
        self.client.force_login(self.user)
        response = self.client.post(LEADS, {"name": "Casey"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.client.force_login(self.second)
        denied = self.client.post(LEADS, {"name": "Bo"}, format="json")
        self.assertEqual(denied.status_code, 409)
        self.assertEqual(denied.json()["code"], "plan_limit")
        self.assertEqual(
            self.client.get(USAGE).json(),
            {"plan": "free", "limits": PLAN_LIMITS["free"], "used": {"users": 2, "leads": 1}},
        )
        self.assertEqual(Lead.objects.get().name, "Casey")
        other = add_member(create_workspace("Moonstone"), self.third)
        create_lead(other, name="Bo")
        self.assertEqual(usage_for(other)["used"]["leads"], 1)

    @patch.dict(PLAN_LIMITS["free"], leads=1)
    def test_rollback_and_failed_constraint_return_both_slots(self):
        with self.assertRaises(RuntimeError), transaction.atomic():
            member = add_member(self.workspace, self.second)
            create_lead(member, name="Rolled back")
            raise RuntimeError("Later operation failed")
        self.assertEqual(usage_for(self.member)["used"], {"users": 1, "leads": 0})
        with self.assertRaises(IntegrityError):
            create_lead(self.member, name="Invalid", status="unknown")
        member = add_member(self.workspace, self.second)
        create_lead(member, name="Valid")
        self.assertEqual(usage_for(self.member)["used"], {"users": 2, "leads": 1})

    @patch.dict(PLAN_LIMITS["free"], leads=1)
    def test_downgrade_preserves_records_and_allows_edits(self):
        Subscription.objects.filter(workspace=self.workspace).update(plan="starter")
        lead = create_lead(self.member, name="Casey")
        create_lead(self.member, name="Jo")
        Subscription.objects.filter(workspace=self.workspace).update(plan="free")
        self.client.force_login(self.user)
        usage = self.client.get(USAGE).json()
        self.assertEqual(usage["used"]["leads"], 2)
        self.assertEqual(usage["limits"]["leads"], 1)
        response = self.client.patch(
            f"{LEADS}{lead.pk}/", {"version": lead.version, "status": "lost"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        with self.assertRaises(PlanLimit):
            create_lead(self.member, name="Overflow")
        self.assertEqual(self.client.get(LEADS).json()["count"], 2)


class RequestWindowTests(TestCase):
    client_class = APIClient

    @classmethod
    def setUpTestData(cls):
        workspace = create_workspace("Northstar")
        cls.first = add_member(workspace, get_user_model().objects.create_user(username="alex"))
        cls.second = add_member(workspace, get_user_model().objects.create_user(username="river"))

    @patch.dict(PLAN_LIMITS["free"], requests_per_minute=2)
    @patch("services.usage.time", return_value=179)
    def test_shared_across_business_routes_but_per_user_with_fixed_rollover(self, clock):
        self.client.force_login(self.first.user)
        self.assertEqual(self.client.get(USAGE).status_code, 200)
        self.assertEqual(self.client.get(LEADS).status_code, 200)
        denied = self.client.post(LEADS, {"name": "Rowan"}, format="json")
        self.assertEqual(denied.status_code, 429)
        self.assertEqual(denied.json()["code"], "rate_limited")
        self.assertEqual(denied["Retry-After"], "1")
        self.assertFalse(Lead.objects.exists())
        self.assertEqual(RequestWindow.objects.get().requests, 2)
        self.assertEqual(self.client.get("/api/v1/session/").status_code, 200)
        self.client.force_login(self.second.user)
        self.assertEqual(self.client.get(USAGE).status_code, 200)
        self.client.force_login(self.first.user)
        clock.return_value = 180
        self.assertEqual(self.client.get(LEADS).status_code, 200)
        self.assertEqual(self.client.get(USAGE).status_code, 200)
        self.assertEqual(self.client.get(USAGE)["Retry-After"], "60")
        self.assertEqual(RequestWindow.objects.count(), 2)
        self.assertEqual(RequestWindow.objects.get(user=self.first.user).minute, 3)

    @patch.dict(PLAN_LIMITS["free"], requests_per_minute=2, leads=0)
    @patch("services.usage.time", return_value=135)
    def test_rejected_writes_are_charged_outside_domain_rollback(self, clock):
        self.client.force_login(self.first.user)
        self.assertEqual(self.client.post(LEADS, {}, format="json").status_code, 400)
        full = self.client.post(LEADS, {"name": "Casey"}, format="json")
        self.assertEqual(full.status_code, 409)
        self.assertEqual(self.client.get(USAGE).status_code, 429)
        self.assertEqual(RequestWindow.objects.get().requests, 2)

    @patch("services.usage.time", return_value=180)
    def test_older_worker_cannot_reopen_previous_window(self, clock):
        consume_request(self.first)
        clock.return_value = 179
        with self.assertRaises(RateLimited):
            consume_request(self.first)
        self.assertEqual(RequestWindow.objects.get().minute, 3)


@skipUnlessDBFeature("has_select_for_update")
class ConcurrentLimitsTests(TransactionTestCase):
    """Use real commits and independent PostgreSQL connections for competing writers."""

    @patch.dict(PLAN_LIMITS["free"], leads=1)
    def test_replay_at_capacity_and_competing_versions(self):
        member = add_member(
            create_workspace("Summit"), get_user_model().objects.create_user(username="sam")
        )
        key = uuid4()
        barrier = Barrier(2, timeout=10)

        def save(company):
            try:
                barrier.wait()
                lead = create_lead(member, name="Casey", idempotency_key=key)
                target = LeadWrite(member, lead.pk)
                barrier.wait()  # Both editors have opened version 1.
                call = target.log_call(
                    outcome="Connected", note="Send details", idempotency_key=key
                )
                try:
                    target.update(version=1, company=company)
                except VersionConflict:
                    return lead.pk, call.pk, False
                return lead.pk, call.pk, True
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(save, ("Studio", "Mill")))
        first, second = results
        self.assertEqual(first[:2], second[:2])
        self.assertNotEqual(first[2], second[2])
        replay = create_lead(member, name="Casey", idempotency_key=key)
        self.assertEqual(replay.version, 2)
        self.assertEqual(replay.company, "Studio" if first[2] else "Mill")
        self.assertEqual((Lead.objects.count(), Call.objects.count()), (1, 1))

    @patch.dict(PLAN_LIMITS["free"], requests_per_minute=1, leads=1)
    @patch("services.usage.time", return_value=180)
    def test_workers_compete_for_last_lead_and_first_request(self, clock):
        user = get_user_model().objects.create_user(username="alex")
        add_member(create_workspace("Northstar"), user)
        barrier = Barrier(2, timeout=10)

        def worker():
            try:
                member = membership_for(user)
                barrier.wait()
                try:
                    consume_request(member)
                    charged = True
                except RateLimited:
                    charged = False
                barrier.wait()
                try:
                    create_lead(member, name="Casey")
                    created = True
                except PlanLimit:
                    created = False
                return charged, created
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            workers = [pool.submit(worker) for _ in range(2)]
            results = [future.result(timeout=20) for future in workers]
        self.assertEqual(sum(charged for charged, _ in results), 1)
        self.assertEqual(sum(created for _, created in results), 1)
        self.assertEqual(RequestWindow.objects.get().requests, 1)
        self.assertEqual(Lead.objects.count(), 1)
