"""Source-led dining through public host tools, with bounded conversation evidence.

The host model judges source meaning and branch identity. Code owns session isolation,
retained quotations, limits, stale-work rejection and portable output, not restaurant truth.
"""

import copy
import json
import re
import secrets
import threading
import time
from datetime import datetime, timezone
from urllib.parse import urlencode, urlsplit

from .cards import country_flag, plain
from .ledger import session_key
from .locales import dining_city, public_priorities, source_url
from .outing import DINING_GUIDANCE, VENUE_GUIDANCE
from .places import nearby
from .taste import TasteError, text

TOOLS = ("research_search", "research_read", "web_search", "web_extract")


def schema(name, description, properties, required):
    return {
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        },
    }


STRING = {"type": "string"}
TARGETS = {
    "type": "array",
    "items": STRING,
    "minItems": 1,
    "maxItems": 12,
    "description": "Optional public search queries or page URLs planned for native Hermes tools.",
}
START = schema(
    "spoon_dine",
    (
        "For questions about one restaurant, set venue to its name or clues. Location and "
        "meal are optional then. For discovery, start with the stated area and intent "
        "(meal). Ask only for essential missing context. "
        "Include city and country_code when clear. Use local-language queries from the start. "
        "Detailed research and privacy guidance loads on start. "
        "Replace on changed intent. Cancel with action=cancel and request_id before acknowledging."
    ),
    {
        "action": {"type": "string", "enum": ["start", "cancel"]},
        "request_id": STRING,
        "targets": TARGETS,
        "venue": STRING,
        "location": STRING,
        "meal": STRING,
        "constraints": STRING,
        "requested_time": STRING,
        "country_code": {"type": "string", "pattern": "^[A-Z]{2}$"},
        "city": {
            "type": "string",
            "maxLength": 80,
            "description": "Established city for reusable source priorities; optional.",
        },
    },
    [],
)
RESEARCH = schema(
    "spoon_research",
    (
        "Only for resuming an unfinished request across turns by ID or inspecting missing "
        "evidence IDs. Optional targets are planning hints. After presentation start a new "
        "spoon_dine. Never executes tools."
    ),
    {
        "request_id": STRING,
        "targets": TARGETS,
        "collect_browser": {"type": "boolean", "enum": [True]},
    },
    ["request_id"],
)
EVIDENCE = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "evidence_id": STRING,
        "url": STRING,
        "source_index": {
            "type": "integer",
            "minimum": 1,
            "description": "1-based position in this evidence's urls list; "
            "use instead of repeating a long URL.",
        },
        "quote": STRING,
    },
    "required": ["quote"],
}
CANDIDATE = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        **{
            key: STRING
            for key in (
                "name",
                "address",
                "brand",
                "why",
                "food",
                "price",
                "hours",
                "caveat",
                "rejection",
            )
        },
        "place_id": {
            "type": "string",
            "description": "Google Place ID only if sourced for this branch.",
        },
        "open_status": {
            "type": "string",
            "enum": ["published_open", "closed", "temporary", "unknown"],
        },
        "constraint_fit": {"type": "string", "enum": ["supported", "conflict", "unknown"]},
        "evidence": {"type": "array", "items": EVIDENCE, "minItems": 1, "maxItems": 6},
        "distance_m": {
            "type": "number",
            "minimum": 0,
            "maximum": 100000,
            "description": "Optional source-supported distance from stated origin; "
            "omit without evidence. Never guess from area name.",
        },
    },
    "required": [
        "name",
        "evidence",
    ],
}
CANDIDATE["properties"]["name"] = {
    "type": "string",
    "description": "Business and branch name only, no ranking or commentary.",
}
PRESENT = schema(
    "spoon_present",
    (
        "Present under the dining guidance returned by spoon_dine. "
        "Include actual rejections and gaps for /why. Each candidate needs why OR a nonempty "
        "rejection; rejected candidates may omit why. Lead with personal fit. "
        "Include branch address, approximate price with currency and basis, local hours for the "
        "requested time, and only material caveats. Omit unsupported details. Never promise "
        "allergy safety. Mark closures and conflicts. Hard distance limits need verified distance. "
        "Default evidence: url + short exact quote for that branch, verbatim in the source "
        "language. Use evidence_id/source_index only if already available; spoon_research is "
        "for cross-turn resume or missing IDs, not routine citation lookup. "
        "Write display fields, unknowns and coverage in the user's language. Preserve unverified "
        "requested needs. Omit default/unused open_status, constraint_fit, brand, caveat and "
        "distance_m unless relevant."
    ),
    {
        "request_id": STRING,
        "candidates": {"type": "array", "items": CANDIDATE, "maxItems": 12},
        "coverage": STRING,
    },
    ["request_id", "candidates", "coverage"],
)


