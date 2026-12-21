# Current state

Phases 1 and 2 are implemented on `main`. Spoonmaster gives up to three
distinct picks with reasons, highlights, cost, hours and Google Maps links.
`/why` retains the comparison and sources. Hermes runs the research.

## Phase 2 verification

- [23 city guides](docs/source-ladders.md#city-roadmap) include 21 additions and two
  refreshes. The guides use local-language evidence and keep native venue names.
- [City checks](docs/city-checks.md) cover 110 distinct public pages across both
  research tables and 46 excerpts replayed in 23 cases. All selected the intended
  guide and retained the source links. The largest guide response was 1,233 bytes.
- Hermes 1.0.7 on Python 3.14.9 passed doctor, validation and 125 tests in a
  disposable profile. Profile and temporary files were removed.
- Live model ranking, translation quality and latency still need field verification.

## Existing runtime verification (not next-version acceptance)

- 124 local tests, two host-only skips; Ruff, standards and diff checks pass.
- All 124 native tests, doctor/validate and scanner pass; eight tools and six hooks.
- Live native browser → captured evidence → cited recommendation passes on a public venue page.
- Disabled-browser native bridge/proxy/collection checks pass; isolated cleanup verified.
- Image results, other browser backends and minimum-version behavior remain unverified.
- Final source-URL repair: all 13 locale tests pass on Hermes.
- Seven replay requests completed with five or six retained comparisons each.
- Chinese discovery found China Town, but no final comparison was delivered.
- End-to-end latency improvement is not established; compaction still occurred.
- Measurements and limits: [TRACKER](TRACKER.md#owner-approved-research-quality-and-context-efficiency-d-022).

## Next action

Phase 3 is next. I-23 helps find familiar flavors at new places. I-21 drafts
editable reviews on request. Follow the [roadmap](TRACKER.md#next-version-sequence)
for optional Tabelog research and final checks. D-026 requires the full update
and owner approval before Marketplace submission.
Companion expansion and profile merging are deferred.

Hermes merged [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203)
on 2026-11-12. The [Marketplace listing](https://hermesagent.com/marketplace/spoonmaster)
pins version 0.1.0 at `20d0b11`. Changes on `main` reach the listing only after a
catalog update. The owner confirmed the demo and form submission.

## Boundaries

Model judgment interprets sources and ranks; code retains evidence and enforces
consent, bounded work and conversation isolation. Reusable city source lists remain.
T14 is approved for the final review stage, not yet performed. No live-agent upgrade is included.
Voice ingestion, Telegram display and external host-memory writes are not live-verified.
