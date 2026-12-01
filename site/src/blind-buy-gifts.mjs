// December hub: "blind-buy-safe" fragrance gifts grouped fresh to warm (2026-12-01).
// Data: content/gift-guide/blind-buy-safe-<year>.json (picks, groups, wearer-reported longevity/trail).
// Prices are live from the library (primary sample + lowest in-stock bottle); a pick with no live sample is skipped.
import fs from 'fs';
export function blindBuyGifts({bySlug,bottle,page,write,esc,aff,money,fmtDate,BASE,cfg,urls,contentDir,loadWearers}){
  const dir=contentDir+'gift-guide/'; if(!fs.existsSync(dir)) return 0;
  const f=fs.readdirSync(dir).filter(x=>/^blind-buy-safe-\d{4}\.json$/.test(x)).sort().pop(); if(!f) return 0;
  const G=JSON.parse(fs.readFileSync(dir+f,'utf8')); const P=`/gift-guide/${G.slug}/`;
  const LV={low:'Mostly agreed',medium:'Some split'};
  const dates=[]; let n=0;
  const card=p=>{ const s=bySlug[p.slug]; if(!s||!s.primarySample) return ''; const c=s.primarySample; n++; if(c.checked) dates.push(c.checked);
    const b=s.prices.length?s.prices.reduce((a,x)=>a.price<=x.price?a:x):null;
    const w=loadWearers?loadWearers(s.slug):null; const lv=w&&w.divisiveness&&LV[w.divisiveness.level];
    const house=String(s.house).split(' (')[0];
    return `<article class="bbg-c"><a class="bbg-b" href="${BASE}/scents/${s.slug}/">${bottle(s,'sm')}</a><div>
<p class="bbg-h">${esc(house)}${lv?` · ${esc(lv)}`:''}</p><h3><a href="${BASE}/scents/${s.slug}/">${esc(s.name)}</a></h3><p class="bbg-w">${esc(p.why)}</p>
<dl class="bbg-s"><div><dt>Longevity</dt><dd>${esc(p.longevity)}</dd></div><div><dt>Trail</dt><dd>${esc(p.trail)}</dd></div></dl>
${c.url&&c.url!=='#'?`<a class="btn" rel="sponsored nofollow noopener" href="${esc(aff(c.url))}">Try the sample first: ${money(c.price)} for ${c.size_ml} ml</a>`:''}
<p class="bbg-p">Sample at ${esc(c.retailer)}${b?` · bottle from ${money(b.price)} for ${b.size_ml} ml (${esc(b.retailer)})`:''}</p></div></article>`; };
  const secs=G.groups.map(g=>{ const cards=g.picks.map(card).filter(Boolean); return cards.length?`<section class="bbg-g" id="${esc(g.id)}"><h2>${esc(g.title)}</h2><p class="bbg-n">${esc(g.note)}</p><div class="bbg-grid">${cards.join('')}</div></section>`:''; }).join('');
  const asOf=dates.sort().at(-1);
  const toc=G.groups.map(g=>`<a href="#${esc(g.id)}">${esc(g.title)}</a>`).join('');
  const css=`<style>.bbg-toc{display:flex;flex-wrap:wrap;gap:8px 18px;font:14px var(--sans);margin:0 0 1.4em}.bbg-safe{border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--card);padding:14px 18px;margin:0 0 1.6em}.bbg-safe p{margin:.2em 0}
.bbg-n{color:var(--muted);margin:-.3em 0 1em}.bbg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.bbg-c{display:grid;grid-template-columns:84px 1fr;gap:14px;border:1px solid var(--line);background:var(--card);padding:14px 16px}
.bbg-b .bottle{margin:0;width:84px;height:auto}.bbg-h{font:11px var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin:0 0 2px}.bbg-c h3{font:500 1.3em/1.15 var(--serif);margin:0 0 4px}.bbg-w{margin:0 0 8px;font-size:.95em}
.bbg-s{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 10px}.bbg-s dt{font:11px var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}.bbg-s dd{margin:0;font-size:.9em;line-height:1.4}.bbg-p{font:13px var(--sans);color:var(--muted);margin:6px 0 0}
@media(max-width:760px){.bbg-grid{grid-template-columns:1fr}.bbg-c{grid-template-columns:64px 1fr}.bbg-b .bottle{width:64px}}</style>`;
  const body=`${css}<div class="prose" style="max-width:none"><p class="eyebrow">Gift guide · ${G.year}</p><h1>${esc(G.h1)}</h1><p class="lede">${esc(G.dek)}</p>
<p class="verdict"><strong>Short answer:</strong> ${esc(G.answer)}</p>
<div class="bbg-safe"><p><strong>The safest gift of all.</strong> ${esc(G.safest)}</p>${G.safest_links.map(([t,u])=>`<p><a href="${BASE}${esc(u)}">${esc(t)} &rarr;</a></p>`).join('')}</div>
<nav class="bbg-toc" aria-label="Styles">${toc}</nav>${secs}
<p class="muted" style="font-size:14px;margin-top:1.6em">${esc(G.method)}${asOf?` Sample prices checked ${esc(fmtDate(asOf))}.`:''} More ideas by recipient in <a href="${BASE}/gift-guide/">the ${G.year} gift guide</a>; the stricter list is <a href="${BASE}/guides/safe-blind-buy-perfumes/">safe blind buy perfumes</a>.</p></div>`;
  const ld=[{"@context":"https://schema.org","@type":"Article",headline:G.title,description:G.answer,datePublished:G.published,dateModified:asOf||G.published},
    {"@context":"https://schema.org","@type":"ItemList",name:G.title,itemListElement:G.groups.flatMap(g=>g.picks).filter(p=>bySlug[p.slug]&&bySlug[p.slug].primarySample).map((p,i)=>({"@type":"ListItem",position:i+1,name:bySlug[p.slug].name,url:`${cfg.domain}/scents/${p.slug}/`}))}];
  const t=G.seo_title.length+cfg.brand.length+3<=60?`${G.seo_title} | ${cfg.brand}`:G.seo_title;
  write(P.slice(1)+'index.html',page({title:t,desc:`${G.answer.split('. ')[0]}. ${n} lower-risk picks from fresh to warm, with wearer-reported longevity and live sample prices.`.slice(0,300),path:P,ld,body}));
  urls.push(P); return n; }
