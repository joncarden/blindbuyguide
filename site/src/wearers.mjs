// "What wearers say": our own summary of community consensus (Reddit, Basenotes, Fragrantica).
// Data: /mnt/project-files/content/community/<slug>.json (see content/community/README.md).
// Used by build.redesign.mjs and by the one-off patch script for the pilot PR.
import fs from 'fs';
const esc = s => String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const DIR = (process.env.CONTENT||'/mnt/project-files/content/')+'community/';
export function loadWearers(slug){ try{ const d=JSON.parse(fs.readFileSync(DIR+slug+'.json','utf8')); return d&&((d.headline&&d.comment_count>0)||(d.reddit&&d.reddit.answer))?d:null; }catch{ return null; } }
export const wearersCss = `/* what wearers say */
.ws-lede{font:500 1.45em/1.25 var(--serif);margin:.1em 0 .8em;max-width:34em}
.ws-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:0}.ws-grid div{background:var(--card);border:1px solid var(--line);padding:14px 16px}.ws-grid dt{font:11px var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}.ws-grid dd{margin:0;font-size:.95em;line-height:1.5}
.ws-row{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:12px;margin-top:12px}.ws-row>div{border:1px solid var(--line);padding:14px 16px}.ws-row b{display:block;font:11px var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
.ws-row ul{margin:0;padding-left:1.1em;font-size:.95em;line-height:1.5}.ws-row li{margin:.15em 0}
.ws-meter{display:flex;gap:5px;margin:2px 0 8px}.ws-meter i{flex:1;height:6px;background:var(--line)}.ws-meter i.on{background:var(--accent)}.ws-lvl{font:500 1.3em/1.1 var(--serif);margin:0 0 4px}.ws-row p{margin:0;font-size:.95em;line-height:1.5}
.ws-src{font:13px/1.55 var(--sans);color:var(--muted);margin:14px 0 0}.ws-src summary{cursor:pointer;color:var(--accent);display:inline}.ws-src ul{margin:6px 0 0;padding-left:1.1em}.ws-src a{color:var(--muted)}
@media(max-width:760px){.ws-grid,.ws-row{grid-template-columns:1fr}.ws-lede{font-size:1.25em}}`;
const SITES = d => { const c=d.coverage||{}; const n=[['reddit','Reddit'],['basenotes','Basenotes'],['fragrantica','Fragrantica'],['tiktok','TikTok'],['other','other forums']].filter(([k])=>c[k]>0).map(([,v])=>v);
  return n.length>1 ? n.slice(0,-1).join(', ')+' and '+n.at(-1) : (n[0]||'fragrance forums'); };
const LV = {low:['Low',1,'Mostly agreed'],medium:['Medium',2,'Split'],high:['High',3,'Love it or hate it']};
export function wearersSection(d){ if(!d||!d.headline) return '';
  const cell=(k,v)=>v?`<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`:'';
  const lv=LV[(d.divisiveness&&d.divisiveness.level)||'']||null;
  const comp=(d.complaints||[]).filter(Boolean);
  const src=(d.sources||[]).filter(s=>s&&s.url&&!/montagne|dupe|clone|inspired/i.test(s.url+' '+(s.title||'')+' '+(s.site||'')));
  return `<section class="ws" id="what-wearers-say"><h2>What wearers say</h2>
<p class="ws-lede">${esc(d.headline)}</p>
<dl class="ws-grid">${cell('Longevity',d.longevity)}${cell('Projection',d.projection)}${cell('Compliments',d.compliments)}${cell('Best worn',d.suits)}</dl>
${comp.length||lv?`<div class="ws-row">${comp.length?`<div><b>The common complaints</b><ul>${comp.map(c=>`<li>${esc(c)}</li>`).join('')}</ul></div>`:''}${lv?`<div><b>How divisive</b><div class="ws-meter" aria-hidden="true">${[1,2,3].map(i=>`<i${i<=lv[1]?' class="on"':''}></i>`).join('')}</div><p class="ws-lvl">${lv[0]}: ${lv[2].toLowerCase()}</p>${d.divisiveness.note?`<p>${esc(d.divisiveness.note)}</p>`:''}</div>`:''}</div>`:''}
<div class="ws-src">Our summary of ${d.comment_count} wearer comments and reviews on ${SITES(d)}, checked ${esc(d.checked||'')}. We report what wearers say; we haven't worn it ourselves.${src.length?` <details><summary>Sources</summary><ul>${src.map(s=>`<li><a href="${esc(s.url)}" rel="nofollow noopener">${esc(s.site||'')}${s.title?': '+esc(s.title):''}</a></li>`).join('')}</ul></details>`:''}</div></section>`; }

// "What Reddit says": blind-buy consensus from Reddit threads we read (d.reddit in the community file).
// Counts are comments that took a side in the threads listed; nothing is extrapolated.
export function redditSection(d,cta=''){ const r=d&&d.reddit; if(!r||!r.answer) return '';
  const th=(r.threads||[]).map(i=>(d.sources||[])[i]).filter(s=>s&&s.url);
  const n=r.took_a_side||0, sf=r.sample_first||0, pct=n?Math.round(sf/n*100):0;
  const comp=(d.complaints||[]).filter(Boolean), pr=(r.praise||[]).filter(Boolean);
  const read=th.reduce((a,s)=>a+(s.comments_read||0),0);
  return `<style>.rs{border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--card);padding:18px 20px;margin:22px 0}.rs h2{margin-top:0} .rs-a{font:500 1.35em/1.25 var(--serif);margin:.1em 0 .7em}.rs-bar{display:flex;height:10px;background:var(--line);margin:4px 0 6px}.rs-bar i{display:block;background:var(--accent)} .rs-n{font:14px var(--sans);margin:0 0 4px}.rs-n b{font-weight:600}.rs-note{font:13px/1.5 var(--sans);color:var(--muted);margin:0 0 12px} .rs-cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.rs-cols b{display:block;font:11px var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}.rs-cols ul{margin:0;padding-left:1.1em;font-size:.95em;line-height:1.5} .rs-adv{margin:12px 0 0;font-size:.95em}.rs .ws-src{margin-top:10px} @media(max-width:760px){.rs-cols{grid-template-columns:1fr}.rs{padding:16px}}</style><section class="rs" id="what-reddit-says"><h2>${esc(r.question||'Safe blind buy? What Reddit says')}</h2>
<p class="rs-a">${esc(r.answer)}</p>
${n?`<p class="rs-n"><b>${sf} of ${n}</b> commenters who took a side said sample first (${pct}%).</p><div class="rs-bar" role="img" aria-label="${sf} of ${n} said sample first"><i style="width:${pct}%"></i></div>${r.tally_note?`<p class="rs-note">${esc(r.tally_note)}</p>`:''}`:''}
${comp.length||pr.length?`<div class="rs-cols">${pr.length?`<div><b>What fans say</b><ul>${pr.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''}${comp.length?`<div><b>The common complaints</b><ul>${comp.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''}</div>`:''}
${r.advice?`<p class="rs-adv">${esc(r.advice)}</p>`:''}${cta?`<p class="rs-adv">${cta}</p>`:''}
<div class="ws-src">Our tally of ${read} comments in ${th.length} Reddit thread${th.length===1?'':'s'}, read ${esc(d.checked||'')}. We report what commenters say; we haven't worn it ourselves.${th.length?` <details><summary>Threads</summary><ul>${th.map(s=>`<li><a href="${esc(s.url)}" rel="nofollow noopener">${esc(s.site||'')}${s.title?': '+esc(s.title):''}</a></li>`).join('')}</ul></details>`:''}</div></section>`; }
