"""Bundled ladder data, private cache and explicit review without scout/network dispatch."""

import json
import re
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from spoonmaster.locales import (
    DATA,
    ROLES,
    LocaleService,
    LocaleStore,
    bundled,
    guide_data,
    place,
    source_url,
)
from spoonmaster.research_flow import ResearchFlow
from spoonmaster.taste import TasteError, TasteStore
from spoonmaster.taste_service import TasteService

SOURCES = [
    {
        "name": "Synthetic dining guide",
        "url": "https://example.com/dining",
        "role": "quality",
        "reason": "User-provided local guide; trust still needs review.",
    }
]


REGIONAL_CITIES = [
    ("BR", "Rio de Janeiro", []),
    ("BR", "São Paulo", ["são paulo", "sao paulo"]),
    ("CO", "Medellín", ["medellín", "medellin"]),
    ("CO", "Bogotá", ["bogotá", "bogota"]),
    ("CO", "Cartagena", ["cartagena de indias"]),
    ("CL", "Santiago", ["santiago de chile", "santiago chile"]),
    ("DK", "Copenhagen", ["København", "kobenhavn"]),
    ("NO", "Oslo", []),
    ("IT", "Milan", ["Milano", "milán"]),
    ("CH", "Geneva", ["Genève", "geneve", "genf", "ginebra"]),
    ("IE", "Dublin", ["dublín"]),
    ("ES", "Barcelona", []),
    ("ES", "Madrid", []),
    ("HK", "Hong Kong", ["香港"]),
    ("CN", "Shanghai", ["上海", "上海市"]),
    ("CN", "Beijing", ["北京", "北京市", "peking"]),
    ("CN", "Shenzhen", ["shenzen", "深圳", "深圳市"]),
    ("CN", "Guangzhou", ["广州", "廣州", "canton"]),
    ("CN", "Chongqing", ["重庆", "重慶", "重庆市"]),
    ("US", "Seattle", []),
    ("CA", "Vancouver", []),
    ("CA", "Toronto", []),
    ("CA", "Montréal", ["montréal", "montreal"]),
    ("IL", "Tel Aviv", ["tel aviv-yafo", "tel aviv yafo", "תל אביב", "תל אביב-יפו"]),
    ("AE", "Dubai", ["دبي", "dubái"]),
    ("AE", "Abu Dhabi", ["أبوظبي", "أبو ظبي", "abu dabi"]),
    ("SA", "Riyadh", ["riyahd", "الرياض", "riad"]),
    ("QA", "Doha", ["الدوحة"]),
    ("JO", "Amman", ["عمان", "عمّان", "amán"]),
    ("MY", "Kuala Lumpur", ["kl", "吉隆坡"]),
    ("VN", "Ho Chi Minh City", ["saigon", "Sài Gòn", "hcmc", "thành phố hồ chí minh", "tp.hcm"]),
    ("IN", "Delhi", ["new delhi", "नई दिल्ली", "दिल्ली"]),
    ("KR", "Busan", ["부산", "부산시", "부산광역시", "pusan"]),
]


class LocaleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "data"
        self.clock = [0]
        self.taste = TasteService(
            lambda: self.path,
            clock=lambda: self.clock[0],
            identity=lambda session: None,
        )
        self.taste.bind("chat", "local-cli")
        self.service = LocaleService(self.taste)
        self.store = LocaleStore(self.path / "taste.sqlite3")

    def tool(self, action="get", country="JP", city="Tokyo", session="chat", **extras):
        return json.loads(
            self.service.tool(
                {"action": action, "country_code": country, "city": city, **extras},
                session_id=session,
            )
        )

    def confirm(self, proposal, session="chat"):
        result = self.service.command(
            proposal["confirmation"].removeprefix("/spoon "), platform="cli", session_id=session
        )
        if result.startswith("{"):
            return json.loads(result)
        saved = "Saved source list" in result or "Remembered city sources" in result
        return {"saved": saved, "text": result}

    def test_japan_and_other_bundled_ladders_load_as_data_without_storage(self):
        result = self.tool()
        self.assertEqual(result["status"], "bundled")
        self.assertEqual(result["ladder"]["sources"][0]["name"], "Tabelog")
        self.assertEqual(result["ladder"]["sources"][-1]["access"], "disabled")
        self.assertEqual(result["ladder"]["sources"][1]["access"], "link_only")
        self.assertFalse(self.path.exists())
        for country in ("TH", "ID"):
            self.assertEqual(bundled(country)["status"], "bundled")
        self.assertEqual(bundled("KR")["status"], "scout_needed")

    def test_city_guides_match_local_names_and_keep_source_roles_distinct(self):
        cities = {
            "US": [
                "NYC",
                "SF",
                "Los Ángeles",
                "Chicago",
                "Miami",
                "Austin",
                "Boston",
                "Washington, D.C.",
                "Houston",
                "Dallas",
            ],
            "MX": ["Ciudad de México", "Guadalajara"],
            "FR": ["Paris"],
            "IT": ["Roma"],
            "GB": ["London"],
            "PT": ["Lisboa", "Porto"],
            "DE": ["München", "Berlin"],
            "NL": ["Amsterdam"],
            "KR": ["서울"],
            "SG": ["新加坡"],
            "AU": ["Sydney"],
        }
        names = set()
        for country, labels in cities.items():
            for label in labels:
                with self.subTest(city=label):
                    guide = bundled(country, label)["ladder"]
                    names.add(guide["name"])
                    self.assertTrue(guide["notes"])
                    self.assertIn("local_opinion", guide["sources"][0]["roles"])
                    self.assertTrue(
                        any(
                            "quality" in s["roles"] and "reddit.com" not in s["domains"]
                            for s in guide["sources"]
                        )
                    )
                    self.assertEqual(guide, bundled(country, guide["name"])["ladder"])
                    roles = {role for source in guide["sources"] for role in source["roles"]}
                    self.assertTrue({"quality", "local_opinion", "current_facts"} <= roles)
        self.assertEqual(len(names), 23)
        summary = self.service.command(
            "locale show US Washington, D.C.", platform="cli", session_id="chat"
        )
        self.assertIn("Washingtonian", summary)
        self.assertIsNone(bundled("US", "Paris")["ladder"])
        self.assertFalse(self.path.exists())

    def test_regional_city_guides_and_all_researched_aliases(self):
        data = guide_data()
        self.assertEqual(len(REGIONAL_CITIES), 33)
        for country, name, aliases in REGIONAL_CITIES:
            key = place(country, name)
            expected = data["cities"][key]
            for label in [name, *aliases]:
                with self.subTest(country=country, city=label):
                    result = self.tool(country=country, city=label)
                    self.assertEqual(result["status"], "bundled")
                    self.assertEqual(result["reviewed_on"], "2026-12-31")
                    self.assertEqual(result["ladder"], expected)
                    self.assertEqual(expected["name"], name)
                    self.assertEqual(data["aliases"].get(place(country, label), key), key)
                    self.assertTrue(
                        any(
                            {"local_opinion", "quality"} & set(source["roles"])
                            and source["domains"]
                            and all(
                                domain != "reddit.com" and not domain.endswith(".reddit.com")
                                for domain in source["domains"]
                            )
                            and source["access"] in ("search_or_user_content", "host_permitted")
                            for source in expected["sources"]
                        )
                    )
        self.assertFalse(self.path.exists())

    def test_regional_data_keys_domains_roles_and_loader_headroom(self):
        data = guide_data()
        self.assertEqual(len(data["cities"]), 58)
        self.assertLess(len(DATA.read_bytes()), 250_000)
        for country, name, aliases in REGIONAL_CITIES:
            key = place(country, name)
            with self.subTest(city=key):
                guide = data["cities"][key]
                self.assertEqual(key, place(country, guide["name"]))
                self.assertEqual(guide["reviewed_on"], "2026-12-31")
                for label in aliases:
                    alias = place(country, label)
                    target = data["aliases"].get(alias, alias)
                    self.assertEqual(target[:2], country)
                    self.assertIn(target, data["cities"])
                    self.assertEqual(target, key)
                for source in guide["sources"]:
                    self.assertTrue(source["roles"])
                    self.assertLessEqual(set(source["roles"]), set(ROLES))
                    self.assertIn(
                        source["access"],
                        ("search_or_user_content", "host_permitted", "link_only", "disabled"),
                    )
                    for domain in source["domains"]:
                        self.assertLessEqual(len(domain), 253)
                        self.assertRegex(domain, r"^[a-z0-9.-]+\.[a-z]{2,63}$")
                        for label in domain.split("."):
                            self.assertIsNotNone(
                                re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                            )

    def test_spoon_dine_keeps_every_regional_guide_local_and_compact(self):
        flow = ResearchFlow(self.taste, locales=self.service)
        for country, name, aliases in REGIONAL_CITIES:
            expected = guide_data()["cities"][place(country, name)]
            for label in [name, *aliases]:
                with self.subTest(country=country, city=label):
                    # Also exercise location-suffix lookup without an explicit city.
                    for explicit_city in (True, False):
                        args = {
                            "country_code": country,
                            "location": "Central district, " + label,
                            "meal": "lunch",
                        }
                        if explicit_city:
                            args["city"] = label
                        result = json.loads(flow.start(args, session_id="chat"))
                        self.assertNotIn("error", result)
                        self.assertEqual(
                            result["source_priorities"],
                            {
                                "status": "bundled",
                                "sources": expected["sources"],
                                "checked_at": "2026-12-31",
                                "memory": "unset",
                                "notes": expected["notes"],
                            },
                        )
                        self.assertNotIn("cities", result)
                        self.assertNotIn("countries", result)
                        # Bound context independently of the growing bundled dataset.
                        payload = json.dumps(result["source_priorities"], ensure_ascii=False)
                        self.assertLess(len(payload.encode("utf-8")), 6000)
        self.assertFalse(self.path.exists())

    def test_proposal_needs_direct_confirmation_and_survives_new_session_after_saving(self):
        result = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.confirm(result, "other")["error"], "confirmation_expired")
        self.assertTrue(self.confirm(result)["saved"])
        self.taste.bind("later", "local-cli")
        saved = self.tool(country="PT", city="lisbon", session="later")
        self.assertEqual(saved["status"], "confirmed")
        self.assertEqual(saved["saved_city_ladder"]["sources"], SOURCES)
        self.assertIsNone(TasteStore(self.store.path).read("local-cli"))

    def test_saved_ladders_are_owner_isolated_and_deletion_is_targeted(self):
        self.confirm(self.tool("propose", "PT", "Lisbon", sources=SOURCES))
        self.taste.bind("intruder", "other-owner")
        self.assertIsNone(
            self.tool(country="PT", city="Lisbon", session="intruder")["saved_city_ladder"]
        )
        self.confirm(self.tool("propose", "ES", "Madrid", sources=SOURCES))
        self.service.command("locale forget PT Lisbon", platform="cli", session_id="chat")
        self.assertIsNone(self.store.read_city("local-cli", place("PT", "Lisbon")))
        self.assertIsNotNone(self.store.read_city("local-cli", place("ES", "Madrid")))
        TasteStore(self.store.path).control("local-cli", "delete")
        self.assertIsNone(self.store.read_city("local-cli", place("ES", "Madrid")))

    def test_unsafe_urls_and_access_escalation_are_rejected(self):
        for url in (
            "http://example.com",
            "https://127.0.0.1",
            "https://localhost",
            "https://host.local",
            "https://user:secret@example.com",
            "https://example.com:8443",
            "https://example.com/?key=x",
            "https://example.com/#secret",
            "https://example.com/[click]",
            "javascript:alert(1)",
        ):
            with self.subTest(url=url):
                self.assertFalse(source_url(url))
                self.assertEqual(
                    self.tool("propose", "PT", "Lisbon", sources=[{**SOURCES[0], "url": url}])[
                        "error"
                    ],
                    "invalid_sources",
                )
        self.assertEqual(
            self.tool("propose", "PT", "Lisbon", sources=[{**SOURCES[0], "access": "scrape"}])[
                "error"
            ],
            "invalid_sources",
        )
        self.assertFalse(self.path.exists())

    def test_invalid_city_or_scope_fails_without_storage(self):
        for city in ("", "Tokyo site:private.com", "35.1,139.1", "Tokyo\nprivate", "x" * 81):
            self.assertEqual(self.tool("get", city=city)["error"], "invalid_locale")
        self.assertEqual(self.tool("get", session=None)["error"], "private_context_required")
        self.assertFalse(self.path.exists())

    def test_expired_and_cross_profile_tokens_fail_without_saving(self):
        result = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        self.clock[0] += 901
        self.assertEqual(self.confirm(result)["error"], "confirmation_expired")
        result = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        self.taste.state_directory = lambda: self.path / "other"
        self.assertEqual(self.confirm(result)["error"], "confirmation_expired")
        self.assertFalse(self.path.exists())

    def test_stale_saved_ladder_requires_review(self):
        self.confirm(self.tool("propose", "PT", "Lisbon", sources=SOURCES))
        with self.store.transaction() as db:
            row = db.execute("SELECT data FROM locales").fetchone()
            value = json.loads(row[0])
            value["reviewed_at"] = (datetime.now(timezone.utc) - timedelta(days=31)).isoformat()
            db.execute("UPDATE locales SET data=?", (json.dumps(value),))
        self.assertEqual(self.tool(country="PT", city="Lisbon")["status"], "review_required")

    def test_replacement_conflict_and_failed_write_do_not_claim_saved(self):
        self.confirm(self.tool("propose", "PT", "Lisbon", sources=SOURCES))
        pending = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        self.store.forget_city("local-cli", place("PT", "Lisbon"))
        self.assertEqual(self.confirm(pending)["error"], "locale_changed")
        pending = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        with patch.object(LocaleStore, "save_city", side_effect=TasteError("storage_unavailable")):
            self.assertFalse(self.confirm(pending)["saved"])
        self.assertTrue(self.confirm(pending)["saved"])

    def test_opt_in_persists_and_automatic_saving_stops_on_opt_out(self):
        self.assertEqual(self.store.memory_mode("local-cli"), "unset")
        self.assertFalse(self.path.exists())
        self.service.command("locale remember on", platform="cli", session_id="chat")
        result = self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        self.assertTrue(result["saved"])
        self.taste.bind("later", "local-cli")
        later = LocaleService(self.taste)
        context = later.source_context("PT", "Lisbon", "later")
        self.assertEqual(context["memory"], "on")
        self.assertEqual(context["sources"], SOURCES)
        later.command("locale remember off", platform="cli", session_id="later")
        proposed = self.tool("propose", "ES", "Madrid", sources=SOURCES)
        self.assertEqual(proposed["status"], "proposed")
        self.assertIsNone(self.store.read_city("local-cli", place("ES", "Madrid")))
        self.assertIsNotNone(self.store.read_city("local-cli", place("PT", "Lisbon")))
        TasteStore(self.store.path).control("local-cli", "delete")
        self.assertEqual(self.store.memory_mode("local-cli"), "unset")

    def test_source_opt_in_is_private_and_cannot_be_granted_by_tool_arguments(self):
        from types import SimpleNamespace

        group = SimpleNamespace(chat_type="group", platform="telegram", user_id="fixture")
        self.assertIn(
            "private", self.service.command("locale remember on", source=group, session_id="chat")
        )
        self.assertEqual(
            self.tool("propose", sources=SOURCES, remember=True)["error"], "invalid_arguments"
        )
        self.taste.bind("other", "other-owner")
        self.service.command("locale remember on", platform="cli", session_id="chat")
        self.assertEqual(self.service.source_context("PT", "Lisbon", "other")["memory"], "unset")
        self.assertEqual(self.store.memory_mode("other-owner"), "unset")

    def test_revocation_checked_in_write_transaction_and_memory_offer_is_advisory(self):
        item = {"country_code": "PT", "city": "Lisbon", "sources": SOURCES, "retrieved_at": None}
        self.store.set_memory("local-cli", True)
        self.store.set_memory("local-cli", False)
        with self.assertRaisesRegex(TasteError, "source_memory_not_enabled"):
            self.store.save_city("local-cli", item, automatic=True)
        service = LocaleService(self.taste, has_plugin=lambda name: name == "memory")
        self.assertIn("Separate user", service.memory_hint())
        self.assertIsNone(self.store.read_city("local-cli", place("PT", "Lisbon")))

    def test_query_url_repair_keeps_valid_source_and_saves_after_correction(self):
        self.store.set_memory("local-cli", True)
        venue = {**SOURCES[0], "url": "https://venue.example.com/shop?id=12"}
        result = self.tool("propose", "PT", "Lisbon", sources=[SOURCES[0], venue])
        self.assertEqual(result["invalid_indices"], [1])
        self.assertIn("homepage", result["repair"])
        self.assertIsNone(self.store.read_city("local-cli", place("PT", "Lisbon")))
        venue["url"] = "https://venue.example.com/"
        self.assertTrue(self.tool("propose", "PT", "Lisbon", sources=[SOURCES[0], venue])["saved"])

    def test_choice_opt_in_and_stale_sources_remain_refreshable_leads(self):
        choices = []

        def choose(question, options):
            choices.extend(options)
            return options[0]

        service = LocaleService(self.taste, ask_choice=choose)
        self.assertIn(
            "memory is on", service.command("locale memory", platform="cli", session_id="chat")
        )
        self.assertEqual(len(choices), 2)
        self.tool("propose", "PT", "Lisbon", sources=SOURCES)
        with self.store.transaction() as db:
            value = json.loads(db.execute("SELECT data FROM locales").fetchone()[0])
            value["reviewed_at"] = (datetime.now(timezone.utc) - timedelta(days=31)).isoformat()
            db.execute("UPDATE locales SET data=?", (json.dumps(value),))
        context = service.source_context("PT", "Lisbon", "chat")
        self.assertEqual(context["status"], "review_required")
        self.assertEqual(context["sources"], SOURCES)
