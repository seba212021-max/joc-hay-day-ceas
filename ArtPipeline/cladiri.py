"""Clădirile de producție, hambarul și silozul: fiecare cu o siluetă care se recunoaște dintr-o privire. Fața este spre +x, flancul văzut spre +y."""
from kit import *
from gospodarie import *
from lanuri import tufa, foaie, V, _dovleac
abur = lambda *a: None   # aburul și fumul se pun în joc, din particule, doar cât clădirea lucrează
CREM, ALB, ROSU, ALBAS, AUR = '#fff1d6', '#fffaf0', '#e0412f', '#2f7fd0', '#ffc52e'
def j(r, a): return r.uniform(-a, a)
def var(c=CREM): return mat(c, .85, brush=.012, ao=.18, glow=.09)
def cald(p, k=.045, l=.03): t = min(1, max(0, p.z / 1.1)); return Vector((p.x * (1 + k * math.sin(math.pi * t)) + l * p.z * p.z * .3, p.y * (1 + k * math.sin(math.pi * t)) - .02 * p.z, p.z))
def pereti(w, d, h, brau=ALBAS, c=CREM, stalpi=True, front=None):
    """Casă văruită cu brâu pictat și stâlpi la colțuri; `front` = înălțimea frontonului."""
    p = var(c); box(p, (w, d, h), (0, 0, .02), bevel=.07); box(mat(brau, .7, brush=.045), (w + .07, d + .07, .19), bevel=.05); box(mat(tone(brau, .12, 0, -.2), .7), (w + .05, d + .05, .035), (0, 0, .21), bevel=.015)
    if front: poly(p, [(-w / 2, 0), (w / 2, 0), (0, front)], d - .04, (0, 0, h - .02), bevel=.02)
    if stalpi: [box(lemn('#c9803f', 'z'), (.12, .12, h), (s * (w / 2 - .01), d / 2, .04), bevel=.035) for s in (1, -1)]; box(lemn('#c9803f', 'z'), (.12, .12, h), (w / 2, -d / 2 + .01, .04), bevel=.035)
