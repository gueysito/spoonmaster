# Tracker

The single task authority. Status: `done`, `next`, `in progress`, `planned`, `postponed`, `blocked`, `cut`.
Estimates are hours of build time; reforecast when a task passes twice its estimate.

## Next-version sequence

**Phases 1–4 are signed off by the owner (2027-01-01). Stage 5, the 0.2.0 Marketplace update, is in progress.**

| Checkpoint | Status | Evidence |
|---|---|---|
| Discovery count (2027-01-01) | implemented | Plan first searches for three distinct picks by default within 1-2 rounds. Respect counts, range tops, singular requests, venue rules and multi-stop needs. Explain shortfalls or the three-pick cap briefly. Prompt regression in `tests/test_research_flow.py`. Owner verified three picks on Telegram. |
| T17 Marketplace 0.2.0 (2027-01-01) | in progress | Owner approved banner, card text, listing page and five screenshots rendered from real test results. README now leads with benefits; detail moved to [guide](docs/guide.md). Version 0.2.0 released at `fcf7240`. [Catalog PR #181764](https://github.com/NousResearch/hermes-agent/pull/181764) opened 2027-01-01, awaiting Hermes review. |
| Manual Telegram profile exception | done | [Testing boundaries](docs/guide.md#spoonmaster-testing-profile) allow one persistent owner test profile. Policy only. Provisioning, pairing and gateway changes are on hold pending the owner's go-ahead. |
| Destination guidance and review fixes | done | [SOP](docs/destination-sop.md) and [source checks](docs/community-checks.md). Inspected non-Reddit alternatives in 26 guides, 39 aliases and 19 Bali areas. A simulated denial retained only the independent result. Neon High review informed general prompts, Unicode and Tokyo lookup, Bali fallback, review dates and off-hours guidance. Private source keys preserved. Live provider access and ranking remain field checks. |
| My Places and local review priorities | done | Existing profile tool and local storage. Registration tests cover branch saves, tags, moving, cross-session city recall, pause, export, removal and deletion. Taste service tests cover cross-diner isolation. Live conversational recall and ranking remain Phase 4 checks. |
| Named restaurant questions | done | One brief answer from name or clues. For closures, seek a nearby chef connection first, then the closest local match. Model-free tests cover one result, a successor and no verified match. Live selection remains unverified. |
| Phase 3 personalization | done | Three optional questions, feedback invitation, occasion-aware recommendations, familiar flavors and editable drafts with memory off. [Implementation and limits](CURRENT-STATE.md#phases-3-and-4). |
| Phase 1 and 2 review corrections | done | Scoped search continuation, browser and native reads, branch numbers, city guidance and lookup, quiz resume and translated hours. See [verification](CURRENT-STATE.md#review-corrections). |
| Phase 4 research fallback and recommendation voice | done | Guidance forbids terminal/code research and search-engine browser scrapes, limits targeted browsing to 1-2 venue/menu pages and directs search-only backends to snippets and prompt presentation. Presentation commits to supported picks with brief specific unknowns. Two focused regressions added; 152 local tests run with two host-only skips; Ruff format/lint, standards and diff checks pass. Telegram behavior and latency still need owner retesting. |
| Phase 4 latency optimization | implemented | Active-turn native evidence needs no target declaration; cards attach after one short takeaway with duplicate/link repair; guidance starts with 1-2 parallel searches and limits browser fallback to one critical-fact call. Compact tastes preserve meaning and full internal revision checks. Synthetic Tokyo payload with 16 preferences: 9,994 → 7,636 bytes (24% smaller). Local verification: 161 tests, 159 pass and two host-only skips; Ruff format/lint, standards and diff checks pass. Isolated Hermes doctor/validate could not start because the local runtime has no committed dependency environment; temporary-root teardown passed. Live Telegram latency remains unverified. |
| Phase 4 readable cards and shorter research | implemented | Word-boundary ellipses; labeled Order/Price/Hours/Note/Check lines; 400-character food/price/hours fields; readable unknowns; Maps query location deduplication. Dining and presentation guidance cap research at 1-2 parallel rounds, roughly 2-4 calls, with immediate presentation once picks and dish evidence are strong. Nine focused regressions added and translated-hours expectation updated. Local verification: 170 tests, 168 pass and two host-only skips; Ruff format/lint, standards and diff checks pass. CURRENT-STATE remains 40 non-blank lines. Disposable Hermes doctor/validate pass (eight tools, six hooks); the extra host suite has two import errors because the test interpreter lacks ruamel.yaml. Profile deletion encountered sandbox process-inspection denial; final temporary-root removal and independent absence check pass. Live channel formatting and model adherence remain field checks. |
| Phase 4 final triaged fixes | implemented | Country flags and sparing card anchors, Maps repair, rejection-only candidates, bounded quote repair and compact schemas/guidance; V5 decision D-027 and T14 P1/P2 fixes. Verification and limits are recorded below. No commit, push, host update or new dependency. |

[D-025](DECISIONS.md#d-025-help-people-decide-where-to-go-2026-12-21) replaces
the earlier card brief and moves profile merging to a later release.

**One release, all original 23 Phase 2 cities** (D-026), plus the owner-requested
33-city expansion on 2026-12-31. This checkout now bundles 58 city/area guides,
including Bangkok and Bali. These are development steps within the same update.
Complete them before seeking catalog review.

| Stage | Work | Outcome |
|---|---|---|
| 1 | T11 recommendations | One useful reply. Keep the evidence behind it. Use only routes the current Hermes session allows. |
| 2 | T18/V4 city coverage | Original Phase 2: 21 additions and two refreshed guides. Add the 33-city regional expansion under T18a. Reuse the current source format. |
| 3 | I-23 and I-21 personalization | Find familiar flavors at new places. Turn volunteered feedback into editable reviews on request. Keep taste memory optional. |
| 4 | Performance and release checks | Test real requests with ChatGPT. Keep Tabelog for Japan. Review permitted access methods, T12, V1/V2 Telegram and T14 security at the end. |
| 5 | T17 Marketplace | After owner satisfaction, finalize the orange mascot, real example, quick start and listing. Publication needs separate approval. |

T10/V7 and richer companion features are deferred. Existing saved groups remain
optional. No separate walking mode,
menu image pipeline or custom map is planned. Reservations require future scope.
Reforecast historical estimates before building. Keep each change small and
reuse passing checks when their inputs are unchanged.

## Repository maintenance

| Date | Work | Status | Evidence |
|---|---|---|---|
| 2026-12-27 | Holiday Sprint Round 2 Track C: C5 and C1 | done | Merged onto local `main` by fast-forward to `23955ea`. Owner-approved cap of 200 places per identity, plus an owner/city index (`places_owner_city`). Retired the disconnected onboarding reminder while preserving stored `reminded` boolean compatibility. Tests cover cap boundaries, updates/moves/removals at cap, owner isolation, index creation on existing tables, and legacy onboarding rows. Ruff, 150-test local suite (two host-only skips), standards, isolated Hermes doctor/validate and 150 host tests, and Claude Opus adversarial review pass. Broader security review remains T14. |
| 2026-12-26 | Holiday Audit Pass 2 | done | PR #3 merged `c1a066d` into `main` at `fe7ae6a`. [Audit](docs/audits/2026-12-holiday-audit.md) covers cleanup, faster page parsing, read-only SQLite transactions and paused-profile privacy. |
| 2026-12-21 | Enroll the unit suite and preserve existing kit hooks | done | The project baseline recognizes the local quality gate chaining both original hooks. Direct kit setup remains supported. |
| 2026-12-19 | Consolidate work on `main` and reconcile catalog records | done | All 48 paired snapshots matched apart from standards evidence. Release `20d0b11` covers the outstanding disclosure and submission notes. Planning commits through `e9a8c8d` follow that release. AGENTS.md requires owner approval for branch exceptions. T11 was next on Dec 19 and is now complete. |
| 2026-12-21 | Reconcile product scope and roadmap | done | D-025, front-door principles, revised T11 and T18 city list. Planning only. The published runtime is unchanged. |

## Phase 0: Repository

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T0 | Repo, front door, spec, standards kit | Private repo exists; `check-standards.sh` passes | 1 | done | First commit |

## Phase 1: Data gate and scaffold (2026-11-08)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T1 | Progressive hours verification | Attempt hours verification for every displayed finalist (up to three); retain source and retrieval time; distinguish confirmed/unknown/conflicting evidence; recheck the selected venue when missing, conflicting or stale. If hours remain unavailable, explain and encourage calling with a sourced tappable phone number when available. | 2 | done | D-013; `spoon_verify_hours`, 42 tests on Python 3.11/3.13 and Hermes 3.14.9, Ruff/standards, doctor/validate pass; cleanup verified. [Live three-venue probe](docs/history/data-gate.md) retains prose hours as unknown and produces a sourced selected-venue call link. Core checkpoint `2ecf786`; T4/T5 enforce the sequence in cards; Telegram taps remain V2. |
| T2 | Plugin scaffold, Ruff, mock-ctx tests | `plugin.yaml` and `__init__.py` load; unit tests pass; Ruff clean | 2 | done | `spoon_candidates`, directory-entrypoint test, 20 unit tests and Ruff pass on Python 3.13/3.14. Real-host verification is recorded in T3. |
| T3 | Throwaway profile scripts (up, down) | Profile created, plugin loads, `doctor` and `validate` pass, teardown leaves nothing (listed) | 1 | done | `scripts/check-hermes.py`: named isolated profile created, plugin enabled; doctor --ci, validate --install-deps and 20 tests pass on runtime 2bd378ed1b8d / Python 3.14.9. Profile, copied files, scratch roots, upload and aliases independently confirmed absent. |

## Phase 2: Spine (2026-11-09)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T4 | Gates and reject ledger | Every gate returns pass/fail/unknown with reason; `/why` lists eliminations | 3 | done | Core `8146381`; four tools, `/why` and two cleanup hooks. 64 tests pass on Python 3.11/3.13 and real Hermes 3.14.9; doctor/validate, Ruff/standards and cleanup pass. Tests cover cross-chat/registration isolation, expiry, midnight/DST and complete paging; [replay](docs/history/data-gate.md) evaluates 20 and explicitly leaves 833 unevaluated. Source gaps remain unknown. |
| T5 | Card renderer and pick/runner-up/wildcard | All required fields or explicit unknowns; no padded slots | 2 | done | Core `9b24839`; D-014 provisional cards, enforced finalist/selected verification, empty slots and revision-checked private selection. 84 tests pass on Python 3.11/3.13 and real Hermes 3.14.9; six tools/two hooks, doctor/validate, Ruff/standards and independent cleanup pass. Prices, ETA, dishes and personal taste remain explicit unknowns. |
| T6 | Taste store, scopes, feedback, diff | Diff accurate; unrelated prefs unchanged; view/correct/delete work | 3 | done | Core `4ceae78`; opt-in per-person SQLite tastes, exact diffs, controls, automatic private-session reconnection and supported cuisine/venue ranking. 103 tests pass locally on Python 3.11/3.13 plus the host-only identity test: all 104 pass on Hermes 3.14.9. Eight tools/three hooks; doctor/validate, Ruff/standards and cleanup pass. Deletion clears cached taste explanations even after binding eviction or another-process deletion. |
| T7 | Optional onboarding with pairwise picks | First conversation offers onboarding or immediate search; skipping never blocks search; one brief reminder after the first venue choice offers later onboarding; 5 to 8 picks seed the profile; text fallback works | 2 | done | Core `5ce47ba`; six optional choices, atomic seeding, direct later-onboarding entry, button/text fallback and one-time selected-venue reminder wired to the host (reminder disconnected in `85c1471` and retired 2026-12-27 under C1). 123 local tests pass on Python 3.11/3.13 and all 124 on Hermes 3.14.9; doctor/validate, Ruff/standards and independent cleanup pass. Tests cover failed-save rollback, profile-isolated drafts and reconnection; live model/Telegram presentation remains unverified (V2). |
| T8 | Dining companions and household rules | Ages, diet, transport mode enforced as typed constraints; reusable family/coworker/friend profiles with explicit saving consent and confirmed party per outing; unrelated outings exclude companion context; unknown requirements remain provisional with warnings | 4 | done | Core `bc05b45`; D-015 expanded scope (2h reforecast to 4h). Private groups, reviewed save/use consent, selected members/rules, scoped ranking and hard-conflict gates; 151 local tests pass on Python 3.11/3.13 and all 152 on Hermes 3.14.9. Nine tools/three hooks, doctor/validate, Ruff/standards and independent cleanup pass. Actual-entrypoint and mutation checks cover isolation/deletion; live model/Telegram presentation remains unverified. |
| T9 | Tokyo ladder and locale scout | Japan ladder loads from data; scout proposes a ladder for an unknown city | 2 | done | Core `8d42640`; Japan/Thailand/Indonesia JSON ladders and two-query host scout under D-016, with direct confirmation, private city cache and unchanged access permissions. 167 local tests pass on Python 3.11/3.13 and all 168 on Hermes 3.14.9; ten tools/three hooks, doctor/validate, Ruff/standards and independent cleanup pass. Registered flow and installed search schema verified; live provider/model/Telegram orchestration remains unverified. |

## Approved expansion (2026-11-09)

Owner approved NYC/SF plus shared review influence before hands-on testing and GitHub publication.
Local-pilot exposure; estimate 6 hours total, reforecast before exceeding 12 hours.

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T9a | NYC/SF city ladders and U.S. basics | City aliases select distinct sources; other U.S. cities remain scouted; sourced U.S. phone links and both time zones work | 1 | done | City/phone/time-zone regressions plus existing locale/discovery checks pass. No new website access or account. |
| T9b | Shared attributed review influence | Branch-matched permitted evidence affects otherwise comparable picks across bundled and confirmed future-city ladders; taste/vetoes win; cards/ledger retain attribution and honest gaps; isolated host verification passes | 5 | done | D-017; 190 tests run locally (one host-only skip), all 190 pass on Hermes 3.14.9. Ruff/standards, doctor/validate and scanner pass; isolated root/profile/upload/alias cleanup independently verified. Changed-code/security/bounded-work review passed; mutation checks prove pick influence and publisher deduplication regressions detect removal. Live NYC discovery returned 111 venues (66 street addresses); Live SF discovery returned 116 venues (95 street addresses) after two upstream HTTP/availability failures and operator-guidance review. Live host-provider/model/Telegram quality remains T12. |

## Phase 3: Closer, hardening, submission (2026-11-10)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T10 | Merge profiles | Preserve hard constraints and consent | TBD | postponed | D-025 defers T10/V7 beyond this version. |
| T11 | Simplify the shortlist | Three strong distinct matches when available, reasons, relevant dish or drink highlights, approximate costs, hours and Google Maps venue links. No routine citations or companion questions. Match evidence to the branch. Respect session permissions and preserve privacy. | 3 | done | One shortlist with sources under `/why`. Session-scoped native hooks replace direct dispatch. Quiz pauses on new intent. Hermes 1.0.7 validated the plugin and passed 123 tests including synthetic search, denial and browser delivery. Field quality and latency remain unmeasured for this build. |
| T12 | Fresh install, failure cases, privacy controls | After all included features are complete, verify the current PRD and next-version scope on a clean throwaway profile: fresh install, feature flows, failure handling, privacy controls and required native checks; link final Telegram evidence from V1/V2 and record remaining limits | 8 | in progress | D-024: final acceptance follows new features, with affected regression checks throughout development. Historical evidence follows; it does not verify the next version. Reforecast for owner-approved D-018 repairs. Dining transaction, bounded web/map recovery, meal relevance, distinct brands, saved explanations, selectable onboarding, ride links and canonical delivery implemented. 219 tests run locally (one host-only skip). Live native six-choice onboarding completes and saves; same-session `/why` returns the real ledger even on source failure. Tokyo returns three distinct options. Follow-up fixes cover footprint bounds, cross-city crowd baseline, immediate duplicate-call reuse and safe geocoder limits. Code `49d02ed`: all 219 tests pass on Hermes 3.14.9; doctor/validate/scanner pass with 12 tools and 3 hooks. Bali outage recovery returns a Korean BBQ option with Maps/Grab/Gojek links. Both test profiles and roots are independently verified absent. Owner-reported repairs are complete for CLI retest; Telegram V2 and remaining release checks stay separate. |
| T12b | Discovery latency and repeat-request consistency | Live same-area search returns map candidates; a second cuisine seconds later still gets cards; no cooldown error paths; timeouts classified | 2 | done | D-019. Client/server deadlines 45/30 s from measured 33 to 38 s responses; 10-minute recentered area cache; waiting cooldowns and locks; map query beside the web pass; parallel finalist page reads; 504/socket timeouts report `source_timeout`. 230 local tests pass (one host-only skip), Ruff/standards/diff-check pass. Live Shibuya: first discovery 37.8 s with 853 venues (failed at 15 s before), second cuisine 0.0 s from cache. Hermes host rerun pending. |
| T13 | README disclosures and catalog entry draft | Disclose host delegation, storage and capabilities; match the catalog entry to the release commit | 1 | done | README disclosures and catalog entry prepared against the public release. The source-led runtime has no direct Overpass backend. |
| T14 | Security review at the public boundary | Review the completed release candidate for identity/data isolation, consent/export/deletion, source-text injection, host/browser permissions, sensitive-data leaks, input/URL handling, bounded calls and dependencies; assess other applicable public-exposure risks; record findings, fixes, affected retests and residual limits; resolve release-blocking findings before owner acceptance | Triaged scope | in progress | Approved P1 stale browser/presentation and P2 incomplete export fixes implemented and locally retested on 2026-12-31. See [scope, findings and residual limits](#t14-triaged-public-boundary-review-2026-12-31). Final host/channel acceptance remains open; isolated Hermes startup is blocked by its missing committed dependency environment. |
| T15 | Public visibility, license, catalog PR | Owner approval for each | 1 | done | Public MIT release. Hermes merged [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203) on 2026-11-12 with version 0.1.0 at `20d0b11`. |
| T16 | Demo video, X post, submission form | Owner records, posts and submits | 2 | done | Owner confirmed demo and form submission on 2026-11-11. |
| T13b | Catalog browser permission fix | No browser proxy; native guarded execution with request-bound post-tool evidence; regression/native checks; corrected disclosures and catalog pin | 2 | done | D-023; published `4ef303a`, catalog commit `77f897f`, [reviewer reply](https://github.com/NousResearch/hermes-agent/pull/153203#issuecomment-6812561666). 124 local tests (two host-only skips), all 124 native tests, doctor/validate/scanner, Ruff/standards/diff and catalog validation pass; synthetic native hook-to-citation/blocked-result checks and cleanup verified. See T15 for admission. |

T13b live verification (2026-11-11): the published runtime passed a one-page native
agent test against `https://www.ichiranusa.com/`: one real browser call (7.9s), exact
output captured as `e1`, quoted branch/ramen evidence accepted by `spoon_present`, and
a provisional ICHIRAN Brooklyn recommendation delivered with source/Maps links.
No search/extraction fallback or terminal call; unknown hours/prices/independent quality
remained explicit. With browser/terminal disabled, neither tool was exposed, the native
bridge refused browser execution, single/mixed-batch proxies were rejected, and collection
returned no evidence with all 12 operations remaining. Test profile and upload cleanup
verified. Runtime unchanged from `4ef303a`; image/other-backend testing remains separate.

## Verification rows

T12 owner retest correction (2026-11-10): raw `/spoon profile` output now has a human
summary while export/tool data remain unchanged. City-only origins are rejected;
Photon English-name selection fixes reproduced Japanese-name mapping failures, and
map waits are reduced. Code `e6a28a8`: 222 tests pass on isolated Hermes with doctor/validate; local suite
has one host-only skip. Installed in the retained owner test profile with identical
taste-database checksum; readable profile and immediate city clarification verified
in the native terminal. A subsequent replay exposed unmapped web-only discoveries;
bounded map-led recovery now targets the existing second web query without accepting
map-name-only evidence. Local suite: 224 tests with one host-only skip. Final meal
replay recovered one independently mapped and source-backed Shibuya tonkatsu option
despite the primary map-service error (22.6-second dining call); hours remained
unconfirmed and empty slots stayed explicit. Exact-name matches now survive model
omission/failure. Code `d33a18d`: all 225 tests pass on Hermes 3.14.9, doctor/validate
and scanner pass, isolated root cleanup verified. Installed in the retained test
profile; saved tastes unchanged. Local suite has one host-only skip.

| ID | Question | How | Status |
|---|---|---|---|
| V1 | Can a plugin send images in Telegram? | Final-stage check on the actual Telegram surface after new features; retain evidence of display or the supported fallback | planned |
| V2 | Do Telegram expandable quotes, `ask_choice` buttons and `tel:` links work? | Final-stage channel checks after new features; verify display, button actions and phone-link taps; retain text/visible-number fallbacks | planned |
| V3 | SemVer value for `requires_hermes` | [v2026.9.24 package metadata](https://github.com/NousResearch/hermes-agent/blob/v2026.9.24/pyproject.toml): 0.21.5; manifest declares >=0.21.5. Installed-runtime compatibility passed T3; a pristine minimum-version matrix was not run. | done |
| V4 | Permitted free sources beyond Google Places and HotPepper | T18 research: compare broader local/regional sources and APIs for credibility, freshness, coverage, free access, terms and attribution; those two providers are candidates, not the source boundary | done · [Access comparison](docs/source-ladders.md#access-and-attribution-comparison). Use existing permitted host tools. No new API, account or payment. |
| V5 | Tabelog access for Japan | D-027: owner approved optional discovery leads/links and user-pasted text only. No scraping or logged-in browser automation. Skip routine weather calls to protect latency. | done |
| V6 | Host web tool names for `dispatch_tool` | `web_search` with `query` and `limit` verified from the installed schema; public dispatcher/response contract inspected at 2bd378ed1b8d. Live provider call remains unverified. | done |
| V7 | Sharing between private installs | Revisit with T10 only if needed | postponed |


## Owner-approved experience replacement (D-020)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T12c | Source-led research and readable dining experience | Web-supported restaurants survive map failure; native host research tools; retained source comparison; meaningful progress and replacement requests; area locations; readable controls; relevant free-form tastes and host-transcribed input; independent live-city checks before owner handoff | 6 | done | 249 tests run locally with one host-only skip; all 249 pass on Hermes 3.14.9. Ruff/standards/diff checks, doctor/validate pass with 14 tools and four hooks. Live Tokyo/Canggu/SF/NYC/El Paso comparisons produce distinct alternatives without map admission. Native terminal verifies readable profile/enable, source-backed alternatives, restored Maps links, same-session /why and child/mild-food steering during research. Retained test profile adopted with exact code hashes and unchanged taste DB checksum; connection returns TEST_READY. Disposable profile/root cleanup independently verified. |

T12c verification detail (2026-11-10): Tokyo excludes a documented closed venue;
SF distinguishes Chubby Noodle's current address from older branch reviews; NYC
connects bright/tangy preferences to actual dishes and flags atmosphere tradeoffs.
El Paso retains four compared places, shows three distinct businesses and incorporates
a child/mild-food update received during research. `/why` preserves that update.
Observed final runs take roughly two to three minutes including model synthesis.
CLI delivery queued timed notices until the answer ended, so the timer worker was
removed; real model updates between research calls remain. The obsolete worker
test was replaced by a regression for repeated URLs in `/why`. A scoped final-output
hook restores omitted Maps links without holding streaming or changing other turns.

Changed-boundary review: session isolation, expiry/reset/replacement, profile changes,
bounded arguments/evidence/calls, source-text handling and host-tool allowlisting
checked. Existing consent and local taste ownership remain; no new credentials,
providers, dependencies, payments, public ingress or core patches. Quote matching
does not certify source meaning; live reviews cover that separate model responsibility.
This is local-pilot verification, not the broad public-boundary audit at T14.
Native audio ingestion and Telegram display still need their respective surfaces;
the owner does not need terminal audio setup. Browser delegation is implemented
but this isolated CLI exposed web search/extract, so browser execution is not claimed
as live-verified. The native launcher completed dependency bookkeeping on first use;
the verified Hermes source revision remained `2bd378ed1b8d`.

## Owner-approved source-led consolidation (D-021)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T12d | Research fan-out and one source-led path | Three-entry context-preserving batches; narrow cancellation; full citation indexing; confirmed companions and reusable source lists; eight tools/four hooks; obsolete pipeline removed; native checks and matched five-city comparison | 6 | done | Runtime through `28bf417`; 108 tests locally (one host-only skip), all 108 on Hermes; Ruff, standards, doctor/validate and diff checks pass. Native steering, cancellation and selected-companion replacement pass; measurements below. Publication/adoption verified separately at handoff. |

Five-city comparison: baseline `5d9d31c`, candidate `7e40d80`, corrected SF replay
`97d745c`, same Hermes `2bd378ed1b8d` and configured gpt-6.1-sol. Times include CLI
startup and final answer; one matched sample each, not a statistical guarantee.

| City/request | Seconds before → after | Research calls before → after | Distinct businesses compared before → after | Pick source spot-check |
|---|---|---|---|---|
| Shibuya tonkatsu | 218.8 → 154.2 | 11 → 4 | 5 → 6 | Nagi → Genkatsu: food review plus menu/hours; dated review pricing identified |
| Canggu family lunch | 89.3 → 149.2 | 5 → 3 | 5 → 5 | Milk & Madu Berawa: independent food/family coverage and official branch facts |
| SF Marina noodles | 114.0 → 104.7 | 8 → 3 | 5 → 3 | Chubby → Hinodeya: current branch facts; older/other-branch praise distinguished; Chubby retained at Silver Cloud |
| Greenwich Village vegetarian | 150.6 → 132.4 | 11 → 4 | 5 → 6 | Ananda: vegetarian/tangy dishes supported; older quiet-lunch review does not guarantee quiet dinner |
| El Paso tacos near Redd/Westwind | 184.6 → 134.8 | 8 → 4 | 5 → 5 | El Beso → Elemi West Side: independent food coverage plus current branch menu/location |

Median 150.6 → 134.8 seconds (10.5% lower); Canggu became slower. Research round
trips fell 43 → 18, while actual research operations rose 43 → 51. Every final run
showed three distinct picks. Spot-checks compared material claims with retained
host source excerpts, not calls to venues. The first SF candidate took 129.5 seconds
and wrongly excluded Chubby using an old closed address. General current-operation
instructions fixed that replay; restaurant judgment still requires live evaluation.

Native acceptance: three-search batches returned separate evidence IDs; partial/error
and context isolation also pass threaded tests. Mid-research “ok” preserved work;
city and peanut-allergy updates replaced the request and reached final text and /why.
Terminal redirection bypasses the input hook, so the existing dine tool now accepts
request-scoped cancellation; the live “stop please” replay cleared /why. A synthetic
saved child's subset reached research only after confirmation; replacement returned
no confirmed party. Full-response indexing covers the reproduced 131-URL case.

Changed-boundary review (`5d9d31c` → `28bf417`, 2026-11-10/11): checked owner/session
isolation, consent, expiry/deletion/replacement, stale concurrent results, bounded
calls/inputs, tool allowlisting, untrusted source handling and sanitized errors.
Found and fixed party-expiry reuse, URL cutoff, redirect cancellation and obsolete
companion instructions. No unresolved findings in this scope; no new dependencies,
public endpoints, credentials, payments or uploads. The broad public audit remains T14.
Browser ordering is thread-tested, not live-provider verified; voice ingestion and
Telegram rendering need those surfaces. The owner need not set up terminal audio.
Earlier checkpoint detail remains in the incremental commits. Native validation
profiles were deleted with independent absence checks; owner testing uses its retained
profile and does not change live agents.

## Owner-approved research quality and context efficiency (D-022)

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T12e | Source discovery, durable opt-in and lean evidence | Credible unfamiliar-city sources; broader alternatives; meaningful delay updates; relevant source guidance and nonduplicated previews; concise comparison; private opt-in city memory with advisory host-memory offer; focused checks and one long mixed-city replay | 4 | done | Runtime through `084d030`; 116 local tests (one host-only skip), native 115 plus final 13 locale tests, Ruff/standards/doctor/validate pass. Seven replay requests completed; eighth failed after compaction with provider HTTP 400. Owner accepted the recorded limitations and authorized publication/adoption; installation readiness is checked separately. |

One resumed CLI conversation completed seven requests: Tokyo sushi 154s (CLI-reported),
Tokyo tonkatsu 117.6s, Mexico City 120.9s, Canggu 169.0s, Rome 142.1s,
Paris 234.8s and El Paso tacos 162.3s (wall time including startup). Each retained
five comparisons, Paris six. Sources were saved after opt-in; the initial Tokyo
query-bearing URL rejection prompted the separately verified repair in `084d030`.
Replay runtime was `d91da3d`; no mid-replay plugin replacement or restaurant seeding.

The eighth request, El Paso Chinese, compacted context, independently discovered
China Town, then ended with provider HTTP 400 / Bad Request before presenting.
Its last four research responses were valid JSON without top-level plugin errors;
this does not prove the cause of the provider rejection. No successful final Chinese
comparison or PF Chang's coverage is claimed. The recorder's initial session-source
filter was corrected from local to oneshot without repeating the first request.

The first seven turns returned about 1.065M tool-response characters. Narrower source
guidance and deduplicated previews pass focused checks, but broader detailed research
still accumulates substantial context. The earlier owner chat is not a controlled
matched benchmark; these measurements do not establish a speedup. Closure, branch,
menu-price and hours uncertainty were explained during research. Host compaction and
provider latency remain unresolved. No automatic short-circuit was added to hide them.

Changed-boundary checks cover local consent, owner isolation, opt-out/deletion,
transaction rechecks, retained stale leads, source bounds and citation validation.
No new dependencies, endpoints, credentials or external memory writes. Native local
source opt-in worked; external memory destination/sharing remains advisory and needs
separate consent. T14's broad public audit and channel-specific tests remain separate.

Disposable validation/replay profiles, staging and upload were removed with independent
absence checks. The retained owner test profile was preserved and not upgraded.

Owner clarified acceptance: no repeated long replay or consistent-speed gate. The
recorded HTTP 400 remains unresolved, not an established plugin defect. Publish the
verified implementation and adopt it with bounded native installation/startup checks.

## Owner-requested next-session backlog: Marketplace presentation

This checkpoint records future work; it creates no assets or runtime changes and
does not publish to the catalog. D-024 places T17 last, after feature implementation,
final acceptance/channel/security checks and owner satisfaction. Owner visual review
and separate catalog-publication approval remain required.

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T17 | Polish product and Marketplace presentation | Owner reviews benefit-led copy and visual direction; one eye-catching 1200 x 600 (2:1) banner and one readable public-safe real-use screenshot; concise quick start; truthful release status, privacy and limitations; technical detail remains linked; catalog-update handoff records exact SHA, matching version/metadata and commit-pinned image URLs after rechecking current catalog requirements. Publication is a separately approved step. | TBD before execution | planned | D-024: final stage after implementation, final checks and owner satisfaction; [brief P-16](docs/idea-register.md#marketplace-presentation-brief-p-16). Presentation work is not implemented or published. |

## Next-version city and source expansion

| ID | Task | Acceptance | Est | Status | Evidence |
|---|---|---|---|---|---|
| T18 | City research and coverage | For every [target city](docs/source-ladders.md#city-roadmap), document specialized sources, URLs, roles, credibility, cuisine and neighborhood coverage, dates, access and attribution limits and gaps. Separate recommendations from practical facts. Add or refresh guidance and verify a fresh example with sources recorded internally. | 8 | done | 2026-12-21. Bundled 21 additions and refreshed NYC/SF. [Source guide](docs/source-ladders.md#city-roadmap) and [city checks](docs/city-checks.md) link 110 distinct pages. All 23 guide lookups and two-source replays passed. Hermes 1.0.7 passed doctor, validation, 125 tests and cleanup. Live ranking, translation quality and speed remain unmeasured. |
| T18a | Regional city expansion | Integrate all 33 verified cities and aliases from the regional research batches; preserve existing data/dates; update research tables and test local-only guide selection. | Owner request | done | 2026-12-31 initial batch: 54 guides, 95,384 bytes. All 29 initial cities and researched aliases select only their own sources/notes, including neighborhood lookup; keys, dates, domains, roles, original-data preservation and all 87 documentation rows checked. Ruff format/lint, 173-test local suite (171 pass, two host-only skips), standards and diff checks pass. Isolated Hermes doctor/validate could not start: runtime has no committed dependency environment; temporary-root teardown and independent absence check pass. Live ranking, translation and latency remain field checks. No commit or publication. Middle East continuation: Abu Dhabi, Riyadh, Doha and Amman researched and integrated, including Arabic aliases and SA:riyahd. Total 58 guides and 33 additions dated 2026-12-31; 102,679 bytes. Existing 54 guides, dates and aliases preserved. Four new rows in each research table; expanded alias and isolated source-priority checks. Ruff format/lint, 173-test local suite (171 pass, two host-only skips), standards and diff checks pass. CURRENT-STATE stays at 40 non-blank lines. Continuation isolated Hermes check could not start: the configured local launcher target lacks the required existing source/venv pair; the preflight failed before profile creation. |

### Regional expansion · 2026-12-31

All five supplied research batches are integrated. Munich and Berlin were already
bundled and remain unchanged. Four accented display names use keys generated
by `place()`; unaccented spellings remain aliases. Existing countries, areas,
baseline, global dates, 25 guides and prior aliases are preserved.

| Region | Integrated cities | Status |
|---|---|---|
| United States | Seattle | integrated |
| Canada | Vancouver, Toronto, Montréal | integrated |
| South America | Rio de Janeiro, São Paulo, Medellín, Bogotá, Cartagena, Santiago | integrated |
| Europe | Copenhagen, Oslo, Milan, Geneva, Dublin, Barcelona, Madrid | integrated |
| Hong Kong and mainland China | Hong Kong, Shanghai, Beijing, Shenzhen, Guangzhou, Chongqing | integrated |
| Middle East | Tel Aviv, Dubai, Abu Dhabi, Riyadh, Doha, Amman | integrated |
| South and Southeast Asia and Korea | Kuala Lumpur, Ho Chi Minh City, Delhi, Busan | integrated |


## T14 triaged public-boundary review (2026-12-31)

Scope: approved Phase 4 fixes against local `main` baseline `35c94d4`, through the
public `register()` tools/commands and passive hooks. Inspected request/task/turn
binding, owner-derived private reads, export/pause/deletion, retained URL/quote
validation, card hygiene, source instructions and catalog registration. Checked the
applicable access, input and data sections of the canonical security checklist.
This is a scoped code/regression review, not final release or live-agent acceptance.
No remote host, credential store, provider account or paid scanner was accessed.

- **P1, stale cross-turn/cross-task work:** a queued browser callback could retain
  evidence after the conversation moved, and presentation lacked task/current-turn
  validation before stamping output for the newer turn. Both native hooks now
  require the active request/current turn when tracked, preserving untracked browser
  compatibility. Presentation requires the same task and rejects any supplied
  mismatched turn or moved tracked turn with `request_changed_or_expired`; pending
  output is bound to the request turn. Explicit same-task resume remains available.
- **P2, incomplete portability:** `/spoon export` previously omitted saved companions,
  city lists and locale memory choice. It now includes these alongside tastes and
  places, including paused data, using the direct command's verified owner and
  existing validated stores. City-list reads and memory mode share a read-only
  transaction. No schema migration, new write path or cross-owner enumeration.
- **Retests:** `test_tracked_browser_calls_reject_cross_turn_and_cross_task_capture`,
  `test_stale_present_rejects_other_task_or_turn_without_pending_output` and
  `test_export_includes_all_saved_data_for_only_the_command_owner_even_when_paused`
  cover late callbacks, explicit resume, wrong tasks/turns, absent optional turn IDs,
  two owners, sensitive saved companions, pause, empty storage and targeted deletion.
  All three fail against the baseline code in a disposable copy for the expected
  missing guards/fields and pass with the fixes. Recheck these invariants whenever
  host context binding or private store/export routing changes.
- **Grounding/catalog:** URL + verbatim quote is the default; rejected candidates may
  omit `why` but still need evidence and a nonempty rejection. Quote repair returns
  only that matched URL's retained text, capped at 600 characters, after party checks.
  `/why`, branch conflict checks, source-language quotes and public host surfaces
  remain intact. Runtime dependencies remain empty. No core patching, tool dispatch,
  self-update, login automation, new provider or permission expansion.
- **Size:** compact UTF-8 JSON for START/RESEARCH/PRESENT shrank 5,260 → 4,134 bytes;
  DINING_GUIDANCE shrank 3,518 → 3,514 bytes. Combined: 8,778 → 7,648 bytes, 1,130
  bytes / 12.9% smaller. Serialization uses `ensure_ascii=False` and separators
  `(',', ':')`; figures exclude unchanged schemas, venue guidance and dynamic data.
- **Local verification:** 181 tests run, 179 pass and two host-only skips; Ruff
  format/check, repository standards and `git diff --check` pass. CURRENT-STATE
  stays below 40 non-blank lines. All evidence applies to this uncommitted checkout.
- **Hermes limitation:** `scripts/check-hermes.py` failed at runtime startup with
  "no dependency environment is committed for this install" before doctor/validate
  or host tests could execute. Temporary-root removal passed and absence was
  independently checked. No host repair, installation or persistent test-profile
  operation was attempted. T14 remains in progress for these host/channel limits.
- **Residual limits:** the 12-operation retention cap does not bound host execution
  time or spending; the 1-2 research-round cap is model guidance. Source text remains
  untrusted, and prompts/quotation checks do not establish adversarial prompt-injection
  immunity, source truth, semantic branch fit or allergy safety. Host permissions,
  execution budgets, transcription, Telegram display, live latency/ranking and
  external host-memory writes were not verified here. Host transcripts/backups and
  SQLite's unencrypted local storage retain the README's stated limits.
