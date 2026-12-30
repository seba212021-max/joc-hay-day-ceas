"""Lucrurile de lângă drum, satul și decorul, în același limbaj ca fermele: groase, strâmbe, cu nimicuri adunate în jur."""
from cladiri import *
from lanuri import tufa, foaie, V, piatra
import lanuri as L
W3 = ('#d99a55', '#c98a45', '#e0a866')
def stalp(x, y, h, z=0, r=.055, c='#c98a45'): tube(lemn(c, 'z'), [(x, y, z), (x + .01, y - .01, z + h / 2), (x, y, z + h)], r * 1.08, r); ball(mat(AUR, .4, .4), r * 1.1, (x, y, z + h + .01)) if r > .06 else None
def flori(x, y, cols=('#ee3f38', '#ffd23a', '#ff8fae'), R=.3, n=26, seed=1, h=.16):
    """Pernă deasă de flori mari, cu frunze între ele."""
    r = random.Random(seed); G = [proto(lambda c=c: [foaie(V(c), .15, .045, (0, 0, 0), (0, .4 + .25 * k, k * 2.1), .5, 4) for k in range(3)]) for c in ('#5f9a2a', '#86c03a', '#a3d650')]
    for p in G: inst(p, [((x + R * math.sqrt(q) * math.cos(a), y + R * math.sqrt(q) * math.sin(a), 0), r.uniform(.8, 1.2), (0, 0, a)) for q, a in [(r.random(), r.random() * 6.3) for _ in range(int(n * 1.4))]])
    P = [proto(lambda c=c: ([ball(V(c, .1), .03, (.032 * math.cos(k * 1.2566), .032 * math.sin(k * 1.2566), 0), (1, 1, .5), seg=9) for k in range(5)], ball(V('#fff2a8' if c != '#ffd23a' else '#b9661c'), .021, (0, 0, .012), seg=8), tube(V('#6cae2f'), [(0, 0, -.14), (0, 0, 0)], .008, seg=5))) for c in cols]
    for k in range(n): q, a = (k + .5) / n, k * 2.4; inst(P[k % len(P)], [((x + R * math.sqrt(q) * math.cos(a), y + R * math.sqrt(q) * math.sin(a), h + r.uniform(-.02, .07)), r.uniform(1.0, 1.35), (r.uniform(-.3, .3), .35, a))])
def zid_rotund(R, h, seed=1, n=None, k=2, w=.15, c=('#c9bda6', '#b5a993', '#d8ccb5', '#a89c88'), at=(0, 0)):
    r = random.Random(seed); n = n or round(6.283 * R / .2); lathe(mat('#94866f', .9), [(R - w * .8, 0), (R, 0), (R, h * .95), (R - w * .8, h * .95)], (*at, 0), seg=30)
    for j_ in range(k): [ball(mat(r.choice(c), .88, brush=.05), .5, (at[0] + R * math.cos(a), at[1] + R * math.sin(a), (j_ + .5) * h / k), (w, 6.283 * R / n * 1.02, h / k * 1.08), (0, 0, a), seg=12) for a in [(i + .5 * (j_ % 2)) * 6.283 / n for i in range(n)]]