def snop(w, d, h, z, cols=('#b98a3c', '#cfa04a', '#e3b95c', '#f0cd74'), over=.22, n=1500, seed=1):
    """Acoperiș de stuf în patru ape: snopi culcați pe pantă, mai deschiși spre vârf."""
    r = random.Random(seed); W, D = w / 2 + over, d / 2 + over; bm = bmesh.new(); a = [bm.verts.new((x * W, y * D, 0)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; q = max(.02, (D - W)); t = [bm.verts.new((0, s * q, h)) for s in (1, -1)] if D > W + .05 else [bm.verts.new((0, 0, h))]
    f = [(a[0], a[1], t[0]), (a[1], a[2], t[-1], t[0]) if len(t) > 1 else (a[1], a[2], t[0]), (a[2], a[3], t[-1]), (a[3], a[0], t[0], t[-1]) if len(t) > 1 else (a[3], a[0], t[0])]; [bm.faces.new(k) for k in f]; bm.faces.new(a[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=7, use_grid_fill=True)
    import kit; o = kit._add(bm, 'stuf', mat(cols[0], .9, edge=0), (0, 0, z), smooth=False); P = [proto(lambda c=c: [leaf(mat(c, glow=.05, **VEG), .2, .02, (.022 * (i - 1.5), 0, 0), (0, .06 * (i - 1.5), 0), .12, 4) for i in range(4)]) for c in cols]
    fur(o, P, n, lambda p: (p.x * (1 if abs(p.x) / W > abs(p.y) / D - (q / D if len(t) > 1 else 0) else .15), p.y * .8 if len(t) == 1 or abs(p.y) > q else 0, -h * 1.1), 1.0, .16, seed, lambda p, nn: nn.z > .05, lambda p: min(3, max(0, int((p.z - z) / h * 3 + r.uniform(0, 1.6)))))
def copertina(w, L_, z, x, y=0, c=(ROSU, ALB), n=7, tilt=.42, face='x'):
    """Copertină din pânză în dungi, cu volănașe rotunde."""
    with Rec() as q:
        for k in range(n): m = mat(c[k % 2], .8, brush=.03); u = (k - (n - 1) / 2) * w / n; box(m, (L_, w / n * 1.02, .05), (L_ / 2 * math.cos(tilt), u, -L_ / 2 * math.sin(tilt)), (0, tilt, 0), .02); cyl(m, w / n / 2, .05, (L_ * math.cos(tilt) - .02, u, -L_ * math.sin(tilt) - .01), (0, math.pi / 2, 0), bevel=.015, seg=16)
    q.group(loc=(x, y, z), rot=(0, 0, 0 if face == 'x' else math.pi / 2))
def horn(x, y, z, h=.55, c=('#c9684a', '#b9563c', '#d97f5c'), q=.24):
    with Rec() as g: n = round(h / .1); [box(mat(c[(k * 2) % 3], .8), (q, q, .105), (0, 0, k * h / n), (0, 0, .05 * (-1) ** k), .025) for k in range(n)]; box(mat('#d8c8ae', .8), (q + .1, q + .1, .08), (0, 0, h), bevel=.03); [cyl(mat('#a8503a'), q * .27, .12, (0, s * q * .28, h + .07), bevel=.02) for s in (1, -1)]
    g.group(loc=(x, y, z), rot=(0, .03, 0))
def firma(x, y, z, f, s=.4, c='#e0a866'):
    """Firmă rotundă de lemn cu produsul mare, sculptat, în față."""
    with Rec() as q: cyl(lemn('#a5652f'), s * .62, .06, (0, 0, 0), (0, math.pi / 2, 0), bevel=.025); cyl(mat(ALB, .8), s * .53, .07, (.005, 0, 0), (0, math.pi / 2, 0), bevel=.02); f()
    q.group(loc=(x, y, z), rot=(0, -.1, 0))
def masa(x, y, w=.45, d=.9, h=.38, a=0, sus=None, fata=None):
    r = random.Random(3)
    with Rec() as t:
        n = max(2, round(w / .2)); [box(lemn(('#d99a55', '#c98a45', '#e0a866')[k % 3], 'y'), (w / n, d, .07), (-w / 2 + (k + .5) * w / n, 0, h), (0, 0, j(r, .02)), .02) for k in range(n)]; [tube(lemn('#a5652f', 'z'), [(p * w * .38, b * d * .42, h), (p * w * .44, b * d * .45, 0)], .042, .036) for p in (1, -1) for b in (1, -1)]
        if fata: box(mat(fata, .85, brush=.03), (w + .05, d * .62, .02), (0, 0, h + .065), bevel=.01); [ball(mat(fata, .85), .06, (w / 2 + .02, (k - 2) * d * .13, h + .03), (.3, 1, 1)) for k in range(5)]
        sus and sus(h + .075)
    t.group(loc=(x, y, 0), rot=(0, 0, a))
def borcan(x, y, z, c='#d8264a', k=1, cap='#fff0d2'):
    ball(mat(c, .15, ao=.3, glow=.08, brush=0), .075 * k, (x, y, z + .075 * k), (1, 1, 1.1)); cyl(mat('#ffffff', .2, glow=.05), .058 * k, .02 * k, (x, y, z + .145 * k), bevel=.004); ball(mat(cap, .8), .075 * k, (x, y, z + .165 * k), (1, 1, .5)); ball(mat('#ffffff', .2, glow=.5, edge=0, ao=0), .016 * k, (x + .062 * k, y + .02 * k, z + .1 * k))
def roata(x, y, z, R=.28, c=ROSU, ax='y'):
    with Rec() as q: tube(lemn(c), [(R * math.cos(a), 0, R * math.sin(a)) for a in [k * .2618 for k in range(25)]], .042); [tube(lemn(tone(c, .06)), [(0, 0, 0), (R * math.cos(a), 0, R * math.sin(a))], .024) for a in [k * .7854 for k in range(8)]]; ball(mat(AUR, .4, .5), .06)
    q.group(loc=(x, y, z), rot=(0, 0, 0 if ax == 'y' else math.pi / 2))
def piatra_zid(x, y, w, d, h, seed=1, c=('#c9bda6', '#b5a993', '#d8ccb5', '#a89c88')):
    """Zid din bolovani rotunjiți."""
    r = random.Random(seed); box(mat('#94866f', .9), (w * .9, d * .9, h * .97), (x, y, 0), bevel=.03); n = max(2, round(h / .16))
    for k in range(n):
        for face, u0, off in (('x', d, w / 2), ('y', w, d / 2)):
            m = max(2, round(u0 / .2))
            for i in range(m): u = -u0 / 2 + (i + .5 + .25 * (-1) ** k * (m > 2)) * u0 / m; u = max(-u0 / 2 + .06, min(u0 / 2 - .06, u)); p = (x + off - .03, y + u, (k + .5) * h / n) if face == 'x' else (x + u, y + off - .03, (k + .5) * h / n); ball(mat(r.choice(c), .88, brush=.05), .5, p, tuple(v * r.uniform(.9, 1.08) for v in ((.17, u0 / m * 1.02, h / n * 1.04) if face == 'x' else (u0 / m * 1.02, .17, h / n * 1.04))), seg=14)
def jur(*f): [k() for k in f]

def moara():
    st = mat('#fff1d6', .85, brush=.02, ao=.3, glow=.06)
    with Rec() as q:
        lathe(st, [(0, .0), (.74, 0), (.72, .3), (.6, .95), (.5, 1.5), (0, 1.5)], seg=30); lathe(mat(ALBAS, .7, brush=.045), [(.6, 0), (.775, 0), (.765, .2), (.6, .2)], seg=30); [lathe(lemn('#c9803f'), [(.5, 0), (R, 0), (R, .08), (.5, .08)], (0, 0, z), seg=30) for R, z in ((.635, .92), (.56, 1.44))]
        for k in range(9): a = k * .6981 + .35; R = .69; rhombi((ROSU, AUR)[k % 2], 0, 0, 0, .1).__class__; o = box(mat((ROSU, AUR)[k % 2], .7), (.04, .1, .1), (.665 * math.cos(a), .665 * math.sin(a), .58)); o.rotation_euler = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-.18, 3, 'Y') @ Matrix.Rotation(math.pi / 4, 3, 'X')).to_euler()
        usa('x', 0, .715, .36, .58, ALBAS)
    warp(q.o, lambda p: p, .3, .02, 4); fereastra('y', 0, .98, .6, .24, .26, flori=True)
    r = random.Random(3); W = [('#a8783a', '#c4964a'), ('#c4964a', '#dcb25c'), ('#dcb25c', '#f0cd74'), ('#f0cd74', '#f8dd90')]
    lathe(mat('#a8783a', .9, edge=0), [(0, 0), (.74, -.06), (.7, .04), (.42, .42), (.12, .82), (0, .92)], (0, 0, 1.5), seg=26); P = [proto(lambda c=c: [leaf(mat(k, glow=.05, **VEG), .24, .024, (.025 * (i - 1.5), 0, 0), (0, .06 * (i - 1.5), 0), .15, 4) for i, k in enumerate(c * 2)]) for c in W]; S = [[] for _ in W]
    for t in range(9):
        z = .02 + .86 * t / 8.5; R = .76 * (1 - z / .97) ** .8 + .02; n = int(12 + 60 * R)
        for k in range(n): a = (k + r.random() * .7) * 6.283 / n; d = Vector((.62 * math.cos(a), .62 * math.sin(a), -.86)).normalized(); x = Vector((-math.sin(a), math.cos(a), 0)); S[min(3, int(t / 2.4 + r.random() * .9))].append(((R * math.cos(a), R * math.sin(a), 1.5 + z + .11), r.uniform(.85, 1.15), Matrix((x, d.cross(x), d)).transposed()))
    [inst(p, s) for p, s in zip(P, S)]; lathe(mat('#dcb25c', .9), [(0, .3), (.1, .2), (.2, 0), (0, 0)], (0, 0, 2.28), seg=20); tube(lemn('#b0502c'), [(.17 * math.cos(a), .17 * math.sin(a), 2.33) for a in [k * .5236 for k in range(13)]], .03); ball(mat(AUR, .3, .6), .07, (0, 0, 2.5)); cyl(lemn('#8a5230'), .09, .3, (.55, 0, 1.66), (0, math.pi / 2, 0), bevel=.03)
    sac(.72, .62, 0, .17, a=.4); sac(.4, .86, 0, .15, '#e3bd83', '#ffd447'); sac(.68, .86, 0, .12, fill='#ffd447'); butoi(-.35, .92, 0, .15, .34); tufa(.2, -.95, .22, 4, flori='#ffd23a', n=420); tufa(-.85, .7, .22, 6, n=400); slabs([(1.0, 0, .17), (1.2, .16, .12)], 2)
def pale(t):
    """Paletele morii, un sfert de tură în 8 cadre."""
    with Rec() as q:
        ball(mat(ROSU, .5), .12, (.06, 0, 0), (.8, 1, 1)); ball(mat(AUR, .3, .6), .06, (.15, 0, 0))
        for k in range(4):
            with Rec() as p: box(lemn('#a5652f', 'z'), (.05, .065, 1.02), bevel=.02); box(mat('#fff6e0', .85, brush=.03, glow=.05), (.03, .26, .72), (.0, .17, .27), (0, 0, .12), .03); [box(lemn('#d99a55'), (.045, .3, .035), (.02, .16, .27 + .175 * i), bevel=.012) for i in range(5)]; box(lemn('#d99a55', 'z'), (.045, .035, .74), (.02, .3, .26), bevel=.012); box(mat(ROSU if k % 2 else ALBAS, .8), (.035, .25, .15), (.004, .17, .83), (0, 0, .12), .02)
            p.group(rot=(k * math.pi / 2 + t * math.pi / 2, 0, 0))
    q.group(loc=(.86, 0, 1.68), rot=(0, -.06, 0))
def laptarie():
    with Rec() as q: pereti(1.35, 1.5, .84, ALBAS, '#f4fbff', front=.62); tigle(1.42, 1.5, .7, .86, .2, .235, .27, 5, ('#4a9ad8', '#3a86c6', '#69b2e6', '#2f76b4')); box(lemn('#fff3dc'), (1.02, .08, .13), (.42, .96, 1.24), (0, .78, 0), .03); box(lemn('#fff3dc'), (1.02, .08, .13), (-.42, .96, 1.24), (0, -.78, 0), .03); usa('x', -.3, .69, .4, .62, '#fffaf0', .04); fereastra('x', .38, .4, .69, .28, .3, ALBAS); fereastra('y', 0, .4, .77, .3, .3, ALBAS)
    warp(q.o, cald, .26, .018, 2)
    def bidon(x, y, k=1, c='#dfe8ec'): m = mat(c, .3, .45, brush=.03, edge=.8); lathe(m, [(0, 0), (.17 * k, 0), (.18 * k, .03 * k), (.17 * k, .3 * k), (.1 * k, .4 * k), (.1 * k, .46 * k), (.135 * k, .49 * k), (.13 * k, .54 * k), (0, .56 * k)], (x, y, 0), seg=24); [tube(m, [(x, y + s * .165 * k, .3 * k), (x, y + s * .22 * k, .37 * k), (x, y + s * .11 * k, .42 * k)], .016 * k) for s in (1, -1)]; lathe(mat(ALBAS, .6), [(.16 * k, 0), (.183 * k, 0), (.183 * k, .05 * k), (.16 * k, .05 * k)], (x, y, .14 * k), seg=24)
    bidon(.96, .55, 1.25); bidon(.98, .14, .95); bidon(.72, .9, .85); firma(.12, .99, 1.12, lambda: None, .1) if False else None
    masa(-.25, 1.02, .8, .34, .3, 0, lambda z: [(cyl(mat('#ffc83a', .5, ao=.4), .15, .13, (-.2, 0, z), bevel=.03), cyl(mat('#e03c30', .5), .152, .05, (-.2, 0, z + .04), bevel=.01)), cyl(mat('#ffd75e', .5), .12, .1, (.14, 0, z), bevel=.025), cyl(mat('#fff3c4', .5), .1, .08, (.14, 0, z + .1), bevel=.025)])
    with Rec() as k:   # clopot mare de vacă pe coamă
        lathe(mat(AUR, .35, .55), [(0, .34), (.09, .33), (.12, .26), (.2, .03), (.215, 0), (0, 0)], seg=24); ball(mat('#a8741a', .5), .06, (0, 0, -.02)); tube(mat(ROSU, .7), [(0, -.07, .33), (0, 0, .42), (0, .07, .33)], .028)
    k.group(loc=(.62, 0, 1.18), rot=(0, -.2, 0)); tube(lemn('#8a5230'), [(.35, 0, 1.55), (.66, 0, 1.62)], .04); tufa(-.95, .85, .22, 3, flori='#ffffff', n=420); tufa(.85, -.85, .2, 5, flori='#8fb8ff', n=400); slabs([(1.0, -.32, .16), (1.22, -.2, .11)], 4)
def adapost(w, d, h, cols=TIGLA, roof=.5, seed=1, c='#c9803f', dx=0):
    """Șopron deschis pe patru stâlpi, cu acoperiș greu."""
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2): tube(lemn(c, 'z'), [(x, y, 0), (x * 1.02, y, h / 2), (x, y, h)], .075, .062); box(lemn('#a5652f'), (.17, .17, .08), (x, y, 0), bevel=.025); [tube(lemn(c), [(x, y, h - .28), (x * (1 - .28 / (w / 2)) if a else x, y if a else y * (1 - .28 / (d / 2)), h - .02)], .035) for a in (0, 1)]
    [box(lemn(c, 'y'), (.1, d + .15, .11), (s * w / 2, 0, h - .04), bevel=.03) for s in (1, -1)]; [box(lemn(c, 'x'), (w + .15, .1, .11), (0, s * d / 2, h - .02), bevel=.03) for s in (1, -1)]; tigle(w + .12, d, roof, h + .05, .2, .235, .27, seed, cols)
