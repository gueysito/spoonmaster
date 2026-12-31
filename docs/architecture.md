# Source-led architecture

This describes the Phase 4 checkout. The Marketplace still pins 0.1.0.
See the [roadmap](../TRACKER.md#next-version-sequence) for release scope.

## Hermes compatibility review (2026-12-21)

Source review against Hermes 1.0.8. Live compatibility still needs verification.

- [Tool Search](https://hermesagent.com/docs/user-guide/features/tool-search) helps
  the agent find tools available in its session. [Web search and extraction](https://hermesagent.com/docs/user-guide/features/web-search)
  select providers such as Exa, Parallel or Keenable. Rely on what Hermes exposes
  at request time. Avoid installation-time provider lists and background scans.
- [Direct dispatch](https://github.com/NousResearch/hermes-agent/blob/v1.0.8/hermes_cli/plugins_context.py)
  still calls the registry. [Upstream change #138933](https://github.com/NousResearch/hermes-agent/pull/138933)
  remains open at review. Prefer native calls subject to session policy. Reuse
  only successful results tied to the active request. Do not observe unrelated
  searches or retry a denied action through another route.
- [Host transcription](https://hermesagent.com/docs/user-guide/features/tts) supplies
  ordinary text. Keep that path. [Google Maps place links](https://developers.google.com/maps/documentation/urls/get-started)
  can use an existing place ID or a name and address. No extra mapping service
  or paid lookup is needed.

## Runtime path

User request → `spoon_dine` → native Hermes searches and reads → `spoon_present` → one reply.
The input hook tracks turn identity, cancellation and optional onboarding. A new request
takes priority over personalization. Detailed dining guidance loads at request time. Companion labels and
source planning stay out of unrelated turns.

The model chooses queries, interprets evidence and ranks restaurants. Code owns
conversation scope, evidence retention, consent, bounded calls and presentation.
A city or neighborhood is enough. Current UTC is supplied unless the user specifies
a different time. The model converts to the destination's local time.

For a single restaurant, `spoon_dine(venue=...)` accepts clues without a meal
or location. Hermes resolves the branch, checks status and ranks a local
successor or similar venue using the existing research budget. The subject
comes first in `spoon_present`. A permanent or temporary closure, including a
night off, allows one verified nearby `published_open` alternative when available.
Permanent closures hide stale details. Temporary ones keep the map and
reopening details. Alternatives need a published opening and address.
Hermes checks proximity and local relevance. A business that
simply relocated gets a single current entry. Evidence stays available in `/why`.

## Personalization and reviews

Hermes extracts short taste labels from up to three replies. The existing
private profile stores explicit likes, dislikes and optional occasion context.
Drafts expire in memory. Completion writes the preferences together and
invites feedback. Skipping everything leaves the profile unchanged. Current
intent takes priority over saved preferences. Hermes compares flavors,
preparation and setting against evidence for the actual branch.

For a requested review, `spoon_feedback` with only `action=draft_review`
returns writing guidance before any profile access. Hermes uses the diner's
account in the conversation. No posting integration or separate review store
is involved. Language interpretation, including excluding sensitive details
from taste labels, depends on the host model.

## Public host surfaces

Eight tools: `spoon_dine`, `spoon_research`, `spoon_present`, `spoon_ledger`,
`spoon_onboard`, `spoon_profile`, `spoon_feedback`, `spoon_companions`.
Commands: `/spoon` and `/why`. Six hooks: `pre_llm_call`, `on_session_reset`,
`on_session_finalize`, `transform_llm_output`, `pre_tool_call`, `post_tool_call`.
Hermes owns permission checks, approvals, tool selection, parallelism and timeouts.
No direct registry dispatch, provider discovery at installation or background scans.

## Research and evidence

- `spoon_dine` accepts optional query/URL planning hints. Native searches and public
  page reads in the active request turn are captured without target pre-declaration.
  `spoon_research` returns a source index and accepts optional planning hints. Calling it
  with the request ID or confirming a saved group resumes that request on the
  current turn. After presentation the index stays readable, with no remaining
  calls. Start a fresh request for new research or changed intent. Hermes runs the tools.
- Passive hooks bind `web_search`, `research_search`, `web_extract` and `research_read`
  to the active session, owner, task, turn, tool call, public targets and confirmed
  company. Native `browser_exec` uses the request's unique `browser_session`.
  Only successful matching JSON results are retained. Browser capture uses only
  successful zero-exit text output, with one public page per call. Print
  `Page URL: <public URL>` on its own first line so outbound links in the body
  do not obscure the source. For native research reads, pair `doc.canonical_url`
  with `content.text`. If absent, use the document URL or the sole requested URL.
  No code, images or diagnostics are copied. Never print private account content.
- Each registration keeps at most 100 requests for up to 30 minutes and admits 12
  matching calls per request, including failures. Results above one million characters
  are ignored. Each operation retains at most 16 sources and 16,000 excerpt characters
  in total, with up to 2,400 per search result. No page bodies are repeated in the index.
  Model guidance limits research to 1-2 parallel search/extract rounds total, roughly
  2-4 tool calls, followed by immediate presentation with brief remaining minor gaps.
  The retention ceiling does not enforce the model's research-round limit.
- Present defaults to a public URL and short verbatim quote; evidence IDs/source indexes
  remain available when already known. `spoon_research` is for explicit cross-turn resume
  or missing IDs. Quote mismatches return up to 600 characters of that matched URL's
  retained text for repair, never unrelated sources. Only trailing path slashes are
  ignored in URL matching; query and fragment values
  stay exact. The normalized verbatim quote must occur in that URL's excerpt. Check venue and address
  fields for conflicts when present. The model judges branch identity from page text,
  independence, timing, relevance and ranking. A matched quote alone cannot prove fit.
- Replacement, cancellation, reset and expiry invalidate stale work. The host may queue
  steering. Explicit cancellation phrases clear the request. The model also calls
  `spoon_dine` with action `cancel` and the current request ID on redirects.
  Stale IDs cannot cancel a newer request.

## Private memory and companions

`TasteService` derives identity from verified private host context. SQLite lives under
`ctx.state.data_dir`, never the install directory. Explicit opt-in controls taste learning;
revision checks prevent stale writes. Owner-scope invalidation clears request memory even
after binding eviction, and current identity/profile checks prevent stale private output.
`spoon_dine` returns only enabled taste preferences (item, kind, polarity, scope and context).
The full profile remains internal for change checks; paused tastes return null.

My Places shares the profile database, identity, revision and pause controls.
Direct `/spoon export` includes saved tastes, places, companions, city source lists
and locale memory status for the command's verified owner, including paused data.
Hermes interprets explicit requests and supplies public branch fields and tags
through `spoon_profile`. Move a bookmark by its owner-scoped ID. Saving or moving
keeps the current comparison. Removal still invalidates it. During discovery,
at most five same-city leads enter context, preferring meal and area tags.
These are untrusted leads and cannot establish facts.
No background reminders, external storage or additional search calls are required.

`CompanionService` shares the research lock for request/party changes. Recall validates
`request_id` and stages only a preview. Direct human confirmation attaches the selected
members and applicable rules to that request through the service's active-party record.
Research and presentation read a defensive snapshot, including each member's dietary
needs, with revision checks against SQLite. Replacement/expiry/reset ends the attachment;
deletion or another-process changes invalidate it. Dietary storage requires separate
sensitive-data consent. Public query arguments never receive companion fields from code.
The model is instructed to keep private health details out of public searches.

## Source lists and delivery

Bundled source priorities cover Japan, Thailand and Indonesia, plus
[58 city/area guides](source-ladders.md#city-roadmap), including Bangkok and Bali.
The original 23-city Phase 2 batch is dated 2026-12-21; 33 additions carry
per-city review dates of 2026-12-31. Country-scoped aliases match public
guides and My Places. Region membership shares only public guidance. Private
source-list keys remain intact. Follow the [destination SOP](destination-sop.md). Each request
returns the relevant sources only. Hermes searches local-language terms and keeps
quotes in the original language for matching. The model writes the answer in the
user's language, including any labels or caveats. No translation service is added.

Optional
`spoon_profile` actions `sources_get` and `sources_propose` support reviewing/replacing
private city lists. Direct `/spoon locale confirm` commits a preview. Confirmed lists
guide `spoon_dine` when established city/country are supplied; expired/unavailable lists
never block a meal. `/spoon locale show` and `forget` are readable controls.
Only relevant source guidance is returned. A private direct city-memory opt-in is stored
in the same SQLite database, scoped by verified owner. Automatic list replacement checks
the opt-in within its transaction and keeps revision checks. Opt-out stops updates;
whole-profile deletion removes the setting. Stale lists remain refreshable leads. Host
memory detection uses public has_plugin and is advisory only; the model must establish
exposed tool support, destination and separate user approval before any host-memory write.

One reply contains up to three distinct businesses, with a reason, highlights, cost,
hours, material caveats and a Maps venue link. A matching source place ID improves
the link when available; fallback queries append only missing location segments.
Cards use portable labeled lines and word-boundary truncation, allowing 400 characters
for food, price and hours. Missing discovery prices/hours read Unconfirmed; venue
inquiries show only supplied fields. Numeric hours with unknown status gain an
unconfirmed note, and unresolved constraints receive a plain-English venue check.
Known closures and conflicts are excluded. A same-turn
output hook attaches the formatted cards after a short takeaway, once per matching
session, turn, party and profile. Existing card headings or Maps links prevent duplicate
cards; omitted Maps links are restored. The actual comparison and source links
remain available through `/why`. Host-transcribed voice follows the same text path.

## Verification

Unit tests exercise overlapping native callbacks, SQLite consent/revisions, identity swaps, stale
work, registration isolation and directory loading without storage/network side effects.
The disposable host script runs doctor/validate plus the same suite. Native provider,
steering and measured city comparisons are recorded in TRACKER; installation checks
alone do not prove recommendation quality. T14 remains the separate public-boundary audit.
