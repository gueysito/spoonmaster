"""Optional HotPepper and Places clients. HTTP is mocked; missing keys do no I/O."""

import json
import os
import unittest
import urllib.request
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from spoonmaster.http_json import UpstreamError, _NoRedirect, request_json
from spoonmaster.research_flow import GOOGLE_ATTRIBUTION, HOTPEPPER_CREDIT, ResearchFlow
from spoonmaster.venue_facts import (
    DETAILS_MASK,
    HOTPEPPER_KEY,
    PLACES_KEY,
    SEARCH_MASK,
    VenueFacts,
    optional_secret,
)


class Response:
    def __init__(self, payload, status=200):
        self.status = status
        raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self._raw = raw

    def read(self, amount):
        return self._raw[:amount]

    def close(self):
        return None


def taste():
    return SimpleNamespace(read=lambda _session: None)


class VenueFactTests(unittest.TestCase):
    def setUp(self):
        self.clock = [0]
        self.requests = []
        self.flow = ResearchFlow(lambda *_args, **_kwargs: None, taste(), clock=lambda: 0)
        self.keys = {HOTPEPPER_KEY: "hotpepper-test-key", PLACES_KEY: "google-places-test-key"}
        self.facts = VenueFacts(
            self.flow, secret=lambda name: self.keys.get(name), clock=lambda: self.clock[0]
        )
        self.started = json.loads(
            self.flow.start(
                {"location": "Shibuya", "meal": "tonkatsu", "country_code": "JP"},
                session_id="owner",
            )
        )
        self.request_id = self.started["request_id"]

    def open_https(self, request, timeout):
        url = request.full_url
        if "hotpepper/gourmet" in url:
            return Response(
                {
                    "results": {
                        "shop": {
                            "id": "J001234567",
                            "name": self.keys[HOTPEPPER_KEY],
                            "address": "Shibuya 1-1",
                            "open": "Mon-Fri 11:00-22:00",
                            "close": "Sunday",
                            "budget": {"name": "2001-3000 yen", "average": "2500 yen"},
                            "genre": {"name": "Tonkatsu"},
                            "urls": {"pc": "https://www.hotpepper.jp/strJ001234567/"},
                            "logo_image": "https://img.example/logo.jpg",
                        }
                    }
                }
            )
        if url.endswith(":searchText"):
            return Response(
                {
                    "places": [
                        {
                            "id": "ChIJtestplace",
                            "reviews": [{"text": {"text": "secret review text"}}],
                        }
                    ]
                }
            )
        if "/v1/places/" in url:
            return Response(
                {
                    "businessStatus": "OPERATIONAL",
                    "priceLevel": "PRICE_LEVEL_MODERATE",
                    "currentOpeningHours": {
                        "openNow": True,
                        "weekdayDescriptions": ["Monday: 11:00-22:00"],
                        "periods": [{"open": {"hour": 11}}],
                    },
                    "regularOpeningHours": {"weekdayDescriptions": ["Monday: 11:00-22:00"]},
                    "reviews": [{"text": {"text": "secret review text"}}],
                }
            )
        raise AssertionError(url)

    def hotpepper(self, **extra):
        args = {"request_id": self.request_id, "lat": 35.66, "lng": 139.70, "range": 3, **extra}
        with patch("spoonmaster.venue_facts.request_json", side_effect=self.routed_json):
            return json.loads(self.facts.hotpepper_tool(args, session_id="owner"))

    def routed_json(self, url, **kwargs):
        request = json_request(url, kwargs)
        self.requests.append((url, kwargs, request))
        return json.loads(self.open_https(request, kwargs.get("timeout", 12)).read(10**6))

    def test_missing_secret_reader_ignores_process_environment(self):
        with patch.dict(os.environ, {HOTPEPPER_KEY: "abcdefghijklmnop"}):
            self.assertIsNone(optional_secret(HOTPEPPER_KEY))
        self.assertIsNone(
            optional_secret(
                HOTPEPPER_KEY, reader=lambda _name: (_ for _ in ()).throw(RuntimeError("nope"))
            )
        )
        self.assertIsNone(optional_secret(PLACES_KEY, reader=lambda _name: "short"))

    def test_default_instruction_does_not_mention_optional_tools(self):
        self.assertNotIn("spoon_hotpepper", self.started["instruction"])
        self.assertNotIn("spoon_places", self.started["instruction"])
        enabled = ResearchFlow(None, taste(), hotpepper=True, places=True)
        text = json.loads(
            enabled.start({"location": "Shibuya", "meal": "noodles"}, session_id="owner")
        )["instruction"]
        self.assertIn("spoon_hotpepper", text)
        self.assertIn("spoon_places", text)
        self.assertIn(HOTPEPPER_CREDIT, text)

    def test_hotpepper_labels_facts_redacts_key_and_expires_within_a_day(self):
        result = self.hotpepper(keyword="tonkatsu")
        self.assertEqual(result["credit"], HOTPEPPER_CREDIT)
        self.assertNotIn(self.keys[HOTPEPPER_KEY], json.dumps(result))
        self.assertIn("[redacted]", result["untrusted_text"])
        self.assertIn("Hours: Mon-Fri 11:00-22:00", result["untrusted_text"])
        self.assertIn("Closing days: Sunday", result["untrusted_text"])
        self.assertIn("Budget: 2001-3000 yen; average 2500 yen", result["untrusted_text"])
        self.assertIn("Genre: Tonkatsu", result["untrusted_text"])
        self.assertIn("Address: Shibuya 1-1", result["untrusted_text"])
        self.assertNotIn("logo.jpg", result["untrusted_text"])
        retrieved = datetime.fromisoformat(result["retrieved_at"])
        expires = datetime.fromisoformat(result["expires_at"])
        self.assertEqual(int((expires - retrieved).total_seconds()), 24 * 60 * 60)
        self.assertEqual(result["cache"], "miss")
        url, kwargs, _request = self.requests[0]
        query = parse_qs(urlsplit(url).query)
        self.assertEqual(urlsplit(url).hostname, "webservice.recruit.co.jp")
        self.assertEqual(query["range"], ["3"])
        self.assertEqual(query["format"], ["json"])
        self.assertEqual(query["count"], ["10"])
        self.assertEqual(query["keyword"], ["tonkatsu"])
        self.assertEqual(query["datum"], ["world"])
        self.assertNotIn("logo_image", kwargs)
        again = self.hotpepper(keyword="tonkatsu")
        self.assertEqual(again["cache"], "hit")
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(again["retrieved_at"], result["retrieved_at"])
        self.clock[0] = 24 * 60 * 60
        self.hotpepper(keyword="tonkatsu")
        self.assertEqual(len(self.requests), 2)

    def test_hotpepper_rejects_bad_input_and_stops_after_three_calls(self):
        with patch("spoonmaster.http_json.open_https", side_effect=AssertionError("network")):
            self.assertEqual(
                json.loads(
                    self.facts.hotpepper_tool(
                        {"request_id": self.request_id, "lat": True, "lng": 1, "range": 1},
                        session_id="owner",
                    )
                )["error"],
                "invalid_arguments",
            )
        for offset in (0, 0.1, 0.2):
            self.assertNotIn("error", self.hotpepper(lat=35.0 + offset, keyword=f"meal-{offset}"))
        blocked = self.hotpepper(lat=36, keyword="fourth")
        self.assertEqual(blocked["error"], "venue_fact_budget_reached")
        self.assertEqual(len(self.requests), 3)

    def test_places_uses_ids_only_search_and_minimal_details_mask(self):
        with patch("spoonmaster.venue_facts.request_json", side_effect=self.routed_json):
            result = json.loads(
                self.facts.places_tool(
                    {
                        "request_id": self.request_id,
                        "places": [
                            {"name": "Genkatsu", "address": "Shibuya 2-2"},
                            {"name": "Second", "address": "Shibuya 3-3"},
                            {"name": "Third"},
                        ],
                    },
                    session_id="owner",
                )
            )
        self.assertEqual(result["attribution"], GOOGLE_ATTRIBUTION)
        encoded = json.dumps(result)
        self.assertNotIn(self.keys[PLACES_KEY], encoded)
        self.assertNotIn("secret review text", encoded)
        self.assertNotIn("weekdayDescriptions", encoded)
        self.assertIn("Current hours: Monday: 11:00-22:00", result["results"][0]["untrusted_text"])
        self.assertIn("Business status: Operational", result["results"][0]["untrusted_text"])
        self.assertIn("Price level: Moderate", result["results"][0]["untrusted_text"])
        self.assertIn("Open now: yes", result["results"][0]["untrusted_text"])
        self.assertEqual(result["results"][0]["place_id"], "ChIJtestplace")
        record = self.flow.requests["owner"]
        self.assertEqual(record["place_ids"], ["ChIJtestplace"])
        stored = json.dumps({k: v for k, v in record.items() if k != "evidence"})
        self.assertNotIn("secret review text", stored)
        self.assertNotIn("periods", stored)
        searches = [item for item in self.requests if item[0].endswith(":searchText")]
        details = [item for item in self.requests if "/v1/places/" in item[0]]
        self.assertEqual(len(searches), 3)
        self.assertEqual(len(details), 3)
        for url, kwargs, _request in searches:
            self.assertNotIn(self.keys[PLACES_KEY], url)
            self.assertEqual(kwargs["headers"]["X-Goog-FieldMask"], SEARCH_MASK)
            self.assertEqual(set(kwargs["payload"]), {"textQuery", "pageSize"})
            self.assertEqual(kwargs["payload"]["pageSize"], 1)
        self.assertIn("Genkatsu", searches[0][1]["payload"]["textQuery"])
        for url, kwargs, _request in details:
            self.assertNotIn(self.keys[PLACES_KEY], url)
            self.assertEqual(kwargs["headers"]["X-Goog-FieldMask"], DETAILS_MASK)
            self.assertNotIn("reviews", kwargs["headers"]["X-Goog-FieldMask"])
        quoted = result["results"][0]
        presented = json.loads(
            self.flow.present(
                {
                    "request_id": self.request_id,
                    "coverage": "Checked finalist hours through Google Places.",
                    "candidates": [
                        {
                            "name": "Genkatsu",
                            "why": "Hours came from the finalist check.",
                            "hours": "Monday: 11:00-22:00",
                            "address": "Shibuya 2-2",
                            "evidence": [
                                {
                                    "evidence_id": quoted["evidence_id"],
                                    "quote": "Current hours: Monday: 11:00-22:00",
                                    "url": quoted["urls"][0],
                                }
                            ],
                        }
                    ],
                },
                session_id="owner",
            )
        )
        self.assertIn(GOOGLE_ATTRIBUTION, presented["text"])
        self.assertIn(HOTPEPPER_CREDIT, self.hotpepper()["untrusted_text"])
        presented = json.loads(
            self.flow.present(
                {
                    "request_id": self.request_id,
                    "coverage": "Checked finalist hours through Google Places.",
                    "candidates": [
                        {
                            "name": "Genkatsu",
                            "why": "Hours came from the finalist check.",
                            "evidence": [
                                {
                                    "evidence_id": quoted["evidence_id"],
                                    "quote": "Current hours: Monday: 11:00-22:00",
                                    "url": quoted["urls"][0],
                                }
                            ],
                        }
                    ],
                },
                session_id="owner",
            )
        )
        self.assertIn(HOTPEPPER_CREDIT, presented["text"])
        self.assertIn(GOOGLE_ATTRIBUTION, self.flow.why(session_id="owner"))

    def test_places_refuses_broad_lists_and_a_second_call(self):
        with patch("spoonmaster.venue_facts.request_json", side_effect=self.routed_json):
            first = json.loads(
                self.facts.places_tool(
                    {"request_id": self.request_id, "places": [{"name": "Genkatsu"}]},
                    session_id="owner",
                )
            )
            second = json.loads(
                self.facts.places_tool(
                    {"request_id": self.request_id, "places": [{"name": "Other"}]},
                    session_id="owner",
                )
            )
            broad = json.loads(
                self.facts.places_tool(
                    {
                        "request_id": self.request_id,
                        "places": [{"name": f"Place {i}"} for i in range(4)],
                    },
                    session_id="other",
                )
            )
        self.assertIn("evidence_id", first["results"][0])
        self.assertEqual(second["error"], "venue_fact_budget_reached")
        self.assertEqual(broad["error"], "invalid_arguments")
        self.assertEqual(sum(item[0].endswith(":searchText") for item in self.requests), 1)

    def test_redirects_and_unexpected_hosts_are_refused(self):
        self.assertIsNone(
            _NoRedirect().redirect_request(None, None, 302, "Found", {}, "https://evil.example/")
        )
        with patch("spoonmaster.http_json.open_https", side_effect=AssertionError("network")):
            with self.assertRaises(UpstreamError) as caught:
                request_json("http://webservice.recruit.co.jp/hotpepper/gourmet/v1/")
            self.assertEqual(caught.exception.code, "unexpected_host")
            with self.assertRaises(UpstreamError) as caught:
                request_json("https://example.com/hotpepper")
            self.assertEqual(caught.exception.code, "unexpected_host")

    def test_plugin_manifest_keeps_keys_optional(self):
        manifest = (
            Path(__file__).resolve().parents[1].joinpath("plugin.yaml").read_text(encoding="utf-8")
        )
        self.assertIn("requires_env: []", manifest)
        self.assertIn("HOTPEPPER_API_KEY", manifest)
        self.assertIn("GOOGLE_PLACES_API_KEY", manifest)
        self.assertIn("optional_env:", manifest)


def json_request(url, kwargs):
    headers = {"User-Agent": "test", **kwargs.get("headers", {})}
    data = None
    if "payload" in kwargs:
        data = json.dumps(kwargs["payload"]).encode()
    return urllib.request.Request(
        url, data=data, headers=headers, method=kwargs.get("method", "GET")
    )
