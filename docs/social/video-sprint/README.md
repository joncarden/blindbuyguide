# December short-video sprint (TikTok + Pinterest), Dec 6 to Dec 31, 2026

Approved by Jon on Dec 4, 2026. **December is judged on /go/ shop-link clicks from any channel.**
Every post goes to Jon for review first. Claude never posts anything. Jon posts by hand.
Read with `docs/social/tiktok-playbook.md`, `docs/social/swipe-file.md` and `docs/social/pinterest-playbook.md`.

## 1. TikTok handle (Jon picks one)

`@blindbuyguide` is taken by an unrelated fragrance creator ("The Blind Buy Guide", about 400 followers, Dec 4).
These five showed "Couldn't find this account" on tiktok.com on Dec 4. TikTok's sign-up screen has the final word (banned or reserved names look the same from outside).

| # | Handle | Why |
|---|---|---|
| 1 | **@blindbuyguide.com** (recommended) | The handle is the URL. People who see a video can type it straight into a browser, and it separates us from the other "Blind Buy Guide" account at a glance. |
| 2 | @blindbuy.guide | Shortest version of the brand name, reads like a domain. |
| 3 | @blindbuyguidehq | Plain brand-plus-HQ; easy to say out loud. |
| 4 | @sampleitfirst | The verdict as a name. Persona-style, strong if the brand is a hard sell on the For You page. |
| 5 | @bbg.sampleitfirst | Brand initials plus the verdict, if Jon wants both. |

Display name: **Blind Buy Guide (.com)**. Bio (80 characters max): "Should you blind buy it? Real prices, honest verdicts. We don't sell perfume."

**Link in bio needs a TikTok Business account.** Personal accounts need 1,000 followers for a clickable website link; a Business account with business registration can add one from day one (Shopify and Buffer guides, Dec 2026). Without a link, the only path to the site is typing the URL, so set up the Business account first.

## 2. Links and tracking (keep video traffic out of the Dec 11 search read)

| Where | Link |
|---|---|
| TikTok bio | `https://www.blindbuyguide.com/guides/safe-blind-buy-perfumes/?utm_source=tiktok` |
| Pinterest video pins | the page named in each script, plus `?utm_source=pinterest-video` |
| Pinterest static pins (existing batches) | leave as they are, or add `?utm_source=pinterest` on new pins |
| Instagram (if Jon cross-posts Reels) | `?utm_source=instagram` |

How it shows up in Vercel Web Analytics (Hobby plan has no UTM breakdown, so the site rewrites paths):
- The landing pageview of any `utm_source` visit is recorded as `/from/utm-<source>/<path>` (snippet from PR 78).
- New in this sprint's PR: a click on a `/go/` shop link in the same visit is recorded as `/from/utm-<source>/go/...` instead of `/go/...`.
- So: **video clicks** = pageviews with `requestPath` starting `/from/utm-tiktok/go/` or `/from/utm-pinterest-video/go/`. **All clicks** (the December score) = paths containing `/go/`. Organic `/go/` paths and Google landings stay untouched, so the Dec 11 search read is clean.
- Query: `aggregate_pageviews` on project `prj_0leN9u68oMxV5hIaBevSNewt8ZQc`, `by: [requestPath]`, filter `contains(requestPath,'/go/')`. Hobby keeps only the last 31 days, so log weekly totals in `reports/weekly/metrics.csv`.
- Baseline before the sprint: 14 `/go/` pageviews the week of Nov 23 and 6 the week of Nov 30 (7 and 4 visitors).

## 3. The series

**"Don't blind buy these / Safe if you know the style."** Each video names 2 to 4 hyped bottles people blind buy and shouldn't (wearers split, price high), then 2 to 3 that are safe only if you already love the style. It is the same logic as the site's [safe blind buys page](https://www.blindbuyguide.com/guides/safe-blind-buy-perfumes/), so the bio link keeps the video's promise.

Why this works for clicks: every bottle ends on a sample price, and the sample buttons on the landing pages are `/go/` links.

## 4. Production spec

- 9:16, 1080x1920, 18 to 28 seconds. Faceless: studio bottle photos from `images/studio/` only, never AI, never another account's footage or audio.
- One beat per bottle, 2.5 to 3.5 seconds each, slow zoom on the photo, one line of text in the safe zone (top 60% of the frame, clear of TikTok's caption and side rail).
- "Don't" beats carry a small **SAMPLE FIRST** tag; "Safe if" beats carry **SAFE IF YOU...**. Same font and placement on every video in the series.
- Studio images that are name cards (Santal 33, Portrait of a Lady, Xerjoff Naxos, Angels' Share) get a text-only beat.
- Voiceover is optional: Jon's own voice, or TikTok's built-in text-to-speech. Music: pick a trending sound in the app at low volume.
- Each script also works as a photo-mode slideshow (one beat = one slide) if video is a hassle on a given day.
- Claude can render draft MP4s of each script from the studio photos for review, on request.

## 5. Calendar

| Dates | Theme | Batch | Delivered to Jon |
|---|---|---|---|
| Dec 6 to 12 | Series launch, gifts for a partner | [batch 1](batch-1.md) | Dec 4 |
| Dec 13 to 19 | Gifts, last shipping week; house editions (Creed, PDM, Byredo) | batch 2 | by Thu Dec 10 |
| Dec 20 to 24 | Last-minute: samples and discovery sets as the safe gift | batch 3 | by Thu Dec 17 |
| Dec 26 to 31 | "Spend the gift card right" and "pick a signature for 2027" | batch 4 | by Wed Dec 23 |

- TikTok: 1 video a day, posted in the evening (Jon's time). Same day, same video cross-posted as an Instagram Reel if Jon wants.
- Pinterest: 3 video pins a week from the same videos (Mon, Wed, Fri), each linked to the specific page in its script; static pins continue per the Pinterest playbook.

## 6. Review and posting checklist (every post)

1. Claude delivers a batch; Jon reads every beat on a phone.
2. Re-check prices on posting day. The site refreshes prices every Monday; scripts list the date of every figure, and several bottle prices are from Nov 14. If a number changed, change the beat or drop the bottle; never post a stale price.
3. Caption has the affiliate line ("We earn from some shop links on the site").
4. No dupes, clones, "smells like", cheap/budget words, and no claim that we smelled or wore anything.
5. Pin the comment from the script; reply to every "what site is this?" with the page name.

## 7. Weekly read (Mondays, in the weekly review)

- Per video: views, saves, shares, comments, profile visits (TikTok analytics, screenshot from Jon).
- Clicks: `/from/utm-tiktok/go/` and `/from/utm-pinterest-video/go/` counts, plus total `/go/`.
- Keep the hook and theme that earned the most saves and clicks; batch 2 doubles down on it. Cut what got neither.
