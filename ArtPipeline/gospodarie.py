"""Construcțiile refăcute: proporții de poveste, grosimi generoase, țigle și scânduri strâmbe, lucruri adunate în jur."""
from kit import *
from teren import slabs
from lanuri import tufa
TIGLA = ('#dd5c3b', '#cb4b30', '#ea7449', '#b9412c', '#d8683f')
def lemn(c='#c9803f', g='y'): return mat(c, .75, grain=g, brush=.03, edge=.7)
def tigle(w, d, h, z, over=.24, step=.235, tw=.27, seed=1, cols=TIGLA, th=.085):
    """Acoperiș în două ape, coama pe y, din țigle groase, puțin strâmbe."""
    r = random.Random(seed); a = math.atan2(h, w / 2); L = math.hypot(h, w / 2) + over; n = round(L / step); D = d + 2 * over; m = round(D / tw); W = D / m
    for s in (1, -1):
        box(lemn('#8a5230'), (L, D * .97, .04), (s * (L / 2) * math.cos(a), 0, z + h - L / 2 * math.sin(a) - .02), (0, s * a, 0), .01)
        for i in range(n):
            t = (i + .5) * L / n
            for k in range(m + i % 2): y = -D / 2 + (k + (.5 if i % 2 == 0 else 0)) * W; ww = W * (.94 if 0 < k < m or i % 2 == 0 else .47); y += (W * .25 if i % 2 and k == 0 else -W * .25 if i % 2 and k == m else 0); box(mat(r.choice(cols), .7, brush=.035, edge=.6), (L / n * 1.32, ww, th), (s * t * math.cos(a), y, z + h - t * math.sin(a) + .045), (r.uniform(-.035, .035), s * a - s * .13 + r.uniform(-.03, .03), r.uniform(-.045, .045)), .034, 4)
    for k in range(round(D / .3)): cyl(mat(r.choice(cols[:3]), .7, brush=.035), .085, .32, (0, -D / 2 + k * D / round(D / .3) - .01, z + h + .045), (-math.pi / 2 + .05, 0, r.uniform(-.05, .05)), r2=.1, bevel=.025)
def fereastra(face, u, z, d, w=.3, h=.34, c='#2f7fd0', flori=True, seed=1):
    r = random.Random(seed)
    with Rec() as q:
        fr = lemn('#fff3dc', 'z'); box(mat('#6fc3e6', .1, edge=0), (.05, w, h), bevel=.01); box(mat('#d8f3fb', .1, edge=0, glow=.12), (.056, w * .28, h * .6), (0, -w * .16, h * .3), (.5, 0, 0), .01)
        for s in (1, -1): box(fr, (.09, .065, h + .1), (0, s * (w / 2 + .015), -.05), (s * .015, 0, 0), .02); box(lemn(c, 'z'), (.055, w * .56, h + .08), (.03, s * (w * .82 + .06), -.04), (s * r.uniform(.0, .05), 0, s * -.22), .02); [box(mat(tone(c, .1)), (.075, w * .4, .035), (.03 + .015, s * (w * .82 + .06), h * k), (0, 0, s * -.22), .012) for k in (.2, .5, .8)]
        box(fr, (.1, w + .16, .07), (0, 0, h - .01), (.02, 0, 0), .02); box(fr, (.13, w + .18, .065), (.01, 0, -.075), bevel=.02); box(fr, (.075, .035, h), bevel=.01); box(fr, (.075, w, .035), (0, 0, h * .48), bevel=.01)
        if flori:
            box(lemn('#b06a35'), (.16, w + .1, .12), (.11, 0, -.17), bevel=.025); V = dict(VEG, glow=.12)
            for k in range(26): leaf(mat(('#5f9a2a', '#86c03a', '#a3d650')[k % 3], **V), .13, .035, (.11 + r.uniform(-.04, .05), r.uniform(-.5, .5) * w, -.06), (r.uniform(-.8, .8), r.uniform(.1, .9), r.uniform(-1, 1)), .5, 4)
            for k in range(9): p = (.15 + r.uniform(-.04, .05), (k - 4) * w * .13, .005 + r.uniform(-.03, .04)); [ball(mat(('#ee3f38', '#ff8fae', '#ffd23a')[k % 3], **V), .03, (p[0], p[1] + .026 * math.cos(a), p[2] + .026 * math.sin(a)), (.8, 1, 1), seg=10) for a in (0, 2.1, 4.2)]
    g = q.group(loc=(d, u, z) if face == 'x' else (u, d, z)); g.rotation_euler = (0, 0, 0 if face == 'x' else math.pi / 2)