def public_url(url):
    # Citation acceptance is not permission to fetch; host access controls still apply.
    if not isinstance(url, str):
        return False
    try:
        parts = urlsplit(url)
        return (
            parts.scheme in ("http", "https")
            and not any(c.isspace() or ord(c) < 32 for c in url)
            and len(url) <= 2048
            and source_url(parts._replace(scheme="https", path="", query="", fragment="").geturl())
        )
    except ValueError:
        return False


def normal(value):
    return " ".join(value.replace("\\n", "\n").replace("\\t", "\t").casefold().split())


def citation_url(url):
    """Ignore only trailing path slashes, preserving host, query and fragment identity."""
    parts = urlsplit(url)
    return parts._replace(path=parts.path.rstrip("/")).geturl()


def prompt_profile(profile):
    """Keep taste meaning in context and the full profile in request revision checks."""
    if not profile or not profile.get("enabled"):
        return None
    return {
        "enabled": True,
        "prefs": [
            {key: pref[key] for key in ("item", "kind", "polarity", "scope", "context")}
            for pref in profile["prefs"]
        ],
    }


def failed(value):
    return (
        value.get("error")
        or value.get("isError")
        or value.get("success") is False
        or value.get("status") in ("blocked", "denied", "error", "failed")
    )


def retained_evidence(raw, tool, targets):
    """Keep excerpts attached to their own sources, never a shared pool of quotes."""
    sources = {}
    remaining = 16000

    def visit(value):
        nonlocal remaining
        if not remaining or len(sources) >= 16:
            return
        if isinstance(value, list):
            for child in value:
                visit(child)
        elif isinstance(value, dict):
            if failed(value):
                return
            url = value.get("url")
            if public_url(url):
                parts = [
                    value[k]
                    for k in ("title", "description", "snippet", "text", "content", "raw_content")
                    if isinstance(value.get(k), str) and value[k].strip()
                ]
                if parts and url not in sources:
                    limit = min(remaining, 2400) if tool.endswith("_search") else remaining
                    excerpt = "\n".join(dict.fromkeys(parts))[:limit]
                    sources[url] = {
                        "text": excerpt,
                        **{
                            k: value[k]
                            for k in ("venue_name", "address", "place_id")
                            if text(value.get(k), 300)
                        },
                    }
                    remaining -= len(excerpt)
            for child in value.values():
                if isinstance(child, (list, dict)):
                    visit(child)

    if tool == "research_read" and isinstance(raw, dict) and "doc" in raw:
        doc, content = raw["doc"], raw.get("content")
        if isinstance(doc, dict) and isinstance(content, dict) and not failed(raw):
            if not failed(doc) and not failed(content):
                url = doc.get("canonical_url") or doc.get("url")
                if not url and len(targets) == 1:
                    url = targets[0]
                visit({**doc, "url": url, "text": content.get("text")})
        return sources
    if tool == "browser_exec" and isinstance(raw, str) and raw.startswith("Page URL:"):
        header, _, body = raw.partition("\n")
        if not re.search(r"(?im)^[^\S\n]*Page URL:", body):
            visit({"url": header.removeprefix("Page URL:").strip(), "text": body})
        return sources
    visit(raw)
    if not sources:
        body = raw if isinstance(raw, str) else raw.get("text") or raw.get("content")
        if not isinstance(body, str):
            return sources
        # Plain text is attributable only to a single page. Do not combine unrelated links.
        urls = set(targets) if tool in ("research_read", "web_extract") else set()
        if not urls:
            urls = {m.rstrip(".,;:!?'[]") for m in re.findall(r'https?://[^\s<>"`\\]+', body)}
        if len(urls) == 1 and body.strip():
            url = urls.pop()
            if public_url(url):
                sources[url] = {"text": body[:16000]}
    return sources


def valid_targets(values):
    return (
        isinstance(values, list) and 1 <= len(values) <= 12 and all(text(v, 2048) for v in values)
    )