SIND = ('#a87446', '#94623a', '#bd8854', '#855632')
def vas(x, y, z, R=.3, h=.3, c='#d9803f', plin='#c98a3a', met=.5):
    m = mat(c, .35, met, brush=.04, edge=.9); lathe(m, [(0, 0), (R * .75, .01), (R, h * .4), (R * .98, h), (R * 1.1, h + .03), (R * 1.08, h + .06), (R * .92, h + .04), (R * .88, h * .7), (0, h * .7)], (x, y, z), seg=30); cyl(mat(plin, .3, glow=.06), R * .92, .02, (x, y, z + h * .86), bevel=.004); [tube(m, [(x + s * R * .2, y + q * R * 1.0, z + h * .8), (x + s * R * .1, y + q * R * 1.3, z + h * .85), (x - s * R * .2, y + q * R * 1.0, z + h * .8)], .025) for s in (1,) for q in (1, -1)]
def zaharie():
    with Rec() as q: adapost(.8, 1.35, 1.25, SIND, .5, 3)
    warp(q.o, lambda p: p + Vector((-.5, 0, 0)), .3, .025, 3); piatra_zid(.42, -.1, .8, .8, .34, 2); ball(mat('#ff7a1c', glow=.8, **VEG), .2, (.8, -.1, .06), (.3, 1, .8)); flacara(.84, -.1, .0, .8); vas(.42, -.1, .34, .4, .36, '#d9803f', '#fff3dc'); [ball(mat('#fffaf0', .5, glow=.1), .07, (.42 + .22 * math.cos(k * 1.3), -.1 + .22 * math.sin(k * 1.3), .68), (1, 1, .6)) for k in range(6)]; tube(lemn('#c98a45'), [(.4, .0, .55), (.3, .4, 1.15)], .025)
    abur(.1, -.1, .85, 2)
    for x, y, a in ((.92, .72, .2), (.5, 1.02, -.1)):
        def f(r, s): [(ball(mat('#fff0d2', .5, ao=.5), .1, (i * .11, k * .11, .24 + .03 * ((i + k) % 2)), (1, 1, .95)), [foaie(V('#7fc03a'), .12, .035, (i * .11, k * .11, .32), (0, .4 + .2 * q, q * 2.1), .5, 4) for q in range(3)]) for i in (-1, 1) for k in (-1, 0, 1)]
        ladita(x, y, 0, .44, f, a, 2)
    for x, y, q in ((1.12, .2, .19), (1.12, -.3, .15)): cyl(mat(ALB, .6, glow=.08, ao=.3), q * .75, .3, (x, y, 0), r2=q * .5, bevel=.05); ball(mat(ALB, .6, glow=.08), q * .5, (x, y, .3), (1, 1, .6)); cyl(mat(ALBAS, .7), q * .77, .09, (x, y, .05), r2=q * .71, bevel=.01)
    sac(-.5, .95, 0, .17, fill='#ffffff'); sac(-.2, 1.0, 0, .13, fill='#ffffff'); busteni(.75, -.78, 0, 3, .5, 0, .08); tufa(-.92, .6, .2, 7, flori='#ff8fae', n=400)
