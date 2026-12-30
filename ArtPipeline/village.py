"""Satul: case văruite cu brâu albastru, șindrilă, cuptoare de lut. Fața dinspre +x și +y se vede în joc."""
from kit import *
import plants
WALL = lambda: mat('#fbf4e6', .7, coat=0, noise=.03)
def base(w, d, c='piatra', h=.07): box(mat(c, .85, coat=0, noise=.1), (w, d, h), bevel=.025)
def gable(w, d, h, z, c1='#cf5a3c', c2='#b9472f', over=.12, wall=None, step=.13):
    """Acoperiș în două ape cu coama pe y, din rânduri de țigle rotunjite."""
    a = math.atan2(h, w / 2); L = math.hypot(h, w / 2) + over; n = max(3, int(L / step))
    if wall is not None: poly(wall, [(-w / 2, 0), (w / 2, 0), (0, h)], d * .94, (0, 0, z), bevel=.004)
    for s in (1, -1):
        for i in range(n):
            t = (i + .5) * L / n; x = s * t * math.cos(a); zz = z + h - t * math.sin(a) + .045; m = max(3, int((d + 2 * over) / .155)); W = (d + 2 * over) / m
            for k in range(m): box(c1 if (i + k) % 3 else c2, (L / n * 1.3, W * .97, .045), (x, -(d + 2 * over) / 2 + (k + .5) * W, zz), (0, s * a - s * .1, 0), .018, 2)
    cyl(c2, .042, d + 2 * over + .04, (0, -(d + 2 * over) / 2 - .02, z + h + .055), (-math.pi / 2, 0, 0), bevel=.012)