APA = lambda: mat('#4fc0e8', .12, edge=0, ao=.25, brush=.03, glow=.08)
def patru(w, h, z, n=4, cols=TIGLA, over=.1, q=.2, seed=1, dy=None):
    """Acoperiș în patru ape din țigle groase."""
    r = random.Random(seed); d = dy or w; A = w / 2 + over; B = d / 2 + over; e = max(0, B - A); poly(mat(cols[3], .8), [(-A, 0), (A, 0), (0, h * .98)], .01, (0, 0, z)) if False else None
    bm = bmesh.new(); a = [bm.verts.new((x * A, y * B, 0)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; t = [bm.verts.new((0, s * e, h)) for s in ((1, -1) if e > .02 else (1,))]; F_ = [(a[0], a[1], t[0]), (a[2], a[3], t[-1]), (a[1], a[2], t[-1], t[0]) if len(t) > 1 else (a[1], a[2], t[0]), (a[3], a[0], t[0], t[-1]) if len(t) > 1 else (a[3], a[0], t[0])]; [bm.faces.new(f) for f in F_]; bm.faces.new(a[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); import kit; kit._add(bm, 'miez', mat(cols[3], .8), (0, 0, z), smooth=False)
    for f, H_, D_ in ((0, A, B), (1, B, A)):   # fața +x și fața +y, plus spatele
        for s in (1, -1):
            sl = math.atan2(h, H_ if f == 0 else H_ - e); L_ = math.hypot(h, H_ if f == 0 else H_ - e)
            for i in range(n):
                t_ = (i + .45) / n; half = (D_ - (D_ - (e if f == 0 else 0)) * t_); m = max(1, round(2 * half / q))
                for k in range(m): u = -half + (k + .5) * 2 * half / m; o = H_ - (H_ - (0 if f == 0 else e)) * t_; p = (s * o, u, z + h * t_ + .03) if f == 0 else (u, s * o, z + h * t_ + .03); b = box(mat(r.choice(cols), .7, brush=.035, edge=.6), (L_ / n * 1.3, 2 * half / m * .96, .06), bevel=.025, seg=3); b.location = p; b.rotation_euler = (Matrix.Rotation(0 if f == 0 else math.pi / 2, 3, 'Z') @ Matrix.Rotation(0 if s > 0 else math.pi, 3, 'Z') @ Matrix.Rotation(sl - .1, 3, 'Y')).to_euler()
def bilet(x, y, z, c='#fff6dc', seed=0, w=.26, h=.24, act=None):
    r = random.Random(seed)
    with Rec() as q: box(mat(c, .8, brush=.03), (.025, w, h), (0, 0, -h / 2), bevel=.008); ball(mat(ROSU, .4), .028, (.025, 0, h * .38)); [box(mat('#b99a72', .8), (.03, w * (.62 - .12 * k), .018), (.002, -w * .06 * k, h * .1 - k * .055), bevel=.003) for k in range(3)]
    q.group(loc=(x, y, z), rot=(j(r, .09), 0, 0))

# ---------- lângă drum ----------
def schela():
    r = random.Random(2)
    with Rec() as q:
        for x in (-.7, .7):
            for y in (-.7, .7): tube(lemn('#c98a45', 'z'), [(x, y, 0), (x + j(r, .03), y, .6), (x, y, 1.45)], .06, .05)
        for z in (.6, 1.2): [tube(lemn('#e0a866'), [(s * .72, -.85, z + j(r, .03)), (s * .72, .85, z + j(r, .03))], .042) for s in (1, -1)]; [tube(lemn('#d99a55'), [(-.85, s * .72, z + j(r, .03)), (.85, s * .72, z + j(r, .03))], .042) for s in (1, -1)]
        tube(lemn('#b9763a'), [(.72, -.72, .1), (.72, .7, 1.15)], .035); tube(lemn('#b9763a'), [(-.7, .72, .1), (.7, .72, 1.15)], .035); [box(lemn(W3[k % 3], 'x'), (1.5, .2, .05), (0, -.52 + .23 * k, .66), (0, 0, j(r, .06)), .015) for k in range(4)]
        [tube(mat('#e8d3a8'), [(x - .05, y - .05, z), (x + .05, y + .05, z + .02), (x - .04, y + .05, z + .04)], .02) for x in (-.7, .7) for y in (-.7, .7) for z in (.58, 1.18)]
    warp(q.o, lambda p: p, .3, .015, 2); C = ('#c9684a', '#b9563c', '#d97f5c')
    for z in range(5): [box(mat(C[(k + z) % 3], .8, brush=.03), (.26, .15, .11), (-.35 + .27 * k + .13 * (z % 2), .25, .115 * z), (0, 0, j(r, .03)), .022) for k in range(4 - z // 2)]
    for k in range(9): box(mat(C[k % 3], .8), (.24, .14, .1), (.45 + .02 * (k % 2), -.35 + .16 * (k % 3), .1 * (k // 3)), (0, 0, j(r, .08)), .022)
    sac(-.3, -.35, .0, .16); butoi(.98, .55, 0, .16, .34, '#d8ccb5'); masa(.95, -.55, .34, .6, .32, 0, lambda z: (box(mat('#8f8a86', .4, .5), (.1, .1, .07), (0, .12, z), bevel=.015), tube(lemn('#c98a45'), [(0, .12, z + .04), (0, -.2, z + .03)], .022))); busteni(.2, 1.02, 0, 3, .7, 0, .07)
def gard(face):
    """Panou de gard pentru o celulă, pe latura x (merge pe y) sau y (merge pe x)."""
    r = random.Random(face == 'x')
    with Rec() as q:
        tube(lemn('#c98a45', 'z'), [(0, -.5, 0), (.01, -.5, .52)], .062, .055); ball(lemn('#e0a866'), .062, (.01, -.5, .53), (1, 1, .6))
        for z in (.15, .37): box(lemn(W3[z > .2], 'y'), (.05, 1.0, .095), (.0, 0, z), (j(r, .025), 0, 0), .025)
        for k in range(3): h = .46 + j(r, .03); poly(lemn(W3[(k + 1) % 3], 'z'), [(-.075, 0), (.075, 0), (.075, h - .06), (.03, h), (-.03, h), (-.075, h - .06)], .05, (.045, -.25 + .25 * k, .03), (0, j(r, .04), math.pi / 2), .02)
    q.group(rot=(0, 0, 0 if face == 'x' else math.pi / 2))
def stalp_tarc(): tube(lemn('#c98a45', 'z'), [(0, 0, 0), (.01, 0, .52)], .062, .055); ball(lemn('#e0a866'), .062, (.01, 0, .53), (1, 1, .6))
def troaca(plin=True):
    r = random.Random(3); [box(lemn(W3[k % 2], 'y'), (.07, .95, .17), (s * .17, 0, .09), (0, s * .35, 0), .025) for k, s in enumerate((1, -1))]; box(lemn('#a5652f', 'y'), (.3, .95, .06), (0, 0, .06), bevel=.02); [box(lemn('#b9763a'), (.46, .075, .22), (0, s * .45, .05), bevel=.03) for s in (1, -1)]; [box(lemn('#8a5230', 'z'), (.09, .1, .1), (x * .16, s * .36, 0), bevel=.02) for x in (1, -1) for s in (1, -1)]
    if plin: P = proto(lambda: ball(mat('#ffcf3a', .6, glow=.1), .03, (0, 0, 0), (1, .75, .7), seg=8)); box(mat('#d9a02f', .8), (.27, .84, .1), (0, 0, .09), bevel=.04); inst(P, [((j(r, .13), j(r, .4), .2 + r.uniform(0, .04)), r.uniform(.8, 1.3), (r.random() * 6, 0, r.random() * 6)) for _ in range(230)]); [foaie(V('#86c03a'), .14, .04, (j(r, .1), j(r, .35), .2), (0, .8, r.random() * 6), .6, 4) for _ in range(8)]
def panou():
    with Rec() as q:
        [stalp(0, s * .72, 1.25, 0, .075) for s in (1, -1)]; [box(lemn(W3[k % 3], 'y'), (.075, 1.4, .205), (0, 0, .3 + .21 * k), (j(random.Random(k), .02), 0, 0), .02) for k in range(4)]; [box(lemn('#a5652f', 'y'), (.12, 1.5, .08), (.01, 0, z), bevel=.025) for z in (.25, 1.1)]
    with Rec() as t: tigle(.5, 1.5, .24, 0, .08, .2, .25, 3)
    t.group(loc=(0, 0, 1.28)); [bilet(.055, -.46 + .46 * (k % 3), .53 + .33 * (k // 3), ('#fff6dc', '#ffeeb4', '#ffe3d0')[k % 3], k + 2, .32, .29) for k in range(6)]
    warp(q.o, lambda p: p, .3, .012, 2); ladita(.42, .55, 0, .4, mormane('#e8352c', .08), .1, 3); ladita(.42, -.55, 0, .36, mormane('#ffc52e', .075), -.15, 4); tufa(-.1, 1.0, .2, 4, flori='#ff8fae', n=400); tufa(-.1, -1.0, .18, 5, n=360)
def taraba():
    r = random.Random(1)
    with Rec() as q:
        [box(lemn((ALBAS, tone(ALBAS, .06), '#fff3dc')[k % 3], 'z'), (.08, .235, .5), (.3, -.83 + .24 * k, .03), (j(r, .01), 0, 0), .02) for k in range(8)]; box(lemn('#d99a55', 'y'), (.95, 2.05, .09), (.0, 0, .52), bevel=.03); box(lemn('#b9763a', 'x'), (.6, .08, .5), (0, .92, .02), bevel=.02); [stalp(x, s * .92, 1.55 if x < 0 else 1.3, 0, .058) for x in (-.38, .36) for s in (1, -1)]
    warp(q.o, lambda p: p, .3, .012, 4); copertina(2.25, 1.15, 1.66, -.5, 0, (ALBAS, ALB), 9, .24); [ladita(.05, y, .6, .42, f, a, k) for k, (y, f, a) in enumerate(((-.7, mormane('#e8352c', .085), .05), (-.24, mormane('#ff9a26', .085), -.05), (.22, mormane('#8bc63c', .085), .05)))]
    [ball(mat('#d98a33', .55, brush=.06), .12, (.1, .55 + .17 * k, .66), (1.3, .8, .7)) for k in range(2)]; borcan(.28, .52, .6, '#d8264a', 1.1); borcan(.3, .72, .6, '#ff9a1f', 1.0); butoi(.72, .98, 0, .17, .38, '#8bc63c'); sac(.72, -.9, 0, .17, fill='#ffd447'); bilet(.36, -.02, .4, '#ffeeb4', 3, .4, .22); tufa(-.35, 1.25, .2, 7, flori='#ffd23a', n=380)
def cutie_ziar():
    m = mat(ROSU, .5, brush=.04, edge=.9); stalp(0, 0, .75, 0, .07); tube(lemn('#b9763a'), [(0, 0, .3), (.2, 0, .68)], .04); box(m, (.52, .36, .22), (0, 0, .72), bevel=.05); cyl(m, .18, .52, (-.26, 0, .92), (0, math.pi / 2, 0), bevel=.04); box(mat('#4a1c18', .9), (.03, .27, .2), (.255, 0, .8), bevel=.03); [cyl(mat('#fff6dc', .8, brush=.03), .062, .42, (-.0, y, z), (0, math.pi / 2, .05 * k), bevel=.01) for k, (y, z) in enumerate(((-.06, .82), (.07, .83), (.0, .92)))]; [tube(mat('#d8332c', .7), [(.3, y + .064 * math.cos(a), z + .064 * math.sin(a)) for a in [i * .5236 for i in range(13)]], .012) for y, z in ((-.06, .82), (.07, .83), (.0, .92))]
    tube(mat(AUR, .4, .5), [(.05, .2, .88), (.05, .21, 1.14)], .02); box(mat(AUR, .4, .5), (.15, .03, .1), (.0, .21, 1.1), bevel=.01); flori(.12, .22, R=.16, n=11, seed=2); flori(-.05, -.24, ('#ffffff', '#8fb8ff'), .14, 9, 3)
def barca(rupta=False):
    h = '#d8482f' if not rupta else '#8f7a66'; bm = bmesh.new(); N = 18; rows = []
    for i in range(N + 1): t = i / N * 2 - 1; w = .62 * (1 - abs(t) ** 2.6) + .03; k = .26 * t * t; rows.append([bm.verts.new((t * 1.45, w * a, z + k)) for a, z in ((-1.04, .6), (-.94, .3), (-.5, .02), (.5, .02), (.94, .3), (1.04, .6))])
    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[q], b[q], b[q + 1], a[q + 1])) for q in range(5)]
    import kit; o = kit._add(bm, 'cocă', mat(h, .65, brush=.05, edge=.9), sub=1); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .08; T = [i / 8 - 1 for i in range(17)]; H = lambda t: .62 * (1 - abs(t) ** 2.6) + .05
    for s in (1, -1): tube(lemn('#fff3dc' if not rupta else '#a89a86'), [(t * 1.47, s * H(t) * 1.03, .62 + .26 * t * t) for t in T], .06); [tube(mat(('#fff3dc', ALBAS)[k] if not rupta else '#7a6654', .7), [(t * 1.42, s * (H(t) * (1.02 - .035 * k) + .035), .47 - .12 * k + .24 * t * t) for t in T[1:-1]], .024) for k in (0, 1)]
    [box(lemn(W3[k % 3] if not rupta else '#a08a72', 'x'), (2.0, .2, .05), (0, -.4 + .2 * k, .2), bevel=.015) for k in range(5)]; [box(lemn('#e0a866' if not rupta else '#a08a72', 'y'), (.22, 1.12, .07), (x, 0, .5), bevel=.02) for x in (-.55, .62)]
    if rupta: r = random.Random(2); [box(lemn('#8a7560', 'x'), (.75, .16, .05), (.3 * k - .4, j(r, .3), .56 + .04 * k), (j(r, .3), j(r, .25), j(r, 1.0)), .015) for k in range(4)]; ball('#4a3a30', .19, (.35, .64, .32), (1.1, .25, .8)); tube(lemn('#8a7560', 'z'), [(.05, 0, .2), (.12, .1, .95)], .06); foaie(V('#6ca83a'), .4, .05, (-1.0, .5, .1), (0, .5, 1.4), .8); return
    tube(lemn('#c98a45', 'z'), [(.08, 0, .2), (.09, 0, 1.4), (.08, 0, 2.55)], .065, .05); ball(mat(AUR, .4, .5), .075, (.08, 0, 2.58))
    for k in range(7):
        g = []; bm = bmesh.new()
        for v in range(9): z = v / 8; row = [bm.verts.new((.1 + .42 * math.sin(math.pi * (.12 + z * .8)) * math.cos(((k + a) / 7 - .5) * 1.6), ((k + a) / 7 - .5) * 1.7 * (1 - .12 * z), 1.02 + z * 1.28)) for a in (0, .5, 1)]; g.append(row)
        [bm.faces.new((g[a][b], g[a][b + 1], g[a + 1][b + 1], g[a + 1][b])) for a in range(8) for b in (0, 1)]; o = kit._add(bm, 'pânză', mat(('#fff6e2', ROSU)[k % 2], .85, brush=.03, glow=.06)); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035
    [tube(lemn('#b9763a'), [(.12, -.92 * q, z), (.12, .92 * q, z)], .042) for z, q in ((1.0, 1.0), (2.3, .9))]; foaie(mat(ALBAS, .7), .45, .1, (.08, 0, 2.6), (0, -1.45, 0), .15, 6); ladita(-.8, .02, .3, .42, mormane('#e8352c', .085), .1); ladita(.9, -.05, .3, .38, mormane('#8bc63c', .08), -.1); sac(.42, .2, .25, .15, fill='#ffd447'); butoi(-.3, -.22, .22, .15, .34)
    with Rec() as c: tube(mat('#fff3dc', .7), [(0, .16 * math.cos(a), .16 * math.sin(a)) for a in [k * .5236 for k in range(13)]], .055); [ball(mat(ROSU, .7), .062, (0, .16 * math.cos(a), .16 * math.sin(a)), (1.05, 1.1, 1.1)) for a in (.785, 2.356, 3.927, 5.498)]
    c.group(loc=(.35, .72, .4), rot=(0, 0, 1.57))
def mina(inchisa=False):
    r = random.Random(5); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); S = mathutils_noise
    for v in bm.verts: p = v.co.normalized(); n = S(p * 1.6) * .28 + S(p * 4) * .09; q = p * (1 + n); v.co = Vector((q.x * 1.15 - .35, q.y * 1.5, max(-.05, (q.z + .12) * 1.55)))
    m = mat('#b3a694', .9, brush=.09, ao=.7, edge=.9); import kit; o = kit._add(bm, 'stâncă', m, smooth=False)
    for x, y, q in ((.6, .85, .38), (.62, -.9, .42), (.25, 1.3, .36), (.2, -1.35, .4), (.95, .55, .2), (.95, -.68, .22)):
        with Rec() as s: L.piatra(random.Random(int(x * 90 + y * 7)).randrange(9)) if False else stanca(q, int(x * 90 + y * 7))
        s.group(loc=(x, y, 0))
    P = [proto(lambda c=c: [foaie(V(c), .22, .028, (.02 * k, 0, 0), (0, .3 + .2 * k, k * 1.9), .6, 4) for k in range(5)]) for c in ('#6fa92f', '#93c93e', '#b4dc52')]; fur(o, P, 900, lambda p: (p.x + .3, p.y, .8), 1.0, .5, 3, lambda p, n: n.z > .72 and p.z > .5)
    with Rec() as g:
        cyl(mat('#1f1512', 1, edge=0, ao=0, brush=0), .52, .5, (-.3, 0, .52), (0, math.pi / 2, 0), scale=(1, .92, 1)); box(mat('#1f1512', 1, edge=0, ao=0), (.5, .94, .6), (-.05, 0, 0)); [tube(lemn('#b9763a', 'z'), [(.26, s * .54, 0), (.24, s * .5, 1.0)], .1, .085) for s in (1, -1)]; box(lemn('#d99a55', 'y'), (.24, 1.45, .2), (.25, 0, .98), (.03, 0, 0), .05); [tube(lemn('#a5652f'), [(.27, s * .5, .72), (.27, s * .2, .98)], .05) for s in (1, -1)]
        with Rec() as f: ball(mat('#ffd45e', .3, glow=1.0), .095); [box(mat('#4a4a52', .5, .4), (.2, .2, .04), (0, 0, z), bevel=.015) for z in (-.12, .09)]; tube('#4a4a52', [(0, 0, .12), (0, 0, .25)], .015)
        f.group(loc=(.42, -.5, .78)); [foaie(V('#86c03a'), .3, .05, (.3, y, 1.15), (0, 1.9 + .2 * math.sin(k), .3 * math.sin(k * 3)), .5, 5) for k, y in enumerate((-.6, -.35, .3, .55, .1))]
    g.group(loc=(.62, 0, 0))
    [box(mat('#8f949a', .35, .6), (1.15, .05, .05), (1.45, s * .22, .06), bevel=.012) for s in (1, -1)]; [box(lemn('#a5652f', 'y'), (.13, .72, .06), (1.0 + .24 * k, 0, .0), (0, 0, j(r, .06)), .02) for k in range(5)]
    if inchisa: [box(lemn(W3[k % 3], 'y'), (.07, 1.35, .19), (1.02, 0, .2 + .27 * k), ((.12, -.18, .22)[k], 0, j(r, .05)), .025) for k in range(3)]; return
    with Rec() as v:
        for x in (.2, -.2): [cyl(mat('#5d6068', .4, .5), .1, .05, (x, s * .24 - .025, .1), (-math.pi / 2, 0, 0), bevel=.015) for s in (1, -1)]
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(q, 'co', Vector((q.co.x * (.55 if q.co.z < 0 else .78), q.co.y * (.38 if q.co.z < 0 else .56), (q.co.z + .5) * .38))) for q in bm.verts]; kit._add(bm, 'vagonet', lemn('#9a6a48', 'y'), (0, 0, .15), bevel=.04); [box(mat('#5d6068', .4, .5), (.06, .58, .4), (x, 0, .15), bevel=.015) for x in (-.2, .2)]
        C = ('#ffcf3a', '#e8eef2', '#8f8a92', '#ffcf3a', '#7fdcf0'); [ball(mat(C[k % 5], .3 if k % 5 != 2 else .8, .6 * (k % 5 != 2), glow=.1), r.uniform(.07, .11), (j(r, .26), j(r, .17), .55 + .06 * r.random()), seg=8) for k in range(17)]
    v.group(loc=(1.5, 0, .06)); tube(lemn('#c98a45', 'z'), [(1.05, .82, 0), (.85, .8, .85)], .035); tube(mat('#8f949a', .35, .6), [(.72, .62, .72), (.84, .8, .84), (.88, 1.02, .74)], .045, .02)
def stanca(q=.4, seed=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); o_ = Vector((seed * 3.7, seed, 0))
    for v in bm.verts: p = v.co.normalized(); v.co = p * (1 + .3 * mathutils_noise(p * 1.4 + o_) + .08 * mathutils_noise(p * 5 + o_)); v.co.z = max(-.1, v.co.z * .85 + .3); v.co *= q
    import kit; kit._add(bm, 'stâncă', mat(('#c2b6a2', '#ada08c')[seed % 2], .9, brush=.09, ao=.7, edge=.9), smooth=False)
from mathutils import noise as _n
mathutils_noise = _n.noise
def ponton(rupt=False):
    r = random.Random(4); n = 9 if not rupt else 5; c = W3 if not rupt else ('#a08a72', '#8f7a66', '#b09a82')
    for k in range(6): x = -.75 + .72 * (k // 2); s = (-1) ** k; tube(lemn('#a5652f' if not rupt else '#7a6654', 'z'), [(x, s * .5, -.15), (x + j(r, .03), s * .5, .5 + .08 * (k % 3))], .075, .068)
    [box(lemn(c[k % 3], 'y'), (.2, 1.05 + j(r, .06), .075), (-.85 + .215 * k + (.25 if rupt and k > 2 else 0), j(r, .02), .25), (j(r, .02), 0, j(r, .04 if not rupt else .2)), .022) for k in range(n)]
    if rupt: return
    [tube(mat('#e8d3a8', .8), [(-.03 + .09 * math.cos(a), .5 + .09 * math.sin(a), .34 + .012 * a) for a in [i * .5236 for i in range(30)]], .022)]; tube(lemn('#c98a45'), [(.6, .15, .3), (1.05, .3, 1.0), (1.55, .42, 1.25)], .032, .012); tube('#ffffff', [(1.55, .42, 1.25), (1.62, .44, .1)], .006); ball(mat(ROSU, .4), .055, (1.62, .44, .1)); lathe(mat(ALBAS, .5), [(0, 0), (.13, 0), (.17, .24), (.15, .24), (.12, .05), (0, .05)], (.15, -.25, .33), seg=22); [ball(mat(('#8fc8e0', '#ffb35c')[k], .3), .07, (.13 + .08 * k, -.25, .58), (.6, .7, 1.5), (.3 * (-1) ** k, 0, 0)) for k in (0, 1)]; box(lemn('#d99a55'), (.3, .5, .06), (-.6, .0, .45), bevel=.02); [box(lemn('#a5652f'), (.24, .06, .16), (-.6, s * .17, .31), bevel=.015) for s in (1, -1)]
def cufar():
    with Rec() as q:
        [box(lemn(W3[k % 2], 'y'), (.5, .78, .13), (0, 0, .03 + .13 * k), bevel=.025) for k in range(3)]; m = mat(AUR, .3, .6, brush=.03, edge=1.0); [box(m, (.56, .1, .42), (0, s * .3, .02), bevel=.02) for s in (1, -1)]; ball(mat('#ffe27a', .3, glow=.5), .3, (-.02, 0, .42), (.7, 1.15, .5)); [ball(mat(('#ffcf3a', '#7fdcf0', '#ff5a5a')[k % 3], .2, .4 * (k % 3 == 0), glow=.15), .07, (.02 + .13 * math.cos(k * 2.4), .27 * math.sin(k * 2.4), .56), seg=8) for k in range(11)]
        with Rec() as c: cyl(lemn('#d99a55', 'y'), .27, .78, (0, -.39, 0), (-math.pi / 2, 0, 0), bevel=.03); box(lemn('#d99a55', 'y'), (.52, .78, .08), (0, 0, -.05), bevel=.02); [cyl(m, .295, .1, (0, s * .3 - .05, 0), (-math.pi / 2, 0, 0), bevel=.015) for s in (1, -1)]
        c.group(loc=(-.3, 0, .64), rot=(0, -.95, 0)); box(m, (.07, .16, .16), (.26, 0, .28), bevel=.03); ball(mat('#6b4226'), .025, (.305, 0, .36))
    q.group(scale=.85); flori(.2, .5, R=.14, n=8, seed=4)

# ---------- satul ----------
def gara(inchisa=False):
    v = '#4f9150' if not inchisa else '#8a8a72'; cr = CREM if not inchisa else '#d9ccb4'
    with Rec() as q: pereti(1.7, 1.9, .95, v, cr); usa('x', 0, .87, .46, .68, v, .04); [fereastra('x', s * .62, .44, .87, .3, .34, v, not inchisa, s + 3) for s in (1, -1)]; fereastra('y', 0, .44, .97, .36, .38, v, not inchisa)
    warp(q.o, cald, .3, .018, 3); patru(1.85, .75, .97, 4, ('#5f9e58', '#4d8a49', '#78b56b', '#43793f') if not inchisa else ('#97917a', '#857f68', '#a8a28a', '#746e5a'), .2, .27, 3, 2.05)
    with Rec() as c: cyl(mat(AUR, .4, .4), .26, .08, (0, 0, 0), (0, math.pi / 2, 0), bevel=.03); cyl(mat(ALB, .6), .21, .1, (0, 0, 0), (0, math.pi / 2, 0), bevel=.01); box('#3a2a2a', (.02, .03, .15), (.1, 0, 0), bevel=.005); box('#3a2a2a', (.02, .11, .03), (.1, .05, -.01), bevel=.005)
    c.group(loc=(.98, 0, 1.2), rot=(0, -.2, 0)); [box(lemn(W3[k % 3], 'y'), (.24, 2.7, .1), (1.18 + .25 * k, 0, .02), bevel=.02) for k in range(3)]
    if inchisa: [box(lemn('#a08a72', 'y'), (.06, .75, .13), (.95, 0, .22 + .24 * k), (.25 * (-1) ** k, 0, 0), .02) for k in range(2)]; return
    masa(1.35, .85, .32, .7, .22); [box(lemn(c, 'x'), (.26, .4, .3), (1.38, -.8 - .12 * k, .12 + .28 * k), (0, 0, .1 * k), .04) for k, c in enumerate(('#a5562c', ALBAS))]; stalp(1.65, 1.2, 1.15, 0, .05, '#4a4a52'); ball(mat('#ffe08a', .3, glow=.8), .11, (1.65, 1.2, 1.24)); tufa(-.95, 1.2, .24, 4, flori='#ff8fae', n=420)
def tren():
    """Locomotivă mică cu abur și un vagon; botul spre +x."""
    r_, v = mat(ROSU, .5, brush=.05, edge=.9), mat('#3f8f5a', .55, brush=.05, edge=.9); au = mat(AUR, .35, .5); ne = mat('#4a4550', .5, .3)
    with Rec() as q:
        box(ne, (1.7, .78, .14), (.95, 0, .24), bevel=.04); cyl(v, .36, 1.0, (.75, 0, .74), (0, math.pi / 2, 0), bevel=.05); [cyl(au, .375, .06, (x, 0, .74), (0, math.pi / 2, 0), bevel=.015) for x in (.85, 1.3)]; cyl(ne, .31, .06, (1.73, 0, .74), (0, math.pi / 2, 0), bevel=.02); cyl(au, .1, .09, (1.75, 0, .74), (0, math.pi / 2, 0), bevel=.02)
        lathe(ne, [(0, 0), (.11, 0), (.12, .26), (.24, .42), (.22, .46), (0, .46)], (1.42, 0, 1.02), seg=24); ball(au, .15, (1.02, 0, 1.1), (1, 1, .9)); box(r_, (.72, .84, .72), (.38, 0, .36), bevel=.06); [box(mat('#a9e2f5', .12, edge=0), (.36, .9, .26), (.4, 0, .74), bevel=.04)]; box(mat('#a9e2f5', .12, edge=0), (.76, .56, .24), (.38, 0, .76), bevel=.04); box(mat('#fff3dc', .7), (.96, 1.02, .09), (.38, 0, 1.08), bevel=.04)
        for x, R in ((1.5, .19), (1.08, .19), (.4, .28)): [(cyl(r_, R, .1, (x, s * .43 - .05, R), (-math.pi / 2, 0, 0), bevel=.03), cyl(au, R * .4, .13, (x, s * .43 - .065, R), (-math.pi / 2, 0, 0), bevel=.02)) for s in (1, -1)]
        tube(au, [(1.5, .52, .2), (.4, .52, .26)], .03); poly(r_, [(0, 0), (.28, 0), (0, .22)], .7, (1.8, 0, .05), bevel=.02)
        box(ne, (1.4, .74, .12), (-.95, 0, .26), bevel=.04); [box(lemn(ALBAS, 'x'), (1.35, .07, .15), (-.95, s * .4, .38 + .17 * k), bevel=.025) for s in (1, -1) for k in range(2)]; [box(lemn(ALBAS, 'y'), (.07, .8, .32), (x, 0, .38), bevel=.025) for x in (-1.6, -.3)]; box(lemn('#d99a55', 'x'), (1.3, .76, .05), (-.95, 0, .38), bevel=.01); [(cyl(r_, .19, .1, (x, s * .43 - .05, .19), (-math.pi / 2, 0, 0), bevel=.03), cyl(au, .08, .13, (x, s * .43 - .065, .19), (-math.pi / 2, 0, 0), bevel=.02)) for x in (-1.35, -.55) for s in (1, -1)]; tube(ne, [(-.3, 0, .3), (.05, 0, .3)], .05)
    ladita(-1.28, 0, .42, .44, mormane('#e8352c', .09)); ladita(-.8, .12, .42, .42, mormane('#8bc63c', .085), .1); sac(-.5, -.12, .42, .17, fill='#ffd447')
def bacanie():
    with Rec() as q: pereti(1.45, 1.55, .9, '#3f9a58', '#fff6e0', front=.62); tigle(1.5, 1.55, .72, .92, .2, .235, .27, 4, ('#5fae62', '#4c9850', '#79c274', '#3f8444')); [box(lemn('#fff3dc'), (1.05, .08, .13), (s * .44, .98, 1.3), (0, s * .78, 0), .03) for s in (1, -1)]; usa('x', -.45, .74, .38, .62, '#3f9a58', .04); fereastra('x', .25, .36, .74, .5, .36, '#3f9a58', False); fereastra('y', 0, .4, .79, .34, .34, '#3f9a58')
    warp(q.o, cald, .26, .018, 4); copertina(1.5, .5, .98, .74, 0, ('#3f9a58', ALB), 7, .4); [ladita(1.05, y, 0, .42, f, a, k) for k, (y, f, a) in enumerate(((.05, mormane('#e8352c', .085), .05), (.52, mormane('#ffb52b', .085), -.05), (.98, mormane('#8bc63c', .085), .1)))]; sac(.4, 1.12, 0, .17, fill='#ffd447'); butoi(-.1, 1.12, 0, .16, .36, '#8a2f8a'); tufa(-.95, .85, .22, 4, n=400)
def ceainarie():
    p = var('#fff6ec'); al = mat(ALBAS, .6, brush=.03)
    with Rec() as q:
        blob(p, [(0, 0, .3, .78, .78, .42), (0, 0, .7, .8, .8, .5), (0, 0, 1.0, .62, .62, .3)], .04, 6); lathe(al, [(.5, 0), (.74, 0), (.8, .14), (.6, .14)], seg=40); lathe(al, [(0, .22), (.12, .2), (.36, .12), (.52, 0), (.5, -.05), (0, -.05)], (0, 0, 1.27), seg=36); ball(mat(AUR, .35, .5), .13, (0, 0, 1.58)); tube(p, [(0, .65, .5), (0, 1.02, .72), (0, 1.12, 1.15), (0, 1.24, 1.28)], .17, .09); tube(al, [(0, -.66, 1.05), (0, -1.12, 1.05), (0, -1.16, .5), (0, -.7, .35)], .08)
        for k in range(12): a = k * .5236; o = box(mat((ALBAS, ROSU)[k % 2], .7), (.08, .13, .13), (.722 * math.cos(a), .722 * math.sin(a), .84)); o.rotation_euler = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.pi / 4, 3, 'X')).to_euler()
    usa('x', 0, .8, .42, .6, ALBAS, .02); masa(1.02, .72, .5, .5, .34, .3, lambda z: [(lathe(mat(ALB, .4), [(0, 0), (.05, 0), (.08, .08), (0, .07)], (x, y, z), seg=18), cyl(mat('#b9661c', .2), .068, .01, (x, y, z + .068), bevel=0)) for x, y in ((.08, -.1), (-.08, .1))], '#fff6ec'); cyl(lemn('#d99a55'), .13, .26, (1.38, .45, 0), bevel=.03); tufa(.9, -.78, .24, 5, flori='#ffd23a', n=430); tufa(-.6, 1.1, .22, 3, flori='#ffffff', n=420); slabs([(1.0, -.05, .15), (1.24, .05, .11)], 3)
def pensiune():
    with Rec() as q:
        pereti(1.45, 1.6, 1.5, '#c23b30', '#fff1d6', front=.62); [box(lemn('#c9803f', 'y'), (.1, 1.66, .11), (.74, 0, .8), bevel=.03), box(lemn('#c9803f', 'x'), (1.5, .1, .11), (0, .81, .8), bevel=.03)]; tigle(1.5, 1.6, .72, 1.52, .2, .235, .27, 6, ('#7d8fa6', '#6b7d94', '#92a4ba', '#5d6f86')); [box(lemn('#fff3dc'), (1.05, .08, .13), (s * .44, 1.0, 1.9), (0, s * .78, 0), .03) for s in (1, -1)]
        usa('x', 0, .74, .42, .62, '#c23b30', .04); [fereastra('x', y, z, .74, .26, .3, '#c23b30', z > 1, int(y * 9 + z * 3)) for y in (-.52, .52) for z in (.36, 1.08)]; fereastra('x', 0, 1.08, .74, .26, .3, '#c23b30', True, 8); [fereastra('y', y, z, .82, .26, .3, '#c23b30', z > 1, 5) for y in (-.36, .36) for z in (.36, 1.08)]; horn(-.4, .3, 1.9, .55)
    warp(q.o, cald, .28, .018, 6); stalp(1.05, .75, .95, 0, .05); box(lemn('#e0a866'), (.06, .5, .3), (1.05, .75, .62), bevel=.03); [box(mat('#5a7fd0', .8), (.075, .3, .07), (1.055, .75, .7), bevel=.02), ball(mat(ALB, .8), .06, (1.09, .64, .8), (.4, 1.3, .8))]; tufa(.98, -.6, .24, 5, flori='#ff8fae', n=430); tufa(.3, 1.1, .22, 7, flori='#ffd23a', n=420); tufa(-.4, 1.12, .22, 8, n=400); slabs([(1.0, 0, .16), (1.24, .1, .11)], 5)
def teatru():
    mo = mat('#8a4fb0', .75, brush=.03); au = mat(AUR, .4, .45)
    with Rec() as q:
        box(mo, (1.3, 1.75, 1.25), (-.2, 0, .02), bevel=.07); [box(mat('#fff3dc', .75), (.12, .16, 1.22), (.46, s * .82, .02), bevel=.04) for s in (1, -1)]; box(lemn('#d99a55', 'y'), (.75, 1.75, .24), (.75, 0, 0), bevel=.04); box(mat('#5a2f7a', .8), (.06, 1.45, .95), (.46, 0, .24), bevel=.02)
        for s in (1, -1): [tube(mat(ROSU, .8, brush=.04), [(.56, s * (.3 + .085 * k), 1.16), (.58, s * (.42 + .07 * k), .75), (.56, s * (.46 + .065 * k), .26)], .065, .06) for k in range(5)]
        [ball(mat(ROSU, .8), .16, (.6, (k - 2) * .29, 1.14), (.5, 1, .75)) for k in range(5)]; [ball(au, .045, (.68, (k - 1.5) * .29, 1.05)) for k in range(4)]
    warp(q.o, cald, .3, .015, 2); patru(1.45, .7, 1.27, 4, ('#ffc93e', '#f0b12a', '#ffd968', '#dc9c1c'), .16, .27, 2, 1.9)
    with Rec() as m:
        for s, c in ((1, '#fff6e2'), (-1, '#ffb9cc')):
            with Rec() as f: ball(mat(c, .5), .2, (0, 0, 0), (.35, 1, 1.15)); [ball('#3a2a3a', .035, (.07, y, .05), (.4, 1.2, .8)) for y in (-.07, .07)]; tube('#3a2a3a', [(.075, -.09, -.07 - .0 * s), (.08, 0, -.07 - .05 * s), (.075, .09, -.07)], .016)
            f.group(loc=(.02 * s, s * .17, 0), rot=(s * -.25, 0, 0))
    m.group(loc=(.86, 0, 1.55), rot=(0, -.3, 0)); [cyl(lemn('#c98a45'), .12, .22, (1.4, y, 0), bevel=.03) for y in (-.45, 0, .45)]; tufa(.6, 1.12, .22, 4, flori='#c9a0ff', n=420); tufa(.6, -1.1, .22, 6, flori='#ffd23a', n=420)

# ---------- decor, câte o celulă ----------
def d_flori(): [box(lemn(W3[k % 3], 'x' if k > 1 else 'y'), (.95, .08, .15) if k > 1 else (.08, .95, .15), (0, (k - 2.5) * .88, 0) if k > 1 else ((k - .5) * .88, 0, 0), bevel=.03) for k in range(4)]; box(mat('#7a4a2c', .9), (.85, .85, .1), bevel=.03); [flori(x, y, c, .23, 13, int(x * 9 + y * 5) + 9, .22) for x, y, c in ((-.2, -.2, ('#ee3f38', '#ff6a5a')), (.2, -.2, ('#ffd23a', '#ffb52b')), (-.2, .2, ('#a06fe8', '#c9a0ff')), (.2, .2, ('#ff8fae', '#ffffff')))]
def d_gard(): r = random.Random(1); [tube(lemn('#a5652f', 'z'), [(0, -.44 + .22 * k, 0), (j(r, .02), -.44 + .22 * k, .55 + j(r, .04))], .045) for k in range(5)]; [tube(lemn(W3[z % 3]), [(((-1) ** (k + z)) * .06, -.5 + .125 * k + 0, .07 + .075 * z) if k % 2 else (0, -.5 + .125 * k, .07 + .075 * z) for k in range(9)], .042) for z in range(6)]; flori(.14, .25, ('#ff8fae', '#ffffff'), .12, 7, 3, .12)
def d_felinar(): m = mat('#3f5a78', .5, .3, edge=1.0); lathe(m, [(0, 0), (.16, 0), (.15, .08), (.07, .14), (.055, .3), (0, .3)], seg=20); tube(m, [(0, 0, .2), (0, 0, 1.15)], .05, .042); lathe(mat('#ffdf7a', .3, glow=1.0, edge=0), [(0, 0), (.1, 0), (.15, .26), (0, .26)], (0, 0, 1.2), seg=6, sub=0); [box(m, (.3, .3, .05), (0, 0, z), bevel=.02) for z in (1.15, 1.46)]; lathe(m, [(0, .2), (.05, .12), (.2, 0), (0, 0)], (0, 0, 1.5), seg=20); ball(mat(AUR, .4, .5), .04, (0, 0, 1.72)); lathe(lemn('#b9763a'), [(0, 0), (.1, 0), (.13, .1), (0, .1)], (.17, .1, .62), seg=16); tube(m, [(0, 0, .75), (.17, .1, .75)], .018); flori(.17, .1, R=.14, n=9, seed=2, h=.78) if False else [ball(mat(c, .7, glow=.1), .055, (.17 + .08 * math.cos(a), .1 + .08 * math.sin(a), .76)) for c, a in (('#ee3f38', 0), ('#ffd23a', 1.5), ('#ff8fae', 3), ('#ffffff', 4.5))]; flori(0, 0, ('#ffffff', '#ffd23a'), .22, 9, 5, .1)
def d_banca(): [box(lemn(ALBAS, 'y'), (.12, .98, .06), (-.08 + .14 * k, 0, .28), bevel=.02) for k in range(3)]; [box(lemn(ALBAS, 'y'), (.06, .98, .12), (-.2 - .03 * k, 0, .42 + .15 * k), (0, -.2, 0), .02) for k in range(2)]; [(box(lemn('#a5652f', 'z'), (.42, .09, .28), (.04, s * .36, 0), bevel=.03), tube(lemn('#a5652f'), [(-.16, s * .36, .28), (-.26, s * .36, .72)], .045)) for s in (1, -1)]; box(mat(ROSU, .85, brush=.04), (.2, .24, .1), (.04, -.26, .35), (0, 0, .15), .04); ball(mat('#ffcf3a', .4), .07, (.08, .2, .41)); flori(.2, .52, R=.12, n=7, seed=1); flori(-.15, -.55, ('#8fb8ff', '#ffffff'), .12, 7, 2)
def d_fantana(): zid_rotund(.33, .42, 3, at=(.1, .06)); cyl(APA(), .27, .02, (.1, .06, .4), bevel=0); tube(lemn('#a5652f', 'z'), [(-.42, -.3, 0), (-.44, -.32, 1.15)], .075, .065); tube(lemn('#c98a45'), [(-.72, -.55, .92), (-.44, -.32, 1.2), (.12, .08, 1.68)], .05, .035); tube('#e8d3a8', [(.12, .08, 1.66), (.1, .06, .7)], .016); lathe(lemn('#b9763a', 'z'), [(0, 0), (.09, 0), (.12, .2), (0, .18)], (.1, .06, .5), seg=16); [lathe(mat('#7f8790', .4, .5), [(.08, 0), (.112 + .02 * k, 0), (.112 + .02 * k, .03), (.08, .03)], (.1, .06, .53 + .1 * k), seg=16) for k in (0, 1)]; ball(mat('#b5a993', .9), .14, (-.74, -.56, .86)); flori(.38, -.28, R=.13, n=8, seed=3)
def d_sperietoare():
    tube(lemn('#a5652f', 'z'), [(0, 0, 0), (0, 0, 1.0)], .045); tube(lemn('#c98a45'), [(0, -.46, .72), (0, .46, .72)], .035); c = mat('#e8652a', .85, brush=.05); blob(c, [(0, 0, .5, .15, .17, .18), (0, 0, .66, .12, .16, .1), (0, .2, .7, .08, .14, .075), (0, -.2, .7, .08, .14, .075)], .02, 4); r = random.Random(1); [foaie(V(k), .17, .02, (0, s * .32 + j(r, .02), .71), (s * -1.5 + j(r, .5), j(r, .4), 0), .3, 4) for s in (1, -1) for k in ('#f4d568', '#e3b844') for _ in range(6)]; [foaie(V('#f4d568'), .15, .02, (j(r, .1), j(r, .12), .4), (0, 2.7 + j(r, .3), j(r, 3)), .2, 4) for _ in range(12)]; [box(mat(k, .85), (.05, .12, .12), (.15, y, z), (j(r, .3), 0, 0), .015) for k, y, z in ((ALBAS, .06, .42), ('#ffd23a', -.07, .56))]
    ball(mat('#f0cf8c', .85, brush=.05), .19, (.01, 0, .95)); ochi((.13, .062, 1.0), .05, '#f0cf8c', (0, .05), .55, .1, .1, .1, .1) if False else [ball('#3a2418', .03, (.19, s * .07, .98)) for s in (1, -1)]; ball('#e8652a', .04, (.2, 0, .93), (1.4, .8, .8)); tube('#8f3a28', [(.17, -.09, .87), (.2, 0, .85), (.17, .09, .87)], .012); m = mat('#e8c06a', .85, brush=.05); lathe(m, [(.32, 0), (.31, .025), (.17, .04), (.14, .2), (0, .27), (0, 0)], (0, 0, 1.05), (.08, -.1, 0), seg=26); tube(ROSU, [(.165 * math.cos(a), .165 * math.sin(a), 1.11) for a in [k * .5236 for k in range(13)]], .025); flori(.2, .2, R=.13, n=7, seed=3)
def d_capita():
    r = random.Random(3); tube(lemn('#a5652f', 'z'), [(0, 0, 0), (.02, 0, 1.4)], .04); f = lambda t: .46 * (1 - t ** 1.7) + .04 * math.sin(t * 9); lathe(mat('#cf9f3a', .9, edge=0), [(f(t / 8), t / 8 * 1.18) for t in range(9)], seg=20); P = [proto(lambda c=c: [foaie(V(c, .1), .22, .02, (.02 * k, 0, 0), (0, .15 * k, .3 * k), .3, 4) for k in range(3)]) for c in ('#f4d568', '#e3b844', '#ffe58c', '#c99a30')]; S = [[] for _ in P]
    for i in range(850): t = r.random() ** 1.1; a = r.random() * 6.283; R = f(t) + .015; S[r.randrange(4)].append(((R * math.cos(a), R * math.sin(a), t * 1.18 + .06), r.uniform(.8, 1.2), (0, 2.75, a + math.pi / 2 + j(r, .3)) if False else tuple(Vector((.35 * math.cos(a) + j(r, .3), .35 * math.sin(a) + j(r, .3), -1)).to_track_quat('Z', 'Y').to_euler())))
    [inst(p, s) for p, s in zip(P, S)]; tube(lemn('#c98a45', 'z'), [(.55, .2, 0), (.25, .1, .95)], .03); [tube(mat('#8f949a', .4, .5), [(.25, .1 + .06 * k, .95), (.2, .1 + .07 * k, 1.12)], .014) for k in (-1, 0, 1)]
def d_stupi():
    for x, y, c, k in ((-.12, -.26, '#ffc93e', 1.0), (.14, .24, '#5fb8c8', .92)):
        with Rec() as q: [box(lemn(tone(c, .04 * (i % 2)), 'y'), (.36, .36, .15), (0, 0, .13 + .155 * i), bevel=.025) for i in range(3)]; [box(lemn('#a5652f'), (.07, .07, .14), (a * .13, b * .13, 0), bevel=.015) for a in (1, -1) for b in (1, -1)]; box(lemn('#8a5230'), (.5, .5, .07), (0, 0, .59), (0, .05, 0), .025); box('#4a2a1c', (.03, .18, .035), (.18, 0, .16), bevel=.01); box(lemn('#d99a55'), (.1, .24, .03), (.21, 0, .12), bevel=.01)
        q.group(loc=(x, y, 0), scale=k)
    for x, y, z in ((.32, -.1, .75), (.05, .02, .95), (.42, .32, .85), (-.05, .4, .9)): ball(mat('#ffc52e', .5, glow=.15), .042, (x, y, z), (1.3, 1, 1)); ball('#3a2418', .043, (x, y, z), (.35, 1.04, 1.04)); [ball(mat('#ffffff', .3, glow=.3), .035, (x - .01, y + s * .035, z + .045), (.7, 1, .3)) for s in (1, -1)]
    flori(.36, -.3, ('#a06fe8', '#ffd23a', '#ffffff'), .13, 9, 2)
def d_troita(): [stalp(x, y, .95, 0, .05) for x in (-.36, .36) for y in (-.36, .36)]; patru(.8, .4, .95, 3, TIGLA, .13, .2, 2); [box(lemn(W3[k % 3], 'y'), (.22, .8, .05), (-.24 + .24 * k, 0, .03), bevel=.02) for k in range(3)]; box(lemn('#b9763a', 'y'), (.24, .82, .06), (.3, 0, .32), bevel=.02); [(lathe(mat(('#c9563a', ALBAS, '#c9563a')[k], .7), [(0, 0), (.08, 0), (.115, .14), (0, .13)], (.3, -.25 + .25 * k, .38), seg=18), [foaie(V('#86c03a'), .16, .05, (.3, -.25 + .25 * k, .5), (0, .6, a), .5, 4) for a in range(0, 6)], ball(mat(('#ee3f38', '#ffd23a', '#ff8fae')[k], .6, glow=.1), .085, (.3, -.25 + .25 * k, .64), (1, 1, .85))) for k in range(3)]
def d_morisca():
    tube(lemn('#c98a45', 'z'), [(0, 0, 0), (0, 0, .95)], .04)
    with Rec() as q:
        for k in range(8): bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, 0, 0), (.0, .02, .42), (.09, .2, .34), (.03, .16, .14))]; bm.faces.new(v); import kit; o = kit._add(bm, 'pală', mat((ROSU, '#ffd23a', ALBAS, '#6cc04a')[k % 4], .5, brush=.03, glow=.08), smooth=False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .025; o.rotation_euler = (k * .7854, 0, 0)
        ball(mat(ALB, .4), .065, (.05, 0, 0))
    q.group(loc=(.08, 0, .98), rot=(0, -.1, 0)); flori(.05, .1, ('#ffffff', '#ff8fae'), .22, 12, 3, .12)
def d_iaz(): zid_rotund(.46, .13, 4, 13, 1, .19); cyl(APA(), .42, .012, (0, 0, .118), bevel=0); [(cyl(mat('#6cae2f', .6, glow=.05), .105, .015, (x, y, .13), bevel=.004), c and [foaie(mat(c, .6, glow=.12), .12, .05, (x, y, .14), (0, .35 + .4 * (k % 2), k * .7), .3, 4) for k in range(9)]) for x, y, c in ((.13, .13, '#ff9ac0'), (-.17, .1, None), (-.03, -.19, '#ffffff'), (.2, -.1, None))]; [tube(V('#7fb53a'), [(-.36 + .04 * k, -.3 + .03 * k, 0), (-.38 + .05 * k, -.32, .5 + .06 * k)], .012, .006) for k in range(4)]; [cyl('#8a5230', .03, .13, (-.38 + .05 * k, -.32, .5 + .06 * k - .05), bevel=.012) for k in range(3)]; ball(mat('#7cc63c', .5), .07, (.32, .3, .19), (1.2, 1, .8)); [ball(ALB, .025, (.36, .3 + s * .035, .25)) for s in (1, -1)]
def d_foisor(): cyl(lemn('#d99a55'), .5, .13, bevel=.03, seg=8); [stalp(.4 * math.cos(a * .785 + .39), .4 * math.sin(a * .785 + .39), .78, .12, .038, '#fff3dc') for a in range(8)]; [tube(lemn('#fff3dc'), [(.4 * math.cos(a * .785 + .39), .4 * math.sin(a * .785 + .39), z), (.4 * math.cos(a * .785 + 1.175), .4 * math.sin(a * .785 + 1.175), z)], .025) for a in range(1, 8) for z in (.28, .4)]; T = ('#3fb0a0', '#329686', '#58c8b6'); [[box(mat(T[(k + i) % 3], .7, brush=.035, edge=.6), (.2, 6.283 * R / n * .97, .06), ((R - .06) * math.cos(a), (R - .06) * math.sin(a), .95 + .1 * i), (0, .6, a), .022) for k, a in enumerate([(u + .5 * (i % 2)) * 6.283 / n for u in range(n)])] for i, (R, n) in enumerate(((.62, 16), (.46, 13), (.3, 9), (.16, 5)))]; lathe(mat(T[1], .7), [(0, .42), (.1, .36), (.56, 0), (0, 0)], (0, 0, .92), seg=16); ball(mat(AUR, .4, .5), .065, (0, 0, 1.4)); flori(.5, .25, R=.12, n=8, seed=1)
def d_ceas(): lathe(mat('#7a4a2c', .9), [(0, 0), (.46, 0), (.45, .1), (0, .2)]); [ball(mat(('#ee3f38', '#ffd23a')[k % 2], .6, glow=.1), .075, (.4 * math.cos(k * .5236), .4 * math.sin(k * .5236), .15)) for k in range(12)]; P = proto(lambda: [foaie(V(c), .1, .035, (.015 * k, 0, 0), (0, .5, k * 2), .5, 4) for k, c in enumerate(('#6fa92f', '#93c93e', '#b4dc52'))]); r = random.Random(2); inst(P, [((q * math.cos(a), q * math.sin(a), .19 - .08 * q), r.uniform(.8, 1.1), (0, 0, a)) for q, a in [(.33 * math.sqrt(r.random()), r.random() * 6.3) for _ in range(150)]]); [tube(mat(ALB, .6, glow=.1), [(0, 0, .28), p], .03, .018) for p in ((.27, .06, .25), (-.03, .2, .27))]; ball(mat(AUR, .35, .5), .06, (0, 0, .29)); zid_rotund(.49, .09, 2, 20, 1, .1)
def d_havuz(): zid_rotund(.46, .24, 5, 15, 2, .13); cyl(APA(), .42, .012, (0, 0, .226), bevel=0); s_ = mat('#d8ccb5', .8, brush=.05); lathe(s_, [(0, 0), (.13, 0), (.07, .14), (.07, .34), (.24, .44), (.27, .5), (.22, .5), (0, .44)], (0, 0, .12), seg=26); cyl(APA(), .22, .02, (0, 0, .59), bevel=0); w = mat('#dff6ff', .15, glow=.3, edge=0, ao=0); [tube(w, [(0, 0, .62), (.1 * math.cos(a), .1 * math.sin(a), .95), (.24 * math.cos(a), .24 * math.sin(a), .8), (.34 * math.cos(a), .34 * math.sin(a), .2)], .026, .014) for a in [k * .7854 for k in range(8)]]; ball(w, .075, (0, 0, .97)); [ball(w, .045, (.35 * math.cos(a), .35 * math.sin(a), .24), (1, 1, .5)) for a in [k * .7854 for k in range(8)]]
def d_carusel():
    cyl(mat(ROSU, .6, brush=.03), .48, .12, bevel=.03); lathe(mat(AUR, .4, .4), [(.44, 0), (.495, 0), (.495, .05), (.44, .05)], (0, 0, .05), seg=36); tube(mat(AUR, .4, .45), [(0, 0, .1), (0, 0, 1.0)], .065)
    for a, c in ((.5, '#fff6e2'), (2.07, '#ff9ac0'), (3.64, '#8fc8ff'), (5.2, '#ffe08a')):
        with Rec() as q: m = mat(c, .6, brush=.03); tube(mat(AUR, .4, .45), [(0, 0, .1), (0, 0, .9)], .018); blob(m, [(0, 0, .4, .13, .075, .075), (.12, 0, .52, .055, .05, .09), (.17, 0, .58, .07, .045, .045)], .014, 3); [tube(m, [(x, s * .035, .36), (x + .05 * (1 if x > 0 else -1), s * .035, .2)], .024) for x in (.08, -.09) for s in (1, -1)]; box(mat(ROSU, .7), (.1, .16, .03), (0, 0, .46), bevel=.012); tube(mat('#b9763a'), [(-.13, 0, .43), (-.22, 0, .3)], .03, .014)
        q.group(loc=(.32 * math.cos(a), .32 * math.sin(a), .03 * math.sin(a * 2)), rot=(0, 0, a + 1.57))
    n = 12
    for k in range(n): a, b = k * 6.283 / n, (k + 1) * 6.283 / n; bm = bmesh.new(); R = .58; bm.faces.new([bm.verts.new(p) for p in ((0, 0, .42), (R * math.cos(a), R * math.sin(a), 0), (R * 1.0 * math.cos((a + b) / 2), R * math.sin((a + b) / 2), -.1), (R * math.cos(b), R * math.sin(b), 0))]); import kit; o = kit._add(bm, 'pânză', mat((ROSU, ALB)[k % 2], .75, brush=.03, glow=.05), (0, 0, .92), smooth=False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .04
    ball(mat(AUR, .35, .5), .075, (0, 0, 1.38))
def d_balon():
    for k in range(12):
        a, b = k * .5236, (k + 1) * .5236; bm = bmesh.new(); g = []
        for i in range(11): t = i / 10; ph = math.pi * (.0 + .86 * t); R = .47 * math.sin(ph) + (.0 if i else .02); z = 1.32 + .5 * math.cos(ph) * (1 if t < .5 else 1.12); g.append([bm.verts.new((R * q * math.cos(c), R * q * math.sin(c), z)) for c, q in ((a, 1), ((a + b) / 2, 1.035), (b, 1))])
        [bm.faces.new((g[i][u], g[i][u + 1], g[i + 1][u + 1], g[i + 1][u])) for i in range(10) for u in (0, 1)]; import kit; o = kit._add(bm, 'felie', mat((ROSU, '#ffd23a', ALBAS)[k % 3], .55, brush=.04, glow=.05)); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .03
    lathe(mat(AUR, .4, .4), [(.16, 0), (.225, 0), (.215, .07), (.16, .07)], (0, 0, .74), seg=24); [tube('#8a5230', [(.17 * a, .17 * b, .76), (.13 * a, .13 * b, .36)], .014) for a in (1, -1) for b in (1, -1)]; lathe(mat('#c98a45', .85, brush=.06), [(0, 0), (.15, 0), (.19, .27), (0, .25)], (0, 0, .06), seg=20); [lathe(lemn('#e0a866'), [(.13, 0), (R, 0), (R, .04), (.13, .04)], (0, 0, z), seg=20) for z, R in ((.31, .21), (.16, .185))]; [sac(.17 * math.cos(a), .17 * math.sin(a), .1, .045) for a in (.2, 1.4)]; flori(.3, .2, R=.12, n=7, seed=2)
def d_statuie():
    g = mat('#ffc52e', .28, .7, brush=.03, edge=1.0, glow=.06); s = mat('#d8ccb5', .85, brush=.05); lathe(s, [(0, 0), (.4, 0), (.39, .12), (.29, .17), (.27, .4), (.35, .46), (.34, .54), (0, .54)], seg=28); blob(g, [(0, 0, .8, .25, .19, .2), (.15, 0, .98, .13, .12, .17), (.18, 0, 1.16, .125, .12, .12), (-.2, 0, .86, .12, .12, .13)], .02, 5); [foaie(g, .4, .1, (-.2, (k - 2) * .05, .9), (0, -.3 - .24 * k, 0), .7, 6) for k in range(5)]; lathe(g, [(0, .12), (.045, 0), (0, 0)], (.29, 0, 1.15), (0, math.pi / 2, 0), seg=12); [ball(g, .05, (.23 - .07 * k, 0, 1.29 + .025 * (k == 1)), (1, .6, 1.3)) for k in range(3)]; [foaie(g, .24, .09, (.02, sg * .19, .92), (sg * 2.2, -.5, 0), .4, 5) for sg in (1, -1)]; [ball('#7a4a10', .02, (.27, sg * .085, 1.19)) for sg in (1, -1)]; [tube(g, [(.03, sg * .08, .66), (.05, sg * .08, .54)], .028) for sg in (1, -1)]; flori(.36, .28, R=.13, n=8, seed=5); flori(.3, -.36, ('#ffffff', '#ffd23a'), .12, 7, 6)
SAT = dict(gara=gara, gara_inchisa=lambda: gara(True), tren=tren, t_bacanie=bacanie, t_ceainarie=ceainarie, t_pensiune=pensiune, t_teatru=teatru)
def indicator():
    """Stâlpul strâmb cu săgeți care arată spre sat."""
    with Rec() as q:
        stalp(0, 0, 1.75, 0, .075)
        for k, (z, s, c) in enumerate(((1.42, 1, '#e0a866'), (1.08, -1, '#f0c078'), (.76, 1, '#d99a55'))):
            poly(lemn(c, 'y'), [(s * -.34, -.1), (s * .4, -.1), (s * .6, 0), (s * .4, .1), (s * -.34, .1)], .07, (.1, 0, z), (0, 0, 0)) if False else box(lemn(c, 'y'), (.07, .82, .23), (.09, .1 * s, z), (.06 * s, 0, 0), .03); box(lemn(c, 'y'), (.068, .17, .17), (.09, .5 * s, z + .012), (.785, 0, 0), .02); box(mat('#7a4a26', .8), (.02, .5, .035), (.135, .06 * s, z), (.06 * s, 0, 0), .008)
    warp(q.o, lambda p: p, .3, .014, 6); [piatra(x, y, r_, k) if False else ball(mat('#c9bda6', .88, brush=.05), r_, (x, y, .05), (1, 1.2, .7)) for k, (x, y, r_) in enumerate(((.16, .12, .13), (-.05, .2, .11), (.1, -.17, .12)))]; tufa(-.12, -.3, .2, 5, flori='#ffd23a', n=380); tufa(.02, .42, .16, 6, flori='#ff8fae', n=300)
LUCRURI = dict(indicator=indicator, c_schela=schela, panou=panou, taraba=taraba, cutie_ziar=cutie_ziar, barca=barca, barca_rupta=lambda: barca(True), mina=mina, mina_inchisa=lambda: mina(True), ponton=ponton, ponton_rupt=lambda: ponton(True), cufar=cufar, gard_x=lambda: gard('x'), gard_y=lambda: gard('y'), gard_s=stalp_tarc, troaca=troaca, troaca_goala=lambda: troaca(False))
DECOR = {k: v for k, v in list(globals().items()) if k.startswith('d_')}