def floricele():
    al = mat(ALB, .7, brush=.02, glow=.06); ro = mat(ROSU, .65, brush=.03)
    with Rec() as q:
        box(ro, (.86, 1.3, .5), (0, 0, .34), bevel=.09); [box(al, (.88, .13, .46), (.0, -.52 + .26 * k, .36), bevel=.03) for k in range(5)]; box(mat(AUR, .4, .4), (.94, 1.38, .08), (0, 0, .82), bevel=.03); box(mat(AUR, .4, .4), (.94, 1.38, .07), (0, 0, .32), bevel=.03)
        box(mat('#ffe9a8', .3, glow=.25, edge=0), (.6, 1.0, .5), (-.02, 0, .9), bevel=.05); [tube(mat(AUR, .4, .4), [(x, y, .88), (x, y, 1.5)], .032) for x in (.34, -.34) for y in (.58, -.58)]
    warp(q.o, lambda p: p, .3, .015, 6); r = random.Random(1); P = [proto(lambda c=c: [ball(mat(c, .7, glow=.12, ao=.4), .046, (.036 * math.cos(a), .036 * math.sin(a), .01 * k), seg=9) for k, a in enumerate((0, 1.5, 3.1, 4.6))]) for c in ('#fffdf2', '#fff2c4', '#ffe9a0')]
    inst(P, [((.3 * r.uniform(-1, 1.12), .5 * r.uniform(-1, 1.03), .92 + .5 * r.random() ** .7), r.uniform(.85, 1.25), (r.random() * 6, r.random() * 6, 0)) for _ in range(300)]); inst(P, [((.5 + j(r, .12), j(r, .5), .9 + .03 * r.random()), 1, (0, 0, r.random() * 6)) for _ in range(22)]); inst(P, [((.75 + j(r, .3), j(r, .8), .03), .9, (0, 0, r.random() * 6)) for _ in range(16)])
    with Rec() as q:   # pânza în dungi, cu un con uriaș de floricele deasupra
        n = 12
        for k in range(n):
            bm = bmesh.new(); a, b = k * 6.283 / n, (k + 1) * 6.283 / n; R = lambda t, w: Vector((w * .66 * math.cos(t), w * .95 * math.sin(t), 0)); vs = [bm.verts.new(R(a, .12) + Vector((0, 0, .42))), bm.verts.new(R(b, .12) + Vector((0, 0, .42))), bm.verts.new(R(b, .7) + Vector((0, 0, .2))), bm.verts.new(R(b, 1)), bm.verts.new(R((a + b) / 2, 1.0) + Vector((0, 0, -.11))), bm.verts.new(R(a, 1)), bm.verts.new(R(a, .7) + Vector((0, 0, .2)))]; bm.faces.new(vs); import kit; o = kit._add(bm, 'pânză', ro if k % 2 else al, smooth=False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .05
    q.group(loc=(0, 0, 1.5))
    with Rec() as q:
        for k in range(10): a = k * .6283; tube(ro if k % 2 else al, [(.13 * math.cos(a), .13 * math.sin(a), 0), (.22 * math.cos(a), .22 * math.sin(a), .38)], .045, .075, 8)
        ball(mat('#fff2c4', .7), .2, (0, 0, .4), (1, 1, .8)); inst(P, [((.2 * math.cos(a) * math.cos(b), .2 * math.sin(a) * math.cos(b), .42 + .22 * math.sin(b)), 1.3, (a, b, 0)) for a, b in [(k * 2.4, 1.5 * k / 34) for k in range(34)]])
    q.group(loc=(0, 0, 1.88), rot=(0, .12, 0)); [roata(x, s * .74, .3, .3, AUR) for x in (.0,) for s in (1, -1)]; tube(lemn('#c98a45'), [(-.4, -.3, .5), (-.95, -.3, .62)], .035); tube(lemn('#c98a45'), [(-.4, .3, .5), (-.95, .3, .62)], .035); sac(.75, .75, 0, .17, fill='#ffd447'); sac(.98, .5, 0, .13, fill='#ffd447'); tufa(-.7, 1.0, .2, 5, flori='#ffd23a', n=400)
def carnat(x, y, z, a=0, c='#b8432e', L_=.2): blob(mat(c, .4, ao=.4, brush=.03), [(x + math.cos(a) * L_ * (t - .5), y + math.sin(a) * L_ * (t - .5), z + .015 * math.sin(3 * t), .05, .05, .045) for t in (0, .25, .5, .75, 1)], .014, 3)
def gratar():
    piatra_zid(-.1, 0, 1.0, 1.35, .5, 4); box(mat('#4a2a1c', .9), (.5, 1.0, .1), (.2, 0, .43), bevel=.03); r = random.Random(4)
    [ball(mat(('#ff6a14', '#ff9a2c', '#6b3020')[k % 3], .8, glow=(.9, 1.0, .1)[k % 3], ao=0), .055, (.2 + j(r, .2), j(r, .45), .53), (1, 1, .8), seg=8) for k in range(48)]; [box(mat('#4f4a4a', .4, .6), (.56, .028, .028), (.2, -.48 + .12 * k, .62), bevel=.008) for k in range(9)]; [box(mat('#4f4a4a', .4, .6), (.03, 1.06, .03), (.2 + s * .27, 0, .615), bevel=.008) for s in (1, -1)]
    [carnat(.2 + .16 * (k % 2 - .5) * 1.6, -.38 + .125 * k, .68, .15, ('#b8432e', '#9c3522')[k % 2]) for k in range(4)]; [ball(mat('#a5562c', .5, ao=.4), .12, (.2, .2 + .2 * k, .68), (1.25, .75, .35)) for k in range(2)]; [box(mat('#5d2c18'), (.17, .018, .012), (.2, .16 + .2 * k + .04 * i, .72), (0, 0, .5), .004) for k in range(2) for i in range(3)]
    with Rec() as q:   # hota și hornul de cărămidă
        r2 = random.Random(2); C = ('#c9684a', '#b9563c', '#d97f5c', '#aa4c36')
        for k in range(12):
            w = 1.3 * (1 - k / 13) ** .8 + .26 if k < 7 else .36; m = max(2, round(w / .2)); [box(mat(r2.choice(C), .8, brush=.03), (.36 - .012 * min(k, 7), w / m * .96, .125), (-.38, -w / 2 + (i + .5) * w / m, .52 + k * .13), (0, 0, j(r2, .03)), .028) for i in range(m)]
        box(mat('#d8c8ae', .8), (.5, .52, .09), (-.38, 0, 2.08), bevel=.03)
    warp(q.o, lambda p: p, .3, .02, 1); abur(-.38, 0, 2.3, 3); [carnat(-.18, -.42 + .14 * k, 1.12 - .03 * abs(k - 3), 1.57, '#a83a28', .12) for k in range(7)]; tube('#c9a36a', [(-.17, -.52, 1.2), (-.17, 0, 1.08), (-.17, .52, 1.2)], .008)
    def sus(z): cyl(lemn('#dba05c'), .16, .03, (0, -.2, z), bevel=.01); [carnat(0, -.27 + .07 * k, z + .06, 0, '#c24a32', .15) for k in range(3)]; ball(mat('#f0b45e', .6), .13, (0, .16, z + .07), (1, 1.2, .75))
    masa(.35, .98, .42, .62, .34, 1.57, sus); busteni(.72, -.75, 0, 3, .5, .1, .085); tufa(-.85, .85, .22, 4, n=420); tufa(-.5, -1.0, .2, 8, flori='#ffd23a', n=380); butoi(.85, -.25, 0, .14, .32, '#5fb8dc')
def placintarie():
    with Rec() as q:
        lathe(var('#ffe3cf'), [(0, 0), (.7, 0), (.73, .3), (.72, .75), (0, .75)], seg=36); lathe(mat('#e8785a', .7, brush=.04), [(.6, 0), (.76, 0), (.76, .19), (.6, .19)], seg=36); usa('x', 0, .725, .42, .62, '#b9562f', .03)
        cr, um = mat('#e9a24a', .7, brush=.06, ao=.5), mat('#c4362e', .3, ao=.3, glow=.06); lathe(cr, [(0, 0), (.86, 0), (.98, .14), (1.02, .24), (.92, .27), (0, .27)], (0, 0, .74), seg=44); lathe(um, [(0, .34), (.5, .3), (.9, .22), (0, .1)], (0, 0, .76), seg=36)
        [ball(mat('#edb05a', .7, brush=.05, ao=.4), .135, (.97 * math.cos(a), .97 * math.sin(a), .99), (1, 1, .8), seg=16) for a in [k * .2618 for k in range(24)]]
        for t in (0, 1):
            for k in range(-2, 3): u = k * .34; e = math.sqrt(max(.05, .9 ** 2 - u * u)); p = [(s * e, u, 1.0 + .13 * (1 - (s * e) ** 2 - u * u) + .03 * ((round(s * 4) + k + t) % 2)) for s in [i / 4 for i in range(-4, 5)]]; o = tube(mat(('#f2bb66', '#e6a34c')[t], .7, brush=.06), [(b, a, c) if t else (a, b, c) for a, b, c in p], .075); o.scale.z = 1
    warp(q.o, lambda p: p, .3, .016, 2); [foaie(mat('#edb05a', .7, brush=.05), .3, .12, (0, 0, 1.13), (0, 1.15, a), .2, 6) for a in (.4, 1.9, 3.4, 4.9)]; abur(0, 0, 1.45, 3)
    fereastra('y', 0, .36, .73, .28, .28, '#e8785a'); r = random.Random(1)
    def sus(z):
        for y in (-.24, .1): lathe(mat('#e9a24a', .7), [(0, 0), (.11, 0), (.15, .07), (0, .08)], (0, y, z), seg=24); lathe(mat(('#f58a1f', '#8a2f5c')[y > 0], .3), [(0, .11), (.12, .07), (0, .05)], (0, y, z), seg=20)
    masa(.82, .74, .38, .72, .32, .65, sus); L_ = lambda: _dovleac(); 
    for x, y, k in ((.98, -.42, .85), (.75, -.72, .65)):
        with Rec() as g: _dovleac()
        g.group(loc=(x, y, 0), scale=k)
    sac(-.2, 1.0, 0, .15); tufa(-.8, .75, .22, 4, flori='#ff8fae', n=420); slabs([(.98, .0, .15), (1.2, .1, .11)], 3)
def presa():
    w = lemn('#c9803f', 'z')
    with Rec() as q:
        box(lemn('#a5652f', 'y'), (.95, 1.35, .16), (0, 0, .04), bevel=.05); [box(w, (.17, .17, 1.5), (0, s * .55, .16), bevel=.05) for s in (1, -1)]; box(lemn('#b9763a', 'y'), (.26, 1.45, .24), (0, 0, 1.52), bevel=.07); [box(mat(AUR, .4, .4), (.28, .07, .26), (0, s * .55, 1.51), bevel=.015) for s in (1, -1)]
    warp(q.o, lambda p: p, .3, .02, 3); m = mat('#8f8a86', .35, .6); cyl(m, .075, 1.0, (0, 0, .95), bevel=.02); [tube(m, [(.085 * math.cos(a), .085 * math.sin(a), 1.0 + k * .055 + .055 * a / 6.283) for a in [i * .7854 for i in range(9)]], .018, seg=6) for k in range(9)]; tube(lemn('#d99a55'), [(-.42, -.3, 1.86), (.42, .3, 1.86)], .045); [ball(mat(ROSU, .5), .07, (s * .42, s * .3, 1.86)) for s in (1, -1)]; ball(mat(AUR, .4, .4), .1, (0, 0, 1.93)); cyl(lemn('#a5652f'), .33, .1, (0, 0, .88), bevel=.03)
    for k in range(16): a = k * .3927; box(lemn(('#d99a55', '#c98a45', '#e6ad6a')[k % 3], 'z'), (.05, .13, .6), (.37 * math.cos(a), .37 * math.sin(a), .22), (0, 0, a), .018)
    [lathe(mat('#7f8790', .4, .5), [(.36, 0), (.415, 0), (.415, .06), (.36, .06)], (0, 0, z), seg=30) for z in (.3, .68)]; r = random.Random(2); [ball(mat(('#e3261c', '#ff8a1f', '#9cc83a')[k % 3], .35, ao=.4), .1, (.24 * math.cos(k * 2.4) * (k > 0), .24 * math.sin(k * 2.4) * (k > 0), .84)) for k in range(7)]
    tube(lemn('#8a5230'), [(.38, 0, .27), (.62, 0, .24)], .06); tube(mat('#ff9a1f', .15, glow=.25), [(.62, 0, .24), (.7, 0, .2), (.72, 0, .06)], .035, .028); butoi(.76, 0, 0, .2, .2, '#ff9a1f')
    def sus(z): [(lathe(mat(c, .12, glow=.12, brush=0), [(0, 0), (.055, 0), (.06, .13), (.025, .2), (.025, .25), (0, .25)], (0, y, z), seg=16), ball(mat('#d9a556'), .03, (0, y, z + .26), (1, 1, .8))) for y, c in ((-.25, '#ff9a1f'), (-.08, '#e3355c'), (.09, '#ffc93a'), (.26, '#e3355c'))]
    masa(.25, 1.0, .3, .75, .32, 1.57, sus); ladita(.9, .62, 0, .4, mormane('#e3261c', .085), .3, 2); ladita(-.7, .92, 0, .4, mormane('#ff8a1f', .085), -.1, 3); tufa(-.85, .4, .2, 4, n=380); tufa(.8, -.75, .22, 7, flori='#ffffff', n=420)
def razboi():
    with Rec() as q: adapost(.8, 1.5, 1.3, TIGLA, .5, 7)
    warp(q.o, lambda p: p + Vector((-.5, 0, 0)), .3, .025, 7); w = lemn('#d99a55', 'z')
    for s in (1, -1): box(w, (.1, .1, .95), (.28, s * .5, 0), bevel=.03); box(w, (.1, .1, .5), (-.35, s * .5, 0), bevel=.03); tube(w, [(.28, s * .5, .86), (-.38, s * .5, .42)], .045)
    [cyl(lemn('#b9763a', 'y'), .06, 1.12, (x, -.56, z), (-math.pi / 2, 0, 0), bevel=.02) for x, z in ((.3, .92), (.36, .3), (-.38, .46))]
    C = ('#d8332c', '#fff0d2', '#2f7fd0', '#fff0d2', '#ffc52e', '#d8332c', '#3a9a54', '#fff0d2', '#d8332c')
    for k, c in enumerate(C): z = .9 - .066 * (k + .5); box(mat(c, .9, brush=.05), (.045, .92, .068), (.365 + .008 * k, 0, z - .03), bevel=.012); [box(mat(('#2f7fd0', '#d8332c', '#d8332c')[k % 3], .9), (.05, .05, .05), (.37 + .008 * k, y, z - .022), (math.pi / 4, 0, 0), .008) for y in (-.36, -.18, 0, .18, .36) if c == '#fff0d2']
    tube(mat('#d8332c', .9), [(.42, 0, .33), (.62, 0, .1), (.98, 0, .05)], .02) if False else None
    for k, c in enumerate(('#d8332c', '#fff0d2', '#2f7fd0', '#ffc52e', '#2f7fd0', '#fff0d2', '#d8332c')): box(mat(c, .9, brush=.05), (.1, .72, .03), (.55 + .1 * k, 0, .02 + .012 * math.sin(k)), bevel=.012)
    def gh(x, y, z, c, q=.12): ball(mat(c, .9, ao=.5), q, (x, y, z)); [tube(mat(tone(c, .07), .9), [(x + q * 1.01 * math.cos(a) * math.cos(e), y + q * 1.01 * math.sin(a), z + q * 1.01 * math.cos(a) * math.sin(e)) for a in [i * .5236 for i in range(13)]], .012, seg=5) for e in (.2, .55, .9, 2.0)]
    def cos(r, s): gh(-.09, -.09, .26, '#d8332c'); gh(.1, -.08, .26, '#ffc52e'); gh(-.08, .1, .26, '#2f7fd0'); gh(.1, .1, .27, '#fff0d2'); gh(0, 0, .37, '#8a5fd6')
    ladita(.55, .98, 0, .46, cos, .1, 2); gh(.95, .72, .1, '#d8332c', .1); gh(-.15, .98, .13, '#fff6e6', .15); gh(-.42, 1.0, .11, '#fff6e6', .13); tufa(-.85, .85, .2, 4, flori='#ffd23a', n=400); tufa(.85, -.85, .2, 6, flori='#ff8fae', n=400)
def cazan():
    m = '#c9713a'; piatra_zid(0, 0, .95, .95, .26, 3); flacara(.46, .1, .02, .9); flacara(.1, .48, .02, .9); ball(mat('#ff7a1c', glow=.8, **VEG), .2, (.42, .42, .1), (.8, .8, .5))
    with Rec() as q: lathe(mat(m, .3, .55, brush=.04, edge=1.0), [(0, 0), (.38, .02), (.62, .24), (.66, .5), (.6, .68), (.66, .74), (.64, .79), (.55, .76), (.54, .55), (0, .5)], (0, 0, .24), seg=40); [tube(mat('#8a4a26', .4, .5), [(q_ * .2, .66 * s, .74), (q_ * .16, .82 * s, .78), (-q_ * .2, .66 * s, .74)], .035) for s in (1, -1) for q_ in (1,)]
    ball(mat('#c21f48', .2, glow=.1, ao=.3), .55, (0, 0, .93), (1, 1, .16)); r = random.Random(3); [ball(mat(('#e8386a', '#ff7f9c')[k % 2], .2, glow=.12), r.uniform(.035, .09), (.42 * math.cos(k * 2.4) * math.sqrt(k / 16), .42 * math.sin(k * 2.4) * math.sqrt(k / 16), 1.0), (1, 1, .7)) for k in range(16)]; tube(lemn('#e0a866'), [(.1, -.1, .9), (-.1, -.5, 1.62)], .04, .034); abur(.05, .05, 1.2, 3)
    for s, a in ((0, 0), (1, 2.1), (2, 4.2)): tube(lemn('#a5652f', 'z'), [(.86 * math.cos(a + .52), .86 * math.sin(a + .52), 0), (.03 * math.cos(a), .03 * math.sin(a), 2.05)], .05, .04) if False else None
    def sus(z): [borcan(0, -.32 + .16 * k, z, c, 1.15, t) for k, (c, t) in enumerate((('#d8264a', '#fff0d2'), ('#ff9a1f', '#d8332c'), ('#8a2f8a', '#fff0d2'), ('#d8264a', '#2f7fd0'), ('#ff9a1f', '#fff0d2')))]
    masa(.95, .1, .32, .95, .34, 0, sus, '#fff6e6'); ladita(.45, .98, 0, .42, mormane('#e2286a', .07, 4), .1, 5); ladita(-.1, 1.0, 0, .4, mormane('#c4122c', .07, 4), -.1, 6); sac(-.52, .95, 0, .15, fill='#ffffff'); busteni(.6, -.85, 0, 3, .45, 0, .08); tufa(-.85, .5, .24, 4, flori='#ff8fae', n=450)
def cofetarie():
    pk, cr = '#ffb9cc', '#fff6ec'
    with Rec() as q: lathe(var('#fff0e6'), [(0, 0), (.72, 0), (.74, .4), (.72, .72), (0, .72)], seg=40); lathe(mat('#f07fa4', .7, brush=.03), [(.6, 0), (.775, 0), (.775, .18), (.6, .18)], seg=40); usa('x', 0, .735, .42, .6, '#f07fa4', .02)
    warp(q.o, lambda p: p, .3, .014, 1)
    def etaj(R, z, h, c, g):
        lathe(mat(c, .6, brush=.03, ao=.35, glow=.05), [(0, 0), (R, 0), (R, h * .85), (R * .93, h), (0, h)], (0, 0, z), seg=44); m = mat(g, .5, glow=.08, ao=.35); lathe(m, [(0, .05), (R * .9, .05), (R * 1.03, 0), (R * 1.04, -.06), (R * .98, -.07), (0, 0)], (0, 0, z + h), seg=44); n = round(R * 13)
        [blob_(m, R, a * 6.283 / n, z + h - .03, .07 + .06 * ((a * 7) % 3)) for a in range(n)]; [ball(mat(cr, .5, glow=.08, ao=.4), .075, ((R + .0) * math.cos(a), (R + .0) * math.sin(a), z + .01), (1, 1, .85), seg=12) for a in [k * 6.283 / round(R * 38) for k in range(round(R * 38))]]
    def blob_(m, R, a, z, l): ball(m, .07, (R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), z - l * .5), (.75, .9, 1 + l * 6), seg=12)
    etaj(.92, .74, .36, '#ffd7e2', cr); etaj(.6, 1.12, .32, cr, '#f7809f'); etaj(.33, 1.46, .24, '#ffd7e2', cr); [ball(mat(('#e3261c', '#ffd23a', '#7fc0ff', '#9cd860')[k % 4], .3, glow=.06), .055, (.77 * math.cos(k * .524), .77 * math.sin(k * .524), 1.2), seg=12) for k in range(12)]; ball(mat('#d8142c', .2, ao=.3, glow=.08), .15, (0, 0, 1.86)); tube('#6fa92f', [(0, 0, 1.98), (.05, .02, 2.12), (.13, .05, 2.18)], .016); ball(mat('#ffffff', .2, glow=.8, ao=0, edge=0), .03, (.1, .06, 1.92))
    fereastra('y', 0, .34, .735, .28, .28, '#f07fa4'); copertina(.72, .34, .72, .73, 0, ('#f07fa4', ALB), 5, .5) if False else None
    def sus(z): [(cyl(mat(c, .6), .055, .07, (0, y, z), r2=.075, bevel=.01), ball(mat(d, .5, glow=.06), .08, (0, y, z + .1), (1, 1, .8)), ball(mat('#d8142c', .3), .026, (0, y, z + .17))) for y, c, d in ((-.25, '#c98a45', '#ffb9cc'), (-.05, '#7fc0ff', '#fff6ec'), (.15, '#c98a45', '#8a5230'), (.32, '#7fc0ff', '#ffb9cc'))]
    masa(.88, .7, .32, .85, .34, .7, sus, '#fff6ec'); tufa(.85, -.68, .24, 3, flori='#ff8fae', n=450); tufa(-.75, .85, .24, 8, flori='#ffffff', n=450); slabs([(.98, -.05, .15), (1.2, .06, .11)], 6)
