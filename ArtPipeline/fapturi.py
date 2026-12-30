"""Animalele refăcute: cap mare, corp moale, picioare subțiri, ochi cu pleoape, pene și blană din smocuri. Privesc spre +x."""
from kit import *
from mathutils import noise as N
F = lambda c, g=.1: mat(c, glow=g, **VEG)
def lin(h): return np.array(hexc(h)[:3], np.float32)
def pleoapa(c, R, at, open_, tilt, lower=False):
    """Jumătate de sferă care se rotește peste ochi: open_ 0 = larg deschis, 1 = închis."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=R * 1.09); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.001], context='VERTS')
    a = (open_ - .5) * math.pi; o = _shape(bm, c, at, (tilt, 0, 0)); o.rotation_euler = (Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(math.pi - a if lower else a, 3, 'Y')).to_euler(); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = R * .16; s.offset = 1; return o
def _shape(bm, c, at, rot): import kit; return kit._add(bm, 'pleoapă', c, at, rot)
def ochi(at, R, lidc, look=(0, 0), pupil=.5, up=.2, low=.06, tilt=0, turn=0.0, lash=None):
    """Ochi alb, ieșit din cap, cu pupilă, sclipire și pleoape. `at` = (x, ±y, z) al ochiului; `tilt` pozitiv coboară pleoapa spre exterior."""
    for s in (1, -1):
        with Rec() as q:
            ball(mat('#fbf6ea', .14, edge=0, ao=.3, brush=0), R, seg=32); d = Vector((1, look[0], look[1])).normalized()
            for r, c, top in ((pupil * 1.25, '#7a481f', 1.03), (pupil, '#150e0c', 1.07)): k = .97 * math.sqrt(max(.05, 1 - min(.95, r) ** 2)); o = ball(mat(c, .12, edge=0, ao=0, brush=0), R * r, d * R * k, ((top - k) / r, 1, 1.08)); o.rotation_euler = d.to_track_quat('X', 'Z').to_euler()
            e = d * R * 1.06 + Vector((0, R * .13, R * .2)); ball(mat('#ffffff', .3, glow=1.2, edge=0, ao=0, brush=0), R * .17, e)
            up and pleoapa(lidc, R, (0, 0, 0), up, tilt * s); low and pleoapa(lidc, R, (0, 0, 0), low, 0, True)
            if lash: [tube(lash, [(R * .9 * math.cos(a), s * R * .95 * math.sin(a) * 1.0, R * .1), (R * 1.25 * math.cos(a), s * R * 1.3 * math.sin(a), R * .3)], R * .06, R * .02) for a in (.45, .8, 1.15)]
        q.group(loc=(at[0], s * at[1], at[2]), rot=(0, 0, s * turn), scale=(.86, 1, 1.12))
def cap(objs, neck, turn=.45, pitch=0.0, roll=0.0):
    """Capul întors spre privitor, în jurul gâtului."""
    p = Vector(neck); e = group([], p, (roll, -pitch, turn))
    for o in objs:
        if o.parent is None: o.parent = e; o.location = o.location - p
    return e
def pana(c, L=.12, w=.045): return proto(lambda: leaf(F(c), L, w, bend=-.25, seg=5))
def gaina():
    cream = ('#fff0d2', '#fbe3b8', '#f2cf95', '#fff6e4')
    body = blob(mat('#fbe6be', edge=0), [(0, 0, .37, .27, .23, .2), (.15, 0, .43, .17, .19, .19), (-.02, 0, .31, .22, .21, .14), (-.22, 0, .48, .13, .11, .15), (.19, 0, .57, .12, .12, .15)], .018, 5)
    P = [proto(lambda c=c: leaf(mat(c, glow=.03, **VEG), .14, .058, bend=-.25, seg=5)) for c in cream]; fur(body, P, 560, lambda p: (-1, .15 * p.y, -.12 - .9 * max(0, p.x)), .9, .16, 1, lambda p, n: p.z > .2)
    for i in range(9): a = (i - 4) * .22; leaf(F(('#f0b96a', '#fff1d0', '#e3a04e')[i % 3]), .3 - .02 * abs(i - 4), .06, (-.26, a * .17, .46), (-a * .9, -.55 - .06 * (i % 3), 0), -.55, 7)
    for s in (1, -1):   # aripi puțin ridicate, de spaimă
        w = ball('#efd19a', .17, (-.03, s * .235, .42), (1.15, .3, .8), (s * .3, .12, 0)); Q = [proto(lambda c=c: leaf(mat(c, glow=.03, **VEG), .15, .045, bend=-.2, seg=5)) for c in ('#fdf0d6', '#efc27c', '#d99a4c')]
        fur(w, Q, 130, lambda p: (-1, 0, -.25), .95, .22, 5 + s, lambda p, n, s=s: n.y * s > -.2, lambda p: 0 if p.x > .03 else 1 if p.x > -.08 else 2)
        for k in range(4): leaf(mat(('#d99a4c', '#f3d9a6')[k % 2], glow=.03, **VEG), .19, .045, (-.13, s * (.25 + .01 * k), .46 - .045 * k), (s * -.25, -1.45 - .13 * k, 0), -.2, 6)
    with Rec() as h:
        skull = blob(mat('#fff0d2', edge=0), [(.24, 0, .76, .15, .155, .16), (.2, 0, .64, .115, .12, .12)], .016, 4)
        bl = mat('#2f7fd0', .75, brush=.03); ball(bl, .185, (.195, 0, .785), (.93, 1.0, 1.0)); ball(mat('#fff0d2', edge=0), .166, (.262, 0, .748), (.86, .97, 1.0))
        for k in range(15): a = -.55 + k * .306; ball('#fffdf6', .025, (.268 - .02 * abs(math.cos(a)), .172 * math.cos(a), .775 + .172 * math.sin(a)), (.8, 1, 1), seg=12)
        r = random.Random(3)
        for a, b in ((.25, .55), (1.0, .5), (1.75, .3), (2.5, .5), (1.4, 1.0), (.3, 1.15), (2.6, 1.1), (-.7, .7), (-1.5, .6), (2.1, -.2), (1.3, -.15)): ball('#fffdf6', .021, (.195 - .176 * math.cos(b) * math.cos(a) * .93 * (1 if abs(a) < 9 else 1), .188 * math.cos(b) * math.sin(a), .785 + .188 * math.sin(b)), (1, 1, 1), seg=10)
        for s in (1, -1): leaf(bl, .13, .05, (.235, s * .02, .6), (s * 2.2, .5, 0), .3, 5)
        ball(bl, .035, (.255, 0, .6))
        for x, z, q in ((.31, .945, .04), (.25, .985, .052), (.175, .985, .045)): ball(mat('#e8412f', .5), q, (x, 0, z), (1, .62, 1.25))
        for s, dz in ((1, 0), (-1, 0)): ball(mat('#ff9d8a', edge=0), .035, (.352, s * .1, .69), (.4, 1, .7))
        lathe(mat('#ffab1f', .4), [(0, .15), (.022, .12), (.055, .04), (.066, 0), (0, 0)], (.385, 0, .71), (0, math.pi / 2 + .05, 0), seg=18, scale=(.75, 1, 1)); lathe(mat('#e98412', .4), [(0, .085), (.018, .06), (.04, .01), (.042, 0), (0, 0)], (.385, 0, .655), (0, math.pi / 2 + .5, 0), seg=16, scale=(.6, 1, 1))
        ball(mat('#e8412f', .5), .03, (.4, 0, .6), (.7, .9, 1.5)); ochi((.345, .086, .795), .08, mat('#eec283', edge=0, brush=0), (-.04, .05), .42, .1, .04, -.3, .25)
        for s in (1, -1): tube('#c98a3f', [(.375, s * .03, .915), (.375, s * .085, .935), (.35, s * .135, .905)], .011, .006)
    cap(h.o, (.19, 0, .58), .5, .08, .05)
    for s in (1, -1): x = .05 * s; tube(mat('#f58f1c', .5), [(x * .3, s * .11, .24), (x + .03, s * .115, .12), (x, s * .12, .02)], .021, .018); [tube(mat('#f58f1c', .5), [(x, s * .12, .018), (x + .11 * math.cos(a), s * .12 + .11 * math.sin(a), .012)], .019, .011) for a in (-.6, 0, .6, math.pi)]
def vaca():
    W, B = lin('#fff6e4'), lin('#b9622b'); S = [((-.2, .24, .66), .19), ((.17, .26, .5), .13), ((-.42, -.05, .62), .15), ((.12, -.25, .62), .2), ((-.05, .02, .86), .14), ((-.3, .24, .36), .1)]
    def spot(p): return max((q + .035 * N.noise(p * 7) + .02 * N.noise(p * 17)) - (p - Vector(c)).length for c, q in S)
    def paintf(v): t = np.array([smooth01(spot(Vector(p)) / .012 + .5) for p in v])[:, None]; w = np.clip((v[:, 2:3] - .25) / .5, 0, 1); return (W * (.86 + .14 * w) * np.array([1, .97 + .0, .93])) * (1 - t) + B * t
    body = vcol(blob('alb', [(0, 0, .57, .4, .27, .24), (-.02, 0, .47, .34, .26, .2), (-.3, 0, .63, .19, .24, .2), (.27, 0, .56, .2, .22, .25), (.4, 0, .74, .15, .14, .19)], .022, 6), paintf); body.data.materials.clear(); body.data.materials.append(mat('#fff6e4', .7, col='Col', edge=0, brush=.03, ao=.55))
    P = [proto(lambda c=c: leaf(mat(c, **VEG), .058, .015, bend=-.3, seg=3)) for c in ('#f8ecd6', '#eed8b6', '#bd662e', '#9c4d20')]; r = random.Random(1)
    fur(body, P, 1700, lambda p: (-1, 0, -.5), 1.0, .12, 2, None, lambda p: (2 if spot(p) > 0 else 0) + r.randrange(2))
    for x, s in ((.27, 1), (.23, -1), (-.3, 1), (-.26, -1)):      # blană și pe picioare
        with Rec() as g: k = tube(mat('#f3e4ca', .8, edge=0), [(x, s * .16, .5), (x + .025, s * .168, .28), (x, s * .165, .1)], .073, .05)
        fur(k, P[:2], 150, lambda p: (-.15, 0, -1), 1.0, .14, 7, None, lambda p: r.randrange(2))
    ball(mat('#ffb0ae', .5, sss=.1), .13, (-.17, .02, .29), (1.15, 1.05, .8)); [lathe(mat('#f58f93', .5), [(0, -.055), (.02, -.045), (.024, 0), (0, .02)], (-.17 + a, .05 + b, .2), seg=12) for a in (-.06, .07) for b in (-.05, .06)]
    w = mat('#fff3df', .6, edge=0)
    for x, s in ((.27, 1), (.23, -1), (-.3, 1), (-.26, -1)): tube(w, [(x, s * .16, .52), (x + .025, s * .168, .28), (x - .01, s * .165, .16), (x + .01, s * .165, .06)], .072, .043); ball(w, .058, (x + .025, s * .168, .27), (1, 1, 1.05)); lathe(mat('#6a4028', .5), [(0, 0), (.075, 0), (.066, .07), (.052, .1), (0, .1)], (x + .012, s * .165, 0), seg=20)
    tube(w, [(-.47, 0, .72), (-.58, .03, .62), (-.56, .1, .38)], .026, .018); [leaf(F('#a65322', .06), .15, .03, (-.56, .1, .4), (math.pi + .25 * math.cos(k), .25 * math.sin(k), k), .3, 5) for k in range(7)]
    with Rec() as h:
        def face(v): x = v[:, 0]; y = np.abs(v[:, 1]); z = v[:, 2]; t = np.clip((y - .075 - .25 * np.clip(1.02 - z, 0, 1) + .02 * np.sin(z * 40)) / .012 + .5, 0, 1)[:, None] * (z > .86)[:, None]; return W * (1 - t) + B * t
        k = vcol(blob('alb', [(.58, 0, .98, .185, .2, .2), (.66, 0, .86, .17, .175, .15), (.5, 0, .86, .13, .14, .14)], .018, 5), face); k.data.materials.clear(); k.data.materials.append(mat('#fff6e4', .7, col='Col', edge=0, brush=.03, ao=.55))
        m = mat('#ffb7b0', .5, sss=.12, edge=0); blob(m, [(.78, 0, .81, .125, .19, .125), (.8, .09, .8, .1, .1, .1), (.8, -.09, .8, .1, .1, .1)], .018, 4)
        for s in (1, -1):
            ball(mat('#a8484c', .6, edge=0), .03, (.892, s * .075, .845), (.5, 1, .8), (0, 0, s * .4)); g = mat('#b9622b', .7, edge=0); e = ball(g, .13, (.49, s * .285, .985), (.38, 1.2, .62), (s * -.42, 0, s * -.15)); ball('#ffb7b0', .1, (.525, s * .285, .975), (.3, 1.1, .5), (s * -.42, 0, s * -.15))
            tube(mat('#f3dcae', .5), [(.53, s * .11, 1.13), (.53, s * .19, 1.2), (.56, s * .2, 1.3)], .044, .014)
        tube('#8f3f43', [(.86, -.13, .745), (.905, -.05, .735), (.91, .04, .738), (.865, .13, .76)], .009)
        ochi((.71, .098, 1.01), .09, mat('#dc9c68', edge=0, brush=0), (-.1, -.1), .58, .36, .1, -.12, .22, '#5a321c')
        P2 = [proto(lambda c=c: leaf(F(c, .06), .15, .03, bend=.6, seg=5)) for c in ('#b9622b', '#cf7a3c', '#9c4d20')]; r2 = random.Random(5); inst(P2, [((.57 + r2.uniform(-.06, .07), r2.uniform(-.08, .08), 1.14), r2.uniform(.7, 1.1), (r2.uniform(-.7, .7), r2.uniform(.5, 1.3), r2.uniform(-.4, .4))) for _ in range(26)])
        for a in range(6): ball(mat('#ffffff', glow=.12, **VEG), .04, (.58 + .05 * math.cos(a * 1.047), .19 + .05 * math.sin(a * 1.047), 1.165 + .02 * math.sin(a * 1.047)), (1, 1, .55), seg=14)
        ball(mat('#ffc21f', glow=.12, **VEG), .032, (.59, .19, 1.185), seg=14); leaf(F('#6cae2f'), .1, .035, (.56, .22, 1.15), (-1.0, 0, 0), .3)
    cap(h.o, (.44, 0, .8), .5, -.05, .06)
    cyl(mat('#d83a2c', .6), .185, .06, (.345, .02, .7), (0, .95, .12), bevel=.02); lathe(mat('#ffc52e', .3, .6), [(0, .15), (.045, .14), (.062, .06), (.085, 0), (0, 0)], (.52, .06, .5), seg=22); ball('#a8741a', .025, (.52, .06, .495))
def smooth01(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
