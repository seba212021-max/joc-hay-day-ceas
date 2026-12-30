"""Animalele fermei. Fiecare funcție primește faza (0..1) și starea: idle, walk, eat, ready, happy. Privesc spre +x."""
from kit import *
S = lambda t, k=1, p=0: math.sin(2 * math.pi * (t * k + p))
STATES = ('idle', 'walk', 'eat', 'ready', 'happy')

def pose(t, st):
    """Mișcările comune: (săritură, turtire, aplecarea capului, pas)."""
    if st == 'idle': return 0, 1 + .025 * S(t), .04 * S(t, 1, .2), 0
    if st == 'walk': return .03 * abs(S(t)), 1 + .03 * S(t, 2), .05 * S(t, 2), S(t)
    if st == 'eat': return 0, 1 + .015 * S(t, 2), -.9 - .16 * S(t, 2), 0
    if st == 'ready': return .012 * abs(S(t)), 1 + .035 * S(t, 2), .12 + .05 * S(t), 0
    j = max(0, S(t)); return .2 * j, 1 + (.1 * j if S(t) > 0 else .16 * S(t)), .18 * j, 0

def eyes(x, y, z, r=.024, happy=False):
    for s in (1, -1):
        if happy: tube('negru', [(x, s * y - r, z - r * .4), (x + .006, s * y, z + r * .7), (x, s * y + r, z - r * .4)], r * .3)
        else: ball('negru', r, (x, s * y, z), (.7, 1, 1.15)); ball('alb', r * .34, (x + r * .6, s * y - r * .2, z + r * .45))

def rig(head_at, pitch, objs):
    """Rotește capul în jurul gâtului."""
    p = Vector(head_at); e = group([], p); e.rotation_euler = (0, -pitch, 0)
    for o in objs:
        if o.parent is None: o.parent = e; o.location = o.location - p
    return e

def body_group(rec, j, sq):
    g = rec.group(); g.location.z = j; w = 1 / math.sqrt(sq); g.scale = (w, w, sq); return g

def hen(t, st):
    j, sq, pitch, step = pose(t, st); w = mat('#fff2dd', sss=.1)
    with Rec() as r:
        blob(w, [(0, 0, .26, .24, .19, .2), (.12, 0, .36, .14, .14, .16), (-.2, 0, .38, .13, .1, .14)], .02)
        for i in range(3): leaf('#f0d3a4', .2, .05, (-.25, (i - 1) * .06, .4), (0, -.5 - .1 * i, 0), .2)
        flap = (.9 * abs(S(t, 2)) if st == 'happy' else .05 * S(t))
        for s in (1, -1): ball('#f0d3a4', .13, (-.02, s * .175, .29), (1.15, .34, .8), (s * -flap, 0, 0))
        with Rec() as h:
            blob(w, [(.17, 0, .55, .115, .112, .12), (.14, 0, .45, .1, .1, .12)], .018, 5); eyes(.255, .062, .575, .022, st == 'happy')
            cyl('portocaliu', .036, .085, (.268, 0, .54), (0, math.pi / 2, 0), r2=.005, bevel=0)
            for x, z, q in ((.225, .655, .034), (.165, .69, .042), (.1, .665, .034)): ball('rosu', q, (x, 0, z), (1, .7, 1.15))
            ball('rosu', .028, (.272, 0, .485), (.7, .8, 1.3))
            # basmaua cu picățele, semnul găinilor de aici
            ball('#3f7fc4', .128, (.135, 0, .572), (.9, 1.02, 1.02)); ball(w, .118, (.178, 0, .552), (1, 1.0, 1.05))
            for a, b in ((.6, .6), (-.6, .6), (0, 1.0), (1.2, .2), (-1.2, .2), (.0, .3)): ball('alb', .014, (.135 - .112 * math.cos(b) * math.cos(a), .128 * math.cos(b) * math.sin(a), .572 + .128 * math.sin(b)))
            for q in (1, -1): ball('#2f69ab', .03, (.16, q * .035, .455), (.7, 1.2, .7), (q * .5, 0, 0))
        rig((.12, 0, .4), pitch, h.o)
    body_group(r, j, sq)
    for s in (1, -1):
        d = .07 * step * s; tube('portocaliu', [(0, s * .075, .14 + j), (d * .5, s * .075, .06 + j * .8), (d, s * .075, .012 + j * .8)], .015)
        for a in (-.5, 0, .5): tube('portocaliu', [(d, s * .075, .012 + j * .8), (d + .06 * math.cos(a), s * .075 + .06 * math.sin(a), .01 + j * .8)], .012, .006)
    if st == 'ready':
        for x, y in ((-.18, .27), (-.02, .33)): ball('#fbe3c0', .072, (x, y, .066), (1, 1, 1.25), (.3, .2, 0))

