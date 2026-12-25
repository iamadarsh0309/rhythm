from django.test import SimpleTestCase


class RequestLimitTests(SimpleTestCase):
    def test_oversize_request_stops_before_session_lookup(self):
        response = self.client.post(
            "/api/v1/session/",
            data={"username": "x" * 65536, "password": "irrelevant"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json()["code"], "too_large")
