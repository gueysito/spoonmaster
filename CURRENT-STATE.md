# Current state

The next-version plan is recorded; feature implementation has not started. Order cards
are the next build task, followed by broader sources and several additional cities.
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

Start T11 order cards, then T18 city/source expansion. Select the additional cities
with the owner before implementing coverage; city names, count and T18 estimate remain open.
Follow the [next-version sequence](TRACKER.md#next-version-sequence-d-024-2026-12-09):
core features → late profile merging/Tabelog research → final acceptance, Telegram and
security checks → owner satisfaction → product/Marketplace presentation.
Tabelog inclusion is conditional; a Telegram app connection is for a later version.
Update the owning tracker rows with implementation and verification evidence as work proceeds.

Hermes merged [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203)
on 2026-11-12. The [Marketplace listing](https://hermesagent.com/marketplace/spoonmaster)
pins version 0.1.0 at `20d0b11`. Changes on `main` reach the listing only after a
catalog update. The owner confirmed the demo and form submission.

## Boundaries

Model judgment interprets sources and ranks; code retains evidence and enforces
consent, bounded work and conversation isolation. Reusable city source lists remain.
T14 is approved for the final review stage, not yet performed. No live-agent upgrade is included.
Voice ingestion, Telegram display and external host-memory writes are not live-verified.
