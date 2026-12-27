# Spoonmaster Holiday Audit (2026-12-26)

## Round 2 Track C Summary (2026-12-27 — C5 & C1)

- **Branch:** `fix/holiday-round2-places-cap-c1` (branched from `origin/main` at `fe7ae6a`).
- **Implemented scope:**
  - **C5 (My Places storage cap + city index):** Added `MAX_PLACES = 200` per owner in `spoonmaster/taste.py` (`TasteStore.change_place()`), raising `TasteError("places_full")` on new inserts at capacity while still permitting updates to existing `(owner, id)` rows, `move_to` collection changes, removals, and saves for other owners. Added `CREATE INDEX IF NOT EXISTS places_owner_city ON places (owner, city)` so city-filtered queries and per-owner counts use the index (including on existing databases on next write). Documented the 200-place per-identity cap in `README.md`.
  - **C1 (Retire disconnected onboarding reminder):** Removed dead `REMINDER`, `Onboarding.selected()`, `OnboardingStore.claim_reminder()`, and leftover `"offered"` flag in `self.offered`, while preserving stored SQLite `reminded` boolean field compatibility in `OnboardingStore`. Updated `INTRO`, `README.md`, `TRACKER.md` (including T7 note), and tests (`tests/test_onboarding.py`, `tests/test_taste_host.py`).
