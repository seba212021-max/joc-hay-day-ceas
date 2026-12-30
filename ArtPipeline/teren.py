"""Solul pictat: iarbă, pământ bătătorit și drum, cu margini neregulate și fire de iarbă care trec peste ele."""
from kit import *
RES = 80
C3 = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cloud(n, cell, seed, sx=1.0, sy=1.0):
    """Zgomot moale de n×n pixeli, cu pete de `cell` pixeli, întinse pe o axă."""
    g = np.random.default_rng(seed).random((int(n / cell / sy) + 4, int(n / cell / sx) + 4)).astype(np.float32); im = Image.fromarray(g, 'F').resize((int(g.shape[1] * cell * sx), int(g.shape[0] * cell * sy)), Image.BICUBIC); return np.asarray(im)[:n, :n] - .5
def fbm(n, cell, seed, k=4): return sum(cloud(n, max(2, cell / 2 ** i), seed + i) / 1.6 ** i for i in range(k))
class Teren:
    """Suprafață pătrată de latura 2·half unități, văzută de sus. `dirt` primește distanța cu semn până la margine (negativ = înăuntru)."""
    def __init__(s, half=11, seed=1):
        s.half = half; s.n = n = int(2 * half * RES); a = (np.arange(n, dtype=np.float32) + .5) / RES - half; s.X, s.Y = np.meshgrid(a, a); s.mask = np.zeros((n, n), np.float32); s.seed = seed
        b = fbm(n, 2.6 * RES, seed); im = np.empty((n, n, 3), np.float32); im[:] = C3('#8fb531'); s.im = im; s.blend('#a3c43c', smooth(.0, .5, b)); s.blend('#7ba62c', smooth(.02, .5, -b)); s.blend('#b0c945', smooth(.22, .55, fbm(n, .8 * RES, seed + 9)) * .5)
        im *= (1 + .04 * fbm(n, .16 * RES, seed + 20, 3))[..., None]; s.pure = None
    def blend(s, c, a): s.im[:] = s.im * (1 - a[..., None]) + C3(c) * a[..., None]
    def rag(s, seed, amp=.16): return amp * (fbm(s.n, .55 * RES, seed, 4) * 1.3)
    def dirt(s, d, c='#c08050', c2='#a4623a', c3='#d09868', seed=3, rough=.16, along=None):
        """Pământ: mijloc deschis și călcat, margine mai închisă. `along` ('x' sau 'y') trage dungi pe direcția drumului."""
        s.pure = s.im.copy() if s.pure is None else s.pure; k = d + s.rag(seed, rough); m = smooth(.05, -.05, k); s.blend('#7f9a2c', smooth(.2, .0, k) * .5); s.blend(c2, m); s.blend(c, smooth(-.03, -.24, k)); s.blend(c3, smooth(-.1, -.5, k) * smooth(-.05, .3, fbm(s.n, .5 * RES, seed + 7)) * .8)
        g = fbm(s.n, .2 * RES, seed + 8, 3); s.im *= (1 + .16 * m * g)[..., None]
        if along: t = cloud(s.n, 5, seed + 11, *((9, 1) if along == 'x' else (1, 9))); s.im *= (1 + .1 * m * t)[..., None]
        s.mask = np.maximum(s.mask, m); return k
    def ruts(s, d, w, seed):
        """Urme de roți: șanț închis cu buză deschisă."""
        k = d + s.rag(seed, .06); s.blend('#ad6c40', np.exp(-(k / w) ** 2) * .6); s.blend('#e2b07a', np.exp(-((np.abs(k) - w * 1.5) / (w * .5)) ** 2) * .4)
    def at(s, x, y): i, j = int((y + s.half) * RES), int((x + s.half) * RES); return s.mask[min(s.n - 1, max(0, i)), min(s.n - 1, max(0, j))]
    def build(s):
        def image(name, a): im = bpy.data.images.new(name, s.n, s.n); px = np.ones((s.n, s.n, 4), np.float32); px[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(px.ravel()); im.pack(); return im
        s.img, s.green = image('sol', s.im), image('verde', s.im if s.pure is None else s.pure)   # firele de iarbă rămân verzi și peste pământ
        q = s.nodes('sol', 1); w = q.ao(.3); dk = q.mix(1, s.col, (.92, .93, .84, 1), 'MULTIPLY'); q.put(q.b.inputs['Base Color'], q.mix(q.rng(w, .1, .7, .7, 0), s.col, dk)); plane(s.half, q.m)
    def nodes(s, name, k, img=None):
        q = Nodes(name); v = q.new('VectorMath', operation='MULTIPLY_ADD'); q.put(v.inputs[0], q.geo.outputs['Position']); v.inputs[1].default_value = (.5 / s.half, .5 / s.half, 0); v.inputs[2].default_value = (.5, .5, 0)
        t = q.new('TexImage', image=img or s.img, extension='EXTEND'); q.put(t.inputs[0], v.outputs[0]); s.col = q.mix(1, t.outputs[0], (k, k, k, 1), 'MULTIPLY') if k != 1 else t.outputs[0]; q.b.inputs['Roughness'].default_value = 1; q.b.inputs['Specular IOR Level'].default_value = 0; q.put(q.b.inputs['Base Color'], s.col); return q
    def blade(s, k, glow=0):
        """Material de fir: culoarea și lumina solului de sub el, oricum ar sta firul (translucid, cu normala spre sol), deci iarba nu „furnică”."""
        q = s.nodes(f'fir{k}', k, s.green); c = q.mix(1, s.col, (1.01, 1.02, .9, 1), 'MULTIPLY'); add = q.new('AddShader')
        for i, (t, z) in enumerate((('BsdfDiffuse', 1), ('BsdfTranslucent', -1))): t = q.new(t); n = q.new('CombineXYZ'); n.inputs[2].default_value = z; q.put(t.inputs['Color'], c); q.put(t.inputs['Normal'], n.outputs[0]); q.put(add.inputs[i], t.outputs[0])
        q.put(next(x for x in q.nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0], add.outputs[0]); return q.m
    def grass(s, see, dens=70, seed=5, tall=1.0):
        """Covor de smocuri. `see(x, y)` spune ce se vede; la marginea pământului firele sunt mai dese și mai lungi."""
        r = random.Random(seed); j = lambda a: r.uniform(-a, a); P = []
        for k in (.97, .99, 1.01, 1.03):
            m = s.blade(k, .05); P.append(proto(lambda: [leaf(m, r.uniform(.05, .1), .015, (j(.06), j(.06), -.004), (j(.55), j(.55), r.random() * 6.3), .5, 3) for _ in range(9)]))
        it = []; H = s.half - .2
        for _ in range(int(dens * 4 * H * H)):
            x, y = r.uniform(-H, H), r.uniform(-H, H)
            if not see(x, y): continue
            a = s.at(x, y); edge = .02 < a < .75 or (a <= .02 and max(s.at(x + .12, y), s.at(x - .12, y), s.at(x, y + .12), s.at(x, y - .12)) > .3)
            if a > .6 and r.random() > .04: continue
            it.append(((x, y, 0), r.uniform(.7, 1.15) * tall * (1.5 if edge else 1), (0, 0, r.random() * 6.3)))
            if edge: it += [((x + j(.06), y + j(.06), 0), r.uniform(1.1, 1.7) * tall, (0, 0, r.random() * 6.3)) for _ in range(2)]
        r.shuffle(it); inst(P, it, False)      # fără umbre între fire: covorul rămâne liniștit, cum e în ilustrații
    def sprinkle(s, see, seed=8, flowers=26, pebbles=120, clover=30, tufts=60):
        """Flori, trifoi, pietricele și smocuri mai înalte, rare."""
        r = random.Random(seed); H = s.half - .3; V = dict(VEG, glow=.12)
        def fl(c): return proto(lambda: [(tube(mat('#6f9e2c', **V), [(0, 0, 0), (x, y, h)], .008), [ball(mat(c, **V), .026, (x + .026 * math.cos(a), y + .026 * math.sin(a), h), (1, 1, .55), seg=8) for a in (0, 1.257, 2.513, 3.77, 5.03)], ball(mat('#ffc21f', **V), .018, (x, y, h + .012), seg=8)) for x, y, h in ((0, 0, .13), (.09, -.05, .09), (-.05, .09, .1))])
        def spots(n, ok):
            out = []
            for _ in range(n * 40):
                x, y = r.uniform(-H, H), r.uniform(-H, H)
                if see(x, y) and ok(s.at(x, y)): out.append((x, y))
                if len(out) >= n: break
            return out
        inst([fl('#fffdf0'), fl('#fff3b0'), fl('#f8b3c8')], [((x, y, 0), r.uniform(.9, 1.4), (0, 0, r.random() * 6)) for x, y in spots(flowers, lambda a: a < .01)])
        P = [proto(lambda c=c: ball(mat(c, .9), .05, (0, 0, .01), (1.2, .9, .6), seg=10)) for c in ('#d8c3a0', '#b99b77', '#c9b08c', '#e6d6b8')]; inst(P, [((x, y, 0), r.uniform(.35, 1.1), (j2(r), j2(r), r.random() * 6)) for x, y in spots(pebbles, lambda a: a > .4)])
        m = s.blade(.76); c = proto(lambda: [ball(m, .032, (x + .03 * math.cos(a), y + .03 * math.sin(a), .03), (1, 1, .3), seg=8) for x, y in ((0, 0), (.09, .03), (.02, .1), (-.07, .04)) for a in (0, 2.09, 4.19)]); inst(c, [((x, y, 0), r.uniform(.8, 1.3), (0, 0, r.random() * 6)) for x, y in spots(clover, lambda a: a < .01)])
        g = [s.blade(k, .14) for k in (.76, .9)]; t = proto(lambda: [leaf(g[k % 2], r.uniform(.12, .2), .018, (r.uniform(-.05, .05), r.uniform(-.05, .05), 0), (r.uniform(-.45, .45), r.uniform(-.45, .45), r.random() * 6.3), .6, 5) for k in range(11)]); inst(t, [((x, y, 0), r.uniform(.8, 1.3), (0, 0, r.random() * 6)) for x, y in spots(tufts, lambda a: a < .2)], False)
def j2(r): return r.uniform(-.3, .3)
def slabs(pts, seed=1, c=('#c9bda6', '#b8ab94', '#d6cbb6', '#a89c88')):
    """Pietre plate, rotunjite, îngropate în pământ: [(x, y, rază)]."""
    r = random.Random(seed)
    for x, y, q in pts:
        n = 9; w = [q * r.uniform(.8, 1.12) for _ in range(n)]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((w[k] * math.cos(k * 6.283 / n), w[k] * .82 * math.sin(k * 6.283 / n), 0)) for k in range(n)]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v.co, 'z', .055) for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        import kit; kit._add(bm, 'lespede', mat(r.choice(c), .85, brush=.04), (x, y, -.02), (r.uniform(-.04, .04), r.uniform(-.04, .04), r.random() * 6), bevel=.03, seg=3)