def legs(c, hoof, xs, ys, h, step, r=.05, j=0):
    for k, (x, y) in enumerate([(a, b * q) for a in xs for q in (1, -1) for b in (ys,)]):
        d = .09 * step * (1 if k in (0, 3) else -1); tube(c, [(x, y, h + .12 + j * 1.05), (x + d * .4, y, h * .5 + j), (x + d, y, .05 + j)], r, r * .85); cyl(hoof, r * 1.02, .055, (x + d, y, j), bevel=.015)

def snout_face(x, y, z, r, st): eyes(x, y, z, r, st == 'happy')

def cow(t, st):
    j, sq, pitch, step = pose(t, st); j *= .6; w = mat('#fff6e9', sss=.06); br = '#b8683a'
    with Rec() as r:
        blob(w, [(0, 0, .48, .42, .25, .25), (-.2, 0, .5, .24, .25, .25), (.24, 0, .52, .2, .22, .23)], .03, 8)
        for x, y, z, a in ((-.12, .2, .56, .17), (.2, .17, .46, .12), (-.28, -.14, .62, .16), (.05, -.2, .5, .15), (-.34, .16, .42, .1)): ball(br, a, (x, y * .9, z), (1.05, .5, .9))
        ball('roz', .1, (-.16, 0, .25), (1.2, 1, .7)); tube(w, [(-.42, 0, .62), (-.52, .02, .5), (-.5 + .03 * S(t), .06 * S(t), .3)], .022, .016); ball(br, .05, (-.5 + .03 * S(t), .06 * S(t), .27), (1, 1, 1.4))
        with Rec() as h:
            blob(w, [(.46, 0, .76, .15, .15, .16), (.56, 0, .69, .11, .12, .1)], .026, 5); ball(br, .13, (.42, .06, .86), (.8, .7, .6)); ball('roz', .115, (.6, 0, .665), (.75, 1.12, .74))
            for s in (1, -1): ball('roz2', .018, (.685, s * .045, .69)); ball(br, .075, (.41, s * .2, .81), (.55, 1.25, .6), (s * -.35, 0, 0)); tube('crem', [(.41, s * .08, .88), (.41, s * .14, .95), (.44, s * .13, 1.02)], .03, .012)
            eyes(.585, .078, .79, .027, st == 'happy'); cyl('rosu', .165, .045, (.33, 0, .58), (0, 1.0, 0), bevel=.015); lathe('auriu', [(0, .1), (.03, .095), (.045, .03), (.06, 0), (0, 0)], (.46, 0, .47), seg=16)
            for a in range(5): ball('alb', .022, (.4 + .03 * math.cos(a * 1.257), .07 + .035 * math.sin(a * 1.257), .945)); 
            ball('galben', .018, (.4, .07, .955))
        rig((.3, 0, .62), pitch * .8, h.o)
    body_group(r, j, sq); legs(w, 'maro', (.24, -.24), .14, .3, step, .055, j)
    if st == 'ready':
        lathe('metal', [(0, 0), (.1, 0), (.115, .15), (.07, .2), (.07, .25), (.085, .26)], (.1, .42, 0)); ball('lapte', .066, (.1, .42, .25), (1, 1, .4))

