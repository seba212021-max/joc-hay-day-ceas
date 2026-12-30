"""Icoanele din meniuri: ce era subțire sau colțuros în `icons` este refăcut aici, gros și rotunjit. Fața este spre +x."""
from icons import *
from icons import I as _I
from cladiri import *
from lanuri import foaie, V, _dovleac
import cladiri as C_
I = dict(_I)
def ic(f): I[f.__name__.rstrip('_')] = f; return f
def maner(L=1.0, r=.075, c='#c9803f', a=0): tube(lemn(c, 'z'), [(0, 0, 0), (.0, .02, L * .5), (0, 0, L)], r * 1.1, r); ball(lemn(tone(c, -.08)), r * 1.3, (0, 0, .0), (1, 1, .8))
FIER = lambda: mat('#c3ccd4', .3, .55, brush=.04, edge=1.0)
def placa(pts, h, c, rot=(0, 0, 0), loc=(0, 0, 0), bevel=.05):
    """Contur plin în planul y–z, gros spre +x."""
    with Rec() as q: poly(c, pts, h, bevel=bevel)
    q.group(loc=loc, rot=(rot[0], rot[1], rot[2] + math.pi / 2)); return q
@ic
def grau():
    r = random.Random(1)
    for k in range(13):
        a = (k - 6) * .1; y = math.sin(a) * 1.0; x = .05 * ((k * 5) % 3 - 1); tube(V('#e0b040'), [(x, -y * .35, 0), (x, y * .12, .4), (x, y, .92)], .02); d = Vector((0, math.sin(a), 1)).normalized()
        for i in range(7):
            for s in (1, -1, 0): p = Vector((x, y, .9)) + d * i * .055; ball(mat(('#ffd23f', '#f5b92c', '#ffe27a')[(i + s) % 3], .6, glow=.1), .05, p + Vector((.035 * (s == 0), s * .04 * math.cos(a), 0)), (.8, .8, 1.35), (-a + s * -.45, 0, 0), seg=10)
        tube(V('#ffe27a'), [Vector((x, y, .9)) + d * .34, Vector((x, y, .9)) + d * .5], .026, .014)
    for z in (.36, .43): tube(mat(ROSU, .7), [(.17 * math.cos(a), .2 * math.sin(a), z) for a in [k * .5236 for k in range(13)]], .035)
    [ball(mat(ROSU, .7), .09, (.2, s * .1, .4), (.6, 1.2, .8), (s * .4, 0, 0)) for s in (1, -1)]
@ic
def floarea():
    with Rec() as q:
        P = [proto(lambda c=c: foaie(mat(c, .7, glow=.14), .4, .13, (0, 0, 0), (0, 0, 0), .15, 7)) for c in ('#ffc21f', '#ffd84a', '#f5a814')]
        for k in range(32): a = k * 6.283 / 32 * 2 if False else k * .19635; inst(P[k % 3], [((.3 * math.cos(a), .3 * math.sin(a), .02 * (k % 2)), 1 if k % 2 else .88, tuple(Vector((math.cos(a), math.sin(a), .28 + .2 * (k % 2))).to_track_quat('Z', 'X').to_euler()))])
        ball(mat('#7a4420', .85), .36, (0, 0, .03), (1, 1, .38)); [ball(mat(('#5a2f14', '#94582a', '#b87436')[min(2, int(q_ * 3))], .8), .036, (.33 * q_ * math.cos(k * 2.4), .33 * q_ * math.sin(k * 2.4), .165 - .09 * q_ ** 2), seg=8) for k, q_ in enumerate([math.sqrt(i / 90) for i in range(90)])]
    q.group(loc=(0, 0, .75), rot=(0, 1.15, 0)); tube(V('#6fa92f'), [(-.1, 0, .7), (-.1, .02, 0)], .06); [foaie(V('#86c03a'), .45, .17, (-.05, 0, .2), (0, 1.0, a), .6, 7) for a in (.3, 2.8)]
