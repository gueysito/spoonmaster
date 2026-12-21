# Current state

## Phase 3

- Three optional questions cover favorites, dislikes and the space or occasion.
  Taste labels save together. Only explicit feedback can inform future preferences.
- Hermes compares dishes and drinks and drafts reviews on request with memory off.
- Gemini Neon High verified both corrections. A stale draft can restart and the last
  answer for the same preference wins within a draft.
- Hermes doctor, validation, 127 model-free tests and isolated cleanup passed.
- Live conversation, privacy of model-extracted labels and ranking need field checks.

## Review corrections

- Gemini Neon High reviewed all eight [Phase 1 and 2 fixes](TRACKER.md#next-version-sequence).
- A group confirmation resumed the declared query and ignored an unrelated search.

## Phase 2 verification

- [23 city guides](docs/source-ladders.md#city-roadmap) include 21 additions and two
  refreshes. The guides use local-language evidence and keep native venue names.
- [City checks](docs/city-checks.md) cover 110 distinct public pages across both
  research tables and 46 excerpts replayed in 23 cases. All selected the intended
  guide and retained the source links in the original Phase 2 replay.
- Live model ranking, translation quality and latency still need field verification.

## Existing runtime verification (not next-version acceptance)

- Live native browser → captured evidence → cited recommendation passes on a public venue page.
- Disabled-browser native bridge/proxy/collection checks pass; isolated cleanup verified.
- Image results, other browser backends and minimum-version behavior remain unverified.
- Seven replay requests completed with five or six retained comparisons each.
- Chinese discovery found China Town, but no final comparison was delivered.
- End-to-end latency improvement is not established; compaction still occurred.
- Measurements and limits: [TRACKER](TRACKER.md#owner-approved-research-quality-and-context-efficiency-d-022).

## Next action

Phase 4 continues with ChatGPT trials, including single-venue inquiries.
Tabelog access, Telegram and security checks follow. The [roadmap](TRACKER.md#next-version-sequence)
requires the full update and owner approval before Marketplace submission.

Hermes merged [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203)
on 2026-11-12. The [Marketplace listing](https://hermesagent.com/marketplace/spoonmaster)
pins version 0.1.0 at `20d0b11`. Changes on `main` reach the listing only after a
catalog update. The owner confirmed the demo and form submission.

## Boundaries

Model judgment interprets sources and ranks; code retains evidence and enforces
consent, bounded work and conversation isolation. Reusable city source lists remain.
T14 is approved for the final review stage, not yet performed. No live-agent upgrade is included.
Voice ingestion, Telegram display and external host-memory writes are not live-verified.