def usa(face, u, d, w=.42, h=.68, c='#2f7fd0', z=.06):
    with Rec() as q:
        f = lemn('#fff3dc', 'z'); [box(lemn(tone(c, .03 * (k % 2)), 'z'), (.07, w / 4 * .97, h - .02 * (k in (0, 3))), (0, (k - 1.5) * w / 4, 0), (.01 * (-1) ** k, 0, 0), .018) for k in range(4)]; [box(lemn(tone(c, -.12)), (.1, w * .9, .075), (0, 0, h * k), (.02, 0, 0), .018) for k in (.17, .7)]
        for s in (1, -1): box(f, (.12, .085, h + .06), (0, s * (w / 2 + .04), -.01), (s * .02, 0, 0), .025)
        box(f, (.14, w + .24, .1), (0, 0, h + .01), (-.02, 0, 0), .03); ball(mat('#ffc52e', .3, .6), .035, (.07, w * .33, h * .46)); box(mat('#9fd8ee', .1, edge=0), (.085, .15, .14), (0, 0, h * .76), (math.pi / 4, 0, 0), .02)
    g = q.group(loc=(d, u, z) if face == 'x' else (u, d, z)); g.rotation_euler = (0, 0, 0 if face == 'x' else math.pi / 2)
def butoi(x, y, z=0, r=.16, h=.36, plin=None, seed=1):
    q = random.Random(seed); n = 11
    for k in range(n): a = k * 6.283 / n; R = r * .93; tube(lemn(('#c9803f', '#b86f33', '#d79452')[k % 3], 'z'), [(x + R * .86 * math.cos(a), y + R * .86 * math.sin(a), z), (x + R * 1.02 * math.cos(a), y + R * 1.02 * math.sin(a), z + h / 2), (x + R * .86 * math.cos(a), y + R * .86 * math.sin(a), z + h)], r * .29, r * .29)
    [cyl(mat('#7f8790', .5, .5), r * 1.13, .045, (x, y, z + h * t - .02), bevel=.012) for t in (.2, .78)]; cyl(mat(plin or '#8a5230'), r * .86, .03, (x, y, z + h * .93))
def sac(x, y, z=0, r=.15, c='#eed3a0', fill='#fff6e2', a=0):
    with Rec() as q: blob(mat(c, .85, brush=.045), [(0, 0, r * .75, r * 1.05, r * .95, r * .8), (.02, 0, r * 1.5, r * .8, r * .8, r * .55)], .02, 5); lathe(mat(tone(c, .04), .85), [(r * .55, 0), (r * .8, r * .25), (r * .72, r * .34), (r * .5, r * .12)], (.02, 0, r * 1.85), seg=20); ball(mat(fill, .8), r * .62, (.02, 0, r * 1.98), (1, 1, .55)); tube('#b9793a', [(r * .75 * math.cos(k * 1.0472) + .02, r * .75 * math.sin(k * 1.0472), r * 1.82) for k in range(7)], .013)
    q.group(loc=(x, y, z), rot=(.05, 0, a))
