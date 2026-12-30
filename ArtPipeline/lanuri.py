"""Culturile ca lanuri: fiecare celulă este o masă deasă, care trece puțin peste margini și se leagă de vecina ei."""
from mathutils import noise
from kit import *
V = lambda c, g=.1, **k: mat(c, glow=g, **{**VEG, **k})
def j(r, a): return r.uniform(-a, a)
_P = {}
def _once(name, f):
    """Prototipurile se refac după fiecare golire a scenei."""
    try: _P[name][0].name
    except (KeyError, ReferenceError): _P[name] = f()
    return _P[name]
def brazde(x0, y0, x1, y1, seed=4, step=.333):
    """Sol arat: brazde rotunjite pe axa y, creste deschise, șanțuri închise, bulgări."""
    r = random.Random(seed); n = int(round((x1 - x0) / step)); hi, lo = C3('#a9683a'), C3('#5f3218')
    from mathutils import noise as N
    for i in range(n):
        x = x0 + step * (i + .5); L = y1 - y0; k = int(L * 9)
        o = blob('maro', [(x + j(r, .012), y0 + .05 + (L - .1) * a / k, .012, step * .5 + j(r, .02), .075, .092 + j(r, .016)) for a in range(k + 1)], .036, 2)
        def col(v): t = np.clip((v[:, 2] - .01) / .085, 0, 1)[:, None]; n = np.array([N.noise(Vector(p) * 9) for p in v])[:, None]; c = np.clip(lo + (hi - lo) * t ** .8, 0, 1) * (1 + .22 * n); c = np.clip(c, 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        o = vcol(o, col); o.data.materials.clear(); o.data.materials.append(mat('#b8713a', .95, col='Col', edge=0, ao=.5, brush=.04))
    P = _once('bulgare', lambda: [proto(lambda c=c: ball(mat(c, .95, edge=0), .05, (0, 0, 0), (1.15, .9, .7), seg=9)) for c in ('#c98247', '#a5622f', '#8a4c26', '#d99659')]); inst(P, [((r.uniform(x0 - .02, x1 + .02), r.uniform(y0 - .04, y1 + .04), .045 + j(r, .03)), r.uniform(.35, .95), (j(r, 1), j(r, 1), r.random() * 6)) for _ in range(int(46 * (x1 - x0) * (y1 - y0)))])
def C3(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def _spice():
    out = []
    for k, (c, e, t) in enumerate((('#dcaa1e', '#f2cb26', '#f7e052'), ('#d3a016', '#ecc21c', '#f3d740'), ('#e2b62c', '#f5d63a', '#f9e868'))):
        def f():
            r = random.Random(k); tube(V(c), [(0, 0, 0), (.01, 0, .24), (.05, .01, .44)], .012, .009, 6)
            for i in range(6):
                for s in (1, -1): ball(V(e if i < 4 else t, .13), .029 - .0022 * i, (.045 + .013 * i, s * .017, .42 + .034 * i), (.85, .8, 1.35), (0, .4, 0), 8)
            for i in range(5): leaf(V(t, .1), .15, .008, (.055 + .01 * i, 0, .5 + .02 * i), (j(r, .5), .35 + j(r, .4), j(r, 2)), .1, 3)
            for i in range(2): leaf(V(c, .12), .26, .02, (0, 0, .06 + .1 * i), (0, .3, k * 2. + 3 * i), .7, 4)
        out.append(proto(f))
    return out
def grau(x0, y0, x1, y1, seed=1, dens=500):
    r = random.Random(seed); P = _once('spice', _spice); it = []; m = .075
    from mathutils import noise as N
    for _ in range(int(dens * (x1 - x0) * (y1 - y0))):
        x, y = r.uniform(x0 - m, x1 + m), r.uniform(y0 - m, y1 + m); w = N.noise(Vector((x * 1.3, y * 1.3, 3))); it.append(((x, y, 0), r.uniform(.86, 1.16) + .16 * w, (j(r, .15) + .22 * w, j(r, .15) + .1, r.uniform(-1.1, 1.3))))
    inst(P, it); front(x1 + m * .6, y0, y1, '#b26a1c', '#d8921f', seed); sidey(y1 + m * .6, x0, x1, '#b26a1c', '#d8921f', seed)
def front(x, y0, y1, a, b, seed, h=.34, n=60):
    """Tulpinile din fața lanului, mai închise la bază."""
    r = random.Random(seed + 50); [tube(V(b if k % 3 else a, .05), [(x + j(r, .03), y, 0), (x + .02 + j(r, .03), y + j(r, .03), h * r.uniform(.7, 1.1))], .012, .009, 5) for k in range(int(n * (y1 - y0))) for y in (r.uniform(y0, y1),)]
def sidey(y, x0, x1, a, b, seed, h=.34, n=60):
    r = random.Random(seed + 60); [tube(V(b if k % 3 else a, .05), [(x, y + j(r, .03), 0), (x + j(r, .03), y + .02 + j(r, .03), h * r.uniform(.7, 1.1))], .012, .009, 5) for k in range(int(n * (x1 - x0))) for x in (r.uniform(x0, x1),)]
def _stiulete():
    """Știulete mare, cu boabe și pănuși desfăcute."""
    lathe(V('#f2a916', .1), [(0, 0), (.05, .02), (.066, .1), (.058, .22), (.03, .31), (0, .33)], seg=14)
    for z in range(11):
        R = [.055, .066, .071, .073, .072, .069, .065, .059, .051, .041, .028][z]
        for a in range(11): ball(V('#ffd21f' if (a + z) % 4 else '#ffe65c', .16), .0185, (R * math.cos(a * .5712 + z * .28), R * math.sin(a * .5712 + z * .28), .035 + .0272 * z), (1, 1, .9), seg=7)
    for k, (c, a) in enumerate((('#a5cf45', 2.2), ('#8fbf38', 3.6), ('#b9dc5a', 4.9), ('#9bc83f', 1.0))): leaf(V(c, .1), .26, .07, (0, 0, -.02), (0, .28, a), .35, 6)
def _porumb():
    out = []
    for k in range(3):
        def f():
            r = random.Random(20 + k); tube(V('#7fae35'), [(0, 0, 0), (.01, 0, .4), (.0, .02, .82)], .03, .018)
            for i in range(9): leaf(V(('#5f9a2a', '#79b334', '#93c941', '#abd952')[min(3, i // 2)] if i % 3 else '#6fa92f', .1), .46 - .02 * i, .052, (0, 0, .08 + .078 * i), (0, .22, i * 2.4 + k), 1.0, 8)
            for i in range(9): leaf(V('#f7dc86' if i % 2 else '#eec25e', .2), .15, .011, (0, .02, .8), (j(r, .4), j(r, .4), i * .7), .5, 4)
        out.append(proto(f))
    return out
def porumb(x0, y0, x1, y1, seed=1):
    r = random.Random(seed); P = _once('porumb', _porumb); S = _once('stiulete', lambda: [proto(_stiulete)]); a = []; b = []; nx, ny = round((x1 - x0) * 4), round((y1 - y0) * 4.4)
    for i in range(nx):
        for k in range(ny):
            x, y, s = x0 + (i + .5) * (x1 - x0) / nx + j(r, .05), y0 + (k + .5) * (y1 - y0) / ny + j(r, .05), r.uniform(.9, 1.12); a.append(((x, y, 0), s, (j(r, .08), j(r, .08), r.random() * 6.3)))
            if i >= nx - 2 or k >= ny - 2 or r.random() < .35:
                q = r.uniform(.0, 1.57); b.append(((x + .09 * math.cos(q), y + .09 * math.sin(q), s * r.uniform(.3, .66)), r.uniform(1.1, 1.35), (j(r, .12) - .3 * math.sin(q), .3 * math.cos(q), r.random() * 6)))
    inst(P, a); inst(S, b)
def _morcov():
    out = []
    for k in range(3):
        def f():
            r = random.Random(40 + k)
            for i in range(19):
                a, t = i * 2.4 + k, .06 + .62 * (i / 18) ** .9 + j(r, .1); L = r.uniform(.3, .4); c = ('#b4e25c', '#97d146', '#79bd38', '#58a02c')[min(3, int(i / 4.8))]; p = lambda u: (L * u * math.sin(t * (.6 + .7 * u)) * math.cos(a), L * u * math.sin(t * (.6 + .7 * u)) * math.sin(a), .07 + L * u * math.cos(t * (.6 + .7 * u)))
                tube(V(c), [p(0), p(.5), p(1)], .009, .005, 5)
                for u in (.28, .38, .48, .58, .68, .78, .88, .97):
                    for s in (1, -1): leaf(V(c, .12), .1 * (1.2 - .75 * u), .0125, p(u), (t * .5 + j(r, .3), .95 * s + j(r, .2), a + 1.57), .3, 3)
                leaf(V(c, .14), .06, .014, p(1), (0, t * 1.2, a), .2, 3)
        out.append(proto(f))
    return out
def _radacina():
    pr = [(0, -.2), (.03, -.16), (.055, -.1)]; [pr.extend(((.066 + .0085 * k, -.075 + .033 * k), (.061 + .0085 * k, -.057 + .033 * k))) for k in range(5)]; pr += [(.104, .1), (.095, .13), (.062, .15), (.03, .142), (0, .14)]
    lathe(mat('#f58220', .5, glow=.06, ao=.6, brush=.03, edge=.7), pr, seg=20); lathe(mat('#7fae35', .8), [(0, 0), (.036, 0), (.026, .05), (0, .055)], (0, 0, .135), seg=12)
    for k in range(5): a = k * 1.3 + 2.2; leaf(V('#8ac93f', .12), .12, .02, (.012 * math.cos(a), .012 * math.sin(a), .16), (.5 * math.cos(a), .5 * math.sin(a), a), .5, 5)
def morcov(x0, y0, x1, y1, seed=1):
    r = random.Random(seed); P = _once('morcov', _morcov); R = _once('radacina', lambda: [proto(_radacina)]); a = []; b = []; ny = round((y1 - y0) * 4.67)
    for i in range(round((x1 - x0) * 3)):
        for k in range(ny): x, y, s = x0 + (i + .5) / 3 + j(r, .02), y0 + (k + .5) * (y1 - y0) / ny + j(r, .025), r.uniform(.95, 1.15); a.append(((x - .05, y - .035, .09), s, (.0, .0, r.random() * 6))); b.append(((x + .13 + j(r, .02), y + .06, .13), s * r.uniform(1.3, 1.6), (-.12 + j(r, .3), .5 + j(r, .16), 0)))
    inst(P, a); inst(R, b)
def frunzis(center, R, cols, n=1500, seed=1, size=.12, lobes=None, glow=.12):
    """Coroană din frunze adevărate pe câțiva lobi: tonuri închise jos și înăuntru, deschise sus."""
    r = random.Random(seed); lobes = lobes or [(Vector((0, 0, .1 * R)), R * .7)] + [(Vector((R * .55 * math.cos(a), R * .55 * math.sin(a), R * z)), R * q) for a, z, q in ((.3, .02, .5), (1.5, .16, .52), (2.7, .0, .46), (3.9, .12, .5), (5.1, -.06, .48), (.9, .55, .46), (3.3, .5, .42), (5.4, .5, .36))]
    P = [proto(lambda c=c: leaf(mat(c, **dict(VEG, glow=glow)), size, size * .4, bend=.5, seg=5)) for c in cols]; core = mat(cols[0], **VEG); c = Vector(center); it = []
    for p, q in lobes: ball(core, q * .84, c + p)
    for i in range(n):
        p, q = lobes[i % len(lobes)]; d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.2, 1))).normalized(); pos = p + d * q * r.uniform(.84, 1.05); inside = min(((pos - o).length / z for o, z in lobes if o is not p), default=9)
        if inside < .8: continue
        it.append((c + pos, r.uniform(.8, 1.3), tuple((d * .8 + Vector((j(r, .8), j(r, .8), j(r, .6) - .35))).normalized().to_track_quat('Z', 'Y').to_euler()), pos.z / R * .8 + .35 * d.z + .16 * (d.x - d.y) + j(r, .55)))
    it.sort(key=lambda t: t[3]); m = len(cols); [inst(P[k], [t[:3] for t in it[len(it) * k // m:len(it) * (k + 1) // m]]) for k in range(m)]
def copac(seed=1, k=1.0, cols=('#3a7a1e', '#4f9427', '#6cae2f', '#8bc63c', '#b3de55')):
    r = random.Random(seed); b = mat('#9a5f33', .85, grain='z', brush=.04); tube(b, [(0, 0, -.02), (.03, .02, .3 * k), (-.01, .0, .72 * k)], .125 * k, .085 * k)
    for a in (.4, 1.7, 3.1, 4.4, 5.5): tube(b, [(.03 * math.cos(a), .03 * math.sin(a), .16 * k), (.12 * k * math.cos(a), .12 * k * math.sin(a), .045), (.23 * k * math.cos(a + .2), .23 * k * math.sin(a + .2), -.01)], .06 * k, .022 * k)
    for a, z in ((.8, .66), (3.6, .6), (5.2, .7)): tube(b, [(0, 0, .45 * k), (.2 * k * math.cos(a), .2 * k * math.sin(a), z * k)], .05 * k, .03 * k)
    frunzis((0, 0, 1.06 * k), .66 * k, cols, 2100, seed, .125)
def tufa(x, y, R=.26, seed=1, cols=('#4b8c25', '#67a72e', '#86c03a', '#abd852'), flori=None, n=520):
    frunzis((x, y, R * .72), R, cols, n, seed, .085, [(Vector((0, 0, 0)), R * .8), (Vector((R * .5, R * .1, -.08 * R)), R * .6), (Vector((-.3 * R, R * .5, -.05 * R)), R * .58), (Vector((-.1 * R, -.5 * R, -.05 * R)), R * .55)]); r = random.Random(seed)
    for _ in range(14 if flori else 0): a, b = r.uniform(-.6, 2.2), r.uniform(-.1, 1.3); p = Vector((x + R * 1.0 * math.cos(a) * math.cos(b), y + R * 1.0 * math.sin(a) * math.cos(b), R * .72 + R * .85 * math.sin(b))); [ball(mat(flori, glow=.12, **VEG), .026, p + Vector((.026 * math.cos(q), .026 * math.sin(q), .01)), (1, 1, .7), seg=8) for q in (0, 1.57, 3.14, 4.71)]; ball(mat('#ffd34a', glow=.1, **VEG), .018, p + Vector((.012, .012, .02)), seg=8)

# ---------- culturi pe o celulă: f(stadiu, variantă) ----------
def _sem(r, n, x=.44, y=.44): return [((r.uniform(-x, x)), r.uniform(-y, y)) for _ in range(n)]
def _grid(r, nx, ny, a=.045, m=.5): return [(-m + (i + .5) * 2 * m / nx + j(r, a), -m + (k + .5) * 2 * m / ny + j(r, a)) for i in range(nx) for k in range(ny)]
def _stand(P, pts, r, lo=.88, hi=1.14, tip=.1, z=0): inst(P, [((x, y, z), r.uniform(lo, hi), (j(r, tip), j(r, tip), r.random() * 6.3)) for x, y in pts])
def rasad(c1, c2, w=.03, L=.15, n=4, nx=3, ny=5):
    """Stadiul 0: răsaduri pe creasta brazdelor, cu frunza fiecărei culturi."""
    def f(v):
        r = random.Random(900 + v); P = [proto(lambda k=k: [foaie(V(c1 if i % 2 else c2, .12), L * r.uniform(.8, 1.15), w, (0, 0, 0), (0, .25 + .25 * (i % 2), i * 6.283 / n + k), .7, 5) for i in range(n)]) for k in range(3)]; _stand(P, _grid(r, nx, ny, .025, .48), r, .85, 1.25, .15, .08)
    return f
def tufis(cols, L, w, n, h, spread=1.0, bend=.7, stem='#7fae35', lift=.0):
    """O plantă stufoasă: frunze pe spirală, închise jos și deschise sus."""
    def f(k):
        r = random.Random(70 + k); tube(V(stem), [(0, 0, 0), (0, 0, h * .9)], .016, .01, 6)
        for i in range(n): u = i / max(1, n - 1); foaie(V(cols[min(len(cols) - 1, int(u * len(cols)))], .11), L * r.uniform(.85, 1.15) * (1.1 - .35 * u), w * (1.1 - .3 * u), (0, 0, lift + h * u * .85), (j(r, .15), (1.15 - .95 * u) * spread + j(r, .15), i * 2.4 + k), bend, 6)
    return lambda: [proto(lambda k=k: f(k)) for k in range(3)]
VERDE = ('#4f9427', '#6cae2f', '#8bc63c', '#b3de55')
def foaie(c, L, w, loc=(0, 0, 0), rot=(0, 0, 0), bend=.3, seg=8):
    """Frunză cu fața în sus: `rot` = (răsucire, înclinare spre exterior, direcție)."""
    return leaf(c, L, w, loc, (-rot[1], rot[0], rot[2] - 1.5708), bend, seg)
def grau_c(s, v):
    r = random.Random(10 + v)
    if s == 0: return rasad('#9fd346', '#b9e25f', .014, .17, 6, 3, 7)(v)
    if s == 3: return grau(-.5, -.5, .5, .5, 30 + v)
    g = (('#5fa52c', '#7fc03a', '#a6d94f'), ('#6fb033', '#93c843', '#b9dd5c'))
    if s == 1:
        P = [proto(lambda c=c: [foaie(V(q, .13), r.uniform(.24, .36), .017, (j(r, .02), j(r, .02), 0), (j(r, .3), .12 + j(r, .2), r.random() * 6.3), .7, 5) for q in c for _ in range(2)]) for c in g]; return _stand(P, _sem(r, 200, .53, .53), r)
    P = [_spic(c, k) for k, c in enumerate((('#7fb03a', '#a9cf4b', '#d3e36a'), ('#8cba3f', '#b8d653', '#e0e87a')))]; inst(P, [((x, y, 0), r.uniform(.8, 1.0), (j(r, .16), j(r, .16), r.uniform(-1, 1))) for x, y in _sem(r, 400, .55, .55)]); front(.54, -.5, .5, '#6fa030', '#8fbf40', v); sidey(.54, -.5, .5, '#6fa030', '#8fbf40', v)
def _spic(col, k):
    c, e, t = col
    def f():
        r = random.Random(k); tube(V(c), [(0, 0, 0), (.01, 0, .24), (.03, .01, .44)], .012, .009, 6)
        for i in range(5):
            for s in (1, -1): ball(V(e if i < 3 else t, .12), .023 - .0018 * i, (.03 + .006 * i, s * .014, .42 + .032 * i), (.85, .8, 1.35), seg=8)
        for i in range(4): foaie(V(t, .13), .13, .007, (.04, 0, .5 + .02 * i), (j(r, .4), j(r, .4), 0), .1, 3)
        for i in range(3): foaie(V(c, .12), .26, .02, (0, 0, .05 + .1 * i), (0, .3, k * 2. + 2.2 * i), .7, 4)
    return proto(f)
def porumb_c(s, v):
    r = random.Random(20 + v)
    if s == 0: return rasad('#8bc63c', '#a9d84f', .03, .19, 4, 3, 4)(v)
    if s == 3: return porumb(-.5, -.5, .5, .5, 40 + v)
    k = (.45, .82)[s - 1]; P = [proto(lambda q=q: [tube(V('#8fbf38'), [(0, 0, 0), (0, 0, .78 * k)], .026, .015)] + [foaie(V(('#5f9a2a', '#79b334', '#93c941', '#b4e25c')[min(3, i // 2)], .11), (.46 - .02 * i) * (.75 + .3 * k), .05, (0, 0, (.06 + .085 * i) * k), (0, .2, i * 2.4 + q), 1.0, 8) for i in range(6 + 3 * (s - 1))] + ([foaie(V('#d3e08a', .15), .13, .011, (0, 0, .76 * k), (j(r, .35), j(r, .35), i * .8), .4, 4) for i in range(7)] if s == 2 else [])) for q in range(3)]
    _stand(P, _grid(r, 4, 4, .05), r)
def morcov_c(s, v):
    r = random.Random(30 + v)
    if s == 0: return rasad('#8bc63c', '#b4e25c', .012, .15, 7, 3, 5)(v)
    if s == 3: return morcov(-.5, -.5, .5, .5, 50 + v)
    P = _once('morcov', _morcov); _stand(P, _grid(r, 3, 5, .025), r, *((.5, .62), (.85, 1.02))[s - 1], .1, .07)
def _floare():
    """Capul de floarea-soarelui: două rânduri de petale și miez cu semințe."""
    for k in range(26): foaie(V('#ffc21a' if k % 2 else '#ffdb3d', .16), .17, .04, (0, 0, .012 * (k % 2)), (0, 1.32 - .2 * (k % 2), k * 6.283 / 26), .12, 5)
    ball(V('#6b3f1f', .02, ao=.4), .115, (0, 0, .0), (1, 1, .5)); r = random.Random(1)
    for k in range(70): q = .108 * math.sqrt(k / 70); a = k * 2.4; ball(V('#8f5a2a' if k < 26 else '#c98a35' if k % 3 else '#e6b04a', .06), .011, (q * math.cos(a), q * math.sin(a), .055 * math.sqrt(max(0, 1 - (q / .118) ** 2)) + .002), seg=6)
def floarea_c(s, v):
    r = random.Random(40 + v)
    if s == 0: return rasad('#7dbb3a', '#9bd04c', .05, .15, 4, 3, 4)(v)
    h = (.24, .5, .62)[s - 1]; P = tufis(VERDE, (.26, .32, .34)[s - 1], (.1, .12, .125)[s - 1], (8, 11, 12)[s - 1], (h, h, .42)[s - 1], .95, .6)(); pts = _grid(r, 3, 3, .045); inst(P, [((x, y, 0), r.uniform(.92, 1.1), (0, 0, r.random() * 6)) for x, y in pts])
    if s == 2: B = proto(lambda: (ball(V('#8bc63c'), .07, (0, 0, .03), (1, 1, .85)), [foaie(V('#b3de55', .12), .11, .03, (0, 0, 0), (0, .55, k * .7), -.5, 5) for k in range(9)], [foaie(V('#ffd447', .16), .06, .02, (0, 0, .07), (0, .5, k * 1.05), .2, 3) for k in range(6)])); inst(B, [((x + .02, y + .02, h + r.uniform(-.02, .06)), r.uniform(1, 1.25), (-.35, .4, r.random())) for x, y in pts])
    if s == 3: F = proto(_floare); inst(F, [((x + .07, y + .07, h + r.uniform(.0, .12) - .05 * (x + y)), r.uniform(1.0, 1.2), Matrix.Rotation(.785 + j(r, .3), 3, 'Z') @ Matrix.Rotation(.75 + j(r, .15), 3, 'Y')) for x, y in pts])
def _sfecla():
    lathe(mat('#fff0d2', .55, ao=.55, brush=.03, glow=.05), [(0, -.12), (.06, -.08), (.12, -.01), (.14, .05), (.12, .1), (.07, .13), (0, .135)], seg=22); [tube(mat('#e2c79a', .7), [(.137 * math.cos(a), .137 * math.sin(a), z), (.142 * math.cos(a + .3), .142 * math.sin(a + .3), z), (.137 * math.cos(a + .6), .137 * math.sin(a + .6), z)], .005) for a, z in ((0, .03), (.9, .07), (1.7, .02))]
    for k in range(6): a = k * 1.05 + 2; tube(V('#c23f6a'), [(.02 * math.cos(a), .02 * math.sin(a), .12), (.05 * math.cos(a), .05 * math.sin(a), .22)], .013, .009, 6); foaie(V(('#5fa52c', '#7fc03a', '#a6d94f')[k % 3], .11), .17, .055, (.05 * math.cos(a), .05 * math.sin(a), .2), (0, .35, a), .6, 6)
def sfecla_c(s, v):
    r = random.Random(50 + v)
    if s == 0: return rasad('#7dbb3a', '#c7566f', .035, .14, 4, 3, 4)(v)
    P = tufis(('#3f8a2b', '#5aa434', '#7dbd42', '#a4d65a'), (.24, .32)[s - 1], (.065, .085)[s - 1], (9, 13)[s - 1], (.08, .14)[s - 1], .8, .55, '#c23f6a', .03)() if s < 3 else None; P and _stand(P, _grid(r, 3, 4, .03), r)
    if s == 3: inst(proto(_sfecla), [((-.5 + (i + 1) / 3 - .04, y + .03, .15), r.uniform(1.05, 1.25), (j(r, .2), .2 + j(r, .15), 0)) for i in range(3) for y in (-.36, -.12, .12, .36)])
def levantica_c(s, v):
    r = random.Random(60 + v)
    if s == 0: return rasad('#9dbb7a', '#b7d093', .013, .14, 7, 3, 4)(v)
    h = (.2, .32, .38)[s - 1]; fl = (None, ('#b9b3dc', '#cfc6ee'), ('#8a5fd6', '#b085f2'))[s - 1]
    def f(k):
        q = random.Random(k)
        for i in range(26):
            a = i * 2.4; t = .75 * math.sqrt(i / 26); p = (h * math.sin(t) * math.cos(a), h * math.sin(t) * math.sin(a), h * math.cos(t) * q.uniform(.85, 1.1)); tube(V('#86a85a' if i % 2 else '#a3c06f'), [(0, 0, 0), (p[0] * .4, p[1] * .4, p[2] * .6), p], .009, .006, 5)
            if fl: [ball(V(fl[(i + z) % 2], .14), .023 - .003 * z, (p[0] * (1 + .1 * z), p[1] * (1 + .1 * z), p[2] + .026 * z), (1, 1, 1.15), seg=7) for z in range(5)]
            else: foaie(V('#b7d093', .11), .1, .014, p, (0, t, a), .3, 3)
    P = [proto(lambda k=k: f(k)) for k in range(2)]; _stand(P, _grid(r, 4, 4, .04), r)
def _dovleac(c1='#f58a1f', c2='#e0700f'):
    R = .2
    for k in range(9): a = k * .698; ball(mat(c1 if k % 2 else '#fb9c33', .5, ao=.6, brush=.03, glow=.05), R * .62, (R * .5 * math.cos(a), R * .5 * math.sin(a), R * .72), (1, 1, 1.15))
    tube(mat('#7a9a2f', .8, grain='z'), [(0, 0, R * 1.2), (.01, 0, R * 1.6), (.06, .02, R * 1.85)], R * .16, R * .11); [foaie(V('#8bc63c'), .12, .04, (0, 0, R * 1.35), (0, 1.0, k * 2.1), .5, 5) for k in range(3)]
def _frunzalata(k):
    def f():
        r = random.Random(k); [(tube(V('#8fbf38'), [(0, 0, 0), (.06 * math.cos(a), .06 * math.sin(a), h)], .012, .009, 5), foaie(V(c, .11), .24, .13, (.05 * math.cos(a), .05 * math.sin(a), h), (0, .95 + j(r, .2), a), .35, 6)) for a, h, c in ((0, .1, '#4f9427'), (1.6, .13, '#6cae2f'), (3.1, .11, '#5a9e2a'), (4.6, .15, '#8bc63c'), (.8, .2, '#a3d650'), (3.9, .2, '#93cb45'))]
    return proto(f)
def dovleac_c(s, v):
    r = random.Random(70 + v)
    if s == 0: return rasad('#6cae2f', '#8bc63c', .07, .14, 3, 2, 4)(v)
    P = [_frunzalata(k) for k in range(3)]; _stand(P, _grid(r, 3, 3 if s == 1 else 4, .06), r, *((.55, .75), (.85, 1.1), (.8, 1.05))[s - 1])
    if s == 2: F = proto(lambda: [foaie(V('#ffc21a', .16), .13, .05, (0, 0, 0), (0, .5, k * 1.257), .7, 5) for k in range(5)]); inst(F, [((x + .06, y + .06, .24), r.uniform(.9, 1.2), (0, .3, r.random() * 6)) for x, y in _grid(r, 2, 3, .07, .42)]); inst(proto(lambda: _dovleac('#9cc94a', '#7fb03a')), [((x, y, .03), .4, (0, 0, r.random())) for x, y in ((.36, -.2), (.3, .3), (-.1, .42))])
    if s == 3: inst(proto(_dovleac), [((x + j(r, .03), y + j(r, .03), .03), q * r.uniform(.95, 1.08), (j(r, .12), j(r, .12), r.random() * 6)) for x, y, q in ((.27, -.25, 1.15), (.22, .27, 1.25), (-.25, .3, 1.05), (-.22, -.22, 1.0))])
def cartof_c(s, v):
    r = random.Random(80 + v)
    if s == 0: return rasad('#5fa52c', '#7fc03a', .05, .13, 5, 3, 4)(v)
    P = tufis(('#3f7f24', '#559a2c', '#70b236', '#93cb45'), (.19, .25, .22)[s - 1], (.065, .08, .075)[s - 1], (14, 24, 20)[s - 1], (.13, .22, .18)[s - 1], 1.1, .5)(); _stand(P, _grid(r, 3, 4, .04), r)
    if s == 2: F = proto(lambda: [(([foaie(V('#fffdf6' if q else '#cdb4f2', .14), .055, .026, (x, y, z), (0, 1.0, k * 1.257), .1, 3) for k in range(5)]), ball(V('#ffc21a', .14), .017, (x, y, z + .012), seg=7)) for q, x, y, z in ((1, 0, 0, .05), (0, .07, .04, .03), (1, -.03, .08, .035))]); inst(F, [((x + .03, y + .03, .28), r.uniform(1, 1.3), (-.2, .25, r.random() * 6)) for x, y in _grid(r, 3, 3, .05)])
    if s == 3:
        T = [proto(lambda c=c, k=k: blob(mat(c, .75, ao=.5, brush=.05, glow=.04), [(0, 0, 0, .1, .078, .072), (.045, .02 * k, .01, .07, .065, .06)], .016, 3)) for k, c in enumerate(('#dba765', '#e8bd7c', '#cf9655'))]
        inst(T, [((x + j(r, .03), y + j(r, .03), z), r.uniform(.95, 1.25), (j(r, .5), j(r, .5), r.random() * 6)) for x0 in (-.17, .165, .49) for x, y, z in ((x0, -.4, .12), (x0, -.22, .13), (x0 - .03, -.05, .14), (x0, .12, .12), (x0, .3, .13), (x0 - .02, .45, .12))])
def legume(cols, fl, fr, stake, rod, nx=3, ny=4, hs=(.24, .42, .46), L=.21, w=.075):
    """Tufe cu rod atârnat pe partea dinspre privitor: ardei și roșii."""
    def f(s, v):
        if s == 0: return rasad(cols[2], cols[3], .045, .14, 4, 3, 4)(v)
        r = random.Random(sum(map(ord, fl)) + v); h = hs[s - 1]; P = tufis(cols, L, w, (14, 26, 30)[s - 1], h, 1.15, .55)(); pts = _grid(r, nx, ny, .04); _stand(P, pts, r)
        if stake: inst(proto(lambda: box(mat('#d9a066', .8, grain='z'), (.034, .034, 1), bevel=.01)), [((x - .05, y - .05, 0), (1, 1, h + .16), (j(r, .06), j(r, .06), 0)) for x, y in pts])
        if s == 2: F = proto(lambda: ([foaie(V(fl, .15), .055, .022, (0, 0, 0), (0, 1.1, k * 1.257), .1, 3) for k in range(5)], ball(V('#ffc21a', .14), .016, (0, 0, .012), seg=7))); inst(F, [((x + (.12 + j(r, .03)) * math.cos(a), y + (.12 + j(r, .03)) * math.sin(a), r.uniform(.45, 1) * h), r.uniform(1.1, 1.4), (-1.0 * math.sin(a), 1.0 * math.cos(a), 0)) for x, y in pts for a in (.0, .8, 1.6)])
        if s == 3: inst(proto(fr), [((x + (.125 + j(r, .02)) * math.cos(a), y + (.125 + j(r, .02)) * math.sin(a), z * h + j(r, .025)), r.uniform(.95, 1.2), (j(r, .15), j(r, .15), r.random() * 6)) for x, y in pts for a, z in rod])
    return f
def _ardei(): lathe(mat('#e6271f', .32, ao=.4, brush=.02, glow=.07), [(0, -.24), (.012, -.225), (.03, -.15), (.046, -.05), (.044, 0), (.02, .02), (0, .02)], seg=14); lathe(V('#7fbf38'), [(0, .05), (.012, .05), (.014, .02), (.034, .012), (.036, 0), (0, 0)], (0, 0, .005), seg=10)
def _rosie(): ball(mat('#ea3a22', .32, ao=.4, brush=.02, glow=.06), .085, (0, 0, 0), (1, 1, .86)); [foaie(V('#7fbf38'), .07, .02, (0, 0, .072), (0, 1.35, k * 1.257), .2, 4) for k in range(5)]; tube(V('#6fa92f'), [(0, 0, .07), (.01, 0, .11)], .01)
ardei_c = legume(('#2f7a2a', '#46932f', '#62ab38', '#86c647'), '#fffdf6', _ardei, False, ((-.2, .75), (.5, 1.0), (1.2, .78), (1.8, 1.02))); rosie_c = legume(('#4f8f2a', '#69a834', '#86c040', '#a9d656'), '#ffd23a', _rosie, True, ((0, .45), (.8, .78), (1.6, .5)))
def _capsuna():
    lathe(mat('#ee2b3a', .3, ao=.4, brush=.02, glow=.07), [(0, -.13), (.03, -.115), (.068, -.04), (.082, .02), (.06, .052), (0, .055)], seg=18); [ball(V('#ffe08a', .1), .008, (R * math.cos(a + z), R * math.sin(a + z), z), seg=6) for z, R in ((-.07, .056), (-.03, .074), (.012, .083)) for a in (0, .9, 1.8, 2.7, 3.6, 4.5, 5.4)]; [foaie(V('#86c63c'), .075, .025, (0, 0, .05), (0, 1.3, k * 1.05), .25, 4) for k in range(6)]
def capsuna_c(s, v):
    r = random.Random(90 + v)
    if s == 0: return rasad('#5fa52c', '#8bc63c', .055, .1, 3, 3, 4)(v)
    P = tufis(('#3a8a2b', '#53a033', '#71b63c', '#98d04f'), (.16, .2, .2)[s - 1], (.07, .085, .085)[s - 1], (11, 18, 18)[s - 1], (.09, .13, .12)[s - 1], 1.05, .5, '#8fbf38', .03)(); pts = _grid(r, 3, 4, .03); _stand(P, pts, r)
    if s == 2: F = proto(lambda: ([ball(V('#fffdf6', .14), .034, (.036 * math.cos(k * 1.257), .036 * math.sin(k * 1.257), 0), (1, 1, .45), seg=9) for k in range(5)], ball(V('#ffc21a', .14), .024, (0, 0, .014), seg=8))); inst(F, [((x + .1 + j(r, .03), y + .06 + j(r, .05), .2), r.uniform(1, 1.25), (-.3, .4, r.random())) for x, y in pts])
    if s == 3: inst(proto(_capsuna), [((x + .13 + j(r, .02), y + d + j(r, .02), .16 + j(r, .02)), r.uniform(1.25, 1.5), (j(r, .25), -.25 + j(r, .2), r.random() * 6)) for x, y in pts for d in (-.03, .1)])
def miriste(v):
    """Ce rămâne după recoltare: cioturi și paie culcate."""
    r = random.Random(v); P = [proto(lambda c=c: [tube(V(c), [(x, y, 0), (x + j(r, .015), y, r.uniform(.05, .1))], .011, .009, 5) for x, y in ((0, 0), (.03, .02), (-.02, .025))]) for c in ('#d9a83a', '#c08f2c')]; _stand(P, _grid(r, 6, 9, .03), r, z=.05); inst(proto(lambda: tube(V('#f0cd5a', .12), [(-.12, 0, 0), (0, .01, .01), (.12, 0, 0)], .009, .006, 5)), [((x, y, .1), r.uniform(.6, 1.1), (0, j(r, .2), r.random() * 6)) for x, y in _sem(r, 26)])
CULTURI = dict(grau=grau_c, porumb=porumb_c, morcov=morcov_c, floarea=floarea_c, sfecla=sfecla_c, levantica=levantica_c, dovleac=dovleac_c, cartof=cartof_c, ardei=ardei_c, rosie=rosie_c, capsuna=capsuna_c)

# ---------- pomi și obstacole ----------
def _uscat(k=1.0, seed=1):
    r = random.Random(seed); b = mat('#a58a6c', .9, grain='z', brush=.05); tube(b, [(0, 0, -.02), (.03, .0, .3 * k), (-.02, .02, .62 * k)], .1 * k, .06 * k)
    for i in range(7):
        a = i * .95 + r.random() * .4; R = r.uniform(.3, .44) * k; z = r.uniform(.34, .58) * k; p, q = (R * .5 * math.cos(a), R * .5 * math.sin(a), z + .2 * k), (R * math.cos(a + .2), R * math.sin(a + .2), z + r.uniform(.3, .5) * k); tube(b, [(0, 0, z), p, q], .036 * k, .012 * k, 7); tube(b, [p, (p[0] * 1.2 + .1 * math.sin(a), p[1] * 1.2 - .1 * math.cos(a), p[2] + .2 * k)], .016 * k, .006 * k, 5)
    P = proto(lambda: foaie(V('#c98a3a'), .11, .035, bend=.6, seg=4)); inst(P, [((r.uniform(-.4, .4), r.uniform(-.4, .4), .01), r.uniform(.7, 1.1), (0, 1.4, r.random() * 6)) for _ in range(12)])
def _mar(): lathe(mat('#e3261c', .3, ao=.4, brush=.03, glow=.07), [(0, -.085), (.045, -.08), (.088, -.02), (.09, .03), (.06, .072), (.015, .06), (0, .05)], seg=20); tube(mat('#7a4a22'), [(0, 0, .05), (.01, 0, .115)], .009); foaie(V('#8bc63c'), .08, .024, (0, 0, .07), (0, 1.0, .8), .3, 4)
def _cirese():
    for y in (-.04, .045): ball(mat('#c4122c', .25, ao=.35, brush=.02, glow=.08), .056, (0, y, 0 if y < 0 else -.03)); tube(V('#7fae35'), [(0, y, .04 if y < 0 else .01), (0, y * .4, .1), (0, 0, .15)], .008, .006, 5)
    foaie(V('#8bc63c'), .09, .028, (0, 0, .15), (0, 1.0, .8), .3, 4)
def _zmeura():
    for z, R, n in ((0, .03, 6), (.028, .036, 7), (.056, .03, 6), (-.028, .018, 4)):
        for k in range(n): ball(V('#e2286a' if (k + n) % 3 else '#f2508c', .09), .02, (R * math.cos(k * 6.283 / n), R * math.sin(k * 6.283 / n), z), seg=8)
    [foaie(V('#8bc63c'), .04, .013, (0, 0, .065), (0, 1.3, k * 1.257), .2, 3) for k in range(5)]
def _roade(P, c, R, n, seed, lo=-.35, hi=1.0, k=(1, 1.2), flat=.9):
    """Roadele stau pe fața coroanei dinspre privitor, la distanțe egale între ele."""
    r = random.Random(seed); pts = []
    for _ in range(900):
        a, b = r.uniform(-.75, 2.3), r.uniform(lo, hi); p = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b) * flat))
        if len(pts) < n and all((p - q).length > 1.55 / math.sqrt(n) for q in pts): pts.append(p)
    inst(P, [(Vector(c) + p * R, r.uniform(*k), (j(r, .2), j(r, .2), r.random() * 6)) for p in pts])
def pom(kind, st):
    """0 mic, 1 mare fără fructe, 2 copt, 3 uscat"""
    if kind == 'tufa_zmeura':
        if st == 3: return _uscat(.62, 4)
        k = (.6, 1, 1)[st]; cols = ('#3f7f2a', '#5c9c32', '#7fbb3d', '#a8d755'); tufa(0, 0, .4 * k, 5, cols, None, 900)
        if st == 1: F = proto(lambda: ([foaie(V('#fffaf2', .15), .04, .016, (0, 0, 0), (0, 1.2, q * 1.257), .1, 3) for q in range(5)], ball(V('#ffd34a', .1), .012, (0, 0, .01), seg=7))); _roade(F, (.03, .02, .3), .43, 16, 3, -.2, 1.2, (1, 1.3))
        if st == 2: _roade(proto(_zmeura), (.03, .02, .28), .44, 26, 3, -.25, 1.25, (1.05, 1.3))
        return
    if st == 3: return _uscat(1.05, 2)
    k = (.56, .92, .92)[st]; copac(6 if kind == 'pom_mar' else 9, k, *(() if kind == 'pom_mar' else (('#4a8426', '#63a02f', '#83bd3a', '#a6d64c', '#c6e86c'),)))
    if st == 1: F = proto(lambda: ([foaie(V('#ffd3e0' if kind == 'pom_mar' else '#fffaf5', .15), .055, .024, (0, 0, 0), (0, 1.15, q * 1.257), .1, 3) for q in range(5)], ball(V('#ffd34a', .1), .016, (0, 0, .012), seg=7))); _roade(F, (0, 0, 1.0 * k), .79 * k, 26, 2, -.3, 1.3, (1.1, 1.5))
    if st == 2: _roade(proto(_mar if kind == 'pom_mar' else _cirese), (0, 0, 1.0 * k), .79 * k, 17 if kind == 'pom_mar' else 20, 2, -.45, 1.1, (1.05, 1.25))
def brad(h=1.35, seed=1, cols=('#2f6b34', '#3f8240', '#559b48', '#7cb95a')):
    r = random.Random(seed); tube(mat('#8a5430', .85, grain='z'), [(0, 0, -.02), (.0, .0, h * .4)], .085, .06); core = mat(cols[0], **VEG); P = [proto(lambda c=c: [foaie(mat(c, **dict(VEG, glow=.1)), .17, .016, (0, 0, 0), (0, .0, q * 2.1), .35, 4) for q in range(3)] + [foaie(mat(c, **dict(VEG, glow=.1)), .15, .014, (0, 0, .0), (.5 - q, .3, 1.57), .3, 4) for q in (0, 1)]) for c in cols]; it = []
    for t in range(5):
        z0, R = h * (.17 + .165 * t), .47 * (1 - .185 * t); lathe(core, [(R * .86, 0), (R * .45, h * .13), (.0, h * .3)], (0, 0, z0), seg=14)
        for i in range(int(210 * (1 - .15 * t))): u = r.random() ** .7; a = r.random() * 6.283; q = R * (1.04 - u * .95); it.append((((q * math.cos(a), q * math.sin(a), z0 + h * .27 * u - .03 * (1 - u))), r.uniform(.8, 1.15), (0, 1.75 - .75 * u + j(r, .2), a), t * .16 + u * .5 + .2 * (math.cos(a) + math.sin(a)) * .4 + j(r, .3)))
    it.sort(key=lambda x: x[3]); m = len(cols)
    for k in range(m): inst(P[k], [(p, s, Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(T, 3, 'Y')) for p, s, (_, T, a), _ in it[len(it) * k // m:len(it) * (k + 1) // m]])
def piatra(seed=1, k=1.0):
    r = random.Random(seed); m = mat('#b9b0a2', .85, ao=.7, edge=.8, brush=.05); m2 = mat('#a79c8d', .85, ao=.7, edge=.8, brush=.05); v = mat('#8fb83a', .9, **{}) 
    for n, (x, y, q) in enumerate(((-.05, -.03, .33), (.22, .2, .19), (-.2, .26, .17), (.2, -.24, .15), (.36, .0, .09))):
        o = ball(m if n % 2 == 0 else m2, q * k, (x * k, y * k, q * .5 * k), (1.1, 1, .92), (0, 0, r.random() * 6), seg=20); [setattr(w, 'co', w.co * (1 + .16 * noise.noise(w.co * 3.2 / q * .33 + Vector((seed, n, 0))))) for w in o.data.vertices]
        for i in range(5):   # fețe tăiate, ca la o stâncă adevărată
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, .6))).normalized()
            for w in o.data.vertices: e = w.co.dot(d) - q * k * r.uniform(.70, .73); w.co -= d * max(0, e)
    P = [proto(lambda c=c: [foaie(V(c, .1), .045, .012, (j(r, .015), j(r, .015), 0), (0, .5, i * 1.6), .4, 3) for i in range(4)]) for c in ('#7fae35', '#a3cf48')]; it = []
    for _ in range(170): a, q = r.random() * 6.283, .24 * math.sqrt(r.random()); it.append(((-.05 * k + q * k * math.cos(a), -.03 * k + q * k * math.sin(a), k * (.165 + .30 * math.sqrt(max(0, 1 - (q / .34) ** 2)) - .035)), k * r.uniform(.8, 1.2), (j(r, .5), j(r, .5), 0)))
    inst(P, it); tufa(.36 * k, -.34 * k, .09 * k, 3, n=70); tufa(-.02 * k, .42 * k, .1 * k, 4, n=80)
def balta():
    r = random.Random(3); lathe(mat('#a0683a', .95, ao=.6, brush=.05), [(.5, -.02), (.485, .03), (.45, .04), (.43, .0), (0, -.02)], seg=36, scale=(1.05, .95, 1)); lathe(mat('#58b3b8', .15, brush=.04, ao=.2, glow=.05), [(.45, .02), (0, .022)], seg=36, scale=(1.05, .95, 1))
    for x, y, q in ((.08, .12, .085), (-.12, -.04, .07), (.17, -.1, .06)): cyl(V('#7fbf3d', .08), q, .008, (x, y, .028), bevel=.003, seg=20); ball(V('#a6d957', .08), q * .35, (x, y, .032), (1, 1, .1), seg=10)
    [foaie(V('#ff9ec4', .14), .075, .024, (.08, .12, .034), (0, .35 + .5 * (k % 2), k * .7), .1, 4) for k in range(9)]; ball(V('#ffd34a', .14), .02, (.08, .12, .06), seg=8)
    P = [proto(lambda c=c: [foaie(V(c, .1), .36, .014, (0, 0, 0), (0, .06 + .1 * i, i * 2.1), .35, 5) for i in range(4)]) for c in ('#6fa52f', '#93c841')]; T = proto(lambda: (tube(V('#86b03a'), [(0, 0, 0), (.01, 0, .42)], .008), lathe(mat('#7a4522', .9), [(0, 0), (.024, .01), (.026, .1), (0, .115)], (.01, 0, .34), seg=10))); e = [r.uniform(1.9, 5.9) for _ in range(26)] + [r.uniform(0, 6.283) for _ in range(6)]
    inst(P, [((.45 * math.cos(a) * 1.05, .45 * math.sin(a) * .95, .02), r.uniform(.6, 1.1), (0, 0, r.random() * 6)) for a in e]); inst(T, [((.44 * math.cos(a), .43 * math.sin(a), .02), q, (j(r, .1), j(r, .1), 0)) for a, q in ((2.7, 1.1), (3.4, .95), (3.9, 1.2), (4.6, .9), (5.3, 1.05))])
    for a, q in ((.3, .07), (.9, .05), (1.6, .06), (5.8, .055)): ball(mat('#c2b8a6', .85), q, (.47 * math.cos(a), .45 * math.sin(a), .02), (1.2, 1, .7), (0, 0, a), seg=14)
def tufis_o():
    tufa(0, 0, .38, 9, ('#477f24', '#5f9c2c', '#7db838', '#a2d650'), '#ffffff', 850); tufa(.26, -.2, .2, 11, n=300)
OBST = dict(copac=lambda: copac(3, .95), tufis=tufis_o, piatra=piatra, balta=balta, brad=brad)
