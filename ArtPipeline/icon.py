"""Icoana aplicației: găina casei pe o movilă, la răsărit."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *
from animals import hen
sc = setup(160)
ball(mat('iarba', .9, coat=0), 3, (0, 0, -2.86), seg=96)
hen(0, 'idle')
for i, (x, y) in enumerate([(-.5, .55), (-.62, .25), (-.35, .8), (.1, -.62), (-.2, -.6), (.35, .72)]):
    for k in range(3): tube('verde3', [(x + k * .05, y, 0), (x + k * .06, y, .3 + .05 * k)], .012); lathe('paie', [(0, 0), (.035, .03), (.04, .1), (.02, .18), (0, .21)], (x + k * .06, y, .28 + .05 * k), seg=12)
frame(sc, 256, 256, 128, 196, 4); sc.camera.data.ortho_scale = 1.75
c = sc.camera; r = c.rotation_euler.to_matrix(); c.location = r @ Vector((0, 0, 60)) + Vector((0, 0, .28))
im = shoot(sc, '/tmp/icon.png').resize((1024, 1024), Image.LANCZOS)
y = np.linspace(0, 1, 1024)[:, None]; top, bot = np.array([255, 190, 92]), np.array([255, 240, 190])
bg = np.repeat((top + (bot - top) * y)[:, None, :], 1024, 1).astype(np.uint8); bg = Image.fromarray(bg).convert('RGBA')
bg.alpha_composite(im)
for a in ('PhoneHost', 'WatchApp'): bg.convert('RGB').save(f'{__file__.rsplit("/", 2)[0]}/Apps/{a}/Assets.xcassets/AppIcon.appiconset/icon.png')