def bucatarie():
    with Rec() as q: adapost(.85, 1.45, 1.35, ('#5f9e58', '#4d8a49', '#78b56b', '#43793f'), .5, 9)
    warp(q.o, lambda p: p + Vector((-.5, 0, 0)), .3, .025, 9)
    with Rec() as q: box(mat('#fff1d6', .8, ao=.4), (.72, 1.12, .5), (.2, 0, 0), bevel=.05); box(mat('#8f4a34', .8), (.8, 1.2, .08), (.2, 0, .49), bevel=.03); [box(mat(('#2f7fd0', '#fff6e6')[(k + i) % 2], .5), (.03, .17, .13), (.565, -.42 + .17 * k, .1 + .14 * i), bevel=.01) for k in range(6) for i in range(2) if not 1 < k < 4]
    box(mat('#3a2018', .9), (.05, .34, .3), (.555, 0, .06), bevel=.03); flacara(.61, 0, .06, .55); horn(-.5, -.45, 1.3, .62); abur(-.45, -.45, 1.95, 3) 
    vas(.25, .28, .57, .21, .24, '#4a4a52', '#e8652a', .5); vas(.25, -.22, .57, .17, .18, '#e0412f', '#ffd447', .1); abur(-.05, .28, .92, 1)
    for k in range(5): ball(mat('#fff6e6', .6), .055, (-.02, .5, 1.25 - .085 * k), (1, 1, .95), seg=12); ball(mat('#e6271f', .4), .045, (-.02, -.5 + .015 * (k % 2), 1.25 - .08 * k), (.9, .9, 1.3), seg=10)
    tube(lemn('#d99a55'), [(-.0, .68, 1.3), (-.0, -.68, 1.3)], .02); [(cyl(mat(c, .35, .5), .1, .03, (.01, y, 1.06), (0, math.pi / 2, 0), bevel=.01), tube(mat('#5a4a44'), [(.02, y, 1.16), (.02, y, 1.3)], .014)) for y, c in ((.16, '#c9713a'), (-.08, '#5a5a62'))]
    def sus(z): ball(mat('#d98a33', .55, brush=.06), .12, (0, -.22, z + .06), (1.2, .8, .7)); cyl(mat(ALB, .5), .1, .06, (0, .02, z), r2=.13, bevel=.015); cyl(mat('#e8652a', .3, glow=.05), .115, .012, (0, .02, z + .055), bevel=.002); ball(mat('#e3261c', .4), .06, (.0, .25, z + .05)); ball(mat('#8bc63c', .6), .075, (-.05, .32, z + .06))
    masa(.45, 1.02, .34, .8, .34, 1.57, sus); ladita(1.05, .45, 0, .4, mormane('#e3341f', .08), .05, 2); sac(1.0, -.3, 0, .15, fill='#d6a566'); butoi(-.65, 1.0, 0, .15, .34, '#8bc63c'); tufa(.85, -.8, .2, 5, n=380)
