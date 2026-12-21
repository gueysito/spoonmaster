"""Native parallel search observations, isolated by request and host context."""

import json
import unittest
from types import SimpleNamespace

from spoonmaster.research_flow import ResearchFlow


class NativeResearchTests(unittest.TestCase):
    def setUp(self):
        self.flow = ResearchFlow(SimpleNamespace(read=lambda _: None))
        self.flow.observe(session_id="s", turn_id="turn", user_message="Lunch in Tokyo")
        self.start()

    def start(self):
        self.identifier = json.loads(
            self.flow.start(
                {"location": "Tokyo", "meal": "lunch", "targets": ["Tokyo lunch", "Tokyo bars"]},
                session_id="s",
                task_id="task",
            )
        )["request_id"]

    def begin(self, call_id="one", **changes):
        event = dict(
            session_id="s",
            task_id="task",
            turn_id="turn",
            tool_name="web_search",
            args={"query": "Tokyo lunch"},
            tool_call_id=call_id,
        )
        event.update(changes)
        self.assertIsNone(self.flow.before_tool(**event))
        return event

    def end(self, event, status="ok", **data):
        result = json.dumps({"url": "https://example.com/menu", "description": "Noodles", **data})
        self.assertIsNone(self.flow.after_tool(**event, result=result, status=status))

    def collected(self, **args):
        return json.loads(
            self.flow.research(
                {"request_id": self.identifier, **args}, session_id="s", task_id="task"
            )
        )

    def test_resume_preserves_queries_and_reads_nested_page(self):
        url = "https://example.com/Menu"
        self.flow.observe(session_id="s", turn_id="next", user_message="continue")
        self.collected(targets=["東京 ランチ", url])
        self.end(self.begin(turn_id="next", args={"query": "tokyo   LUNCH"}))
        self.end(self.begin("local", turn_id="next", args={"query": "東京 ランチ"}))
        read = self.begin("read", tool_name="research_read", turn_id="next", args={"url": url})
        result = {"doc": {"canonical_url": url}, "content": {"text": "そば"}}
        self.flow.after_tool(**read, status="ok", result=json.dumps(result))
        self.assertEqual(len(self.collected()["results"]), 3)
        page = self.flow.requests["s"]["evidence"]["e3"]["sources"][url]
        self.assertEqual(page["text"], "そば")
        read = self.begin("fallback", tool_name="research_read", turn_id="next", args={"url": url})
        result["doc"] = {}
        self.flow.after_tool(**read, status="ok", result=json.dumps(result))
        self.assertEqual(self.collected()["results"][-1]["urls"], [url])

    def test_parallel_success_survives_denial_and_structured_error(self):
        first = self.begin()
        second = self.begin("two", tool_name="research_search", args={"query": "Tokyo bars"})
        third = self.begin("three")
        self.end(second)
        self.end(first, status="blocked")
        self.end(third, error="private failure")
        result = self.collected()
        self.assertEqual([r["evidence_id"] for r in result["results"]], ["e2"])
        self.assertNotIn("private", json.dumps(result))
        self.assertEqual(result["remaining_operations"], 9)

    def test_unrelated_calls_do_not_consume_the_budget(self):
        for change in [
            {"turn_id": "other"},
            {"task_id": "other"},
            {"session_id": "other"},
            {"tool_name": "terminal"},
            {"args": {"query": "other"}},
            {"tool_name": "web_extract", "args": {"urls": ["https://example.com/other"]}},
        ]:
            self.end(self.begin(**change))
        self.assertEqual(self.collected()["remaining_operations"], 12)
        self.assertEqual(self.collected(targets=[])["error"], "invalid_arguments")

    def test_replacement_and_changed_turn_discard_late_results(self):
        first = self.begin()
        self.start()
        self.end(first)
        second = self.begin("two")
        self.flow.observe(session_id="s", turn_id="new", user_message="Other question")
        self.end(second)
        self.end(self.begin("three", turn_id="new"))
        self.assertEqual(self.collected()["results"], [])
        self.collected(targets=["Tokyo lunch"])
        self.end(self.begin("four", turn_id="new"))
        self.assertEqual(len(self.collected()["results"]), 1)
