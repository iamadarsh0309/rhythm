from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from services.leads import create_lead
from services.workspaces import add_member, create_workspace

from .models import Role

LEADS = "/api/v1/leads/"


class LeadAccessTests(TestCase):
    client_class = APIClient

    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        team = create_workspace("Summit")
        cls.owner = add_member(team, users.create_user(username="sam"))
        cls.manager = add_member(team, users.create_user(username="jules"), role=Role.MANAGER)
        outsider = add_member(create_workspace("Northstar"), users.create_user(username="alex"))
        cls.lead = create_lead(cls.owner, name="Riley")
        create_lead(cls.manager, name="Sky")
        create_lead(outsider, name="Sky")
        cls.url = f"{LEADS}{cls.lead.pk}/"

    def test_list_and_search_are_personal_but_capacity_is_shared(self):
        self.client.force_login(self.owner.user)
        self.assertEqual(self.client.get(LEADS).json()["count"], 1)
        self.assertEqual(self.client.get(LEADS, {"q": "Sky"}).json()["count"], 0)
        self.assertEqual(self.client.get("/api/v1/usage/").json()["used"]["leads"], 2)
        self.assertEqual(
            self.client.post(
                LEADS, {"name": "Taylor", "role": "manager"}, format="json"
            ).status_code,
            400,
        )
        self.client.force_login(self.manager.user)
        self.assertEqual(self.client.get(LEADS).json()["count"], 2)
        self.assertEqual(self.client.get(LEADS, {"q": "sKy"}).json()["count"], 1)

    def test_demotion_immediately_restricts_existing_session_and_call_history(self):
        self.client.force_login(self.manager.user)
        call = {"outcome": "Connected", "note": "Send a quote"}
        self.assertEqual(
            self.client.post(self.url + "calls/", call, format="json").status_code, 201
        )
        self.manager.role = Role.SALESPERSON
        self.manager.save(update_fields=["role"])
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.patch(self.url, {}, format="json").status_code, 404)
        self.assertEqual(
            self.client.post(self.url + "calls/", call, format="json").status_code, 404
        )
        self.assertEqual(self.lead.calls.count(), 1)

    def test_only_managers_can_retrieve_unassigned_records(self):
        self.owner.delete()
        self.client.force_login(self.manager.user)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.manager.role = Role.SALESPERSON
        self.manager.save(update_fields=["role"])
        self.assertEqual(self.client.get(self.url).status_code, 404)
