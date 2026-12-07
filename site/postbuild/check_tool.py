#!/usr/bin/env python3
"""Blind-buy checker at /check/ ("Is this a safe blind buy for me?").

Free, no email gate. Reader names the bottle they are eyeing, says whether they
already love the style our verdict hinges on, and optionally names a scent they
own. The answer is "fair blind buy for you" or "sample first", with the reasons
and the in-stock sample link. Everything comes from data the site already shows:
our worth-it verdicts (guide pages), the primary "Sample it" and "Already sure?"
buttons on each scent page (their /go/ links), and note lists in data/scents.json.
Nothing here claims anyone smelled anything.

Also adds an entry link on the safe-blind-buy page, the home page and /find/,
plus /check/ to the sitemap. Idempotent: run after go_links.py.

Usage: python3 check_tool.py <built site dir> [content dir with guides/*.md]
"""
import html, json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CONTENT = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('CONTENT', '/mnt/project-files/content/')
BASE = 'https://www.blindbuyguide.com'
STRICT_SAFE = {'ombre-leather-edp'}  # passes the strict test on /guides/safe-blind-buy-perfumes/
MARK = '<!--bbg-check-->'


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


# ---- scent pages: name, house, sample + bottle buttons
scents = {}
sd = os.path.join(ROOT, 'scents')
for slug in sorted(os.listdir(sd)):
    p = os.path.join(sd, slug, 'index.html')
    if not os.path.isfile(p):
        continue
    h = rd(p)
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if not m:
        continue
    house = re.search(r'<p class="eyebrow"[^>]*>(.*?)</p>', h, re.S)
    smp = re.search(r'<a class="btn" rel="sponsored[^"]*" href="([^"]+)">Sample it: ([^<]+)</a>', h)
    btl = re.search(r'<a class="btn ghost" rel="sponsored[^"]*" href="([^"]+)">Already sure\? ([^<]+)</a>', h)
    scents[slug] = {'n': text(re.split(r'<br', m.group(1))[0]), 'h': text(house.group(1)).split(' · ')[0] if house else '',
                    'sh': smp.group(1) if smp else None, 'sl': text(smp.group(2)) if smp else None,
                    'bh': btl.group(1) if btl else None, 'bl': text(btl.group(2)) if btl else None}

# ---- notes
notes = {}
try:
    for s in json.load(open(os.path.join(ROOT, 'data', 'scents.json'), encoding='utf-8')):
        n = s.get('notes') or {}
        allv = [x.lower() for k in ('top', 'heart', 'base') for x in (n.get(k) or [])]
        notes[s['slug']] = sorted(set(allv + [a.lower() for a in (s.get('accords') or [])]))
except FileNotFoundError:
    pass

# ---- verdicts from worth-it guides
COND = re.compile(r'(?:Only if you already love|unless you already love) ([^;.]+)', re.I)
verdicts = {}
gd = os.path.join(CONTENT, 'guides')
for fn in sorted(os.listdir(gd)) if os.path.isdir(gd) else []:
    if not (fn.startswith('is-') and fn.endswith('-worth-it.md')):
        continue
    md = rd(os.path.join(gd, fn))
    sm = re.search(r'^scents:\s*\[([^\]]*)\]', md, re.M)
    gslug = fn[:-3]
    if not sm or not os.path.isfile(os.path.join(ROOT, 'guides', gslug, 'index.html')):
        continue
    ss = [x.strip() for x in sm.group(1).split(',') if x.strip()]
    if len(ss) != 1 or ss[0] not in scents:
        continue  # sets and multi-scent guides
    g = rd(os.path.join(ROOT, 'guides', gslug, 'index.html'))
    v = re.search(r'<p class="verdict"><strong>Short answer:</strong>(.*?)</p>', g, re.S)
    if not v:
        continue
    vt = text(v.group(1))
    verdict = re.split(r'\s(?:Samples from|Bottles from)\s', vt)[0].strip()
    c = COND.search(vt)
    verdicts[ss[0]] = {'g': f'/guides/{gslug}/', 'v': verdict, 'c': c.group(1).strip() if c else None,
                       'no': bool(re.match(r'(No, not blind|Not blind)', vt))}

# ---- comparisons per scent
comps = {}
cd = os.path.join(ROOT, 'compare')
for d in sorted(os.listdir(cd)) if os.path.isdir(cd) else []:
    if '-vs-' not in d or not os.path.isfile(os.path.join(cd, d, 'index.html')):
        continue
    a, b = d.split('-vs-', 1)
    for s in (a, b):
        if s in scents:
            comps.setdefault(s, []).append(f'/compare/{d}/')

