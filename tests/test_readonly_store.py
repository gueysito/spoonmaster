"""Pure SQLite reads coexist with writers and cannot mutate saved data."""

import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from time import monotonic

from spoonmaster.companions import CompanionStore
from spoonmaster.locales import LocaleStore, place
from spoonmaster.onboarding_store import OnboardingStore
from spoonmaster.taste import TasteError, TasteStore
from tests.test_taste import pref


class ReadonlyStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "data ?#" / "taste.sqlite3"
        self.taste = TasteStore(self.path)

    def test_all_pure_reads_succeed_while_another_connection_holds_writer_lock(self):
        profile = self.taste.control("one", "enable")["after"]
        self.taste.feedback("one", [pref()], "feedback", profile["revision"])
        profile = self.taste.read("one")
        bookmark = {"name": "Example Noodles", "collection": "try"}
        self.taste.change_place("one", "example", "Tokyo", bookmark)
        locales = LocaleStore(self.path)
        locales.set_memory("one", True)
        locales.save_city(
            "one",
            {
                "country_code": "JP",
                "city": "Tokyo",
                "retrieved_at": None,
                "sources": [
                    {
                        "name": "Example guide",
                        "url": "https://example.com/dining",
                        "role": "quality",
                        "reason": "User-provided local guide; trust still needs review.",
                    }
                ],
            },
        )
        city = locales.read_city("one", place("JP", "Tokyo"))
        companions = CompanionStore(self.path)
        companions.save_group("one", "friends", {"members": [{"liked_cuisines": ["ramen"]}]}, None)
        groups = companions.read("one")
        onboarding = OnboardingStore(self.path)
        onboarding.skip("one")
        state = onboarding.status("one")
        reads = [
            ("TasteStore.read", lambda: self.taste.read("one"), profile),
            ("TasteStore.places", lambda: self.taste.places("one"), [bookmark]),
            ("LocaleStore.read_city", lambda: locales.read_city("one", place("JP", "Tokyo")), city),
            ("LocaleStore.memory_mode", lambda: locales.memory_mode("one"), "on"),
            ("CompanionStore.read", lambda: companions.read("one"), groups),
            (
                "CompanionStore.read_group",
                lambda: companions.read_group("one", "friends"),
                groups["friends"],
            ),
            ("OnboardingStore.status", lambda: onboarding.status("one"), state),
        ]
        with closing(sqlite3.connect(self.path, isolation_level=None)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            writer.execute("DELETE FROM profiles WHERE owner=?", ("one",))
            try:
                for name, read, expected in reads:
                    with self.subTest(read=name):
                        started = monotonic()
                        self.assertEqual(read(), expected)
                        self.assertLess(monotonic() - started, 2)
                        self.assertTrue(writer.in_transaction)
            finally:
                writer.rollback()

    def test_readonly_recovers_from_hot_journal_after_crashed_writer(self):
        profile = self.taste.control("one", "enable")["after"]
        self.taste.feedback("one", [pref()], "feedback", profile["revision"])
        profile = self.taste.read("one")
        script = """
import os
import sqlite3
import sys
from pathlib import Path

path = sys.argv[1]
db = sqlite3.connect(path, isolation_level=None)
db.execute("PRAGMA journal_mode=DELETE")
db.execute("BEGIN IMMEDIATE")
db.execute("PRAGMA cache_size=1")
db.execute("DELETE FROM profiles WHERE owner=?", ("one",))
db.executemany(
    "INSERT INTO profiles VALUES (?, ?)",
    ((f"crashed-{index}", "x" * 4096) for index in range(256)),
)
assert Path(path + "-journal").exists()
os._exit(1)
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", script, str(self.path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stderr, "")
        journal = Path(str(self.path) + "-journal")
        self.assertTrue(journal.exists())
        with journal.open("rb") as stream:
            self.assertEqual(stream.read(8), bytes.fromhex("d9d505f920a163d7"))
        self.assertEqual(self.taste.read("one"), profile)

    def test_readonly_transaction_rejects_write_and_preserves_saved_profile(self):
        profile = self.taste.control("one", "enable")["after"]
        with self.assertRaisesRegex(TasteError, "^storage_unavailable$"):
            with self.taste.transaction(readonly=True) as db:
                db.execute("DELETE FROM profiles WHERE owner=?", ("one",))
        self.assertEqual(self.taste.read("one"), profile)

    def test_readonly_create_is_rejected_without_creating_storage(self):
        with self.assertRaisesRegex(TasteError, "^storage_unavailable$"):
            with self.taste.transaction(create=True, readonly=True):
                self.fail("A read-only transaction must not create a store")
        self.assertFalse(self.path.parent.exists())

    def test_readonly_missing_store_and_version_checks(self):
        self.assertIsNone(self.taste.read("one"))
        self.assertFalse(self.path.parent.exists())
        self.path.parent.mkdir()
        for version, error in [(0, "corrupt_profile"), (2, "unsupported_store_version")]:
            with self.subTest(version=version):
                with closing(sqlite3.connect(self.path)) as db:
                    db.execute(f"PRAGMA user_version={version}")
                with self.assertRaisesRegex(TasteError, f"^{error}$"):
                    self.taste.read("one")