def lingou(x, y, z, c, a=0, k=1):
    with Rec() as q: bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * (.26 if v.co.z < 0 else .2), v.co.y * (.13 if v.co.z < 0 else .085), (v.co.z + .5) * .09))) for v in bm.verts]; import kit; kit._add(bm, 'lingou', mat(c, .22, .7, glow=.1, edge=1.0), bevel=.014)
    q.group(loc=(x, y, z), rot=(0, 0, a), scale=k)
def topitorie():
    r = random.Random(2); C = ('#b9563c', '#a34832', '#cf6f50', '#8f3d2c')
    with Rec() as q:
        for k in range(9):
            R = .72 - .028 * k - (.09 * (k - 6) if k > 6 else 0); n = max(8, round(6.283 * R / .27)); [box(mat(r.choice(C), .8, brush=.03), (.15, 6.283 * R / n * .97, .15), (R * math.cos(a), R * math.sin(a), k * .155), (0, 0, a), .03) for a in [(i + .5 * (k % 2)) * 6.283 / n for i in range(n)] if not (abs((a + 3.1416) % 6.283 - 3.1416) < .42 and k < 4)]
        lathe(mat('#7d3526', .9), [(0, 0), (.66, 0), (.42, 1.38), (0, 1.38)], seg=24)
        for k in range(9): R = .27 - .006 * k; [box(mat(r.choice(C), .8, brush=.03), (.11, 6.283 * R / 7 * .97, .15), (-.12 + R * math.cos(a), R * math.sin(a), 1.36 + k * .15), (0, 0, a), .026) for a in [(i + .5 * (k % 2)) * 6.283 / 7 for i in range(7)]]
        lathe(mat('#6b4a40', .7), [(.1, 0), (.36, 0), (.36, .13), (.28, .15), (.24, .05), (.1, .05)], (-.12, 0, 2.7), seg=24)
    warp(q.o, lambda p: p, .3, .02, 8); [lathe(mat('#5d6068', .35, .6), [(R - .03, 0), (R + .1, 0), (R + .1, .07), (R - .03, .07)], (0, 0, z), seg=36) for R, z in ((.66, .78), (.58, 1.16))]
    ball(mat('#ff6a10', glow=1.2, **VEG), .3, (.62, 0, .28), (.35, 1, 1)); ball(mat('#ffd24a', glow=1.6, **VEG), .19, (.7, 0, .24), (.3, 1, 1)); [box(mat('#8f8a86', .5, .4), (.16, .12, .17), (.72 , .4 * math.cos(a), .26 + .4 * math.sin(a) - .08), (a - 1.57, 0, 0), .03) for a in [k * .5236 for k in range(7)]]; tube(mat('#ffb21f', glow=1.5, **VEG), [(.72, 0, .1), (.92, 0, .06), (1.05, .0, .05)], .05, .04); box(mat('#5d6068', .5, .4), (.36, .26, .08), (1.02, 0, 0), bevel=.03); abur(-.12, 0, 3.0, 3)
    [lingou(.75 + .0 * k, .72 + .15 * k, 0, '#ffcf3a', .1) for k in range(3)]; [lingou(.75, .8 + .15 * k, .09, '#ffcf3a', .1) for k in range(2)]; lingou(.75, .88, .18, '#ffe27a', .1); [lingou(.4, .85 + .14 * k, 0, '#dfe6ec', -.1) for k in range(2)]; lingou(.4, .92, .09, '#f0f5f8', -.1)
    for k in range(16): ball(mat(('#6f6a72', '#ffcf3a', '#8f8a92', '#dfe6ec')[k % 4], .6 if k % 4 % 2 == 0 else .3, .5 * (k % 2)), r.uniform(.06, .11), (.75 + j(r, .16), -.78 + j(r, .16), .06 + .12 * (k > 9)), seg=8)
    butoi(-.35, 1.0, 0, .16, .34, '#5fb8dc'); tufa(-.85, .7, .22, 4, n=400)