def pig(t, st):
    j, sq, pitch, step = pose(t, st); p = mat('#f7b0b0', sss=.12); d = '#e98a92'
    with Rec() as r:
        blob(p, [(0, 0, .36, .36, .26, .25), (-.16, 0, .37, .22, .25, .24)], .03, 8); tube(p, [(-.36, 0, .42), (-.43, .04, .46), (-.44, -.02, .5), (-.4, 0, .53)], .018, .012)
        for a in (0, 1, 2): ball(d, .06, (-.05 - .12 * a, .235 - .03 * (a % 2), .42 - .06 * (a % 2)), (1, .3, .8))
        with Rec() as h:
            blob(p, [(.33, 0, .47, .19, .19, .185)], .028, 4); cyl(d, .085, .09, (.48, 0, .45), (0, math.pi / 2, 0), r2=.08, bevel=.03, scale=(1, 1.15, 1))
            for s in (1, -1): ball('#a94c5c', .016, (.572, s * .032, .455)); leaf(p, .17, .075, (.3, s * .11, .6), (s * -.35, .75, 0), .5)
            eyes(.475, .095, .54, .026, st == 'happy')
        rig((.18, 0, .4), pitch * .7, h.o); cyl('verde2', .2, .05, (.17, 0, .41), (0, 1.25, 0), bevel=.02, scale=(1, 1.0, 1)); leaf('verde2', .15, .07, (.33, .14, .3), (0, 2.6, .5), .2)
    body_group(r, j, sq); legs(p, '#8c4c4c', (.2, -.2), .14, .2, step, .058, j)
    if st == 'ready':
        cyl('lemn3', .13, .03, (.02, .42, 0)); 
        for k in range(3): ball('#c9584f', .075, (-.03 + .05 * k, .42, .06 + .02 * k), (.4, 1, .75)); ball('#ffd9cf', .06, (-.022 + .05 * k, .42, .07 + .02 * k), (.42, .85, .5))

def sheep(t, st):
    j, sq, pitch, step = pose(t, st); w = mat('#fdf6e8', .8, coat=0, sss=.1); f = '#5a4038'; full = st == 'ready'; k = 1.13 if full else 1
    with Rec() as r:
        rnd = random.Random(3); ps = [(0, 0, .42, .3 * k, .23 * k, .22 * k)]
        for i in range(26): a, b = rnd.random() * 6.28, rnd.uniform(-.7, 1.4); ps.append((.31 * k * math.cos(a) * math.cos(b), .22 * k * math.sin(a) * math.cos(b), .43 + .2 * k * math.sin(b), .1, .1, .1))
        blob(w, ps, .026, 2); ball(w, .07, (-.36, 0, .45))
        with Rec() as h:
            blob(f, [(.38, 0, .58, .12, .11, .13), (.45, 0, .53, .08, .08, .075)], .022, 4)
            for a in range(7): ball(w, .062, (.33 + .05 * math.cos(a), .075 * math.sin(a), .7))
            for s in (1, -1): ball(f, .06, (.34, s * .15, .6), (.5, 1.3, .55), (s * -.3, 0, 0))
            for s in (1, -1): ball('alb', .034, (.475, s * .058, .615), (.6, 1, 1.1))
            eyes(.49, .058, .612, .021, st == 'happy'); 
            # căciulița de cioban
            lathe('#3a2f33', [(0, 0), (.09, 0), (.085, .09), (.05, .15), (0, .16)], (.33, 0, .74), (0, .12, 0), seg=20)
        rig((.24, 0, .5), pitch * .85, h.o)
    body_group(r, j, sq); legs(f, '#2e2224', (.17, -.17), .12, .24, step, .04, j)

def goat(t, st):
    j, sq, pitch, step = pose(t, st); g = mat('#d9c3a5', sss=.05); d = '#8b6b4e'
    with Rec() as r:
        blob(g, [(0, 0, .46, .33, .18, .19), (-.16, 0, .47, .18, .18, .18), (.24, 0, .56, .13, .13, .17)], .026, 7); ball(d, .16, (-.1, 0, .56), (1.6, 1.0, .5)); leaf(d, .13, .05, (-.33, 0, .58), (0, -.5, 0), .3)
        with Rec() as h:
            blob(g, [(.34, 0, .76, .115, .105, .12), (.45, 0, .7, .08, .075, .07)], .022, 4)
            for s in (1, -1): tube('crem', [(.31, s * .05, .86), (.24, s * .075, .99), (.12, s * .09, 1.03), (.05, s * .1, .97)], .028, .01); ball(g, .06, (.3, s * .14, .78), (.45, 1.4, .5), (s * .3, 0, 0))
            eyes(.425, .066, .79, .023, st == 'happy'); leaf('alb', .14, .035, (.44, 0, .64), (0, math.pi - .1, 0), .1); ball('#5b3a35', .024, (.525, 0, .715), (.6, 1, .7))
        rig((.24, 0, .64), pitch, h.o); cyl('mov', .115, .04, (.225, 0, .6), (0, .75, 0), bevel=.015); lathe('auriu', [(0, .08), (.024, .075), (.036, .02), (.05, 0), (0, 0)], (.35, 0, .5), seg=16)
    body_group(r, j, sq); legs(g, '#4a3530', (.2, -.2), .1, .3, step, .038, j)
    if st == 'ready': lathe('#5fa8a0', [(0, 0), (.09, 0), (.12, .1), (.13, .16)], (.02, .36, 0)); ball('lapte', .115, (.02, .36, .15), (1, 1, .2))

