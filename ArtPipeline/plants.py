"""Culturi (rând de plante pe o parcelă), pomi, tufe, obstacole. Un rând merge pe axa y a celulei."""
from kit import *
ROW = (-.36, -.12, .12, .36)
def j(r, a): return (r.random() - .5) * 2 * a
def sprout(r, y, c='verde3', n=3, h=.12, w=.03):
    for k in range(n): leaf(c, h * r.uniform(.8, 1.2), w, (j(r, .03), y + j(r, .02), 0), (0, 0, k * 6.28 / n + r.random()), .7)
def row(crop, st):
    r = random.Random(hash((crop, st)) % 1 + len(crop) * 7 + st)
    if st == 0: 
        for y in (-.38, -.19, 0, .19, .38): sprout(r, y + j(r, .02), 'verde3', 3, .13 if crop not in ('grau',) else .16, .026)
        return
    G[crop](r, st)
def wheat(r, s):
    n = 11
    for i in range(n * 2):
        y = -.44 + .88 * (i + .5) / (n * 2) + j(r, .015); x = j(r, .085); h = [0, .3, .5, .56][s] * r.uniform(.88, 1.08); b = j(r, .06); c = ['', 'verde', '#a9b84a', '#e0a93a'][s]
        tube(c, [(x, y, 0), (x + b * .4, y + b * .3, h * .55), (x + b, y + b * .6, h)], .011, .008)
        if s < 3: leaf(c, h * .6, .02, (x, y, h * .15), (0, 0, r.random() * 6.28), .8)
        if s >= 2: lathe(['', '', '#c8bf52', '#f4bd3f'][s], [(0, 0), (.026, .02), (.034, .07), (.03, .12), (.012, .17), (0, .185)], (x + b, y + b * .6, h - .02), (j(r, .25), b * 3, 0), seg=10)
def corn(r, s):
    for y in (-.36, -.12, .12, .36):
        x = j(r, .03); h = [0, .32, .62, .72][s]; tube('verde', [(x, y, 0), (x, y, h * .6), (x + .01, y, h)], .024, .014)
        for k in range(3 + s * 2): leaf('verde' if k % 2 else 'verde2', .3 * (.7 + s * .16), .034, (x, y, h * (.1 + .75 * k / (3 + s * 2))), (0, .15, k * 2.4 + r.random() * .4), .95)
        if s == 3:
            for q, a in ((.36, .5), (.5, 3.4)): lathe('#ffd23e', [(0, 0), (.045, .03), (.055, .1), (.045, .17), (.015, .22), (0, .225)], (x + .055 * math.cos(a), y + .055 * math.sin(a), q * .85), (0, .35 if a < 2 else -.35, a if a < 2 else 0), seg=14); 
        if s >= 2:
            for k in range(4): leaf('#e9c77a', .12, .012, (x, y, h - .01), (0, .3, k * 1.57), .5)
def carrot(r, s):
    for y in (-.36, -.12, .12, .36):
        for k in range(6 + s): leaf(['', 'verde3', 'verde', 'verde'][s], [0, .16, .24, .27][s] * r.uniform(.8, 1.1), .022, (j(r, .02), y, .02 + (.05 if s == 3 else 0)), (0, 0, k * 6.28 / (6 + s)), .55)
        if s == 3: lathe('portocaliu', [(0, -.05), (.055, -.02), (.068, .035), (.05, .075), (0, .085)], (0, y, 0), seg=16)
def sunflower(r, s):
    for i, y in enumerate((-.33, 0, .33)):
        h = [0, .3, .56, .7][s] * r.uniform(.94, 1.06); tube('verde', [(0, y, 0), (.0, y, h * .6), (.03, y, h)], .022, .017)
        for k in range(2 + s): leaf('verde2' if k % 2 else 'verde', .2, .06, (0, y, h * (.2 + .2 * k)), (0, .5, k * 2.6), .6)
        if s == 2: ball('verde3', .06, (.05, y, h + .02))
        if s == 3:
            with Rec() as q:
                for k in range(14): leaf('#ffc928', .13, .034, (0, 0, .015), (0, 1.35, k * 6.28 / 14), .15)
                ball('#6b4022', .085, (0, 0, .02), (1, 1, .45)); ball('#8f5a30', .055, (0, 0, .045), (1, 1, .4))
            q.group(loc=(.05, y, h), rot=(0, .85, 0))
def beet(r, s):
    for y in (-.33, 0, .33):
        for k in range(5 + s): leaf('verde2' if k % 2 else 'verde', [0, .2, .3, .33][s], .05, (j(r, .02), y, .03 + .04 * (s == 3)), (0, 0, k * 6.28 / (5 + s) + r.random() * .3), .5)
        if s >= 2: ball('#f4ead8' if s == 3 else '#d9d0a8', [0, 0, .05, .095][s], (0, y, .02), (1, 1, .9))
