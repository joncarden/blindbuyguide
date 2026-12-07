# Daily review, Mon Dec 7 2026

## Where we are
- GSC 7d: 2 impressions, 1 click (Nov 29-Dec 5). Trend 1,150 -> 456 -> 268 -> 64 -> 4 -> 2. Google-side deindex (see impressions-collapse doc); prune (PR 89) live since 15:04 UTC today, so none of this week's numbers reflect it.
- Vercel 7d: 44 visitors, mostly Linux desktop (bots). /go/ clicks are the same 5 as last review. Amazon 230 clicks, 0 orders: Amazon links skip /go/ and Amazon counts bot clicks, so treat it as noise, not a conversion problem.
- Revenue $0. Non-Amazon affiliate milestone met (MicroPerfumes, FragranceNet via Rakuten; Perfumania via CJ).

## Dec 31 checkpoint, honestly
- ~500 Google clicks/mo pace: not reachable. Recovery from a quality deindex takes a core update; the prune's test window runs to the next one or Jan 31.
- 1 tracked commission: possible but unlikely (about 1 in 5). The only route is short video sending real people to sample links, and no video has posted yet because the TikTok handle is still pending.

## Shipped today (this PR)
- /check/ blind-buy checker: free, no email. Pick the bottle, say whether you already love the style our verdict hinges on ("only if you already love warm crowd-pleasers"), optionally name a bottle you own (listed-note overlap). Answer: "Fair blind buy, for you" or "Sample first", with the reasons, the sample's share of the bottle price, the in-stock sample /go/ link, the guide and comparisons. 1,340 scents searchable, 167 with full verdicts; scents without a verdict default to sample first.
- Generator: site/postbuild/check_tool.py runs after go_links.py (idempotent). Entry links on the safe-blind-buy page, home hero, /find/, and each single-scent worth-it guide (pre-filled ?s=<slug>). /check/ added to the sitemap.
- Checker clicks: /go/ views from the checker are recorded as /from/checker/go/... unless the visit already has a utm/AI source.
- Short-answer refresh: already re-run in PR 87 (docs/seo/refresh-answers-2026-12-07.tsv), nothing to redo.

## Competitor ideas
- Adopted: fragrancecompass "Check a Blind Buy", dupe.com's blind buy / sample first label, scendira's "reasons and the catch".
- Beat on: no account or email, dated real sample prices with an in-stock link, verdicts that name the taste they depend on, plain "we have not smelled these".
- Skipped: AI chat finders and accounts/Pro tiers (cost, no edge for us).

## Read
- Weekly: pageviews on /check/ and /from/checker/go/ clicks (Vercel). Judge with the December sprint on /go/ clicks.
