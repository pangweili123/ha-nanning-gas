"""Offline tests for the meter API boundary."""

from datetime import datetime
import importlib
import json
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import patch, sentinel

import requests


PACKAGE = "_nanning_gas_offline_tests"
COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "nanning_gas"
NOW = datetime(2090, 1, 3, 12)
AUTH = {
    "ic_card_code": sentinel.meter_reference,
    "access_token": sentinel.credential,
    "user_id": sentinel.account_reference,
}


def reading(**changes):
    data = {"dataTime": "2090-01-03 11:00:00", "gas": "4.25", "effeGas": "-0.5"}
    data.update(changes)
    return {"status": 1, "data": data}


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = ModuleType(PACKAGE)
        package.__path__ = [str(COMPONENT)]
        sys.modules[PACKAGE] = package
        cls.addClassCleanup(cls.remove_test_modules)
        cls.api = importlib.import_module(f"{PACKAGE}.api")

    @staticmethod
    def remove_test_modules():
        for name in tuple(sys.modules):
            if name == PACKAGE or name.startswith(f"{PACKAGE}."):
                del sys.modules[name]

    def setUp(self):
        self.enterContext(patch.object(requests.Session, "request", side_effect=AssertionError("Network disabled")))
        self.post = self.enterContext(patch.object(self.api.requests, "post", autospec=True))
        self.enterContext(patch.object(self.api, "now_local", return_value=NOW))

    def respond(self, status, body=None, *, raw=None, retry_after=None):
        response = requests.Response()
        response.status_code = status
        response.encoding = "utf-8"
        response._content = raw if raw is not None else json.dumps(body).encode("utf-8")
        if retry_after is not None:
            response.headers["Retry-After"] = retry_after
        self.post.return_value = response

    def assert_failure(self, code, action, *, delay=None):
        with self.assertRaises(self.api.Failure) as caught:
            action()
        error = caught.exception
        self.assertEqual((error.code, error.delay, str(error)), (code, delay, code))

    def test_fetch_parses_reading_and_sets_request_limits(self):
        self.respond(200, reading())
        self.assertEqual(
            self.api.fetch(AUTH),
            {"time": "2090-01-03 11:00:00", "gas": 4.25, "balance": -0.5},
        )
        self.post.assert_called_once_with(
            self.api.API_URL,
            data={"icCardCode": sentinel.meter_reference},
            headers={
                "accessToken": sentinel.credential,
                "accessFrom": "yphpaymp",
                "userId": sentinel.account_reference,
                "platform": "mp-weixin",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            timeout=(5, 15),
            allow_redirects=False,
        )

    def test_offset_is_normalized(self):
        self.respond(200, reading(dataTime="2090-01-03T03:00:00+00:00"))
        self.assertEqual(self.api.fetch(AUTH)["time"], "2090-01-03 11:00:00")

    def test_invalid_json_or_envelope(self):
        self.respond(200, raw=b"malformed synthetic response")
        self.assert_failure("invalid", lambda: self.api.fetch(AUTH))
        for body in ([], {}, {"status": 1, "data": []}, {"status": 1, "data": {}}):
            with self.subTest(body=body):
                self.respond(200, body)
                self.assert_failure("invalid", lambda: self.api.fetch(AUTH))

    def test_invalid_readings(self):
        for changes in (
            {"dataTime": "2090-01-03"},
            {"dataTime": "2090-01-03 12:10:01"},
            {"dataTime": "1999-12-31 23:59:59"},
            {"gas": -1},
            {"gas": True},
            {"gas": "NaN"},
            {"effeGas": "Infinity"},
            {"effeGas": None},
        ):
            with self.subTest(changes=changes):
                self.respond(200, reading(**changes))
                self.assert_failure("invalid", lambda: self.api.fetch(AUTH))

    def test_http_errors_ignore_response_body(self):
        for status, code in ((302, "service"), (400, "service"), (401, "auth"),
                             (403, "auth"), (500, "service"), (503, "service")):
            with self.subTest(status=status):
                self.respond(status, raw=b"synthetic non-JSON error detail")
                self.assert_failure(code, lambda: self.api.fetch(AUTH))

    def test_service_errors_hide_message_details(self):
        for message, code in (("登录失效 synthetic detail", "auth"), ("synthetic detail", "service")):
            with self.subTest(code=code):
                self.respond(200, {"status": 0, "msg": message})
                self.assert_failure(code, lambda: self.api.fetch(AUTH))

    def test_retry_after_uses_bounded_delay(self):
        for status, header, delay in ((429, "5", 60), (429, "120", 120),
                                      (429, "999999", 86400), (429, None, 3600),
                                      (429, "invalid", 3600), (503, "180", 180)):
            with self.subTest(status=status, header=header):
                self.respond(status, retry_after=header)
                self.assert_failure("limited", lambda: self.api.fetch(AUTH), delay=delay)

    def test_timeout_hides_exception_details(self):
        self.post.side_effect = requests.Timeout("synthetic network detail")
        self.assert_failure("network", lambda: self.api.fetch(AUTH))

    def test_accepts_initial_and_unchanged_readings(self):
        sample = self.api.parse(reading(), NOW)
        self.api.validate(sample, None)
        self.api.validate(sample, sample.copy())

    def test_rejects_older_reading(self):
        previous = self.api.parse(reading(), NOW)
        sample = self.api.parse(reading(dataTime="2090-01-03 10:00:00"), NOW)
        self.assert_failure("rollback", lambda: self.api.validate(sample, previous))

    def test_rejects_decrease_and_excessive_increase(self):
        previous = self.api.parse(reading(dataTime="2090-01-01 11:00:00"), NOW)
        self.api.validate(self.api.parse(reading(gas=44.25), NOW), previous)
        for total in (4.0, 44.5):
            with self.subTest(total=total):
                sample = self.api.parse(reading(gas=total), NOW)
                self.assert_failure("anomaly", lambda: self.api.validate(sample, previous))
