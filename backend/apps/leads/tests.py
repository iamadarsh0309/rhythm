from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from services.leads import create_lead, lead_detail, lead_page, log_call
from services.workspaces import add_member, create_workspace

from .models import Call, Lead
from .serializers import CallOutput, LeadOutput

LEADS = "/api/v1/leads/"


class LeadTests(TestCase):
    client_class = APIClient

    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.user = users.create_user(username="alex", first_name="Alex", last_name="Morgan")
        cls.member = add_member(create_workspace("Northstar"), cls.user, role="manager")
        cls.teammate = add_member(
            cls.member.workspace, users.create_user(username="river"), role="manager"
        )
        cls.outsider = add_member(create_workspace("Bellflower"), users.create_user(username="kit"))
        cls.lead = create_lead(cls.member, name="Casey", email="casey@example.test")
        cls.detail = f"{LEADS}{cls.lead.pk}/"

    def setUp(self):
        self.client.force_login(self.user)

    def test_warm_list_query_budget_includes_authentication_and_metering(self):
        self.client.get(LEADS)  # Allocate the user's first rate counter.
        with self.assertNumQueries(5):
            response = self.client.get(LEADS)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"][0]["owner"], "Alex Morgan")

    def test_revoked_membership_or_disabled_user_loses_access(self):
        self.member.delete()
        self.assertEqual(self.client.get(LEADS).status_code, 403)
        self.client.force_login(self.teammate.user)
        self.teammate.user.is_active = False
        self.teammate.user.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(LEADS).status_code, 403)

    def test_defaults_and_partial_update(self):
        response = self.client.post(LEADS, {"name": "  Robin  "}, format="json")
        self.assertEqual(response.status_code, 201)
        lead = response.json()
        self.assertEqual(str(UUID(lead["id"])), lead["id"])
        self.assertTrue(lead["created_at"].endswith("Z"))
        self.assertTrue(lead["updated_at"].endswith("Z"))
        self.assertEqual(
            {k: v for k, v in lead.items() if k not in ("id", "created_at", "updated_at")},
            {
                "name": "Robin",
                "version": 1,
                "email": "",
                "company": "",
                "phone": "",
                "status": "new",
                "source": "Other",
                "owner": "Alex Morgan",
            },
        )
        url = f"{LEADS}{lead['id']}/"
        changes = {"company": "Indigo Mill", "source": "LinkedIn", "status": "qualified"}
        patched = self.client.patch(url, {**changes, "version": lead["version"]}, format="json")
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(
            patched.json(),
            {**lead, **changes, "version": 2, "updated_at": patched.json()["updated_at"]},
        )
        self.assertEqual(self.client.get(url).json(), {**patched.json(), "calls": []})

    def test_workspace_not_client_selected(self):
        log_call(self.member, self.lead.pk, outcome="Voicemail", note="Follow up")
        self.client.force_login(self.outsider.user)
        self.assertEqual(self.client.get(LEADS).json()["count"], 0)
        self.assertEqual(self.client.get("/api/v1/usage/").json()["used"], {"users": 1, "leads": 0})
        for response in (
            self.client.get(self.detail),
            self.client.patch(self.detail, {"name": "Changed"}, format="json"),
            self.client.post(
                self.detail + "calls/", {"outcome": "Connected", "note": "Hi"}, format="json"
            ),
            self.client.get(f"{LEADS}{uuid4()}/"),
            self.client.get(LEADS + "not-a-uuid/"),
        ):
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json(), {"code": "not_found", "message": "Not found."})
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.name, "Casey")
        self.assertEqual(Call.objects.count(), 1)

    def test_workspace_teammate_can_log_call_but_not_change_owner(self):
        self.client.force_login(self.teammate.user)
        body = {"outcome": "No answer", "note": "Try again Thursday."}
        response = self.client.post(self.detail + "calls/", body, format="json")
        self.assertEqual(response.status_code, 201)
        call = response.json()
        self.assertEqual(str(UUID(call["id"])), call["id"])
        self.assertTrue(call["created_at"].endswith("Z"))
        self.assertEqual(
            call, {**body, "actor": "river", "id": call["id"], "created_at": call["created_at"]}
        )
        lead = self.client.get(self.detail).json()
        self.assertEqual(lead["calls"], [call])
        self.assertEqual(lead["owner"], "Alex Morgan")
        denied = self.client.patch(
            self.detail, {"version": lead["version"], "owner": str(self.teammate.pk)}, format="json"
        )
        self.assertEqual(denied.status_code, 400)

    def test_search_filter_sort_and_pagination(self):
        create_lead(self.member, name="Bo", status="lost", company="Indigo")
        create_lead(self.member, name="Ali", company="Indigo")
        create_lead(self.outsider, name="Anya", company="Indigo")
        default = self.client.get(LEADS).json()
        self.assertEqual((default["page"], default["page_size"], default["count"]), (1, 25, 3))
        for term, count in [("INdiGo", 2), ("Bo", 1), ("@EXAMPLE", 1)]:
            self.assertEqual(self.client.get(LEADS, {"q": term}).json()["count"], count)
        filtered = self.client.get(LEADS, {"q": "indigo", "status": "lost"}).json()
        self.assertEqual([row["name"] for row in filtered["results"]], ["Bo"])
        params = {"page": 2, "page_size": 1, "sort": "-name", "status": "", "q": ""}
        page = self.client.get(LEADS, params).json()
        self.assertEqual((page["count"], page["page"], page["page_size"]), (3, 2, 1))
        self.assertEqual(page["results"][0]["name"], "Bo")
        self.assertEqual(self.client.get(LEADS, {"page": 999}).json()["results"], [])
        for sort in ("name", "-name", "created_at", "-created_at", "updated_at", "-updated_at"):
            response = self.client.get(LEADS, {"sort": sort, "page_size": 100})
            self.assertEqual(response.status_code, 200)
            values = [row[sort.lstrip("-")] for row in response.json()["results"]]
            self.assertEqual(values, sorted(values, reverse=sort.startswith("-")))

    def test_invalid_list_parameters(self):
        for query in (
            "page=0",
            "page_size=0",
            "page_size=101",
            "page=oops",
            "sort=owner",
            "status=New",
            "workspace_id=123",
            "status=new&status=lost",
            "q=" + "x" * 201,
        ):
            with self.subTest(query=query):
                self.assert_validation(self.client.get(LEADS + "?" + query))

    def assert_validation(self, response):
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "validation")
        self.assertTrue(response.json()["message"])

    def test_invalid_writes_do_not_mutate(self):
        for body in (
            {},
            {"name": "  "},
            {"name": 123},
            {"name": "Taylor", "email": "invalid"},
            {"name": "Taylor", "source": "web"},
            {"name": "Taylor", "status": "Qualified"},
            {"name": "Taylor", "workspace_id": str(self.outsider.workspace_id)},
            {"name": "Taylor", "id": str(uuid4())},
        ):
            with self.subTest(body=body):
                self.assert_validation(self.client.post(LEADS, body, format="json"))
        for changes in ({}, {"phone": None}, {"name": "Taylor", "admin": True}):
            self.assert_validation(
                self.client.patch(self.detail, {"version": 1, **changes}, format="json")
            )
        for body in (
            {"outcome": "Connected"},
            {"outcome": "Busy", "note": ""},
            {"outcome": "Connected", "note": "X" * 2001},
            {"outcome": "Connected", "note": "", "actor": "Kit"},
        ):
            self.assert_validation(self.client.post(self.detail + "calls/", body, format="json"))
        self.assertEqual(Lead.objects.get().name, "Casey")
        self.assertFalse(Call.objects.exists())

    def test_bounded_list_and_latest_calls_without_per_row_queries(self):
        for i in range(5):
            create_lead(self.teammate, name=f"Lead {i}")
        for i in range(27):
            log_call(self.teammate, self.lead.pk, outcome="Connected", note=f"Note {i}")
        with self.assertNumQueries(2):
            rows, count = lead_page(self.member, page_size=4)
            self.assertEqual(count, 6)
            self.assertEqual(len(LeadOutput(rows, many=True).data), 4)
        with self.assertNumQueries(2):
            lead, calls = lead_detail(self.member, self.lead.pk)
            self.assertEqual(LeadOutput(lead).data["owner"], "Alex Morgan")
            output = CallOutput(calls, many=True).data
        self.assertEqual(len(output), 25)
        self.assertTrue(all(row["actor"] == "river" for row in output))
        timestamps = [row["created_at"] for row in output]
        self.assertEqual(timestamps, sorted(timestamps, reverse=True))
        self.assertEqual(self.client.get(self.detail).json()["calls"], output)
