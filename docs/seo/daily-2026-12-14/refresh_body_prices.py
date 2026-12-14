"""Refresh the hand-frozen sample prices on worth-it guides from live library data (Dec 14, 2026).

Usage: python3 refresh_body_prices.py <guides_dir> <library/scents dir> <microperfumes-offers.json> [apply]

refresh_answers.py (Dec 2) keeps the short answer and first FAQ live, but three other spots still quoted the
Nov 14-15 snapshot and went stale as sizes sold out (e.g. Remain "from $8.99" while 1 ml is sold out):
  1. the meta description's "Samples from $X; bottles from $Y, checked <date>." clause (what Google shows),
  2. the "Where can I sample X?" FAQ answer,
  3. the "## How to find out ..." section: sample table, under-$20 line, "smallest is" line.
This rewrites those from in-stock offers (plus MicroPerfumes sizes up to 10 ml) and leaves everything else.
Guides whose scent has no USD sample offer at all are skipped.
"""
import json, re, sys, pathlib, datetime

gdir, LIB = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
MP = json.load(open(sys.argv[3])).get('items', {})
APPLY = len(sys.argv) > 4 and sys.argv[4] == 'apply'
NAME = {'Scentsplit': 'Scent Split', 'ScentSplit': 'Scent Split'}
LINKS = 'See [how to test a fragrance properly](/guides/how-to-test-a-fragrance/) and [which sample size to buy](/guides/which-sample-size-to-buy/).'

def money(x): return '$' + (f'{x:,.0f}' if x == int(x) else f'{x:,.2f}')
def ml(x): return f'{x:g} ml'
def day(s, year=False): return datetime.date.fromisoformat(s).strftime('%b %-d, %Y' if year else '%b %-d')
def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')

def offers(slug):
    f = LIB / f'{slug}.json'
    if not f.exists(): return None, None
    d = json.load(open(f))
    rows = [dict(shop=NAME.get(o.get('retailer'), o.get('retailer')), ml=o.get('size_ml'), price=o['price'],
                 stock=o.get('in_stock') is True, date=o.get('date_checked'))
            for o in d.get('sample_offers', []) if o.get('currency', 'USD') == 'USD' and o.get('price') and o.get('size_ml')]
    mp = MP.get(slug)
    if mp:
        rows += [dict(shop='MicroPerfumes', ml=z['ml'], price=z['price'], stock=True, date=mp.get('checked'))
                 for z in mp.get('sizes', []) if z.get('ml', 99) <= 10 and z.get('price')]
    seen, uniq = set(), []
    for r in rows:  # MicroPerfumes lists some sizes twice (spray + dab); keep one row per shop/size/price
        k = (r['shop'], r['ml'], r['price'])
        if k not in seen: seen.add(k); uniq.append(r)
    rows = uniq
    btl = [o for o in d.get('full_bottle_offers', []) if o.get('in_stock') is not False and o.get('currency', 'USD') == 'USD' and o.get('price')]
    return rows, btl

def section(heading, rows):
    when = max(r['date'] for r in rows if r['date'])
    ins = sorted([r for r in rows if r['stock']], key=lambda r: (r['price'], r['shop']))
    out = sorted(rows, key=lambda r: (r['shop'], r['ml']))
    if heading.endswith('under $20') and not any(r['price'] < 20 for r in ins):
        heading = '## How to find out before you commit'
    t = [heading, '', f'Sample prices checked {day(when, True)}. A note list is not a verdict, ours included. A sample is.', '',
         '| Retailer | Size | Price | Per ml |', '| --- | --- | --- | --- |']
    for r in out:
        t.append(f"| {r['shop']} | {ml(r['ml'])} | {money(r['price'])} | {money(round(r['price'] / r['ml'], 2))} |" if r['stock'] else
             f"| {r['shop']} | {ml(r['ml'])} | sold out | |")
    t.append('')
    if not ins:
        t.append(f'Every sample listing above was sold out when we checked. Decant shops restock often; check back. {LINKS}')
    else:
        s = ins[0]
        line = f"The smallest buy-in right now is {ml(s['ml'])} at {s['shop']} for {money(s['price'])}."
        best = {}  # cheapest in-stock offer per size, smallest sizes first, at most four
        for r in sorted(ins, key=lambda r: (r['ml'], r['price'])): best.setdefault(r['ml'], r)
        u20 = [r for r in best.values() if r['price'] < 20][:4]
        if heading.endswith('under $20') and u20:
            line = 'Under $20 and in stock: ' + '; '.join(f"{ml(r['ml'])} at {r['shop']} for {money(r['price'])}" for r in u20) + '.'
        t.append(f'{line} {LINKS}')
    return '\n'.join(t) + '\n'

def faq_answer(rows):
    ins = [r for r in rows if r['stock']]
    when = day(max(r['date'] for r in rows if r['date']))
    if not ins: return f'Every sample listing in our library was sold out when we checked {when}.'
    shops = {}
    for r in sorted(ins, key=lambda r: r['ml']): shops.setdefault(r['shop'], []).append(f"{r['ml']:g}")
    lst = '; '.join(f"{k} ({', '.join(v)} ml)" for k, v in shops.items())
    s = min(ins, key=lambda r: r['price'])
    return f"In stock when we checked {when}: {lst}. From {money(s['price'])} for {ml(s['ml'])} at {s['shop']}."

def desc_clause(rows, btl):
    ins = [r for r in rows if r['stock']]
    if not ins: return None
    s = min(ins, key=lambda r: r['price'])
    out, days = f"Samples from {money(s['price'])}", [s['date']]
    if btl:
        b = min(btl, key=lambda o: o['price']); out += f"; bottles from {money(b['price'])}"; days.append(b.get('date_checked'))
    return out + f', checked {day(max(d for d in days if d))}.'

report = []
for f in sorted(gdir.glob('is-*-worth-it.md')):
    src = f.read_text(encoding='utf8')
    m = re.search(r'^scents: \[([^\],]+)\]$', src, re.M)
    if not m: report.append((f.name, 'skip: not a single-scent guide')); continue
    rows, btl = offers(m.group(1).strip())
    if not rows: report.append((f.name, 'skip: no USD sample offers')); continue
    new, did = src, []
    # 1. meta description price clause
    dm = re.search(r'^description: "((?:[^"\\]|\\.)*)"$', new, re.M)
    c = desc_clause(rows, btl)
    if dm and c and 'Samples from' in dm.group(1):
        d2 = re.sub(r'Samples from \$.*$', c, dm.group(1))
        if d2 != dm.group(1): new = new.replace(dm.group(0), f'description: "{d2}"'); did.append('desc')
    # 2. "Where can I sample" FAQ
    fm = re.search(r'(  - q: "Where can I sample[^\n]*\n    a: )"((?:[^"\\]|\\.)*)"', new)
    if fm:
        a = faq_answer(rows)
        if a != fm.group(2): new = new.replace(fm.group(0), f'{fm.group(1)}"{esc(a)}"'); did.append('faq')
    # 3. "How to find out" section
    sm = re.search(r'^(## How to find out[^\n]*)\n.*?(?=^## |\Z)', new, re.M | re.S)
    if sm:
        sec = section(sm.group(1), rows) + '\n'
        if sec != sm.group(0): new = new[:sm.start()] + sec + new[sm.end():]; did.append('section')
    if new != src:
        report.append((f.name, ','.join(did)))
        if APPLY: f.write_text(new, encoding='utf8')
    else: report.append((f.name, 'unchanged'))
for r in report: print('\t'.join(r))
