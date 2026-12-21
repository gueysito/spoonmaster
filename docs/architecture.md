# Source-led architecture

This describes the published 0.1.0 runtime. [Historical design](history/architecture-map-first.md)
records the retired implementation. See [T11](../TRACKER.md#next-version-sequence)
for the planned changes.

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

T11 can reuse the current flow. Move detailed guidance from `before_turn` to
`spoon_dine` so unrelated turns stay quiet. Keep identity and consent handling.
Let new requests interrupt the optional quiz. Use existing source pairs to
avoid mixing branches. Keep detailed links in `/why` and leave the venue link
in the shortlist. See the current behavior below.

## Runtime path

User request → `spoon_dine` → batched `spoon_research` → `spoon_present` → normal reply.
The model chooses queries, interprets evidence and ranks restaurants. Code owns
conversation scope, evidence retention, consent, bounded calls and presentation.
A city or neighborhood is enough. Current UTC is supplied unless the user specifies
a different time. The model converts to the destination's local time.

## Public host surfaces

Eight tools: `spoon_dine`, `spoon_research`, `spoon_present`, `spoon_ledger`,
`spoon_onboard`, `spoon_profile`, `spoon_feedback`, `spoon_companions`.
Commands: `/spoon` and `/why`. Six hooks: `pre_llm_call`, `on_session_reset`,
`on_session_finalize`, `transform_llm_output`, `pre_tool_call`, `post_tool_call`.
No core patches or private dispatch APIs. `ctx.dispatch_tool` directly invokes only
the four allowlisted read-only research/search/extract tools. It does not enforce
session toolset selection or invoke pre-tool guards. Execution tools are excluded.
No provider is installed. Provider allowance and source access remain host-owned.

## Research and concurrency

A request retains a random ID, owner scope, current tastes, user-stated meal/location,
evidence and the actual comparison. It expires after 30 minutes; at most 100 requests
remain per registration. Replacement drops the previous request. Terminal redirects can
bypass the input hook, so the model also uses spoon_dine action=cancel with the active
request_id before acknowledging cancellation. Stale IDs cannot cancel newer requests.
Explicit cancel phrases
clear it; other intent is interpreted by the model through a replacement `spoon_dine`.
The input hook does not classify cities, allergies or arbitrary free text.

A research call accepts either one tool/JSON argument pair or a batch of up to three.
All entries are validated before dispatch. Under a short reentrant lock, each admitted
entry reserves a unique evidence ID and one of 12 available operations. Entries beyond
the remaining allowance get a budget result. Network work happens outside that lock.
Independent operations run in a thread pool. Every worker gets its own copied contextvars
and the forwarded host context; PluginContext owns registry scope.

Native browser calls go through Hermes's ordinary tool pipeline. A passive pre-tool
observer binds the host call ID/turn/task and current confirmed party to the active
request, only for its unique named browser session. It reserves one of the same 12
operations and returns no directive. The post-tool observer accepts only the matching
`ok` JSON result with `success: true`, zero exit code and text `output`. Failed, blocked,
unmatched, duplicate, expired or replaced calls retain nothing. Changed identity or
company invalidates capture; changed company also rejects browser evidence at presentation.
Request reset/deletion removes bindings and evidence together. Callback work is bounded
to 12 bindings per request, a 1M-character input envelope and the usual 16k retained text.

The observer reads only returned text, never code arguments, stderr, paths or images.
Printed public URLs support citations; they do not establish that every printed word
is public or true. `spoon_research` with `collect_browser: true` returns new browser
evidence once without dispatching anything; presentation retains the usual quote/URL
checks. Native browsing/serialization and approval stay host-owned. Missing hook fields
or unsupported results fail closed; search/extraction remains the fallback.

Exceptions and structured host errors produce per-entry failures, with no retained
citation evidence or private provider exception text. Successful siblings survive.
After workers finish, the lock protects the current-request and companion checks before
storage. Replacement, cancellation or changed company discards the stale batch.
Host timeouts remain host-owned; elapsed time is guidance, not a 75-second cutoff.

Each successful result retains up to a 16,000-character excerpt, public URLs indexed
before clipping, best-effort source/excerpt pairs and retrieval time. Pairings are
informational. Present requires a retained quote and URL but does not certify semantic
truth or correspondence between them. Citation URL acceptance grants no fetch permission.
The model must reconcile branches, distinguish independent praise from marketing and
check published hours for the actual date/time. Unknowns remain visible. Known closures,
constraint conflicts and duplicate brands cannot fill the three displayed positions.
All compared/rejected candidates remain available through `/why`.
Structured search previews allocate up to 2,400 characters per source so early long
results do not hide later leads. Original-page reads retain the 16k allowance. Source
pairs remain internal; tool responses avoid repeating their text. Indexed citations
resolve against retained URLs before the same quote checks. Optional candidate fields
default to unknown/empty, particularly for rejected alternatives.

## Private memory and companions

`TasteService` derives identity from verified private host context. SQLite lives under
`ctx.state.data_dir`, never the install directory. Explicit opt-in controls taste learning;
revision checks prevent stale writes. Owner-scope invalidation clears request memory even
after binding eviction, and current identity/profile checks prevent stale private output.

`CompanionService` shares the research lock for request/party changes. Recall validates
`request_id` and stages only a preview. Direct human confirmation attaches the selected
members and applicable rules to that request through the service's active-party record.
Research and presentation read a defensive snapshot, including each member's dietary
needs, with revision checks against SQLite. Replacement/expiry/reset ends the attachment;
deletion or another-process changes invalidate it. Dietary storage requires separate
sensitive-data consent. Public query arguments never receive companion fields from code.
The model is instructed to keep private health details out of public searches.

## Source lists and delivery

Bundled source priorities cover Japan, Thailand, Indonesia, NYC and SF. Optional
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

Final recommendations are normal assistant text with named-place Maps links, source
links and gaps. A same-turn output hook restores omitted Maps links without holding
streaming. Progress is meaningful model commentary between calls. Host input delivery
can be queued; immediate interruption cannot be promised. Host-transcribed voice follows
the same text path. Telegram/voice ingestion requires those surfaces, not terminal setup.

## Verification

Unit tests exercise actual threads, SQLite consent/revisions, identity swaps, stale
work, registration isolation and directory loading without storage/network side effects.
The disposable host script runs doctor/validate plus the same suite. Native provider,
steering and measured city comparisons are recorded in TRACKER; installation checks
alone do not prove recommendation quality. T14 remains the separate public-boundary audit.
