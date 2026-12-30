"""Animalele refăcute: cap mare, corp moale, picioare subțiri, ochi cu pleoape, pene și blană din smocuri. Privesc spre +x."""
from kit import *
from mathutils import noise as N
F = lambda c, g=.1: mat(c, glow=g, **VEG)
class Poza(dict):
    """Poza unui cadru. Ce lipsește rămâne cum este desenat animalul în repaus."""
    __getattr__ = lambda s, k: s.get(k)
    def z(s, k, d=0): v = s.get(k); return d if v is None else v
def trup(objs, p, pivot):
    """Corpul fără picioare: turtire, legănat, aplecat."""
    q = p.z('sq', 1); w = 1 / math.sqrt(q); P = Vector(pivot); e = group([], P, (p.z('leg'), p.z('tip'), 0), (w, w, q))
    for o in objs:
        if o.parent is None: o.parent = e; o.location = o.location - P
def pas(p, i): a = p.z('pasi', None); return (0, 0) if a is None else (.075 * math.sin(6.283 * (a + (0, .5, .5, 0)[i])), .06 * max(0, math.cos(6.283 * (a + (0, .5, .5, 0)[i]))))
def lin(h): return np.array(hexc(h)[:3], np.float32)
def pleoapa(c, R, at, open_, tilt, lower=False):
    """Jumătate de sferă care se rotește peste ochi: open_ 0 = larg deschis, 1 = închis."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=R * 1.09); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.001], context='VERTS')
    a = (open_ - .5) * math.pi; o = _shape(bm, c, at, (tilt, 0, 0)); o.rotation_euler = (Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(math.pi - a if lower else a, 3, 'Y')).to_euler(); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = R * .16; s.offset = 1; return o
def _shape(bm, c, at, rot): import kit; return kit._add(bm, 'pleoapă', c, at, rot)
def ochi(at, R, lidc, look=(0, 0), pupil=.5, up=.2, low=.06, tilt=0, turn=0.0, lash=None, p={}):
    """Ochi alb, ieșit din cap, cu pupilă, sclipire și pleoape. `at` = (x, ±y, z) al ochiului; `tilt` pozitiv coboară pleoapa spre exterior."""
    up, low, pupil, tilt = (p.get(k, v) for k, v in (('up', up), ('low', low), ('pupil', pupil), ('tilt', tilt))); L2 = p.get('look', look); L2 = L2 if isinstance(L2[0], tuple) else (L2, L2)
    for s in (1, -1):
        look = L2[0 if s > 0 else 1]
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
def gaina(p=Poza()):
    T = Rec().__enter__()
    cream = ('#fff0d2', '#fbe3b8', '#f2cf95', '#fff6e4')
    body = blob(mat('#fbe6be', edge=0), [(0, 0, .37, .27, .23, .2), (.15, 0, .43, .17, .19, .19), (-.02, 0, .31, .22, .21, .14), (-.22, 0, .48, .13, .11, .15), (.19, 0, .57, .12, .12, .15)], .018, 5)
    P = [proto(lambda c=c: leaf(mat(c, glow=.03, **VEG), .14, .058, bend=-.25, seg=5)) for c in cream]; fur(body, P, 560, lambda p: (-1, .15 * p.y, -.12 - .9 * max(0, p.x)), .9, .16, 1, lambda p, n: p.z > .2)
    for i in range(9): a = (i - 4) * .22; leaf(F(('#f0b96a', '#fff1d0', '#e3a04e')[i % 3]), .3 - .02 * abs(i - 4), .06, (-.26, a * .17, .46), (-a * .9, -.55 - .06 * (i % 3), 0), -.55, 7)
    for s in (1, -1):   # aripi puțin ridicate, de spaimă
        w = ball('#efd19a', .17, (-.03, s * .235, .42), (1.15, .3, .8), (s * (.3 + p.z('aripi')), .12, 0)); Q = [proto(lambda c=c: leaf(mat(c, glow=.03, **VEG), .15, .045, bend=-.2, seg=5)) for c in ('#fdf0d6', '#efc27c', '#d99a4c')]
        fur(w, Q, 130, lambda p: (-1, 0, -.25), .95, .22, 5 + s, lambda p, n, s=s: n.y * s > -.2, lambda p: 0 if p.x > .03 else 1 if p.x > -.08 else 2)
        for k in range(4): leaf(mat(('#d99a4c', '#f3d9a6')[k % 2], glow=.03, **VEG), .19, .045, (-.13, s * (.25 + .01 * k), .46 - .045 * k), (s * (-.25 + p.z('aripi')), -1.45 - .13 * k, 0), -.2, 6)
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
        lathe(mat('#ffab1f', .4), [(0, .15), (.022, .12), (.055, .04), (.066, 0), (0, 0)], (.385, 0, .71), (0, math.pi / 2 + .05, 0), seg=18, scale=(.75, 1, 1)); lathe(mat('#e98412', .4), [(0, .085), (.018, .06), (.04, .01), (.042, 0), (0, 0)], (.385, 0, .655), (0, math.pi / 2 + p.z('cioc', .5), 0), seg=16, scale=(.6, 1, 1))
        ball(mat('#e8412f', .5), .03, (.4, 0, .6), (.7, .9, 1.5)); ochi((.345, .086, .795), .08, mat('#eec283', edge=0, brush=0), (-.04, .05), .42, .1, .04, -.3, .25, p=p)
        for s in (1, -1): tube('#c98a3f', [(.375, s * .03, .915), (.375, s * .085, .935), (.35, s * .135, .905)], .011, .006)
    cap(h.o, (.19, 0, .58), p.z('turn', .5), p.z('pitch', .08), p.z('roll', .05)); T.__exit__(None, None, None); trup(T.o, p, (0, 0, .24))
    for i, s in enumerate((1, -1)):
        dx, dz = pas(p, i); x = .05 * s + dx
        with Rec() as q: tube(mat('#f58f1c', .5), [(x * .3, s * .11, .24), (x + .03, s * .115, .12), (x, s * .12, .02)], .021, .018); [tube(mat('#f58f1c', .5), [(x, s * .12, .018), (x + .11 * math.cos(a), s * .12 + .11 * math.sin(a), .012)], .019, .011) for a in (-.6, 0, .6, math.pi)]
        q.group(loc=(0, 0, dz))
def vaca(p=Poza()):
    T = Rec().__enter__()
    W, B = lin('#fff6e4'), lin('#b9622b'); S = [((-.2, .24, .66), .19), ((.17, .26, .5), .13), ((-.42, -.05, .62), .15), ((.12, -.25, .62), .2), ((-.05, .02, .86), .14), ((-.3, .24, .36), .1)]
    def spot(p): return max((q + .035 * N.noise(p * 7) + .02 * N.noise(p * 17)) - (p - Vector(c)).length for c, q in S)
    def paintf(v): t = np.array([smooth01(spot(Vector(p)) / .012 + .5) for p in v])[:, None]; w = np.clip((v[:, 2:3] - .25) / .5, 0, 1); return (W * (.86 + .14 * w) * np.array([1, .97 + .0, .93])) * (1 - t) + B * t
    body = vcol(blob('alb', [(0, 0, .57, .4, .27, .24), (-.02, 0, .47, .34, .26, .2), (-.3, 0, .63, .19, .24, .2), (.27, 0, .56, .2, .22, .25), (.4, 0, .74, .15, .14, .19)], .022, 6), paintf); body.data.materials.clear(); body.data.materials.append(mat('#fff6e4', .7, col='Col', edge=0, brush=.03, ao=.55))
    P = [proto(lambda c=c: leaf(mat(c, **VEG), .058, .015, bend=-.3, seg=3)) for c in ('#f8ecd6', '#eed8b6', '#bd662e', '#9c4d20')]; r = random.Random(1)
    fur(body, P, 1700, lambda p: (-1, 0, -.5), 1.0, .12, 2, None, lambda p: (2 if spot(p) > 0 else 0) + r.randrange(2))
    ball(mat('#ffb0ae', .5, sss=.1), .13, (-.17, .02, .29), (1.15, 1.05, .8)); [lathe(mat('#f58f93', .5), [(0, -.055), (.02, -.045), (.024, 0), (0, .02)], (-.17 + a, .05 + b, .2), seg=12) for a in (-.06, .07) for b in (-.05, .06)]
    w = mat('#fff3df', .6, edge=0)
    tube(w, [(-.47, 0, .72), (-.58, .03 + .5 * p.z('coada'), .62), (-.56, .1 + p.z('coada'), .38)], .026, .018); [leaf(F('#a65322', .06), .15, .03, (-.56, .1 + p.z('coada'), .4), (math.pi + .25 * math.cos(k), .25 * math.sin(k), k), .3, 5) for k in range(7)]
    with Rec() as h:
        def face(v): x = v[:, 0]; y = np.abs(v[:, 1]); z = v[:, 2]; t = np.clip((y - .075 - .25 * np.clip(1.02 - z, 0, 1) + .02 * np.sin(z * 40)) / .012 + .5, 0, 1)[:, None] * (z > .86)[:, None]; return W * (1 - t) + B * t
        k = vcol(blob('alb', [(.58, 0, .98, .185, .2, .2), (.66, 0, .86, .17, .175, .15), (.5, 0, .86, .13, .14, .14)], .018, 5), face); k.data.materials.clear(); k.data.materials.append(mat('#fff6e4', .7, col='Col', edge=0, brush=.03, ao=.55))
        m = mat('#ffb7b0', .5, sss=.12, edge=0); blob(m, [(.78, 0, .81, .125, .19, .125), (.8, .09, .8, .1, .1, .1), (.8, -.09, .8, .1, .1, .1)], .018, 4)
        for s in (1, -1):
            ball(mat('#a8484c', .6, edge=0), .03, (.892, s * .075, .845), (.5, 1, .8), (0, 0, s * .4)); g = mat('#b9622b', .7, edge=0); e = ball(g, .13, (.49, s * .285, .985), (.38, 1.2, .62), (s * -.42, 0, s * -.15)); ball('#ffb7b0', .1, (.525, s * .285, .975), (.3, 1.1, .5), (s * -.42, 0, s * -.15))
            tube(mat('#f3dcae', .5), [(.53, s * .11, 1.13), (.53, s * .19, 1.2), (.56, s * .2, 1.3)], .044, .014)
        m_ = p.z('gura'); tube('#8f3f43', [(.86, -.13 + m_, .745), (.905, -.05 + m_, .735 - .5 * abs(m_)), (.91, .04 + m_, .738 - .5 * abs(m_)), (.865, .13 + m_, .76)], .009)
        if p.pai: [tube(F('#e8c24a' if k % 2 else '#f4dc70'), [(.88, .05 + .02 * k + m_, .75), (.97, .1 + .03 * k + m_ * 2, .73 - .02 * k)], .008) for k in range(3)]
        ochi((.71, .098, 1.01), .09, mat('#dc9c68', edge=0, brush=0), (-.1, -.1), .58, .36, .1, -.12, .22, '#5a321c', p=p)
        P2 = [proto(lambda c=c: leaf(F(c, .06), .15, .03, bend=.6, seg=5)) for c in ('#b9622b', '#cf7a3c', '#9c4d20')]; r2 = random.Random(5); inst(P2, [((.57 + r2.uniform(-.06, .07), r2.uniform(-.08, .08), 1.14), r2.uniform(.7, 1.1), (r2.uniform(-.7, .7), r2.uniform(.5, 1.3), r2.uniform(-.4, .4))) for _ in range(26)])
        for a in range(6): ball(mat('#ffffff', glow=.12, **VEG), .04, (.58 + .05 * math.cos(a * 1.047), .19 + .05 * math.sin(a * 1.047), 1.165 + .02 * math.sin(a * 1.047)), (1, 1, .55), seg=14)
        ball(mat('#ffc21f', glow=.12, **VEG), .032, (.59, .19, 1.185), seg=14); leaf(F('#6cae2f'), .1, .035, (.56, .22, 1.15), (-1.0, 0, 0), .3)
    cap(h.o, (.44, 0, .8), p.z('turn', .5), p.z('pitch', -.05), p.z('roll', .06))
    cyl(mat('#d83a2c', .6), .185, .06, (.345, .02, .7), (0, .95, .12), bevel=.02); lathe(mat('#ffc52e', .3, .6), [(0, .15), (.045, .14), (.062, .06), (.085, 0), (0, 0)], (.52, .06, .5), seg=22); ball('#a8741a', .025, (.52, .06, .495))
    T.__exit__(None, None, None); trup(T.o, p, (0, 0, .4))
    for i, (x, s) in enumerate(((.27, 1), (.23, -1), (-.3, 1), (-.26, -1))): picior(p, i, x, s * .165, .52, .072, .045, w, P[:2], '#6a4028', .075)
def picior(p, i, x, y, h, r1, r2, c, P, hoof, R):
    """Picior subțire cu genunchi, blană și copită; se ridică după `pasi`."""
    dx, dz = pas(p, i); r = random.Random(i)
    with Rec() as g: k = tube(c, [(x, y * .97, h), (x + .025 + dx * .6, y * 1.02, h * .53 + dz * .6), (x + dx, y, .06 + dz)], r1, r2)
    P and fur(k, P, 110, lambda q: (-.15, 0, -1), .95, .14, 7, None, lambda q: r.randrange(len(P)))
    ball(c, r2 * 1.32, (x + .025 + dx * .6, y * 1.02, h * .52 + dz * .6), (1, 1, 1.05)); lathe(mat(hoof, .5), [(0, 0), (R, 0), (R * .88, .07), (R * .7, .1), (0, .1)], (x + .012 + dx, y, dz), (0, dz * 3, 0), seg=18)
def porc(p=Poza()):
    T = Rec().__enter__(); A, B, M = lin('#f9aeb0'), lin('#ffd3c6'), lin('#8a5a36')
    def paintf(v): z = v[:, 2:3]; n = np.array([N.noise(Vector(q) * 5) + .5 * N.noise(Vector(q) * 13) for q in v])[:, None]; t = np.clip((z - .22) / .34, 0, 1); m = np.clip((.24 + .16 * n - z) / .02 + .5, 0, 1); q = np.clip((n - .42) / .05, 0, 1) * (v[:, :1] < .1); return (B * (1 - t) + A * t) * (1 - np.maximum(m, q * .75)) + M * np.maximum(m, q * .75)
    body = vcol(blob('alb', [(0, 0, .43, .42, .33, .29), (-.27, 0, .46, .27, .3, .27), (.22, 0, .46, .26, .27, .26), (-.02, 0, .3, .33, .29, .17), (.36, 0, .56, .17, .18, .18)], .022, 6), paintf); body.data.materials.clear(); body.data.materials.append(mat('#f9aeb0', .6, col='Col', edge=0, brush=.03, ao=.55, sss=.08))
    P = [proto(lambda c=c: leaf(mat(c, **VEG), .05, .008, bend=-.3, seg=3)) for c in ('#ffc9c4', '#f29a9e')]; fur(body, P, 420, lambda q: (-1, 0, -.4), 1.0, .2, 3, lambda q, n: q.z > .34)
    k_ = mat('#f9aeb0', .6, edge=0, sss=.08); c = p.z('coada'); tube(k_, [(-.5 - .035 * a, .055 * math.sin(a * 1.75 + c * 8), .56 + .055 * math.cos(a * 1.75 + c * 8)) for a in range(8)], .026, .014)
    with Rec() as h:
        blob(k_, [(.5, 0, .72, .22, .245, .225), (.6, 0, .63, .18, .215, .15), (.6, .15, .62, .09, .08, .085), (.6, -.15, .62, .09, .08, .085)], .018, 5); d = mat('#f08890', .5, edge=.3, sss=.1); cyl(d, .125, .13, (.755, 0, .68), (0, math.pi / 2 + .1, 0), r2=.112, bevel=.035, scale=(.86, 1.15, 1))
        for s in (1, -1):
            ball(mat('#9c3f4e', .6, edge=0), .03, (.822, s * .05, .685), (.45, .85, 1.2)); ball(mat('#ff8f8f', edge=0), .05, (.685, s * .185, .635), (.5, 1, .75)); e = p.z('urechi')
            with Rec() as q: leaf(k_, .27, .12, (0, 0, 0), (0, 0, 0), .75, 8); leaf(mat('#ef8b91', .6, edge=0), .22, .085, (0, .012, .01), (0, 0, 0), .75, 8)
            q.group(loc=(.43, s * .19, .86), rot=(s * -.75, .3 + e, -1.57 + s * .75) if s > 0 else (.45, .35 + e, -1.57 - .35))
        g = p.z('gura'); tube(mat('#a83f4c', edge=0), [(.7, -.215, .635), (.745, -.17, .57), (.79, -.09, .53 - g), (.8, 0, .515 - g), (.79, .09, .53 - g), (.745, .17, .57), (.7, .215, .635)], .013)
        if g > .02: ball(mat('#8f2f3c', edge=0), .085, (.745, 0, .545 - g * .5), (.6, 1.15, .4 + g * 6)); ball(mat('#ff9aa0', edge=0), .05, (.79, 0, .52 - g), (.6, 1.1, .5))
        ochi((.655, .108, .815), .088, mat('#fbb4b4', edge=0, brush=0), (-.05, .3), .6, .06, .46, .0, .22, p=p)
        for s in (1, -1): tube(mat('#c9626c', edge=0), [(.7, s * .05, .955), (.69, s * .115, .985), (.65, s * .175, .955)], .013, .008)
        tube(F('#7fae35'), [(.81, .1, .54 - g), (.89, .2, .53 - g), (.93, .26, .56 - g)], .011); [ball(F('#ffd23a' if a else '#ffb01f', .16), .03 if a else .034, (.94 + .035 * math.cos(a * 1.047) * (a > 0), .27 + .02 * (a > 0), .575 - g + .035 * math.sin(a * 1.047) * (a > 0)), seg=10) for a in range(7)]
    h.group(loc=Vector((.38, 0, .62)) * -.16, scale=1.16)
    cap(h.o, (.38, 0, .62), p.z('turn', .5), p.z('pitch'), p.z('roll', -.04)); T.__exit__(None, None, None); trup(T.o, p, (0, 0, .25))
    for i, (x, s) in enumerate(((.22, 1), (.18, -1), (-.28, 1), (-.24, -1))): picior(p, i, x, s * .18, .34, .085, .058, mat('#c98a78', .8, edge=0), None, '#6b3a30', .078)
def oaie(p=Poza()):
    T = Rec().__enter__(); full = p.z('lana', 1.0); W = [proto(lambda c=c, q=q: [ball(mat(c, .85, ao=.45, glow=.03, brush=.03), .062, (.03 * math.cos(a), .03 * math.sin(a), 0), (1, 1, .82), seg=12) for a in (q, q + 2.1, q + 4.2)] + [ball(mat(c, .85, ao=.45, glow=.03), .045, (0, 0, .035), seg=10)]) for c, q in (('#fff8ea', 0), ('#f6ead2', 1), ('#ecdcc0', 2), ('#fffdf5', .5))]
    b = blob(mat('#efe0c6', .9, edge=0), [(0, 0, .56, .38 * full, .3 * full, .27 * full), (-.24, 0, .56, .24 * full, .27 * full, .25 * full), (.24, 0, .6, .22 * full, .24 * full, .24 * full), (0, 0, .42, .3, .26, .17)], .03, 4); r = random.Random(2)
    pts = []; me = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); F_ = [(f.center.copy(), f.normal.copy()) for f in me.polygons]; r.shuffle(F_)
    for c, n in F_:
        if all((c - q).length > .074 for q, _ in pts): pts.append((c, n))
    items = [(c + n * .015, r.uniform(.95, 1.3), n.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(r.random() * 6, 3, 'Z')) for c, n in pts]; r.shuffle(items); inst(W, items); inst(W, [((-.5 + .02 * k, .6 * p.z('coada') + .03 * (k - 1), .6 - .05 * k), .85, (0, 1.2, k)) for k in range(3)])
    f = mat('#6b4a3e', .7, edge=0, brush=.03, sss=.04)
    with Rec() as h:
        blob(f, [(.5, 0, .88, .165, .165, .19), (.62, 0, .78, .135, .14, .125), (.68, 0, .75, .08, .1, .085)], .018, 5); ball(mat('#8a6252', .7, edge=0), .1, (.7, 0, .765), (.7, 1.1, .72))
        for s in (1, -1): ball(mat('#2c1a18', .5, edge=0), .02, (.772, s * .045, .79), (.5, 1, .75)); e = p.z('urechi'); ball(f, .125, (.44, s * .265, .87 - .02 * (s > 0)), (.42, 1.2, .55), (s * (-.5 + e), 0, s * -.2)); ball(mat('#c98d7c', edge=0), .09, (.472, s * .265, .86 - .02 * (s > 0)), (.3, 1.15, .45), (s * (-.5 + e), 0, s * -.2))
        g = p.z('gura'); tube('#2c1a18', [(.71, -.09, .7), (.755, -.02, .69 - g), (.755, .03, .69 - g), (.71, .09, .715)], .009); lathe(mat('#ff8a8f', .4, edge=0, sss=.1), [(0, -.03), (.026, -.02), (.032, .03), (.026, .06), (0, .065)], (.752, .05, .66 - g), (math.pi, -.25, .4), seg=14, scale=(.45, 1, 1))
        inst(W, [((.5 + .1 * math.cos(a) - .02, .13 * math.sin(a), 1.03 + .02 * math.sin(3 * a)), .82, (0, 0, a)) for a in [k * .698 for k in range(9)]])
        ochi((.605, .1, .925), .1, mat('#8a6252', edge=0, brush=0), ((.12, .16), (.14, -.12)), .34, .1, .02, .3, .2, p=p)
        with Rec() as q:   # căciula de cioban, turtită într-o parte
            o = blob(mat('#4a3a3a', .9, edge=0), [(0, 0, .03, .155, .155, .07), (0, .01, .12, .13, .13, .12), (-.02, .05, .24, .08, .08, .09)], .02, 4); Q = [proto(lambda c=c: leaf(mat(c, **VEG), .055, .017, bend=.6, seg=3)) for c in ('#5b4847', '#3b2d2e', '#6d5856')]; fur(o, Q, 420, lambda a: (.3 * math.sin(a.x * 60), .3 * math.cos(a.y * 50), -1), 1.0, .45, 4)
        q.group(loc=(.455, 0, 1.09), rot=(-.14, .06, 0))
    cap(h.o, (.36, 0, .76), p.z('turn', .5), p.z('pitch'), p.z('roll', .1)); T.__exit__(None, None, None); trup(T.o, p, (0, 0, .4))
    for i, (x, s) in enumerate(((.2, 1), (.16, -1), (-.24, 1), (-.2, -1))): picior(p, i, x, s * .15, .42, .05, .036, f, None, '#2f2020', .056)
def capra(p=Poza()):
    T = Rec().__enter__(); A, B, D = lin('#e6cba4'), lin('#fff1da'), lin('#8f6341')
    def paintf(v): z = v[:, 2:3]; y = np.abs(v[:, 1:2]); n = np.array([N.noise(Vector(q) * 9) for q in v])[:, None]; t = np.clip((z - .42) / .2, 0, 1); d = np.clip((z - .1 * n - .74 + .55 * y) / .03, 0, 1); return (B * (1 - t) + A * t) * (1 - d) + D * d
    body = vcol(blob('alb', [(0, 0, .62, .35, .235, .22), (-.22, 0, .63, .21, .225, .2), (-.03, 0, .52, .29, .235, .17), (.24, 0, .68, .18, .18, .21), (.36, 0, .84, .125, .125, .19)], .022, 5), paintf); body.data.materials.clear(); body.data.materials.append(mat('#e6cba4', .75, col='Col', edge=0, brush=.03, ao=.55))
    cols = ('#dcbd92', '#f3dfc0', '#8f6341', '#74492c'); P = [proto(lambda c=c: leaf(mat(c, **VEG), .085, .014, bend=-.3, seg=3)) for c in cols]; r = random.Random(1); fur(body, P, 1500, lambda q: (-.8, 0, -.9), 1.0, .13, 2, None, lambda q: (2 if q.z > .74 - .55 * abs(q.y) else 0) + r.randrange(2))
    [leaf(F(cols[2 + k % 2], .06), .16, .04, (-.4, .02 * (k - 2), .74), (.2 * (k - 2) + p.z('coada') * 4, -.75 - .15 * (k % 2), 0), -.3, 5) for k in range(5)]
    with Rec() as h:
        b = mat('#e6cba4', .72, edge=0, brush=.03); blob(b, [(.44, 0, 1.12, .16, .155, .165), (.57, 0, 1.0, .125, .12, .11), (.65, 0, .96, .08, .1, .08)], .018, 5); ball(mat('#fff1da', edge=0), .095, (.655, 0, .965), (.78, 1.1, .8)); ball(D_ := mat('#8f6341', .8, edge=0), .075, (.53, 0, 1.13), (1.2, .5, 1.0), (0, .6, 0))
        for s in (1, -1):
            for k in range(7): a = k / 6; tube(mat(('#b89b74', '#8d7252')[k % 2], .6), [(.4 - .27 * a - .02 * a * a, s * (.075 + .05 * a), 1.255 + .24 * math.sin(a * 2.0)), (.4 - .27 * (a + .17), s * (.075 + .05 * (a + .17)), 1.255 + .24 * math.sin((a + .17) * 2.0))], .05 - .034 * a, .046 - .034 * a)
            e = p.z('urechi') * (1 if s > 0 else -.6); ball(b, .115, (.38, s * .24, 1.1), (.4, 1.3, .5), (s * (.25 + e), 0, s * -.35)); ball(mat('#f0b7a0', edge=0), .08, (.41, s * .24, 1.095), (.28, 1.25, .42), (s * (.25 + e), 0, s * -.35)); ball(mat('#6b3d33', .5, edge=0), .021, (.735, s * .035, .985), (.5, 1, .75), (s * .5, 0, 0))
        m = p.z('gura'); tube('#7a4436', [(.66, -.08, .925), (.725, -.02 + m, .915 - .6 * abs(m)), (.725, .03 + m, .915 - .6 * abs(m)), (.67, .085, .935)], .009); Q = [proto(lambda c=c: leaf(F(c, .08), .22, .022, bend=.25, seg=5)) for c in ('#fff4df', '#ead2ae')]; inst(Q, [((.6 + r.uniform(-.03, .05), r.uniform(-.055, .055) + m * .6, .885), r.uniform(.7, 1.15), (math.pi + r.uniform(-.18, .18) - m * 3, r.uniform(-.25, .1), 0)) for _ in range(22)])
        if p.pai: tube(F('#7fae35'), [(.72, .05 + m, .92), (.8, .13 + m * 2, .91), (.84, .2 + m * 2, .94)], .01); [ball(F('#fffdf0', .15), .026, (.85 + .03 * math.cos(a), .215 + m * 2, .95 + .03 * math.sin(a)), seg=8) for a in (0, 1.257, 2.5, 3.77, 5)]; ball(F('#ffc21f', .15), .02, (.87, .22 + m * 2, .95), seg=8)
        ochi((.55, .09, 1.165), .082, mat('#c79a6c', edge=0, brush=0), (.0, .0), .5, .42, .24, -.34, .24, p=p)
        for s in (1, -1): tube('#74492c', [(.615, s * .045, 1.255 + .015 * (s > 0)), (.605, s * .1, 1.29 + .03 * (s > 0)), (.56, s * .155, 1.275 + .03 * (s > 0))], .016, .009)
    cap(h.o, (.37, 0, .96), p.z('turn', .5), p.z('pitch'), p.z('roll', .03))
    cyl(mat('#7a55c4', .6), .15, .055, (.35, 0, .84), (0, .3, 0), bevel=.02); lathe(mat('#ffc52e', .3, .6), [(0, .12), (.036, .11), (.05, .05), (.068, 0), (0, 0)], (.5, .05, .69), seg=20); T.__exit__(None, None, None); trup(T.o, p, (0, 0, .45)); w = mat('#ead2ae', .8, edge=0)
    for i, (x, s) in enumerate(((.22, 1), (.18, -1), (-.26, 1), (-.22, -1))): picior(p, i, x, s * .13, .5, .055, .036, w, P[:2], '#4a3530', .056)

# ---------- mișcare: fiecare animal are felul lui ----------
def smooth01(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def _s(t, k=1, f=0.0): return math.sin(6.283 * (t * k + f))
def _clip(i, *k): return 1.0 if i in k else 0.0
def poza(cine, stare, i):
    """Cadrul i (0–7) al unei stări: repaus, gata, mananca, mers, fericit."""
    t = i / 8; P = Poza
    if stare == 'mers': return P(pasi=t, sq=1 + .025 * _s(t, 2), leg=.05 * _s(t), pitch=.05 * _s(t, 2), turn=.35, coada=.05 * _s(t), urechi=.12 * _s(t, 2), aripi=.1 * abs(_s(t)))
    if stare == 'fericit':
        j = max(0, _s(t)); return P(dz=.24 * j, sq=1 + (.12 * j if _s(t) > 0 else .17 * _s(t)), pitch=.22 * j, roll=.12 * _s(t), coada=.12 * _s(t, 2), urechi=-.5 * j, aripi=1.1 * j, gura=.04 * j if cine in ('porc', 'oaie') else 0, cioc=.5 + .4 * j, up=.0 if cine != 'porc' else .1, low=.45 if cine != 'gaina' else .1)
    if stare == 'mananca':
        c = _s(t, 2)
        if cine == 'gaina': return P(tip=(.35, 1.0, .45, .95, .5, 1.05, .4, .1)[i], pitch=(-.2, -.5, -.2, -.5, -.2, -.5, -.1, .1)[i], cioc=(.5, .8)[i % 2], turn=.3, aripi=.15 * (i % 2))
        return P(pitch={'vaca': -.95, 'porc': -.55, 'oaie': -.95, 'capra': -1.05}[cine] - .1 * c, tip=.1, gura=.022 * c, turn=.42, pai=1, coada=.09 * _s(t), urechi=.15 * c, up=.45)
    if cine == 'gaina':
        if stare == 'gata': return P(sq=1 + .05 * _s(t, 2), aripi=.25 + .35 * abs(_s(t, 2)), cioc=(.5, 1.0, 1.05, .5, .5, 1.0, 1.05, .5)[i], pitch=(.1, .35, .35, .1, .1, .35, .35, .1)[i], turn=(.7, .7, .7, .7, .2, .2, .2, .2)[i])
        return P(turn=(.5, .5, .52, 1.0, 1.0, .98, .15, .15)[i], pitch=(.08, .08, .04, .16, .16, .1, .02, .06)[i], roll=(.05, .05, .05, -.12, -.12, -.1, .16, .16)[i], up=(.1, .1, 1, .05, .05, .1, .95, .1)[i], sq=(1, .985, 1.02, 1.03, 1, .99, 1.02, 1)[i])
    if cine == 'vaca': return P(gura=.026 * _s(t, 2), pai=1 if stare == 'gata' else None, up=(.36, .36, .4, .95, .5, .36, .36, .36)[i] if stare != 'gata' else .2, coada=.13 * _s(t), sq=1 + .014 * _s(t), urechi=.2 * _clip(i, 5, 6), turn=.5 + .06 * _s(t), roll=.06 + .04 * _s(t))
    if cine == 'porc':
        if stare == 'gata': return P(leg=.09 * _s(t, 2), roll=-.04 - .16 * _s(t, 2, .1), urechi=.5 * _s(t, 2, .2), coada=.1 * i, gura=.03, sq=1 + .03 * _s(t, 2))
        return P(sq=1 + .02 * _s(t), coada=.1 * _s(t), up=(.06, .06, .06, .06, .06, .5, .3, .06)[i], urechi=.15 * _clip(i, 1, 2), gura=.012 + .012 * _s(t), roll=-.04 + .05 * _s(t))
    if cine == 'oaie':
        a = 6.283 * t; q = (.2 * math.cos(a), .2 * math.sin(a)); w = (.2 * math.cos(-a + 2), .2 * math.sin(-a + 2))
        return P(look=(q, w), sq=1 + .018 * _s(t), roll=.1 + .09 * _s(t), urechi=.2 * _clip(i, 2, 3), up=(.1, .1, .1, .1, .9, .3, .1, .1)[i], lana=1.13 if stare == 'gata' else 1.0, gura=.012 * _clip(i, 6, 7))
    return P(gura=.022 * _s(t, 2), turn=(.5, .5, .85, .85, .85, .3, .3, .5)[i], look=((0, 0), (0, 0), (.2, 0), (.2, 0), (0, 0), (-.25, .05), (-.25, .05), (0, 0))[i], up=(.42, .42, .5, .5, .95, .42, .36, .42)[i], urechi=.3 * _clip(i, 2, 5), sq=1 + .014 * _s(t), pai=1 if stare == 'gata' else None, coada=.12 * _s(t, 2) * (stare == 'gata'))
STARI = ('repaus', 'gata', 'mananca', 'mers', 'fericit')
FAPTURI = dict(gaina=(gaina, 1.1), vaca=(vaca, 1.04), porc=(porc, 1.0), oaie=(oaie, .98), capra=(capra, .98))
def produs(cine):
    """Produsul, așezat lângă animal când este gata."""
    if cine == 'gaina':
        P = [proto(lambda c=c: tube(F(c), [(-.09, 0, 0), (0, .02, .015), (.09, 0, 0)], .011, .007, 5)) for c in ('#f0cd5a', '#d9a83a')]; r = random.Random(1); inst(P, [((.17 * math.cos(a), .4 + .17 * math.sin(a), .03 + .05 * r.random()), r.uniform(.8, 1.2), (0, r.uniform(-.2, .2), a + 1.57 + r.uniform(-.4, .4))) for a in [k * .2 for k in range(44)]])
        for x, y, z in ((-.04, .36, .1), (.06, .43, .1), (.0, .45, .16)): ball(mat('#fff3df', .35, brush=.02, glow=.05), .078, (x, y, z), (1, 1, 1.28), (.3, .2, x * 9))
    if cine in ('vaca', 'capra'):
        c = '#bfc9cf' if cine == 'vaca' else '#c9773f'; m = mat(c, .35, .5 if cine == 'vaca' else 0, brush=.03); lathe(m, [(0, 0), (.12, 0), (.155, .22), (.165, .24), (.14, .235), (.12, .05), (0, .05)], (.05, .47, 0), seg=26); ball(mat('#fffdf6', .3, glow=.08), .142, (.05, .47, .2), (1, 1, .22)); tube(m, [(.05, .32, .23), (.05, .33, .36), (.05, .47, .42), (.05, .61, .36), (.05, .62, .23)], .011)
        for k in range(5): ball(mat('#ffffff', .3, glow=.1), .035, (.05 + .08 * math.cos(k * 1.3), .47 + .08 * math.sin(k * 1.3), .235), seg=10)
    if cine == 'porc':
        cyl(mat('#c98a4c', .8, grain='x'), .19, .04, (.05, .52, .02), bevel=.015)
        for k in range(4):
            with Rec() as q: blob(mat('#d6503f', .5, ao=.4), [(x, 0, .02 * math.sin(x * 26), .05, .02, .085) for x in (-.12, -.06, 0, .06, .12)], .014, 2); blob(mat('#ffdccb', .5, ao=.4), [(x, .003, .035 + .02 * math.sin(x * 26), .05, .021, .022) for x in (-.12, -.06, 0, .06, .12)], .012, 2)
            q.group(loc=(.05 + .05 * (k - 1.5), .52, .12), rot=(.0, -.12, 1.57))
    if cine == 'oaie':
        r = random.Random(4); W = [proto(lambda c=c: [ball(mat(c, .85, ao=.45, glow=.04), .055, (.03 * math.cos(a), .03 * math.sin(a), 0), seg=10) for a in (0, 2.1, 4.2)]) for c in ('#fff8ea', '#f3e6cc')]; inst(W, [((.03 + .13 * math.cos(a) * math.cos(b), .52 + .13 * math.sin(a) * math.cos(b), .11 + .11 * math.sin(b)), 1, (a, b, 0)) for a, b in [(k * 2.4, -.6 + 2.1 * k / 30) for k in range(31)]]); tube(mat('#d8483a', .7), [(.03 + .15 * math.cos(a), .52, .11 + .13 * math.sin(a)) for a in [k * .5236 for k in range(13)]], .013)
def cadru(cine, stare, i):
    f, K = FAPTURI[cine]; p = poza(cine, stare, i)
    with Rec() as r: f(p)
    r.group(loc=(0, 0, p.z('dz')), scale=K)
    if stare == 'gata': produs(cine)

# ---------- prietenii ----------
def arici(t):
    r = random.Random(2); b = _s(t); T = Rec().__enter__(); ball(mat('#8a6246', edge=0), .19, (-.04, 0, .19), (1.2, 1, .88)); P = [proto(lambda c=c, e=e: (tube(F(c), [(0, 0, 0), (0, 0, .1)], .013, .006, 5), tube(F(e), [(0, 0, .095), (0, 0, .14)], .006, .001, 5))) for c, e in (('#6b4a34', '#f3dfc0'), ('#4d3425', '#e8c99a'), ('#83603f', '#fff0d4'))]; it = []
    for i in range(330):
        a, z = i * 2.4, 1 - 1.25 * i / 330; q = math.sqrt(max(0, 1 - z * z)); d = Vector((q * math.cos(a), q * math.sin(a), z))
        if d.x > .62 + .2 * z: continue
        v = (d + Vector((-.55, 0, .1))).normalized(); it.append(((-.04 + d.x * .21, d.y * .18, .19 + d.z * .16), r.uniform(.85, 1.15), tuple(v.to_track_quat('Z', 'Y').to_euler())))
    inst(P, it); c = mat('#f0d0a4', .7, edge=0, sss=.06)
    with Rec() as h:
        blob(c, [(.13, 0, .19, .13, .13, .12), (.24, 0, .155, .07, .07, .06), (.3, 0, .15, .04, .04, .035)], .014, 4); ball(mat('#2c1a18', .3, edge=0), .034, (.335, 0, .165 + .008 * b), (.8, 1, .85)); [ball(c, .042, (.09, s * .115, .285), (.5, 1, 1)) for s in (1, -1)]; [ball(mat('#ff9f8c', edge=0), .025, (.2, s * .1, .14), (.5, 1, .7)) for s in (1, -1)]
        ochi((.2, .062, .235), .052, c, (0, .1), .6, 1 if int(t * 8) == 5 else .1, .1, 0, .2); tube('#8f4a3c', [(.26, -.045, .125), (.295, 0, .112), (.26, .045, .125)], .006)
    cap(h.o, (.06, 0, .18), .5, .06 * b, .04); ball(mat('#e3261c', .3, ao=.4, glow=.06), .08, (-.07, .03, .42), (1, 1, .92)); leaf(F('#8bc63c'), .08, .026, (-.07, .03, .49), (-.9, 0, .5), .3, 4); T.__exit__(None, None, None); [ball(c, .035, (x, s * .1, .02), (1.3, 1, .7)) for x in (.1, -.12) for s in (1, -1)]; trup(T.o, Poza(sq=1 + .03 * b), (0, 0, .05))
def _peri(o, cols, n, L=.06, w=.013, flow=lambda q: (-.6, 0, -1), pick=None, seed=1): P = [proto(lambda c=c: leaf(mat(c, **VEG), L, w, bend=-.3, seg=3)) for c in cols]; r = random.Random(seed); fur(o, P, n, flow, 1.0, .15, seed, None, pick or (lambda q: r.randrange(len(P))))
def motan(t):
    b = _s(t); m = mat('#f2a24c', .8, edge=0); T = Rec().__enter__(); o = blob(m, [(0, 0, .19, .17, .155, .17), (.05, 0, .33, .12, .12, .13), (-.05, 0, .11, .18, .18, .1)], .016, 5); _peri(o, ('#f2a24c', '#f8bd72', '#d98232'), 800, pick=lambda q: 2 if math.sin(q.z * 42) > .55 else random.randrange(2)); ball(mat('#fff1da', edge=0), .1, (.11, 0, .27), (.6, .9, 1.2)); [tube(m, [(.1, s * .075, .22), (.17, s * .08, .035)], .045, .04) for s in (1, -1)]; [ball(mat('#fff1da', edge=0), .048, (.185, s * .08, .03), (1.25, 1, .7)) for s in (1, -1)]
    k = [(-.14, 0, .07), (-.3, .1, .06), (-.34, .24, .14), (-.3 + .08 * b, .3, .3 + .04 * abs(b))]; tube(m, k, .045, .034); ball(mat('#fff1da', edge=0), .042, k[-1])
    with Rec() as h:
        f = blob(m, [(.09, 0, .55, .165, .18, .15), (.16, 0, .51, .1, .13, .09)], .016, 5); ball(mat('#fff1da', edge=0), .085, (.215, 0, .495), (.6, 1.15, .75)); ball(mat('#e8717c', .4, edge=0), .024, (.275, 0, .525), (.7, 1.1, .75))
        for s in (1, -1): leaf(m, .15, .085, (.06, s * .1, .65), (s * -.35, 0, -1.57), .1, 4); leaf(mat('#ffb3a6', edge=0), .1, .05, (.078, s * .102, .66), (s * -.35, 0, -1.57), .1, 4); [tube('#fff6e4', [(.24, s * .06, .5 - .015 * q), (.26, s * .22, .52 - .035 * q)], .005, .002, 5) for q in (0, 1)]
        [ball(mat('#d98232', edge=0), .035, (.12 - .02 * abs(q), q * .055, .69), (1.3, .5, .4), (0, .5, 0)) for q in (-1, 0, 1)]; tube('#8f4a3c', [(.255, -.05, .475), (.272, -.02, .465), (.275, 0, .485), (.272, .02, .465), (.255, .05, .475)], .006); ochi((.205, .082, .585), .062, mat('#e79340', edge=0, brush=0), (.0, .0), .56, 1 if int(t * 8) in (3, 4) else .42, .12, .05, .2, '#5a321c')
    cap(h.o, (.05, 0, .42), .5 + .12 * _s(t, 1, .2), 0, .05 * b); T.__exit__(None, None, None); trup(T.o, Poza(sq=1 + .02 * b), (0, 0, .02))
def catel(t):
    b = _s(t, 2); m = mat('#fff0d6', .8, edge=0); T = Rec().__enter__(); o = blob(m, [(0, 0, .28, .22, .145, .14), (-.13, 0, .29, .13, .135, .13), (.15, 0, .33, .12, .12, .14)], .016, 5); _peri(o, ('#fff0d6', '#ecd0a2', '#a5673a', '#8a5230'), 900, pick=lambda q: (2 if q.z > .3 and -.2 < q.x < .06 else 0) + random.randrange(2)); a = .7 * b; tube(m, [(-.24, 0, .34), (-.34, .05 * a, .43), (-.36, .16 * a, .55)], .036, .022); ball(mat('#a5673a', edge=0), .03, (-.36, .16 * a, .56), (1, 1, 1.4))
    with Rec() as h:
        blob(m, [(.24, 0, .56, .155, .165, .15), (.36, 0, .5, .09, .1, .075)], .016, 5); ball(mat('#a5673a', edge=0), .1, (.27, .1, .615), (.9, .7, .95)); ball(mat('#2c1a18', .3, edge=0), .038, (.45, 0, .54), (.75, 1.1, .8)); lathe(mat('#ff8088', .4, edge=0, sss=.1), [(0, -.02), (.028, -.01), (.034, .05), (.025, .085), (0, .09)], (.415, .02, .44), (math.pi, -.3, 0), seg=14, scale=(.4, 1, 1)); tube('#8f4a3c', [(.38, -.075, .465), (.425, 0, .445), (.38, .075, .465)], .008)
        for s in (1, -1): leaf(mat('#8a5230' if s > 0 else '#c98a55', .8, edge=0), .2, .07, (.2, s * .13, .66), (s * 2.5, .1 + .1 * b, 0), .4, 6)
        ochi((.345, .078, .6), .064, m, (0, .2), .62, 1 if int(t * 8) == 6 else .05, .2, 0, .2)
    cap(h.o, (.16, 0, .42), .5, .05 * b, .12); cyl(mat('#d83a2c', .6), .115, .045, (.185, 0, .4), (0, .7, 0), bevel=.015); ball(mat('#ffc52e', .3, .6), .032, (.27, .03, .345)); T.__exit__(None, None, None); trup(T.o, Poza(sq=1 + .03 * b), (0, 0, .2)); [picior(Poza(), i, x, s * .085, .24, .05, .038, m, None, '#ecd0a2', .05) for i, (x, s) in enumerate(((.12, 1), (.09, -1), (-.15, 1), (-.12, -1)))]
def magar(t):
    b = _s(t); m = mat('#a8a2ae', .8, edge=0); T = Rec().__enter__(); o = blob(m, [(0, 0, .56, .36, .22, .21), (-.22, 0, .57, .2, .21, .2), (.25, 0, .66, .16, .16, .2), (.34, 0, .8, .12, .12, .17)], .02, 5); _peri(o, ('#a8a2ae', '#bdb7c2', '#8d8795'), 1200); ball(mat('#efe8de', edge=0), .2, (-.02, 0, .44), (1.3, .95, .6))
    with Rec() as q:
        for k in range(7): x = -.2 + .055 * k; tube(mat(('#d83a2c', '#f3c34d', '#fff0d2', '#2f7fd0')[k % 4], .8), [(x, .24 * math.sin(a), .56 + .235 * math.cos(a)) for a in [-1.75 + 3.5 * i / 10 for i in range(11)]], .03)
    tube(m, [(-.4, 0, .64), (-.47, .04 * b, .5), (-.46, .1 * b, .38)], .022, .016); [leaf(F('#5d5766', .05), .14, .025, (-.46, .1 * b, .4), (math.pi + .2 * math.cos(k), .2 * math.sin(k), k), .3, 5) for k in range(6)]
    with Rec() as h:
        blob(m, [(.44, 0, 1.03, .16, .155, .165), (.56, 0, .92, .13, .125, .12), (.64, 0, .88, .11, .12, .1)], .018, 5); ball(mat('#efe8de', edge=0), .125, (.665, 0, .87), (.85, 1.02, .85)); [ball(mat('#5d5766', edge=0), .02, (.765, s * .045, .9), (.5, 1, .75)) for s in (1, -1)]; tube('#7a6470', [(.68, -.1, .82), (.75, 0, .795), (.68, .1, .82)], .009)
        for s in (1, -1): e = .25 * _s(t, 1, .25 * (s > 0)); leaf(m, .36, .085, (.38, s * .1, 1.14), (s * (-.35 - e), -.15, -1.57), .15, 8); leaf(mat('#f0c3b4', edge=0), .29, .05, (.396, s * .104, 1.155), (s * (-.35 - e), -.15, -1.57), .15, 8)
        P = [proto(lambda c=c: leaf(F(c, .05), .16, .03, bend=.5, seg=5)) for c in ('#5d5766', '#767080')]; r = random.Random(3); inst(P, [((.46 - .28 * k / 26, r.uniform(-.03, .03), 1.17 - .3 * (k / 26) ** 1.5), r.uniform(.7, 1.1), (r.uniform(-.7, .7), -.3 - .8 * k / 26, r.uniform(-.4, .4))) for k in range(27)]); ochi((.555, .09, 1.06), .078, mat('#918b99', edge=0, brush=0), (.0, .05), .56, 1 if int(t * 8) == 4 else .4, .08, .3, .22, '#4a4450')
    cap(h.o, (.36, 0, .92), .5 + .08 * _s(t, 1, .1), .04 * b, .05); T.__exit__(None, None, None); trup(T.o, Poza(sq=1 + .015 * b), (0, 0, .4)); [picior(Poza(), i, x, s * .13, .46, .058, .04, m, None, '#4a4450', .062) for i, (x, s) in enumerate(((.22, 1), (.18, -1), (-.25, 1), (-.21, -1)))]
PRIETENI = dict(p_arici=(arici, 1.2), p_motan=(motan, 1.1), p_catel=(catel, 1.15), p_magar=(magar, .98))

# ---------- oamenii ----------
def om(camasa, jos, par, piele='#f6c39c', fusta=False, sort=None, sal=None, palarie=None, pc='#e8c06a', mustata=False, barba=False, cozi=False, vesta=None, up=.2, low=.12, tilt=.0, ce=None):
    """Sătean cu cap mare și mâini groase; privește spre +x, cu capul întors spre noi."""
    s = mat(piele, .6, edge=0, sss=.1, brush=.02); c = mat(camasa, .85, brush=.04, ao=.6); j_ = mat(jos, .85, brush=.04, ao=.6); g = mat('#6b4226', .7); r = random.Random(5)
    if fusta: lathe(j_, [(0, .07), (.2, .06), (.225, .1), (.19, .24), (.13, .38), (0, .38)], seg=30); [tube(mat('#d8483a' if k else '#fff0d2', .8), [(.222 * math.cos(a), .222 * math.sin(a), .115 + .035 * k) for a in [i * .3307 for i in range(20)]], .009) for k in (0, 1)]
    for q in (1, -1): not fusta and tube(j_, [(0, q * .07, .34), (.01, q * .085, .08)], .078, .06); ball(g, .07, (.035, q * .085, .045), (1.45, 1, .7))
    blob(c, [(0, 0, .44, .135, .16, .13), (.01, 0, .54, .12, .14, .1)], .018, 5); tube('#a8582c', [(.142 * math.cos(a), .165 * math.sin(a), .375) for a in [i * .3307 for i in range(20)]], .02)
    if vesta:
        for q in (1, -1): blob(mat(vesta, .85, brush=.04), [(.03, q * .1, .5, .125, .085, .13), (.03, q * .09, .42, .13, .09, .08)], .018, 4)
    if sort: lathe(mat(sort, .85, brush=.03), [(.15, .37), (.205, .22), (.238, .11), (.23, .1), (.15, .22), (.14, .37)], (.015, 0, 0), seg=20, scale=(1, .78, 1))
    hold = Vector((.17, .16, .43))
    for q in (1, -1): h_ = hold if (ce and q > 0) else Vector((.1, q * .2, .33)); tube(c, [(0, q * .135, .56), (.03, q * .2, .46), tuple(h_)], .058, .05); ball(s, .052, h_ + Vector((.03, 0, -.01)), (1.1, 1, .95))
    with Rec() as h:
        K = Vector((.03, 0, .8)); blob(s, [(.03, 0, .82, .185, .19, .185), (.07, 0, .74, .15, .165, .11)], .018, 6); ball(mat('#f0a07c', .55, edge=0, sss=.12), .048, (.232, 0, .785), (.85, 1, .9)); P = proto(lambda: None if False else ball(s, .01))
        for q in (1, -1): ball(s, .045, (.02, q * .195, .8), (.6, .6, 1)); ball(mat('#f79a86', edge=0), .045, (.175, q * .115, .75), (.45, 1, .7)); tube(mat(par if not (barba or mustata) else '#8c7b6c', edge=0), [(.198, q * .04, .955), (.186, q * .09, .965), (.155, q * .14, .93)], .015, .009)
        ochi((.158, .078, .855), .066, s, (-.05, .12), .6, up * .45, low, .35 + tilt, .2, '#4a3024' if fusta else None); tube(mat('#a84838', edge=0), [(.17, -.095, .735), (.2, -.05, .703), (.212, 0, .694), (.2, .05, .703), (.17, .095, .735)], .012)
        H = [proto(lambda k_=k_: leaf(F(k_, .05), .13, .035, bend=-.3, seg=4)) for k_ in (tone(par, .06), par, tone(par, -.06))] if isinstance(par, str) else None
        cap_ = ball(mat(par, .8, edge=0), .198, (-.015, 0, .835), (1, 1.02, .98))
        for v in cap_.data.vertices:
            w = cap_.matrix_world @ v.co if False else v.co
            if w.x > .07: v.co.x = .07 + (w.x - .07) * .1
        fur(cap_, H, 330, lambda q_: (.25 if q_.z > .95 else -.1, q_.y * 2, -1), 1.0, .12, 6, lambda q_, n: q_.x < .1 and q_.z > .7)
        if cozi:
            for q in (1, -1): [ball(mat(par if k % 2 else tone(par, .05), .8), .05 - .003 * k, (.03 + .01 * k, q * (.2 + .012 * k), .72 - .055 * k), (1, 1, .9)) for k in range(5)]; ball('#d8483a', .032, (.08, q * .26, .45))
        if mustata: [blob(mat(par, .85, edge=0), [(.225, q * .03, .745, .035, .04, .028), (.215, q * .08, .74, .028, .04, .022), (.19, q * .12, .755, .018, .025, .016)], .01, 2) for q in (1, -1)]
        if barba: b_ = blob(mat(par, .85, edge=0), [(.12, 0, .68, .12, .15, .09), (.15, 0, .6, .08, .09, .08)], .016, 4); fur(b_, H, 160, lambda q_: (.2, 0, -1), .9, .2, 3)
        if sal:
            m = mat(sal, .8, brush=.04); o = ball(m, .215, (-.012, 0, .835), (1, 1.02, 1.0)); [setattr(v.co, 'x', min(v.co.x, .1 - .35 * max(0, -v.co.z))) for v in o.data.vertices]; tube(m, [(.1 - .02 * abs(math.sin(a)), .2 * math.sin(a), .845 + .19 * math.cos(a)) for a in [-2.5 + 5 * i / 16 for i in range(17)]], .026); ball(m, .04, (.1, 0, .65)); [leaf(m, .13, .05, (.1, q * .02, .64), (q * 2.3, .3, 0), .3, 5) for q in (1, -1)]
            [ball(F(('#fff0d2', '#ffd23a')[k % 2]), .02, (.215 * d.x - .012, .22 * d.y, .835 + .215 * d.z), seg=8) for k, d in enumerate([Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) for a, b in ((1.2, .3), (1.9, .7), (2.6, .2), (1.2, 1.0), (-1.2, .3), (-1.6, .9), (3.1, .9), (.4, 1.2), (1.6, -.3))])]
        m = mat(pc, .85, brush=.04, grain=None)
        if palarie == 'paie': lathe(m, [(.36, .0), (.35, .02), (.2, .035), (.185, .12), (.13, .17), (0, .18), (0, .0)], (-.01, 0, .95), (.0, -.12, 0), seg=30); tube('#d8483a', [(-.01 + .197 * math.cos(a), .197 * math.sin(a), .985 - .02 * math.cos(a) * -1) for a in [i * .3307 for i in range(20)]], .02)
        if palarie == 'clop': o = lathe(m, [(0, -.02), (.21, -.02), (.215, .05), (.19, .2), (.12, .29), (0, .31)], (-.015, 0, .93), (.06, -.12, 0), seg=26); Q = [proto(lambda c_=c_: leaf(mat(c_, **VEG), .055, .015, bend=.6, seg=3)) for c_ in (pc, tone(pc, .06))]; fur(o, Q, 330, lambda q_: (.4 * math.sin(q_.y * 50), .4 * math.cos(q_.x * 50), -1), 1.0, .4, 4)
        if palarie == 'sapca': o = ball(m, .215, (-.02, 0, .93), (1.03, 1.04, .62)); cyl(m, .15, .03, (.13, 0, .92), (0, .16, 0), bevel=.012, scale=(.8, 1, 1)); ball(m, .03, (-.02, 0, 1.06))
    cap(h.o, (.02, 0, .66), .5, 0, .05); ce and ce(hold)
def _cos(p): lathe(mat('#d9a556', .85, grain='z'), [(0, 0), (.08, 0), (.11, .1), (.095, .1), (.07, .02), (0, .02)], p + Vector((.05, .02, -.14)), seg=18); [ball(mat(c, .4), .042, p + Vector((.05 + .05 * math.cos(a), .02 + .05 * math.sin(a), -.03))) for c, a in (('#e3261c', 0), ('#ffd447', 1.6), ('#e3261c', 3.1), ('#8bc63c', 4.7))]
def _undita(p): tube('#a8582c', [p + Vector((-.05, 0, -.2)), p + Vector((.05, .16, .25)), p + Vector((.12, .42, .62))], .016, .007); tube('#ffffff', [p + Vector((.12, .42, .62)), p + Vector((.2, .5, .1))], .004)
def _bat(p): tube(mat('#8a5a36', .8, grain='z'), [p + Vector((.06, 0, -.42)), p + Vector((.04, 0, .1)), p + Vector((.0, 0, .2)), p + Vector((-.07, 0, .17))], .02)
OAMENI = dict(ruja=lambda: om('#fff6e6', '#5a3f66', '#d6cdc2', fusta=True, sort='#fff0d2', sal='#d8483a', up=.4, low=.25, ce=_cos), toader=lambda: om('#fff6e6', '#8a6a48', '#5a4030', vesta='#6d4c33', palarie='clop', pc='#4a3a3a', mustata=True, up=.38, tilt=-.15, ce=_bat),
    lica=lambda: om('#5fb0dc', '#3f5f8a', '#c26a2c', palarie='paie', up=.12, low=.35, ce=_undita), anca=lambda: om('#ffc84a', '#2f8a80', '#6b3424', fusta=True, sort='#fff6e6', cozi=True, up=.1, low=.2), miron=lambda: om('#9aa85a', '#6b5644', '#efe8de', palarie='sapca', pc='#4f7a52', barba=True, mustata=True, up=.45, tilt=.25), sora=lambda: om('#f08fa8', '#7a4b86', '#3a2a34', fusta=True, sort='#fff0d2', cozi=True, up=.25, low=.1, ce=_cos))
