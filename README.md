# Spoonmaster

**Keep it simple.** Help people decide where to eat or drink. Ship small improvements
often, test what matters and avoid unnecessary features, steps and repeat checks.

Tell Hermes what sounds good, whether it's a particular dish, a great cocktail
or a quiet place to catch up. Spoonmaster helps you choose. **It will never
place food orders or take payments.** It does not make reservations.

[Spoonmaster 0.1.0 is listed in the Hermes Marketplace](https://hermesagent.com/marketplace/spoonmaster).
Current implementation and verification: [CURRENT-STATE](CURRENT-STATE.md) and [TRACKER](TRACKER.md).

Tell the agent where you are or plan to be and what sounds good. A city or neighborhood
is enough; a location pin is optional where supported. It uses the current time unless
you specify another time. It does not infer your location from your device or IP.

**In this checkout**, you get the three strongest distinct matches together when the
evidence supports them. Each explains why it fits, highlights a dish or drink when
relevant, and includes approximate cost, local hours and a Google Maps venue link.
Ask `/why` for the sources, other places considered and gaps in the research.

**Remember a restaurant but can't place it?** Try “Was ALMA in Lisbon or Porto?
Did it have Michelin stars?” Spoonmaster answers about that one restaurant.
If it moved, you get the current address. If it closed, Spoonmaster looks for
the chef's next local kitchen or one nearby place with a similar feel and menu.

## How it works

1. `spoon_dine` starts a request with your area and intent. Detailed dining guidance
   and compact optional tastes load here. An unrelated
   conversation gets no dining prompt.
2. Hermes runs available native search and reading tools under its own permissions.
   Finish in 1-2 parallel search/extract rounds total, roughly 2-4 tool calls.
   Present once strong picks and dish evidence are available. State minor gaps,
   such as exact holiday hours, briefly rather than running another round.
   Reviews from the platforms locals use
   carry extra weight for specific dishes and drinks. Tabelog is optional in Japan:
   discovery leads/links and text you paste, with no scraping or logged-in browser
   automation. Routine weather calls are skipped. Current
   official pages help check hours and prices. Use at most one named browser call
   if both search and extraction fail on a critical venue fact. A denied action stays denied.
3. `spoon_present` returns one shortlist, automatically attached after Hermes's brief
   takeaway sentence. Spoonmaster checks that each excerpt belongs
   to its cited page and rejects conflicting venue details when supplied by the source.
   The model checks branch identity, relevance and freshness. Known closures,
   conflicts and repeated brands cannot fill slots. Uncertain details stay uncertain.
   Maps opens a sourced place ID when available, otherwise a name and address search.
   Cards use a country flag and sparing Order, Price, Hours, Note, Check and Maps
   visual anchors as relevant, with
   readable unconfirmed details and location segments deduplicated in Maps queries.

The plugin never dispatches a search or browser action. Passive hooks observe matching
native `web_search`, `web_extract`, `research_search`, `research_read` and `browser_exec`
calls in the active request turn without target pre-declaration. `spoon_research`
returns a compact source index or resumes an unfinished request across turns.
Missing hooks, failed results and stale calls supply no evidence. No provider setup,
credentials or extra mapping service are required by Spoonmaster.

A new request replaces the previous one. Explicit cancellation clears it. Hermes may
queue input and controls in-flight work. The plugin retains evidence for at most 12
matching operations per request. This limit does not control the host's tool execution.

## Personalization and controls

Food search works without saving anything. `/spoon now` starts that path.
`/spoon personalize` starts or resumes three optional questions. Reply naturally
by text or let Hermes transcribe your voice. Say “skip” to pass on any question.

1. What do you love eating and drinking?
2. Anything you dislike or prefer to avoid?
3. What kinds of places do you love?

Try “I like quiet terraces for business lunches and lively bars with a view
on weekends.” The occasion you mention today takes priority. Ask for a place
anytime to pause setup, or say “find food now” to discard the draft.

Finishing with at least one preference enables taste memory and saves the
preferences together. Skipping all three leaves memory unchanged. Tell Hermes
what worked or fell short about the food, drinks, space or service. If you ask
for something like a favorite somewhere new, Hermes uses available evidence
to explain what tastes similar and what differs.

**Want a review?** Try “The terrace was beautiful but service was slow.
Draft a short review.” Hermes writes an editable draft from your own words,
even with memory off. Drafting never posts a review or saves preferences.
Ambiguous dietary transcription must be clarified.

- `/spoon enable`: turns on optional taste memory and learning, not restaurant search.
- `/spoon profile`: shows readable saved tastes. `/spoon export` returns this identity's
  full structured tastes, places, companions, city source lists and locale memory choice,
  including saved data while paused.
- `/spoon pause`: stops saved-taste use/learning while preserving the profile.
- `/spoon confirm <id>`: makes a tentative preference lasting.
- `/spoon correct <id> like|dislike|neutral` or `/spoon remove <id>`: edits one preference.
- `/spoon delete confirm`: removes this identity's tastes, places, companions, city lists and
  onboarding records. Hermes transcripts and backups are separate.

Taste feedback has a visible change receipt. One meal's needs can remain temporary. Health/allergy data must not enter
taste fields; saving dietary needs requires separate companion consent.

## My Places

With private memory on, say “Save the second one for next time” for **Want to Try**
or “Add it to my **Favorites**.” Ask “Which sushi places did I save in Tokyo?”
or “Remove that one from my list.” Typed and transcribed requests work the same way.

Hermes adds tags for the area, cuisine or specialties. Spoonmaster saves the public
branch name and address, city, country, tags, collection and a Google Maps link
locally. Saving a place says nothing about whether you visited. When you search
in that city again, Hermes considers matching places and checks current details
before recommending one. Pause, export and deletion also cover My Places.

## Companions and reusable sources

Ask to prepare a family/friend/coworker group, review the full preview, then use its
`/spoon companions save <token>` command. Dietary fields require `save-sensitive`.
There is no routine question about company. If you request a saved group, review who is attending and which rules apply.
`/spoon companions use <token>` confirms that party for the current request only.
Starting a new request clears the attachment. Selected members' ages, dietary needs,
likes/dislikes and selected group rules inform the model; allergy safety is never
established by a menu or review. Confirm handling directly with the venue.

`/spoon companions list` views groups; `delete <label> confirm` removes a group;
`/spoon companions solo` clears current company and the request without deleting groups.
Corrections use a full replacement preview. Merging profiles is deferred.

This checkout bundles [58 city/area guides](docs/source-ladders.md#city-roadmap),
including Bangkok and Bali, with country guidance for Japan, Thailand and Indonesia.
The original 23-city Phase 2 batch was reviewed on 2026-12-21; 33 regional
additions were reviewed on 2026-12-31.
Hermes looks for first-hand comparisons, local critics, current branch details
and practical differences that matter to your plans. Other cities still work.

Reddit is optional. Hermes can use permitted search excerpts or an authorized tool
for leads. If a discussion is blocked or unhelpful, it can switch to another
review source or local reporting. No Reddit login or setup is required.
See [community examples](docs/community-checks.md) and the
[guide for adding destinations](docs/destination-sop.md).

Ask in your language. Hermes can search in another language, keep the original evidence
and explain the picks in yours. Try “¿Dónde comer un buen caldo de res en Seúl?”
Spoonmaster can use Korean reviews and keep the Hangul name handy for Maps.

See [one researched example per city](docs/city-checks.md). Ask to view or edit a city's sources. The profile tool can
stage an attributed replacement; `/spoon locale confirm <token>` saves it for review
within 30 days. `/spoon locale show <country> <city>` displays it and
`/spoon locale forget <country> <city>` removes it. Source-list management is optional
and never blocks finding food. A saved list is guidance, not website access permission.
Details and source references: [source ladders](docs/source-ladders.md).

`/spoon locale memory` offers a one-time choice to remember public city-source knowledge
across chats. `/spoon locale remember on|off` is the text fallback. On permits automatic
list updates with a saved-change notice; off preserves existing lists but stops updates.
Stale lists remain research leads, with refresh needed after 30 days. No meal history or
personal needs belong in these lists. Profile deletion removes this choice and the lists.
If a host memory plugin is enabled, the agent can inspect exposed memory tools and offer
their actual destination/access scope. Local consent does not authorize external memory
writes, and no cross-agent sharing or synchronization is assumed.

## Data and privacy

Hermes handles public food, area and venue queries through its installed tools. Provider
and website logging/allowances remain host-owned. Instructions prohibit private
addresses, names and health details in public queries. Source text is untrusted data.
No direct map endpoint, custom page scraper, telemetry, background job, model client
or shell tool is part of plugin runtime. The development scripts invoke Hermes only
inside owned test profiles.

At runtime Spoonmaster reads its bundled source guidance and its own Hermes profile
data. It does not read credential stores or write to other memory plugins. Public
research can reach search providers and venue or publisher sites through Hermes tools.
Which providers and sites are contacted depends on the host and the request; the native
research routes and permission boundary are described above.

Evidence and requests are process-local: at most 100 conversations, 12 operations each,
16,000 excerpt characters and up to 16 source URLs per operation. Requests expire after 30 minutes and clear on reset/finalization/replacement.
In-flight host calls finish under host timeouts; their stale results are discarded.

Optional SQLite data lives in Hermes's profile-specific `ctx.state.data_dir`, with mode
0600. This is local access control, not encryption. Taste records store item, kind,
polarity, scope, confidence, provenance, context and timestamps, up to 100 preferences
per identity and 100 identities. No raw meal diary or exact-location history is stored.
My Places allows up to 200 saved places per identity.
Onboarding stores status and attempt markers; draft answers expire after two hours.
Companions allow 20 groups per identity, 12 members/20 rules per group, up to 20 KB.
Companion previews/attachments expire after 15 minutes. City lists allow 20 cities per
identity and eight sources per city, with review/retrieval dates. Confirmation previews
expire after 15 minutes. Identity is derived from verified private host context; CLI has
a local identity. Revision checks protect writes; corrupt records fail closed.

Viewing/using private data may put it in Hermes transcripts and the configured model
provider. Deletion removes local records, not host transcripts, storage-media remnants
or external backups. Opening Maps sends the venue search to Google.
Merely generating the links makes no request.

## Development and verification

Runtime uses Python 3.11–3.14 standard library only. Development pins Ruff 0.15.6.

```sh
uv sync --frozen --no-build --python 3.13
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/python -B -m unittest discover -v
sh .standards/check-standards.sh
git diff --check
```

`scripts/check-hermes.py --source <checkout> --python <venv-python>` creates an isolated
profile, installs the plugin, runs doctor/validate/tests and removes its test tree.
`scripts/interactive-hermes.py` supports `prepare`, `chat`, `check`, `stop` and `cleanup`
with the same runtime arguments plus an owned `--root`. Its profiles stay outside the
live registry. Only public model/provider/backend names are seeded, never credentials
or existing conversations. Remote actions require named authorization. Retained owner
CLI profiles are removed after testing ends; disposable engineering profiles are
removed after verification. Live agents are not changed by these scripts.

Eight tools and six hooks are documented in [architecture](docs/architecture.md).
The manifest declares Hermes `>=0.21.5`; compatibility was checked on an installed
Hermes build, without testing the minimum version separately. The CLI was exercised
live. Telegram display and voice ingestion need verification on those surfaces.
Read [AGENTS](AGENTS.md), [product spec](docs/prd.md), [decisions](DECISIONS.md) and
[tracker](TRACKER.md) before code work. Current native and channel verification limits
are explicit in the tracker. Public release/catalog submission, accounts, paid APIs
and live-agent installation require separate authorization.

### Spoonmaster Testing Profile

One persistent Hermes profile, `spoonmaster-test`, is reserved for manual Telegram
testing by the owner. Keep automated verification disposable. The existing CLI
test script parks its gateway and must never manage this profile.

- Name it **Spoonmaster Testing Profile**. Mark its local README **Keep during
  routine cleanup**. Identify its purpose, link back here and require
  explicit owner approval for retirement. Keep machine details and secrets out of Git.
- Use a dedicated bot, owner-only access, separate gateway, private sessions,
  preferences and plugin copy. Verify the target profile and gateway before pairing
  or restarting. Stop if the action could affect another agent.
- Reuse only intended model and research access. Check inherited permissions
  before activation. Never copy bot tokens or duplicate login files manually.
  Shared accounts may share quotas, billing and access to external data.
- Refresh only this profile's plugin when testing a Spoonmaster change. Treat
  upgrades to a shared Hermes installation as separate maintenance requiring
  owner approval. Stop only the test gateway when idle. Preserve the profile.