def ladita(x, y, z=0, s=.36, ce=None, a=0, seed=1):
    r = random.Random(seed)
    with Rec() as q:
        for t in range(2):
            for k in (1, -1): box(lemn('#dba05c', 'y'), (.04, s, s * .24), (k * s * .48, 0, .02 + t * s * .28), (r.uniform(-.03, .03), 0, 0), .014); box(lemn('#d0924e', 'x'), (s, .04, s * .24), (0, k * s * .48, .02 + t * s * .28), (0, r.uniform(-.03, .03), 0), .014)
        [box(lemn('#a8662f', 'z'), (.06, .06, s * .6), (i * s * .46, k * s * .46, 0), bevel=.014) for i in (1, -1) for k in (1, -1)]; box('#8a5230', (s * .9, s * .9, .1), (0, 0, .02))
        ce and ce(r, s)
    q.group(loc=(x, y, z), rot=(0, 0, a))
def mormane(c, q=.075, n=3):
    def f(r, s):
        for i in range(n):
            for k in range(n): p = ((i - (n - 1) / 2) * s * .3 + r.uniform(-.01, .01), (k - (n - 1) / 2) * s * .3 + r.uniform(-.01, .01), s * .56 + r.uniform(0, .03)); ball(mat(c, .4, ao=.4), q, p, (1, 1, .95)); leaf(mat('#6cae2f', glow=.1, **VEG), .07, .025, (p[0], p[1], p[2] + q * .85), (r.uniform(-1, 1), .9, r.random() * 6), .3, 4)
        ball(mat(c, .4), q, (0, 0, s * .74)); leaf(mat('#6cae2f', glow=.1, **VEG), .07, .025, (0, 0, s * .74 + q * .85), (0, .9, 0), .3, 4)
    return f
def busteni(x, y, z=0, n=3, L=.55, a=0, q=.085):
    r = random.Random(3)
    with Rec() as g:
        for i in range(n):
            for k in range(n - i): p = (0, (k - (n - i - 1) / 2) * q * 2, q + i * q * 1.75); cyl(lemn('#a5652f', 'x'), q * r.uniform(.92, 1.03), L, (-L / 2 + r.uniform(-.03, .03), p[1], p[2]), (0, math.pi / 2, 0), bevel=.014, seg=14); [cyl(mat(c, .8, edge=0, ao=.2), q * w, .012 + e, (L / 2 - .01 + r.uniform(-.0, .01), p[1], p[2]), (0, math.pi / 2, 0), bevel=.003, seg=16) for c, w, e in (('#f0c486', .84, .02), ('#d79b56', .55, .024), ('#f0c486', .38, .028))]
    g.group(loc=(x, y, z), rot=(0, 0, a))
def flacara(x, y, z, k=1): [lathe(mat(c, glow=g, **VEG), [(0, 0), (q * k, q * .7 * k), (q * .75 * k, q * 1.8 * k), (0, q * 3.4 * k)], (x + .02 * i, y + dy * k, z), seg=14) for i, (c, q, g, dy) in enumerate((('#ff6a14', .1, 1.0, 0), ('#ff7f1c', .07, 1.0, .09), ('#ff7f1c', .065, 1.0, -.09), ('#ffb52b', .07, 1.2, .01), ('#ffe98f', .042, 1.4, 0)))]

