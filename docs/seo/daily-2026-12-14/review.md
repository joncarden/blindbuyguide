# Daily review, Mon Dec 14, 2026

## Numbers
- GSC Dec 6-12: 0 clicks, 4 impressions (prior week 1 / 2). Post-prune (PR 89, Dec 7) window runs to the next core update or Jan 31.
- Vercel 7d: 32 visitors, 83 pageviews, 81% PL/FR/NL, 97% desktop, 84% Linux: mostly bots. Real humans ~0-2/day.
- Amazon 30d: 230 clicks, 0 orders. With ~30 mostly-bot visitors a week, 230 clicks cannot be people; they are link checkers and crawlers following /go/ or cached links. This is not evidence that luxury bottles fail to sell via Amazon, so it does not support a clone tier.
- Revenue: $0. Dec 31: commission and click pace will be missed. Jan 31 go/no-go in 48 days.

## Shipped today (one PR)
Stale hand-written sample prices on 167 worth-it guides. `refresh_answers.py` keeps the short answer live, but the
meta description (what Google shows), the "Where can I sample X?" FAQ (FAQPage JSON-LD) and the "How to find out"
sample table still quoted the Nov 14-15 snapshot. Example: Remain said "from $8.99" while its 1 ml and 2 ml are sold out
and the real buy-in is $39.99 for 5 ml. `refresh_body_prices.py` rewrites those three from live in-stock offers
(MicroPerfumes included, sold-out sizes shown as "sold out"). Report: 140 guides got all three, 22 description + table,
5 FAQ + table; 3 multi-scent guides skipped. Re-run after each Monday price refresh, after `refresh_answers.py`.

## Competitor ideas (Reddit, Parfumo, Basenotes)
1. "$30 clone tier" / clones hub: not built. It breaks Jon's standing upmarket rule, the Amazon data behind it is bot
   clicks, and both live bets (index-core prune to Jan 31, video sprint to Dec 31) are mid-test. Keep as a named
   candidate for the Jan 31 go/no-go if the video sprint gets views but luxury links still don't convert.
2. Reddit consensus box: the honest form exists already (By the Fireplace guide: "20 of 31 commenters who took a side
   said sample first"; comparisons' "What Reddit says"; 25 wearers-say pilots). No consensus scores. Extending honest
   tallies to the ~20 most-searched guides is Jon's call (rollout beyond the 25 pilot, ~120 Firecrawl credits).
3. Occasion picks (office / date / summer): fold into the existing safe-blind-buys page as a section, no new URL. Next batch.

## Bigger move?
No pivot proposal today. The video sprint has had zero posts, so it hasn't been tested; the prune has had 7 days.
The binding constraint is distribution execution (account + first posts), not strategy.