def native_targets(tool, args):
    if tool == "browser_exec":
        return [args.get("session")]
    if tool == "web_extract":
        return args.get("urls")
    if tool == "research_read":
        return [args.get("url")]
    return [args.get("query")]


class ResearchFlow:
    def __init__(self, taste, clock=time.monotonic, locales=None):
        self.taste, self.clock = taste, clock
        self.locales = locales
        self.requests = {}
        self.turns = {}
        self.lock = threading.RLock()
        self.party_context = lambda session, request_id=None: None

    def current(self, session, identifier=None):
        with self.lock:
            try:
                record = self._get(session, identifier)
                return {"id": record["id"], "request": copy.deepcopy(record["request"])}
            except ValueError:
                return None

    def invalidate_result(self, session, identifier):
        with self.lock:
            record = self._get(session, identifier)
            record["turn_id"] = self.turns.get(session)
            record["result"] = None
            record.pop("pending_output", None)

    def invalidate_tastes(self, scope, sessions):
        with self.lock:
            for session, record in list(self.requests.items()):
                if session in sessions or record.get("owner_scope") == scope:
                    self.requests.pop(session, None)

    def _scope(self, session):
        try:
            return self.taste.scope(session)
        except (TasteError, AttributeError, OSError, RuntimeError):
            return None

    def forget(self, session_id=None, **kwargs):
        with self.lock:
            self.requests.pop(session_id, None)
            self.turns.pop(session_id, None)

    def observe(self, session_id=None, user_message="", turn_id=None, **kwargs):
        if session_key(session_id) is None or not isinstance(user_message, str) or not user_message:
            return
        with self.lock:
            if turn_id and self.turns.get(session_id) != turn_id:
                self.turns[session_id] = turn_id
                existing = self.requests.get(session_id)
                if existing:
                    existing.pop("pending_output", None)
            while len(self.turns) > 100:
                self.turns.pop(next(iter(self.turns)))
            cancellation = normal(user_message).rstrip(".!?")
            cancel_words = ("cancel", "stop", "never mind", "nevermind", "forget it")
            if cancellation in {
                phrase + suffix for phrase in cancel_words for suffix in ("", " please", " that")
            }:
                self.requests.pop(session_id, None)

    def _get(self, session, identifier=None):
        for key in list(self.requests):
            if self.clock() - self.requests[key]["started"] > 1800:
                del self.requests[key]
        record = self.requests.get(session)
        if not record or (identifier is not None and record["id"] != identifier):
            raise ValueError("request_changed_or_expired")
        if record.get("owner_scope") != self._scope(session):
            self.requests.pop(session, None)
            raise ValueError("private_context_changed")
        return record

    def start(self, args, session_id=None, **kwargs):
        if session_key(session_id) is None:
            return json.dumps({"error": "conversation_context_required"})
        if isinstance(args, dict) and args.get("action") == "cancel":
            if set(args) != {"action", "request_id"} or not text(args["request_id"], 100):
                return json.dumps({"error": "invalid_arguments"})
            with self.lock:
                record = self.requests.get(session_id)
                if record and record["id"] != args["request_id"]:
                    return json.dumps({"error": "request_changed_or_expired"})
                self.requests.pop(session_id, None)
            return json.dumps({"cancelled": True})
        if (
            not isinstance(args, dict)
            or set(args) - set(START["parameters"]["properties"])
            or args.get("action", "start") != "start"
            or "request_id" in args
            or ("venue" in args and not text(args["venue"], 200))
            or any(
                not text(args.get(k), 200)
                for k in ("location", "meal")
                if "venue" not in args or k in args
            )
            or any(not text(v, 1000) for k, v in args.items() if k != "targets")
            or ("targets" in args and not valid_targets(args["targets"]))
        ):
            return json.dumps(
                {
                    "error": "location_or_meal_required",
                    "text": "Let's find you some food. Tell me where you are or plan "
                    "to be, or drop a location pin, and what sounds good.",
                }
            )
        args = dict(args)
        targets = args.pop("targets", [])
        try:
            profile = self.taste.read(session_id)
        except (TasteError, OSError, RuntimeError):
            profile = None
        with self.lock:
            record = {
                "id": secrets.token_hex(12),
                "request": copy.deepcopy(args),
                "started": self.clock(),
                "evidence": {},
                "calls": 0,
                "result": None,
                "profile": profile,
                "owner_scope": self._scope(session_id),
                "task_id": kwargs.get("task_id") or "",
                "native_calls": {},
                "turn_id": self.turns.get(session_id),
                "targets": set(targets),
            }
            self.requests.pop(session_id, None)
            self.requests[session_id] = record
            while len(self.requests) > 100:
                self.requests.pop(next(iter(self.requests)))
        # Public source priorities are guidance, never an access grant or membership gate.
        country = args.get("country_code")
        city = dining_city(country, args.get("city"), args.get("location"))
        if self.locales:
            priorities = self.locales.source_context(country, city, session_id)
        else:
            priorities = public_priorities(country, city)
        saved = []
        if country and city and profile and profile["enabled"] and not args.get("venue"):
            saved = nearby(self.taste, session_id, country, city, args["meal"], args["location"])
        return json.dumps(
            {
                "request_id": record["id"],
                "browser_session": "spoon-" + record["id"],
                "request": args,
                **({"my_places": saved} if saved else {}),
                "current_utc": datetime.now(timezone.utc).isoformat(),
                "taste_profile": prompt_profile(profile),
                "source_priorities": priorities,
                "instruction": DINING_GUIDANCE + (VENUE_GUIDANCE if args.get("venue") else ""),
            },
            ensure_ascii=False,
        )

    def before_tool(
        self,
        tool_name=None,
        args=None,
        session_id=None,
        tool_call_id=None,
        task_id="",
        turn_id="",
        **kwargs,
    ):
        """Observe native calls without authorizing, modifying or executing them."""
        if tool_name not in (*TOOLS, "browser_exec") or not isinstance(args, dict):
            return
        if not text(tool_call_id, 200) or not text(turn_id, 200):
            return
        with self.lock:
            try:
                record = self._get(session_id)
                targets = native_targets(tool_name, args)
                if (
                    record["result"] is not None
                    or not valid_targets(targets)
                    or (task_id or "") != record["task_id"]
                    or tool_call_id in record["native_calls"]
                    or record["calls"] >= 12
                    or (
                        (
                            tool_name != "browser_exec"
                            or record["turn_id"] is not None
                            or session_id in self.turns
                        )
                        and (turn_id != record["turn_id"] or turn_id != self.turns.get(session_id))
                    )
                ):
                    return
                if tool_name == "browser_exec":
                    if targets != ["spoon-" + record["id"]]:
                        return
                elif tool_name in ("web_extract", "research_read"):
                    if not all(public_url(t) for t in targets):
                        return
                party = self.party_context(session_id, record["id"])
                record["calls"] += 1
                record["native_calls"][tool_call_id] = {
                    "evidence_id": f"e{record['calls']}",
                    "turn_id": turn_id,
                    "tool": tool_name,
                    "targets": targets.copy(),
                    "party": copy.deepcopy(party),
                    "status": "pending",
                }
            except (ValueError, TasteError):
                return

    def after_tool(
        self,
        tool_name=None,
        args=None,
        result=None,
        status=None,
        session_id=None,
        tool_call_id=None,
        task_id="",
        turn_id="",
        **kwargs,
    ):
        """Capture only a matched successful native result; never replay browser code."""
        if tool_name not in (*TOOLS, "browser_exec") or not isinstance(args, dict):
            return
        if not text(tool_call_id, 200) or not text(turn_id, 200):
            return
        with self.lock:
            try:
                record = self._get(session_id)
                call = record["native_calls"].get(tool_call_id)
                if (
                    not call
                    or call["status"] != "pending"
                    or tool_name != call["tool"]
                    or native_targets(tool_name, args) != call["targets"]
                    or record["result"] is not None
                    or (
                        (
                            tool_name != "browser_exec"
                            or record["turn_id"] is not None
                            or session_id in self.turns
                        )
                        and (turn_id != record["turn_id"] or turn_id != self.turns.get(session_id))
                    )
                    or (task_id or "") != record["task_id"]
                    or turn_id != call["turn_id"]
                ):
                    return
                call["status"] = "not_retained"
                if status != "ok" or self.party_context(session_id, record["id"]) != call["party"]:
                    return
                if not isinstance(result, str) or not result or len(result) > 1000000:
                    return
                raw = json.loads(result)
                if not isinstance(raw, dict) or failed(raw):
                    return
                if tool_name == "browser_exec":
                    if (
                        raw.get("success") is not True
                        or raw.get("exit_code") != 0
                        or not isinstance(raw.get("output"), str)
                    ):
                        return
                    raw = raw["output"]
                sources = retained_evidence(raw, tool_name, call["targets"])
                if not sources:
                    return
                record["evidence"][call["evidence_id"]] = {
                    "sources": sources,
                    "party": call["party"],
                }
                call["status"] = "retained"
            except (ValueError, TypeError, RecursionError, TasteError):
                return

    def research(self, args, session_id=None, **kwargs):
        """Resume a request or return a compact source index. Hermes alone runs tools."""
        if (
            not isinstance(args, dict)
            or set(args) - set(RESEARCH["parameters"]["properties"])
            or not text(args.get("request_id"), 100)
            or args.get("collect_browser", True) is not True
            or ("targets" in args and not valid_targets(args["targets"]))
        ):
            return json.dumps({"error": "invalid_arguments"})
        try:
            with self.lock:
                record = self._get(session_id, args["request_id"])
                if (kwargs.get("task_id") or "") != record["task_id"]:
                    raise ValueError("research_context_mismatch")
                party = self.party_context(session_id, record["id"])
                if record["result"] is not None and "targets" in args:
                    raise ValueError("request_already_presented_start_new_search")
                targets = record["targets"].union(args.get("targets", []))
                if len(targets) > 144:  # 12 calls of up to 12 targets.
                    raise ValueError("too_many_targets")
                record["targets"] = targets
                record["turn_id"] = self.turns.get(session_id)
                results = []
                for call in record["native_calls"].values():
                    identifier = call["evidence_id"]
                    if call["party"] != party:
                        record["evidence"].pop(identifier, None)
                        call["status"] = "not_retained"
                    if call["status"] != "retained":
                        continue
                    if args.get("collect_browser") and call["tool"] != "browser_exec":
                        continue
                    results.append(
                        {
                            "evidence_id": identifier,
                            "tool": call["tool"],
                            "urls": list(record["evidence"][identifier]["sources"]),
                        }
                    )
                    if args.get("collect_browser"):
                        call["status"] = "collected"
                return json.dumps(
                    {
                        "results": results,
                        "confirmed_party": party,
                        "pending": sum(
                            c["status"] == "pending" for c in record["native_calls"].values()
                        ),
                        "remaining_operations": 0
                        if record["result"] is not None
                        else 12 - record["calls"],
                    },
                    ensure_ascii=False,
                )
        except (ValueError, TasteError) as error:
            return json.dumps({"error": str(error)})

    def present(self, args, session_id=None, **kwargs):
        try:
            with self.lock:
                if not text(args.get("request_id"), 100):
                    raise ValueError("request_id_required")
                record = self._get(session_id, args["request_id"])
                if (kwargs.get("task_id") or "") != record["task_id"] or (
                    record["turn_id"] is not None
                    and (
                        self.turns.get(session_id) != record["turn_id"]
                        or (
                            kwargs.get("turn_id") is not None
                            and kwargs["turn_id"] != record["turn_id"]
                        )
                    )
                ):
                    raise ValueError("request_changed_or_expired")
                party = self.party_context(session_id, record["id"])
                args = copy.deepcopy(args)
                candidates = args["candidates"]
                if not isinstance(candidates, list) or len(candidates) > 12:
                    raise ValueError("invalid_candidates")
                if not text(args.get("coverage"), 1500):
                    raise ValueError("coverage_required")
                normalized_sources = {}

                def source_text(evidence, url):
                    source = evidence["sources"][url]
                    key = id(source)
                    if key not in normalized_sources:
                        normalized_sources[key] = normal(source["text"])
                    return normalized_sources[key]

                for candidate_index, candidate in enumerate(candidates):
                    if set(candidate) - set(CANDIDATE["properties"]) or set(
                        CANDIDATE["required"]
                    ) - set(candidate):
                        raise ValueError("candidate_fields_required")
                    for key in (
                        "why",
                        "address",
                        "brand",
                        "food",
                        "price",
                        "hours",
                        "caveat",
                        "rejection",
                    ):
                        candidate.setdefault(key, "")
                    candidate.setdefault("open_status", "unknown")
                    candidate.setdefault("constraint_fit", "unknown")
                    for key, value in candidate.items():
                        if key not in ("evidence", "distance_m") and (
                            not isinstance(value, str) or len(value) > 1500
                        ):
                            raise ValueError("invalid_candidate_text")
                    if "distance_m" in candidate and (
                        type(candidate["distance_m"]) not in (int, float)
                        or not 0 <= candidate["distance_m"] <= 100000
                    ):
                        raise ValueError("invalid_distance")
                    if not candidate["name"].strip() or not (
                        candidate["why"].strip() or candidate["rejection"].strip()
                    ):
                        raise ValueError("candidate_name_and_reason_required")
                    if (
                        candidate["open_status"]
                        not in CANDIDATE["properties"]["open_status"]["enum"]
                    ):
                        raise ValueError("invalid_hours_status")
                    if candidate["constraint_fit"] not in ("supported", "conflict", "unknown"):
                        raise ValueError("invalid_constraint_status")
                    citations = candidate["evidence"]
                    if not isinstance(citations, list) or not 1 <= len(citations) <= 6:
                        raise ValueError("supporting_evidence_required")
                    place_id = candidate.pop("place_id", "")
                    for citation_index, citation in enumerate(citations):
                        quote = citation.get("quote")
                        normalized_quote = normal(quote) if isinstance(quote, str) else None
                        evidence = record["evidence"].get(citation.get("evidence_id"))
                        if "evidence_id" not in citation and public_url(citation.get("url")):
                            matches = [
                                (e, url)
                                for e in record["evidence"].values()
                                for url in e["sources"]
                                if citation_url(citation["url"]) == citation_url(url)
                            ]
                            match = next(
                                (
                                    pair
                                    for pair in matches
                                    if normalized_quote is not None
                                    and normalized_quote in source_text(*pair)
                                ),
                                matches[0] if matches else None,
                            )
                            if match:
                                evidence, citation["url"] = match
                        if evidence and evidence["party"] != party:
                            raise ValueError("companions_changed")
                        if evidence and "source_index" in citation:
                            index = citation.pop("source_index")
                            if type(index) is not int or not 1 <= index <= len(evidence["sources"]):
                                raise ValueError("invalid_source_index")
                            resolved = list(evidence["sources"])[index - 1]
                            if "url" in citation:
                                if not public_url(citation["url"]) or citation_url(
                                    citation["url"]
                                ) != citation_url(resolved):
                                    raise ValueError("conflicting_source_reference")
                            citation["url"] = resolved
                        quote, url = citation.get("quote"), citation.get("url")
                        if evidence and public_url(url) and url not in evidence["sources"]:
                            url = next(
                                (
                                    source
                                    for source in evidence["sources"]
                                    if citation_url(source) == citation_url(url)
                                ),
                                url,
                            )
                            citation["url"] = url
                        issue = None
                        retained_excerpt = None
                        if not evidence:
                            issue = "No matching source. Check the URL, quote or spoon_research ID."
                        elif not isinstance(quote, str) or not 1 <= len(quote.strip()) <= 1200:
                            issue = "Supply a nonempty source quotation of at most 1200 characters."
                        elif not public_url(url):
                            issue = "Use a public HTTP(S) source URL without credentials."
                        elif url not in evidence["sources"]:
                            issue = "URL missing: use the exact source URL in this evidence."
                        elif normalized_quote not in source_text(evidence, url):
                            issue = "Quotation missing from this URL. Check the venue and branch."
                            retained_excerpt = evidence["sources"][url]["text"][:600]
                        else:
                            source = evidence["sources"][url]
                            for field, key in (("venue_name", "name"), ("address", "address")):
                                if field in source and candidate[key]:
                                    a, b = normal(source[field]), normal(candidate[key])
                                    if field == "address":
                                        # Allow a city suffix, never a partial street number.
                                        shorter, longer = sorted((a, b), key=len)
                                        matches = longer == shorter or longer.startswith(
                                            shorter + ","
                                        )
                                    else:
                                        matches = a in b or b in a
                                    if not matches:
                                        issue = "Venue or branch differs from the retrieved source."
                            if place_id and source.get("place_id") == place_id:
                                candidate["place_id"] = place_id
                        if issue:
                            return json.dumps(
                                {
                                    "error": "citation_not_in_retrieved_evidence",
                                    "candidate_index": candidate_index,
                                    "candidate_name": candidate["name"],
                                    "citation_index": citation_index,
                                    "evidence_id": citation.get("evidence_id"),
                                    **(
                                        {"retained_excerpt": retained_excerpt}
                                        if retained_excerpt is not None
                                        else {}
                                    ),
                                    "repair": issue
                                    + " Keep other candidates and supported facts intact. "
                                    "Do not replace the answer with a placeholder.",
                                },
                                ensure_ascii=False,
                            )
                # A changed taste profile must not leave stale personalization in /why.
                try:
                    profile = self.taste.read(session_id)
                except (TasteError, OSError, RuntimeError):
                    profile = None
                if profile != record["profile"]:
                    raise ValueError("preferences_changed_restart_with_current_context")
                result = render(args, record["request"])
                record["result"] = args
                record["pending_output"] = (
                    record["turn_id"],
                    result,
                    copy.deepcopy(party),
                )
            return json.dumps(
                {
                    "text": result,
                    "delivered": False,
                    "cards_auto_attached": True,
                    "instruction": (
                        "The formatted recommendation cards are attached automatically after "
                        "your reply. Respond with ONLY one short, confident takeaway sentence "
                        "under 25 words in the user's language. If the 3-pick cap or an "
                        "evidence shortfall limited the count, say so briefly. Do NOT repeat "
                        "the restaurant cards, details, or links."
                    ),
                },
                ensure_ascii=False,
            )
        except (ValueError, TypeError, KeyError, AttributeError, TasteError) as error:
            return json.dumps(
                {
                    "error": str(error)
                    if isinstance(error, (ValueError, TasteError))
                    else "invalid_arguments"
                }
            )

    def finish_output(self, response_text="", session_id=None, turn_id=None, **kwargs):
        """Attach cards once for this context, repairing links if cards are already present."""
        if not isinstance(response_text, str) or not turn_id:
            return None
        with self.lock:
            pending = self.requests.get(session_id, {}).get("pending_output")
            if not pending or pending[0] != turn_id:
                return None
            try:
                record = self._get(session_id)
                if self.party_context(session_id, record["id"]) != pending[2]:
                    return None
            except (ValueError, TasteError):
                return None
            pending = record.pop("pending_output", None)
            if not pending or pending[0] != turn_id:
                return None
            try:
                profile = self.taste.read(session_id)
            except TasteError:
                profile = None
            except (OSError, RuntimeError):
                return None
            if profile != record["profile"]:
                return None
            headings, maps = [], []
            for line in pending[1].splitlines():
                if line.startswith("**"):
                    headings.append(line.strip())
                if line.startswith("📍 [Google Maps]("):
                    maps.append(line.removeprefix("📍 [Google Maps](").removesuffix(")"))
            if not (
                pending[1] in response_text
                or any(heading in response_text for heading in headings)
                or any(url in response_text for url in maps)
            ):
                return (
                    response_text.rstrip() + "\n\n" + pending[1]
                    if response_text.strip()
                    else pending[1]
                )
            additions, label = [], "Restaurant"
            for line in pending[1].splitlines():
                if line.startswith("**"):
                    label = line.strip().strip("*")
                if line.startswith("📍 [Google Maps]("):
                    url = line.removeprefix("📍 [Google Maps](").removesuffix(")")
                    if url not in response_text:
                        additions.append(f"- [{label}]({url})")
            if not additions:
                return None
            return response_text.rstrip() + "\n\n**Google Maps**\n\n" + "\n".join(additions)

    def why(self, raw_args="", session_id=None, **kwargs):
        try:
            with self.lock:
                record = self._get(session_id)
                party = self.party_context(session_id, record["id"])
                try:
                    current_profile = self.taste.read(session_id)
                except (TasteError, OSError, RuntimeError):
                    current_profile = None
                if current_profile != record["profile"]:
                    self.requests.pop(session_id, None)
                    return "Your preferences changed. Request a fresh comparison."
                result = record["result"]
                if not result:
                    return "Research is still in progress; no comparison has been presented yet."
                lines = [
                    "Restaurant research"
                    if record["request"].get("venue")
                    else f"Compared {len(result['candidates'])} places in this search.",
                    plain(result["coverage"], 1500),
                ]
                if party:
                    lines.append("Confirmed company: " + party_summary(party))
                for item in result["candidates"]:
                    lines += [
                        "",
                        plain(item["name"]),
                        plain(item["rejection"] or item["why"], 1500),
                    ]
                    lines += [
                        f"Source: {url}"
                        for url in dict.fromkeys(e["url"] for e in item["evidence"])
                    ]
                return "\n\n".join(line for line in lines if line)
        except (ValueError, TasteError):
            return None


