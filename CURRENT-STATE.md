# Current state

The catalog-review browser fix is published and re-pinned for maintainer review. Native execution
stays in Hermes's approval pipeline; Spoonmaster passively retains matching evidence.
The repository is public under MIT. Long-chat limitations remain documented.

## Current verification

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

## Optional hours sources

HotPepper Gourmet and Google Places finalist checks register only when their keys are
set. With neither key set, registration and the meal path stay as before. They are not
in the published catalog pin until the owner merges that change. See D-024.
Local suite for this change: 133 tests, two host-only skips. Ruff passes here.
Hermes doctor/validate was not re-run in this environment.

## Next action

Await maintainer re-review of [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203),
with the verified browser fix. The owner confirmed demo/form submission. The recorded provider
rejection is not a release gate.

## Boundaries

Model judgment interprets sources and ranks; code retains evidence and enforces
consent, bounded work and conversation isolation. Reusable city source lists remain.
T14 remains separate. No live-agent or retained owner-profile upgrade is included.
Voice ingestion, Telegram display and external host-memory writes are not live-verified.