ANIMALS = dict(gaina=(hen, .92), vaca=(cow, 1.0), porc=(pig, 1.0), oaie=(sheep, 1.0), capra=(goat, .98))

# ---------- prietenii și oamenii ----------
def hedgehog(t):
    ball('#6b4a3a', .17, (-.04, 0, .15), (1.15, 1, .85)); rnd = random.Random(2)
    for i in range(120):
        a, b = rnd.random() * 6.28, rnd.uniform(.0, 1.5); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        if d.x > .72: continue
        q = d.to_track_quat('Z', 'Y').to_euler(); cyl('#4a332b' if i % 3 else '#a98767', .012, .075, (-.04 + d.x * .18, d.y * .16, .15 + d.z * .135), q, r2=.001, bevel=0, seg=6)
    ball('#e8c9a0', .095, (.13, 0, .12), (1.15, .95, .9)); ball('negru', .024, (.245, 0, .13)); eyes(.19, .05, .165, .018)
    ball('rosu', .055, (-.06, .02, .335)); leaf('verde', .05, .02, (-.06, .02, .385), (0, .4, 0))
def cat(t):
    o = mat('#f0a04b', sss=.08); blob(o, [(0, 0, .17, .13, .12, .17), (.03, 0, .36, .115, .115, .105)], .02, 5)
    for s in (1, -1): cyl(o, .042, .09, (.02, s * .065, .42), (s * -.25, 0, 0), r2=.004, bevel=0); tube(o, [(.1, s * .06, .16), (.13, s * .06, .03)], .032); ball('roz', .016, (.05, s * .068, .445), (.5, 1, 1.4))
    tube(o, [(-.1, 0, .06), (-.26, .1, .06), (-.24, .22, .13), (-.18, .22, .2)], .032, .025); ball('alb', .045, (.12, 0, .33), (.6, 1.2, .8)); ball('#d9606b', .014, (.15, 0, .348)); eyes(.125, .048, .385, .019)
    for k in range(3): ball('#c56f28', .05, (-.07 + .012 * k, 0, .12 + .1 * k), (.9, 1.45, .3))
def dog(t):
    g = mat('#f3e3c8', sss=.06); blob(g, [(-.05, 0, .22, .21, .13, .13), (.16, 0, .4, .12, .115, .115), (.26, 0, .355, .07, .065, .055)], .022, 5); legs(g, '#c9a67d', (.08, -.18), .075, .16, 0, .038)
    for s in (1, -1): ball('#9a623a', .07, (.12, s * .125, .4), (.6, .5, 1.25), (s * .25, 0, 0))
    ball('#9a623a', .1, (-.12, .03, .3), (1.1, 1.0, .5)); ball('negru', .026, (.33, 0, .375)); eyes(.255, .052, .43, .019); tube(g, [(-.24, 0, .3), (-.32, 0, .4), (-.28, .03, .48)], .03, .018); cyl('rosu', .105, .035, (.075, 0, .3), (0, .6, 0), bevel=.012); ball('roz2', .03, (.3, .012, .31), (.8, .8, .4))