- **Test & Verification Results:**
  - **Local suite:** `.venv/bin/python -B -m unittest discover -v` — **150 tests run (2 host-only skipped), 0 failures**.
  - **Isolated Hermes check (`scripts/check-hermes.py`):** `plugins doctor`, `plugins validate --install-deps`, **150/150 tests passed (`1.784s`, 0 skipped)**, and native profile deletion/teardown verified.
  - **Static gates:** `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `sh .standards/check-standards.sh`, and `git diff --check` all passed.
- **Claude Opus Adversarial Review Verdict (`claude -p --model opus --effort high --permission-mode plan`):**
  - **PASS** — 0 MUST-FIX findings. Applied both MINOR polish items (dropped dead `"offered"` key from `self.offered[scope]` in `spoonmaster/onboarding.py` and tightened `TRACKER.md` evidence + T7 retirement note).

## Pass 2 Summary & Deferred Backlog

- **Branch:** `chore/holiday-pass2-cleanup` (branched from `main` at `55cdc23`).
- **Commit status:** Blocked on `git commit` in this subagent shell by the native pre-tool provenance hook (`Native tool/provenance validation failed`), so all Pass 2 changes are staged/unstaged in the working tree on `chore/holiday-pass2-cleanup` awaiting commit from the parent session in logical chunks (Buckets 1+2 runtime/hygiene, Bucket 1+2 tests, C12, C3+C11, C2, and this audit update).
- **Implemented scope:**
  - **Bucket 1 (H1–H17):** Bounded `Page URL:` regex (`^[^\S\n]*Page URL:`) + `\n\rPage URL:` regression test (H1); early `pending_output` check in `finish_output()` before `_get()`/`party_context()` (H2); removed dead `review_sources`, `LOCATION_PROMPT`, `picker=None`, and redundant `deepcopy` in `present()` (H3–H6); cleaned up `test_locales.py`, `test_research_flow.py`, `test_companions.py`, `test_registration.py` (with `socket.create_connection` + `socket.socket.connect` guards), and `test_taste_host.py` (H7–H13); removed 63 orphan `.pyc` files (H14); ignored `.env*` in test copy scripts and `*.sqlite3*` in `.gitignore` (H15–H16); extracted shared `DELETE_CONFIRMATION` constant (H17).
  - **Bucket 2 (M1–M5):** Cached normalized source text per `present()` call (M1); added single-group `CompanionStore.read_group()` for `_party()` (M2); removed unreachable `ipaddress.ip_address(host)` check (M3); moved blocked `browser_exec` case before `spoon_present` in `test_browser_host.py` (M4); restored omitted Google Maps links in shared chats when `taste.read()` raises `TasteError` (M5).
  - **Approved Bucket 3:** `spoon_profile` fails closed with `storage_not_enabled` when `enabled=False` (C12); added explicit `TasteStore.transaction(readonly=True)` using `?mode=rw`, `PRAGMA query_only=ON`, and `BEGIN DEFERRED` (supporting hot-journal crash recovery and concurrent reads without 2s writer lock waits or dropped `after_tool` evidence) for `read()`, `places()`, `LocaleStore.read_city()`, `LocaleStore.memory_mode()`, `CompanionStore.read()`, `CompanionStore.read_group()`, and `OnboardingStore.status()` (C3 + C11); clarified `docs/architecture.md` so temporary closures also allow one verified `published_open` alternative (C2).
- **LOC delta vs `main` (`55cdc23`):**
  - Source (`__init__.py`, `spoonmaster/*.py`, `scripts/*.py`): `3,837 -> 3,883` (`+46` LOC)
  - Tests (`tests/*.py`): `2,675 -> 3,033` (`+358` LOC)
  - Total Python LOC: `6,512 -> 6,916` (`+404` LOC)
- **Before / After Test & Benchmark Results:**
  - **Baseline (`main`, 4 runs):** 133 tests run (2 host-only skipped), 0 failures; unittest `0.600s, 0.617s, 0.602s, 0.613s` (median `0.608s`), wall `0.92s, 0.86s, 0.84s, 0.85s` (median `0.855s`).
  - **After (`chore/holiday-pass2-cleanup`, 4 runs):** 148 tests run (2 host-only skipped), 0 failures; unittest `0.725s, 0.709s, 0.714s, 0.709s` (median `0.712s`), wall `1.10s, 0.97s, 0.97s, 0.97s` (median `0.97s`).
  - **Isolated Hermes check (`scripts/check-hermes.py`):** `plugins doctor`, `plugins validate --install-deps`, **148/148 tests passed (`1.762s`, 0 skipped)**, and profile teardown verified.
  - **H1 regex benchmark (5-run median):** `16k_lf`: `977.584 ms -> 0.268 ms` (~3,648x faster); `16k_crlf`: `1975.357 ms -> 0.540 ms` (~3,658x faster).
- **Claude Opus Adversarial Review Verdict (`claude -p --model opus --effort high --permission-mode plan`):**
  - Initial review flagged 1 MUST-FIX (`?mode=ro` failing with `SQLITE_READONLY_ROLLBACK` on hot journals) and minor test/hint items. Fixed via `?mode=rw` + `PRAGMA query_only=ON` + `BEGIN DEFERRED` + hot-journal subprocess crash test, paused hint update, real `TasteService` shared-chat test, duplicate tuple removal, and `socket.socket.connect` guard.
  - Re-review verdict: **No MUST-FIX issues remain, and the code is ready to commit** (with Ruff lint/format, `git diff --check`, and `scripts/check-hermes.py` all passing).
- **Preserved Deferred Backlog (Untouched in Pass 2; C1 and C5 resolved in Round 2 Track C):**
  - ~~**C1:** Restore or retire disconnected onboarding reminder (`onboarding.py`, `onboarding_store.py`, `README.md`).~~ *(Resolved 2026-12-27: retired runtime reminder, kept SQLite `reminded` compatibility.)*
  - **C4:** Coalesce up to 4 startup SQLite transactions in `spoon_dine`.
  - ~~**C5:** Add storage cap and city index for My Places (`places.py`, `taste.py`, `README.md`).~~ *(Resolved 2026-12-27: added `MAX_PLACES = 200` and `places_owner_city` index.)*
  - **C6:** Slim `taste_profile` JSON returned by `spoon_dine`.
  - **C7:** Consolidate tool schemas and dining instructions (`__init__.py`, `outing.py`, `research_flow.py`).
  - **C8:** Change `spoon_research` index from full URL list to incremental.
  - **C9:** Deduplicate or reuse identical native search queries within a request.
  - **C10:** Move JSON parsing / extraction outside `self.lock` in `after_tool()`.

---

Strictly read-only Wave 1 / Pass 1 audit at `main` (`55cdc23c2e2122ba391a05104660944b79e1684e`, 3 commits ahead of local `origin/main`). No source, test, config, or git state was modified.

## Baseline Test Suite

Command: `.venv/bin/python -B -m unittest discover -v`

| Run | Tests run | Skipped (host-only) | Failures / Flakes | Unittest time | Wall time (`real`) |
|---:|---:|---:|---:|---:|---:|
| 1 | 133 | 2 | 0 | 0.657 s | 1.18 s |
| 2 | 133 | 2 | 0 | 0.635 s | 0.90 s |
| 3 | 133 | 2 | 0 | 0.626 s | 0.89 s |
| 4 | 133 | 2 | 0 | 0.666 s | 0.96 s |
| **Median** | **133** | **2** | **0** | **0.646 s** | **0.93 s** |

Total code size: 3,837 lines across `__init__.py`, `spoonmaster/*.py`, and `scripts/*.py`; 2,675 lines across 12 nonempty `tests/*.py` files.

---

## Bucket 1: High-Win / Low-Risk (Safe for Pass 2)

17 surviving findings (H1–H17), verified against current source and active roadmap.

| ID | Location | Finding & Proposed Fix | Est. Impact | Risk / Notes |
|---|---|---|---|---|
| **H1** | `spoonmaster/research_flow.py:255-259` (`:257`) | **Quadratic browser-output regex under shared lock:** `r"(?im)^\s*Page URL:"` allows `\s*` to cross newlines, causing $O(N^2)$ backtracking on blank lines under `self.lock`. Replace with `r"(?im)^[^\S\n]*Page URL:"` (preserves lone-`\r` handling; 0 mismatches across 400k fuzz cases). Add `\n\rPage URL:` regression test. | **~3,300x faster** worst case (16k blank lines: 894–906 ms -> 0.27–0.29 ms; CRLF: 1,796 ms -> 0.66 ms); 1 LOC change + test. | Low; exact semantic match verified against 400k fuzzed inputs. |
| **H2** | `spoonmaster/research_flow.py:774-782` | **No-op `finish_output` validates private state before checking `pending_output`:** Unrelated replies in active dining sessions call `_get()` and `party_context()` unnecessarily. Check whether `self.requests.get(session_id)` has `pending_output` for `turn_id` first, then run full expiry/owner/party/profile checks before returning. | +3 LOC; saves 2 identity lookups (or 4 + companion DB read with active party) per unrelated turn in active sessions. | Low; keeps all security/revision checks on actual output rewrites. |
| **H3** | `spoonmaster/locales.py:318-331` | **Dead `review_sources` method:** Zero callers in runtime, scripts, or tests (only mentioned in `docs/history`). Delete method; keep `self.generation` (used at `:358, :396`). | **-14 LOC** | Low; unused export. |
| **H4** | `spoonmaster/outing.py:3-7` | **Unused `LOCATION_PROMPT` constant:** Zero references in runtime or tests. Delete constant. | **-5 LOC** | Low; unused constant. |
| **H5** | `spoonmaster/onboarding.py:301, 306` | **Unused `picker=None` parameter in `_interactive()`:** Neither caller (`:399, :401`) passes `picker`. Drop parameter and call `self._ask` directly. | **-1 LOC** | Low; private method cleanup. |
| **H6** | `spoonmaster/research_flow.py:746` | **Redundant second `deepcopy` in `present()`:** `args` is already deep-copied at `:625` and unmutated before `:746`. Store `args` directly as `record["result"]`. | Saves ~40 us per `present` call; 0 net LOC. | Low; `args` is private to `present()`. |
| **H7** | `tests/test_locales.py:1, 30-44, 59, 61-63, 88, 201` | **Orphan dispatcher & vacuous assertions in locale tests:** `dispatch()` (`:61-63`) and `response()` (`:30-44`) are never called by production code, making `self.assertFalse(self.calls)` at `:88` and `:201` vacuous. Remove fixture/assertions and update stale module docstring (`:1`) and test names (`:82, :197`). | **-21 test LOC** | Low; removes false coverage signal. |
| **H8** | `tests/test_locales.py:76-80` | **Over-permissive `confirm()` test helper:** Treats any non-JSON string (including `HELP` text) as `{"saved": True}`. Require `"Saved source list"` or `"Remembered city sources"` in non-JSON replies. | +1–2 test LOC; prevents silent regression in `:229`. | Low; tightens test accuracy. |
| **H9** | `tests/test_research_flow.py:183, 273, 285` | **Self-counting `self.calls` assertions:** Assertions check a list populated only by the test helper (`:56`), not actual host dispatch. Remove those 3 assertions and rename `:270`, while **keeping** `self.calls` (used for `tool_call_id` generation at `:48`) and keeping the `terminal` rejection check. | **-3 test LOC** | Low; preserves ID generation and invalid-arg regression. |
| **H10** | `tests/test_research_flow.py:219-227` | **Duplicate stale-work test:** Overlaps stronger coverage in `tests/test_research_batch.py:91-102` and `tests/test_browser_evidence.py:135-155`. Delete duplicate method. | **-9 test LOC** | Low; fully covered elsewhere. |
| **H11** | `tests/test_companions.py:81-82, 240-261, 275-279` | **Companion test cleanup:** Delete unused `capture()` helper (`:81-82`); add assertion in `:240-261` verifying confirmed active party (`flow.context(...)`) actually contains only selected rules; rename `:275-279` to reflect target-storage scope. | -2 LOC, +2 assertion LOC; closes preview-only test gap. | Low; strengthens coverage. |
| **H12** | `tests/test_registration.py:121, 156-165` | **Overstated network-guard test:** Patches only `urllib.request.OpenerDirector.open`, which misses sockets/subprocesses. Narrow test description or add `socket.create_connection` guard. | ~2 test LOC | Low; aligns claim with guard. |
| **H13** | `tests/test_taste_host.py:95` | **Unconsumed host schema property check:** `web_search.limit` (`:95`) is never sent or read by Spoonmaster. Delete `:95` only (keep `:91-94`). | **-1 test LOC** | Low; avoids coupling to unused upstream field. |
| **H14** | `spoonmaster/__pycache__/`, `tests/__pycache__/` | **Orphan `.pyc` bytecode files:** 63 untracked `.pyc` files (30 in `spoonmaster/__pycache__/`, 33 in `tests/__pycache__/`) for deleted modules (`discovery`, `hours`, `plugin`, `recommendations`, `shortlist`, etc.). | **~751 KB** local disk cleanup; 0 runtime speed gain. | Low; untracked local cleanup only. |
| **H15** | `scripts/check-hermes.py:77-79`, `scripts/interactive-hermes.py:113` | **Dev copy scripts do not ignore `.env` / `.env.*`:** If a `.env` exists in a developer checkout, `shutil.copytree` would copy it into the isolated test profile. Add `".env"`, `".env.*"` to `ignore_patterns`. | +2 LOC; prevents accidental secret copy into test profiles. | Low; defensive hygiene (no `.env` present in repo now). |
| **H16** | `.gitignore:14-15` | **`.gitignore` omits `*.sqlite3*`:** Runtime DB is `taste.sqlite3`, which `*.db` and `*.sqlite` do not match. Add `*.sqlite3*`. | +1 LOC; prevents accidental DB commits. | Low; defensive hygiene. |
| **H17** | `spoonmaster/taste_service.py:208`, `spoonmaster/onboarding.py:383`, `__init__.py:75` | **Fragile deletion-string coupling:** Post-delete cleanup across modules matches the literal sentence `"Your saved taste profile and companions have been deleted."`. Extract a shared constant. | ~2 LOC; prevents silent cleanup break on copy edits. | Low; pure refactor. |

---

## Bucket 2: Medium-Win / Medium-Risk

5 findings (M1–M5) with meaningful tradeoffs or broader test needs.

| ID | Location | Finding & Tradeoff | Est. Impact | Risk / Notes |
|---|---|---|---|---|
| **M1** | `spoonmaster/research_flow.py:672-705` | **Repeated `normal()` work on URL-only citations:** Without `evidence_id`, `present()` scans `record["evidence"].values()` and re-normalizes 16k excerpts per citation. Cache normalized source text per `present()` call (preserving first-match order and party check). | Worst-case 72-citation fixture: **123–129 ms -> 10–11 ms** (~11.5x); typical call: **1.2 ms -> 0.3 ms**. | Medium; must preserve exact match order and party validation. |
| **M2** | `spoonmaster/companions.py:30-56, 309-335` | **`_party()` decodes and validates all saved groups (up to 20 x 20 KB):** Calls `store.read(owner)` instead of querying only `party["label"]`. Direct single-group query avoids O(N) JSON parse/validation and stops corrupt sibling groups from blocking an unrelated active party. | Avoids up to ~400 KB JSON decode/validation per matched research call. | Medium; must keep exact revision/corrupt-row validation for the active group. |
| **M3** | `spoonmaster/locales.py:3, 68-72` | **Unreachable `ipaddress.ip_address(host)` check:** Regex at `:64` already requires `[a-z0-9.-]+\.[a-z]{2,63}`, so IPv4/IPv6 literals fail before `:68` (0 of 2,266 regex-passing hosts parsed as IP). Removing saves 5 LOC, but touches T14 URL-safety code. | **-5 LOC** | Medium; keep `127.0.0.1` tests and review alongside T14 if kept/removed. |
| **M4** | `tests/test_browser_host.py:102-110` | **Vacuous blocked-result test after `spoon_present`:** `before_tool` already ignores calls once `record["result"]` is set. Move case before `spoon_present` (requires throwaway Hermes profile run to verify). | Test quality fix only (0 LOC net). | Medium; already covered in `:51-54` and `test_browser_evidence.py:93-97`. |
| **M5** | `spoonmaster/research_flow.py:783-787` | **Shared-chat Maps link restoration bug:** In `present()` (`:739-744`), `TasteError` (such as `private_context_required` in shared/group chats) falls back to `profile = None` and matches `record["profile"]`. In `finish_output()` (`:783-787`), `TasteError` returns `None`, so omitted Google Maps links are never restored in shared chats. Treat `TasteError` as `None` (matching `present()`) and add a shared-chat test. | +2 LOC + test; fixes silent feature drop in group/shared chats. | Medium; verify no private profile data leaks into `finish_output` (additions only contain public Maps URLs from `pending[1]`). |

---

## Bucket 3: Critical / Redesign / Privacy / Access (Must Ask Owner First)

12 decisions (C1–C12) touching product behavior, schema/prompt contracts, SQLite concurrency/privacy boundaries, or deferred roadmap policy.

| ID | Location | Decision Needed | Recommendation / Context |
|---|---|---|---|
| **C1** | `spoonmaster/onboarding.py:18-19, 27-30, 214-225`; `spoonmaster/onboarding_store.py:74-81`; `README.md:170` | **Restore or retire disconnected onboarding reminder?** T7 promised a one-time post-skip reminder, and `selected()`, `REMINDER`, and `claim_reminder()` still exist with tests (`test_onboarding.py:56-66, 89, 168-176, 198`, `test_taste_host.py:50-51`), but commit `85c1471` disconnected `selected()` from `__init__.py`. | **Retire** runtime reminder code/copy while keeping stored SQLite `reminded` field compatibility (or explicitly re-wire if desired). |
| **C2** | `docs/architecture.md:38-41`; `spoonmaster/research_flow.py:910-933` | **Should temporary closures offer a nearby alternative?** `docs/architecture.md:38-41` says *"Only a closed subject allows one alternative"*, whereas `render()` (`:910-933`), `VENUE_GUIDANCE` (`outing.py:21`), and `PRESENT` (`research_flow.py:156-158`) allow one verified `published_open` alternative for `temporary` closures too. | **Keep code, clarify `docs/architecture.md`** so temporary closures/nights off can offer an alternative when available. |
| **C3** | `spoonmaster/taste.py:104-153` | **Allow read-only SQLite transactions without `BEGIN IMMEDIATE`?** Currently `read()`, `places()`, `LocaleStore.read_city()`, `CompanionStore.read()`, and `OnboardingStore.status()` all acquire `BEGIN IMMEDIATE` writer locks and set `PRAGMA secure_delete=ON`, risking 2 s lock contention across readers/writers. | **Add explicit `readonly=True` path** for pure reads while keeping `BEGIN IMMEDIATE` as default for all write/revision-checked operations. |
| **C4** | `spoonmaster/research_flow.py:398-430`; `spoonmaster/locales.py:301-316`; `spoonmaster/places.py:80-88` | **Coalesce up to 4 startup SQLite transactions in `spoon_dine`?** Currently opens separate transactions for `taste.read`, `memory_mode`, `read_city`, and `places` (which re-reads `profile` for consent). | **Defer until C3 is measured**; any consolidation must preserve `places()` enabled-profile consent check. |
| **C5** | `spoonmaster/taste.py:155-169, 200-204`; `spoonmaster/places.py:16-36, 83-88` | **Should My Places have a storage cap and city index?** Unlike tastes (100), companions (20), and locales (20), `places` has no row quota and loads/sorts all city rows in Python before slicing 5. | **Set an explicit per-owner cap** (e.g., 100 or 200) and disclose in `README.md` before public release. |
| **C6** | `spoonmaster/research_flow.py:431-443` | **Slim `taste_profile` JSON returned by `spoon_dine`?** Returning full metadata (`id`, `provenance`, `updated_at`, etc.) expands 100 prefs to 22,147 chars vs 9,490 chars for core fields (57% smaller). | **Consider slimming model-facing view** (keeping `confidence` + `item`/`kind`/`polarity`/`scope`/`context`), while retaining full `record["profile"]` for stale-profile detection (`:743`) and `spoon_profile` for `expected_revision`. |
| **C7** | `__init__.py:24-66`; `spoonmaster/outing.py:10-61`; `spoonmaster/research_flow.py:153-176` | **Consolidate tool schemas and dining instructions?** 8 tool schemas total 13,769 chars; `DINING_GUIDANCE` adds 2,695 chars (+1,198 for `VENUE_GUIDANCE`). Some `PRESENT` guidance overlaps `DINING_GUIDANCE`. | **Defer until Phase 4 ChatGPT trials**; optimize without weakening privacy, branch-matching, or uncertainty rules (D-025/D-026). |
| **C8** | `spoonmaster/research_flow.py:583-614` | **Change `spoon_research` index from full URL list to incremental?** Theoretical cap is ~393 KB (12 x 16 x 2,048 chars), though typical calls are small. | **Keep full index**; required for resuming unfinished requests cleanly (`docs/architecture.md:72-74`). |
| **C9** | `spoonmaster/research_flow.py:464-486` | **Deduplicate or reuse identical native search queries within a request?** Code currently rejects duplicate `tool_call_id` but counts repeated identical queries against the 12-call cap. | **Keep current behavior**; `docs/architecture.md:86-87` specifies counting all 12 matching calls including failures, and passive hooks cannot block host execution. |
| **C10** | `spoonmaster/research_flow.py:518-558` | **Move JSON parsing / extraction outside `self.lock` in `after_tool()`?** | **Defer**; H1 eliminates the 900 ms regex spike, and unlocking mid-hook introduces stale-work race complexity. |
| **C11** | `spoonmaster/research_flow.py:488, 533-534, 557` | **Should transient DB lock errors during `party_context()` drop captured evidence?** Today a `TasteError` (e.g. SQLite lock timeout) in `after_tool` marks the call `not_retained`, permanently discarding valid evidence while consuming 1 of 12 budget calls. | **Decide alongside C3**; read-only companion reads greatly reduce lock contention. |
| **C12** | `spoonmaster/taste_service.py:214-218` | **Should `spoon_profile` expose paused tastes to the model?** `spoon_profile` returns the profile dict even when `enabled=False` (relying on model obedience), whereas `places()` fails closed with `storage_not_enabled`. | **Owner decision**; clarify intended privacy contract before T14 security review. |

---

## Bucket 4: Rejected / False Positives

All remaining Codex suggestions and initial audit hypotheses were verified and **rejected**:

1. **Delete `tests/test_surviving_contracts.py:49-54` (`test_context_defaults_time_and_location_without_device_inference`):** Rejected. It is the only test guarding the `"Do not infer location from IP"` privacy contract in `spoonmaster/outing.py:29`. Rename/strengthen rather than delete.
2. **Replace `json.loads(json.dumps(...))` deep copies (`spoonmaster/taste.py:245`, `spoonmaster/locales.py:417`):** Rejected. Benchmarked `copy.deepcopy` at 373 us vs 216 us for JSON round-trip on a full taste profile (1.7x slower); `locales.py:417` saves only ~10 us per proposal.
3. **Extract binding-eviction helper in `spoonmaster/taste_service.py:103-107, 173-177`:** Rejected. Nets ~1 LOC while adding indirection to security-sensitive identity binding code.
4. **Trim proxy permutation tests (`tests/test_browser_evidence.py:57-73, 181-191`):** Rejected for now. Redundant in code paths, but directly guards the D-023 / T13b catalog security fix; keep through T14.
5. **Early-exit traversal in `retained_evidence()` (`spoonmaster/research_flow.py:213-244`):** Rejected. Worst-case 30,000 irrelevant dicts took 12.16 ms, and payload input is already capped at 1M chars.
6. **Short-input fast path in `observe()` (`spoonmaster/research_flow.py:333-349`):** Rejected. 4,096 chars took 39 us (16k took 0.153 ms); naive prefix truncation risks turning a long message into a false `"cancel"`/`"stop"` match.
7. **Early-stop character loop in `plain()` (`spoonmaster/cards.py:7-12`):** Rejected. No runtime caller supplies 16k–1M char strings to `plain()`.
8. **Global expiry scan optimization in `_get()` (`spoonmaster/research_flow.py:351-361`):** Rejected. 100 retained requests adds ~8.3 us, and H2 already eliminates the no-op `finish_output` call path.
9. **Truncate native tool results in hooks (`spoonmaster/research_flow.py:536-555`):** Rejected. Hooks are passive observers by Hermes design; native result size belongs to host tool configuration.
10. **Startup imports (`__init__.py:3-10`), registration (`:13-120`), `ladders.json` caching (`locales.py:94-106`), `profile_view.py:24-25`:** Confirmed healthy / non-bottlenecks (import 36.4 ms, registration 26 us, cached guide 0.02 us; old taste labels can still exist in saved SQLite profiles).
11. **Suspected per-tool-call DB read & `runtime_owner` caching:** Rejected. `party_context` DB reads occur only on matched dining research calls with an active party, and repeating `runtime_owner` checks is required to detect mid-session identity swaps (`tests/test_taste_service.py:119-128, 231-241`).

---

## Test Suite Purge Summary

- **133 tests / 12 nonempty files (2,675 LOC):**
  - **KEEP (3 files + `__init__.py`):** `tests/test_taste.py`, `tests/test_taste_service.py`, `tests/test_research_batch.py`, `tests/__init__.py`.
  - **TRIM (9 files):** `tests/test_locales.py` (H7, H8), `tests/test_research_flow.py` (H9, H10), `tests/test_companions.py` (H11), `tests/test_registration.py` (H12), `tests/test_taste_host.py` (H13 + C1 if retired), `tests/test_onboarding.py` (C1 if retired), `tests/test_browser_host.py` (M4), `tests/test_browser_evidence.py` (keep proxy tests through T14), `tests/test_surviving_contracts.py` (keep `:49-54`, rename/strengthen only).
  - **DELETE (0 whole files; 3–4 individual methods/helpers):** `test_research_flow.py:219-227` (H10), `test_companions.py:81-82` (H11), plus `test_onboarding.py:64-66, 168-176` if C1 retires reminders.

---

## Recommended Pass 2 Order & Scope Limits

1. **H1** (regex fix + `\n\rPage URL:` regression test) and **M5** (shared-chat Maps link restoration + test, if approved).
2. **H2–H6** (small runtime cleanups) and **H15–H17** (`.env` copy-ignore, `.gitignore`, shared delete constant).
3. **H7–H13** (test hygiene cleanup) and optional **H14** (local `__pycache__` cleanup).
4. Owner decisions required on **C1**, **C2**, **C3 + C11**, **C5**, and **C12** before touching behavior/storage contracts.

**Remaining unverified boundaries (unchanged):** live provider latency and ranking quality (Phase 4 trials), Telegram surface checks (V1/V2), Tabelog access review (V5), and the final public-boundary security review (T14).
