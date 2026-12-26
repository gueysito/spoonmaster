"""Real SQLite, consent, private identity and outing isolation for saved dining parties."""

import copy
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from spoonmaster.companions import CompanionService, CompanionStore
from spoonmaster.research_flow import ResearchFlow
from spoonmaster.taste import TasteError, TasteStore
from spoonmaster.taste_service import TasteService

FAMILY = {
    "members": [
        {"age": 8, "dietary_restrictions": ["peanut allergy"], "liked_cuisines": ["ramen"]},
        {"age": 35, "dietary_restrictions": [], "liked_cuisines": ["sushi"]},
    ]
}


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / "data"
        self.clock = [0]
        self.taste = TasteService(
            lambda: self.directory,
            clock=lambda: self.clock[0],
            identity=lambda session: None,
        )
        self.taste.bind("chat", "local-cli")
        self.dining = ResearchFlow(self.taste, clock=lambda: self.clock[0])
        self.flow = CompanionService(self.taste, self.dining)
        self.store = CompanionStore(self.directory / "taste.sqlite3")

    def tool(self, args, session="chat"):
        return json.loads(self.flow.tool(args, session_id=session))

    def command(self, args, session="chat", **kwargs):
        return self.flow.command(args, session_id=session, platform="cli", **kwargs)

    def prepare(self, label="family", household=None):
        return self.tool(
            {
                "action": "prepare",
                "label": label,
                "household": FAMILY if household is None else household,
            }
        )

    def save(self, label="family", household=None):
        preview = self.prepare(label, household)
        return json.loads(self.command(preview["confirmation"].removeprefix("/spoon ")))

    def search(self):
        return json.loads(
            self.dining.start({"location": "Tokyo", "meal": "noodles"}, session_id="chat")
        )["request_id"]

    def recall(self, identifier, members=None):
        return self.tool(
            {
                "action": "recall",
                "label": "family",
                "request_id": identifier,
                "members": members or [1, 2],
            }
        )

    def activate(self):
        self.save()
        identifier = self.search()
        preview = self.recall(identifier)
        self.command(preview["confirmation"].removeprefix("/spoon "))
        return identifier

    def test_prepare_is_transient_and_sensitive_consent_cannot_be_a_tool_argument(self):
        preview = self.prepare()
        self.assertFalse(self.directory.exists())
        self.assertEqual(preview["preview"]["after"], FAMILY)
        self.assertIn("save-sensitive", preview["confirmation"])
        command = preview["confirmation"].removeprefix("/spoon ")
        denied = json.loads(self.command(command.replace("save-sensitive", "save")))
        self.assertEqual(denied["error"], "sensitive_consent_required")
        self.assertFalse(self.directory.exists())
        self.assertEqual(
            self.tool({"action": "save", "label": "family", "consent": True})["error"],
            "invalid_arguments",
        )
        self.assertTrue(json.loads(self.command(command))["saved"])
        self.assertEqual(self.store.read("local-cli")["family"]["household"], FAMILY)
        self.assertIsNone(TasteStore(self.store.path).read("local-cli"))
        self.assertEqual(self.store.path.stat().st_mode & 0o777, 0o600)

    def test_new_sessions_recall_available_groups_without_activating_them(self):
        self.save()
        self.taste.bind("later", "local-cli")
        later = CompanionService(self.taste, self.dining)
        context = json.loads(later.tool({"action": "list"}, session_id="later"))
        self.assertIn("family", context["groups"])
        self.assertNotIn("peanut", json.dumps(context))
        self.assertEqual(later.active, {})
        self.assertEqual(self.tool({"action": "list"})["groups"], ["family"])
        self.assertEqual(
            self.tool({"action": "view", "label": "family"})["group"]["household"], FAMILY
        )

    def test_recall_subset_requires_confirmation_and_only_changes_one_search(self):
        self.save()
        identifier = self.search()
        preview = self.recall(identifier, [2])
        self.assertIsNone(self.flow.context("chat", identifier))
        self.command(preview["confirmation"].removeprefix("/spoon "))
        result = self.flow.context("chat", identifier)
        self.assertEqual(result["members"], [FAMILY["members"][1]])
        next_id = self.search()
        self.assertIsNone(self.flow.context("chat", next_id))
        self.assertEqual(self.store.read("local-cli")["family"]["household"], FAMILY)

    def test_correction_preserves_other_groups_and_returns_exact_diff(self):
        self.save()
        self.save("coworkers", {"members": [{"liked_cuisines": ["sushi"]}]})
        coworker = self.store.read("local-cli")["coworkers"]
        corrected = copy.deepcopy(FAMILY)
        corrected["members"][0]["age"] = 9
        result = self.save(household=corrected)
        self.assertEqual(result["diff"]["before"], FAMILY)
        self.assertEqual(result["diff"]["after"], corrected)
        self.assertEqual(self.store.read("local-cli")["coworkers"], coworker)

    def test_wrong_session_owner_shared_chat_and_forged_scope_cannot_confirm(self):
        preview = self.prepare()
        command = preview["confirmation"].removeprefix("/spoon ")
        self.assertEqual(
            json.loads(self.command(command, "other"))["error"], "confirmation_expired"
        )
        group = SimpleNamespace(chat_type="group", platform="telegram", user_id="fixture")
        self.assertIn("private", self.command(command, source=group))
        self.taste.bind("intruder", "other-owner")
        self.assertEqual(self.tool({"action": "list"}, "intruder")["groups"], [])
        self.assertEqual(
            self.tool(
                {"action": "prepare", "label": "family", "household": FAMILY, "owner": "local-cli"}
            )["error"],
            "invalid_arguments",
        )
        self.assertFalse(self.directory.exists())

    def test_stale_confirmation_and_changed_profile_fail_closed(self):
        self.save()
        identifier = self.search()
        preview = self.recall(identifier)
        prior = self.store.read("local-cli")["family"]
        self.store.save_group("local-cli", "family", {"members": []}, prior["revision"])
        result = json.loads(self.command(preview["confirmation"].removeprefix("/spoon ")))
        self.assertEqual(result["error"], "companions_changed")
        self.assertFalse(self.flow.active)

    def test_active_party_retains_native_evidence_while_writer_lock_is_held(self):
        identifier = self.activate()
        self.assertEqual(self.flow.context("chat", identifier), FAMILY)
        event = {
            "tool_name": "browser_exec",
            "args": {"session": "spoon-" + identifier, "code": "never executed"},
            "session_id": "chat",
            "tool_call_id": "party-read",
            "turn_id": "turn",
        }
        self.dining.before_tool(**event)
        record = self.dining.requests["chat"]
        self.assertEqual(record["native_calls"]["party-read"]["status"], "pending")
        url = "https://example.com/menu"
        excerpt = "Fresh noodles served daily."
        result = json.dumps(
            {"success": True, "exit_code": 0, "output": f"Page URL: {url}\n{excerpt}"}
        )
        with closing(sqlite3.connect(self.store.path, isolation_level=None)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            try:
                self.dining.after_tool(**event, status="ok", result=result)
                self.assertTrue(writer.in_transaction)
                self.assertEqual(record["native_calls"]["party-read"]["status"], "retained")
                self.assertEqual(
                    record["evidence"]["e1"],
                    {"sources": {url: {"text": excerpt}}, "party": FAMILY},
                )
            finally:
                writer.rollback()

    def test_other_process_deletion_invalidates_active_outing(self):
        identifier = self.activate()
        self.store.delete_group("local-cli", "family")
        with self.assertRaisesRegex(TasteError, "companions_changed"):
            self.flow.context("chat", identifier)
        self.assertIsNone(self.dining.current("chat"))

    def test_concurrent_change_does_not_return_an_old_recommendation(self):
        identifier = self.activate()

        self.store.delete_group("local-cli", "family")
        result = json.loads(
            self.dining.research(
                {"request_id": identifier},
                session_id="chat",
            )
        )
        self.assertNotIn("evidence_id", result)
        self.assertEqual(result["error"], "companions_changed")

    def test_solo_reset_expiry_and_profile_delete_remove_outing_context(self):
        self.activate()
        self.command("companions solo")
        self.assertFalse(self.flow.active)
        self.assertIsNone(self.dining.current("chat"))
        self.assertIn("family", self.store.read("local-cli"))
        self.activate()
        self.clock[0] += 901
        self.flow.context("chat")
        self.assertFalse(self.flow.active)
        self.assertIsNone(self.dining.current("chat"))
        TasteStore(self.store.path).control("local-cli", "delete")
        self.assertEqual(self.store.read("local-cli"), {})

    def test_failed_save_does_not_claim_success_and_keeps_preview_retryable(self):
        preview = self.prepare()
        command = preview["confirmation"].removeprefix("/spoon ")
        with patch.object(
            CompanionStore, "save_group", side_effect=TasteError("storage_unavailable")
        ):
            result = json.loads(self.command(command))
        self.assertFalse(result["saved"])
        self.assertFalse(self.directory.exists())
        self.assertTrue(json.loads(self.command(command))["saved"])

    def test_deleted_and_recreated_group_cannot_reuse_old_consent(self):
        identifier = self.activate()
        self.store.delete_group("local-cli", "family")
        self.store.save_group("local-cli", "family", FAMILY, None)
        with self.assertRaisesRegex(TasteError, "companions_changed"):
            self.flow.context("chat", identifier)

    def test_selected_member_diet_is_in_research_context_without_group_rules(self):
        identifier = self.activate()
        result = json.loads(
            self.dining.research(
                {"request_id": identifier},
                session_id="chat",
            )
        )
        self.assertEqual(result["confirmed_party"], FAMILY)
        presented = json.loads(
            self.dining.present(
                {
                    "request_id": identifier,
                    "candidates": [],
                    "coverage": "No supported options yet",
                },
                session_id="chat",
            )
        )
        self.assertNotIn("peanut allergy", presented["text"])
        self.assertIn("peanut allergy", self.dining.why(session_id="chat"))

    def test_outing_can_select_group_rules_without_editing_saved_group(self):
        group = {
            **FAMILY,
            "rules": [
                {"kind": "highchair", "strength": "hard", "value": True},
                {"kind": "max_wait_minutes", "strength": "soft", "value": 15},
            ],
        }
        self.save(household=group)
        identifier = self.search()
        preview = self.tool(
            {
                "action": "recall",
                "label": "family",
                "request_id": identifier,
                "members": [2],
                "rules": [2],
            }
        )
        self.assertEqual(preview["preview"]["household"]["rules"], [group["rules"][1]])
        self.command(preview["confirmation"].removeprefix("/spoon "))
        self.assertEqual(self.flow.context("chat", identifier)["rules"], [group["rules"][1]])
        self.assertEqual(self.store.read("local-cli")["family"]["household"], group)

    def test_expired_party_cannot_render_an_old_comparison_as_solo(self):
        identifier = self.activate()
        self.clock[0] += 901
        result = json.loads(
            self.dining.present(
                {"request_id": identifier, "candidates": [], "coverage": "Old research"},
                session_id="chat",
            )
        )
        self.assertEqual(result["error"], "request_changed_or_expired")
        self.assertIsNone(self.dining.why(session_id="chat"))

    def test_companion_fields_are_not_injected_into_public_search_arguments(self):
        identifier = self.activate()
        args = {"request_id": identifier, "targets": ["Tokyo noodles menu"]}
        self.dining.research(args, session_id="chat")
        self.assertEqual(self.dining.requests["chat"]["targets"], {"Tokyo noodles menu"})

    def test_reset_and_changed_storage_directory_cannot_reuse_pending_confirmation(self):
        preview = self.prepare()
        command = preview["confirmation"].removeprefix("/spoon ")
        self.flow.forget("chat")
        self.assertEqual(json.loads(self.command(command))["error"], "confirmation_expired")
        preview = self.prepare()
        self.taste.state_directory = lambda: self.directory / "other-profile"
        command = preview["confirmation"].removeprefix("/spoon ")
        self.assertEqual(json.loads(self.command(command))["error"], "confirmation_expired")

    def test_corrupt_group_is_not_loaded_but_can_be_deleted(self):
        self.save()
        with self.store.transaction() as db:
            db.execute("UPDATE companions SET data=? WHERE owner=?", ("{}", "local-cli"))
        with self.assertRaises(TasteError):
            self.store.read("local-cli")
        self.command("companions delete family confirm")
        self.assertEqual(self.store.read("local-cli"), {})

    def test_corrupt_sibling_does_not_block_active_party(self):
        identifier = self.activate()
        with self.store.transaction() as db:
            db.execute(
                "INSERT INTO companions VALUES (?, ?, ?, ?)",
                ("local-cli", "broken", "r" * 24, "{}"),
            )
        with self.assertRaises(TasteError):
            self.store.read("local-cli")
        with patch.object(CompanionStore, "read", side_effect=AssertionError("Full group read")):
            self.assertEqual(self.flow.context("chat", identifier), FAMILY)
        self.assertIsNone(self.store.read_group("other-owner", "family"))
        self.assertIsNone(self.store.read_group("local-cli", "missing"))

    def test_single_group_read_preserves_active_row_validation(self):
        for label, revision, raw in (
            ("Invalid", "r" * 24, json.dumps(FAMILY)),
            ("family", "short", json.dumps(FAMILY)),
            ("family", "r" * 24, " " * 100001 + json.dumps(FAMILY)),
            ("family", "r" * 24, "{}"),
            ("family", "r" * 24, "invalid JSON"),
        ):
            with self.subTest(label=label, revision=revision, raw_length=len(raw)):
                self.store.delete_group("local-cli", "family")
                self.save()
                with self.store.transaction() as db:
                    db.execute(
                        "UPDATE companions SET label=?, revision=?, data=? WHERE owner=?",
                        (label, revision, raw, "local-cli"),
                    )
                with self.assertRaises(TasteError):
                    self.store.read_group("local-cli", label)
                # Restore the row directly so the next case starts from valid storage.
                with self.store.transaction() as db:
                    db.execute("DELETE FROM companions WHERE owner=?", ("local-cli",))

    def test_saved_groups_and_deletion_are_owner_isolated(self):
        self.save()
        self.taste.bind("intruder", "other-owner")
        self.assertEqual(self.tool({"action": "list"}, "intruder")["groups"], [])
        self.assertIsNone(self.tool({"action": "view", "label": "family"}, "intruder")["group"])
        self.store.save_group("other-owner", "family", {"members": [{"age": 99}]}, None)
        self.store.delete_group("local-cli", "family")
        self.assertEqual(
            self.store.read("other-owner")["family"]["household"], {"members": [{"age": 99}]}
        )
