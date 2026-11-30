import re,glob,html,sys
W=sys.argv[1]
fm=lambda x:('$%d'%x) if x==int(x) else '$%.2f'%x
for f in sorted(glob.glob(W+'/content/comparisons/*.md')):
    s=open(f).read(); slug=re.search(r'^slug: (.*)$',s,re.M).group(1).strip().strip('"')
    h=open(f'{W}/after/compare/{slug}/index.html').read()
    m=re.search(r'Smallest sample</th><td>(.*?)</td><td>(.*?)</td>',h)
    vals=[re.match(r'\$([0-9.,]+)',html.unescape(x)) for x in m.groups()]
    if not all(vals): print('NOSAMPLE',slug,m.groups()); continue
    a,b=[float(v.group(1)) for v in vals]; o=s
    s=re.sub(r'(A 1 ml of each|The smallest sample of each) costs \$[0-9.,]+ together\.',f'The smallest sample of each costs {fm(round(a+b,2))} together (checked Nov 30, 2026).',s)
    s=re.sub(r'Smallest samples: \$[0-9.,]+ and \$[0-9.,]+, checked Nov \d+, 2026\.',f'Smallest samples: {fm(a)} and {fm(b)}, checked Nov 30, 2026.',s)
    s=s.replace('sample both, starting at $7.99 for 1 ml of Another 13.',f'sample both, starting at {fm(min(a,b))} for 0.75 ml.') if 'santal' in slug else s
    s=s.replace('Prices checked Nov 14, 2026.','Prices checked Nov 30, 2026.')
    s=re.sub(r'^prices_as_of: .*$','prices_as_of: 2026-11-30',s,flags=re.M)
    if s!=o: open(f,'w').write(s); print('upd',slug,fm(a),fm(b))
