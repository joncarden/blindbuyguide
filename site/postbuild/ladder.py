#!/usr/bin/env python3
"""Decant ladder + "prices checked / what changed" box on every worth-it guide.

For each guides/is-*-worth-it/ page that names a scent (via its /check/?s=<slug>
link or its "Where to sample it" box), inserts right after the sample box:

1. A three-rung decant ladder from this week's in-stock data: smallest sample
   (try it), a 3-10 ml decant (wear it for a week), the full bottle (commit),
   with the price of each rung and what climbing the whole ladder costs as a
   share of the bottle. Rungs with no honest data are left out, never guessed.
2. "Buy now or wait?": the bottle's own weekly price history (held, at its low,
   or above its low) against how rarely tracked bottle prices move at all, plus
   "size math" ($/ml by bottle size) when more than one size is listed.
3. A "Prices checked <date> . verify at checkout" line plus "What changed since
   <previous check>", computed from data/price-history.csv (price moves, stock
   changes, new or dropped listings). Bottle prices older than the sample
   check are dated separately so the page never implies they are fresh.

Shop links are written as affiliate-wrapped retailer URLs (same rules as
build.redesign.mjs), so run this BEFORE go_links.py, which turns them into
/go/ click-counting pages. Idempotent: the block between <!--bbg-ladder-->
markers is replaced on every run.

Usage: python3 ladder.py <built site dir>
"""
import csv, html, json, os, re, sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit, urlencode, parse_qsl, urlunsplit

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
CFG = json.loads((Path(__file__).resolve().parent.parent / 'config.json').read_text())
MARK = '<!--bbg-ladder-->'
BLOCK = re.compile(re.escape(MARK) + r'.*?' + re.escape(MARK), re.S)
esc = lambda s: html.escape(str(s), quote=True)


# ---- affiliate wrapping, mirrors aff() in build.redesign.mjs
def _host_match(url, domain):
    h = urlsplit(url).netloc.lower()
    return h == domain or h.endswith('.' + domain)


def aff(url):
    rk = CFG.get('rakuten') or {}
    for a in rk.get('advertisers') or []:
        if a.get('enabled') and a.get('domain') and (a.get('offerid') or a.get('mid')) and rk.get('id') and _host_match(url, a['domain']):
            host = rk.get('linkHost') or 'https://click.linksynergy.com'
            if a.get('offerid'):
                return f"{host}/link?id={quote(rk['id'], safe='')}&offerid={quote(a['offerid'], safe='')}&type=2&murl={quote(url, safe='')}"
            return f"{host}/deeplink?id={quote(rk['id'], safe='')}&mid={quote(a['mid'], safe='')}&murl={quote(url, safe='')}"
    cj = CFG.get('cj') or {}
    for a in cj.get('advertisers') or []:
        if a.get('enabled') and a.get('domain') and cj.get('pid') and _host_match(url, a['domain']):
            return f"{cj.get('linkHost') or 'https://www.anrdoezrs.net'}/links/{cj['pid']}/type/dlg/{url}"
    for r in (CFG.get('affiliate') or {}).get('rules') or []:
        if r.get('value') and r['match'] in urlsplit(url).netloc:
            p = urlsplit(url)
            q = [(k, v) for k, v in parse_qsl(p.query) if k != r['param']] + [(r['param'], r['value'])]
            return urlunsplit((p.scheme, p.netloc, p.path, urlencode(q), p.fragment))
    return url


SHOP = {'Scentsplit': 'Scent Split'}


def shop(name):
    return SHOP.get(name, name)


def money(x):
    x = float(x)
    return f'${x:,.0f}' if abs(x - round(x)) < 0.005 else f'${x:,.2f}'


def ml(x):
    x = float(x)
    return f'{x:g} ml'


def day(d, year=False):
    y, m, dd = map(int, d.split('-'))
    s = date(y, m, dd).strftime('%b ') + str(dd)
    return s + f', {y}' if year else s


def usd(o):
    return (o.get('currency') or 'USD') == 'USD' and o.get('price') and o.get('size_ml')


