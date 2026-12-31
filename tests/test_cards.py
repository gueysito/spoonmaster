"""Portable cards keep useful details and make uncertainty readable."""

import unittest
from urllib.parse import parse_qs, urlsplit

from spoonmaster.cards import country_flag, plain
from spoonmaster.research_flow import place_block


class CardTests(unittest.TestCase):
    def test_country_flag_requires_two_uppercase_ascii_letters(self):
        for code, expected in (("SG", "🇸🇬"), ("JP", "🇯🇵"), ("US", "🇺🇸")):
            self.assertEqual(country_flag(code), expected)
        for code in (None, "", "sg", "Sg", "SGP", "S", "S1", "ＳＧ", "SG\n", "ZZ", "UK", 12):
            self.assertEqual(country_flag(code), "")

    def test_flag_follows_number_or_closure_label_without_extra_spacing(self):
        for code, prefix, heading in (
            ("SG", "1. ", "**1. 🇸🇬 Example Trattoria**"),
            ("JP", "Closed · ", "**Closed · 🇯🇵 Example Trattoria**"),
            (None, "1. ", "**1. Example Trattoria**"),
            ("bad", "Closed · ", "**Closed · Example Trattoria**"),
        ):
            self.request["country_code"] = code
            self.assertEqual(
                place_block(self.item, self.request, prefix).splitlines()[0].rstrip(), heading
            )

    def setUp(self):
        self.item = {
            "name": "Example Trattoria",
            "why": "A strong match for handmade pasta.",
            "food": "Ravioli and seasonal vegetables",
            "price": "EUR 30 per person",
            "hours": "18:00-22:00",
            "caveat": "Holiday hours may differ.",
            "open_status": "unknown",
            "constraint_fit": "unknown",
            "address": "Via Panama 2, Rome",
        }
        self.request = {"location": "Rome, Italy", "constraints": "Quiet seating"}

    def test_plain_truncates_at_a_word_boundary_within_limit(self):
        self.assertEqual(plain("Try seasonal alternatives tonight", 20), "Try seasonal...")
        self.assertEqual(plain("Fresh pasta tonight", 14), "Fresh pasta...")
        self.assertEqual(plain("Fresh pasta tonight", 13), "Fresh...")
        self.assertEqual(plain("Fresh pasta", 11), "Fresh pasta")
        self.assertEqual(plain("Fresh\u2003pasta tonight", 14), "Fresh\u2003pasta...")
        self.assertEqual(plain("alternatives", 8), "...")
        for limit in range(4):
            self.assertLessEqual(len(plain("alternatives", limit)), limit)

    def test_fields_are_separate_labeled_lines(self):
        lines = place_block(self.item, self.request, "1. ").split("  \n")
        self.assertEqual(
            lines[:-1],
            [
                "**1. Example Trattoria**",
                "A strong match for handmade pasta.",
                "🍽️ **Order:** Ravioli and seasonal vegetables",
                "💰 **Price:** EUR 30 per person",
                "🕒 **Hours:** 18:00-22:00 (unconfirmed)",
                "⚠️ **Note:** Holiday hours may differ.",
                "⚠️ **Check:** Confirm your specific request directly with the venue.",
            ],
        )
        self.assertTrue(lines[-1].startswith("📍 [Google Maps](https://www.google.com/maps/"))
        self.assertNotIn("⚠ (?)", "\n".join(lines))

    def test_missing_fields_show_readable_unknowns_without_empty_labels(self):
        self.item.update(food="", price="", hours="", caveat="")
        self.request["constraints"] = ""
        block = place_block(self.item, self.request, "")
        self.assertIn("💰 **Price:** Unconfirmed  \n🕒 **Hours:** Unconfirmed", block)
        for absent in ("Order:", "Note:", "Check:", "💰 ?", "🕒 ?", "⚠ (?)"):
            self.assertNotIn(absent, block)

    def test_dish_price_and_hours_details_over_200_characters_survive(self):
        for field in ("food", "price", "hours"):
            self.item[field] = "Detailed venue information " * 9 + "final detail"
        block = place_block(self.item, self.request, "")
        for field in ("food", "price", "hours"):
            self.assertGreater(len(self.item[field]), 200)
            self.assertIn(self.item[field], block)

    def test_hours_uncertainty_is_added_only_when_needed(self):
        for status, hours, expected in (
            ("unknown", "18:00-22:00 UNCONFIRMED", "18:00-22:00 UNCONFIRMED"),
            ("unknown", "18:00?", "18:00? (unconfirmed)"),
            ("published_open", "18:00-22:00", "18:00-22:00"),
            ("unknown", "Evenings", "Evenings"),
        ):
            with self.subTest(status=status, hours=hours):
                self.item.update(open_status=status, hours=hours)
                lines = place_block(self.item, self.request, "").split("  \n")
                self.assertIn(f"🕒 **Hours:** {expected}", lines)

    def test_venue_inquiry_only_shows_available_practical_fields(self):
        self.request["venue"] = self.item["name"]
        for price, hours in (("", ""), ("EUR 30", ""), ("", "Evenings")):
            with self.subTest(price=price, hours=hours):
                self.item.update(price=price, hours=hours)
                block = place_block(self.item, self.request, "")
                self.assertEqual("Price:" in block, bool(price))
                self.assertEqual("Hours:" in block, bool(hours))

    def test_closed_venue_hides_stale_practical_details_and_map(self):
        self.item["open_status"] = "closed"
        block = place_block(self.item, self.request, "Closed · ")
        self.assertIn("⚠️ **Note:** Holiday hours may differ.", block)
        for absent in ("Price:", "Hours:", "Google Maps"):
            self.assertNotIn(absent, block)

    def test_maps_query_appends_only_missing_location_segments(self):
        for address, expected in (
            ("Via Panama 2, Rome", "Via Panama 2, Rome, Italy"),
            ("Via Panama 2, ROME, Italy", "Via Panama 2, ROME, Italy"),
            ("Via Panama 2, Jerome", "Via Panama 2, Jerome, Rome, Italy"),
        ):
            with self.subTest(address=address):
                self.item["address"] = address
                block = place_block(self.item, self.request, "")
                maps = block.split("[Google Maps](", 1)[1].removesuffix(")")
                query = parse_qs(urlsplit(maps).query)["query"][0]
                self.assertEqual(query, "Example Trattoria, " + expected)
                self.assertNotIn("Rome, Rome", query)