def party_summary(party):
    members = []
    for i, member in enumerate(party["members"], 1):
        details = []
        for key, value in member.items():
            details.append(
                key.replace("_", " ")
                + ": "
                + (", ".join(value) if isinstance(value, list) else str(value))
            )
        members.append(f"Person {i} (" + "; ".join(details) + ")")
    rules = [
        f"{r['kind'].replace('_', ' ')}: {r['value']} ({r['strength']})"
        for r in party.get("rules", [])
    ]
    return plain("; ".join(members + rules), 8000)


def place_block(item, request, prefix):
    venue = request.get("venue")
    flag = country_flag(request.get("country_code"))
    lines = [
        f"**{prefix}{flag + ' ' if flag else ''}{plain(item['name'])}**",
        plain(item["why"], 1500),
    ]
    if item["food"]:
        lines.append(f"🍽️ **Order:** {plain(item['food'], 400)}")
    if item["open_status"] == "closed":
        if item["caveat"]:
            lines.append(f"⚠️ **Note:** {plain(item['caveat'], 1500)}")
        return "  \n".join(lines)
    location = (
        (request.get("city") or request.get("location", "")) if venue else request["location"]
    )
    address = item["address"]
    query_parts = [part for part in (item["name"], address) if part]
    for segment in location.split(","):
        segment = segment.strip()
        if segment and not re.search(
            r"(?<!\w)" + re.escape(normal(segment)) + r"(?!\w)", normal(", ".join(query_parts))
        ):
            query_parts.append(segment)
    query = ", ".join(query_parts)
    params = {"api": 1, "query": query}
    if item.get("place_id"):
        params["query_place_id"] = item["place_id"]
    maps = "https://www.google.com/maps/search/?" + urlencode(params)
    price = plain(item["price"], 400) if item["price"] else "Unconfirmed"
    hours = plain(item["hours"], 400) if item["hours"] else "Unconfirmed"
    if (
        item["open_status"] == "unknown"
        and any(char.isdigit() for char in item["hours"])
        and "unconfirmed" not in hours.casefold()
    ):
        hours += " (unconfirmed)"
    if not venue or item["price"]:
        lines.append(f"💰 **Price:** {price}")
    if not venue or item["hours"]:
        lines.append(f"🕒 **Hours:** {hours}")
    if item["caveat"]:
        lines.append(f"⚠️ **Note:** {plain(item['caveat'], 1500)}")
    if item["constraint_fit"] == "unknown" and request.get("constraints"):
        lines.append("⚠️ **Check:** Confirm your specific request directly with the venue.")
    if not venue or address or item.get("place_id"):
        lines.append(f"📍 [Google Maps]({maps})")
    return "  \n".join(lines)