def hip(w, d, h, z, c1='#8d6242', c2='#7a5236', over=.14, rows=6):
    """Acoperiș în patru ape, din rânduri dese de șindrilă."""
    rows = int(rows * 2); W, D = w + 2 * over, d + 2 * over
    for i in range(rows):
        k = 1 - i / rows; q = 1 - (i + 1) / rows * .96; e = .035
        bm = bmesh.new(); lo = [bm.verts.new((x * (W * k + e) / 2, y * (D * k + e) / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [bm.verts.new((x * (W * q) / 2, y * (D * q) / 2, h / rows * 1.05)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(lo[::-1]); bm.faces.new(hi); [bm.faces.new((lo[a], lo[(a + 1) % 4], hi[(a + 1) % 4], hi[a])) for a in range(4)]
        import kit; kit._add(bm, 'roof', c1 if i % 2 else c2, (0, 0, z + h * i / rows), bevel=.012, seg=2)
    for x in (1, -1):
        for y in (1, -1): tube(c2, [(x * W / 2, y * D / 2, z + .03), (x * W / 4, y * D / 4, z + h / 2 + .035), (0, 0, z + h + .03)], .035)
    ball('auriu', .05, (0, 0, z + h * 1.03 + .04))
def window(face, u, z, w=.17, h=.2, d=1.0, lit=False, frame='albastru', flowers=True):
    """`face` 'x' sau 'y': pe ce perete stă; u = poziția pe perete; d = distanța peretelui."""
    r = 0 if face == 'x' else math.pi / 2
    with Rec() as q:
        box(frame, (.035, w + .07, h + .07), (0, 0, -.035), bevel=.012); box(mat('#ffd67a', .3, glow=.55) if lit else mat('#7fc0dd', .12), (.045, w, h), (0, 0, 0), bevel=.006); box(frame, (.055, .016, h), bevel=.004); box(frame, (.055, w, .016), (0, 0, h / 2), bevel=.004)
        for s in (1, -1): box(frame, (.03, w * .42, h + .05), (.012, s * (w * .76 + .02), -.025), bevel=.01)
        if flowers:
            box('lemn2', (.08, w + .06, .045), (.05, 0, -.08), bevel=.01)
            for k in range(5): ball(('rosu', 'roz2')[k % 2], .03, (.06, (k - 2) * w * .22, -.015)); ball('verde', .024, (.07, (k - 1.8) * w * .22, -.045))
    g = q.group(loc=(d, u, z) if face == 'x' else (u, d, z)); g.rotation_euler = (0, 0, r); return g
def door(face, u, w=.24, h=.42, d=1.0, c='albastru', z=.05):
    with Rec() as q:
        box('lemn3', (.04, w + .08, h + .05), bevel=.015); box(c, (.055, w, h), bevel=.012)
        for k in (-1, 0, 1): box('albastru2' if c == 'albastru' else 'lemn3', (.06, .012, h * .86), (0, k * w * .28, h * .07), bevel=.003)
        ball('auriu', .02, (.035, w * .33, h * .48))
    g = q.group(loc=(d, u, z) if face == 'x' else (u, d, z)); g.rotation_euler = (0, 0, 0 if face == 'x' else math.pi / 2)
def walls(w, d, h, z=.05, belt='albastru', c=None):
    box(c or WALL(), (w, d, h), (0, 0, z), bevel=.035)
    if belt: box(belt, (w + .02, d + .02, .1), (0, 0, z), bevel=.02)
def chimney(x, y, z, h=.3): box(mat('caramida', .8, coat=0, noise=.1), (.14, .14, h), (x, y, z), bevel=.015); box('piatra', (.19, .19, .045), (x, y, z + h - .01), bevel=.015)
def rhomb(c, face, u, z, d, s=.07):
    o = box(c, (.02, s, s), (d, u, z) if face == 'x' else (u, d, z), (math.pi / 4, 0, 0) if face == 'x' else (0, math.pi / 4, 0), bevel=.004); 
    if face == 'y': o.scale = (1, 1, 1); o.dimensions
def barrel(x, y, z=0, r=.12, h=.26, c='lemn'):
    lathe(c, [(0, 0), (r * .85, 0), (r, h * .5), (r * .85, h), (0, h)], (x, y, z), seg=20)
    for t in (.18, .82): cyl('metal2', r * .97, .022, (x, y, z + h * t - .01), bevel=.004)
def sack(x, y, z=0, r=.1, c='#e2c999', fill=None): lathe(c, [(0, 0), (r, .005), (r * 1.12, r * .8), (r * .9, r * 1.7), (r * .55, r * 1.95), (r * .72, r * 2.2), (0, r * 2.15)], (x, y, z), seg=18); fill and ball(fill, r * .6, (x, y, z + r * 2.1), (1, 1, .5))
def crate(x, y, z=0, s=.24, fruit=None, r=0):
    box('lemn3', (s, s, s * .55), (x, y, z), (0, 0, r), .015)
    for q in (1, -1): box('lemn', (s * 1.04, .02, s * .14), (x, y + q * s * .5, z + s * .3), (0, 0, r), .004); box('lemn', (.02, s * 1.04, s * .14), (x + q * s * .5, y, z + s * .3), (0, 0, r), .004)
    if fruit:
        for a in range(3):
            for b in range(3): ball(fruit, s * .19, (x + (a - 1) * s * .29, y + (b - 1) * s * .29, z + s * .58))
def fire(x, y, z, k=1):
    for i, (c, q) in enumerate((('#ff7a1a', .09), ('#ffb52b', .065), ('#ffe58a', .04))): lathe(mat(c, .5, glow=1.6), [(0, 0), (q * k, q * .7 * k), (q * .7 * k, q * 1.7 * k), (0, q * 3 * k)], (x + .012 * i, y, z), seg=12)
def logs(x, y, z=0, n=3, L=.34):
    for i in range(n):
        for k in range(n - i): cyl('lemn2', .05, L, (x - L / 2, y + (k - (n - i - 1) / 2) * .1, z + .05 + i * .088), (0, math.pi / 2, 0), bevel=.008); cyl('lemn3', .042, L + .008, (x - L / 2 - .004, y + (k - (n - i - 1) / 2) * .1, z + .05 + i * .088), (0, math.pi / 2, 0), bevel=0)
def post(x, y, h, z=0, r=.045, c='lemn'): cyl(c, r, h, (x, y, z), bevel=.012); box(c, (r * 3, r * 3, .05), (x, y, z + h - .05), bevel=.012)
def awning(w, d, z, c1, c2='alb', x=0, y=0, n=6, tilt=.42):
    for k in range(n): box(c1 if k % 2 == 0 else c2, (d, w / n * .99, .035), (x, y - w / 2 + (k + .5) * w / n, z), (0, tilt, 0), .012); ball(c1 if k % 2 == 0 else c2, w / n * .5, (x + d / 2 * math.cos(tilt), y - w / 2 + (k + .5) * w / n, z - d / 2 * math.sin(tilt) + .005), (.35, 1, .7))
def sign(x, y, z, thing): box('lemn', (.05, .34, .28), (x, y, z), bevel=.03); return thing

def casa():
    base(2.5, 2.4); walls(2.0, 2.0, .85, .07); gable(2.1, 2.1, .85, .9, wall=WALL()); chimney(-.45, .5, 1.35, .45)
    # pridvorul cu stâlpi și arcade
    box('lemn3', (.5, 2.0, .1), (1.18, 0, .05), bevel=.02); box('#b9472f', (.62, 2.2, .05), (1.2, 0, .9), (0, .3, 0), .02)
    for y in (-.95, -.32, .32, .95): post(1.36, y, .74, .14)
    for y in (-.64, .64): box('albastru', (.04, .52, .05), (1.36, y, .38), bevel=.01); [box('albastru', (.03, .04, .24), (1.36, y + k * .12, .14), bevel=.008) for k in (-2, -1, 0, 1, 2)]
    door('x', 0, .34, .56, 1.0, z=.12); window('x', -.62, .42); window('x', .62, .42); window('y', -.45, .42, d=1.0); window('y', .45, .42, d=1.0)
    window('y', 0, 1.12, .15, .16, 1.0, flowers=False); [ball('verde', .12, (.6 + .28 * k, 1.18, .1)) for k in range(3)]; [ball('roz2', .045, (.55 + .14 * k, 1.27, .17)) for k in range(6)]; box('lemn3', (.24, .34, .05), (1.6, 0, 0), bevel=.02)
def hambar():
    base(2.6, 2.5); w = mat('#a8623a', .7, coat=.05, noise=.06); box(w, (2.1, 2.1, 1.0), (0, 0, .07), bevel=.03)
    for k in range(-8, 9): box('#93522f', (2.13, .015, .96), (0, k * .122, .09), bevel=0); box('#93522f', (.015, 2.13, .96), (k * .122, 0, .09), bevel=0)
    for x in (-1.04, 1.04):
        for y in (-1.04, 1.04): box('alb', (.13, .13, 1.0), (x, y, .07), bevel=.02)
    # acoperiș frânt
    for s in (1, -1):
        for i in range(4): box('#7c8f9b' if i % 2 else '#6d808d', (.26, 2.42, .055), (s * (1.13 - i * .1), 0, 1.02 + i * .155), (0, s * 1.02, 0), .016)
        for i in range(4): box('#7c8f9b' if i % 2 else '#6d808d', (.27, 2.42, .055), (s * (.68 - i * .2), 0, 1.6 + i * .075), (0, s * .36, 0), .016)
    poly(w, [(-1.02, 0), (1.02, 0), (.7, .55), (0, .8), (-.7, .55)], 2.0, (0, 0, 1.03), bevel=.005); cyl('#5d6f7b', .05, 2.46, (0, -1.23, 1.87), (-math.pi / 2, 0, 0))
    box('alb', (1.02, .05, .82), (0, 1.05, .07), bevel=.015)
    for s in (1, -1): box('#7fae4e', (.45, .07, .76), (s * .235, 1.06, .08), bevel=.012); box('alb', (.05, .085, .85), (s * .235, 1.06, .06), (0, s * .5, 0), .006)
    cyl('alb', .24, .05, (0, 1.0, 1.42), (-math.pi / 2, 0, 0), bevel=.01); cyl('#5b3823', .19, .06, (0, 1.0, 1.42), (-math.pi / 2, 0, 0), bevel=.005); sack(.25, 1.3); sack(-.75, 1.22, 0, .12); barrel(1.28, .75); crate(1.26, .3, 0, .28, 'rosu'); window('x', -.4, .5, d=1.06, flowers=False, frame='alb'); window('x', .4, .5, d=1.06, flowers=False, frame='alb')
def siloz():
    """Pătul rotund de nuiele, cu porumb în el și căciulă de stuf."""
    base(1.75, 1.75, '#c9b48e', .05); [cyl('piatra', .11, .22, (.5 * math.cos(a * 1.047), .5 * math.sin(a * 1.047), .03), bevel=.03) for a in range(6)]
    cyl('lemn3', .7, .08, (0, 0, .24), bevel=.02); cyl('galben', .57, .95, (0, 0, .33), bevel=.02); r = random.Random(1)
    for i in range(90): a = r.random() * 6.28; ball('#ffd23e' if i % 3 else '#eaa92e', .07, (.55 * math.cos(a), .55 * math.sin(a), .38 + r.random() * .85), (.7, .7, 1.2))
    for z in range(7): o = cyl('lemn', .625, .05, (0, 0, .33 + z * .15), bevel=.02); 
    for a in range(16): cyl('lemn2', .03, 1.02, (.635 * math.cos(a * .3927), .635 * math.sin(a * .3927), .3), bevel=.008)
    for i in range(5): lathe('paie' if i % 2 else 'paie2', [(0, .34), (.3, .2), (.86, 0), (.84, -.05), (0, 0)], (0, 0, 1.32 + i * .15), seg=28, scale=(1 - i * .19,) * 2 + (1,))
    ball('rosu', .06, (0, 0, 2.3)); 
    with Rec() as q:
        for s in (1, -1): box('lemn3', (.04, .04, 1.25), (0, s * .12, 0), bevel=.01)
        for k in range(6): box('lemn3', (.03, .24, .03), (0, 0, .12 + k * .19), bevel=.008)
    q.group(loc=(.98, .2, 0), rot=(0, -.27, .2)); sack(.55, .75, 0, .11, fill='galben')
def cuptor():
    base(1.75, 1.75, 'caramida'); cl = mat('#e0a878', .8, coat=0, noise=.05); lathe(cl, [(0, .0), (.62, 0), (.66, .16), (.6, .42), (.42, .66), (.16, .78), (0, .8)], (-.1, -.1, .06), seg=40); cyl(cl, .11, .36, (-.32, -.2, .72), r2=.09)
    cyl('caramida', .14, .05, (-.32, -.2, 1.06)); o = cyl('caramida', .27, .1, (.42, -.1, .3), (0, math.pi / 2, 0), scale=(1, 1, 1)); cyl('#3a201a', .2, .12, (.42, -.1, .3), (0, math.pi / 2, 0), bevel=.005); fire(.52, -.1, .16, 1.1)
    for k in range(5): rhomb(('albastru', 'rosu')[k % 2], 'x', -.42 + k * .16, .62 - abs(k - 2) * .03, .4 - abs(k - 2) * .05, .06)
    box('lemn', (.42, .7, .05), (.55, .62, .3), bevel=.015); [post(.55 + a * .17, .62 + b * .3, .3, .05, .03, 'lemn2') for a in (1, -1) for b in (1, -1)]
    for k in range(3): ball('paine', .1, (.55, .4 + .2 * k, .4), (1, .8, .7)); box('crem', (.12, .015, .02), (.55, .4 + .2 * k, .465), (0, 0, .5), .004)
    tube('lemn3', [(.75, -.72, .05), (.35, -.72, .95)], .022); box('lemn3', (.2, .24, .025), (.3, -.72, .95), (0, .4, 0), .01); logs(-.3, .68, .06, 3, .5); sack(.05, .72, .06, .1, fill='alb')
MILL = (0.0, 0.0, 1.62)
def moara():
    base(1.7, 1.7); lathe(WALL(), [(0, 0), (.62, 0), (.54, .5), (.46, 1.1), (.42, 1.4), (0, 1.4)], (0, 0, .06), seg=28, sub=1); cyl('albastru', .63, .12, (0, 0, .05), bevel=.02)
    for i in range(5): lathe('#8d6242' if i % 2 else '#7a5236', [(0, .2), (.54, 0), (.52, -.05), (0, 0)], (0, 0, 1.46 + i * .11), seg=20, scale=(1 - i * .19,) * 2 + (1,))
    door('x', 0, .24, .42, .575, z=.08); window('x', 0, .82, .13, .16, .5, flowers=False); window('y', 0, .5, .14, .17, .57); cyl('lemn2', .05, .32, (.35, 0, 1.55), (0, math.pi / 2, 0)); sack(.5, .62, 0, .13, fill='galben'); sack(.2, .74, 0, .12, '#d6b581'); sack(.68, .3, 0, .1, fill='verde3')
def pale(t):
    """Palele morii, separat, ca să se poată roti (8 cadre pe sfert de tură)."""
    with Rec() as q:
        cyl('auriu', .075, .09, (0, 0, 0), (0, math.pi / 2, 0))
        for k in range(4):
            with Rec() as b:
                box('lemn2', (.03, .035, .86), (.04, 0, 0), bevel=.008); box('#fff3dc', (.018, .2, .6), (.045, .12, .22), bevel=.008); [box('lemn3', (.026, .23, .02), (.045, .11, .24 + i * .14), bevel=.004) for i in range(5)]; box('rosu', (.022, .2, .05), (.045, .12, .77), bevel=.006)
            b.group(rot=(k * math.pi / 2 + t * math.pi / 2, 0, 0))
    q.group(loc=(.68, 0, 1.55))
def laptarie():
    base(1.8, 1.8); walls(1.35, 1.35, .7); hip(1.4, 1.4, .72, .76, '#5b93c9', '#4a7fb5'); door('x', -.28, .26, .46, .69); window('x', .32, .32, d=.69); window('y', 0, .32, d=.69)
    for x, y, k in ((.88, .42, 1), (.78, .72, 1.12), (.46, .86, .95)): lathe('metal', [(0, 0), (.12, 0), (.125, .22), (.07, .3), (.07, .36), (.095, .37), (.095, .4), (0, .41)], (x, y, .03), seg=20, scale=(k,) * 3)
    for k, c in enumerate(('galben', 'auriu', 'galben')): cyl(c, .17 - .01 * k, .1, (-.05, .86, .05 + k * .1), bevel=.03)
    ball('#fff6e9', .14, (.0, 0, 1.6), (1, 1.2, .95)); [ball('#b8683a', .06, (.07, q * .08, 1.66), (1, 1, .8)) for q in (1, -1)]; ball('roz', .08, (.1, 0, 1.56), (.8, 1.2, .8)); [tube('crem', [(0, q * .1, 1.7), (0, q * .15, 1.8)], .025, .01) for q in (1, -1)]
def zaharie():
    base(1.75, 1.75, 'caramida'); [post(-.72, y, 1.25) for y in (-.7, .7)]; [box('#b87642' if k % 2 else '#9d6237', (.62, .24, .05), (-.55, -.72 + .24 * k, 1.2), (0, .3, 0), .015) for k in range(7)]; chimney(-.62, -.45, .05, 1.5); cyl('caramida', .42, .3, (0, 0, .06)); fire(.42, 0, .07, .9)
    cu = mat('#d98146', .22, .75); lathe(cu, [(0, .0), (.3, .02), (.43, .2), (.42, .36), (.47, .4), (.44, .42), (.38, .37), (0, .35)], (0, 0, .33), seg=32); cyl(mat('#f7e6c2', .2), .38, .02, (0, 0, .69), bevel=0); tube('lemn', [(.1, .1, .66), (.38, .32, 1.05)], .025)
    for k, (x, y) in enumerate(((.78, .5), (.62, .75), (.88, .78))): ball('#f4ead8', .11, (x, y, .1), (1, 1, 1.15)); [leaf('verde', .17, .045, (x, y, .18), (0, .5, a * 1.5), .4) for a in range(4)]
    for k in range(3): lathe('alb', [(0, 0), (.09, 0), (.05, .2), (0, .24)], (-.05 + .22 * k, .84, .06), seg=16)
    crate(-.6, .82, .04, .24, '#c98a4a')
def floricele():
    for x in (-.42, .42):
        for y in (-.5, .5): pass
    for y in (.5, -.5): cyl('auriu', .26, .06, (.0, y - .03, .26), (-math.pi / 2, 0, 0), bevel=.015); cyl('rosu', .2, .07, (0, y - .035, .26), (-math.pi / 2, 0, 0), bevel=.01); cyl('auriu', .05, .1, (0, y - .05, .26), (-math.pi / 2, 0, 0))
    box('rosu', (1.1, .86, .4), (0, 0, .3), bevel=.04); [box('alb', (1.12, .08, .38), (0, (k - 1.5) * .22, .31), bevel=.01) for k in range(4)]; box('auriu', (1.16, .92, .05), (0, 0, .7), bevel=.015)
    g = mat('#cfeaf5', .05, alpha=.28); box(g, (.92, .72, .5), (0, 0, .75), bevel=.02); r = random.Random(2)
    for i in range(90): ball('#fff3c4' if i % 4 else '#ffe08a', .065, ((r.random() - .5) * .8, (r.random() - .5) * .6, .78 + r.random() * .22 * (1.3 - abs(r.random() - .5))))
    [cyl('auriu', .022, .52, (x, y, .74)) for x in (-.48, .48) for y in (-.38, .38)]; awning(1.05, .72, 1.4, 'rosu', x=.3, n=7, tilt=.38); awning(1.05, .72, 1.4, 'rosu', x=-.3, n=7, tilt=-.38); ball('auriu', .07, (0, 0, 1.6)); tube('lemn2', [(.5, -.3, .5), (.95, -.3, .6)], .025); tube('lemn2', [(.5, .3, .5), (.95, .3, .6)], .025)
    for x, y in ((.62, .72), (.82, .52)): lathe('rosu', [(0, 0), (.08, 0), (.11, .2), (0, .2)], (x, y, 0), seg=16); [ball('#fff3c4', .05, (x + .05 * math.cos(a), y + .05 * math.sin(a), .23)) for a in range(6)]
def gratar():
    st = lambda: mat('#a9a199', .85, coat=0, noise=.1); base(1.75, 1.75, '#c9b48e', .04); r = random.Random(4)
    for i in range(14): a = i * .4488; box(st(), (.2, .24, .2), (.5 * math.cos(a), .5 * math.sin(a), .03), (0, 0, a), .05)
    for i in range(7): ball(mat('#ff6a2a', .6, glow=.9) if i % 2 else '#40312e', .1, (.25 * math.cos(i), .25 * math.sin(i), .1))
    fire(0, 0, .1, 1.0); [tube('lemn2', [(0, s * .72, .02), (0, s * .66, .92)], .035) for s in (1, -1)]; tube('metal2', [(0, -.7, .86), (0, .7, .86)], .02); cyl('metal2', .4, .02, (0, 0, .42), bevel=.004)
    for k in range(4): lathe('#b4532f', [(0, 0), (.045, .03), (.05, .12), (.045, .21), (0, .24)], (0, -.36 + .24 * k, .6), seg=12); tube('crem', [(0, -.36 + .24 * k, .84), (0, -.36 + .24 * k, .87)], .008)
    for x, y in ((.12, .1), (-.12, -.12), (.14, -.15)): ball('#c9743c', .085, (x, y, .46), (1.2, .8, .4))
    cyl('lemn', .12, .62, (.42, .82, .12), (0, math.pi / 2, .0)); logs(-.62, .72, .02, 3, .4); lathe('#3f7fc4', [(0, 0), (.09, 0), (.12, .14), (.08, .22), (0, .22)], (.8, -.55, .04)); gable(.0001, .0001, .0001, -9) if False else None
def placintarie():
    base(1.8, 1.8); cyl(WALL(), .68, .72, (0, 0, .05), bevel=.03, seg=40); cyl('#c77dbb', .69, .1, (0, 0, .05), bevel=.02, seg=40)
    # acoperișul este o plăcintă rumenă
    lathe('paine2', [(0, 0), (.72, 0), (.9, .16), (.92, .22), (0, .22)], (0, 0, .76), seg=40); lathe('paine', [(0, .2), (.88, .18), (.82, .3), (.5, .44), (0, .5)], (0, 0, .76), seg=40)
    for k in range(-2, 3): tube('crem', [(k * .27, -.68 + abs(k) * .12, 1.12 - abs(k) * .03), (k * .27, 0, 1.3 - abs(k) * .06), (k * .27, .68 - abs(k) * .12, 1.12 - abs(k) * .03)], .045); tube('crem', [(-.68 + abs(k) * .12, k * .27, 1.13 - abs(k) * .03), (0, k * .27, 1.31 - abs(k) * .06), (.68 - abs(k) * .12, k * .27, 1.13 - abs(k) * .03)], .045)
    for a in range(18): ball('paine', .075, (.88 * math.cos(a * .349), .88 * math.sin(a * .349), 1.0), (1, 1, .8))
    door('x', 0, .27, .48, .67, '#c77dbb'); 
    with Rec() as q: window('x', 0, .34, .15, .18, .68, frame='#c77dbb')
    q.group(rot=(0, 0, 1.0)); 
    with Rec() as q: window('x', 0, .34, .15, .18, .68, frame='#c77dbb')
    q.group(rot=(0, 0, -.85)); chimney(-.3, -.35, 1.1, .4); crate(.78, .62, 0, .24, 'rosu'); pump = plants.pumpkin_obj(.13, (.42, .86, 0))
def presa():
    base(1.7, 1.7, '#c9b48e', .05); cyl('lemn', .5, .16, (-.05, -.05, .05), bevel=.03); lathe('lemn3', [(0, 0), (.34, 0), (.37, .25), (.34, .5), (0, .5)], (-.05, -.05, .2), seg=28)
    for z in (.27, .6): cyl('metal2', .37, .035, (-.05, -.05, z), bevel=.006)
    for a in range(14): box('lemn2', (.012, .03, .46), (-.05 + .365 * math.cos(a * .449), -.05 + .365 * math.sin(a * .449), .22), (0, 0, a * .449), .003)
    [box('lemn2', (.13, .13, 1.3), (-.05, -.05 + s * .55, .05), bevel=.025) for s in (1, -1)]; box('lemn2', (.17, 1.36, .16), (-.05, -.05, 1.22), bevel=.03); cyl('metal', .055, .62, (-.05, -.05, .74)); [cyl('metal2', .068, .02, (-.05, -.05, .78 + k * .07)) for k in range(7)]; tube('lemn', [(-.05, -.5, 1.5), (-.05, .4, 1.5)], .035); cyl('lemn', .3, .05, (-.05, -.05, .72))
    tube('metal2', [(.4, -.05, .2), (.55, -.05, .2), (.6, -.05, .14)], .028); lathe('#5fa8a0', [(0, 0), (.13, 0), (.17, .13), (0, .13)], (.66, -.05, .04)); ball('#e39a2d', .14, (.66, -.05, .15), (1, 1, .2)); crate(.7, .55, .02, .3, 'rosu'); barrel(.2, .78, .02, .14, .3)
    for k in range(3): lathe(('#e39a2d', '#d8483a', '#e39a2d')[k], [(0, 0), (.05, 0), (.055, .13), (.02, .18), (.02, .23), (0, .23)], (-.35 + .13 * k, .82, .05), seg=14)
def razboi():
    base(1.8, 1.8, 'lemn3', .08); [post(x, y, 1.05, .06, .05, 'lemn2') for x in (-.75, .75) for y in (-.75, .75)]; wrap(lambda: gable(.95, 1.65, .4, 1.12, '#c9a24a', '#b48c38', wall='lemn')).group(loc=(-.5, 0, 0))
    [box('lemn', (.07, .07, .85), (-.1 + a * .32, s * .48, .1), bevel=.015) for a in (1, -1) for s in (1, -1)]; [box('lemn', (.06, 1.05, .07), (x, 0, z), bevel=.015) for x, z in ((.22, .32), (-.42, .32), (-.1, .92))]
    cs = ('rosu', 'alb', 'albastru', 'galben', 'rosu', 'negru', 'alb', 'mov', 'galben', 'rosu')
    for k, c in enumerate(cs): box(c, (.07, .84, .02), (.24 - .066 * k, 0, .4 + .016 * k), (0, .22, 0), .004); box(c, (.025, .8, .066), (.27, 0, .37 - .03 * k), bevel=.003) if k < 4 else None
    for k, c in enumerate(('rosu', 'albastru', 'galben', 'mov')): ball(c, .115, (.72 - .05 * (k % 2), -.35 + .23 * k, .19)); tube('alb', [(.8 - .05 * (k % 2), -.35 + .23 * k - .06, .22), (.83 - .05 * (k % 2), -.35 + .23 * k, .21), (.8 - .05 * (k % 2), -.35 + .23 * k + .06, .17)], .008)
    for k, c in enumerate(('#f4e3c2', 'rosu', '#f4e3c2')): box(c, (.03, .2, .55), (0, .78, .45), bevel=.008) if k == 0 else box(c, (.1 if k == 1 else .02, .035, .5), (-.35 + .3 * k, .79, .48), bevel=.01)
def cazan():
    base(1.75, 1.75, '#c9b48e', .05); r = random.Random(3); [tube('lemn2', [(.62 * math.cos(a), .62 * math.sin(a), .03), (.06 * math.cos(a), .06 * math.sin(a), 1.35)], .04) for a in (.5, 2.6, 4.7)]
    tube('metal2', [(0, 0, 1.28), (0, 0, .92)], .018); cu = mat('#d98146', .2, .8); lathe(cu, [(0, 0), (.22, .03), (.38, .2), (.4, .4), (.44, .44), (.4, .46), (.36, .42), (0, .4)], (0, 0, .34), seg=32); cyl(mat('#b3194a', .12), .36, .025, (0, 0, .75), bevel=.005); [ball('#d63a68', .05, (.2 * math.cos(k * 1.3), .2 * math.sin(k * 1.3), .775), (1, 1, .5)) for k in range(5)]
    tube('metal2', [(-.4, 0, .78), (0, 0, 1.0), (.4, 0, .78)], .016); fire(.12, .05, .06, 1.2); logs(.1, 0, .03, 2, .5); box('lemn', (.34, .95, .05), (.7, .42, .32), bevel=.015); [post(.7 + a * .12, .42 + b * .4, .3, .04, .028, 'lemn2') for a in (1, -1) for b in (1, -1)]
    for k, c in enumerate(('#b3194a', '#f08a2c', '#8c2540', '#e2323c')): cyl(mat(c, .1), .085, .15, (.7, .1 + .21 * k, .37), bevel=.02); cyl('alb', .092, .035, (.7, .1 + .21 * k, .52), bevel=.012); ball('rosu', .02, (.7, .1 + .21 * k, .56))
    crate(-.35, .78, .03, .26, '#e0356a')
def cofetarie():
    base(1.8, 1.8, '#f0d9c8'); cyl('#fbe6ea', .72, .62, (0, 0, .06), bevel=.05, seg=40); cyl('#f7f0e4', .54, .5, (0, 0, .7), bevel=.05, seg=40)
    for R, z, n in ((.73, .66, 20), (.55, 1.18, 15)):
        cyl('#e88fa6', R + .01, .06, (0, 0, z), bevel=.025, seg=40)
        for a in range(n): ball('#e88fa6', .075, (R * math.cos(a * 6.283 / n), R * math.sin(a * 6.283 / n), z - .02 - .03 * (a % 2)), (1, 1, 1.5))
    lathe('#fff8ee', [(0, .0), (.5, 0), (.42, .16), (.26, .3), (.12, .4), (.1, .5), (0, .58)], (0, 0, 1.22), seg=30); ball('rosu', .12, (0, 0, 1.86)); tube('verde2', [(0, 0, 1.96), (.03, .02, 2.08)], .012)
    door('x', 0, .28, .46, .7, '#7ec4b8'); [(lambda q: q.group(rot=(0, 0, a)))(wrap(lambda: window('x', 0, .34, .15, .18, .72, frame='#7ec4b8'))) for a in (.95, -.85)]; [(lambda q: q.group(rot=(0, 0, a)))(wrap(lambda: window('x', 0, .92, .11, .13, .545, frame='#7ec4b8', flowers=False))) for a in (0, 1.1)]; awning(.6, .3, .72, '#7ec4b8', x=.86, n=4)
    lathe('#fff8ee', [(0, 0), (.05, 0), (.03, .22), (.13, .24), (0, .25)], (.72, .72, 0)); cyl('#c98a4a', .12, .1, (.72, .72, .25), bevel=.02); cyl('alb', .125, .04, (.72, .72, .33), bevel=.018)
def wrap(f):
    q = Rec(); q.__enter__(); f(); q.__exit__(); return q
def bucatarie():
    base(1.8, 1.8, '#c9b48e', .05); [post(x, y, 1.05, .04, .05) for x in (-.75, .75) for y in (-.75, .75)]
    for k in range(7): box('lemn3', (1.75, .06, .06), (0, -.75 + .25 * k, 1.1), bevel=.012)
    r = random.Random(5); [leaf('verde' if i % 2 else 'verde2', .2, .08, (r.uniform(-.85, .85), r.uniform(-.85, .85), 1.15), (r.uniform(-1.2, 1.2), 1.2, r.random() * 6), .4) for i in range(60)]; [ball('mov', .035, (.78 + r.uniform(-.05, .05), -.4 + r.uniform(-.09, .09) + .7 * (i % 2), 1.03 - .014 * i + .1 * (i % 2))) for i in range(16)]
    box(WALL(), (.5, 1.15, .48), (-.35, 0, .05), bevel=.04); box('caramida', (.54, 1.19, .06), (-.35, 0, .52), bevel=.015); cyl('#3a201a', .13, .06, (-.13, -.25, .26), (0, math.pi / 2, 0)); fire(-.07, -.25, .16, .7); chimney(-.5, .45, .55, .65)
    lathe('#3a3a42', [(0, 0), (.16, 0), (.2, .14), (.17, .24), (.2, .26), (0, .25)], (-.33, -.25, .58)); ball('#e0792d', .16, (-.33, -.25, .83), (1, 1, .2)); lathe('#3f7fc4', [(0, 0), (.13, 0), (.15, .16), (0, .17)], (-.33, .18, .58)); cyl('alb', .155, .025, (-.33, .18, .75), bevel=.008); ball('auriu', .025, (-.33, .18, .79))
    box('lemn', (.42, 1.1, .05), (.52, .05, .36), bevel=.02); [post(.52 + a * .15, .05 + b * .45, .33, .04, .03, 'lemn2') for a in (1, -1) for b in (1, -1)]; box('rosu', (.44, .3, .012), (.52, .05, .41), bevel=.004)
    for y, c in ((-.3, '#e0792d'), (.05, '#c93c2e'), (.4, '#f1e3b5')): lathe('alb', [(0, 0), (.06, 0), (.11, .07), (0, .07)], (.52, y, .42)); ball(c, .095, (.52, y, .485), (1, 1, .25))
    [lathe('rosu', [(0, 0), (.02, .02), (.024, .07), (0, .14)], (.78, .72, .95 - .06 * k), (math.pi, .4 * (-1) ** k, 0), seg=8) for k in range(6)]
def topitorie():
    st = mat('#8f8b86', .85, coat=0, noise=.12); base(1.8, 1.8, 'piatra2'); r = random.Random(8); lathe(st, [(0, 0), (.62, 0), (.58, .5), (.4, .95), (.26, 1.25), (.3, 1.5), (.32, 1.56), (0, 1.56)], (-.12, -.12, .06), seg=18, sub=0)
    for i in range(46): a = r.random() * 6.28; z = r.random() * 1.1; R = .655 - .3 * z; box(mat('#b5b0a8' if i % 2 else '#77736e', .85, coat=0), (.07, .17, .11), (-.12 + R * math.cos(a), -.12 + R * math.sin(a), .08 + z), (0, -.3, a), .025)
    cyl('#6f6b66', .24, .14, (.36, -.12, .36), (0, math.pi / 2, 0), bevel=.03); cyl(mat('#ff8a2a', .5, glow=2.2), .17, .15, (.37, -.12, .36), (0, math.pi / 2, 0), bevel=.005); box(mat('#ffb02e', .4, glow=1.6), (.5, .09, .03), (.72, -.12, .1), (0, .12, 0), .01)
    cyl('lemn2', .15, .2, (.3, .72, .04)); lathe('#4d5058', [(0, 0), (.1, 0), (.06, .08), (.1, .13), (0, .13)], (.3, .72, .24)); box('#4d5058', (.36, .15, .09), (.32, .72, .35), bevel=.03); tube('lemn3', [(.32, .55, .47), (.3, .95, .47)], .018); box('metal2', (.1, .09, .09), (.32, .6, .44), bevel=.02)
    for k, c in enumerate(('#d9dde2', '#f5c13c', '#bfe0e8')): box(mat(c, .22, .7), (.13, .26, .09), (.78, .3 + .02 * k, .05 + .09 * k), (0, 0, .1 * k), .02)
    logs(-.55, .72, .04, 3, .4); [ball('#3b3533', .07, (-.05 + .1 * (k % 3), .82 + .09 * (k // 3), .08)) for k in range(6)]
def croitorie():
    base(1.8, 1.8); walls(1.4, 1.4, .78, .05, 'rosu', mat('#a9c8e8', .6, coat=0)); gable(1.5, 1.5, .62, .84, '#8a5f9e', '#77508a', wall=mat('#a9c8e8', .6, coat=0)); door('x', -.32, .26, .48, .71, 'rosu'); window('x', .3, .36, .24, .24, .71, frame='alb'); window('y', 0, .36, d=.71, frame='alb')
    for k in range(5): rhomb(('rosu', 'negru')[k % 2], 'x', -.3 + .15 * k, .76, .72, .07); rhomb(('rosu', 'negru')[k % 2], 'y', -.3 + .15 * k, .76, .72, .07)
    cyl('lemn2', .1, .03, (.75, .72, 0)); cyl('lemn2', .02, .3, (.75, .72, 0)); lathe('#fdf5e6', [(0, 0), (.17, 0), (.1, .22), (.13, .4), (.07, .48), (0, .5)], (.75, .72, .22), seg=20); [box('rosu', (.02, .03, .26), (.86 + .02, .72 + s * .06, .36), bevel=.004) for s in (1, -1)]; cyl('rosu', .115, .04, (.75, .72, .43), bevel=.01); ball('lemn3', .04, (.75, .72, .74))
    for k, c in enumerate(('mov', 'galben', 'turcoaz')): cyl(c, .07, .5, (-.35, .84 + .001 * k, .07 + .125 * k) if False else (-.5, .82 + .0 * k, .1 + .13 * k), (0, math.pi / 2, 0), bevel=.012)
    chimney(-.4, -.4, 1.15, .4)
BUILD = dict(cuptor=cuptor, moara=moara, laptarie=laptarie, zaharie=zaharie, floricele=floricele, gratar=gratar, placintarie=placintarie, presa=presa, razboi=razboi, cazan=cazan, cofetarie=cofetarie, bucatarie=bucatarie, topitorie=topitorie, croitorie=croitorie)
HOME = dict(casa=casa, hambar=hambar, siloz=siloz)
def schela():
    base(1.8, 1.8, '#c9b48e', .05); [post(x, y, 1.1, .03, .045, 'lemn3') for x in (-.75, .75) for y in (-.75, .75)]; [box('lemn', (1.6, .07, .07), (0, s * .75, z), bevel=.012) for s in (1, -1) for z in (.55, 1.05)]; [box('lemn', (.07, 1.6, .07), (s * .75, 0, z), bevel=.012) for s in (1, -1) for z in (.55, 1.05)]
    [box('lemn3', (1.4, .2, .04), (0, -.4 + .24 * k, .62), (0, 0, .03 * k), .01) for k in range(3)]; [box('caramida', (.2, .11, .09), (.45 + .02 * k, .15 + .13 * (k % 3), .06 + .09 * (k // 3)), bevel=.012) for k in range(8)]; box('lemn', (.05, .5, .32), (.86, -.35, .35), bevel=.02); box('galben', (.06, .42, .06), (.88, -.35, .48), bevel=.01); sack(-.3, .5, .05, .12); tube('lemn3', [(.3, -.5, .05), (.1, -.5, 1.0)], .02)
def gard(face):
    """Panou de gard pentru o celulă, pe latura x (merge pe y) sau y (merge pe x)."""
    with Rec() as q:
        for y in (-.5, .5): cyl('lemn2', .042, .36, (0, y, 0)); ball('lemn2', .046, (0, y, .36), (1, 1, .7))
        for z in (.1, .23): box('lemn3', (.03, 1.0, .055), (0, 0, z), bevel=.014)
        for k in range(-1, 2): box('#e8b77c', (.028, .08, .3), (.02, k * .25, .03), bevel=.025)
    q.group(rot=(0, 0, 0 if face == 'x' else math.pi / 2))
def troaca(c='galben', full=True):
    box('lemn2', (.34, .8, .13), (0, 0, .05), bevel=.03); box('lemn', (.26, .72, .02), (0, 0, .165), bevel=.005)
    if full: r = random.Random(1); [ball(c, .05, (r.uniform(-.09, .09), r.uniform(-.3, .3), .19), (1, 1, .7)) for _ in range(26)]
def camion(full=True):
    """Camioneta bleu a satului; botul spre +x."""
    b = '#4fa3b8'
    for x in (.62, -.6):
        for s in (1, -1): cyl('#34302f', .2, .13, (x, s * .4 - .065, .2), (-math.pi / 2, 0, 0), bevel=.035); cyl('alb', .11, .15, (x, s * .4 - .075, .2), (-math.pi / 2, 0, 0), bevel=.01); cyl('rosu', .05, .165, (x, s * .4 - .083, .2), (-math.pi / 2, 0, 0))
    box('#4b4544', (1.9, .6, .1), (0, 0, .2), bevel=.02); blob(b, [(.74, 0, .42, .28, .36, .17), (.42, 0, .52, .3, .37, .27), (.4, 0, .72, .24, .34, .24)], .03, 4)
    for s in (1, -1): ball(b, .24, (.62, s * .38, .3), (1.05, .4, .9)); ball(mat('#fff2b8', .2, glow=.5), .06, (.985, s * .23, .45), (.6, 1, 1))
    box(mat('#bfe6f2', .08), (.03, .52, .24), (.63, 0, .66), (0, -.32, 0), .02); [box(mat('#bfe6f2', .08), (.24, .03, .2), (.4, s * .345, .66), bevel=.03) for s in (1, -1)]; box('metal', (.06, .74, .07), (1.0, 0, .25), bevel=.03); [box('metal', (.03, .3, .02), (1.005, 0, .36 + .045 * k), bevel=.006) for k in range(3)]
    box('lemn', (1.05, .8, .06), (-.44, 0, .32), bevel=.015)
    for z in (.42, .54): [box('lemn3', (1.05, .035, .09), (-.44, s * .4, z), bevel=.012) for s in (1, -1)]; box('lemn3', (.035, .8, .09), (-.95, 0, z), bevel=.012); box('lemn3', (.035, .8, .09), (.07, 0, z), bevel=.012)
    if full: crate(-.2, .18, .38, .3, 'rosu'); crate(-.2, -.18, .38, .3, 'portocaliu'); crate(-.62, .15, .38, .32, 'verde3'); sack(-.65, -.2, .38, .14, fill='galben')
def panou():
    [post(0, s * .55, 1.02, 0, .05, 'lemn2') for s in (1, -1)]; box('lemn', (.07, 1.2, .72), (0, 0, .3), bevel=.02); gable(.42, 1.3, .16, 1.0, '#cf5a3c', '#b9472f', .06)
    for k in range(6): box(('#fff6dc', '#fdeab8')[k % 2], (.02, .25, .23), (.045, -.36 + .36 * (k % 3), .4 + .3 * (k // 3)), ((k * 7 % 5 - 2) * .04, 0, 0), .006); ball('rosu', .02, (.06, -.36 + .36 * (k % 3), .6 + .3 * (k // 3)))
def taraba():
    box('lemn', (.6, 1.6, .44), (0, 0, .03), bevel=.02); [box('albastru', (.62, .05, .4), (0, -.7 + .28 * k, .05), bevel=.008) for k in range(6)]; box('lemn3', (.72, 1.72, .06), (0, 0, .46), bevel=.02); [post(x, s * .78, 1.2, .0, .035, 'lemn2') for x in (-.28, .28) for s in (1, -1)]; awning(1.8, .95, 1.28, 'albastru', x=.08, n=9, tilt=.3)
    crate(.02, -.52, .5, .32, 'rosu'); crate(.02, -.1, .5, .32, 'portocaliu'); [ball('paine', .09, (.05, .22 + .13 * k, .57), (1.2, .75, .7)) for k in range(2)]; [lathe('#b3194a', [(0, 0), (.055, 0), (.055, .12), (0, .13)], (.1, .52 + .13 * k, .52), seg=14) for k in range(2)]; barrel(.5, .95, 0, .13, .28)
def cutie_ziar(): post(0, 0, .55, 0, .04); box('rosu', (.3, .22, .2), (0, 0, .52), bevel=.04); cyl('rosu', .11, .3, (-.15, 0, .72), (0, math.pi / 2, 0), bevel=.02); box('#3a2f33', (.02, .14, .03), (.155, 0, .66), bevel=.005); cyl('#fff6dc', .045, .34, (-.08, .02, .73), (0, math.pi / 2, .2), bevel=.006); box('galben', (.02, .02, .15), (0, .13, .66), bevel=.004)
def barca(broken=False):
    h = '#a9623a' if not broken else '#7d6250'
    bm = bmesh.new(); N = 16; rows = []
    for i in range(N + 1):
        t = i / N * 2 - 1; w = .52 * (1 - abs(t) ** 2.4) + .02; k = .2 * t * t
        rows.append([bm.verts.new((t * 1.35, w * a, z + k)) for a, z in ((-1, .5), (-.86, .2), (-.4, .02), (.4, .02), (.86, .2), (1, .5))])
    for a, b in zip(rows, rows[1:]):
        for q in range(5): bm.faces.new((a[q], b[q], b[q + 1], a[q + 1]))
    import kit; o = kit._add(bm, 'hull', h, sub=1); s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = .06
    for s in (1, -1): tube('alb' if not broken else 'lemn2', [(t * 1.35, s * (.52 * (1 - abs(t) ** 2.4) + .03), .52 + .2 * t * t) for t in (-1, -.7, -.35, 0, .35, .7, 1)], .04)
    box('lemn3', (1.7, .74, .04), (0, 0, .22), bevel=.01)
    if broken: box('lemn', (.5, .1, .03), (.2, .3, .5), (.2, .2, .7), .01); box('lemn', (.6, .1, .03), (-.4, 0, .5), (0, .1, 1.2), .01); return
    cyl('lemn2', .045, 2.0, (.1, 0, .2)); 
    bm = bmesh.new(); g = [[bm.verts.new((.1 - .22 * math.sin(math.pi * v / 6) - .02, (u / 6 - .5) * 1.25 * (1 - .15 * v / 6), .85 + v / 6 * 1.15)) for u in range(7)] for v in range(7)]
    for a in range(6):
        for b in range(6): bm.faces.new((g[a][b], g[a][b + 1], g[a + 1][b + 1], g[a + 1][b]))
    o = kit._add(bm, 'sail', '#fff4dd'); s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = .03; tube('lemn', [(.08, -.66, .85), (.08, .66, .85)], .025); tube('lemn', [(.08, -.56, 2.0), (.08, .56, 2.0)], .025); ball('rosu', .17, (-.16, 0, 1.45), (.25, 1, 1)); leaf('rosu', .3, .08, (.1, 0, 2.2), (-1.5, 0, 0), .1); crate(-.75, 0, .26, .3, 'rosu'); crate(.75, .0, .26, .28, 'galben')
def mina(broken=False):
    st = mat('#9b9791', .85, coat=0, noise=.12); r = random.Random(5)
    for i in range(26): a = r.uniform(-1.9, 1.9); R = r.uniform(.45, .95); x = -R * math.cos(a) * .7 - .15; y = R * math.sin(a); q = r.uniform(.25, .42); plants_rock(st, x, y, max(0, .95 - R) * 1.0 + q * .4, q, r)
    [ball(mat('iarba', .9, coat=0), q, (x, y, z), (1.1, 1.2, .5)) for x, y, z, q in ((-.6, 0, 1.0, .5), (-.5, .5, .85, .33), (-.45, -.5, .8, .36), (-.75, .15, 1.15, .3), (-.2, .15, 1.12, .24))]; [plants.leaf('verde2', .2, .06, (-.5 + .1 * k, -.4 + .2 * k, 1.1), (0, 0, k), .6) for k in range(5)]; box('#241d1d', (.3, .62, .72), (.08, 0, 0), bevel=.05); [box('lemn', (.13, .13, .8), (.27, s * .37, 0), (s * .06, 0, 0), .025) for s in (1, -1)]; box('lemn', (.16, .98, .14), (.27, 0, .76), bevel=.03); ball(mat('#ffd67a', .3, glow=1.5), .06, (.38, -.37, .58))
    [box('metal2', (1.1, .035, .035), (.75, s * .17, .03), bevel=.006) for s in (1, -1)]; [box('lemn2', (.08, .5, .035), (.35 + .2 * k, 0, .005), bevel=.008) for k in range(5)]
    if broken: [box('lemn3', (.04, .85, .12), (.4, 0, .2 + .22 * k), (.35 * (-1) ** k, 0, 0), .012) for k in range(3)]
    else: lathe('#6f5a4d', [(0, 0), (.16, 0), (.25, .26), (0, .24)], (.85, 0, .1), seg=4, sub=0, rot=(0, 0, .785)); [ball(mat(c, .25, .6), .075, (.85 + x, y, .37)) for c, x, y in (('#d9dde2', .06, .06), ('#f5c13c', -.06, .05), ('#bfe0e8', .02, -.07), ('#f5c13c', .1, -.05))]
def plants_rock(m, x, y, z, q, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q)
    for v in bm.verts: v.co *= r.uniform(.86, 1.1)
    import kit; kit._add(bm, 'rock', m, (x, y, z), bevel=.02, smooth=False)
def ponton(broken=False):
    n = 7 if not broken else 4
    for k in range(n): box('lemn3' if k % 2 else 'lemn', (.2, .8, .05), (-.6 + .22 * k, 0, .2), (0, 0, .02 * (-1) ** k), .012)
    [cyl('lemn2', .05, .42 if k % 2 else .5, (-.6 + .6 * (k // 2), (-1) ** k * .4, -.1)) for k in range(6)]; 
    if not broken: tube('lemn3', [(.75, .2, .25), (1.15, .35, .95), (1.45, .45, 1.0)], .018, .008); lathe('albastru', [(0, 0), (.1, 0), (.12, .16), (0, .16)], (.2, -.22, .25)); ball('#8fb7c9', .05, (.2, -.22, .42), (1.6, .7, .7))
def gara(broken=False):
    base(2.6, 1.9, 'piatra'); w = WALL() if not broken else mat('#d9cdb8', .8, coat=0, noise=.1); box(w, (1.7, 1.3, .85), (-.3, 0, .06), bevel=.03); box('verde2', (1.72, 1.32, .12), (-.3, 0, .06), bevel=.02); hip(1.8, 1.4, .6, .92, '#5e8a4c' if not broken else '#7d8068', '#4f7a40' if not broken else '#6d7058')
    door('x', 0, .3, .52, .56, 'verde2'); window('x', -.42, .42, d=.56, frame='verde2', flowers=not broken); window('x', .42, .42, d=.56, frame='verde2', flowers=not broken); window('y', -.5, .42, d=.66, frame='verde2'); box('lemn3', (1.3, .5, .05), (.1, .98, .05), bevel=.01)
    cyl('alb', .16, .05, (.55, 0, .98), (0, math.pi / 2, 0)); cyl('auriu', .18, .04, (.55, 0, .98), (0, math.pi / 2, 0)); box('negru', (.02, .015, .1), (.61, 0, .98), bevel=.002); box('negru', (.02, .08, .015), (.61, .03, .98), bevel=.002)
    if broken: box('lemn2', (.05, .6, .1), (.62, 0, .3), (.4, 0, 0), .01)
def tren():
    [cyl('#34302f', .13, .06, (-.9 + .36 * k, s * .3 - .03, .13), (-math.pi / 2, 0, 0)) for k in range(6) for s in (1, -1)]; box('#4b4544', (2.3, .56, .1), (0, 0, .16), bevel=.02); cyl('verde2', .27, 1.0, (.05, 0, .52), (0, math.pi / 2, 0), bevel=.04); cyl('auriu', .28, .05, (.2, 0, .52), (0, math.pi / 2, 0)); cyl('auriu', .28, .05, (.75, 0, .52), (0, math.pi / 2, 0)); cyl('#34302f', .25, .06, (1.03, 0, .52), (0, math.pi / 2, 0)); ball(mat('#fff2b8', .2, glow=1), .07, (1.12, 0, .56))
    lathe('#34302f', [(0, 0), (.08, 0), (.07, .2), (.13, .32), (0, .32)], (.82, 0, .74)); ball('auriu', .1, (.42, 0, .8)); box('rosu', (.6, .64, .62), (-.3, 0, .26), bevel=.03); box('#34302f', (.72, .76, .06), (-.3, 0, .88), bevel=.02); box(mat('#bfe6f2', .08), (.3, .66, .22), (-.3, 0, .56), bevel=.02); box('rosu', (.5, .6, .3), (-.88, 0, .26), bevel=.03); [ball('#2e2a2c', .09, (-.88 + .1 * (k % 3 - 1), .12 * (k // 3 - .5), .58)) for k in range(6)]; poly('metal2', [(0, 0), (.22, 0), (0, .2)], .56, (1.08, 0, .06))
def bacanie(): base(1.8, 1.8); walls(1.4, 1.4, .85, .05, 'verde2'); gable(1.5, 1.5, .5, .9, wall=WALL()); awning(1.3, .42, .78, 'verde2', x=.9, n=7); door('x', -.4, .25, .48, .71, 'verde2'); window('x', .22, .3, .42, .26, .71, frame='verde2', flowers=False); window('y', 0, .36, d=.71, frame='verde2'); crate(.92, .3, 0, .28, 'rosu'); crate(.92, .62, 0, .28, 'verde3'); sack(.55, .88, 0, .11)
def ceainarie(): base(1.8, 1.8, '#f0d9c8'); cyl('#f7efe0', .66, .6, (-.05, -.05, .05), bevel=.1, seg=36); ball('#f7efe0', .67, (-.05, -.05, .62), (1, 1, .72)); cyl('albastru', .45, .06, (-.05, -.05, 1.02), bevel=.02); ball('albastru', .3, (-.05, -.05, 1.1), (1, 1, .5)); ball('auriu', .08, (-.05, -.05, 1.3)); tube('#f7efe0', [(-.05, .5, .5), (-.05, .85, .65), (-.05, .98, .95)], .12, .07); tube('albastru', [(-.05, -.6, .85), (-.05, -.95, .8), (-.05, -.95, .4), (-.05, -.6, .3)], .055); door('x', 0, .27, .46, .6, 'albastru'); [(lambda q: q.group(rot=(0, 0, a)))(wrap(lambda: window('x', 0, .36, .14, .17, .62))) for a in (.8, -.8)]; cyl('lemn3', .2, .03, (.78, .7, .26)); cyl('lemn2', .03, .26, (.78, .7, 0)); lathe('alb', [(0, 0), (.04, 0), (.07, .08), (0, .07)], (.78, .7, .29))
def pensiune(): base(1.8, 1.8); walls(1.4, 1.4, 1.35, .05, 'rosu'); box('lemn3', (1.46, 1.46, .06), (0, 0, .72), bevel=.012); gable(1.5, 1.5, .6, 1.4, '#7c8f9b', '#6d808d', wall=WALL()); door('x', 0, .28, .5, .71, 'rosu'); [window('x', y, z, .15, .19, .71, frame='rosu', lit=z > 1) for y in (-.45, .45) for z in (.34, .98)]; [window('y', y, z, .15, .19, .71, frame='rosu') for y in (-.35, .35) for z in (.34, .98)]; window('x', 0, .98, .15, .19, .71, frame='rosu'); chimney(-.4, .4, 1.6, .5); box('lemn', (.04, .36, .2), (.86, .62, .5), bevel=.02); post(.86, .62, .5, 0, .03)
def teatru(): base(1.9, 1.9, '#d9b98a'); box('#7a3b86', (1.2, 1.5, 1.05), (-.15, 0, .05), bevel=.04); hip(1.25, 1.55, .5, 1.1, 'auriu', '#d98f1f'); box('auriu', (.08, 1.16, .84), (.46, 0, .12), bevel=.03); box('#2b1b33', (.1, .98, .66), (.47, 0, .2), bevel=.01); [ball('rosu', .11, (.54, s * (.28 + .1 * k), .74 - .12 * k), (.5, 1, 2.2)) for s in (1, -1) for k in range(3)]; box('rosu', (.09, 1.0, .12), (.54, 0, .78), bevel=.03); box('lemn', (.5, 1.2, .16), (.72, 0, .04), bevel=.02); [(ball('#f2c39b', .075, (.6, y, .52)), lathe(c, [(0, 0), (.09, 0), (.04, .22), (0, .24)], (.6, y, .24)), ball(h, .078, (.585, y, .545))) for y, c, h in ((-.2, 'verde', 'maro'), (.2, 'albastru', 'galben'))]
TOWN = dict(bacanie=bacanie, ceainarie=ceainarie, pensiune=pensiune, teatru=teatru)
def cufar(): box('lemn', (.34, .5, .24), bevel=.04); o = cyl('lemn3', .17, .5, (0, -.25, .24), (-math.pi / 2, 0, 0), bevel=.03); [box('auriu', (.37, .05, .26), (0, s * .17, 0), bevel=.01) for s in (1, -1)]; [cyl('auriu', .182, .05, (0, s * .17 - .025, .24), (-math.pi / 2, 0, 0), bevel=.008) for s in (1, -1)]; box('auriu', (.05, .1, .1), (.18, 0, .18), bevel=.015); ball('rosu', .06, (0, -.07, .45), (1, 1.2, .6)); ball('rosu', .06, (0, .07, .45), (1, 1.2, .6))
def d_flori(): box(mat('#7d5033', .9, coat=0), (.8, .8, .06), bevel=.03); r = random.Random(1); [(tube('verde', [(x, y, .03), (x, y, h)], .012), ball(c, .055, (x, y, h), (1, 1, .7)), ball('galben', .022, (x, y, h + .035))) for x, y, h, c in [(-.27 + .18 * (k % 4), -.27 + .18 * (k // 4), .16 + r.random() * .1, ('rosu', 'roz', 'galben', 'mov2', 'alb')[(k * 3) % 5]) for k in range(16)]]
def d_gard():
    [cyl('lemn2', .035, .42, (0, -.45 + .18 * k, 0)) for k in range(6)]; [tube('lemn3' if z % 2 else 'lemn', [(((-1) ** (k + z)) * .045, -.5 + .2 * k, .06 + .055 * z) for k in range(6)], .028) for z in range(6)]
def d_felinar(): cyl('#3d4a55', .09, .06); cyl('#3d4a55', .035, .85); box(mat('#ffd67a', .3, glow=1.3), (.15, .15, .2), (0, 0, .86), bevel=.02); lathe('#3d4a55', [(0, .12), (.14, 0), (.12, -.02), (0, 0)], (0, 0, 1.07)); ball('auriu', .03, (0, 0, 1.2)); ball('rosu', .05, (.05, .0, .5)); ball('roz2', .045, (.02, .05, .54)); ball('verde', .05, (.0, -.05, .49))
def d_banca(): box('albastru', (.3, .85, .05), (0, 0, .22), bevel=.015); box('albastru', (.05, .85, .24), (-.15, 0, .3), (0, -.15, 0), .02); [box('lemn2', (.28, .06, .22), (0, s * .33, 0), bevel=.012) for s in (1, -1)]; [ball(c, .035, (-.115, y, .43), (.3, 1, 1)) for y, c in ((-.2, 'rosu'), (0, 'galben'), (.2, 'rosu'))]
def d_fantana(): cyl(mat('#b3aea6', .85, coat=0, noise=.1), .27, .3, (.08, .05, 0), bevel=.03); cyl('#2e4a56', .2, .31, (.08, .05, 0), bevel=0); cyl('lemn2', .05, 1.1, (-.38, -.3, 0)); tube('lemn', [(-.62, -.5, .85), (-.38, -.3, 1.05), (.1, .07, 1.42)], .03); tube('#6b5a4a', [(.09, .06, 1.4), (.09, .06, .5)], .008); lathe('lemn3', [(0, 0), (.06, 0), (.075, .13), (0, .12)], (.09, .06, .38)); ball('piatra', .09, (-.63, -.51, .83))
def d_sperietoare(): cyl('lemn2', .03, 1.0); tube('lemn2', [(0, -.4, .66), (0, .4, .66)], .024); lathe('albastru', [(0, 0), (.17, 0), (.13, .3), (.06, .36), (0, .36)], (0, 0, .36)); [tube('albastru', [(0, s * .06, .66), (0, s * .3, .66)], .06, .05) for s in (1, -1)]; [leaf('paie', .12, .02, (0, s * .32, .66), (s * -1.4 + .3 * k, 0, 0), .2) for s in (1, -1) for k in range(-1, 2)]; ball('#e8cf9a', .13, (.01, 0, .84)); [ball('negru', .017, (.125, s * .045, .86)) for s in (1, -1)]; tube('rosu', [(.12, -.05, .8), (.135, 0, .785), (.12, .05, .8)], .009); cyl('paie2', .21, .02, (0, 0, .92)); lathe('paie2', [(0, 0), (.12, 0), (.03, .17), (0, .18)], (0, 0, .92)); box('rosu', (.05, .09, .09), (.13, .04, .45), bevel=.006)
def d_capita(): cyl('lemn2', .03, 1.05); lathe('paie', [(0, 0), (.36, 0), (.42, .22), (.36, .5), (.18, .78), (0, .88)], seg=24); r = random.Random(3); [leaf('paie2' if i % 2 else '#f2d27a', .16, .02, (.38 * math.cos(a), .38 * math.sin(a), z), (0, 2.6, a), .1) for i, (a, z) in enumerate((r.random() * 6.28, r.uniform(.1, .5)) for _ in range(40))]
def d_stupi(): [(box(c, (.26, .26, .26), (x, y, .1), bevel=.02), box('lemn3', (.32, .32, .05), (x, y, .37), bevel=.015), box('negru', (.02, .1, .025), (x + .13, y, .15), bevel=.005), [box('lemn2', (.04, .04, .1), (x + a * .1, y + b * .1, 0), bevel=.005) for a in (1, -1) for b in (1, -1)]) for x, y, c in ((-.1, -.25, 'galben'), (.1, .2, 'turcoaz'))]; [ball('galben', .025, p) for p in ((.2, 0, .55), (.0, .1, .62), (.3, .3, .5))]
def d_troita(): box('lemn3', (.8, .8, .07), bevel=.02); [post(x, y, .75, .05, .035) for x in (-.33, .33) for y in (-.33, .33)]; hip(.75, .75, .32, .78, '#cf5a3c', '#b9472f', .08, 4); [(lathe('caramida', [(0, 0), (.06, 0), (.08, .1), (0, .1)], (.2, -.2 + .2 * k, .07)), ball('rosu', .075, (.2, -.2 + .2 * k, .22)), ball('verde', .065, (.2, -.2 + .2 * k, .17))) for k in range(3)]
def d_morisca():
    cyl('lemn3', .025, .7)
    with Rec() as q: [leaf(('rosu', 'galben', 'albastru', 'verde3')[k % 4], .3, .085, (0, 0, 0), (k * .785, 0, 0), .15) for k in range(8)]; ball('alb', .045, (.04, 0, 0))
    q.group(loc=(.05, 0, .78))
def d_iaz(): lathe('piatra', [(0, 0), (.45, 0), (.47, .07), (.4, .09), (0, .08)], seg=40); cyl(mat('apa', .08), .39, .012, (0, 0, .075), bevel=0); [(cyl('verde', .085, .01, (x, y, .092), bevel=.003), c and [leaf(c, .08, .03, (x, y, .1), (0, .7, k * 1.05), .3) for k in range(6)]) for x, y, c in ((.13, .12, 'roz'), (-.15, .08, None), (-.02, -.18, 'alb'))]
def d_foisor(): cyl('lemn3', .46, .1, bevel=.02, seg=8); [post(.38 * math.cos(a * .785 + .39), .38 * math.sin(a * .785 + .39), .7, .08, .03, 'alb') for a in range(8)]; [lathe('turcoaz' if i % 2 else '#379a8b', [(0, .12), (.56, 0), (.54, -.03), (0, 0)], (0, 0, .8 + i * .09), seg=8, sub=0, scale=(1 - i * .22,) * 2 + (1,)) for i in range(4)]; ball('auriu', .045, (0, 0, 1.22))
def d_ceas(): lathe(mat('#7d5033', .9, coat=0), [(0, 0), (.45, 0), (.45, .06), (0, .16)]); [ball(('rosu', 'galben')[k % 2], .055, (.38 * math.cos(k * .5236), .38 * math.sin(k * .5236), .12)) for k in range(12)]; [ball('verde3', .05, (.27 * math.cos(k * .7), .27 * math.sin(k * .7), .13), (1, 1, .6)) for k in range(9)]; box('alb', (.26, .035, .025), (.1, 0, .17), (0, .1, 0), .008); box('alb', (.035, .2, .025), (0, .08, .175), bevel=.008); ball('auriu', .035, (0, 0, .18))
def d_havuz(): lathe('piatra', [(0, 0), (.46, 0), (.47, .16), (.41, .17), (0, .12)], seg=36); cyl(mat('apa', .08), .4, .01, (0, 0, .13), bevel=0); lathe('piatra', [(0, 0), (.09, 0), (.05, .1), (.05, .3), (.2, .36), (.22, .4), (0, .38)], (0, 0, .1)); cyl(mat('apa', .08), .18, .01, (0, 0, .485), bevel=0); w = mat('#d6f2fb', .1); [tube(w, [(0, 0, .5), (.12 * math.cos(a), .12 * math.sin(a), .72), (.27 * math.cos(a), .27 * math.sin(a), .5), (.32 * math.cos(a), .32 * math.sin(a), .15)], .016, .01) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25)]; ball(w, .045, (0, 0, .74))
def d_carusel(): cyl('rosu', .44, .07, bevel=.02); cyl('auriu', .05, .8); [cyl('auriu', .012, .62, (.31 * math.cos(a), .31 * math.sin(a), .06)) for a in (.3, 1.87, 3.44, 5.0)]; [(ball(c, .08, (.31 * math.cos(a), .31 * math.sin(a), .3), (1.4, .7, .8), (0, 0, a + 1.57)), ball(c, .05, (.31 * math.cos(a) - .1 * math.sin(a), .31 * math.sin(a) + .1 * math.cos(a), .39))) for a, c in ((.3, 'alb'), (1.87, 'roz'), (3.44, 'albastru2'), (5.0, 'crem'))]; [poly('rosu' if k % 2 else 'alb', [(0, 0), (.0, .22), (.5, 0)], .3, rot=(0, 0, k * .5236), loc=(0, 0, .68), bevel=.002) for k in range(12)]; ball('auriu', .05, (0, 0, .93))
def d_balon():
    for k in range(12): ball(('rosu', 'galben', 'albastru')[k % 3], .36, (.13 * math.cos(k * .5236), .13 * math.sin(k * .5236), 1.02), (.85, .85, 1.08))
    cyl('auriu', .16, .05, (0, 0, .6)); [tube('lemn2', [(.14 * a, .14 * b, .62), (.1 * a, .1 * b, .25)], .008) for a in (1, -1) for b in (1, -1)]; lathe('lemn3', [(0, 0), (.12, 0), (.15, .2), (0, .18)], (0, 0, .06)); cyl('lemn2', .155, .03, (0, 0, .25))
def d_statuie():
    g = mat('#f3b92c', .22, .8); lathe('piatra', [(0, 0), (.3, 0), (.28, .08), (.2, .12), (.2, .34), (.26, .38), (0, .4)]); blob(g, [(0, 0, .62, .2, .14, .16), (.13, 0, .8, .09, .08, .13), (.15, 0, .93, .08, .075, .08)], .018, 4); [leaf(g, .34, .05, (-.14, (k - 2) * .03, .66), (0, -.35 - .22 * k, 0), -.5) for k in range(5)]; cyl(g, .025, .07, (.22, 0, .92), (0, math.pi / 2, 0), r2=.003); [ball(g, .035, (.18 - .05 * k, 0, 1.02 + .02 * (k == 1)), (1, .6, 1.3)) for k in range(3)]
DECOR = {k: v for k, v in list(globals().items()) if k.startswith('d_')}