def lavender(r, s):
    for y in (-.33, 0, .33):
        for k in range(12):
            a = r.random() * 6.28; b = r.uniform(.02, .11); h = [0, .18, .3, .38][s] * r.uniform(.8, 1.1); p = (b * math.cos(a) * 1.5, y + b * math.sin(a) * 1.5, h)
            tube('#7fa066', [(b * .3 * math.cos(a), y + b * .3 * math.sin(a), 0), p], .009, .006)
            if s >= 2: lathe('mov' if s == 3 else '#a9a5c4', [(0, 0), (.022, .02), (.027, .06), (.018, .11), (0, .14)], (p[0], p[1], p[2] - .02), (math.sin(a) * -.25, math.cos(a) * .25, 0), seg=8)
def pumpkin_obj(r=.15, loc=(0, 0, 0), c='portocaliu'):
    with Rec() as q:
        for k in range(8): ball(c, r * .62, (r * .5 * math.cos(k * .785), r * .5 * math.sin(k * .785), r * .72), (1, 1, 1.12))
        tube('verde2', [(0, 0, r * 1.25), (.01, 0, r * 1.5), (.04, .01, r * 1.68)], r * .12, r * .09)
    return q.group(loc=loc)
def pumpkin(r, s):
    for k in range(9): leaf('verde2' if k % 2 else 'verde', .15 + .03 * s, .085, (j(r, .1), -.4 + .1 * k, 0), (0, .5, r.random() * 6.28), .8)
    if s == 2: 
        for y in (-.2, .22): ball('#e6c04a', .07, (.05, y, .07))
    if s == 3: pumpkin_obj(.15, (.03, -.22, 0)); pumpkin_obj(.13, (.02, .22, 0), '#f59a33')
def potato(r, s):
    for y in (-.33, 0, .33):
        for k in range(8): leaf('verde2' if k % 3 else 'verde', [0, .16, .24, .26][s], .05, (j(r, .06), y + j(r, .05), 0), (0, 0, r.random() * 6.28), .7)
        if s == 2: 
            for k in range(3): ball('alb', .02, (j(r, .08), y + j(r, .08), .25)); 
        if s == 3:
            for k in range(3): ball('#d6a566', .06, (.09 + j(r, .05), y + j(r, .12), .04), (1.2, .95, .8), (0, 0, r.random() * 3))
def bush_crop(fruit, shape, stake, flower='alb'):
    def f(r, s):
        for y in (-.33, 0, .33):
            h = [0, .24, .42, .5][s]
            if stake: tube('lemn3', [(-.02, y, 0), (-.02, y, h + .12)], .014)
            for k in range(10 + 5 * s): z = r.uniform(.06, h); leaf('verde2' if k % 2 else 'verde', .13, .045, (j(r, .05), y + j(r, .05), z), (0, .6, r.random() * 6.28), .7)
            if s == 2: 
                for k in range(4): ball(flower, .02, (.09 + j(r, .03), y + j(r, .09), r.uniform(.15, h)))
            if s == 3:
                for k in range(4): shape(fruit, (.085 + j(r, .035), y - .1 + .065 * k, .12 + (k * .19) % .34), r)
    return f
def tomato(c, p, r): ball(c, .062, p, (1, 1, .88)); 
def chili(c, p, r): lathe(c, [(0, 0), (.026, .02), (.03, .07), (.016, .13), (0, .17)], (p[0], p[1], p[2] + .1), (math.pi + j(r, .3), 0, 0), seg=10)
def strawberry(r, s):
    for y in (-.33, 0, .33):
        for k in range(7): leaf('verde2' if k % 2 else 'verde', .12 + .03 * s, .06, (0, y, 0), (0, .3, k * .9 + r.random() * .3), .8)
        if s == 2:
            for k in range(3): ball('alb', .026, (.1, y + j(r, .1), .12)); 
        if s == 3:
            for k in range(3): p = (.12 + j(r, .03), y - .09 + .09 * k, .1); lathe('#e2323c', [(0, -.075), (.022, -.06), (.045, -.01), (.042, .025), (0, .04)], p, seg=14); leaf('verde3', .04, .02, (p[0], p[1], p[2] + .03), (0, 1.2, 0))
G = dict(grau=wheat, porumb=corn, morcov=carrot, floarea=sunflower, sfecla=beet, levantica=lavender, dovleac=pumpkin, cartof=potato, ardei=bush_crop('rosu', chili, 1), rosie=bush_crop('#e8432f', tomato, 1, 'galben'), capsuna=strawberry)

def soil():
    r = random.Random(4); m = mat('#94623d', .95, coat=0, noise=.12); d = mat('#7d5033', .95, coat=0, noise=.12)
    box(d, (.97, .97, .035), bevel=.03)
    for x in (-.32, 0, .32):
        o = blob(m, [(x + j(r, .008), -.42 + .84 * k / 13, .03, .115, .06, .055 + r.random() * .012) for k in range(14)], .02, 3)

def canopy(c1, c2, r, n, R, z, flat=.8):
    for i in range(n): a = r.random() * 6.28; b = r.uniform(-.5, 1.3); q = R * r.uniform(.42, .6); ball(c1 if i % 3 else c2, q, (R * .72 * math.cos(a) * math.cos(b), R * .72 * math.sin(a) * math.cos(b), z + R * .62 * math.sin(b) * flat))
