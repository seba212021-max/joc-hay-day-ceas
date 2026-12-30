"""Pictează terenul fermei (2048×3072, șase bucăți de 1024) și piața satului (1024×1024), cu copacii de margine deja așezați.
Utilizare: ground.py piese  (randează stâncile, smocurile, florile)  |  ground.py harta"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
def cliff(seed, n=16, w=1.5):
    r = random.Random(seed); m = [mat(c, .85, coat=0, noise=.12) for c in ('#a8a39b', '#958f88', '#b5afa4')]
    for i in range(n): x, y = r.uniform(-w, w) * .7, r.uniform(-w, w); h = max(.1, 1.5 - math.hypot(x, y)); q = r.uniform(.35, .6); V.plants_rock(m[i % 3], x, y, h * .6, q, r)
    for i in range(5): ball(mat('#79b047', .9, coat=0), r.uniform(.15, .28), (r.uniform(-.6, .4), r.uniform(-w, w) * .6, r.uniform(.9, 1.2)), (1.2, 1.2, .4))
def tuft(): r = random.Random(2); [leaf('#86c04a' if k % 2 else '#6fa93c', r.uniform(.1, .18), .016, (r.uniform(-.06, .06), r.uniform(-.07, .07), 0), (r.uniform(-.4, .4), r.uniform(-.4, .4), k), .4) for k in range(9)]
def flower(c): r = random.Random(3); tuft(); [(tube('verde', [(x, y, 0), (x, y, h)], .008), ball(c, .034, (x, y, h), (1, 1, .6)), ball('galben', .014, (x, y, h + .02))) for x, y, h in ((0, 0, .17), (.08, -.06, .13), (-.06, .08, .14))]
def reeds(): r = random.Random(4); [(tube('verde', [(x, y, 0), (x * 1.2, y * 1.2, h)], .013), lathe('#7a4a2c', [(0, 0), (.026, .02), (.026, .12), (0, .14)], (x * 1.2, y * 1.2, h), seg=10)) for x, y, h in [(r.uniform(-.16, .16), r.uniform(-.2, .2), r.uniform(.35, .6)) for _ in range(7)]]; [leaf('verde2', .5, .03, (r.uniform(-.15, .15), r.uniform(-.2, .2), 0), (r.uniform(-.2, .2), 0, k), .3) for k in range(8)]
PIECES = dict(f_stanca0=lambda: cliff(1), f_stanca1=lambda: cliff(5, 11, 1.0), f_smoc=tuft, f_floare0=lambda: flower('#fffdf4'), f_floare1=lambda: flower('#f7a9c0'), f_floare2=lambda: flower('#b79be6'), f_stuf=reeds, f_tufis=P.shrub, f_brad2=lambda: P.fir(1.0, 5, '#4c8f4a', '#63a558'), f_mesteacan=lambda: P.oak(9, ('#a7cf55', '#84b545'), .9))
def pieces():
    J.clear(); [add(k, f, 'x') for k, f in PIECES.items()]; work(0, 1)

rng = np.random.default_rng(7)
def noise(h, w, cell, seed=0, aspect=1.0):
    g = np.random.default_rng(seed).random((int(h / cell / aspect) + 3, int(w / cell) + 3)).astype(np.float32)
    im = Image.fromarray(g, 'F').resize((int(g.shape[1] * cell), int(g.shape[0] * cell * aspect)), Image.BICUBIC); return np.asarray(im)[:h, :w] - .5
def fbm(h, w, cell, seed, n=4, aspect=1.0): return sum(noise(h, w, max(2, cell / 2 ** k), seed + k, aspect) / 1.7 ** k for k in range(n))
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def mix(im, c, a): a = a[..., None]; im[:] = im * (1 - a) + (c if isinstance(c, np.ndarray) and c.ndim == 3 else C(c)) * a
def grass(H, W, seed=0):
    im = np.empty((H, W, 3), np.float32); im[:] = C('#8ccb49'); n = fbm(H, W, 420, seed + 1); mix(im, '#a6da58', ss(-.1, .55, n)); mix(im, '#74b83e', ss(.05, .6, -n))
    b = noise(H, W, 5, seed + 9, 1.8) + noise(H, W, 9, seed + 10, 1.6) * .8; im *= (1 + .055 * b)[..., None]; im *= (1 + .05 * fbm(H, W, 60, seed + 20, 2))[..., None]; return im
def dirt(im, d, half, seed, c='#e0b678', edge='#c08e54'):
    """Drum de pământ: `d` este distanța până la mijloc, în celule."""
    H, W = d.shape; k = d + .13 * fbm(H, W, 46, seed, 3); mix(im, '#6ea03a', ss(half + .22, half + .02, k) * .55); mix(im, edge, ss(half + .06, half - .04, k)); mix(im, c, ss(half - .05, half - .22, k))
    m = ss(half, half - .15, k); im *= (1 + .09 * m * noise(H, W, 7, seed + 3) + .1 * m * fbm(H, W, 50, seed + 5, 2))[..., None]
def water(im, depth, seed):
    """`depth` crește spre larg, zero la mal, în celule."""
    H, W = depth.shape; k = depth + .16 * fbm(H, W, 60, seed, 3); mix(im, '#e9cf95', ss(-.5, -.25, k)); mix(im, '#cfae70', ss(-.16, -.02, k)); mix(im, '#7fd6dc', ss(-.04, .06, k)); mix(im, '#46b4d3', ss(.15, .8, k)); mix(im, '#2f93bf', ss(.8, 2.0, k))
    m = ss(.02, .2, k); r = noise(H, W, 46, seed + 5, .28) + noise(H, W, 26, seed + 6, .26) * .7; mix(im, '#c6f1f2', ss(.38, .52, r) * m * .55); mix(im, '#ffffff', np.exp(-((k - .07) / .035) ** 2) * .8)
class Stage:
    def __init__(s, im): s.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA'); s.q = []
    def put(s, n, x, y, k=1.0, flip=False): s.q.append((y, x, n, k, flip))
    def draw(s):
        sh = Image.new('RGBA', s.im.size); meta = {}
        for y, x, n, k, fl in s.q:
            m = meta.setdefault(n, json.load(open(f'{CACHE}/{n}.json')))
            if 'u' in m:
                w, h, ax, ay = m['u']; u = Image.open(f'{CACHE}/{n}.u.png'); u = u.resize((max(1, int(w * 1 * k)), max(1, int(h * 1 * k)))); t = Image.new('RGBA', s.im.size); a = sh.crop((bx := int(x - ax * k), by := int(y - ay * k), bx + u.width, by + u.height)); al = np.maximum(np.asarray(a.getchannel('A')), np.asarray(u.getchannel('A'))); u.putalpha(Image.fromarray(al)); sh.paste(u, (bx, by))
        s.im.alpha_composite(sh); cache = {}
        for y, x, n, k, fl in sorted(s.q):
            key = (n, round(k, 2), fl); m = meta[n]
            if key not in cache: i = Image.open(f'{CACHE}/{n}.0.png'); i = i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS); cache[key] = i.transpose(Image.FLIP_LEFT_RIGHT) if fl else i
            i = cache[key]; ax = (m['w'] - m['ax'] if fl else m['ax']) * k; bx, by = int(x - ax), int(y - m['ay'] * k); L, T = max(0, -bx), max(0, -by)
            if L < i.width and T < i.height and bx < s.im.width and by < s.im.height: s.im.alpha_composite(i, (bx + L, by + T), (L, T))
        return s.im.convert('RGB')
def scatter(r, H, W, step, ok, fn):
    y = 0.0
    while y < H + 60:
        x = r.uniform(-step, 0)
        while x < W + 40:
            px, py = x + r.uniform(-.3, .3) * step, y + r.uniform(-.3, .3) * step * .6
            if ok(px, py): fn(px, py)
            x += step
        y += step * .6
def farm():
    H, W = 3072, 2048; X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); gx = ((X - 1024) / 64 + Y / 41) / 2; gy = (Y / 41 - (X - 1024) / 64) / 2; gx, gy = gx.astype(np.float32), gy.astype(np.float32)
    zones = json.load(open(ROOT + '/../Packages/Ferma/Sources/FarmCore/Resources/teren.json'))['zones']; im = grass(H, W)
    inside = np.zeros((H, W), bool)
    for z in zones: inside |= (gx >= z['x']) & (gx < z['x'] + z['w']) & (gy >= z['y']) & (gy < z['y'] + z['h'])
    im *= np.where(inside, 1 + .016 * (((gx.astype(int) + gy.astype(int)) % 2) * 2 - 1), 1)[..., None]
    from PIL import ImageFilter
    soft = np.asarray(Image.fromarray((inside | (gx > 24.8) & (gx < 34)).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255; mix(im, '#4f8f3c', (1 - soft) * .62)
    bend = .35 * np.sin(gy * .33) ; dirt(im, np.abs(gx - 27 - bend * .3), .95, 40)
    for t in (-.42, .42): mix(im, '#b98a50', np.exp(-((gx - 27 - bend * .3 - t) / .07) ** 2) * .3)
    dirt(im, np.maximum(np.abs(gy - 20.6), np.abs(gx - 25.6) - .9), .42, 50)                     # poarta spre drum
    dirt(im, np.maximum(np.abs(gy - 20.3), np.abs(gx - 28.4) - 1.0), .38, 55)                    # drumul spre ponton
    water(im, np.minimum(gx - 29.6 - bend, 36.2 + bend - gx), 60); water(im, 2.15 - np.hypot(gx - 7.4, (gy - 17.6) * .95), 70)
    dirt(im, np.hypot(gx - 12.6, gy - 3.4) * .7, .95, 80, '#d9c09a', '#a8916c')
    S = Stage(im); r = random.Random(11)
    def at(px, py): return ((px - 1024) / 64 + py / 41) / 2, (py / 41 - (px - 1024) / 64) / 2
    def near(px, py, m=.35):
        a, b = at(px, py)
        return any(z['x'] - m < a < z['x'] + z['w'] + m and z['y'] - m < b < z['y'] + z['h'] + m for z in zones)
    def forest(px, py):
        a, b = at(px, py); return not near(px, py, .55) and not (24.6 < a < 36.9) and math.hypot(a - 7.4, b - 17.6) > 2.9 and not (math.hypot(a - 12.8, b - 3.6) < 2.2)
    def tree(px, py):
        n = r.choices(('o_brad', 'f_brad2', 'o_stejar', 'f_mesteacan', 'f_tufis'), (4, 3, 2.4, 1.6, 1))[0]; S.put(n, px, py, r.uniform(.82, 1.2), r.random() < .5)
    scatter(r, H, W, 66, forest, tree)
    for a, b, n, k in ((11.2, 1.4, 'f_stanca0', 1.15), (13.4, 1.0, 'f_stanca0', 1.0), (15.2, 2.2, 'f_stanca1', 1.2), (9.6, 2.6, 'f_stanca1', 1.2), (12.4, .2, 'f_stanca0', 1.3)): S.put(n, (a - b) * 64 + 1024, (a + b) * 41, k)
    def lawn(px, py): a, b = at(px, py); return near(px, py, -.1) or 24.8 < a < 25.9 or 28.3 < a < 29.0
    def tiny(px, py):
        if r.random() < .34: S.put(r.choices(('f_smoc', 'f_floare0', 'f_floare1', 'f_floare2'), (6, 1.3, .8, .6))[0], px, py, r.uniform(.8, 1.15), r.random() < .5)
    scatter(r, H, W, 74, lawn, tiny)
    for k in range(70):
        b = r.uniform(-4, 48); a = (29.35 if k % 2 else 36.6) + .35 * math.sin(b * .33) * (1 if k % 2 else -1)
        if not 18.6 < b < 22.4: S.put('f_stuf' if k % 3 else 'o_piatra', (a - b) * 64 + 1024, (a + b) * 41, r.uniform(.55, .9))
    for k in range(13): q = k * .4833 + r.uniform(-.1, .1); a, b = 7.4 + 2.35 * math.cos(q), 17.6 + 2.45 * math.sin(q); S.put('f_stuf' if k % 3 else 'o_piatra', (a - b) * 64 + 1024, (a + b) * 41, r.uniform(.6, .9))
    im = S.draw(); [im.crop((i * 1024, j * 1024, i * 1024 + 1024, j * 1024 + 1024)).save(f'{OUT}/teren_{i}_{j}.jpg', quality=88, subsampling=0) for i in range(2) for j in range(3)]; im.save('/tmp/teren.png')
def town():
    H = W = 1024; X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); gx = (((X - 512) / 64 + Y / 41) / 2).astype(np.float32); gy = ((Y / 41 - (X - 512) / 64) / 2).astype(np.float32); im = grass(H, W, 100); c = (6.6, 6.2)
    for a, b in ((3.6, 5.0), (9.6, 4.4), (4.6, 9.4), (9.8, 8.2), (8.0, 11.4), (13.5, 7.0)):
        t = np.clip(((gx - c[0]) * (a - c[0]) + (gy - c[1]) * (b - c[1])) / ((a - c[0]) ** 2 + (b - c[1]) ** 2), 0, 1); dirt(im, np.hypot(gx - c[0] - t * (a - c[0]), gy - c[1] - t * (b - c[1])), .42, 140)
    R = np.hypot(gx - c[0], gy - c[1]); m = ss(1.75, 1.6, R); mix(im, '#d8cdbb', m); q = np.arctan2(gy - c[1], gx - c[0]); rg = R * 3.4; cell = np.floor(rg); k = np.maximum(np.abs((rg % 1) - .5), np.abs(((q * np.maximum(1, np.round(cell * 6.283)) / 6.283 + cell * .5) % 1) - .5)); mix(im, '#b3a58f', ss(.38, .47, k) * m * .8)
    d = np.abs(gx - 1.6); mix(im, '#b9ad9c', ss(.75, .6, d + .08 * fbm(H, W, 20, 150, 2))); mix(im, '#8a5a38', ss(.52, .48, d) * ((gy * 2.2 % 1) < .42)); [mix(im, '#6d7680', ss(.05, .03, np.abs(gx - 1.6 - s))) for s in (-.27, .27)]
    S = Stage(im); r = random.Random(5); spots = ((3.6, 5.0), (9.6, 4.4), (4.6, 9.4), (9.8, 8.2), (8.0, 11.4), c)
    def at(px, py): return ((px - 512) / 64 + py / 41) / 2, (py / 41 - (px - 512) / 64) / 2
    def ok(px, py): a, b = at(px, py); return abs(a - 1.6) > 1.1 and all(math.hypot(a - x, b - y) > 2.5 for x, y in spots) and not (a > 9 and 6.2 < b < 7.9) and (a < 1 or a > 12.4 or b < 1.2 or b > 12.6 or a + b > 22 or px < 110 or px > 914)
    scatter(r, H, W, 66, ok, lambda x, y: S.put(r.choice(('o_brad', 'o_stejar', 'f_mesteacan', 'f_tufis')), x, y, r.uniform(.85, 1.15), r.random() < .5))
    scatter(r, H, W, 80, lambda x, y: math.hypot(at(x, y)[0] - c[0], at(x, y)[1] - c[1]) > 2.0 and abs(at(x, y)[0] - 1.6) > .9, lambda x, y: r.random() < .3 and S.put(r.choice(('f_smoc', 'f_floare0', 'f_floare1')), x, y))
    S.draw().save(f'{OUT}/oras.jpg', quality=88, subsampling=0)
if __name__ == '__main__': pieces() if sys.argv[1] == 'piese' else (town(), farm())