rows = []
for slug, s in scents.items():
    v = verdicts.get(slug, {})
    rows.append([slug, s['n'], s['h'], v.get('v'), v.get('c'), v.get('g'), 1 if v.get('no') else 0,
                 1 if slug in STRICT_SAFE else 0, s['sh'], s['sl'], s['bh'], s['bl'],
                 notes.get(slug, []), comps.get(slug, [])])
rows.sort(key=lambda r: (r[3] is None, r[1]))
os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
with open(os.path.join(ROOT, 'data', 'check.json'), 'w', encoding='utf-8') as f:
    json.dump(rows, f, separators=(',', ':'), ensure_ascii=False)
n_verdicts = sum(1 for r in rows if r[3])

# ---- page, built on the methodology page's shell
shell = rd(os.path.join(ROOT, 'methodology', 'index.html'))
head = shell[:shell.index('<script type="application/ld+json">')]
rest = shell[shell.index('</script></head>') + len('</script>'):]
hdr = rest[:rest.index('<main>')]
foot = rest[rest.index('<footer>'):]
TITLE = 'Is it a safe blind buy for me? Free blind-buy checker'
DESC = (f'Name the bottle you are eyeing. We check it against our verdicts for {n_verdicts} fragrances and your taste, '
        'then tell you: fair blind buy, or sample first (with the sample price). Free, no email.')
URL = BASE + '/check/'


def meta_sub(h):
    h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(TITLE)} | Blind Buy Guide</title>', h, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + URL, h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, h)
    return re.sub(r'<meta name="robots"[^>]*>', '', h)


ld = {'@context': 'https://schema.org', '@graph': [{
    '@type': 'WebApplication', '@id': URL, 'url': URL, 'name': 'Blind-buy checker', 'applicationCategory': 'LifestyleApplication',
    'operatingSystem': 'Any', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    'description': DESC, 'isPartOf': {'@id': BASE + '/#site'}}]}

CSS = ('<style>.ck .opt{background:var(--card);color:var(--ink);border:1px solid var(--line);margin:4px 6px 4px 0;padding:10px 16px;'
       'font:16px var(--sans);cursor:pointer}.ck .opt.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}'
       '.ck input{width:100%;box-sizing:border-box;font:17px var(--sans);padding:12px;border:1px solid var(--line);background:#fff}'
       '.ck fieldset{border:0;padding:0;margin:22px 0}.ck legend{font:600 18px var(--sans);margin-bottom:8px}'
       '.ck .sug button{display:block;width:100%;text-align:left;background:var(--card);border:1px solid var(--line);border-top:0;padding:10px 12px;font:15px var(--sans);cursor:pointer}'
       '.ck .res{border:1px solid var(--line);background:var(--card);padding:18px 20px;margin:22px 0}'
       '.ck .res h2{margin:.1em 0 .3em}.ck .res .btn{margin:6px 8px 6px 0}.ck .why li{margin:4px 0}'
       '.ck .pill{display:inline-block;font:12px var(--sans);letter-spacing:.12em;text-transform:uppercase;padding:3px 10px;border:1px solid var(--accent);color:var(--accent)}'
       '.ck #o2 .tag{color:var(--ink);background:var(--card);border:1px solid var(--line);font:14px var(--sans);text-transform:none;letter-spacing:0;padding:4px 12px;cursor:pointer;opacity:1}'
       '@media(max-width:600px){.ck .res .btn{display:block;margin:8px 0}}</style>')

