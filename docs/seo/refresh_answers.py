"""Refresh the price clause of the 'Short answer' on worth-it guides with live in-stock prices (Dec 2, 2026).

Usage: python3 refresh_answers.py <guides_dir> <library/scents> <microperfumes-offers.json>

The Nov 23 verdict pass (verdict_titles.py) kept each guide's original Nov 14 price sentence after the verdict,
so many short answers quoted sold-out or stale prices that contradicted the live "Try the sample first" button.
This keeps the verdict sentence and swaps the rest of `answer`, the identical first body line and the first FAQ
answer for one live sentence: "Samples from $X at Shop; bottles from $Y, checked <date>."
Guides with no live USD price are left alone. Guides listed in BLUNT get a blunt opener that matches their title.
"""
import json, re, sys, pathlib, datetime

gdir, LIB = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
MP = json.load(open(sys.argv[3])).get('items', {})

# Title already says "not blind" / "sample it first": make the first words of the answer say it too.
BLUNT = {
    'replica-jazz-club-edt': 'No, not blind. Sample it first unless you already love rum and tobacco.',
    'replica-by-the-fireplace-edt': 'Not blind: sample it first unless you already love chestnut, clove and smoke.',
}

def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
def fmval(src, key):
    m = re.search(r'^' + key + r': "((?:[^"\\]|\\.)*)"$', src, re.M)
    return m.group(1).replace('\\"', '"') if m else None
NAME = {'Scentsplit': 'Scent Split', 'ScentSplit': 'Scent Split'}
def money(x): return '$' + (f'{x:,.0f}' if x == int(x) else f'{x:,.2f}')
def day(s): return datetime.date.fromisoformat(s).strftime('%b %-d') if s else None

def live(slug):
    f = LIB / f'{slug}.json'
    if not f.exists(): return None
    d = json.load(open(f))
    smp = [(o['price'], NAME.get(o.get('retailer'), o.get('retailer')), o.get('date_checked'), o.get('size_ml')) for o in d.get('sample_offers', [])
           if o.get('in_stock') is True and o.get('currency', 'USD') == 'USD' and o.get('price')]
    mp = MP.get(slug)
    if mp: smp += [(z['price'], 'MicroPerfumes', mp.get('checked'), z.get('ml')) for z in mp.get('sizes', []) if z.get('ml', 99) <= 10]
    btl = [(o['price'], o.get('retailer'), o.get('date_checked')) for o in d.get('full_bottle_offers', [])
           if o.get('in_stock') is not False and o.get('currency', 'USD') == 'USD' and o.get('price')]
    if not smp: return None  # sample price is the point of the sentence
    s = min(smp, key=lambda x: x[0])
    ml = (f' ({s[3]:g} ml)' if s[3] else '')
    out = f'Samples from {money(s[0])}{ml}' + (f' at {s[1]}' if s[1] else '')
    days = [s[2]]
    if btl:
        b = min(btl, key=lambda x: x[0]); out += f'; bottles from {money(b[0])}'; days.append(b[2])
    when = day(max(x for x in days if x)) if any(days) else None
    return out + (f', checked {when}.' if when else '.')

report = []
for f in sorted(gdir.glob('is-*-worth-it.md')):
    slug = f.name[3:-12]
    src = f.read_text(encoding='utf8')
    ans = fmval(src, 'answer')
    m = re.match(r'^(Safe blind buy\?[^.]*\.)\s*(.*)$', ans or '')
    if m: lead, rest = m.groups()
    else:
        # blunt openers from an earlier run ("No, not blind. ..." / "Not blind: ...") count as the verdict lead too
        lead = next((b for b in BLUNT.values() if (ans or '').startswith(b)), None)
        if not lead: report.append((slug, 'skip: no verdict lead')); continue
        rest = ans[len(lead):].strip()
    pb = live(slug)
    if not pb: report.append((slug, 'skip: no live sample price')); continue
    slug_scent = (re.search(r'^scents: \[([^,\]]+)', src, re.M) or [None, slug])[1].strip()
    new_lead = BLUNT.get(slug_scent, lead)
    new_ans = f'{new_lead} {pb}'
    if new_ans == ans: report.append((slug, 'unchanged')); continue
    src2 = src.replace('answer: ' + q(ans), 'answer: ' + q(new_ans), 1)
    # first FAQ answer: keep its verdict opener, swap the dated price sentence
    fa = re.search(r'^faq:\n  - q: .*\n    a: "((?:[^"\\]|\\.)*)"$', src2, re.M)
    if fa:
        a = fa.group(1).replace('\\"', '"')
        if re.search(r'20\d\d|checked [A-Z][a-z]{2} \d{1,2}\.$', a):  # Nov 14 dated sentence, or a live clause from an earlier run
            opener = re.match(r'^([^.]*\.)', a).group(1)
            src2 = src2.replace('    a: ' + q(a), '    a: ' + q(f'{opener} {pb}'), 1)
    head, sep, body = src2.partition('\n---\n')
    if body.lstrip('\n').startswith(ans): body = body.replace(ans, new_ans, 1)
    f.write_text(head + sep + body, encoding='utf8')
    report.append((slug, f'{ans[len(lead):].strip()[:70]}  ->  {pb}'))
for r in report: print(*r, sep='\t')
