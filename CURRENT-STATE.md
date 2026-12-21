# Current state

The next build task is a simpler shortlist for food, drinks or atmosphere (D-025).
The [source guide](docs/source-ladders.md#city-roadmap) documents all 23 cities.
The next release requires all of them (D-026). Runtime coverage has not changed.
The existing public MIT runtime retains its native-browser permission boundary.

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

Start T11 with one reply, three strong choices when available and a Google Maps
venue link for each. Follow the [roadmap](TRACKER.md#next-version-sequence) for
T18 city integration, taste discovery and review drafts, conditional Tabelog
research, final checks and Marketplace work.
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
