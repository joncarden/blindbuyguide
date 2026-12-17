# Insert "Smells in the same family" section + FAQ into three worth-it guides.
import sys,re,os
d=sys.argv[1]
INTRO="Built from the note lists, not our noses: each pick shares something specific with {name} and changes something else. All are luxury originals, and every price is the smallest in-stock sample we found on Dec 14, 2026."
S={
'is-replica-by-the-fireplace-edt-worth-it':dict(name='By the Fireplace',head="If you like the idea of By the Fireplace: 4 to sample alongside it",rows=[
 ("Closest in mood","[Tom Ford Tobacco Vanille](/guides/is-tom-ford-tobacco-vanille-edp-worth-it/)","Vanilla, warm spice, a woody base","Swaps chestnut and campfire smoke for tobacco leaf, cacao and dried fruit","$6.99 (1 ml, Scent Split)"),
 ("Same house, no campfire","[Replica Jazz Club](/guides/is-replica-jazz-club-edt-worth-it/)","Vanilla, pink pepper, the Replica line","Trades clove and smoke for rum, tobacco leaf, vetiver and styrax","$3.97 (0.75 ml, MicroPerfumes)"),
 ("Sweeter","[Kilian Angels' Share](/guides/is-angels-share-edp-worth-it/)","Vanilla and a warm spice (cinnamon, not clove)","Swaps chestnut and smoke for cognac, praline and oak","$6.99 (1 ml, Scent Split)"),
 ("Darker, more resin","[PdM Herod](/guides/is-herod-edp-worth-it/)","Spice, vanilla, woods","Adds tobacco, frankincense and osmanthus; no chestnut","$4.97 (0.75 ml, MicroPerfumes)"),
 ],cmp="Side by side: [By the Fireplace vs Tobacco Vanille](/compare/tom-ford-tobacco-vanille-edp-vs-replica-by-the-fireplace-edt/) and [By the Fireplace vs Jazz Club](/compare/replica-by-the-fireplace-edt-vs-replica-jazz-club-edt/).",
 close="Want the original, not a cousin? The smallest buy-in is $3.97 for 0.75 ml at MicroPerfumes. Order it with one of these and wear them on alternate days.",
 faq=("What smells like By the Fireplace?","Going by the note lists: Tom Ford Tobacco Vanille is closest in mood (vanilla, spice, woods, no smoke), Replica Jazz Club is the same house without the campfire, Kilian Angels' Share is sweeter, and Parfums de Marly Herod is darker. Samples from $3.97, checked Dec 14, 2026.")),
'is-tom-ford-oud-wood-worth-it':dict(name='Oud Wood',head="If you like the idea of Oud Wood: 4 to sample alongside it",rows=[
 ("Louder oud","[Initio Oud for Greatness](/guides/is-oud-for-greatness-worth-it/)","Oud at the center","Swaps the creamy sandalwood, tonka and vanilla for saffron, nutmeg, lavender and patchouli","$5.97 (0.75 ml, MicroPerfumes)"),
 ("Same house, sweeter","[Tom Ford Tobacco Vanille](/guides/is-tom-ford-tobacco-vanille-edp-worth-it/)","Vanilla, tonka, spice, Tom Ford's Private Blend","Trades oud for tobacco leaf, cacao and dried fruit","$6.99 (1 ml, Scent Split)"),
 ("Brighter","[Creed Royal Oud](/guides/is-creed-royal-oud-edp-worth-it/)","Cardamom and oud","Adds grapefruit, angelica and incense over cedar","$8.99 (1 ml, Fragrances Line)"),
 ("The rose route","[MFK Oud Satin Mood](/guides/is-oud-satin-mood-edp-worth-it/)","Oud, vanilla, amber","Adds rose, violet and benzoin, so it reads plusher and more floral","$8.97 (0.75 ml, MicroPerfumes)"),
 ],cmp="Side by side: [Oud Wood vs Oud for Greatness](/compare/tom-ford-oud-wood-vs-oud-for-greatness/) and [Oud Wood vs Tobacco Vanille](/compare/tom-ford-oud-wood-vs-tom-ford-tobacco-vanille-edp/).",
 close="Want the original, not a cousin? The smallest buy-in is $6.97 for 0.75 ml at MicroPerfumes. Order it with one of these and wear them on alternate days.",
 faq=("What smells like Tom Ford Oud Wood?","Going by the note lists: Initio Oud for Greatness is the louder oud, Tobacco Vanille is the sweeter Tom Ford, Creed Royal Oud is brighter, and MFK Oud Satin Mood takes the rose route. Samples from $5.97, checked Dec 14, 2026.")),
'is-oud-for-greatness-worth-it':dict(name='Oud for Greatness',head="If you like the idea of Oud for Greatness: 4 to sample alongside it",rows=[
 ("Softer","[Tom Ford Oud Wood](/guides/is-tom-ford-oud-wood-worth-it/)","Oud at the center","Swaps saffron and lavender for cardamom, rosewood, sandalwood and vanilla","$6.97 (0.75 ml, MicroPerfumes)"),
 ("Same house, brighter","[Initio Oud for Happiness](/guides/is-oud-for-happiness-edp-worth-it/)","Initio's oud","Adds bergamot, ginger, licorice and vanilla","$6.99 (1 ml, Scent Split)"),
 ("Plusher","[MFK Oud Velvet Mood](/guides/is-mfk-oud-velvet-mood-extrait-worth-it/)","Saffron and oud","Adds peach, jasmine and leather","$12.99 (1 ml, Fragrances Line)"),
 ("Darker","[Tom Ford Noir de Noir](/guides/is-tom-ford-noir-de-noir-edp-worth-it/)","Saffron, oud, patchouli","Adds black rose, truffle, vanilla and treemoss","$7.99 (1 ml, Fragrances Line)"),
 ],cmp="Side by side: [Oud Wood vs Oud for Greatness](/compare/tom-ford-oud-wood-vs-oud-for-greatness/).",
 close="Want the original, not a cousin? The smallest buy-in is $5.97 for 0.75 ml at MicroPerfumes. Order it with one of these and wear them on alternate days.",
 faq=("What smells like Oud for Greatness?","Going by the note lists: Tom Ford Oud Wood is the softer oud, Initio Oud for Happiness is the brighter one from the same house, MFK Oud Velvet Mood is plusher, and Tom Ford Noir de Noir is darker. Samples from $5.97, checked Dec 14, 2026.")),
}
for slug,c in S.items():
    p=os.path.join(d,slug+'.md'); t=open(p).read()
    if '4 to sample alongside it' in t: print('skip',slug); continue
    rows="\n".join(f"| **{a}:** {b} | {k} | {ch} | {pr} |" for a,b,k,ch,pr in c['rows'])
    sec=f"## {c['head']}\n\n{INTRO.format(name=c['name'])}\n\n| Pick | What it keeps | What it changes | Sample from |\n| --- | --- | --- | --- |\n{rows}\n\n{c['cmp']}\n\n{c['close']}\n\n"
    assert '\n## Keep reading' in t, slug
    t=t.replace('\n## Keep reading','\n'+sec+'## Keep reading',1)
    q,a=c['faq']
    m=re.search(r'\npublished:',t); assert m
    t=t[:m.start()]+f'\n  - q: "{q}"\n    a: "{a}"'+t[m.start():]
    open(p,'w').write(t); print('ok',slug)
