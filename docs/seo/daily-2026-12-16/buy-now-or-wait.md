# Dec 16 2026: "Buy now or wait?" + size math on the decant ladder

Answer to price-tracker competitors (dailyfragrancescout, eauindex, parfumtracker) that sell "90-day low" and "wait for a drop".

Our tracked data says the opposite for luxury bottles: of 103 bottle listings re-checked weekly since Nov 14, only 1 changed price (Carlisle 125 ml at Fragrances Line, $370 -> $310 on Nov 23), Black Friday included. Across all 5,527 tracked listings, 24 moved, 23 of them samples.

site/postbuild/ladder.py now adds to the ladder on worth-it guides:
- "Buy now or wait?": the Commit bottle's own weekly history (held at $X at all N checks / lowest recorded / $Y above its low), else "Don't try to time it", plus the site-wide count of bottle listings that moved. Computed every build from data/price-history.csv, so it updates with each Monday refresh.
- "Size math": $/ml of the largest vs smallest listed bottle when the larger is at least 1.5x the size and cheaper per ml.

118 guides changed (the ones with a Commit bottle). Built by running ladder.py then go_links.py over the committed output; the unchanged script reproduced main byte for byte first.

Planned: after the Dec 28 refresh, a data story "Do luxury perfume prices drop over the holidays?" from the same history (6+ weekly checks through Black Friday and Christmas).
