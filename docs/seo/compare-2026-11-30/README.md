# Comparison "at a glance" + "What Reddit says" (Nov 30, 2026)

From the Nov 30 PM review (competitor WhatScent ranks #1 for "oud for greatness vs oud wood" with verdict line + spec table + named picks; Reddit owns "is by the fireplace a safe blind buy").

**Comparisons.** `build.redesign.mjs` `compareTop()` renders, under the short answer of every comparison listed in `content/comparisons/specs.json`: a one-line verdict, a spec table (house and year, key notes, character, performance, smallest live sample, bottle) and "If neither is quite it" picks (a step-up or another route from the same house, each with its live sample button). The stale hand-written "## Side by side" markdown table is dropped when the block renders, so table prices are always the build's live prices. Performance is condensed from `content/community/<slug>.json` wearer summaries; scents without one say "Not enough wearer reports yet". Positioning swap: no "budget dupe" pick (no dupes/clones on this site); picks are real catalog scents only.

**Reddit block.** `src/wearers.mjs` `redditSection()` renders `reddit` from a community file on the scent page and on its single-scent worth-it guide. By the Fireplace: 3 blind-buy threads, 58 comments read, 20 of 31 commenters who took a side said sample first (all 11 go-for-it replies in one 2019 thread about a $50 deal; 14 of 14 in the two 2025 threads). Counts are our hand tally; nothing extrapolated. Cost 5 Firecrawl credits.

To add a pair: add `pairs.<compare-slug>` to specs.json (verdict_line, optional picks) and `character` for any new scent. To add a Reddit block: add a `reddit` object to the scent's community file (see the BTF file here for fields).