def croitorie():
    with Rec() as q: pereti(1.3, 1.45, .84, '#8a5fd6', '#fff4ea', front=.6); tigle(1.36, 1.45, .68, .86, .2, .235, .27, 8, ('#9a6fe0', '#8459cc', '#b38cf0', '#734ab8')); [box(lemn('#fff3dc'), (.98, .08, .13), (s * .41, .93, 1.22), (0, s * .78, 0), .03) for s in (1, -1)]; usa('x', -.32, .66, .38, .6, '#8a5fd6', .04); fereastra('x', .34, .38, .66, .3, .32, '#e0412f'); fereastra('y', 0, .38, .74, .3, .32, '#e0412f')
    warp(q.o, cald, .26, .018, 5)
    with Rec() as g:   # mosor uriaș cu ac, pe coamă
        [cyl(lemn('#e0a866'), .27, .08, (0, 0, z), bevel=.03) for z in (0, .42)]; cyl(mat('#d8332c', .8, ao=.4), .2, .36, (0, 0, .07), bevel=.03); [lathe(mat(('#e8483c', '#c42a24')[k % 2], .8), [(.19, 0), (.215, .02), (.19, .04)], (0, 0, .09 + .04 * k), seg=26) for k in range(8)]; tube(mat('#e8eef2', .2, .8), [(.34, -.2, -.1), (.1, .32, .72)], .022, .008); tube(mat('#d8332c', .8), [(.2, .05, .2), (.32, -.05, .05), (.34, -.2, -.1), (.42, -.1, -.3)], .014)
    g.group(loc=(.0, .15, 1.6), rot=(.05, .1, 0))
    with Rec() as g:   # manechin cu ie
        cyl(lemn('#a5652f'), .16, .05, bevel=.02); cyl(lemn('#c98a45'), .03, .36); blob(mat('#fffaf0', .85, brush=.03), [(0, 0, .5, .13, .16, .16), (0, 0, .68, .11, .15, .08), (0, .19, .62, .07, .08, .1), (0, -.19, .62, .07, .08, .1)], .018, 4); ball(lemn('#c98a45'), .045, (0, 0, .82)); [box(mat(('#d8332c', '#2a2a3a')[k % 2], .8), (.02, .035, .035), (.128 - .005 * abs(k - 3), (-.03 if i else .03) + (-.03 if i else .03), .42 + .045 * k), (.785, 0, 0), .006) for k in range(7) for i in (0, 1)]; [tube(mat('#d8332c', .8), [(.05, s * .25, .56), (-.04, s * .25, .56)], .02) for s in (1, -1)]; lathe(mat('#d8332c', .8), [(.1, 0), (.15, 0), (.15, .05), (.1, .05)], (0, 0, .36), seg=20)
    g.group(loc=(.95, .55, 0), rot=(0, 0, .2), scale=1.05)
    def sus(z): [box(mat(c, .9, brush=.04), (.26, .34, .06), (0, -.15, z + .06 * k), (0, 0, .06 * k), .02) for k, c in enumerate(('#2f7fd0', '#ffc52e', '#d8332c', '#fff0d2'))]; [(cyl(lemn('#e0a866'), .05, .02, (0, .16 + .12 * k, z), bevel=.005), cyl(mat(c, .8), .04, .1, (0, .16 + .12 * k, z + .02), bevel=.01)) for k, c in enumerate(('#3a9a54', '#8a5fd6'))]
    masa(-.1, 1.02, .34, .85, .34, 1.57, sus); tufa(.85, -.82, .22, 4, flori='#c9a0ff', n=420); tufa(-.95, .85, .2, 7, flori='#ffffff', n=400); slabs([(.95, -.32, .15), (1.17, -.22, .11)], 3)
def hambar():
    r = random.Random(4); ro = ('#d2402f', '#c03526', '#de5540'); W, D, H = 1.9, 2.0, 1.15
    with Rec() as q:
        prof = [(-W / 2, 0), (W / 2, 0), (W / 2, H), (W * .34, H + .55), (0, H + .88), (-W * .34, H + .55), (-W / 2, H)]; poly(mat('#a82e22', .8), prof, D - .04, bevel=.02); n = 11
        for k in range(n):   # scânduri pe fronton (+y) și pe perete (+x)
            u = -W / 2 + (k + .5) * W / n; a = abs(u); h = H + (.55 * (W / 2 - a) / (W * .16) if a > W * .34 else .55 + .33 * (W * .34 - a) / (W * .34)); box(lemn(r.choice(ro), 'z'), (W / n * .95, .07, h - .02), (u, D / 2, .02), (0, 0, j(r, .012)), .018)
        for k in range(n): box(lemn(r.choice(ro), 'z'), (.07, D / n * .95, H), (W / 2, -D / 2 + (k + .5) * D / n, .02), (0, 0, j(r, .012)), .018)
        al = lemn('#fff6e6', 'z'); [box(al, (.13, .13, H), (s * W / 2, D / 2 + .01, 0), bevel=.03) for s in (1, -1)]; box(al, (.13, .13, H), (W / 2 + .01, -D / 2, 0), bevel=.03); piat = mat('#c9bda6', .9, brush=.05); box(piat, (W + .14, D + .14, .14), bevel=.05)
        for s in (1, -1):   # ușile mari cu X
            with Rec() as u: box(lemn('#b22f22', 'z'), (.52, .07, .84), bevel=.02); [box(al, (.52, .09, .085), (0, 0, z), bevel=.02) for z in (0, .75)]; [box(al, (.085, .09, .84), (x, 0, 0), bevel=.02) for x in (-.22, .22)]; [box(al, (.075, .085, .86), (0, .005, -.01), (0, a, 0), .02) for a in (.5, -.5)]
            u.group(loc=(s * .275, D / 2 + .06, .12))
        box(al, (1.25, .1, .1), (0, D / 2 + .07, 1.0), bevel=.025); box(mat('#4a2018', .9), (.44, .08, .42), (0, D / 2 + .02, 1.24), bevel=.03); [box(al, (.58, .1, .07), (0, D / 2 + .05, z), bevel=.02) for z in (1.2, 1.66)]; [box(al, (.07, .1, .5), (x, D / 2 + .05, 1.2), bevel=.02) for x in (-.255, .255)]
        for s in (1, -1):
            for (x0, z0), (x1, z1), e in (((W * .34, H + .55), (W / 2 + .16, H - .16), 4), ((-.02, H + .9), (W * .34 + .06, H + .5), 3)):
                L_ = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z0 - z1, x1 - x0)
                for i in range(e):
                    m = 9; t = (i + .5) / e
                    for k in range(m + i % 2): y = -D / 2 - .16 + (k + (.5 if i % 2 == 0 else 0)) * (D + .32) / m; w = (D + .32) / m; half = i % 2 and k in (0, m); y += w * .25 * (1 if k == 0 else -1) if half else 0; box(mat(r.choice(('#7d8894', '#6b7682', '#929da8', '#5f6974')), .7, brush=.035, edge=.6), (L_ / e * 1.35, w * (.47 if half else .95), .08), (s * (x0 + (x1 - x0) * t), y, z0 + (z1 - z0) * t + .05), (j(r, .03), s * a - s * .12, j(r, .03)), .03, 4)
        [cyl(mat('#7d8894', .7), .08, .3, (0, -D / 2 - .16 + k * .29, H + .97), (-math.pi / 2, 0, 0), r2=.09, bevel=.025) for k in range(8)]; [box(al, (l, .09, .15), (s * x, D / 2 + .16, z), (0, s * a, 0), .03) for s in (1, -1) for x, z, l, a in ((W * .45, H + .24, .74, 1.0), (W * .17, H + .7, .74, .42))]
    warp(q.o, lambda p: cald(p, .05, .04), .26, .022, 6); [foaie(V(c, .12), .3, .02, (j(r, .16), D / 2 + .1, 1.3), (j(r, .4), 1.2 + j(r, .3), 1.57 + j(r, .7)), .8, 5) for c in ('#f0cd5a', '#d9a83a') for _ in range(16)]
    fan(.82, 1.35, 0, .32); fan(.5, 1.5, 0, .28); butoi(-.72, 1.32, 0, .17, .38); sac(-1.05, 1.2, 0, .16, a=.3); ladita(1.32, .5, 0, .42, mormane('#8bc63c', .085), .1, 2); ladita(1.35, .02, 0, .38, None, -.1, 3); tufa(1.25, -.85, .26, 5, flori='#ffd23a', n=480); tufa(-1.2, 1.35, .2, 8, n=380); fereastra('x', 0, .5, W / 2 + .06, .3, .3, '#fff6e6')
