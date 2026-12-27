"""First-use choices, consent, transactional seeding and stored marker compatibility."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from spoonmaster.onboarding import INTRO, Onboarding
from spoonmaster.onboarding_store import OnboardingStore
from spoonmaster.taste import TasteError, TasteStore
from spoonmaster.taste_service import TasteService
from tests.test_taste import pref
from tests.test_taste_service import dm


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "data"
        self.taste = TasteService(lambda: self.path, identity=lambda s: None)
        self.flow = Onboarding(self.taste)
        self.taste.bind("chat", "local-cli")
        self.store = OnboardingStore(self.path / "taste.sqlite3")

    def command(self, value):
        return self.flow.command(value, session_id="chat", platform="cli")

    def respond(self, step, tastes=None):
        args = {"action": "answer" if tastes else "skip", "step": step}
        if tastes:
            args["tastes"] = tastes
        return json.loads(self.flow.tool(args, session_id="chat"))

    def first_two(self):
        self.command("personalize")
        self.respond(
            1,
            [
                {"item": "ramen", "kind": "cuisine", "polarity": 1},
                {"item": "mezcal", "kind": "dish", "polarity": 1},
            ],
        )
        self.respond(2, [{"item": "sweet sauces", "kind": "attribute", "polarity": -1}])

    def test_first_offer_does_not_write_and_does_not_repeat(self):
        result = self.flow.before_turn(session_id="chat", user_message="spoonmaster")
        self.assertIn("Personalize my picks", result["context"])
        self.assertIn("Find food now", result["context"])
        self.assertFalse(self.path.exists())
        self.assertIsNone(self.flow.before_turn(session_id="chat", user_message="dinner nearby"))
        self.assertFalse(self.path.exists())

    def test_skip_starts_search_without_profile_across_restart(self):
        self.assertIn("Let's find you some food", self.command("now"))
        self.assertIsNone(self.store.read("local-cli"))
        restarted = Onboarding(self.taste)
        self.assertIsNone(restarted.before_turn(session_id="chat", user_message="spoonmaster"))
        self.assertEqual(OnboardingStore(self.store.path).status("local-cli")["status"], "skipped")
        self.assertIsNone(OnboardingStore(self.store.path).read("local-cli"))

    def test_three_questions_commit_together_and_invite_feedback(self):
        self.first_two()
        self.assertIsNone(self.store.read("local-cli"))
        result = self.respond(
            3,
            [
                {
                    "item": "quiet terrace",
                    "kind": "vibe",
                    "polarity": 1,
                    "occasion": "business lunch",
                }
            ],
        )
        self.assertTrue(result["complete"])
        self.assertIn("You're all set", result["text"])
        self.assertIn("feedback", result["text"])
        prefs = self.store.read("local-cli")["prefs"]
        self.assertEqual([p["polarity"] for p in prefs], [1, 1, -1, 1])
        self.assertEqual(prefs[-1]["context"], {"occasion": "business lunch"})
        self.assertTrue(all(p["scope"] == "tentative" for p in prefs))
        self.assertEqual(self.store.status("local-cli")["status"], "complete")

    def test_cancel_midway_does_not_enable_or_save_partial_tastes(self):
        self.command("personalize")
        self.respond(1, [{"item": "lime", "kind": "attribute", "polarity": 1}])
        self.command("now")
        self.assertIsNone(self.store.read("local-cli"))
        self.assertIn("No active questions", self.command("pick 2 skip"))

    def test_last_answer_for_same_taste_wins_in_this_draft(self):
        self.command("personalize")
        for step, polarity in [(1, 1), (2, -1)]:
            self.respond(step, [{"item": "lime", "kind": "attribute", "polarity": polarity}])
        result = self.respond(3)
        self.assertIn("avoids lime", result["text"])
        self.assertEqual([p["polarity"] for p in self.store.read("local-cli")["prefs"]], [-1])

    def test_existing_preferences_remain_unchanged(self):
        store = TasteStore(self.store.path)
        revision = store.control("local-cli", "enable")["after"]["revision"]
        before = store.feedback("local-cli", [pref("ramen", polarity=-1)], "feedback", revision)[
            "added"
        ][0]
        self.first_two()
        self.respond(3)
        profile = store.read("local-cli")
        self.assertEqual(next(p for p in profile["prefs"] if p["id"] == before["id"]), before)
        self.assertEqual(len(profile["prefs"]), 3)

    def test_changed_profile_or_deleted_attempt_cannot_be_overwritten(self):
        self.first_two()
        self.taste.command("enable", platform="cli", session_id="chat")
        result = self.command("pick 3 skip")
        self.assertIn("profile_changed", result)
        self.assertIn("1/3", self.command("personalize"))
        self.assertEqual(self.store.read("local-cli")["prefs"], [])
        self.command("delete confirm")
        self.assertIsNone(self.store.status("local-cli"))
        self.assertIn("No active questions", self.command("pick 3 skip"))

    def test_back_and_stale_answers(self):
        self.command("personalize")
        self.assertEqual(self.respond(1)["step"], 2)
        self.assertIn("different question", self.respond(1)["text"])
        back = json.loads(self.flow.tool({"action": "back", "step": 2}, session_id="chat"))
        self.assertEqual(back["step"], 1)
        self.assertIsNone(self.store.read("local-cli"))

    def test_personalize_and_resume_with_free_text(self):
        intro = self.flow.before_turn(session_id="chat", user_message="get me onboarded")
        self.assertIn("1/3", intro["context"])
        self.assertIn("locally", intro["context"])
        self.respond(1)
        interrupt = self.flow.before_turn(session_id="chat", user_message="Find lunch in Tokyo")
        self.assertNotIn("action", interrupt)
        self.assertTrue(self.flow.drafts["chat"]["paused"])
        resume = self.flow.before_turn(session_id="chat", user_message="personalize")
        self.assertIn("2/3", resume["context"])
        self.assertFalse(self.flow.drafts["chat"]["paused"])
        self.assertIsNone(self.store.read("local-cli"))

    def test_buttons_and_unsupported_button_fallback(self):
        self.flow.ask_choice = Mock(return_value="personalize")
        self.assertIn("1/3", self.command("start"))
        self.flow.ask_choice.assert_called_once()
        self.flow.ask_choice = Mock(side_effect=RuntimeError("unavailable"))
        self.assertEqual(self.command("start"), INTRO)

    def test_shared_chat_is_denied_and_wrong_user_cannot_answer(self):
        source = dm()
        source.chat_type = "group"
        result = self.flow.command("personalize", source=source, session_id="shared")
        self.assertIn("private chat", result)
        self.assertFalse(self.path.exists())
        self.command("personalize")
        self.taste.bind("chat", "other-person")
        self.assertIn("No active questions", self.flow.answer("chat", 1, "skip"))

    def test_store_failure_does_not_block_search_or_claim_saved_tastes(self):
        from unittest.mock import patch

        with patch.object(OnboardingStore, "skip", side_effect=TasteError("storage_unavailable")):
            self.assertIn("searching still works", self.command("now"))
        self.assertIsNone(self.store.read("local-cli"))

    def test_final_tool_save_failure_is_explicit(self):
        from unittest.mock import patch

        self.first_two()
        with patch.object(OnboardingStore, "finish", side_effect=TasteError("storage_unavailable")):
            result = self.respond(3)
        self.assertEqual(result["error"], "storage_unavailable")
        self.assertIn("not saved", result["text"])
        self.assertIsNone(self.store.read("local-cli"))

    def test_existing_profile_without_an_offer_is_not_nagged(self):
        self.taste.command("enable", platform="cli", session_id="chat")
        self.assertIsNone(self.flow.before_turn(session_id="chat", user_message="hello"))

    def test_final_write_failure_rolls_back_tastes_and_completion_together(self):
        import sqlite3
        from unittest.mock import patch

        self.first_two()
        with patch.object(
            OnboardingStore, "_write_state", side_effect=sqlite3.OperationalError("fixture")
        ):
            result = self.command("pick 3 skip")
        self.assertIn("Nothing new was saved", result)
        self.assertIsNone(self.store.read("local-cli"))
        self.assertEqual(self.store.status("local-cli")["status"], "active")
        self.assertIn("You're all set", self.command("pick 3 skip"))

    def test_optional_skips_never_invent_preferences(self):
        self.command("personalize")
        for step in range(1, 4):
            result = self.command(f"pick {step} skip")
        self.assertIn("No new preferences", result)
        self.assertIsNone(self.store.read("local-cli"))

    def test_deleting_one_profile_keeps_another_profiles_draft(self):
        self.command("personalize")
        original = self.path
        self.taste.state_directory = lambda: original / "second-profile"
        self.taste.bind("second", "local-cli")
        self.flow.start("second")
        self.taste.state_directory = lambda: original
        self.command("delete confirm")
        self.assertIn("second", self.flow.drafts)

    def test_explicit_food_request_does_not_interrupt_with_welcome_menu(self):
        self.assertIsNone(
            self.flow.before_turn(session_id="chat", user_message="Find noodles nearby")
        )
        self.assertFalse(self.path.exists())

    def test_legacy_reminded_booleans_load_and_transition(self):
        self.command("now")
        for reminded in (False, True):
            for status in ("active", "skipped", "complete"):
                with self.subTest(reminded=reminded, status=status):
                    owner = f"legacy-{status}-{reminded}"
                    legacy = {
                        "status": status,
                        "attempt": "a" * 24 if status == "active" else None,
                        "reminded": reminded,
                    }
                    with closing(sqlite3.connect(self.store.path)) as db:
                        db.execute(
                            "INSERT INTO onboarding VALUES (?, ?)", (owner, json.dumps(legacy))
                        )
                        db.commit()
                    store = OnboardingStore(self.store.path)
                    self.assertEqual(store.status(owner), legacy)
                    store.skip(owner)
                    self.assertEqual(
                        store.status(owner),
                        {
                            "status": "complete" if status == "complete" else "skipped",
                            "attempt": None,
                            "reminded": reminded,
                        },
                    )
                    attempt = store.begin(owner)
                    self.assertEqual(
                        store.status(owner),
                        {"status": "active", "attempt": attempt["attempt"], "reminded": False},
                    )
                    store.finish(owner, attempt["attempt"], attempt["revision"], [[pref()], [], []])
                    self.assertEqual(
                        store.status(owner),
                        {"status": "complete", "attempt": None, "reminded": True},
                    )
                    self.assertEqual(store.read(owner)["prefs"][0]["item"], "ramen")
                    attempt = store.begin(owner)
                    store.finish(owner, attempt["attempt"], attempt["revision"], [[], [], []])
                    self.assertEqual(store.status(owner)["status"], "complete")
