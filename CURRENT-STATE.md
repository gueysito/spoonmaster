# Current state

## Main as of 2026-12-31

- [Holiday Audit](docs/audits/2026-12-holiday-audit.md) Pass 2 (`c1a066d`) merged via PR #3 at `fe7ae6a` (`origin/main`).
- Local `main` is one commit ahead at `23955ea`. Round 2 capped My Places at 200 per owner, indexed cities and retired the onboarding reminder. C4 and C6–C10 remain deferred.

## Phases 3 and 4

- Three optional questions cover favorites, dislikes and the space or occasion.
  Hermes compares flavors and drafts reviews on request with memory off.
- My Places adds Favorites and Want to Try with city and tag recall under existing
  private memory controls. Live conversational selection needs field checks.
- [Destination SOP](docs/destination-sop.md) covers 58 city/area guides and Japan, Thailand and Indonesia; 33 additions reviewed 2026-12-31. Reddit is optional. Live ranking and label privacy need field checks.

## Review corrections

- Gemini Neon High reviewed all eight [Phase 1 and 2 fixes](TRACKER.md#next-version-sequence).
- A group confirmation resumed the declared query and ignored an unrelated search.

## Phase 2 verification

- Original 2026-12-21 Phase 2 [23 city guides](docs/source-ladders.md#city-roadmap) include 21 additions and two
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
- Compaction persisted. End-to-end speedup remains unproven. See [TRACKER](TRACKER.md#owner-approved-research-quality-and-context-efficiency-d-022).

## Remaining [release stages](TRACKER.md#next-version-sequence)

- **Phase 4 is in progress.** Local field-trial changes add labeled cards, clean truncation, deduplicated Maps locations and 1-2 round research guidance. Live ChatGPT, single-venue, Tabelog (V5) and Telegram (V1/V2) checks remain.
- Finish clean install, failure and privacy checks (T12), then security review (T14). Resolve blockers before owner acceptance.
- **Stage 5 (T17)** follows acceptance. Finalize the orange mascot banner, real-use screenshot, quick start and listing.
- At release cut, match version and metadata to the release commit, pin images and obtain separate owner approval for the catalog update.

Hermes merged [catalog PR #153203](https://github.com/NousResearch/hermes-agent/pull/153203)
on 2026-11-12. The [Marketplace listing](https://hermesagent.com/marketplace/spoonmaster)
pins version 0.1.0 at `20d0b11`. Changes on `main` reach the listing only after a
catalog update. The owner confirmed the demo and form submission.

## Boundaries

Model judgment interprets sources and ranks; code retains evidence and enforces
consent, bounded work and conversation isolation. Reusable city source lists remain.
No live-agent upgrade is included. Voice ingestion, Telegram display and external host-memory writes are not live-verified.
