"""Culturile ca lanuri: fiecare celulă este o masă deasă, care trece puțin peste margini și se leagă de vecina ei."""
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
    r = random.Random(seed); n = int(round((x1 - x0) / step)); hi, lo = C3('#c98247'), C3('#7c4322')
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
