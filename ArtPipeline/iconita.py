"""Iconița aplicației: găina cu basma, de aproape, în fața lanului copt. `python3 iconita.py [latura] [mostre]`; scrie icon.png în ambele aplicații."""
from kit import *; import fapturi as F, lanuri as L, sys
def cer(n):
    """Cer cald de după-amiază, cu raze moi și dealuri verzi."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; t = np.clip(y / .72, 0, 1)[..., None]; a, b, c = (np.array(q, np.float32) for q in ((86, 176, 236), (178, 226, 246), (255, 240, 190)))
    o = np.where(t < .55, a + (b - a) * (t / .55), b + (c - b) * ((t - .55) / .45)); r = np.hypot(x - .2, y - .16); th = np.arctan2(y - .16, x - .2); ray = (np.clip(np.cos(th * 9), 0, 1) ** 3 * np.exp(-r * 1.7) * .32 + np.exp(-(r / .2) ** 2) * .75)[..., None]; o = o + (np.array([255, 250, 214]) - o) * np.clip(ray, 0, 1)
    for k, (h, amp, f, p, col) in enumerate(((.55, .045, 6, .6, (140, 196, 92)), (.62, .05, 5, 2.4, (112, 178, 58)))):
        e = h + amp * np.sin(x * f + p); m = np.clip((y - e) * n / 3, 0, 1)[..., None]; lum = 1.12 - .5 * np.clip((y - e) / .4, 0, 1)[..., None]; o = o * (1 - m) + np.array(col, np.float32) * lum * m
    return Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGB').convert('RGBA')
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1024; sc = setup(int(sys.argv[2]) if len(sys.argv) > 2 else 40); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; clear()
    with Rec() as r: F.gaina(F.Poza(turn=.12, pitch=.02, roll=.06, up=.08, aripi=.55))
    r.group(loc=(0, 0, 0), rot=(0, 0, -.32), scale=1.0)
    with Rec() as g: L.grau(-1.5, -1.1, -.45, 1.1, 5, 420)
    g.group(loc=(0, 0, .02), scale=1.0)
    with Rec() as g: L.grau(.32, -.95, .62, -.36, 7, 300); L.grau(.32, .3, .62, .95, 8, 300)
    g.group(loc=(0, 0, -.42)); plane(20, mat('#9cc437', .95, edge=0, ao=0)).visible_camera = False
    c = sc.camera; c.rotation_euler = (math.pi / 2 - math.radians(9), 0, math.radians(90)); sc.render.resolution_x = sc.render.resolution_y = n; c.data.ortho_scale = 1.02; c.location = c.rotation_euler.to_matrix() @ Vector((0.0, .63, 60))
    o = cer(n); im = shoot(sc, f'/tmp/iconita.{n}.png').resize((n, n), Image.LANCZOS); o.alpha_composite(im); o = o.convert('RGB')
    if n < 1024: o.save(sys.argv[3])
    else: [o.save(f'../Apps/{a}/Assets.xcassets/AppIcon.appiconset/icon.png', optimize=True) for a in ('PhoneHost', 'WatchApp')]
