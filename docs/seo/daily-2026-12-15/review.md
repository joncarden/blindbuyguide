# Daily review, Dec 15 2026

## GSC "new reasons prevent pages from being indexed" (Dec 14, www + sc-domain)
Reason: **Blocked by robots.txt**. Expected. PR 85 (Dec 4) added `Disallow: /go/` to every robots group; Google already knew ~3,000 /go/ redirect URLs and now reports them as blocked. The sitemap (452 URLs) contains no /go/ URL, and no other path is disallowed. No action. The PR 89 noindex pages show under "Excluded by noindex tag", a separate, older reason.

## Change shipped
- /guides/safe-blind-buy-perfumes/: new "Safe picks by occasion" (office / date night / winter) with a stated hard filter built from the 25-scent wearer research (occasion named by wearers + projection soft/close for office + not sharply divisive; nothing from "Why these aren't here" readmitted), a By the Fireplace winter callout (sample first, 20 of 31), and "Styles we'd never blind buy" (the 8 high-division scents cluster into 4 styles). 4 new FAQ entries; description mentions occasions.
- By the Fireplace worth-it guide (best 28d query): link to the safe winter picks.
- Built with the targeted-rebuild recipe (before/after diff, 4 files + 1 new /go/ page). guides/index.html patched by hand for the description only (a full rebuild would also swap in studio images on that index).

## Competitor ideas
- Occasion hubs: adopted as sections on the existing URL, not new pages (Google currently ignores the domain; new URLs add nothing).
- "Families never to blind buy": adopted as a section.
- Winter page anchored on By the Fireplace: adopted as a callout plus a link from the BTF guide.