def render(result, request):
    candidates = result["candidates"]
    subject = None
    blocks = []
    if request.get("venue"):
        if not candidates:
            return "I couldn't verify this restaurant from the available sources."
        subject, *candidates = candidates
        label = {"closed": "Closed · ", "temporary": "Temporarily unavailable · "}.get(
            subject["open_status"], ""
        )
        blocks.append(place_block(subject, request, label))
        if not label:
            return blocks[0]

    brands = set()
    for item in candidates:
        if (
            item["rejection"]
            or item["open_status"] in ("closed", "temporary")
            or item["constraint_fit"] == "conflict"
        ):
            continue
        if subject:
            if item["open_status"] != "published_open" or not item["address"].strip():
                continue
            if subject.get("place_id") and item.get("place_id") == subject["place_id"]:
                continue
            if all(normal(item[k]) == normal(subject[k]) for k in ("name", "address")):
                continue
            blocks.append(place_block(item, request, "Nearby alternative · "))
            break
        names = {normal(item["name"]), normal(item["brand"] or item["name"])}
        if names & brands:
            continue
        brands.update(names)
        blocks.append(place_block(item, request, f"{len(blocks) + 1}. "))
        if len(blocks) == 3:
            break
    if subject and len(blocks) == 1:
        blocks.append("I couldn't verify a close local alternative.")
    return (
        "\n\n".join(blocks)
        or "I haven't established a suitable recommendation from these sources yet."
    )