def casa():
    pl = mat('#fff1d6', .85, brush=.012, ao=.16, glow=.1); al = '#2f7fd0'
    with Rec() as q:
        box(pl, (2.0, 2.0, 1.12), (0, 0, .02), bevel=.07); poly(pl, [(-1.0, 0), (1.0, 0), (0, 1.12)], 1.96, (0, 0, 1.1), bevel=.02); box(mat(al, .7, brush=.045), (2.07, 2.07, .2), (0, 0, .0), bevel=.05); box(mat(tone(al, .12, 0, -.2), .7), (2.05, 2.05, .035), (0, 0, .22), bevel=.015)
        for x in (-.99, .99): box(lemn('#c9803f', 'z'), (.13, .13, 1.1), (x, 1.0, .05), bevel=.035)
        box(lemn('#c9803f', 'x'), (2.12, .1, .12), (0, 1.0, 1.1), bevel=.03); [box(lemn('#c9803f', 'z'), (.09, .07, .62), (s * .42, 1.0, 1.2), (0, s * -.55, 0), .025) for s in (1, -1)]
        tigle(2.12, 2.0, 1.2, 1.14)
        for s in (1, -1): box(lemn('#e0a05a', 'x'), (1.95, .09, .17), (s * .69, 1.27, 1.73 - .04), (0, s * .846, 0), .03)     # pazia
        rh = lemn('#e0a05a', 'z'); box(rh, (.17, .08, .3), (0, 1.29, 2.28), bevel=.03); ball(mat('#ffc52e', .3, .6), .06, (0, 1.29, 2.62))
        with Rec() as c: [box(mat(random.Random(k).choice(('#c9684a', '#b9563c', '#d97f5c')), .8), (.27 * .98, .27 * .98, .105), (0, 0, k * .1), (0, 0, .05 * (-1) ** k), .025) for k in range(7)]; box(mat('#d8c8ae', .8), (.36, .36, .09), (0, 0, .7), bevel=.03); [cyl(mat('#a8503a'), .07, .12, (0, s * .08, .78), bevel=.02) for s in (1, -1)]
        c.group(loc=(-.42, -.5, 1.66), rot=(0, .03, 0))
        # pridvor
        box(lemn('#d99a55'), (.78, 1.9, .14), (1.36, 0, .02), bevel=.035)
        for y in (-.88, -.3, .3, .88): tube(lemn('#d99a55', 'z'), [(1.62, y, .14), (1.63, y, .5), (1.62, y, .92)], .06, .05); [box(lemn('#b9763a'), (.15, .15, .07), (1.62, y, z), bevel=.02) for z in (.15, .86)]
        for y in (-.59, .59): box(lemn(al), (.075, .56, .07), (1.63, y, .48), bevel=.02); [box(lemn(al, 'z'), (.05, .085, .32), (1.63, y + k * .14, .16), (.03 * k, 0, 0), .018) for k in (-1.5, -.5, .5, 1.5)]
        r = random.Random(7); n = 4
        for i in range(n): [box(mat(r.choice(TIGLA), .7, brush=.035, edge=.6), (.31, .268, .085), (1.86 - i * .215, -1.1 + (k + (.5 if i % 2 == 0 else .28)) * .27, .93 + i * .085), (r.uniform(-.03, .03), .33, r.uniform(-.04, .04)), .034, 4) for k in range(8)]
        box(lemn('#8a5230'), (.1, 2.1, .1), (1.66, 0, .88), bevel=.02); usa('x', 0, 1.03, z=.15); [fereastra('x', s * .66, .5, 1.02, .27, .32, flori=False, seed=s + 3) for s in (1, -1)]; fereastra('y', -.5, .48, 1.03, .34, .4, seed=1); fereastra('y', .5, .48, 1.03, .34, .4, seed=2); fereastra('y', 0, 1.36, 1.01, .24, .27, flori=False)
        [rhombi(c, .0 + x, 1.03, z) for c, x, z in (('#e0412f', -.0, .62), ('#ffc52e', 0, .78), ('#e0412f', 0, .94))]
    def bend(p): t = min(1, max(0, p.z / 1.1)); k = 1 + .045 * math.sin(math.pi * t) + (.03 * (p.z - 1.1) if p.z > 1.1 else 0); return (p.x * k + .03 * p.z * p.z * .3, p.y * k - .025 * p.z, p.z - (.07 * math.cos(p.y * 1.2) if p.z > 1.6 else 0) * (1 - min(1, abs(p.x))))
    warp(q.o, bend, .24, .02, 3)
    slabs([(1.98, .02, .2), (2.3, .12, .16), (2.55, -.06, .19), (1.95, -.42, .12), (2.0, .44, .13)], 2); tufa(1.22, 1.22, .24, 3, flori='#ff8fae'); tufa(.72, 1.38, .2, 4, flori='#ffffff', n=420); tufa(-.95, 1.3, .27, 5); tufa(1.75, -1.18, .22, 6, flori='#ffd23a', n=420); butoi(-.35, 1.36, 0, .16, .36, '#5fb8dc'); 
