"""Terenul fermei (2048×3072, șase bucăți de 1024) și piața satului (1024×1024): iarbă fir cu fir, drum, râu, lac, pădure.
harta.py sol <0-5|oras>  randează solul unei bucăți în cache/   |  harta.py lipeste  adaugă copacii și scrie JPG-urile
Harta: px = (gx - gy)·64 + 1024, py = (gx + gy)·41; în Blender +x este gy și +y este gx."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
import teren
from teren import smooth, C3, fbm, cloud
def zone(): return json.load(open(ROOT + '/../Packages/Ferma/Sources/FarmCore/Resources/teren.json'))['zones']
class Harta(teren.Teren):
    """Teren cu centrul în (c, c): GX, GY sunt coordonatele jocului pentru fiecare punct."""
    def __init__(s, half, seed, c): super().__init__(half, seed); s.c = c; s.GX, s.GY = s.Y + c, s.X + c
    def apa(s, k, seed, curge=False):
        """Apă pictată: mal de nisip, spumă la margine, tot mai adâncă spre mijloc. `k` crește spre larg."""
        s.pure = s.im.copy() if s.pure is None else s.pure; k = k + s.rag(seed, .14); s.blend('#7f9a2c', smooth(-.62, -.42, k) * .5); s.blend('#c08a55', smooth(-.46, -.36, k)); s.blend('#dcb27a', smooth(-.36, -.16, k)); s.blend('#a87a4a', smooth(-.12, -.02, k))
        s.blend('#9be0d8', smooth(-.03, .04, k)); s.blend('#5cc3cf', smooth(.1, .55, k)); s.blend('#3da6c2', smooth(.5, 1.3, k)); s.blend('#2f8fb4', smooth(1.3, 2.4, k)); m = smooth(.06, .22, k); a = (3.2, .55) if curge else (.6, 2.6)
        w = cloud(s.n, .3 * RESS, seed + 5, *a) + cloud(s.n, .16 * RESS, seed + 6, *a) * .7; s.blend('#a9e8e4', smooth(.3, .42, w) * m * .6); s.blend('#2f8fb4', smooth(.28, .5, -w) * m * .35); s.blend('#f4fffa', np.exp(-((k - .05 - .05 * np.sin(12 * w)) / .035) ** 2) * .85); s.mask = np.maximum(s.mask, smooth(-.5, -.42, k))
    def covor(s, see, dens=105, seed=5):
        """Iarba: aceleași fire oricare ar fi bucata randată, ca marginile bucăților să se lege."""
        g = np.random.default_rng(seed); r = random.Random(seed); j = lambda a: r.uniform(-a, a); P = []
        for k in (.97, .99, 1.01, 1.03): m = s.blade(k, .05); P.append(proto(lambda: [leaf(m, r.uniform(.05, .1), .015, (j(.06), j(.06), -.004), (j(.55), j(.55), r.random() * 6.3), .5, 3) for _ in range(9)]))
        H = s.half - .2; n = int(dens * 4 * H * H); x, y = g.uniform(-H, H, n), g.uniform(-H, H, n); u, sc, ro = g.random(n), g.uniform(.7, 1.15, n), g.random(n) * 6.3; ex = g.uniform(-.06, .06, (n, 2, 2)); es = g.uniform(1.1, 1.7, (n, 2)); er = g.random((n, 2)) * 6.3
        at = lambda a, b: s.mask[np.clip(((b + s.half) * RESS).astype(int), 0, s.n - 1), np.clip(((a + s.half) * RESS).astype(int), 0, s.n - 1)]
        ok = see(x, y); x, y, u, sc, ro, ex, es, er = (v[ok] for v in (x, y, u, sc, ro, ex, es, er)); a = at(x, y); near = np.maximum.reduce([at(x + .12, y), at(x - .12, y), at(x, y + .12), at(x, y - .12)]); edge = ((a > .02) & (a < .75)) | ((a <= .02) & (near > .3)); keep = (a <= .6) | (u < .015); it = []
        for i in np.nonzero(keep)[0]:
            it.append(((x[i], y[i], 0), sc[i] * (1.5 if edge[i] else 1), (0, 0, ro[i])))
            if edge[i]: it += [((x[i] + ex[i, q, 0], y[i] + ex[i, q, 1], 0), es[i, q], (0, 0, er[i, q])) for q in (0, 1)]
        inst(P, it, False)
RESS = teren.RES
def ferma():
    T = Harta(27, 7, 18.75); gx, gy = T.GX, T.GY; Z = zone(); dz = np.full(gx.shape, 99., np.float32)
    for z in Z: a = np.maximum(np.maximum(z['x'] - gx, gx - z['x'] - z['w']), np.maximum(z['y'] - gy, gy - z['y'] - z['h'])); dz = np.minimum(dz, a)
    T.blend('#6f9c2c', smooth(.3, 2.2, dz + .5 * fbm(T.n, 2 * RESS, 77)) * .75); bend = .35 * np.sin(gy * .33); rx = 27 + bend * .3
    T.dirt(np.maximum(np.abs(gy - 20.6), np.abs(gx - 25.4) - 1.1) - .5, '#c38255', '#a86740', '#d0986e', 50, .2); T.dirt(np.maximum(np.abs(gy - 20.3), np.abs(gx - 28.4) - 1.1) - .42, '#c38255', '#a86740', '#d0986e', 55, .18)
    T.dirt(np.abs(gx - rx) - .86, along='x', seed=40); [T.ruts(gx - rx - q * .43, .1, 41 + q) for q in (1, -1)]
    T.dirt(np.hypot(gx - 12.6, gy - 3.6) - 1.7, '#b98a63', '#94664a', '#cfa682', 80, .4); T.apa(np.minimum(gx - 29.7 - bend, 36.2 + bend - gx), 60, True); T.apa(2.15 - np.hypot(gx - 7.4, (gy - 17.6) * .95), 70); return T
def oras():
    T = Harta(13.5, 21, 8.5); gx, gy = T.GX, T.GY; c = (6.6, 6.2)
    for i, (a, b) in enumerate(((3.6, 5.0), (9.6, 4.4), (4.6, 9.4), (9.8, 8.2), (8.0, 11.4), (13.5, 7.0))): t = np.clip(((gx - c[0]) * (a - c[0]) + (gy - c[1]) * (b - c[1])) / ((a - c[0]) ** 2 + (b - c[1]) ** 2), 0, 1); T.dirt(np.hypot(gx - c[0] - t * (a - c[0]), gy - c[1] - t * (b - c[1])) - .46, '#c38255', '#a86740', '#d0986e', 140 + i * 9, .16)
    for i, (a, b) in enumerate(((3.6, 5.0), (9.6, 4.4), (4.6, 9.4), (9.8, 8.2), (8.0, 11.4))): T.dirt(np.hypot(gx - a, gy - b) - 1.25, '#c37b50', '#a45e39', '#d09268', 240 + i * 9, .3)
    T.dirt(np.abs(gx - 1.6) - .72, '#b3a08a', '#8d765f', '#c9b8a2', 150, .14); T.dirt(np.hypot(gx - c[0], gy - c[1]) - 1.75, '#b88a62', '#94664a', '#cda47c', 160, .1); return T
def piata():
    """Pietrele pieței și calea ferată, peste sol."""
    r = random.Random(3); c = 8.5; L = []
    for k in range(5):
        R = .22 + .33 * k; n = max(1, round(R * 6.283 / .36)); L += [(6.2 - c + R * math.cos(i * 6.283 / n + k), 6.6 - c + R * math.sin(i * 6.283 / n + k), .165 * r.uniform(.92, 1.08)) for i in range(n)]
    teren.slabs(L, 4); w, f = mat('#8a5a36', .85, grain='x'), mat('#9aa3a8', .4, .5)
    for i in range(62): box(w, (.17, 1.02 + r.uniform(-.05, .05), .07), (-13.3 + i * .43, 1.6 - c, .03), (0, 0, r.uniform(-.05, .05)), .02)
    for q in (-.27, .27): box(f, (27, .055, .06), (0, 1.6 - c + q, .1), bevel=.012)
CH = [(i, j) for j in range(3) for i in range(2)]
def sol(which):
    sc = setup(14); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('FIRE', 4)); town = which == 'oras'; T = oras() if town else ferma(); T.build(); cx = 512 if town else 1024
    i, j = (0, 0) if town else CH[int(which)]; x0, y0 = i * 1024, j * 1024
    def see(x, y): gx, gy = y + T.c, x + T.c; px, py = (gx - gy) * 64 + cx - x0, (gx + gy) * 41 - y0; return (px > -24) & (px < 1048) & (py > -24) & (py < 1056)
    T.covor(see); T.sprinkle(lambda x, y: True, 8, *((90, 260, 60, 90) if town else (420, 900, 260, 420))); town and piata(); o = Vector((-T.c, -T.c, 0)); c = sc.camera; sc.render.resolution_x = sc.render.resolution_y = 2048; c.data.ortho_scale = 1024 / PPU
    c.location = o + c.rotation_euler.to_matrix() @ Vector(((x0 + 512 - cx) / PPU, -(y0 + 512) / PPU, 60)); n = f'{CACHE}/sol_{which}.png'; im = shoot(sc, n + '.t.png'); os.remove(n + '.t.png'); down(paintover(im, 2, .6), 1024, 1024).convert('RGB').save(n); print(n)

# ---------- ce crește pe margini, așezat peste sol ----------
def stanca(seed, n=6, w=1.1):
    r = random.Random(seed)
    for i in range(n):
        with Rec() as q: L.piatra(seed * 7 + i, r.uniform(1.3, 2.1))
        q.group(loc=(r.uniform(-w, w) * .7, r.uniform(-w, w), 0))
def stuf():
    r = random.Random(4); P = [proto(lambda c=c: [L.foaie(L.V(c, .1), .6, .018, (0, 0, 0), (0, .08 + .09 * i, i * 2.1), .35, 5) for i in range(4)]) for c in ('#6fa52f', '#93c841')]; inst(P, [((r.uniform(-.26, .26), r.uniform(-.26, .26), 0), r.uniform(.6, 1.1), (0, 0, r.random() * 6)) for _ in range(22)])
    T = proto(lambda: (tube(L.V('#86b03a'), [(0, 0, 0), (.01, 0, .55)], .01), lathe(mat('#7a4522', .9), [(0, 0), (.03, .01), (.032, .13), (0, .15)], (.01, 0, .48), seg=10))); inst(T, [((r.uniform(-.2, .2), r.uniform(-.2, .2), 0), r.uniform(.8, 1.15), (r.uniform(-.1, .1), r.uniform(-.1, .1), 0)) for _ in range(6)])
def bujori(c): return lambda: L.tufa(0, 0, .3, 21, flori=c)
PIESE = dict(f_stanca0=lambda: stanca(1), f_stanca1=lambda: stanca(5, 4, .7), f_stuf=stuf, f_tufa0=lambda: L.tufa(0, 0, .36, 31, n=700), f_tufa1=bujori('#ffffff'), f_tufa2=bujori('#ff8fae'), f_tufa3=bujori('#ffd23a'), f_brad2=lambda: L.brad(1.05, 5, ('#3a7a35', '#4e9440', '#69ad4a', '#93c95c')), f_brad3=lambda: L.brad(1.6, 8),
             f_mesteacan=lambda: L.copac(9, .9, ('#5f9a2a', '#7eb636', '#9fd046', '#c3e35c', '#dcee7e')), f_copac2=lambda: L.copac(12, 1.0, ('#2f7024', '#43892b', '#5fa535', '#82c043', '#a8d85a')))
for k, f in PIESE.items(): add(k, f, 'x')
class Stage:
    def __init__(s, im): s.im = im.convert('RGBA'); s.q = []
    def put(s, n, x, y, k=1.0, flip=False): s.q.append((y, x, n, k, flip))
    def draw(s):
        W, H = s.im.size; sh = np.zeros((H, W), np.float32); meta = {}; cache = {}
        for y, x, n, k, fl in s.q:
            m = meta.setdefault(n, json.load(open(f'{CACHE}/{n}.json'))); w, h, ax, ay = m['u']; u = np.asarray(Image.open(f'{CACHE}/{n}.u.png').getchannel('A').resize((int(w * 2 * k), int(h * 2 * k)), Image.BICUBIC), np.float32) / 255; bx, by = int(x - ax * k), int(y - ay * k); a, b, c, d = max(0, bx), max(0, by), min(W, bx + u.shape[1]), min(H, by + u.shape[0])
            if c > a and d > b: sh[b:d, a:c] = np.maximum(sh[b:d, a:c], u[b - by:d - by, a - bx:c - bx])
        o = np.zeros((H, W, 4), np.uint8); o[..., :3] = UMBRA; o[..., 3] = sh * 255; s.im.alpha_composite(Image.fromarray(o, 'RGBA'))
        for y, x, n, k, fl in sorted(s.q):
            key = (n, round(k, 2), fl); m = meta[n]
            if key not in cache: i = Image.open(f'{CACHE}/{n}.0.png'); i = i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS); cache[key] = i.transpose(Image.FLIP_LEFT_RIGHT) if fl else i
            i = cache[key]; ax = (m['w'] - m['ax'] if fl else m['ax']) * k; bx, by = int(x - ax), int(y - m['ay'] * k); a, b = max(0, -bx), max(0, -by)
            if a < i.width and b < i.height and bx < W and by < H: s.im.alpha_composite(i, (bx + a, by + b), (a, b))
        return s.im.convert('RGB')
def scatter(r, H, W, step, ok, fn):
    y = -20.0
    while y < H + 90:
        x = r.uniform(-step, 0)
        while x < W + 60:
            px, py = x + r.uniform(-.3, .3) * step, y + r.uniform(-.3, .3) * step * .6
            if ok(px, py): fn(px, py)
            x += step
        y += step * .6
COPACI = (('o_brad', 3), ('f_brad2', 3), ('f_brad3', 2), ('o_stejar', 3), ('f_copac2', 3), ('f_mesteacan', 1.6), ('f_tufa0', 1))
def pom(r): return r.choices([k for k, _ in COPACI], [w for _, w in COPACI])[0]
def ferma2d():
    Z = zone(); im = Image.new('RGB', (2048, 3072)); [im.paste(Image.open(f'{CACHE}/sol_{k}.png'), (i * 1024, j * 1024)) for k, (i, j) in enumerate(CH)]; S = Stage(im); r = random.Random(11)
    def at(px, py): return ((px - 1024) / 64 + py / 41) / 2, (py / 41 - (px - 1024) / 64) / 2
    def dist(px, py): a, b = at(px, py); return min(max(z['x'] - a, a - z['x'] - z['w'], z['y'] - b, b - z['y'] - z['h']) for z in Z)
    def free(px, py): a, b = at(px, py); return not (24.9 < a < 37.0) and math.hypot(a - 7.4, b - 17.6) > 2.95 and math.hypot(a - 12.8, b - 3.8) > 2.3
    scatter(r, 3072, 2048, 74, lambda x, y: free(x, y) and dist(x, y) > .85, lambda x, y: S.put(pom(r), x, y, r.uniform(.85, 1.15), r.random() < .5))
    scatter(r, 3072, 2048, 62, lambda x, y: free(x, y) and .3 < dist(x, y) <= .85, lambda x, y: r.random() < .8 and S.put(r.choice(('f_tufa0', 'f_tufa1', 'f_tufa2', 'f_tufa3', 'f_tufa0', 'o_tufis')), x, y, r.uniform(.75, 1.05), r.random() < .5))
    pt = lambda a, b: ((a - b) * 64 + 1024, (a + b) * 41)
    for a, b, n, k in ((11.2, 1.2, 'f_stanca0', 1.0), (13.4, .8, 'f_stanca0', 1.0), (15.0, 2.2, 'f_stanca1', 1.0), (9.8, 2.8, 'f_stanca1', 1.0), (12.4, .1, 'f_stanca0', 1.15)): S.put(n, *pt(a, b), k)
    for k in range(150):
        b = r.uniform(-6, 50); s = k % 2; a = (29.3 if s else 36.75) + .35 * math.sin(b * .33) * (1 if s else -1) + r.uniform(-.12, .12)
        if not 18.4 < b < 22.4: S.put(r.choice(('f_stuf', 'f_stuf', 'o_piatra', 'f_tufa0', 'f_tufa1')), *pt(a, b), r.uniform(.55, .85), r.random() < .5)
    for k in range(80):
        b = r.uniform(-6, 50); a = r.choice((25.35, 28.75)) + r.uniform(-.15, .15)
        if not 19 < b < 22: S.put(r.choice(('f_tufa0', 'f_tufa1', 'f_tufa2', 'f_tufa3', 'o_piatra')), *pt(a, b), r.uniform(.4, .7), r.random() < .5)
    scatter(r, 3072, 2048, 74, lambda x, y: at(x, y)[0] > 37.4, lambda x, y: S.put(pom(r), x, y, r.uniform(.85, 1.15), r.random() < .5))
    for k in range(17): q = k * .37 + r.uniform(-.1, .1); S.put('f_stuf' if k % 3 else 'o_piatra', *pt(7.4 + 2.45 * math.cos(q), 17.6 + 2.55 * math.sin(q)), r.uniform(.6, .9))
    im = S.draw(); [im.crop((i * 1024, j * 1024, i * 1024 + 1024, j * 1024 + 1024)).save(f'{OUT}/teren_{i}_{j}.jpg', quality=88, subsampling=0) for i, j in CH]; im.resize((1024, 1536), Image.LANCZOS).save(f'{CACHE}/teren.png')
def oras2d():
    S = Stage(Image.open(f'{CACHE}/sol_oras.png')); r = random.Random(5); spots = ((3.6, 5.0), (9.6, 4.4), (4.6, 9.4), (9.8, 8.2), (8.0, 11.4), (6.6, 6.2))
    def at(px, py): return ((px - 512) / 64 + py / 41) / 2, (py / 41 - (px - 512) / 64) / 2
    def ok(px, py): a, b = at(px, py); return abs(a - 1.6) > 1.15 and all(math.hypot(a - x, b - y) > 2.35 for x, y in spots) and not (a > 9 and 6.1 < b < 7.9)
    scatter(r, 1024, 1024, 74, ok, lambda x, y: S.put(pom(r), x, y, r.uniform(.85, 1.1), r.random() < .5))
    for a, b in ((5.2, 3.6), (8.0, 3.2), (3.0, 7.2), (6.3, 10.2), (7.9, 6.9), (11.2, 6.0), (6.4, 8.5), (5.0, 6.9), (8.4, 5.2), (10.0, 10.1)): S.put(r.choice(('f_tufa1', 'f_tufa2', 'f_tufa3')), (a - b) * 64 + 512, (a + b) * 41, r.uniform(.6, .8))
    S.draw().save(f'{OUT}/oras.jpg', quality=88, subsampling=0)
if __name__ == '__main__':
    {'sol': lambda: sol(sys.argv[2]), 'piese': lambda: work(int(sys.argv[2]), int(sys.argv[3]), 'f_'), 'lipeste': lambda: (oras2d(), ferma2d())}[sys.argv[1]]()
