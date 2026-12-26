# SOP for adding or refreshing destinations

Use this for one city or fifty. Keep the source choices in
[the bundled data](../spoonmaster/data/ladders.json). Keep research links and
limitations here in docs. The diner should only see what helps them decide.

## 1. Set up the batch

- Read AGENTS.md, the [tracker](../TRACKER.md), [product scope](prd.md),
  [research examples](community-checks.md) and [source policy](source-ladders.md).
  Check main and local changes. Record the requested names once in the active
  tracker entry. Compare against existing cities, aliases and country defaults.
- Resolve country code, native name, common spellings, neighborhood boundaries
  and any same-name cities. A country default is partial coverage. Distinguish
  a region sharing guidance from two names for the same city.
- Work by language or region as convenient. Keep the full requested list. For a
  large batch, mark each row researched, integrated or blocked in the existing
  work record. Reconcile the final keys against the original list before release.

## 2. Research four priorities

Start with a realistic local question, such as a late regional meal near a station.
Search in the local script with the dish, neighborhood and terms for opinions,
comparisons, current menu or closures. Try a second angle such as drinks or the
space if the first only finds generic lists. Do not send personal trip data.

| Priority | What to establish |
|---|---|
| Local conversation | Compare likely platforms. Look inside discussions for recent replies from different diners, branch details, specific dishes, disagreements or repeat visits. Prefer an active specialist or an established local review community with relevant coverage. A popular forum alone proves little. |
| Editorial expertise | Find a named local critic, specialist or reliable publication. Read a concrete example. Check date, original reporting, sponsorship and whether it covers the requested area. Include resident or visitor perspectives when they add useful context. |
| Current facts | Check an example against the venue's own branch page, menu or current public notice. Match name and address. Watch for moves, temporary breaks, separate kitchen hours and conflicting facts. Keep original score scales and sample sizes. |
| Local practicality | Identify a decision the information changes. Prefer a concrete cue such as checking a hawker stall's rest day separately from centre hours. Never invent travel times or require routine questions. |

These priorities do not require four calls per diner. Compare actual detail,
not a platform's size. Confirm a non-Reddit route. If evidence is thin, qualify
the source or replace it. Do not promote an unverified forum to meet a quota.
Record the date, direct example URL, accessible text or excerpt scope, language,
reason and limitation in [community checks](community-checks.md). Update
[editorial sources](source-ladders.md) and [branch checks](city-checks.md)
where needed. Reuse sound earlier examples. Never copy private records.

## 3. Handle uneven access

- Use free public results and current Hermes permissions. Tool Search may reveal
  additional authorized research tools. A tool's presence grants no website rights.
  Never install a client, require credentials or contact a venue.
- A Reddit discussion can surface through a permitted search excerpt or a tool
  already authorized for Reddit, including a configured last30days workflow.
  Treat unfamiliar tool output as leads. Only successful matched native operations
  in [ResearchFlow](../spoonmaster/research_flow.py) supply presentation evidence.
  Check a lead against a supported search or read. Never manufacture an excerpt.
- For denial, missing tools, deleted posts, stale or shallow results, move directly
  to a local publication, independent review platform or venue. No scraper retries,
  proxy workarounds, logins or permission escalation. Respect [Reddit's access
  rules](https://support.reddithelp.com/hc/en-us/articles/360043512931-Don-t-break-the-site).
  Tabelog remains search excerpts or user-shared content only. Maps is for links.
  Translate meaning for the diner and keep evidence in its original language.

## 4. Implement the small guide

1. In the JSON use `cities["CC:normalized name"]` and the display name.
   Generate keys with `place(country, city)` in [locales.py](../spoonmaster/locales.py).
   Use `aliases` for equivalent names within one country. Use `areas` only for
   distinct localities sharing a guide. Never alias separate towns for bookmarks.
   Country defaults must make sense beyond the pilot area.
2. Follow the existing guide shape. Give each source a name, public bare domains,
   roles, access and one short reason. Lead with the strongest relevant conversation.
   Include an independent editorial route and an official venue check. Keep deals
   and delivery separate. Use `search_or_user_content`, `host_permitted`,
   `link_only` or `disabled` according to actual access. Never add a provider
   just for a city. Add a short conditional `notes` entry if useful.
3. Date only reviewed material. For partial batches set the guide's own
   `reviewed_on`. Do not advance a whole dataset's date for a single change.
   Keep the file within the loader limit. Detailed examples stay out of the prompt.
4. Extend the destination cases in [test_locales.py](../tests/test_locales.py)
   with the native name or alias for each addition. Update coverage counts in
   README, architecture and tracker. Keep historical trial counts explicit.

## 5. Verify and finish

Run the compact data check across the batch, then inspect a representative
`spoon_dine` request including a neighborhood and a contrasting city. Check
that notes and sources stay local, confirmed private choices survive and a blocked
forum still leaves useful alternatives. Verify one answer in the diner's language
when field testing. Reuse existing regressions for shared code.

```sh
.venv/bin/python -B -m unittest tests.test_locales tests.test_registration tests.test_research_flow
```

Follow AGENTS.md for the normal commit and isolated Hermes checks. Put code,
docs and tracker in the same checkpoint. Report uncovered destinations explicitly.
Marketplace publication requires separate owner approval.