def rhombi(c, u, d, z, s=.085): box(mat(c, .7), (s, .03, s), (u, d, z), (0, math.pi / 4, 0), .012)
def abur(x, y, z, n=5):
    """Rotocoale moi de abur, tot mai mari spre vârf."""
    q = Nodes('abur'); f = q.new('LayerWeight'); f.inputs['Blend'].default_value = .5; e = q.new('Math', operation='POWER'); q.put(e.inputs[0], q.rng(f.outputs['Facing'], .05, .8, .5, 0)); e.inputs[1].default_value = 1.6; q.put(q.b.inputs['Alpha'], e.outputs[0]); q.b.inputs['Base Color'].default_value = (1, .98, .94, 1); q.b.inputs['Emission Color'].default_value = (1, .97, .92, 1); q.b.inputs['Emission Strength'].default_value = .5; m = q.m; r = random.Random(2)
    for k in range(n):
        q = .1 + .04 * k; [ball(m, q * r.uniform(.6, 1), (x + .1 * math.sin(k * 1.3) + r.uniform(-q, q) * .6, y + .06 * k + r.uniform(-q, q) * .6, z + .2 * k + r.uniform(-q, q) * .4)) for _ in range(5)]
def cuptor():
    cl = mat('#eab07a', .85, brush=.025, ao=.55)
    with Rec() as q:
        blob(cl, [(-.1, 0, .3, .72, .7, .36), (-.12, 0, .55, .62, .6, .42), (.22, 0, .42, .5, .46, .36), (-.4, -.1, .9, .22, .22, .36)], .03, 6)
        for k in range(9): a = -.25 + k * (math.pi + .5) / 8; box(mat(('#c9563a', '#dd7450', '#b9482f')[k % 3], .8), (.24, .15, .15), (.66, .36 * math.cos(a), .3 + .36 * math.sin(a) - .07), (a - math.pi / 2, 0, 0), .03)   # arc de cărămidă
        o = cyl(mat('#4a1c10', .9, glow=.0, edge=0), .3, .1, (.62, 0, .34), (0, math.pi / 2, 0), bevel=.01); ball(mat('#ff7a1c', glow=.75, **VEG), .24, (.66, 0, .22), (.2, 1, .6)); flacara(.72, 0, .12, 1.25); box(mat('#c9b99c', .85), (.34, .86, .13), (.76, 0, .0), bevel=.04)
        with Rec() as c: [cyl(mat(('#d9956a', '#c97f55')[k % 2], .85), .16 - .008 * k, .1, (0, 0, k * .09), bevel=.025) for k in range(5)]; lathe(mat('#cb4b30', .7), [(0, .14), (.06, .12), (.24, 0), (.22, -.03), (0, 0)], (0, 0, .58), seg=22); [cyl('#8a5230', .02, .12, (.1 * math.cos(a), .1 * math.sin(a), .46)) for a in (0, 1.57, 3.14, 4.71)]
        c.group(loc=(-.42, -.1, 1.08), rot=(.03, -.04, 0))
        for k in range(7):   # brâu pictat, pe burta cuptorului
            a = -.9 + k * .38 + .3; R = .735; p = Vector((-.1 + R * math.cos(a + .55) * .97, R * .97 * math.sin(a + .55), .56)); d = box(mat(('#2f7fd0', '#d83a2c')[k % 2], .7), (.05, .13, .13), p, bevel=.015); d.rotation_euler = (Matrix.Rotation(a + .55, 3, 'Z') @ Matrix.Rotation(-.35, 3, 'Y') @ Matrix.Rotation(math.pi / 4, 3, 'X')).to_euler()
    warp(q.o, lambda p: p, .3, .035, 5); abur(-.42, -.1, 1.9)
    r = random.Random(2)
    with Rec() as t:   # masa cu pâini
        [box(lemn(('#d99a55', '#c98a45', '#e0a866')[k], 'y'), (.2, .98, .075), (-.2 + .2 * k, 0, .36), (.0, 0, r.uniform(-.02, .02)), .022) for k in range(3)]; [tube(lemn('#a5652f', 'z'), [(a * .22, b * .4, .37), (a * .27, b * .44, 0)], .045, .04) for a in (1, -1) for b in (1, -1)]
        for k in range(3): p = (.02 - .06 * (k % 2), -.3 + .3 * k, .5); ball(mat('#d98a33', .55, brush=.06), .155, p, (1.15, .86, .72)); ball(mat('#f0b45e', .55), .13, (p[0], p[1], p[2] + .035), (1.12, .8, .68)); [tube(mat('#fff0cf', .7), [(p[0] + e + .035, p[1] + e - .05, p[2] + .115), (p[0] + e, p[1] + e, p[2] + .135), (p[0] + e - .035, p[1] + e + .05, p[2] + .115)], .014, .011) for e in (-.055, .0, .055)]
    t.group(loc=(.62, .98, 0), rot=(0, 0, -.12)); busteni(-.35, .98, 0, 3, .6, .25, .09); sac(.1, -.86, 0, .16, a=.3); sac(.42, -.92, 0, .13, '#e3bd83'); tube(lemn('#c98a45', 'z'), [(1.02, -.78, 0), (.62, -.74, 1.2)], .032); box(lemn('#e0a866', 'z'), (.045, .3, .34), (.6, -.74, 1.14), (0, -.32, 0), .03); slabs([(1.15, .1, .2), (1.35, -.35, .16), (1.42, .36, .15), (1.05, -.5, .13), (1.7, .05, .15)], 5, ('#d8a878', '#c98f62', '#dfb58a')); tufa(-.95, .75, .24, 8, flori='#ffd23a', n=420)
