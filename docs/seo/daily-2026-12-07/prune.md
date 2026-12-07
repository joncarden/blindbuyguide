# Dec 7 2026: prune the index to a quality core (Jon approved)

Why: Search Console shows Google dropped indexed pages from 1,739 to 485 (Nov 23-27), with 1,115 "Crawled - currently not indexed", and impressions went to ~0 from Nov 25. No manual action. Diagnosis: /mnt/project-files/reports/seo/impressions-collapse-2026-12-04.md.

## What changed
- `searchPlan.indexCoreOnly: true` in site/config.json. A scent page stays indexed only if a guide or comparison covers it, it has What wearers say data, or it is in keepIndexed / upgradeSlugs.
- 1,029 template scent pages are now `noindex,follow` and out of the sitemap. They stay live for visitors, Pinterest and TikTok links. 199 scent pages stay indexed.
- Sitemap: 1,478 -> 450 URLs (guides, comparisons, hubs, letter pages, 199 scent pages).
- keepIndexed gained the three scent pages Google still showed Nov 26-Dec 2 (Cassili, Roja Vetiver pour Homme, Azzaro The Most Wanted).
- Untouched: guides, comparisons, letter pages (Jon: leave as is), all URLs, canonicals.

## How to judge it
- Test window: through the next Google core update finishing, or Jan 31, whichever comes first. Don't reverse it before then without clear data.
- Metric: Search Console 7-day impressions and the indexed count for the 450 sitemap URLs (Pages report filtered to the sitemap).
- Success: indexed sitemap pages climb back above ~300 and weekly impressions above 200.
- Undo: set `indexCoreOnly` to false and rebuild. Pages come back into the sitemap.
