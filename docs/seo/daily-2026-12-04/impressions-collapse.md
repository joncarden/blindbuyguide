# Dec 4 2026: search impressions collapse diagnosis

GSC 7-day impressions across reviews: 1,150 -> 456 -> 268 -> 64 -> 4 (avg position 19 -> 67).

## Checked in the repo (Nov 18 - Dec 3)
- Removed or renamed public URLs: none. Only /go/ redirect pages were renamed or deleted (noindex,nofollow, so harmless).
- /compare/oud-wood-vs-ofg never existed. The compare page has lived at /compare/tom-ford-oud-wood-vs-oud-for-greatness/ since Nov 17; "oud-wood-vs-ofg" was shorthand in the logs. No redirect needed.
- Canonicals: all 1,593 public pages carry a self-canonical on https://www.blindbuyguide.com with a trailing slash. Zero mismatches.
- noindex: 113 pages, which are the 111 thin scent pages from PR 78 (on purpose) plus 404 pages. No guide or comparison is noindexed.
- Sitemap: 1,478 URLs, all indexable.
- Vercel: no custom firewall, no password protection on custom domains, vercel.app host 301s to www.
- Titles: PR 73 (Nov 23) rewrote 170 guide titles at once; PR 82 (Dec 1) came after the drop began.

## Found and fixed (this PR)
- robots.txt: named groups (Googlebot, Bingbot, GPTBot...) override `User-agent: *`, so the `Disallow: /go/` only applied to unnamed bots. Googlebot could crawl all ~3,070 /go/ affiliate redirect pages. Now every group has `Disallow: /go/`, and vercel.json sends `X-Robots-Tag: noindex, nofollow` on /go/. Crawl hygiene only; this did not cause the collapse.

## Most likely cause (not technical)
1. Google's November 2026 broad core update finished rolling out Nov 24 (seroundtable). Our decline starts the same week.
2. New domain (~3 weeks old) losing its honeymoon rankings, at the same time as:
3. Scaled, templated pages: ~1,230 indexable scent pages (median ~540 words, same template), ~700 of them added in one day (Nov 19), plus ~3,070 crawlable /go/ pages from Nov 23.
4. Odd signal: 18 single-page "google.com" referrals on Nov 26 including direct hits on /go/ pages, which no real searcher lands on. Could be a reviewer or a bot. Worth checking Manual actions.

## Jon to check in Search Console (5 minutes)
1. Security & Manual actions -> Manual actions. Anything other than "No issues detected" changes the plan.
2. Indexing -> Pages: indexed count trend, and "Crawled - currently not indexed" count.
3. Export Performance -> Pages (last 28 days, compare to previous) to reports/inbox/.