def trunk(h=.45, r=.075, c='maro'): tube(c, [(0, 0, 0), (.02, .01, h * .5), (-.01, 0, h)], r * 1.25, r * .8); 
def fruit_tree(kind, st):
    """st: 0 mic, 1 mare fără fructe, 2 copt, 3 uscat"""
    r = random.Random(6)
    if kind == 'tufa_zmeura':
        if st == 3:
            for k in range(9): tube('#8d7358', [(0, 0, 0), (j(r, .2), j(r, .2), .25), (j(r, .32), j(r, .32), .42)], .014, .007)
            return
        k = [.62, 1, 1][st]; ball('verde2', .22 * k, (0, 0, .2 * k), (1.1, 1.1, .85)); canopy('verde', '#5a9a38', r, 16, .3 * k, .24 * k)
        if st == 2:
            for i in range(20): a = r.random() * 6.28; b = r.uniform(-.1, 1.2); R = .37; p = (R * math.cos(a) * math.cos(b), R * math.sin(a) * math.cos(b), .24 + R * .85 * math.sin(b)); ball('#e0356a', .038, p, (1, 1, 1.15))
        return
    if st == 3:
        trunk(.5, .07, '#8d7358')
        for k in range(8): a = k * .8; tube('#8d7358', [(0, 0, .4), (.18 * math.cos(a), .18 * math.sin(a), .62), (.34 * math.cos(a + .2), .34 * math.sin(a + .2), .74 + j(r, .1))], .032, .009)
        return
    k = [.6, 1, 1][st]; trunk(.5 * k, .08 * k); g = ('verde', 'verde2') if kind == 'pom_mar' else ('#5f9f3d', '#7fb84a'); canopy(*g, r, 20, .42 * k, .78 * k)
    if st == 2:
        for i in range(13 if kind == 'pom_mar' else 16):
            a = r.uniform(-.6, 2.2); b = r.uniform(-.5, 1.0); R = .52; p = Vector((R * math.cos(a) * math.cos(b), R * math.sin(a) * math.cos(b), .78 + R * .85 * math.sin(b)))
            if kind == 'pom_mar': ball('rosu', .06, p, (1, 1, .92))
            else:
                for q in (-.03, .03): ball('#b5182f', .036, p + Vector((0, q, -.02 * (q > 0)))); 
                tube('verde2', [p + Vector((0, -.03, .02)), p + Vector((0, 0, .08)), p + Vector((0, .03, .02))], .006)
def fir(h=1.25, seed=1, c='#3f7f45', c2='#4f9150'):
    trunk(.3, .07)
    for k in range(4): lathe(c if k % 2 else c2, [(0, .36 * h - .02), (.02, .34 * h), (.2, .13 * h), (.36 - .0, 0), (.3, -.03), (0, .02)], (0, 0, .2 + k * .2 * h), (0, 0, k), seg=14, scale=(1 - k * .2,) * 2 + (1,))
def oak(seed=1, c=('verde', 'verde2'), k=1): r = random.Random(seed); trunk(.42 * k, .09 * k); canopy(*c, r, 20, .44 * k, .75 * k)
def rock(seed=1, k=1):
    r = random.Random(seed)
    for x, y, q in ((0, 0, .27), (.2, .14, .16), (-.17, .19, .14), (.05, -.22, .13)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q * k)
        for v in bm.verts: v.co *= r.uniform(.84, 1.1); v.co.z *= .8
        import kit; kit._add(bm, 'rock', mat('#b3b1ab', .8, coat=0, noise=.1), (x * k, y * k, q * .4 * k), bevel=.02, smooth=False)
    ball(mat('verde3', .9, coat=0), .1 * k, (-.05, 0, .24 * k), (1.3, 1.2, .3))
def pond():
    lathe(mat('#8f6d47', .9, coat=0), [(0, .0), (.44, 0), (.46, .035), (.38, .045), (0, .045)], seg=40); cyl(mat('#6f8f5a', .12), .37, .012, (0, 0, .04), bevel=0, seg=40)
    r = random.Random(3)
    for k in range(9): a = k * .7; tube('verde2', [(.38 * math.cos(a), .38 * math.sin(a), .02), (.4 * math.cos(a), .4 * math.sin(a), .22 + j(r, .07))], .012, .006); (k % 3 == 0) and lathe('maro', [(0, 0), (.022, .01), (.022, .08), (0, .09)], (.4 * math.cos(a), .4 * math.sin(a), .22), seg=10)
    for x, y in ((.1, .1), (-.12, -.05)): cyl('verde3', .075, .008, (x, y, .053), bevel=.002)
def shrub(): r = random.Random(9); canopy('#5a9a38', 'verde', r, 14, .3, .2); [ball('#f7e08a', .022, (.33 * math.cos(k), .33 * math.sin(k), .3 + .1 * math.sin(k * 3))) for k in range(8)]
OBST = dict(copac=lambda: oak(3), tufis=shrub, piatra=rock, balta=pond)