BODY = f'''<main><div class="prose ck"><p class="eyebrow">Free tool &middot; no email</p><h1 style="margin-top:.2em">Is it a safe blind buy for me?</h1>
<p class="verdict"><strong>Short answer:</strong> almost never, unless you already love the style the bottle is built on. Name the one you are eyeing and we will tell you which camp you are in, using our verdicts on {n_verdicts} fragrances and the sample prices we checked this week.</p>
<fieldset><legend>1. Which bottle are you thinking of blind buying?</legend><input id="q1" placeholder="Start typing: Aventus, Baccarat Rouge, Santal 33..." autocomplete="off" aria-label="Bottle you are considering"><div class="sug" id="s1"></div></fieldset>
<div id="step2"></div><div id="step3"></div><div id="out" aria-live="polite"></div>
<p class="muted" style="font-size:14px">How this works: our verdict on each fragrance names the taste it depends on ("only if you already love leather with jasmine"). If that is you, and nothing in your answers says otherwise, it is a fair blind buy. If not, the sample is the cheaper way to find out. We have not smelled any of these; the verdicts come from note lists, prices and what wearers report. See our <a href="/methodology/">methodology</a> and the <a href="/guides/safe-blind-buy-perfumes/">safe blind buys list</a>.</p>
</div>
<script>(function(){{var D=[],A={{e:null,l:'',o:null}},$=function(i){{return document.getElementById(i)}},E=function(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}};
var Q=new URLSearchParams(location.search);
function find(t,skip){{t=t.toLowerCase().trim();if(t.length<2)return[];var w=t.split(/\\s+/);return D.filter(function(d){{var s=(d[1]+' '+d[2]).toLowerCase();return d[0]!==skip&&w.every(function(x){{return s.indexOf(x)>=0}})}}).slice(0,8)}}
function sug(inp,box,skip,cb){{inp.oninput=function(){{box.innerHTML=find(inp.value,skip).map(function(d){{return '<button type="button" data-s="'+d[0]+'">'+E(d[1])+' <span class="muted">'+E(d[2])+'</span></button>'}}).join('')}};
 box.onclick=function(e){{var b=e.target.closest('button');if(!b)return;var d=D.find(function(x){{return x[0]===b.dataset.s}});inp.value=d[1];box.innerHTML='';cb(d)}}}}
function sync(){{var u=new URLSearchParams();if(A.e)u.set('s',A.e[0]);if(A.l)u.set('l',A.l);if(A.o)u.set('o',A.o[0]);history.replaceState(null,'',u.toString()?'?'+u:location.pathname)}}
function pick(d){{A.e=d;A.l='';A.o=null;var c=d[4];
 $('step2').innerHTML='<fieldset><legend>2. '+(c?'Do you already love '+E(c)+'?':'Do you already own something in this style and love it?')+'</legend>'+[['y','Yes, I already love that'],['u','Not sure'],['n','No']].map(function(o){{return '<button type="button" class="opt" data-l="'+o[0]+'">'+o[1]+'</button>'}}).join('')+'</fieldset>';
 $('step3').innerHTML='<fieldset><legend>3. Optional: one fragrance you own and love</legend><input id="q2" placeholder="Your current favorite" autocomplete="off" aria-label="A fragrance you love"><div class="sug" id="s2"></div><p id="o2"></p></fieldset>';
 $('step2').onclick=function(e){{var b=e.target.closest('.opt');if(!b)return;A.l=b.dataset.l;go()}};
 sug($('q2'),$('s2'),d[0],function(o){{A.o=o;go()}});
 $('o2').onclick=function(e){{if(e.target.dataset.x){{A.o=null;$('q2').value='';go()}}}};go()}}
function go(){{sync();document.querySelectorAll('#step2 .opt').forEach(function(b){{b.classList.toggle('on',b.dataset.l===A.l)}});
 $('o2')&&($('o2').innerHTML=A.o?'<button type="button" class="tag" data-x="1">'+E(A.o[1])+' &times;</button>':'');
 var d=A.e;if(!d||!A.l){{$('out').innerHTML='';return}}
 var why=[],shared=[],fair=false;
 if(d[3])why.push('Our verdict: '+E(d[3]));else why.push('We have not written a full verdict on this one yet, so we default to sample first.');
 if(A.o&&d[12].length&&A.o[12].length){{shared=d[12].filter(function(n){{return A.o[12].indexOf(n)>=0}});
  why.push(shared.length?'It shares '+shared.length+' listed note'+(shared.length>1?'s':'')+' with '+E(A.o[1])+': '+E(shared.slice(0,6).join(', '))+'.':'It shares no listed notes with '+E(A.o[1])+', so your favorite is no guide here.')}}
 if(A.l==='y'&&d[3]&&!d[6]&&!(A.o&&!shared.length))fair=true;
 if(A.l==='y'&&d[6])why.push('Even fans of the style split on this one, which is why our answer is "not blind".');
 if(A.l==='u')why.push('Not sure is the answer a sample exists for.');
 if(A.l==='n')why.push('The verdict hinges on a style you do not already love. That is the classic expensive mistake.');
 if(!d[8])why.push('No sample was in stock when we checked, so read the guide before you commit.');
 var sp=d[9]&&(d[9].match(/\\$([\\d.]+)/)||[])[1],bp=d[11]&&(d[11].match(/\\$([\\d.]+)/)||[])[1];
 if(sp&&bp)why.push('The sample costs about '+Math.max(1,Math.round(100*sp/bp))+'% of the bottle.');
 var head=d[7]&&fair?'Yes. One of the few we call a safe blind buy.':fair?'Fair blind buy, for you.':'Sample first.';
 var pill=fair?'Blind buy':'Sample first';
 var btn=function(h,l,ghost){{return h?'<a class="btn'+(ghost?' ghost':'')+'" rel="sponsored nofollow noopener" data-go="1" href="'+h+'">'+E(l)+'</a>':''}};
 var b=fair?btn(d[10],'Buy the bottle: '+(d[11]||''),0)+btn(d[8],'Or sample it: '+(d[9]||''),1):btn(d[8],'Sample it: '+(d[9]||''),0)+btn(d[10],'Already sure? '+(d[11]||''),1);
 var links=[d[5]?'<a href="'+d[5]+'">Full verdict</a>':'','<a href="/scents/'+d[0]+'/">Prices and notes</a>'].concat(d[13].slice(0,3).map(function(c){{var p=c.replace(/^\\/compare\\//,'').replace(/\\/$/,'').split('-vs-'),x=p[0]===d[0]?p[1]:p[0],o=D.find(function(y){{return y[0]===x}});return o?'<a href="'+c+'">vs '+E(o[1])+'</a>':''}})).filter(Boolean).join(' &middot; ');
 $('out').innerHTML='<div class="res"><span class="pill">'+pill+'</span><h2>'+head+'</h2><p class="muted" style="margin-top:0">'+E(d[1])+', '+E(d[2])+'</p><ul class="why">'+why.map(function(w){{return '<li>'+w+'</li>'}}).join('')+'</ul>'+b+'<p style="font-size:14px">'+links+'</p><p class="muted" style="font-size:13px">Shop links may earn us a small commission, which never changes the answer.</p></div>'}}
document.addEventListener('click',function(e){{var a=e.target.closest('a[data-go]');if(a){{try{{if(!sessionStorage.getItem('bbg_src'))sessionStorage.setItem('bbg_src','checker')}}catch(x){{}}}}}});
fetch('/data/check.json').then(function(r){{return r.json()}}).then(function(d){{D=d;sug($('q1'),$('s1'),null,pick);
 var s=D.find(function(x){{return x[0]===Q.get('s')}});if(s){{$('q1').value=s[1];pick(s);var l=Q.get('l');if(/^[yun]$/.test(l||''))A.l=l;var o=D.find(function(x){{return x[0]===Q.get('o')}});if(o){{A.o=o;$('q2').value=o[1]}}go()}}}});
}})();</script></main>'''

