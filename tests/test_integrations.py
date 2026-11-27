import json
import unittest
from unittest.mock import patch

from benchoryx.integrations import probe_integration, _request, SYNTHETIC_ID


class IntegrationTests(unittest.TestCase):
    @patch("benchoryx.integrations._request")
    def test_reject_nonlocal_origins(self, request):
        for origin in ("http://example.com", "http://127.0.0.1.example.com",
                       "http://localhost@evil.example", "http://127.0.0.2",
                       "https://localhost", "http://localhost/path",
                       "http://localhost?token=secret", "http://localhost:99999"):
            with self.subTest(origin=origin):
                result = probe_integration("sekatrag", origin)
                self.assertEqual(result["status"], "unsupported")
                self.assertNotIn("secret", json.dumps(result))
        request.assert_not_called()

    @patch("benchoryx.integrations._request")
    def test_sekatrag(self, request):
        request.side_effect = [(200, {"status": "ok"}), (401, None)]
        result = probe_integration("sekatrag")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(request.call_args.args[2],
                         f"/orgs/{SYNTHETIC_ID}/documents/{SYNTHETIC_ID}")

    @patch("benchoryx.integrations._request")
    def test_scoperyn(self, request):
        request.side_effect = [(200, {"status": "ok"}), (401, None), (401, None)]
        result = probe_integration("scoperyn")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(request.call_args.args[4]["tool"], "customer.read")

    @patch("benchoryx.integrations._request")
    def test_unavailable(self, request):
        request.side_effect = ConnectionRefusedError("secret")
        result = probe_integration("sekatrag")
        self.assertEqual(result["status"], "unavailable")
        self.assertNotIn("secret", json.dumps(result))

    @patch("benchoryx.integrations._request")
    def test_wrong_status_and_missing_route(self, request):
        for code, expected in [(200, "error"), (302, "error"), (404, "unsupported")]:
            request.side_effect = [(200, {"status": "ok"}), (code, None)]
            self.assertEqual(probe_integration("sekatrag")["status"], expected)

    @patch("benchoryx.integrations.http.client.HTTPConnection")
    def test_no_redirect_or_proxy(self, connection):
        conn = connection.return_value
        conn.getresponse.return_value.status = 302
        self.assertEqual(_request(3000, "GET", "/health", 1), (302, None))
        connection.assert_called_once_with("127.0.0.1", 3000, timeout=1)
        conn.request.assert_called_once()
        conn.close.assert_called_once()

    @patch("benchoryx.integrations._request")
    def test_invalid_timeout(self, request):
        for timeout in (0, 6, float("nan")):
            self.assertEqual(probe_integration("scoperyn", timeout=timeout)["status"], "unsupported")
        request.assert_not_called()
