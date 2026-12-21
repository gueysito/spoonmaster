# Current state

Phase 1 (T11) is implemented on `main`. The checkout gives one shortlist with
up to three places, fit, highlights, estimated cost, hours and Google Maps links.
`/why` retains the comparison and sources. Native Hermes tools perform research.
Unrelated chats receive no dining guidance. A new request pauses the optional quiz.

## Phase 1 verification

- Hermes 1.0.7 on Python 3.14.9 passed validation and 123 tests with synthetic tool results.
- The three dining tool descriptions total 1,250 bytes, down from 3,676 at `6217bcb`.
- Live model quality, provider behavior and end-to-end speed need field verification.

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

Phase 2 (T18/V4) is next. The [source guide](docs/source-ladders.md#city-roadmap)
documents all 23 cities. Integrate 21 additions, refresh two guides and verify each.
Follow the [roadmap](TRACKER.md#next-version-sequence) for personalization, review
drafts, conditional Tabelog research, final checks and Marketplace work. D-026
requires one complete update before seeking catalog review.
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
