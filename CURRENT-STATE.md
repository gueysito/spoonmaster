# Current state

## Main as of 2027-01-01

- Version 0.2.0: owner signed off Phase 4 after live Telegram tests, including three picks by default.
- Marketplace 0.1.0 stays live until Hermes merges the 0.2.0 catalog update. [TRACKER](TRACKER.md) owns task evidence.

## Phases 3 and 4

- Three optional taste questions, familiar-flavor comparisons and review drafts remain available without mandatory onboarding.
- My Places and saved companions retain their consent, pause and private-identity controls.
- [Destination SOP](docs/destination-sop.md): 58 city/area guides plus Japan, Thailand and Indonesia; 33 additions reviewed 2026-12-31.
- Cards now use country flags and sparing labeled anchors; automatic attachment repairs missing Maps links without duplicating cards.
- Rejection-only candidates can omit `why`; matched-URL quote errors expose at most 600 retained characters for repair. Verbatim grounding and `/why` remain.
- Compact START/RESEARCH/PRESENT plus dining guidance: 8,778 → 7,648 bytes, 12.9% smaller. No new dependencies.
- V5 is done: [D-027](DECISIONS.md#d-027-optional-tabelog-leads-and-bounded-research-latency-2026-12-31) keeps optional Tabelog leads/links and user-pasted text only, with no scraping/logged-in automation or routine weather calls.
- T14 P1/P2 fixes reject stale browser/presentation work and export tastes, places, companions, city sources and locale memory for the verified owner, including paused data.

## Review corrections

- Prior Phase 1/2 corrections and original city evidence remain in [TRACKER](TRACKER.md) and [city checks](docs/city-checks.md).
- Focused stale-work/export regressions fail against the baseline and pass after fixes.

## Verification and next work

- Owner live-tested on Telegram; voice ingestion, latency targets and external host-memory writes remain unmeasured.
- Host execution budgets and prompt-injection immunity are not guaranteed.