def load():
    scents = {s['slug']: s for s in json.loads((ROOT / 'data/scents.json').read_text())}
    hist = defaultdict(lambda: defaultdict(dict))  # slug -> date -> (kind,retailer,size) -> row
    p = ROOT / 'data/price-history.csv'
    if p.exists():
        for r in csv.DictReader(p.open()):
            if (r.get('currency') or 'USD') != 'USD' or not r.get('price'):
                continue
            hist[r['slug']][r['date_checked']][(r['kind'], r['retailer'], float(r['size_ml'] or 0))] = r
    return scents, hist


def rungs(s):
    samples = [o for o in (s.get('sample_offers') or []) if usd(o) and o.get('in_stock') is not False]
    if not samples:
        return None
    latest = max(o.get('date_checked') or '' for o in samples)
    samples = [o for o in samples if (o.get('date_checked') or '') == latest]
    # Rung 1: the cheapest way in (smallest price), ties to the smaller vial.
    first = min(samples, key=lambda o: (float(o['price']), float(o['size_ml'])))
    # Rung 2: a week of wear, 3-10 ml, lowest price per ml, ties to 5 ml.
    week = [o for o in samples if 3 <= float(o['size_ml']) <= 10 and float(o['size_ml']) > float(first['size_ml'])]
    second = min(week, key=lambda o: (float(o['price']) / float(o['size_ml']), abs(float(o['size_ml']) - 5))) if week else None
    bottles = [o for o in (s.get('full_bottle_offers') or []) if usd(o) and float(o['size_ml']) >= 30 and o.get('in_stock') is not False]
    third = min(bottles, key=lambda o: (o.get('in_stock') is not True, float(o['price']) / float(o['size_ml']))) if bottles else None
    return latest, first, second, third


def changes(h, slug):
    dates = sorted(h.get(slug, {}))
    if len(dates) < 2:
        return None, []
    # Compare the latest check with the previous one for the listings checked on the latest date.
    cur_d = dates[-1]
    prev_d = dates[-2]
    cur, prev = h[slug][cur_d], h[slug][prev_d]
    out = []
    for k, r in sorted(cur.items(), key=lambda kv: (kv[0][1], kv[0][2])):
        kind, ret, size = k
        what = f"{shop(ret)} {ml(size)}{' bottle' if kind == 'bottle' else ''}"
        o = prev.get(k)
        if not o:
            out.append(f"new listing: {what} at {money(r['price'])}")
            continue
        a, b = float(o['price']), float(r['price'])
        if abs(a - b) >= 0.01:
            out.append(f"{what} {'down' if b < a else 'up'} {money(abs(b - a))} to {money(b)}")
        if (o.get('in_stock') or '') != (r.get('in_stock') or '') and r.get('in_stock') in ('true', 'false'):
            out.append(f"{what} {'back in stock' if r['in_stock'] == 'true' else 'now sold out'}")
    shops_now = {(k[0], k[1]) for k in cur}
    for k in prev:
        if k not in cur and (k[0], k[1]) in shops_now:
            out.append(f"{shop(k[1])} {ml(k[2])} no longer listed")
    return prev_d, out


