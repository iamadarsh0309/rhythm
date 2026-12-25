from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import OperationalError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.leads.models import Lead
from apps.subscriptions.plans import PLAN_LIMITS
from apps.workspaces.models import Workspace
from services.usage import PlanLimit
from services.workspaces import add_member, create_workspace

from .demo import seed_demo

SESSION = "/api/v1/session/"
LEADS = "/api/v1/leads/"
USAGE = "/api/v1/usage/"
CREDENTIALS = {"username": "alex", "password": "fictional-test-password"}


class HealthTests(TestCase):
    def test_probe(self):
        with self.assertNumQueries(1):
            response = self.client.get("/api/v1/health/")
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    @patch("apps.core.views.connection")
    def test_database_unavailable(self, connection):
        connection.cursor.side_effect = OperationalError("private connection detail")
        response = self.client.get("/api/v1/health/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(), {"code": "unavailable", "message": "Database unavailable."}
        )


@override_settings(DEMO_MODE=True)
class SessionTests(TestCase):
    client_class = APIClient

    @classmethod
    def setUpTestData(cls):
        user = get_user_model().objects.create_user(
            **CREDENTIALS, first_name="Alex", last_name="Morgan"
        )
        add_member(create_workspace("Northstar"), user)

    @override_settings(DEMO_MODE=False)
    def test_anonymous_session_and_protected_endpoints(self):
        response = self.client.get(SESSION)
        self.assertEqual(response.json(), {"demo": False, "user": None})
        self.assertIn("csrftoken", response.cookies)
        for path in (LEADS, USAGE):
            denied = self.client.get(path)
            self.assertEqual(denied.status_code, 403)
            self.assertEqual(set(denied.json()), {"code", "message"})
        denied = self.client.post(
            LEADS + "00000000-0000-0000-0000-000000000001/calls/", {}, format="json"
        )
        self.assertEqual(denied.status_code, 403)

    def test_login_csrf_rotation_writes_and_logout(self):
        client = APIClient(enforce_csrf_checks=True)
        self.assertEqual(client.get(SESSION).json(), {"demo": True, "user": None})
        token = client.cookies["csrftoken"].value
        missing = client.post(SESSION, CREDENTIALS, format="json")
        self.assertEqual(missing.status_code, 403)
        self.assertEqual(missing.json()["code"], "csrf_failed")
        self.assertIsNone(client.get(SESSION).json()["user"])

        login = client.post(SESSION, CREDENTIALS, format="json", HTTP_X_CSRFTOKEN=token)
        expected = {
            "demo": True,
            "user": {"name": "Alex Morgan", "username": "alex", "role": "salesperson"},
            "workspace": {"name": "Northstar", "plan": "free"},
        }
        self.assertEqual(login.json(), expected)
        self.assertEqual(client.get(SESSION).json(), expected)
        rotated = client.cookies["csrftoken"].value
        self.assertNotEqual(rotated, token)
        denied = client.post(LEADS, {"name": "Rae"}, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(denied.status_code, 403)
        self.assertFalse(Lead.objects.exists())
        created = client.post(LEADS, {"name": "Rae"}, format="json", HTTP_X_CSRFTOKEN=rotated)
        self.assertEqual(created.status_code, 201)
        detail = f"{LEADS}{created.json()['id']}/"
        self.assertEqual(client.patch(detail, {"name": "Rowan"}, format="json").status_code, 403)
        self.assertEqual(client.post(detail + "calls/", {}, format="json").status_code, 403)
        self.assertEqual(client.delete(SESSION).status_code, 403)
        self.assertEqual(client.delete(SESSION, HTTP_X_CSRFTOKEN=rotated).status_code, 204)
        self.assertIsNone(client.get(SESSION).json()["user"])
        self.assertEqual(client.get(USAGE).status_code, 403)

    def test_reject_invalid_credentials_unknown_keys_and_missing_membership(self):
        bad = {**CREDENTIALS, "password": "incorrect"}
        self.assertEqual(self.client.post(SESSION, bad, format="json").status_code, 403)
        extra = {**CREDENTIALS, "workspace": "Injected"}
        self.assertEqual(self.client.post(SESSION, extra, format="json").status_code, 400)
        orphan = {**CREDENTIALS, "username": "orphan"}
        get_user_model().objects.create_user(**orphan)
        self.assertEqual(self.client.post(SESSION, orphan, format="json").status_code, 403)
        self.assertIsNone(self.client.get(SESSION).json()["user"])


@override_settings(DEMO_MODE=True)
class DemoTests(TestCase):
    @override_settings(DEMO_MODE=False)
    def test_requires_demo_mode(self):
        with self.assertRaises(CommandError):
            seed_demo(**CREDENTIALS, leads=[])

    def test_seed_once_and_never_replace_credentials(self):
        self.assertTrue(seed_demo(**CREDENTIALS, leads=[{"name": "Sky"}]))
        self.assertFalse(seed_demo(username="alex", password="replacement", leads=[]))
        self.assertTrue(self.client.login(**CREDENTIALS))
        self.assertEqual(Lead.objects.get().name, "Sky")
        self.assertEqual(Workspace.objects.count(), 1)

    def test_failed_seed_is_atomic(self):
        with patch.dict(PLAN_LIMITS["free"], leads=1), self.assertRaises(PlanLimit):
            seed_demo(**CREDENTIALS, leads=[{"name": "Sky"}, {"name": "Rae"}])
        self.assertFalse(get_user_model().objects.exists())
        self.assertFalse(Workspace.objects.exists())
        self.assertFalse(Lead.objects.exists())

    def test_command_does_not_grant_team_access_to_a_preexisting_workspace(self):
        seed_demo(username="sam", password="old-demo", workspace_name="Summit", leads=[])
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Workspace.objects.get(name="Summit").members.count(), 1)