def donkey(t):
    g = mat('#9c9aa3', sss=.04); blob(g, [(0, 0, .44, .32, .18, .18), (.25, 0, .6, .12, .11, .17)], .026, 6); legs(g, '#4a4550', (.2, -.2), .1, .3, 0, .042); blob(g, [(.36, 0, .77, .12, .1, .11)], .022, 4); ball('#e9e3da', .1, (.47, 0, .72), (.95, .9, .8))
    for s in (1, -1): leaf(g, .26, .05, (.3, s * .06, .85), (s * -.25, -.1, 0), .15); ball('negru', .012, (.56, s * .035, .74))
    eyes(.44, .078, .81, .022); 
    for k in range(5): ball('#55505c', .045, (.31 - .05 * k, 0, .86 - .07 * k))
    box('rosu', (.3, .4, .03), (-.02, 0, .6), bevel=.015); 
    for q in (-1, 0, 1): box('galben', (.05, .41, .034), (-.02 + q * .09, 0, .599), bevel=.01)
    tube(g, [(-.31, 0, .5), (-.38, 0, .36), (-.37, .02, .26)], .018); ball('#55505c', .035, (-.37, .02, .22), (1, 1, 1.5))
PETS = dict(p_arici=hedgehog, p_motan=cat, p_catel=dog, p_magar=donkey)

def person(top, skirt, hair, hat=None, hatc='paie', skin='#f2c39b', apron=None, stache=False, scarf=None):
    """Oameni de lemn strunjit, ca niște figurine: corp-clopot, cap mare."""
    s = mat(skin, sss=.12); lathe(skirt, [(0, 0), (.15, 0), (.165, .05), (.12, .26), (.09, .3)]); lathe(top, [(.0, .25), (.12, .25), (.125, .34), (.085, .46), (.05, .5), (0, .5)])
    if apron: box(apron, (.03, .15, .2), (.135, 0, .06), (0, -.18, 0), .012); 
    if apron:
        for k in range(3): box('rosu', (.034, .15, .014), (.142 - .012 * k, 0, .08 + .055 * k), (0, -.18, 0), .004)
    for q in (1, -1): tube(top, [(0, q * .1, .44), (.05, q * .17, .36), (.1, q * .13, .3)], .04, .034); ball(s, .036, (.115, q * .12, .29))
    ball(s, .15, (.01, 0, .63), (1, 1, .97)); eyes(.172, .055, .64, .021); ball('#eda184', .026, (.182, 0, .6)); 
    for q in (1, -1): ball('#f09a8c', .026, (.15, q * .095, .59), (.5, 1, .7))
    ball(hair, .158, (-.022, 0, .665), (1, 1.02, .93)); ball(s, .147, (.028, 0, .62), (1, 1, .95))
    if stache:
        for q in (1, -1): ball(hair, .042, (.176, q * .036, .568), (.5, 1.2, .5), (q * .3, 0, 0))
    if scarf: ball(scarf, .168, (-.03, 0, .665), (1, 1.03, .98)); ball(s, .15, (.04, 0, .62), (1, .98, .95)); ball(scarf, .04, (.08, .02, .475), (1, 1.6, .7))
    if hat == 'paie': cyl(hatc, .23, .02, (-.01, 0, .73), (0, -.1, 0), bevel=.008); lathe(hatc, [(.13, 0), (.12, .09), (.06, .13), (0, .135)], (-.02, 0, .735), (0, -.1, 0)); cyl('rosu', .133, .03, (-.02, 0, .745), (0, -.1, 0), bevel=.005)
    if hat == 'clop': lathe(hatc, [(.0, 0), (.14, 0), (.13, .12), (.09, .2), (0, .21)], (-.02, 0, .73), (0, -.12, 0))
    if hat == 'sapca': ball(hatc, .16, (-.02, 0, .71), (1, 1, .6)); cyl(hatc, .09, .02, (.12, 0, .71), (0, .15, 0), bevel=.008)
PEOPLE = dict(ruja=lambda: person('#fdf5e6', '#4d3a55', '#cfc7c1', apron='#fdf0dd', scarf='#d8483a'), toader=lambda: person('#fdf5e6', '#6d5138', '#5a4334', 'clop', '#3a2f33', stache=True),
    lica=lambda: person('#6cb2d9', '#3e5f86', '#b4662f', 'paie'), anca=lambda: person('#f3c34d', '#2f7f77', '#5b2f22', apron='#ffffff'), miron=lambda: person('#8b9b57', '#5b4a3c', '#e9e4dc', 'sapca', '#4d6b4a', stache=True), sora=lambda: person('#e58fa3', '#7a4b86', '#2f2530', apron='#fdf0dd'))