@ic
def dovleac(): _dovleac()
@ic
def lapte():
    m = mat('#dfe8ec', .3, .4, brush=.03, edge=.9); lathe(m, [(0, 0), (.3, 0), (.33, .06), (.32, .55), (.19, .74), (.19, .86), (.26, .9), (.25, .97), (0, .97)], seg=34); ball(mat('#ffffff', .4, glow=.15), .22, (0, 0, .96), (1, 1, .35)); lathe(mat(ALBAS, .6), [(.3, 0), (.345, 0), (.345, .16), (.3, .16)], (0, 0, .24), seg=34); [tube(m, [(0, s * .31, .55), (0, s * .45, .72), (0, s * .2, .84)], .035) for s in (1, -1)]; ball(mat('#ffffff', .4, glow=.12), .1, (.33, 0, .32), (.3, 1, 1.2))
@ic
def lapte_capra():
    c = mat('#d98a5a', .7, brush=.05, edge=.9); lathe(c, [(0, 0), (.24, 0), (.36, .22), (.33, .48), (.2, .66), (.22, .8), (.27, .88), (.22, .88), (.17, .8), (0, .74)], seg=34); tube(c, [(0, .22, .78), (0, .5, .66), (0, .34, .32)], .055); ball(mat('#ffffff', .4, glow=.15), .2, (0, 0, .83), (1, 1, .3)); [ball(mat(ALB, .7), .055, (.335 * math.cos(a), .335 * math.sin(a), .4), (.7, .7, 1)) for a in [k * .5236 for k in range(12)]]; [lathe(mat(ALB, .7), [(.3, 0), (.372, 0), (.36, .03), (.3, .03)], (0, 0, .24), seg=34)]
@ic
def lana():
    m = mat('#fff8ea', .9, ao=.6, brush=.04, glow=.05); ball(m, .42, (0, 0, .42)); [tube(mat(('#fffdf4', '#f1e2c4')[k % 2], .9), [Matrix.Rotation(b, 3, 'X') @ Matrix.Rotation(c, 3, 'Z') @ Vector((.4 * math.cos(a), .4 * math.sin(a), .1 * (k % 3 - 1))) * 1.03 + Vector((0, 0, .42)) for a in [i * .3491 for i in range(19)]], .045, seg=7) for k, (b, c) in enumerate(((.3, 0), (.6, .4), (.95, .2), (1.3, 0), (1.65, .5), (2.0, .1), (2.35, .7), (2.7, 1.1)))]; tube(m, [(.2, .3, .1), (.35, .5, .04), (.2, .72, .05), (.45, .8, .04)], .04)
