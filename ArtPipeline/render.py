"""Randează toate sprite-urile în cache/ și le împachetează în atlase.
Utilizare: render.py lucru <k> <n>  (partea k din n)  |  render.py atlas  |  render.sh pornește tot în paralel.
Un sprite deja randat cu același cod nu se mai randează; ștergerea unui fișier din cache/ îl reface."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
ROOT = os.path.dirname(os.path.abspath(__file__)); CACHE = ROOT + '/cache'; OUT = ROOT + '/../Packages/Ferma/Sources/FermaJoc/Resources/Arta'
SS = 2.5
UMBRA = (52, 74, 16)   # verde-închis cald, ca iarba de sub obiecte
J = {}   # nume -> (funcții, pagină, umbră, cameră, margine)
def add(n, f, page, shadow=True, cam='izo', pad=2): J[n] = ([f] if callable(f) else f, page, shadow, cam, pad)
import lanuri as L
for v in range(3): add(f'solv{v}', lambda v=v: L.brazde(-.5, -.5, .5, .5, 4 + v), 'camp', False); add(f'miristev{v}', lambda v=v: L.miriste(v), 'camp', False)
for c, f in L.CULTURI.items():
    for s in range(4):
        for v in range(3): add(f'{c}_{s}v{v}', lambda f=f, s=s, v=v: f(s, v), 'camp', s > 0 and v == 0)
for t in ('pom_mar', 'tufa_zmeura', 'pom_cires'):
    for s in range(4): add(f'{t}_{s}', lambda t=t, s=s: L.pom(t, s), 'verde')
for k, f in L.OBST.items(): add('o_' + k, f, 'verde')
add('o_stejar', lambda: L.copac(7, 1.08), 'verde')

import fapturi as F
for a in F.FAPTURI: add(a, [lambda a=a, q=q, i=i: F.cadru(a, q, i) for q in F.STARI for i in range(8)], 'animale', False); add('umbra_' + a, lambda a=a: F.cadru(a, 'repaus', 0), 'animale')
def mare(f, k): 
    with Rec() as r: f()
    r.group(scale=k)
for p, (f, k) in F.PRIETENI.items(): add(p, [lambda f=f, k=k, i=i: mare(lambda: f(i / 8), k) for i in range(8)], 'animale', False); add('umbra_' + p, lambda f=f, k=k: mare(lambda: f(0), k), 'animale')
def portret(f):
    """Omul fără undiță: altfel firul ar micșora chipul."""
    u = F._undita; F._undita = lambda p: None; f(); F._undita = u
for p, f in F.OAMENI.items(): add('om_' + p, lambda f=f: mare(f, 1.08), 'animale'); add('fata_' + p, lambda f=f: portret(f), 'icoane', False, 'fata')
import cladiri as C, sat as T, semne as I
from gospodarie import casa, camion
for k, f in C.CLADIRI.items(): add('c_' + k, f, 'case')
add('pale', [lambda i=i: C.pale(i / 8) for i in range(8)], 'case', False)
for k, f in dict(casa=casa, hambar=C.hambar, siloz=C.siloz, camion=camion).items(): add(k, f, 'case')
for k, f in T.LUCRURI.items(): add(k, f, 'case')
for k, f in T.DECOR.items(): add(k, f, 'decor')
for k, f in T.SAT.items(): add(k, f, 'oras')
for k, f in I.I.items(): add('i_' + k, f, 'icoane', False, 'plat' if k in I.FRONT else 'icoana')

def baza(w, h, m=.12, seed=1, col=('#c38255', '#a86740', '#d0986e'), extra=None):
    """Petic de pământ bătătorit pentru o clădire de w×h celule; `cheie` scoate apoi iarba din jur și lasă firele care trec peste margine."""
    def f():
        import teren; T = teren.Teren(max(w, h) / 2 + .9, seed); a, b = h / 2 + m, w / 2 + m; d = ((np.abs(T.X) / a) ** 5 + (np.abs(T.Y) / b) ** 5) ** .2 - 1; T.dirt(d * min(a, b), *col, seed + 3, .2 if w > 1 else .1); T.build(); T.grass(lambda x, y: abs(x) < a + .5 and abs(y) < b + .5, 105, seed); extra and extra(T)
    return f
def cheie(im):
    a = np.asarray(im, np.float32).copy(); t = np.clip((a[..., 0] - a[..., 1] + 4) / 22, 0, 1); a[..., 3] *= t * t * (3 - 2 * t); a[..., :3] = np.where(t[..., None] < .9, np.clip(a[..., :3] * [1.03, .97, 1], 0, 255), a[..., :3]); return Image.fromarray(a.astype(np.uint8), 'RGBA')
add('baza_camp', baza(1, 1, .1, 5, ('#8f5330', '#754224', '#a06238')), 'camp', False, 'baza')
def paie(w, h):
    def f(T):
        from lanuri import foaie, V
        r = random.Random(3); P = [proto(lambda c=c: tube(V(c, .1), [(-.09, 0, 0), (0, .01, .008), (.09, 0, 0)], .009, .005, 4)) for c in ('#f0cf62', '#dcae40', '#ffe48a')]; S = [[], [], []]
        for _ in range(w * h * 45): S[r.randrange(3)].append(((r.gauss(0, h * .17), r.gauss(0, w * .19), .03 + r.random() * .02), r.uniform(.7, 1.2), (r.uniform(-.1, .1), r.uniform(-.15, .15), r.random() * 6)))
        [inst(p, q) for p, q in zip(P, S)]
    return f
for w in (3, 4): add(f'baza_tarc{w}', baza(w, 3, -.12, 11 + w, extra=paie(w, 3)), 'camp', False, 'baza')
for n in (1, 2, 3): add(f'baza_{n}', baza(n, n, -.02 if n > 1 else -.08, 6 + n), 'camp', False, 'baza')

def camera(sc, kind):
    e, z = {'izo': (ELEV, 135), 'baza': (ELEV, 135), 'icoana': (ELEV, 135), 'plat': (math.radians(16), 98), 'fata': (math.radians(14), 104)}[kind]
    sc.camera.rotation_euler = (math.pi / 2 - e, 0, math.radians(z))
def aim(sc, x0, y0, w, h, ppu=PPU, ss=SS):
    c = sc.camera; sc.render.resolution_x, sc.render.resolution_y = int(w * ss), int(h * ss); c.data.ortho_scale = max(w, h) / ppu
    c.location = c.rotation_euler.to_matrix() @ Vector(((x0 + w / 2) / ppu, -(y0 + h / 2) / ppu, 60))

def iarba():
    """Iarba de sub obiect: nu se vede în sprite, dar taie ce e sub pământ și trimite lumină verde în sus."""
    g = plane(30, mat('#9cc437', .95, edge=0, ao=0)); g.is_holdout = True; return g
def cut(ims):
    """Decupează toate cadrele la aceeași zonă plină; întoarce și colțul."""
    B = [i.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox() or (0, 0, 1, 1) for i in ims]; b = (max(0, min(x[0] for x in B) - 1), max(0, min(x[1] for x in B) - 1), min(ims[0].width, max(x[2] for x in B) + 1), min(ims[0].height, max(x[3] for x in B) + 1)); return [i.crop(b) for i in ims], b
def contur(im, alb=2.6, inchis=1.1):
    """Contur alb gros, apoi unul maro subțire, ca un abțibild pictat."""
    from PIL import ImageFilter; A = np.asarray(im.getchannel('A'), np.float32) / 255; n = 7; P = np.pad(np.clip((A - .3) / .4, 0, 1), n)   # firele abia vizibile nu primesc contur
    def dil(r): out = np.zeros_like(A); [np.maximum(out, P[n + j:n + j + A.shape[0], n + i:n + i + A.shape[1]] * min(1, max(0, r + 1 - math.hypot(i, j))), out) for i in range(-n, n + 1) for j in range(-n, n + 1) if math.hypot(i, j) < r + 1]; return out
    w, k = dil(alb), dil(alb + inchis); c = np.asarray(im, np.float32)[..., :3]; o = np.zeros((*A.shape, 4), np.float32); base = np.array([92, 58, 34]) * (1 - w[..., None]) + np.array([255, 252, 244]) * w[..., None]; o[..., :3] = base * (1 - A[..., None]) + c * A[..., None]; o[..., 3] = np.maximum(k, A) * 255; return Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGBA')
def umbra(sc, name, m, x0, y0, w, h, g, tmp):
    """Umbra căzută, separat, la jumătate de rezoluție; fereastra este destul de mare și pentru copaci sau hornuri."""
    for o in objs(): o.visible_camera = False
    g.visible_camera = True; g.is_holdout = False; g.is_shadow_catcher = True; ex = int(h * .8) + 20; sx, sy, sw, sh = x0 - 20, y0, w + 20 + ex, h + 40 + int(h * .7); sw += sw % 2; sh += sh % 2
    aim(sc, sx, sy, sw, sh, ss=1); im = shoot(sc, tmp); a = np.asarray(im.getchannel('A').resize((int(sw) // 2, int(sh) // 2), Image.BOX), np.float32) / 255
    a = .46 * np.clip((a - .05) / .5, 0, 1) ** .85; o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = UMBRA; o[..., 3] = (a * 255).astype(np.uint8); im = Image.fromarray(o, 'RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 5 else 0).getbbox()
    if bb: im.crop(bb).save(f'{CACHE}/{name}.u.png'); m['u'] = [bb[2] - bb[0], bb[3] - bb[1], -(sx + bb[0] * 2), -(sy + bb[1] * 2)]
def work(k, n, pref=''):
    os.makedirs(CACHE, exist_ok=True); names = [x for x in J if x.startswith(tuple(pref.split(',')))]; sc = None; tmp = f'{CACHE}/.t{os.getpid()}.png'
    for name in names[k::n]:
        fs, page, shadow, cam, pad = J[name]; meta = f'{CACHE}/{name}.json'
        old = json.load(open(meta)) if os.path.exists(meta) else None
        if old and ('u' in old or not shadow): continue
        if sc is None: sc = setup(12); sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, (os.cpu_count() or 4) // n); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        clear(); camera(sc, cam); lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
        for f in fs: clear(); f(); a, b = bounds(sc); lo = np.minimum(lo, a); hi = np.maximum(hi, b)
        if old:   # desenul există, lipsește doar umbra
            x0, y0 = np.floor(lo - pad); x1, y1 = np.ceil(hi + pad); clear(); fs[0](); umbra(sc, name, old, x0, y0, int(x1 - x0), int(y1 - y0), iarba(), tmp); json.dump(old, open(meta, 'w'), default=float); print(name, 'umbra', flush=True); continue
        m = dict(page=page, frames=1 if name.startswith('umbra_') else len(fs))
        if cam in ('icoana', 'plat', 'fata'):
            if cam == 'fata': hi[1] = lo[1] + (hi[1] - lo[1]) * .62
            sz = max(hi - lo) * (1.14 if cam != 'fata' else 1.02); c = (lo + hi) / 2; q = 88; k2 = q / sz
            aim(sc, (c[0] - sz / 2) * k2, (c[1] - sz / 2) * k2, q, q, PPU * k2); contur(down(paintover(shoot(sc, tmp), 3, .5), q, q)).save(f'{CACHE}/{name}.0.png'); m.update(w=q, h=q, ax=q / 2, ay=q / 2)
        else:
            x0, y0 = np.floor(lo - pad); x1, y1 = np.ceil(hi + pad); w, h = int(x1 - x0), int(y1 - y0); ims = []
            for i, f in enumerate(fs):
                if len(fs) > 1 or i: clear(); f()
                g = iarba() if cam == 'izo' else None; aim(sc, x0, y0, w, h); im = down(paintover(shoot(sc, tmp), 3, .6), w, h); ims.append(cheie(im) if cam == 'baza' else im)
            ims, b = cut(ims); [im.save(f'{CACHE}/{name}.{i}.png') for i, im in enumerate(ims)]; m.update(w=ims[0].width, h=ims[0].height, ax=-x0 - b[0], ay=-y0 - b[1])
            if shadow: umbra(sc, name, m, x0, y0, w, h, g, tmp)
        json.dump(m, open(meta, 'w'), default=float); print(name, flush=True)
    if os.path.exists(tmp): os.remove(tmp)

def fx():
    """Particule și semne mici desenate direct."""
    from PIL import ImageDraw, ImageFilter
    def disc(n, f): y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2); return np.clip(f(r), 0, 1)
    def mk(n, a, c): o = np.zeros((n, n, 4), np.uint8); o[..., :3] = c; o[..., 3] = (a * 255).astype(np.uint8); return Image.fromarray(o, 'RGBA')
    out = {'fx_lumina': mk(64, disc(64, lambda r: (1 - r) ** 2), (255, 236, 160)), 'fx_fum': mk(40, disc(40, lambda r: (1 - r) * 1.3) * .85, (250, 246, 238)), 'fx_umbra': mk(64, disc(64, lambda r: (1 - r) * 1.6) * .42, UMBRA), 'fx_punct': mk(16, disc(16, lambda r: (1 - r) * 4), (255, 255, 255)), 'fx_inel': mk(96, disc(96, lambda r: 1 - np.abs(r - .84) * 9), (255, 255, 255))}
    def shape(n, draw): im = Image.new('RGBA', (n * 8, n * 8)); draw(ImageDraw.Draw(im), n * 8); return im.resize((n, n), Image.LANCZOS)
    def star(d, s): d.polygon([(s / 2 + s * .48 * (1 if k % 2 == 0 else .3) * math.sin(k * math.pi / 4), s / 2 - s * .48 * (1 if k % 2 == 0 else .3) * math.cos(k * math.pi / 4)) for k in range(8)], fill=(255, 246, 190, 255))
    def lf(d, s): d.chord((s * .1, -s * .25, s * .95, s * .72), 40, 150, fill=(122, 178, 58, 255)); d.chord((s * .1, s * .12, s * .95, s * 1.1), 215, 325, fill=(150, 203, 78, 255))
    def bulb(d, s): d.ellipse((s * .06, s * .02, s * .94, s * .84), fill=(255, 250, 236, 255), outline=(150, 98, 54, 255), width=s // 18); d.polygon([(s * .36, s * .8), (s * .64, s * .8), (s * .5, s * .99)], fill=(255, 250, 236, 255))
    def bf(d, s):
        for q in (1, -1): d.ellipse((s / 2 + q * s * .24 - s * .22, s * .1, s / 2 + q * s * .24 + s * .22, s * .56), fill=(255, 255, 255, 255)); d.ellipse((s / 2 + q * s * .18 - s * .15, s * .5, s / 2 + q * s * .18 + s * .15, s * .84), fill=(235, 235, 245, 255))
        d.rounded_rectangle((s * .46, s * .16, s * .54, s * .84), s * .04, fill=(74, 52, 46, 255))
    def buton(c, n=96, q=8):
        N = n * 4; y, x = np.mgrid[0:N, 0:N]; u, v = (x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1; r = np.hypot(u, v); rng = np.random.default_rng(3); g = np.asarray(Image.fromarray((rng.random((q, q * 3)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32) / 255 - .5; c = np.array(c, np.float32)
        t = np.clip(v * .5 + .5, 0, 1)[..., None]; col = (c * 1.12 + 14) * (1 - t) + c * .8 * t + g[..., None] * 14; hl = np.clip(1 - np.abs(np.hypot(u, v + .1) - .68) / .07, 0, 1) * np.clip((-v - .22) * 2.2, 0, 1); col = col + (255 - col) * (hl * .62)[..., None]
        ring = np.clip((r - .80) / .02, 0, 1)[..., None]; col = col * (1 - ring) + np.array([255, 250, 232]) * ring; dark = np.clip((r - .90) / .02, 0, 1)[..., None]; col = col * (1 - dark) + np.array([104, 62, 32]) * dark
        o = np.zeros((N, N, 4), np.float32); o[..., :3] = col; o[..., 3] = np.clip((.985 - r) / .012, 0, 1) * 255; return Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGBA').resize((n, n), Image.LANCZOS)
    out |= {'b_galben': buton((255, 196, 52)), 'b_verde': buton((104, 190, 60)), 'b_albastru': buton((70, 160, 226)), 'b_rosu': buton((232, 84, 62)), 'b_crem': buton((250, 226, 176)), 'b_gri': buton((178, 168, 156))}
    def romb(d, s): d.polygon([(s * .5, s * .03), (s * .97, s * .5), (s * .5, s * .97), (s * .03, s * .5)], fill=(255, 255, 255, 235))
    def degetul(d, s): d.polygon([(s * .5, s * .97), (s * .06, s * .46), (s * .3, s * .46), (s * .3, s * .04), (s * .7, s * .04), (s * .7, s * .46), (s * .94, s * .46)], fill=(255, 206, 58, 255), outline=(104, 62, 32, 255), width=s // 16)
    out |= {'fx_celula': shape(128, romb).resize((128, 82), Image.LANCZOS), 'fx_indica': shape(56, degetul)}
    out |= {'fx_stea': shape(28, star), 'fx_frunza': shape(24, lf), 'fx_balon': shape(68, bulb), 'fx_fluture': shape(22, bf)}
    return out

def atlas():
    items = []   # (pagină, nume, imagine, ax, ay, scară)
    # Ce se desenează unul după altul stă pe aceeași pagină: fiecare schimbare de pagină costă o desenare.
    def pag(p, n): return p if p == 'oras' else 'animale' if n.startswith(('gard_', 'troaca')) else 'camp' if p in ('verde', 'decor') else p
    for n in J:
        if not os.path.exists(f'{CACHE}/{n}.json'): print('lipsește', n); continue
        m = json.load(open(f'{CACHE}/{n}.json'))
        for i in range(0 if n.startswith('umbra_') else m['frames']): items.append((pag(m['page'], n), n if m['frames'] == 1 else f'{n}.{i}', Image.open(f'{CACHE}/{n}.{i}.png'), m['ax'], m['ay'], 1))
        if 'u' in m: w, h, ax, ay = m['u']; items.append(('oras' if m['page'] == 'oras' else 'camp', 'u_' + n.removeprefix('umbra_').split('v0')[0], Image.open(f'{CACHE}/{n}.u.png'), ax / 2, ay / 2, 2))
    for n, im in fx().items(): items.append(('icoane' if n[0] == 'b' else 'camp', n, im, im.width / 2, im.height * (1 if n == 'fx_balon' else .5), 1))
    os.makedirs(OUT, exist_ok=True); [os.remove(f'{OUT}/{f}') for f in os.listdir(OUT) if f.startswith(('atlas', 'proba'))]
    J2 = {}; pages = []; G = 4
    for page in sorted({i[0] for i in items}):
        L = sorted([i for i in items if i[0] == page], key=lambda i: (-i[2].height, -i[2].width)); part = 0
        while L:
            free = [(0, 0, 2048, 2048)]; put = []; rest = []
            for it in L:   # dreptunghiuri libere maximale, cea mai mică pierdere pe latura scurtă
                w, h = it[2].width + G, it[2].height + G; best = min(((min(f[2] - w, f[3] - h), f[1], f) for f in free if f[2] >= w and f[3] >= h), default=None)
                if not best: rest.append(it); continue
                x, y = best[2][:2]; put.append((it, x, y)); new = []
                for a, b, c, d in free:
                    if x >= a + c or x + w <= a or y >= b + d or y + h <= b: new.append((a, b, c, d)); continue
                    if x > a: new.append((a, b, x - a, d))
                    if x + w < a + c: new.append((x + w, b, a + c - x - w, d))
                    if y > b: new.append((a, b, c, y - b))
                    if y + h < b + d: new.append((a, y + h, c, b + d - y - h))
                free = [f for f in set(new) if f[2] > 12 and f[3] > 12 and not any(g != f and g[0] <= f[0] and g[1] <= f[1] and g[0] + g[2] >= f[0] + f[2] and g[1] + g[3] >= f[1] + f[3] for g in new)]
            W = max(x + i[2].width for i, x, y in put) + G; H = max(y + i[2].height for i, x, y in put) + G
            W, H = (next(p for p in (256, 512, 1024, 2048) if p >= min(v, 2048)) for v in (W, H)); im = Image.new('RGBA', (W, H)); nm = f'atlas_{page}{part or ""}'
            for (p, n, s, ax, ay, sc), x, y in put: im.paste(s, (x + G // 2, y + G // 2)); J2[n] = [len(pages), x + G // 2, y + G // 2, s.width, s.height, round(float(ax), 2), round(float(ay), 2), sc]
            im.save(f'{OUT}/{nm}.png', optimize=True); pages.append(nm); print(nm, W, H, len(put), os.path.getsize(f'{OUT}/{nm}.png') // 1024, 'KB'); L = rest; part += 1
    json.dump(dict(pages=pages, sprites=J2), open(f'{OUT}/atlas.json', 'w'), separators=(',', ':'))
if __name__ == '__main__': work(int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:]) if sys.argv[1] == 'lucru' else atlas()
