"""ElevenLabs character-quota fetcher: request shape, rows and skips."""

import json
import unittest
from unittest import mock

from tests import test_fixture_cases as base

API = base.API
FIXTURE = base.FIXTURES / "elevenlabs" / "ok.json"


class ElevenLabsTest(unittest.TestCase):
    def setUp(self):
        self._http = API._http_json
        self._secret = API._secret
        self._cached = API._won

    def tearDown(self):
        API._http_json = self._http
        API._secret = self._secret

    def _key(self, value):
        API._secret = lambda *names: value if names == ("ELEVENLABS_API_KEY",) else None

    def test_registered_with_expected_identity(self):
        meta = API.PROVIDER_META["elevenlabs"]
        self.assertEqual(
            (meta["name"], meta["tag"], meta["code"]), ("ElevenLabs", "Characters", "elevenlabs")
        )
        self.assertIn("elevenlabs", API.FETCH_ORDER)

    def test_no_key_skips_without_a_request(self):
        self._key(None)
        API._http_json = mock.Mock(side_effect=AssertionError("no request expected"))
        with self.assertRaises(API._Skip):
            API.fetch_elevenlabs()

    def test_request_uses_xi_api_key_and_subscription_path(self):
        self._key("test-key")
        seen = {}

        def fake(url, headers, **kw):
            seen["url"], seen["headers"] = url, headers
            return json.loads(FIXTURE.read_text(encoding="utf-8"))

        API._http_json = fake
        API.fetch_elevenlabs()
        self.assertEqual(seen["url"], "https://api.elevenlabs.io/v1/user/subscription")
        self.assertEqual(seen["headers"]["xi-api-key"], "test-key")
        self.assertNotIn("Authorization", seen["headers"])

    def test_row_is_monthly_credits_money_row(self):
        self._key("test-key")
        API._http_json = lambda url, headers, **kw: json.loads(FIXTURE.read_text(encoding="utf-8"))
        payload = API.fetch_elevenlabs()
        self.assertEqual(payload["id"], "elevenlabs")
        self.assertEqual(payload["status"], "ok")
        self.assertNotIn("windows", payload)
        (row,) = payload["money"]
        self.assertEqual(row["label"], "Monthly")
        self.assertEqual(row["cur"], "CREDITS")
        self.assertEqual(row["total"], 100000)
        self.assertEqual(row["left"], 100000 - 12345)
        self.assertEqual(row["resets_at"], API._iso_from_epoch(1800000000))

    def test_rejected_key_skips_quietly(self):
        self._key("test-key")

        def boom(url, headers, **kw):
            raise PermissionError("HTTP 401: credential rejected or entitlement missing")

        API._http_json = boom
        with self.assertRaises(API._Skip):
            API.fetch_elevenlabs()

    def test_missing_quota_is_an_error_not_a_zero_bar(self):
        self._key("test-key")
        API._http_json = lambda url, headers, **kw: {"character_count": 5}
        with self.assertRaises(API._ProviderError):
            API.fetch_elevenlabs()


if __name__ == "__main__":
    unittest.main()
