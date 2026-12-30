"""Scena de probă a stilului: 416×496 px, la zoom de lucru. Utilizare: proba.py <fișier.png> [supraeșantionare] [mostre] [decupaj x0,y0,x1,y1 în 0..1]"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *
import teren, lanuri as L, fapturi as F, gospodarie as G
ZOOM, W, H = .62, 416, 496; CX, CY = -22, -52      # centrul privirii, în pixeli la zoom maxim
def put(f, x, y, rot=0, k=1.0):
    with Rec() as q: f()
    return q.group(loc=(x, y, 0), rot=(0, 0, rot), scale=k)
def see(x, y, m=.5): sx, sy = ((y - x) * 64 - CX) * ZOOM, ((x + y) * 41 - CY) * ZOOM; return abs(sx) < W / 2 + 30 * m and -H / 2 - 20 < sy < H / 2 + 40
FX, FY = -.55, -.75      # colțul parcelelor
def scene():
    T = teren.Teren(9, 4); X, Y = T.X, T.Y; ell = lambda x, y, a, b: (np.hypot((X - x) / a, (Y - y) / b) - 1) * min(a, b)
    rx = 4.35 + .18 * np.sin(Y * .9); T.dirt(np.abs(X - rx) - .78, along='y', seed=5); [T.ruts(X - rx - s * .43, .1, 12 + s) for s in (1, -1)]
    T.dirt(ell(-.75, -3.35, 1.95, 1.6), '#c38255', '#a86740', '#d0986e', 21, .22); T.dirt(ell(-3.1, .1, 1.5, 1.45), '#c37b50', '#a45e39', '#d09268', 31, .22)
    t = np.clip((X - .6) / 3.2, 0, 1); T.dirt(np.where((X > .6) & (X < 4), np.abs(Y + 2.55 + .5 * np.sin(X * 1.1)) - .3, 9), '#c38255', '#a86740', '#d0986e', 41, .16)
    T.dirt(np.maximum(np.abs(X - FX - 1.5), np.abs(Y - FY - 1.5)) - 1.6, '#a35f33', '#8a4c26', '#b8713a', 51, .1)
    T.build(); T.grass(see, 105); T.sprinkle(see, flowers=30)
    L.brazde(FX, FY, FX + 3, FY + 3); L.porumb(FX, FY, FX + 1, FY + 3, 2); L.grau(FX + 1, FY, FX + 2, FY + 3, 3); L.morcov(FX + 2, FY, FX + 3, FY + 3, 4)
    put(G.casa, -.95, -3.55); put(G.cuptor, -3.15, -.05, 0, .95); put(G.camion, 4.4, 2.75, math.pi / 2 - .03); put(lambda: L.copac(1, 1.1), -1.45, 2.75); put(lambda: L.copac(4, 1.15), -5.6, -2.3); put(F.vaca, 1.6, 3.9, -.35, 1.18); put(F.gaina, 3.05, -.4, -.1, 1.25)
    for x, y, r, s, f in ((-.75, 3.45, .26, 11, '#ffffff'), (3.15, 4.9, .3, 12, '#ff8fae'), (-2.75, 1.75, .24, 13, None), (3.0, -1.35, .24, 14, '#ffd23a'), (5.3, 3.3, .3, 15, None), (-3.6, -2.35, .3, 16, '#ff8fae'), (-4.7, -1.2, .26, 17, None), (-4.1, 1.9, .34, 18, '#ffffff'), (.15, 3.2, .2, 19, '#ffd23a'), (5.6, .2, .3, 20, '#ff8fae'), (-3.9, -3.7, .3, 21, '#ffd23a'), (-2.5, -1.15, .2, 22, None), (1.75, -1.75, .22, 23, '#ffffff'), (6.0, -1.2, .28, 24, None)): L.tufa(x, y, r, s, flori=f)
    G.gardut(-2.35, 2.55, 1.6, -.02); G.gardut(-.55, 4.15, 1.5, 1.52); G.butoi(-2.2, -1.75, 0, .17, .38, '#5fb8dc', 4); G.sac(-2.0, -1.42, 0, .15, a=.5); G.ladita(3.05, 1.0, 0, .42, G.mormane('#f58220', .085), .2, 3); G.ladita(3.0, 1.55, .0, .38, G.mormane('#ffd447', .08), -.15, 4)
    teren.slabs([(-4.6, .1 + .5 * k, r) for k, r in enumerate((.13, .1))] + [(3.35, 3.2, .17), (3.2, 3.5, .1), (-3.3, -4.6, .2), (-3.05, -4.35, .12)], 3)
def main(out, ss=2, spp=24, crop=None):
    t = time.time(); sc = setup(spp); sc.render.threads_mode = 'AUTO'; scene(); c = sc.camera; sc.render.resolution_x, sc.render.resolution_y = int(W * ss), int(H * ss); c.data.ortho_scale = H / PPU / ZOOM; c.location = c.rotation_euler.to_matrix() @ Vector((CX / PPU, -CY / PPU, 60)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_prefilter = 'ACCURATE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if crop: r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_y, r.border_max_x, r.border_min_y = crop[0], 1 - crop[1], crop[2], 1 - crop[3]
    print('scena', round(time.time() - t, 1), 's,', len(bpy.data.objects), 'obiecte'); im = shoot(sc, out + '.t.png'); os.remove(out + '.t.png'); print('randare', round(time.time() - t, 1), 's'); im.convert('RGB').save(out.replace('.png', '.brut.png')); return im
if __name__ == '__main__':
    a = sys.argv[1:]; ss = float(a[1]) if len(a) > 1 else 2; crop = [float(v) for v in a[3].split(',')] if len(a) > 3 else None; im = main(a[0], ss, int(a[2]) if len(a) > 2 else 24, crop)
    im = paintover(im, 2 if ss < 3 else 3, .6); w, h = (W, H) if not crop else (int(im.width / ss), int(im.height / ss)); (down(im, w, h) if not crop else im).convert('RGB').save(a[0])
