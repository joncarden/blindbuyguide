# Dec 8 2026 daily review: decant ladder + prices-checked box

Competitor read for our one live query ("is bal d'afrique worth it"): AI answer says "sample a 1-2 ml decant first" and cites Reddit, caperfume.com and Basenotes. rankedtrue.com shows "Prices checked [month] · verify at checkout", a "What's changed" box and a decant ladder.

## Shipped
`site/postbuild/ladder.py` (runs in build.redesign.mjs before go_links.py) adds, after the "Where to sample it" box on every worth-it guide with an in-stock USD sample (166 of 170):

1. **Decant ladder**: 1. Try it (cheapest in-stock sample), 2. Wear it for a week (3-10 ml, lowest per ml), 3. Commit (cheapest in-stock USD bottle, "stock not confirmed" when we don't know; otherwise a line pointing to the boutique/authorized retailers). Shows what testing costs as a share of the bottle.
2. **Prices checked [date], verify at checkout** + bottle date when older + **What changed since [previous check]** from data/price-history.csv (price moves, sold out / back in stock, new or dropped listings). 10 guides show real changes this week; the rest say nothing moved.

Links go through the same affiliate wrapping as the generator, then /go/ pages, so ladder clicks count per guide in Vercel.

Re-run after every weekly price refresh (the full build does it automatically).

## Not adopted
Aggregated "consensus score" with "17,750 verified reviews": the count is fake precision (it sums Amazon/Walmart star ratings that rate the shipping, not the scent). We already show "What wearers say" (Reddit/Basenotes/Fragrantica, sourced) on 25 pilot scents. A score would only be honest as "N threads read, M said sample first", and that is a content decision for Jon, not a template change.