def camion():
    b = mat('#38a6d0', .68, brush=.06, edge=1.0, ao=.8); cr = mat('#fff3dc', .72, brush=.03, edge=.6); r = random.Random(4)
    with Rec() as q:
        for x in (.68, -.62):
            for s in (1, -1): cyl(mat('#4b4038', .85, brush=.04), .27, .19, (x, s * .46 - .095, .27), (-math.pi / 2, 0, 0), bevel=.06); cyl(cr, .155, .215, (x, s * .46 - .1075, .27), (-math.pi / 2, 0, 0), bevel=.03); cyl(mat('#e0412f', .5), .075, .245, (x, s * .46 - .1225, .27), (-math.pi / 2, 0, 0), bevel=.02)
        box('#5d4a3d', (2.0, .66, .14), (0, 0, .26), bevel=.04)
        def volum(c, sx, sy, sz, at, tx=1, ty=1, lean=0, bv=.12):   # cutie moale, mai îngustă sus
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts: t = v.co.z + .5; v.co = Vector((v.co.x * sx * (1 + (tx - 1) * t) + lean * t, v.co.y * sy * (1 + (ty - 1) * t), t * sz))
            import kit; return kit._add(bm, 'volum', c, at, bevel=bv, seg=6)
        gl = mat('#a9e2f5', .12, edge=0, ao=.2, brush=0, glow=.06); hi = mat('#ffffff', .3, glow=.3, edge=0, ao=0, brush=0)
        volum(b, .74, .92, .44, (.3, 0, .36), 1, .97); volum(b, .66, .84, .4, (.29, 0, .74), .84, .86, -.02, .09); volum(cr, .7, .84, .15, (.265, 0, 1.1), .82, .84, 0, .07)       # caroserie, cabină, acoperiș crem
        volum(b, .62, .74, .36, (.86, 0, .38), .94, .84, 0, .14); volum(cr, .1, .5, .24, (1.14, 0, .4), 1, .9, 0, .045)                                                          # capotă și mască
        with Rec() as w: box(cr, (.05, .68, .3), bevel=.03); box(gl, (.075, .59, .22), (0, 0, .04), bevel=.035); [box(hi, (.08, .045, .2), (0, y, .05), (.45, 0, 0), .015) for y in (-.14, -.05)]
        w.group(loc=(.605, 0, .785), rot=(0, -.16, 0))
        for s in (1, -1):
            with Rec() as w: box(cr, (.42, .05, .3), bevel=.03); box(gl, (.33, .075, .22), (0, 0, .04), bevel=.035); box(hi, (.04, .08, .19), (.05, 0, .055), (0, .45, 0), .015)
            w.group(loc=(.28, s * .408, .785), rot=(s * .14, 0, 0)); box(mat('#2f86ab', .5), (.5, .03, .02), (.28, s * .462, .62), bevel=.006); box(cr, (.12, .04, .035), (.14, s * .47, .66), bevel=.012)
        for s in (1, -1): blob(b, [(.68, s * .47, .42, .34, .13, .2), (.4, s * .47, .34, .16, .11, .12), (.96, s * .47, .36, .14, .11, .13)], .02, 4); ball(cr, .115, (1.12, s * .33, .6), (.8, 1, 1)); ball(mat('#ffe9a0', .15, glow=.35, edge=0),   .085, (1.165, s * .33, .6), (.75, 1, 1))
        box(mat('#d9dfe2', .3, .6), (.11, .94, .12), (1.11, 0, .25), bevel=.05); [box(mat('#d9dfe2', .3, .6), (.3, .07, .07), (1.02, s * .24, .27), bevel=.02) for s in (1, -1)]; [box(mat('#d9dfe2', .3, .6), (.05, .36, .032), (1.185, 0, .43 + .06 * k), bevel=.014) for k in range(3)]; tube(mat('#e0412f', .5), [(.95, 0, .75), (1.06, 0, .77)], .03)
        [box(lemn(('#d99a55', '#c98a45')[k % 2], 'x'), (1.18, .185, .07), (-.5, (k - 2) * .19, .42), bevel=.02) for k in range(5)]
        for z in (.52, .7):
            for s in (1, -1): box(lemn('#e0a866' if z < .6 else '#d0924e', 'x'), (1.2, .07, .145), (-.5, s * .47, z), (0, r.uniform(-.015, .015), 0), .022)
            for x in (-1.08, .08): box(lemn('#e0a866', 'y'), (.07, .96, .145), (x, 0, z), (r.uniform(-.015, .015), 0, 0), .022)
        [box(lemn('#a5652f', 'z'), (.085, .085, .42), (x, s * .485, .46), bevel=.02) for x in (-1.0, -.5, 0) for s in (1, -1)]
    warp(q.o, lambda p: p, .3, .022, 9)
    for k in range(34): x0, s, a, q = r.choice((.68, -.62)), r.choice((1, -1)), r.random() * 6.3, r.uniform(.17, .23); ball(mat(('#b98352', '#a87246')[k % 2], .95), r.uniform(.012, .034), (x0 + q * math.cos(a), s * .558, .27 + q * math.sin(a)), (1, .2, 1), seg=8)      # stropi de noroi
    ladita(-.22, .22, .5, .4, mormane('#e8352c', .08)); ladita(-.22, -.22, .5, .4, mormane('#ff9a26', .08), .05); ladita(-.72, .2, .5, .42, mormane('#a5d146', .082), -.05); sac(-.74, -.2, .5, .19, fill='#ffd447')
def gardut(x, y, L, a=0, seed=1):
    """Gard scund de scânduri cu vârf rotunjit, vopsit alb-crem; `a` este direcția."""
    r = random.Random(seed); n = max(2, round(L / .23))
    with Rec() as q:
        for z in (.13, .31): box(lemn('#e8d3a8', 'x'), (L, .05, .075), (0, 0, z), (0, r.uniform(-.015, .015), 0), .018)
        for k in range(n): h = .5 + r.uniform(-.02, .03); poly(lemn('#fff0d0', 'z'), [(-.07, 0), (.07, 0), (.07, h - .07), (.035, h - .015), (0, h), (-.035, h - .015), (-.07, h - .07)], .055, (-L / 2 + (k + .5) * L / n, .045, 0), (r.uniform(-.05, .05), r.uniform(-.05, .05), 0), .02)
    q.group(loc=(x, y, 0), rot=(0, 0, a))