def fan(x, y, z=0, s=.3):
    """Balot de fân legat cu sfoară."""
    r = random.Random(int(x * 100)); box(mat('#d9ac42', .9, edge=0), (s * 1.6, s, s), (x, y, z), bevel=.05); P = [proto(lambda c=c: tube(V(c, .12), [(-.06, 0, 0), (0, .006, .004), (.06, 0, 0)], .008, .005, 4)) for c in ('#f4d568', '#e3b844', '#c99a30')]; it = []
    for _ in range(190): f = r.randrange(3); u, v = r.uniform(-.5, .5), r.uniform(-.5, .5); p = ((x + u * s * 1.6, y + s / 2, z + (v + .5) * s), (0, j(r, .5), 0)) if f == 0 else ((x + s * .8, y + u * s, z + (v + .5) * s), (0, j(r, .5), 1.57)) if f == 1 else ((x + u * s * 1.6, y + v * s, z + s), (0, 0, j(r, .6))); it.append((p[0], r.uniform(.7, 1.2), p[1]))
    inst(P, it); [tube('#b9562f', [(x + k * s * .4, y - s / 2, z + s * 1.02), (x + k * s * .4, y + s * .52, z + s * 1.02), (x + k * s * .4, y + s * .53, z)], .012) for k in (1, -1)]
def siloz():
    al = ('#fff3dc', '#f4e2c2', '#fff9ec')
    with Rec() as q:
        r = random.Random(1); lathe(mat('#e8d3a8', .8), [(0, 0), (.6, 0), (.62, 1.75), (0, 1.75)], (0, 0, .1), seg=30); n = 20; [box(lemn(al[k % 3], 'z'), (.07, 6.283 * .63 / n * .96, 1.72), (.63 * math.cos(a), .63 * math.sin(a), .12), (0, 0, a), .022) for k, a in enumerate([i * 6.283 / n for i in range(n)])]; lathe(mat('#c9bda6', .9, brush=.05), [(0, 0), (.76, 0), (.74, .16), (0, .16)], seg=30)
        [lathe(mat(ALBAS, .6, brush=.03), [(.6, 0), (.695, 0), (.695, .085), (.6, .085)], (0, 0, z), seg=36) for z in (.42, 1.05, 1.62)]
        for i in range(5):
            R = .8 - .155 * i; m = max(5, round(6.283 * R / .29)); [box(mat(random.Random(i * 40 + k).choice(TIGLA), .7, brush=.035, edge=.6), (.25, 6.283 * R / m * .97, .08), ((R - .04) * math.cos(a), (R - .04) * math.sin(a), 1.86 + .125 * i), (0, .72, a), .03, 4) for k, a in enumerate([(u + .5 * (i % 2)) * 6.283 / m for u in range(m)])]
        lathe(mat('#cb4b30', .7), [(0, .74), (.1, .6), (.7, .0), (0, 0)], (0, 0, 1.82), seg=24)
    warp(q.o, lambda p: p, .3, .022, 3); ball(mat(AUR, .3, .6), .085, (0, 0, 2.6)); tube(mat(AUR, .4, .5), [(0, 0, 2.6), (0, 0, 2.86)], .014); foaie(mat(ROSU, .7), .3, .08, (0, 0, 2.84), (0, 1.5, .4), .1, 5)
    with Rec() as s: [tube(lemn('#c98a45', 'z'), [(0, y, 0), (0, y, 1.7)], .03) for y in (-.12, .12)]; [tube(lemn('#e0a866'), [(0, -.13, .15 + .2 * k), (0, .13, .15 + .2 * k)], .024) for k in range(8)]
    s.group(loc=(.83, -.18, 0), rot=(0, -.08, -.2)); tube(mat('#8f8a86', .4, .5), [(.42, .52, 1.0), (.58, .75, .85), (.6, .82, .5)], .09, .075); r = random.Random(5)
    P = proto(lambda: ball(mat('#ffcf3a', .6, glow=.12), .024, (0, 0, 0), (1, .7, .7), seg=7)); inst(P, [((.62 + q * math.cos(a), .95 + q * math.sin(a), .22 * (1 - q / .32) + .01), r.uniform(.9, 1.4), (r.random() * 6, 0, a)) for a, q in [(r.random() * 6.3, .32 * math.sqrt(r.random())) for _ in range(520)]]); lathe(mat('#f0b93a', .8), [(0, .2), (.3, 0), (0, 0)], (.62, .95, 0), seg=20); sac(.95, .55, 0, .16, fill='#ffd447', a=.2); sac(.15, 1.05, 0, .15, fill='#ffd447'); tufa(-.75, .7, .24, 6, flori='#ffffff', n=430); tufa(.7, -.75, .22, 3, n=400)
CLADIRI = dict(cuptor=cuptor, moara=moara, laptarie=laptarie, zaharie=zaharie, floricele=floricele, gratar=gratar, placintarie=placintarie, presa=presa, razboi=razboi, cazan=cazan, cofetarie=cofetarie, bucatarie=bucatarie, topitorie=topitorie, croitorie=croitorie)
# unde ies fumul sau scânteile când clădirea lucrează: (x, y, z, fel)
PUNCTE = dict(cuptor=(-.42, -.1, 1.8, 'fum'), moara=(.86, 0, 1.68, 'pale'), laptarie=(.62, 0, 1.3, 'nota'), zaharie=(.42, -.1, .9, 'abur'), floricele=(0, 0, 2.4, 'sare'), gratar=(-.38, 0, 2.2, 'fum'), placintarie=(0, 0, 1.3, 'abur'), presa=(.72, 0, .3, 'picur'), razboi=(.3, 0, .7, 'stea'), cazan=(0, 0, 1.05, 'abur'), cofetarie=(0, 0, 2.1, 'stea'), bucatarie=(-.5, -.45, 2.05, 'fum'), topitorie=(-.12, 0, 2.9, 'foc'), croitorie=(0, .15, 2.0, 'stea'))
'''sfârșit'''
