"""Randează toate sprite-urile în cache/ și le împachetează în atlase.
Utilizare: render.py lucru <k> <n>  (partea k din n)  |  render.py atlas  |  render.sh pornește tot în paralel.
Un sprite deja randat cu același cod nu se mai randează; ștergerea unui fișier din cache/ îl reface."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import animals as A, plants as P, village as V, icons as I
ROOT = os.path.dirname(os.path.abspath(__file__)); CACHE = ROOT + '/cache'; OUT = ROOT + '/../Packages/Ferma/Sources/FermaJoc/Resources/Arta'
SS = 4
J = {}   # nume -> (funcții, pagină, umbră, cameră)
def add(n, f, page, shadow=True, cam='izo', pad=2): J[n] = ([f] if callable(f) else f, page, shadow, cam, pad)
add('sol', P.soil, 'camp', False)
for c in P.G:
    for s in range(4): add(f'{c}_{s}', lambda c=c, s=s: P.row(c, s), 'camp', False)
for t in ('pom_mar', 'tufa_zmeura', 'pom_cires'):
    for s in range(4): add(f'{t}_{s}', lambda t=t, s=s: P.fruit_tree(t, s), 'camp')
for k, f in P.OBST.items(): add('o_' + k, f, 'camp')
add('o_brad', P.fir, 'camp'); add('o_stejar', lambda: P.oak(7), 'camp')
for a, (f, k) in A.ANIMALS.items(): add(a, [lambda f=f, s=s, t=t: f(t / 8, s) for s in A.STATES for t in range(8)], 'animale', False)
for p, f in A.PETS.items(): add(p, [lambda f=f, t=t: f(t / 8) for t in range(8)], 'animale', False)
for p, f in A.PEOPLE.items(): add('om_' + p, f, 'case'); add('fata_' + p, f, 'icoane', False, 'fata')
for k, f in V.BUILD.items(): add('c_' + k, f, 'case')
add('pale', [lambda t=t: V.pale(t / 32) for t in range(8)], 'case', False); add('c_schela', V.schela, 'case')
for k, f in V.HOME.items(): add(k, f, 'case')
for k, f in dict(camion=V.camion, camion_gol=lambda: V.camion(False), panou=V.panou, taraba=V.taraba, cutie_ziar=V.cutie_ziar, barca=V.barca, barca_rupta=lambda: V.barca(True), mina=V.mina, mina_inchisa=lambda: V.mina(True), ponton=V.ponton,
                 ponton_rupt=lambda: V.ponton(True), cufar=V.cufar, gard_x=lambda: V.gard('x'), gard_y=lambda: V.gard('y'), troaca=V.troaca, troaca_goala=lambda: V.troaca('galben', False)).items(): add(k, f, 'case')
for k, f in dict(gara=V.gara, gara_inchisa=lambda: V.gara(True), tren=V.tren, **{'t_' + k: f for k, f in V.TOWN.items()}).items(): add(k, f, 'oras')
for k, f in V.DECOR.items(): add(k, f, 'case')
FRONT = set('ui_stea ui_setari ui_bifa ui_x ui_inima ui_plus ui_nota ui_laba ui_fulger ui_lacat ui_trofeu ui_moneda ui_diamant ui_cupon ui_mana ui_roata ui_clopot ui_secera ui_ciocan pulover ie costum caciula papusa'.split())
for k, f in I.I.items(): add('i_' + k, f, 'icoane', False, 'plat' if k in FRONT else 'icoana')

def camera(sc, kind):
    e, z = {'izo': (ELEV, 135), 'icoana': (ELEV, 135), 'plat': (math.radians(16), 98), 'fata': (math.radians(14), 104)}[kind]
    sc.camera.rotation_euler = (math.pi / 2 - e, 0, math.radians(z))
def aim(sc, x0, y0, w, h, ppu=PPU, ss=SS):
    c = sc.camera; sc.render.resolution_x, sc.render.resolution_y = int(w * ss), int(h * ss); c.data.ortho_scale = max(w, h) / ppu
    c.location = c.rotation_euler.to_matrix() @ Vector(((x0 + w / 2) / ppu, -(y0 + h / 2) / ppu, 60))

def work(k, n):
    os.makedirs(CACHE, exist_ok=True); names = [x for x in J]; sc = None; tmp = f'{CACHE}/.t{k}.png'
    for name in names[k::n]:
        fs, page, shadow, cam, pad = J[name]; meta = f'{CACHE}/{name}.json'
        if os.path.exists(meta): continue
        if sc is None:
            sc = setup(6); sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, (os.cpu_count() or 4) // n)
            sc.cycles.use_adaptive_sampling = False
        clear(); camera(sc, cam); lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
        for f in fs: clear(); f(); a, b = bounds(sc); lo = np.minimum(lo, a); hi = np.maximum(hi, b)
        m = dict(page=page, frames=len(fs))
        if cam in ('icoana', 'plat', 'fata'):
            if cam == 'fata': hi[1] = lo[1] + (hi[1] - lo[1]) * .62
            sz = max(hi - lo) * (1.06 if cam != 'fata' else 1.02); c = (lo + hi) / 2; q = 88; k2 = q / sz
            aim(sc, (c[0] - sz / 2) * k2, (c[1] - sz / 2) * k2, q, q, PPU * k2); down(shoot(sc, tmp), q, q).save(f'{CACHE}/{name}.0.png'); m.update(w=q, h=q, ax=q / 2, ay=q / 2)
        else:
            x0, y0 = np.floor(lo - pad); x1, y1 = np.ceil(hi + pad); w, h = int(x1 - x0), int(y1 - y0)
            for i, f in enumerate(fs):
                if len(fs) > 1 or i: clear(); f()
                aim(sc, x0, y0, w, h); down(shoot(sc, tmp), w, h).save(f'{CACHE}/{name}.{i}.png')
            m.update(w=w, h=h, ax=-x0, ay=-y0)
            if shadow:
                for o in objs(): o.visible_camera = False
                fl = plane(30, '#ffffff'); fl.is_shadow_catcher = True; ex = int(h * .8) + 20; sx, sy, sw, sh = x0 - 20, y0, w + 20 + ex, h + 30; sw += sw % 2; sh += sh % 2
                sc.cycles.samples = 16; aim(sc, sx, sy, sw, sh, ss=2); im = shoot(sc, tmp); sc.cycles.samples = 6
                a = np.asarray(im.getchannel('A').resize((sw // 2, sh // 2), Image.LANCZOS), np.float32) / 255
                a = np.clip((a - .05) * 1.0, 0, .62); o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = (28, 48, 44); o[..., 3] = (a * 255).astype(np.uint8); im = Image.fromarray(o, 'RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 5 else 0).getbbox()
                if bb: im.crop(bb).save(f'{CACHE}/{name}.u.png'); m['u'] = [bb[2] - bb[0], bb[3] - bb[1], -(sx + bb[0] * 2), -(sy + bb[1] * 2)]
        json.dump(m, open(meta, 'w'), default=float); print(name, m, flush=True)

def fx():
    """Particule și semne mici desenate direct."""
    from PIL import ImageDraw, ImageFilter
    def disc(n, f): y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2); return np.clip(f(r), 0, 1)
    def mk(n, a, c): o = np.zeros((n, n, 4), np.uint8); o[..., :3] = c; o[..., 3] = (a * 255).astype(np.uint8); return Image.fromarray(o, 'RGBA')
    out = {'fx_lumina': mk(64, disc(64, lambda r: (1 - r) ** 2), (255, 236, 160)), 'fx_fum': mk(40, disc(40, lambda r: (1 - r) * 1.3) * .85, (250, 246, 238)), 'fx_umbra': mk(64, disc(64, lambda r: (1 - r) * 1.6) * .42, (28, 48, 44)), 'fx_punct': mk(16, disc(16, lambda r: (1 - r) * 4), (255, 255, 255)), 'fx_inel': mk(96, disc(96, lambda r: 1 - np.abs(r - .84) * 9), (255, 255, 255))}
    def shape(n, draw): im = Image.new('RGBA', (n * 8, n * 8)); draw(ImageDraw.Draw(im), n * 8); return im.resize((n, n), Image.LANCZOS)
    def star(d, s): d.polygon([(s / 2 + s * .48 * (1 if k % 2 == 0 else .3) * math.sin(k * math.pi / 4), s / 2 - s * .48 * (1 if k % 2 == 0 else .3) * math.cos(k * math.pi / 4)) for k in range(8)], fill=(255, 246, 190, 255))
    def lf(d, s): d.chord((s * .1, -s * .25, s * .95, s * .72), 40, 150, fill=(122, 178, 58, 255)); d.chord((s * .1, s * .12, s * .95, s * 1.1), 215, 325, fill=(150, 203, 78, 255))
    def bulb(d, s): d.ellipse((s * .06, s * .02, s * .94, s * .84), fill=(255, 250, 236, 255), outline=(150, 98, 54, 255), width=s // 18); d.polygon([(s * .36, s * .8), (s * .64, s * .8), (s * .5, s * .99)], fill=(255, 250, 236, 255))
    def bf(d, s):
        for q in (1, -1): d.ellipse((s / 2 + q * s * .24 - s * .22, s * .1, s / 2 + q * s * .24 + s * .22, s * .56), fill=(255, 255, 255, 255)); d.ellipse((s / 2 + q * s * .18 - s * .15, s * .5, s / 2 + q * s * .18 + s * .15, s * .84), fill=(235, 235, 245, 255))
        d.rounded_rectangle((s * .46, s * .16, s * .54, s * .84), s * .04, fill=(74, 52, 46, 255))
    out |= {'fx_stea': shape(28, star), 'fx_frunza': shape(24, lf), 'fx_balon': shape(68, bulb), 'fx_fluture': shape(22, bf)}
    return out

def atlas():
    items = []   # (pagină, nume, imagine, ax, ay, scară)
    for n in J:
        m = json.load(open(f'{CACHE}/{n}.json'))
        for i in range(m['frames']): items.append((m['page'], n if m['frames'] == 1 else f'{n}.{i}', Image.open(f'{CACHE}/{n}.{i}.png'), m['ax'], m['ay'], 1))
        if 'u' in m: w, h, ax, ay = m['u']; items.append((m['page'], 'u_' + n, Image.open(f'{CACHE}/{n}.u.png'), ax / 2, ay / 2, 2))
    for n, im in fx().items(): items.append(('camp', n, im, im.width / 2, im.height * (1 if n == 'fx_balon' else .5), 1))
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
if __name__ == '__main__': work(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == 'lucru' else atlas()