page = (meta_sub(head) + '<script type="application/ld+json">' + json.dumps(ld, separators=(',', ':')) + '</script>' + CSS +
        '</head><body>' + hdr.split('<body>', 1)[-1] + BODY + foot)
os.makedirs(os.path.join(ROOT, 'check'), exist_ok=True)
with open(os.path.join(ROOT, 'check', 'index.html'), 'w', encoding='utf-8') as f:
    f.write(page)

# ---- entry links (idempotent)
LINK = (f'{MARK}<p class="card" style="font:16px var(--sans)"><strong>Eyeing a bottle?</strong> '
        f'<a href="/check/">Check if it is a safe blind buy for you</a>: three questions, free, no email.</p>{MARK}')


def inject(rel, anchor_re, guide_slug=None):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return False
    h = rd(p)
    h = re.sub(re.escape(MARK) + '.*?' + re.escape(MARK), '', h, flags=re.S)
    link = LINK if not guide_slug else LINK.replace('/check/', f'/check/?s={guide_slug}')
    m = re.search(anchor_re, h, re.S)
    if not m:
        return False
    h = h[:m.end()] + link + h[m.end():]
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h)
    return True


done = [inject('guides/safe-blind-buy-perfumes/index.html', r'<p class="verdict">.*?</p>'),
        inject('find/index.html', r'<h1[^>]*>.*?</h1>'),
        inject('index.html', r'</h1>(\s*<p[^>]*>.*?</p>)?')]
# each single-scent worth-it guide links to the checker pre-filled with its scent
for slug, v in verdicts.items():
    done.append(inject(v['g'].strip('/') + '/index.html', r'<p class="verdict">.*?</p>', slug))

# ---- sitemap
sp = os.path.join(ROOT, 'sitemap.xml')
if os.path.isfile(sp):
    sm = rd(sp)
    if URL not in sm:
        sm = sm.replace('</urlset>', f'<url><loc>{URL}</loc></url></urlset>')
        with open(sp, 'w', encoding='utf-8') as f:
            f.write(sm)

print(f'check_tool: {len(rows)} scents, {n_verdicts} with verdicts, {sum(done)} pages linked')