def _branza(c, gauri, cr=None, puncte=None):
    m = mat(c, .5, brush=.04, ao=.4, glow=.05); poly(m, [(-.5, 0), (.5, 0), (.5, .1), (-.5, .62)], .62, bevel=.05) if False else None
    with Rec() as q:
        bm = bmesh.new(); A = [bm.verts.new(p) for p in ((.62, -.02, 0), (.62, .02, 0), (-.42, .48, 0), (-.42, -.48, 0), (.62, -.02, .52), (.62, .02, .52), (-.42, .48, .52), (-.42, -.48, .52))]; [bm.faces.new([A[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; import kit; kit._add(bm, 'felie', m, bevel=.05, seg=4)
        box(mat(cr or tone(c, -.12), .6), (.1, .98, .54), (-.45, 0, -.01), bevel=.05)
        for x, z, r_ in gauri: y = .02 + (.62 - x) * .4423 + .01; ball(mat(tone(c, -.22), .7, edge=0), r_, (x, y, z), (1, .22, 1), (0, 0, -.416))
        for x, y, r_ in ((.1, .0, .08), (-.2, .2, .1), (-.22, -.2, .07)): ball(mat(tone(c, -.2), .7, edge=0), r_, (x, y, .525), (1, 1, .15))
        if puncte: r = random.Random(1); [ball(mat(puncte, .4), .032, (x_, r.uniform(-.42, .42) * (.62 - x_) / 1.04, .53)) for x_ in [r.uniform(-.38, .35) for _ in range(22)]]; [ball(mat(puncte, .4), .03, (x_, .02 + (.62 - x_) * .4423, r.uniform(.06, .46))) for x_ in [r.uniform(-.38, .5) for _ in range(12)]]
    q.group(rot=(0, 0, .75))
I['branza'] = lambda: _branza('#ffc93a', ((.2, .3, .1), (-.12, .2, .075), (-.2, .38, .06), (.42, .16, .05)), '#e8632a')
I['branza_iute'] = lambda: _branza('#ffd98a', (), '#d8332c', '#e3261c')
@ic
def telemea(): m = mat('#fffaf0', .55, brush=.03, ao=.45, glow=.06); cyl(lemn('#d99a55'), .55, .07, (0, 0, 0), bevel=.03); [box(m, (.36, .36, .26), (x, y, z), (0, 0, a), .05) for x, y, z, a in ((.1, -.2, .07, .1), (-.02, .22, .07, -.15), (.04, 0, .33, .3))]; [foaie(V('#6fa92f'), .24, .08, (.3, .2, .1), (0, .9, a), .5, 5) for a in (0, .8, -.7)]
def _oala(c, plin, f=None):
    lathe(mat(c, .55, brush=.05, edge=.9), [(0, 0), (.27, 0), (.38, .18), (.36, .42), (.4, .47), (.38, .52), (.32, .5), (0, .44)], seg=34); ball(mat(plin, .5, glow=.12, ao=.4), .33, (0, 0, .5), (1, 1, .36)); [ball(mat(ALB, .7), .05, (.375 * math.cos(a), .375 * math.sin(a), .27), (.6, .6, 1)) for a in [k * .5236 for k in range(12)]]; f and f()
I['smantana'] = lambda: _oala(ALBAS, '#fffdf4', lambda: (lathe(mat('#fffdf4', .5, glow=.12), [(0, .2), (.05, .13), (.18, 0), (0, 0)], (0, 0, .59), seg=20), tube(lemn('#d99a55'), [(-.05, .15, .55), (-.15, .5, .95)], .04, .05)))
I['iaurt'] = lambda: _oala('#f08fa8', '#fff6f2', lambda: [ball(mat('#d8264a', .35), .075, (.15 * math.cos(a), .15 * math.sin(a), .63)) for a in (0, 2.1, 4.2)])
@ic
def paine_cartofi(): c = mat('#c98a4a', .75, brush=.06); ball(c, .5, (0, 0, .3), (1, 1.05, .68)); ball(mat('#fff3dc', .9), .46, (0, 0, .36), (1, 1.05, .66)); [tube(mat('#a5652f', .8), [(-.3 + .0 * k, (k - 1.5) * .2, .56), (0, (k - 1.5) * .2, .655), (.32, (k - 1.5) * .2, .54)], .03) for k in range(4)]; [ball(mat('#d9a45e', .7, brush=.05), .15, p, (1.2, .9, .85)) for p in ((.55, .32, .12), (.62, -.05, .12))]
@ic
def pastrav(): lathe(mat(ALB, .5), [(0, 0), (.5, 0), (.7, .08), (.68, .1), (.5, .04), (0, .04)], seg=36, scale=(.8, 1, 1)); blob(mat('#8fa8b4', .45, brush=.06), [(0, .2, .15, .16, .3, .1), (0, -.1, .15, .13, .28, .09), (0, .42, .15, .11, .13, .08)], .02, 4); foaie(mat('#7a94a2', .5), .24, .16, (0, -.34, .14), (1.5, 0, 0), .2, 5); [ball(mat('#ff8a5c', .5), .024, (.1, .3 - .11 * k, .2)) for k in range(5)]; ball(ALB, .035, (.07, .44, .21)); ball('#2a1a18', .018, (.09, .45, .235)); [cyl(mat('#ffd84a', .4), .13, .035, (.32, .1 - .2 * k, .06 + .03 * k), (0, .3, 0), bevel=.01) for k in range(2)]; [foaie(V('#6fa92f'), .2, .07, (-.25, -.05 + .1 * k, .08), (0, .9, 3 + .4 * k), .4, 4) for k in range(3)]
@ic
def saramura(): I['pastrav'](); [ball(mat('#e3261c', .4), .11, (-.32, .3 - .16 * k, .13)) for k in range(3)]
@ic
def pl_mere(): wrap(_I['pl_morcov']).group(rot=(0, 0, .4)); [ball(mat('#e3261c', .35, ao=.4), .15, (.5, -.45 + .28 * k, .15)) for k in range(2)]; [foaie(V('#7fc03a'), .17, .07, (.5, -.45 + .28 * k, .28), (0, .7, 1), .4, 4) for k in range(2)]
def _haina(c, brau, f, fusta=None):
    m = mat(c, .9, brush=.05, ao=.5)
    with Rec() as q:
        blob(m, [(0, 0, .25, .2, .34, .24), (0, 0, .5, .2, .36, .2), (0, .3, .56, .16, .15, .15), (0, -.3, .56, .16, .15, .15)], .025, 5); [tube(m, [(0, s * .34, .58), (.02, s * .56, .36), (.05, s * .62, .12)], .14, .115) for s in (1, -1)]; [ball(mat(brau, .9), .125, (.05, s * .625, .08), (1, 1, .55)) for s in (1, -1)]; lathe(mat(brau, .9), [(.12, 0), (.2, .02), (.19, .1), (.12, .1)], (0, 0, .68), seg=24)
        if not fusta: lathe(mat(brau, .9), [(.2, 0), (.36, .0), (.37, .1), (.2, .1)], (0, 0, .0), seg=24, scale=(.62, 1, 1))
        f()
    q.group(rot=(0, -.12, 0))
@ic
def pulover(): _haina(ALBAS, '#fff3dc', lambda: [box(mat(k, .9), (.05, .1, .1), (.212, (i - 1.5) * .15, z), (math.pi / 4, 0, 0), .02) for i in range(4) for k, z in (('#fff3dc', .4), (ROSU, .24))])
def _rauri(): [box(mat(('#d8332c', '#2a2a3a')[(k + i) % 2], .8), (.03, .06, .06), (.215 - .02 * abs(k - 3) * .4, s * (.09 + .065 * i), .14 + .085 * k), (math.pi / 4, 0, 0), .008) for k in range(7) for s in (1, -1) for i in (0, 1)]
@ic
def ie(): _haina('#fffaf0', '#d8332c', lambda: (_rauri(), [box(mat('#d8332c', .8), (.05, .09, .09), (.13, s * .5, .5 - .12 * k), (math.pi / 4, 0, 0), .01) for s in (1, -1) for k in (0, 1)]))
@ic
def costum(): _haina('#fffaf0', '#d8332c', _rauri, True); lathe(mat('#3a2a4a', .85, brush=.04), [(0, .02), (.44, 0), (.24, .3), (0, .3)], (0, 0, -.28), seg=30, scale=(.8, 1, 1)); [lathe(mat(k, .8), [(.3, 0), (R, 0), (R - .02, .045), (.3, .045)], (0, 0, z), seg=30, scale=(.8, 1, 1)) for k, R, z in (('#d8332c', .455, -.27), ('#ffd23a', .43, -.2))]; lathe(mat('#d8332c', .8), [(.2, 0), (.285, 0), (.28, .1), (.2, .1)], (0, 0, -.02), seg=26, scale=(.8, 1.1, 1)); box(mat('#fffaf0', .85), (.03, .3, .26), (.33, 0, -.26), (0, -.5, 0), .015)
@ic
def papusa():
    r = random.Random(1); s = mat('#f3d9a8', .9, brush=.05); lathe(mat(ROSU, .85, brush=.04), [(0, 0), (.36, 0), (.17, .42), (0, .42)], seg=28); [ball(mat('#fff3dc', .8), .045, (.33 * math.cos(a), .33 * math.sin(a), .07)) for a in [k * .5236 for k in range(12)]]; blob(mat('#fffaf0', .9), [(0, 0, .46, .13, .16, .13)], .02, 3); [tube(mat('#fffaf0', .9), [(0, s_ * .1, .5), (.05, s_ * .33, .38)], .065) for s_ in (1, -1)]; [ball(s, .065, (.06, s_ * .35, .37)) for s_ in (1, -1)]; ball(s, .24, (0, 0, .8)); [ball('#3a2418', .035, (.215, s_ * .085, .83), (.5, 1, 1)) for s_ in (1, -1)]; [ball(mat('#ff9a8c', .8), .045, (.195, s_ * .14, .75), (.4, 1, .8)) for s_ in (1, -1)]; tube('#c2453a', [(.21, -.05, .735), (.232, 0, .715), (.21, .05, .735)], .013)
    [tube(mat(('#ffc93a', '#f0b12a')[k % 2], .9), [(.05, 0, 1.03), (.02, s_ * .18, .98), (-.02, s_ * .26, .8), (.06, s_ * .29, .52 - .02 * k)], .055) for s_ in (1, -1) for k in range(2)]; [tube(mat(('#ffc93a', '#f0b12a')[k % 2], .9), [(.22 - .03 * abs(k - 2), (k - 2) * .07, .97 - .02 * abs(k - 2)), (0, (k - 2) * .09, 1.05)], .045) for k in range(5)]; [ball(mat(ALBAS, .7), .06, (.07, s_ * .29, .54)) for s_ in (1, -1)]
@ic
def topor(): maner(1.05, .075); placa([(-.08, 0), (.12, -.02), (.42, -.16), (.5, .1), (.42, .36), (.12, .24), (-.08, .22)], .13, FIER(), loc=(-.065, 0, .74), bevel=.03); placa([(.42, -.16), (.5, .1), (.42, .36), (.36, .32), (.42, .1), (.36, -.12)], .15, mat('#f4f8fb', .2, .5, edge=1), loc=(-.075, 0, .74), bevel=.01); box(mat(ROSU, .6), (.19, .19, .1), (0, 0, .62), bevel=.03)
@ic
def tarnacop(): maner(1.05, .075); m = FIER(); tube(m, [(0, -.62, .74), (0, -.3, .93), (0, 0, 1.0)], .03, .1); tube(m, [(0, .62, .74), (0, .3, .93), (0, 0, 1.0)], .03, .1); box(mat('#7d8894', .4, .5), (.24, .22, .24), (0, 0, .87), bevel=.05)
@ic
def lopata(): tube(lemn('#c9803f', 'z'), [(0, 0, .5), (0, 0, 1.3)], .06); tube(lemn('#a5652f'), [(0, -.17, 1.32), (0, .17, 1.32)], .065); placa([(-.24, .5), (.24, .5), (.27, .2), (.14, -.02), (0, -.1), (-.14, -.02), (-.27, .2)], .09, FIER(), loc=(-.045, 0, 0), bevel=.035); tube(mat('#7d8894', .4, .5), [(.03, 0, .3), (0, 0, .62)], .05, .075)
@ic
def ferastrau(): placa([(-.65, .0), (.5, -.02), (.5, .36), (-.65, .2)], .06, FIER(), loc=(0, 0, .1), bevel=.015); [placa([(0, 0), (.09, 0), (.045, -.09)], .05, FIER(), loc=(.005, -.63 + .094 * k, .11), bevel=.005) for k in range(12)]; placa([(.42, -.1), (.8, -.14), (.92, .1), (.82, .4), (.44, .42)], .15, lemn('#c9803f', 'z'), loc=(-.045, 0, .1), bevel=.06); placa([(.58, .05), (.74, .02), (.76, .24), (.6, .26)], .17, mat('#7a4a28', .8), loc=(-.05, 0, .1), bevel=.05)
@ic
def ui_secera(): m = FIER(); P = [(0, .5 * math.cos(a) + .05, .75 + .5 * math.sin(a)) for a in [-.9 + 3.6 * i / 16 for i in range(17)]]; [tube(m, [P[i], P[i + 1]], .085 * (1 - ((i + .5) / 16) ** 3 * .8) + .005, .085 * (1 - ((i + 1.5) / 16) ** 3 * .8) + .005) for i in range(16)]; tube(lemn('#c9803f', 'z'), [(0, .38, .36), (0, .2, .1), (0, .06, -.14)], .1, .085); ball(lemn('#a5652f'), .115, (0, .05, -.16)); tube(mat(AUR, .4, .5), [(0, .35, .33), (0, .4, .4)], .115)
@ic
def ui_ciocan(): maner(1.0, .08); m = FIER(); box(m, (.3, .74, .32), (0, 0, .82), bevel=.07); [box(mat('#8e99a4', .35, .5), (.34, .14, .36), (0, s * .33, .8), bevel=.05) for s in (1, -1)]; box(mat(ROSU, .6), (.2, .2, .1), (0, 0, .68), bevel=.03)
@ic
def ui_undita(): tube(lemn('#c9803f'), [(0, -.5, 0), (0, -.1, .55), (0, .5, 1.05)], .065, .03); cyl(mat(ALBAS, .4), .15, .14, (.02, -.32, .24), (0, math.pi / 2, 0), bevel=.03); tube(mat('#ffffff', .6, glow=.2), [(0, .5, 1.05), (0, .56, .6), (0, .5, .38)], .014); ball(mat(ROSU, .4), .13, (0, .5, .3)); ball(mat(ALB, .4), .132, (0, .5, .27), (1, 1, .55)); 
@ic
def ui_moneda():
    m, d = mat('#ffc92e', .35, .35, brush=.03, edge=1.0, glow=.12), mat('#e8961a', .45, .3)
    with Rec() as q: cyl(m, .5, .16, (-.08, 0, 0), (0, math.pi / 2, 0), bevel=.05); cyl(d, .4, .03, (.06, 0, 0), (0, math.pi / 2, 0), bevel=.01); cyl(m, .36, .04, (.06, 0, 0), (0, math.pi / 2, 0), bevel=.015); [foaie(mat('#fff0a0', .35, glow=.25), .24, .09, (.12, 0, -.2 + .1 * k), (s * .75, 0, 0), .0, 5) for k in range(3) for s in (1, -1)]; tube(mat('#fff0a0', .35, glow=.25), [(.12, 0, -.27), (.12, 0, .2)], .022); ball(mat('#fff0a0', .35, glow=.25), .06, (.12, 0, .22), (.5, .8, 1.5))
    q.group(rot=(0, -.1, .12))
@ic
def ui_cupon(): 
    with Rec() as q: placa([(-.56, -.3), (.56, -.3), (.56, -.1), (.46, 0), (.56, .1), (.56, .3), (-.56, .3), (-.56, .1), (-.46, 0), (-.56, -.1)], .1, mat('#9a6fe0', .6, brush=.04), bevel=.03); placa([(-.44, -.21), (.44, -.21), (.44, .21), (-.44, .21)], .03, mat('#c9a8ff', .6), loc=(.1, 0, 0), bevel=.01); placa([(.2 * (1 if k % 2 == 0 else .45) * math.sin(k * .6283), .2 * (1 if k % 2 == 0 else .45) * math.cos(k * .6283)) for k in range(10)], .06, mat('#ffd23a', .4, glow=.15), loc=(.12, 0, 0), bevel=.015)
    q.group(rot=(.3, 0, 0))
@ic
def ui_trofeu(): m = mat('#ffc92e', .3, .4, edge=1.0, glow=.1); lathe(m, [(0, .38), (.08, .4), (.3, .62), (.38, 1.0), (.41, 1.03), (.36, 1.05), (.3, .95), (0, .9)], seg=34); lathe(m, [(0, 0), (.09, 0), (.06, .14), (.09, .2), (0, .2)], (0, 0, .2), seg=22); box(lemn('#a5652f'), (.46, .46, .22), bevel=.05); [tube(m, [(0, s * .34, .95), (0, s * .6, .88), (0, s * .5, .62), (0, s * .24, .58)], .05) for s in (1, -1)]; placa([(.17 * (1 if k % 2 == 0 else .45) * math.sin(k * .6283), .17 * (1 if k % 2 == 0 else .45) * math.cos(k * .6283)) for k in range(10)], .06, mat('#fff6c4', .4, glow=.3), loc=(.31, 0, .8), rot=(0, .25, 0), bevel=.015)
@ic
def ui_setari():
    m = mat('#b4c0cc', .4, .35, brush=.04, edge=1.0)
    with Rec() as q: lathe(m, [(.2, -.1), (.42, -.1), (.42, .1), (.2, .1), (.2, -.1)], rot=(0, math.pi / 2, 0), seg=36); [box(m, (.2, .22, .3), (0, -.33 * math.sin(k * .7854), .33 * math.cos(k * .7854)), (k * .7854, 0, 0), .05) for k in range(8)]
    for o in q.o: pass
    q.group(rot=(.2, 0, 0)); lathe(mat(AUR, .4, .4), [(.17, -.08), (.27, -.08), (.27, .13), (.17, .13), (.17, -.08)], rot=(0, math.pi / 2, 0), seg=30)
def gros(pts, r, c, k=1): m = mat(c, .45, brush=.03, edge=.9, glow=.1); tube(m, pts, r, r); [ball(m, r * 1.02, p) for p in (pts[0], pts[-1])]
@ic
def ui_bifa(): m = '#5cc43a'; gros([(0, -.42, .02), (0, -.1, -.3)], .14, m); gros([(0, -.1, -.3), (0, .45, .36)], .14, m)
@ic
def ui_x(): gros([(0, -.33, -.33), (0, .33, .33)], .14, '#f0402f'); gros([(0, .33, -.33), (0, -.33, .33)], .14, '#f0402f')
@ic
def ui_plus(): gros([(0, -.38, 0), (0, .38, 0)], .15, '#5cc43a'); gros([(0, 0, -.38), (0, 0, .38)], .15, '#5cc43a')
@ic
def ui_minus(): gros([(0, -.38, 0), (0, .38, 0)], .15, '#ff9a26')
@ic
def ui_inapoi(): gros([(0, .28, .38), (0, -.2, 0)], .14, '#fff3dc'); gros([(0, -.2, 0), (0, .28, -.38)], .14, '#fff3dc')
@ic
def ui_inima(): m = mat('#f2385a', .35, brush=.03, edge=.8, glow=.1); blob(m, [(0, s * (.21 - .21 * t), .16 - .56 * t, .17 - .06 * t, .26 - .17 * t, .27 - .17 * t) for s in (1, -1) for t in (0, .25, .5, .75, 1)], .025, 5); ball(mat('#ffffff', .3, glow=.6, edge=0), .06, (.17, .24, .27), (.4, 1, .7), (.6, 0, 0))
@ic
def ui_clopot(): m = mat('#ffc92e', .35, .35, edge=1.0, glow=.1); lathe(m, [(0, .74), (.1, .73), (.23, .6), (.29, .22), (.43, .06), (.42, 0), (0, 0)], seg=34); ball(mat('#c9781a', .5), .12, (0, 0, -.03)); tube(m, [(0, -.07, .72), (0, 0, .87), (0, .07, .72)], .04); lathe(mat(ROSU, .6), [(.24, 0), (.305, 0), (.3, .07), (.24, .07)], (0, 0, .24), seg=34)
@ic
def ui_fulger(): placa([(.12, .62), (-.34, -.06), (-.05, -.06), (-.16, -.62), (.36, .14), (.06, .14), (.26, .62)], .2, mat('#ffcf2e', .4, brush=.03, edge=1, glow=.2), bevel=.05)
@ic
def ui_casa(): C_.__dict__['casa']() if 'casa' in C_.__dict__ else None
@ic
def ui_sageata(): m = '#fff3dc'; gros([(0, -.38, 0), (0, .3, 0)], .13, m); gros([(0, .06, .3), (0, .38, 0)], .13, m); gros([(0, .38, 0), (0, .06, -.3)], .13, m)
@ic
def ui_ceas(): c = lambda *a, **k: mat(*a, **k); cyl(mat(AUR, .4, .4), .5, .16, (-.08, 0, 0), (0, math.pi / 2, 0), bevel=.05); cyl(mat('#fffaf0', .6), .41, .03, (.07, 0, 0), (0, math.pi / 2, 0), bevel=.01); gros([(.12, 0, 0), (.12, 0, .27)], .04, '#4a3226'); gros([(.12, 0, 0), (.12, .19, -.08)], .045, '#d8332c'); [ball('#8a5230', .035, (.11, .34 * math.sin(a), .34 * math.cos(a))) for a in [k * .5236 for k in range(12)]]
@ic
def ui_om(): __import__('fapturi').OAMENI['anca']()
@ic
def ui_camion(): from gospodarie import camion; camion()
@ic
def ui_taraba(): __import__('sat').taraba()
@ic
def ui_barca(): __import__('sat').barca()
@ic
def ui_mina(): I['tarnacop'](); ball(mat('#ffcf3a', .3, .5, glow=.1), .2, (.2, .35, .12), seg=8); ball(mat('#e8eef2', .3, .5), .16, (.22, -.3, .1), seg=8)
@ic
def ui_tren(): __import__('sat').tren()
@ic
def ui_cufar(): __import__('sat').cufar()
@ic
def ui_siloz(): siloz()
@ic
def ui_hambar(): hambar()
@ic
def ui_panou(): __import__('sat').panou()
@ic
def ui_carte(): box(mat('#c23b30', .65, brush=.05), (.16, .86, 1.05), (-.06, .02, 0), bevel=.05); box(mat('#fff3dc', .9), (.14, .8, .97), (-.0, .06, .04), bevel=.02); box(mat('#d8483a', .65, brush=.05), (.05, .86, 1.05), (.08, .0, 0), bevel=.03); placa([(.24 * (1 if k % 2 == 0 else .45) * math.sin(k * .6283), .24 * (1 if k % 2 == 0 else .45) * math.cos(k * .6283)) for k in range(10)], .06, mat('#ffd23a', .4, glow=.15), loc=(.1, 0, .56), bevel=.015)
FRONT = set('ui_ceas ui_carte ui_stea ui_setari ui_bifa ui_x ui_inima ui_plus ui_minus ui_inapoi ui_sageata ui_nota ui_laba ui_fulger ui_lacat ui_trofeu ui_moneda ui_diamant ui_cupon ui_mana ui_roata ui_clopot ui_secera ui_ciocan ui_undita ui_mina topor tarnacop lopata ferastrau pulover ie costum caciula papusa lapte lapte_capra lana grau floarea porumb morcov sfecla'.split())
# lucrurile lungi și subțiri se pun pieziș, ca să umple pătratul
def _oblic(f, a): return lambda: wrap(f).group(rot=(a, 0, 0))
for k, a in dict(topor=.6, tarnacop=.45, lopata=.7, ui_ciocan=.6, morcov=.55, ulei=0, ferastrau=.45, ui_undita=0).items():
    if a: I[k] = _oblic(I[k], a)