def bottle_moves(h):
    """(bottle listings checked at least twice, how many changed price, median first-check date)."""
    seen = defaultdict(set)
    for slug, by_d in h.items():
        for d, rows in by_d.items():
            for k, r in rows.items():
                if k[0] == 'bottle':
                    seen[(slug,) + k].add(round(float(r['price']), 2))
    n = defaultdict(int)
    for slug, by_d in h.items():
        for d, rows in by_d.items():
            for k in rows:
                if k[0] == 'bottle':
                    n[(slug,) + k] += 1
    tracked = [k for k in seen if n[k] >= 2]
    first = defaultdict(lambda: '9999')
    for slug, by_d in h.items():
        for d, rows in by_d.items():
            for k in rows:
                if k[0] == 'bottle' and (slug,) + k in tracked:
                    first[(slug,) + k] = min(first[(slug,) + k], d)
    since = sorted(first.values())[len(first) // 2] if first else ''
    return len(tracked), sum(1 for k in tracked if len(seen[k]) > 1), since


BF = ('2026-11-27', '2026-11-30')  # a check on/before Thanksgiving and one after Cyber Monday spans Black Friday


def wait_line(slug, s, third, h, stats):
    if not third:
        return ''
    key = ('bottle', third['retailer'], float(third['size_ml']))
    pts = sorted((d, float(rows[key]['price'])) for d, rows in h.get(slug, {}).items() if key in rows)
    tracked, moved, since = stats
    if len(pts) < 2:
        if tracked < 20:
            return ''
        verdict = "Don't try to time it."
    else:
        verdict = ''
    first_d, last_d = (pts[0][0], pts[-1][0]) if pts else ('', '')
    now = pts[-1][1] if pts else 0
    lo = min((p for _, p in pts), default=0)
    hi = max((p for _, p in pts), default=0)
    n = len(pts)
    bf = ', Black Friday included' if first_d < BF[0] and last_d >= BF[1] else ''
    what = f"{shop(third['retailer'])} {ml(third['size_ml'])}"
    if verdict:
        pass
    elif abs(hi - lo) < 0.01:
        verdict = f"Nothing to wait for. The {esc(what)} bottle has sat at {money(now)} at all {n} of our checks since {esc(day(first_d))}{bf}."
    elif abs(now - lo) < 0.01:
        was = max(pts, key=lambda x: x[1])
        verdict = f"Now is fine. {money(now)} is the lowest we've recorded for the {esc(what)} bottle, down from {money(was[1])} on {esc(day(was[0]))}."
    else:
        low_d = [d for d, p in pts if abs(p - lo) < 0.01][-1]
        verdict = f"No rush. The {esc(what)} bottle was {money(lo)} on {esc(day(low_d))} and is {money(now - lo)} higher now. Sample while you wait."
    ctx = ''
    if tracked >= 20:
        ctx = (f" Of the {tracked} bottle listings we re-check every week, {'only ' if moved else ''}{moved} {'has' if moved == 1 else 'have'} changed price since {esc(day(since))}{'' if bf else ', Black Friday included'}."
               " Luxury bottles rarely go on sale, so the money you can actually save is in sampling first.")
    sizes = {}
    for o in s.get('full_bottle_offers') or []:
        if usd(o) and float(o['size_ml']) >= 30 and o.get('in_stock') is not False:
            per = float(o['price']) / float(o['size_ml'])
            z = float(o['size_ml'])
            if z not in sizes or per < sizes[z]:
                sizes[z] = per
    size = ''
    if len(sizes) >= 2:
        big, small = max(sizes), min(sizes)
        if big >= 1.5 * small and sizes[big] < sizes[small] - 0.005:
            size = (f'<br><strong>Size math:</strong> {esc(ml(big))} works out to {money(sizes[big])}/ml vs {money(sizes[small])}/ml for {esc(ml(small))}.'
                    ' The bigger bottle only wins if the decant earned it.')
    return (f'<p class="muted" style="font:13px var(--sans);margin-top:6px"><strong>Buy now or wait?</strong> {verdict}{ctx}{size}</p>')


def block(slug, s, r, h, stats=(0, 0, '')):
    latest, first, second, third = r
    rows = []

    def row(n, title, sub, o, label):
        link = f'<a class="btn" rel="sponsored nofollow noopener" href="{esc(aff(o["url"]))}">{esc(label)}</a>' if o.get('url') else ''
        rows.append(f'<div class="row"><span><strong>{n}. {esc(title)}</strong><br><span class="muted" style="font:13px var(--sans)">{sub}</span></span>{link}</div>')

    row(1, 'Try it', f"{esc(ml(first['size_ml']))} at {esc(shop(first['retailer']))}, {money(first['price'])}. Two or three wears: enough to know if it's a no.", first, f"{ml(first['size_ml'])}: {money(first['price'])}")
    if second:
        row(2, 'Wear it for a week', f"{esc(ml(second['size_ml']))} at {esc(shop(second['retailer']))}, {money(second['price'])} ({money(float(second['price']) / float(second['size_ml']))}/ml). Office, dinner, a rainy Tuesday: the full audition.", second, f"{ml(second['size_ml'])}: {money(second['price'])}")
    if third:
        stock = '' if third.get('in_stock') is True else ', stock not confirmed'
        row(3 if second else 2, 'Commit', f"{esc(ml(third['size_ml']))} at {esc(shop(third['retailer']))}, {money(third['price'])} ({money(float(third['price']) / float(third['size_ml']))}/ml{stock}). Only after the decant earns it.", third, f"Bottle: {money(third['price'])}")
    else:
        rows.append(f'<div class="row"><span><strong>{3 if second else 2}. Commit</strong><br><span class="muted" style="font:13px var(--sans)">We have no current bottle price we trust for this one. Buy from the brand\'s boutique or an authorized retailer once the decant earns it.</span></span></div>')
    climb = ''
    if third:
        spent = float(first['price']) + (float(second['price']) if second else 0)
        pct = spent / float(third['price']) * 100
        climb = f'<p class="muted" style="font:13px var(--sans);margin-top:6px">Testing first costs {money(spent)}, about {pct:.0f}% of the bottle. Stop at whichever rung says no.</p>'
    else:
        climb = '<p class="muted" style="font:13px var(--sans);margin-top:6px">Stop at whichever rung says no.</p>'
    climb += wait_line(slug, s, third, h, stats)
    # Dates and what changed
    prev_d, ch = changes(h, slug)
    bottle_note = ''
    if third and (third.get('date_checked') or '') < latest:
        bottle_note = f" Bottle price last checked {esc(day(third['date_checked']))}."
    if prev_d is None:
        changed = ''
    elif ch:
        shown = ch[:4] + ([f'{len(ch) - 4} more'] if len(ch) > 4 else [])
        changed = f'<br><strong>What changed since {esc(day(prev_d))}:</strong> {esc("; ".join(shown))}.'
    else:
        changed = f'<br><strong>What changed since {esc(day(prev_d))}:</strong> nothing. Every sample price held.'
    checked = f'<p class="muted" style="font:13px var(--sans);margin:10px 0 0;padding-top:8px;border-top:1px solid var(--line)">Prices checked {esc(day(latest, True))}, verify at checkout.{bottle_note}{changed}</p>'
    return (f'{MARK}<div class="samplebox ladder"><p class="eyebrow" style="margin:0 0 4px">The decant ladder</p>'
            f'<p style="font:15px var(--sans);margin:0 0 6px">Don\'t jump from zero to a full bottle. Climb.</p>'
            + ''.join(rows) + climb + checked + f'</div>{MARK}')


CSS = ('/*bbg-ladder*/.ladder .row>span{flex:1 1 260px}.ladder .row .btn{white-space:nowrap;flex:0 0 auto}'
       '.ladder .row~.row .btn{background:transparent;color:var(--ink,#1b1714);border:1px solid currentColor}'
       '.ladder .muted{line-height:1.45}/*/bbg-ladder*/')


def slug_of(page, scents):
    m = re.search(r'/check/\?s=([a-z0-9-]+)', page)
    if m and m.group(1) in scents:
        return m.group(1)
    m = re.search(r'<div class="samplebox">.*?href="/scents/([a-z0-9-]+)/"', page, re.S)
    if m and m.group(1) in scents:
        return m.group(1)
    return None


def main():
    scents, hist = load()
    stats = bottle_moves(hist)
    done = skipped = 0
    for d in sorted((ROOT / 'guides').glob('is-*-worth-it')):
        f = d / 'index.html'
        if not f.exists():
            continue
        page = f.read_text()
        clean = BLOCK.sub('', page)
        slug = slug_of(clean, scents)
        r = rungs(scents[slug]) if slug else None
        if not r:
            skipped += 1
            if clean != page:
                f.write_text(clean)
            continue
        b = block(slug, scents[slug], r, hist, stats)
        # After the "Where to sample it" box, else before the first <h2>.
        m = re.search(r'<div class="samplebox">.*?</div></div>', clean, re.S)
        if m:
            new = clean[:m.end()] + b + clean[m.end():]
        elif '<h2>' in clean:
            i = clean.index('<h2>')
            new = clean[:i] + b + clean[i:]
        else:
            skipped += 1
            continue
        new = re.sub(r'/\*bbg-ladder\*/[^<]*?/\*/bbg-ladder\*/', '', new)
        new = new.replace('</style>', CSS + '</style>', 1)
        if new != page:
            f.write_text(new)
        done += 1
    print(f'ladder: {done} worth-it guides with a decant ladder, {skipped} skipped (no in-stock USD sample)')


if __name__ == '__main__':
    main()
