"""Future sessions reconnect without exposing one person's tastes to another."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from spoonmaster.companions import CompanionStore
from spoonmaster.locales import LocaleStore
from spoonmaster.places import my_places
from spoonmaster.research_flow import ResearchFlow
from spoonmaster.taste import MAX_PLACES, TasteError
from spoonmaster.taste_service import TasteService, owner_key, runtime_owner
from tests.test_companions import FAMILY
from tests.test_locales import SOURCES
from tests.test_taste import pref


def dm(user="one", **updates):
    return SimpleNamespace(
        platform="telegram", chat_type="dm", user_id=user, scope_id="", **updates
    )


class TasteServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.identity = None
        self.service = TasteService(lambda: self.root, identity=lambda s: self.identity)

        self.dining = ResearchFlow(self.service)
        self.service.invalidate_context = self.dining.invalidate_tastes

    def test_export_includes_all_saved_data_for_only_the_command_owner_even_when_paused(self):
        empty = json.loads(self.command("export"))
        self.assertEqual(empty["companions"], {})
        self.assertEqual(empty["city_sources"], [])
        self.assertEqual(empty["locale_memory"], "unset")
        path = self.root / "taste.sqlite3"
        for user, session, dish, city, memory in (
            ("one", "first", "ramen", "Tokyo", True),
            ("two", "other", "pasta", "Rome", False),
        ):
            self.command("enable", session=session, source=dm(user))
            self.feedback([pref(dish)], session=session)
            owner = owner_key(dm(user), None)
            my_places(
                self.service,
                dict(
                    action="places_save",
                    country_code="JP",
                    city=city,
                    name=dish,
                    address="1 Public Street",
                    collection="try",
                    tags=[dish],
                ),
                session,
            )
            CompanionStore(path).save_group(owner, user, FAMILY, None)
            LocaleStore(path).save_city(
                owner,
                {"country_code": "JP", "city": city, "sources": SOURCES, "retrieved_at": None},
            )
            LocaleStore(path).set_memory(owner, memory)
            self.command("pause", session=session, source=dm(user))
        # Reuse an already-bound session with a different command identity: owner is host-derived.
        for user, dish, city, memory in (
            ("one", "ramen", "Tokyo", "on"),
            ("two", "pasta", "Rome", "off"),
        ):
            exported = json.loads(self.command("export", source=dm(user)))
            self.assertFalse(exported["profile"]["enabled"])
            self.assertEqual([p["item"] for p in exported["profile"]["prefs"]], [dish])
            self.assertEqual([p["name"] for p in exported["places"]], [dish])
            self.assertEqual(
                exported["companions"], CompanionStore(path).read(owner_key(dm(user), None))
            )
            self.assertEqual(set(exported["companions"]), {user})
            self.assertEqual(exported["companions"][user]["household"], FAMILY)
            self.assertEqual([c["city"] for c in exported["city_sources"]], [city])
            self.assertEqual(exported["city_sources"][0]["sources"], SOURCES)
            self.assertEqual(exported["locale_memory"], memory)
        self.command("delete confirm")
        cleared = json.loads(self.command("export"))
        self.assertIsNone(cleared["profile"])
        self.assertEqual(cleared["places"], [])
        self.assertEqual(cleared["companions"], {})
        self.assertEqual(cleared["city_sources"], [])
        self.assertEqual(cleared["locale_memory"], "unset")
        self.assertEqual(
            json.loads(self.command("export", source=dm("two")))["locale_memory"], "off"
        )

    def test_bookmarks_are_private_to_the_bound_diner(self):
        self.command("enable")
        self.command("enable", session="other", source=dm("two"))
        save = dict(
            action="places_save",
            city="Tokyo",
            country_code="JP",
            name="Example",
            address="Sample street",
            collection="try",
            tags=["sushi"],
        )
        saved = json.loads(my_places(self.service, save, "first"))["saved"]
        listing = {"action": "places_list"}
        self.assertEqual(json.loads(my_places(self.service, listing, "other"))["places"], [])
        remove = {"action": "places_remove", "id": saved["id"]}
        self.assertIn("place_not_found", my_places(self.service, remove, "other"))
        self.assertEqual(json.loads(my_places(self.service, listing, "first"))["places"], [saved])

    def start(self):
        return json.loads(
            self.dining.start({"location": "Tokyo", "meal": "noodles"}, session_id="first")
        )["request_id"]

    def command(self, value, session="first", source=None, platform="telegram"):
        return self.service.command(
            value, source=source or dm(), platform=platform, session_id=session
        )

    def feedback(self, changes, session="first"):
        profile = json.loads(self.service.profile_tool({}, session_id=session))["profile"]
        return json.loads(
            self.service.feedback_tool(
                {
                    "changes": changes,
                    "provenance": "feedback",
                    "expected_revision": profile["revision"],
                },
                session_id=session,
            )
        )

    def test_opt_in_future_session_and_restart_keep_tastes(self):
        self.command("enable")
        saved = self.feedback([pref()])
        self.assertTrue(saved["saved"])
        self.service.forget("first")
        # Host metadata identifies the same person in a new session, without a reconnect command.
        restarted = TasteService(lambda: self.root, identity=lambda s: owner_key(dm(), None))
        result = json.loads(restarted.profile_tool({}, session_id="new-session"))
        self.assertEqual(result["profile"]["prefs"], saved["diff"]["added"])
        self.assertIsNone(restarted.bind_turn(session_id="new-session"))

    def test_profile_is_readable_while_export_and_tool_preserve_data(self):
        self.assertIn("haven't saved any tastes", self.command("profile"))
        self.command("enable")
        self.feedback(
            [
                pref("burger", kind="dish"),
                pref("sushi"),
                pref("crispy", kind="attribute"),
                pref("lively", kind="vibe"),
            ]
        )
        before = json.loads(self.command("export"))["profile"]
        shown = self.command("profile")
        self.assertIn("Your food profile", shown)
        self.assertIn("Food and drinks\n- Like: burger", shown)
        self.assertIn("Atmosphere\n- Like: lively", shown)
        self.assertIn("starting preferences", shown)
        for field in ("updated_at", "revision", "reported_once", before["prefs"][0]["id"]):
            self.assertNotIn(field, shown)
        self.assertEqual(json.loads(self.command("export"))["profile"], before)
        self.assertEqual(
            json.loads(self.service.profile_tool({}, session_id="first"))["profile"], before
        )

    def test_profile_preserves_dislike_context_and_paused_status(self):
        self.command("enable")
        self.feedback([pref("ramen", polarity=-1, scope="situational", context={"time": "lunch"})])
        self.command("pause")
        shown = self.command("profile")
        self.assertIn("Taste memory is paused", shown)
        self.assertIn("Prefer to avoid: ramen (time: lunch)", shown)

    def test_dine_compacts_tastes_without_losing_polarity_scope_or_context(self):
        self.command("enable")
        self.feedback(
            [
                pref("ramen", polarity=1),
                pref(
                    "noisy",
                    kind="vibe",
                    polarity=-1,
                    scope="situational",
                    context={"occasion": "business lunch"},
                ),
                pref("sweet", kind="attribute", polarity=0),
            ]
        )
        profile = self.service.read("first")
        flow = ResearchFlow(self.service)
        response = json.loads(
            flow.start({"location": "Tokyo", "meal": "noodles"}, session_id="first")
        )
        compact = response["taste_profile"]
        self.assertEqual(set(compact), {"enabled", "prefs"})
        self.assertTrue(compact["enabled"])
        expected = [
            {key: pref[key] for key in ("item", "kind", "polarity", "scope", "context")}
            for pref in profile["prefs"]
        ]
        self.assertEqual(compact["prefs"], expected)
        self.assertEqual([pref["polarity"] for pref in compact["prefs"]], [1, -1, 0])
        self.assertEqual(flow.requests["first"]["profile"], profile)
        self.assertEqual(self.service.read("first"), profile)
        for field in ("id", "updated_at", "provenance", "confidence", "version", "revision"):
            self.assertNotIn('"' + field + '"', json.dumps(compact))
        self.command("correct " + profile["prefs"][0]["id"] + " like")
        # Metadata is absent from context but still invalidates stale personalization.
        changed = json.loads(
            flow.present(
                {"request_id": response["request_id"], "candidates": [], "coverage": "No match."},
                session_id="first",
            )
        )
        self.assertEqual(changed["error"], "preferences_changed_restart_with_current_context")
        current = json.loads(
            flow.start({"location": "Tokyo", "meal": "noodles"}, session_id="first")
        )
        self.assertEqual(current["taste_profile"], compact)
        self.command("pause")
        response = json.loads(
            flow.start({"location": "Tokyo", "meal": "noodles"}, session_id="first")
        )
        self.assertIsNone(response["taste_profile"])

    def test_profile_tool_hides_paused_tastes_and_restores_them_on_enable(self):
        self.command("profile")
        self.assertEqual(
            json.loads(self.service.profile_tool({}, session_id="first")), {"profile": None}
        )
        self.command("enable")
        saved = self.feedback([pref("saffron noodles", kind="dish")])["diff"]["added"]
        self.command("pause")
        response = self.service.profile_tool({}, session_id="first")
        result = json.loads(response)
        self.assertEqual(result["error"], "storage_not_enabled")
        self.assertNotIn("profile", result)
        self.assertNotIn("saffron noodles", response)
        self.assertEqual(
            result["action"],
            "Use /spoon profile to view or /spoon enable to resume in a private chat.",
        )
        paused = self.service.read("first")
        self.assertFalse(paused["enabled"])
        self.assertEqual(paused["prefs"], saved)
        self.assertEqual(json.loads(self.command("export"))["profile"], paused)
        self.command("enable")
        restored = json.loads(self.service.profile_tool({}, session_id="first"))["profile"]
        self.assertTrue(restored["enabled"])
        self.assertEqual(restored["prefs"], saved)

    def test_identity_swap_shared_chat_and_model_supplied_owner_fail_closed(self):
        self.command("enable")
        self.feedback([pref()])
        self.identity = owner_key(dm("two"), None)
        self.assertIsNone(json.loads(self.service.profile_tool({}, session_id="first"))["profile"])
        self.identity = False  # Current host context is shared or mismatched.
        self.assertEqual(
            json.loads(self.service.profile_tool({}, session_id="first"))["error"],
            "private_context_required",
        )
        self.assertEqual(
            json.loads(self.service.profile_tool({"owner": "one"}, session_id="first"))["error"],
            "invalid_arguments",
        )
        shared = dm()
        shared.chat_type = "group"
        self.assertIn("private chat", self.command("enable", source=shared))
        self.assertIn("private chat", self.service.command("enable", session_id="missing"))

    def test_cli_session_reset_clears_binding_but_not_profile(self):
        self.service.command("enable", platform="cli", session_id="old")
        self.feedback([pref()], session="old")
        self.service.forget("old")
        self.assertIsNone(self.service.bind_turn(session_id="new", platform="cli"))
        self.assertEqual(
            json.loads(self.service.profile_tool({}, session_id="new"))["profile"]["prefs"][0][
                "item"
            ],
            "ramen",
        )

    def test_delete_and_export_are_targeted_and_storage_failure_has_no_success(self):
        self.command("enable")
        self.feedback([pref()])
        self.assertIn("ramen", self.command("export"))
        self.assertNotIn("deleted", self.command("delete"))
        self.assertIn("have been deleted", self.command("delete confirm"))
        self.assertEqual(
            json.loads(self.service.profile_tool({}, session_id="first"))["error"],
            "private_context_required",
        )
        self.command("enable")
        with patch(
            "spoonmaster.taste_service.TasteStore.feedback",
            side_effect=TasteError("storage_unavailable"),
        ):
            result = self.feedback([pref()])
        self.assertFalse(result["saved"])
        self.assertNotIn("diff", result)

    def test_runtime_adapter_uses_task_context_and_rejects_mismatch(self):
        values = {
            "HERMES_SESSION_KEY": "route",
            "HERMES_SESSION_ID": "new",
            "HERMES_SESSION_PLATFORM": "telegram",
            "HERMES_SESSION_CHAT_TYPE": "dm",
            "HERMES_SESSION_USER_ID": "one",
        }
        module = SimpleNamespace(
            bound_session_key=lambda: "route", get_session_env=lambda key: values.get(key, "")
        )
        with patch.dict("sys.modules", {"gateway.session_context": module}):
            self.assertEqual(runtime_owner("new"), owner_key(dm(), None))
            self.assertIs(runtime_owner("other"), False)
            values["HERMES_SESSION_CHAT_TYPE"] = "group"
            self.assertIs(runtime_owner("new"), False)
            values["HERMES_SESSION_CHAT_TYPE"] = "dm"
            values["HERMES_CRON_SESSION"] = "1"
            self.assertIs(runtime_owner("new"), False)

    def test_profile_paths_never_cross_registration_scopes(self):
        self.command("enable")
        self.feedback([pref()])
        second = TasteService(lambda: self.root / "other", identity=lambda s: owner_key(dm(), None))
        self.assertIsNone(json.loads(second.profile_tool({}, session_id="first"))["profile"])
        self.assertFalse((self.root / "other").exists())

    def test_memory_controls_explain_effect_without_json_and_enable_is_idempotent(self):
        self.assertIn("Taste memory is now on", self.command("enable"))
        before = self.service.read("first")
        response = self.command("enable")
        self.assertIn("already on", response)
        self.assertIn("does not turn restaurant search on or off", response)
        self.assertEqual(before, self.service.read("first"))
        self.assertIn("Food search still works", self.command("pause"))
        self.assertFalse(self.service.read("first")["enabled"])

    def test_feedback_enters_next_request_and_invalidates_old_work(self):
        self.command("enable")
        self.feedback([pref("sushi")])
        self.start()
        self.assertEqual(self.dining.requests["first"]["profile"]["prefs"][0]["item"], "sushi")
        self.feedback([pref("ramen")])
        self.assertNotIn("first", self.dining.requests)

    def test_delete_clears_requests_even_after_binding_eviction(self):
        self.command("enable")
        self.feedback([pref()])
        self.start()
        self.service.bindings.pop("first")
        self.command("delete confirm", session="new")
        self.assertNotIn("first", self.dining.requests)

    def test_other_process_delete_cannot_return_old_reason(self):
        self.command("enable")
        self.feedback([pref()])
        self.start()
        other = TasteService(lambda: self.root, identity=lambda s: None)
        other.command("delete confirm", source=dm(), session_id="other")
        self.assertIn("preferences changed", self.dining.why(session_id="first"))
        self.assertNotIn("first", self.dining.requests)

    def test_identity_swap_without_taste_profiles_cannot_reuse_evidence(self):
        self.command("profile")
        identifier = self.start()
        self.identity = owner_key(dm("two"), None)
        result = json.loads(
            self.dining.research(
                {"request_id": identifier},
                session_id="first",
            )
        )
        self.assertEqual(result["error"], "private_context_changed")

    def test_places_save_reports_full_and_can_update_at_cap(self):
        self.command("enable")
        save = {
            "action": "places_save",
            "city": "Tokyo",
            "country_code": "JP",
            "address": "Sample street",
            "collection": "try",
            "tags": ["sushi"],
        }
        for index in range(MAX_PLACES):
            result = json.loads(
                my_places(self.service, {**save, "name": f"Example {index}"}, "first")
            )
            self.assertIn("saved", result)
        full = {**save, "name": "New example"}
        self.assertEqual(
            json.loads(my_places(self.service, full, "first")), {"error": "places_full"}
        )
        updated = json.loads(
            my_places(self.service, {**save, "name": "Example 0", "tags": ["noodles"]}, "first")
        )["saved"]
        self.assertEqual(updated["tags"], ["noodles"])
        listed = json.loads(my_places(self.service, {"action": "places_list"}, "first"))["places"]
        self.assertEqual(len(listed), MAX_PLACES)
        self.assertIn(updated, listed)
