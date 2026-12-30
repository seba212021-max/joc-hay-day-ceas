"""Animalele fermei. Fiecare funcție primește faza (0..1) și starea: idle, walk, eat, ready, happy. Privesc spre +x."""
from kit import *
S = lambda t, k=1, p=0: math.sin(2 * math.pi * (t * k + p))
STATES = ('idle', 'walk', 'eat', 'ready', 'happy')

def pose(t, st):
    """Mișcările comune: (săritură, turtire, aplecarea capului, pas)."""
    if st == 'idle': return 0, 1 + .025 * S(t), .04 * S(t, 1, .2), 0
    if st == 'walk': return .03 * abs(S(t)), 1 + .03 * S(t, 2), .05 * S(t, 2), S(t)
    if st == 'eat': return 0, 1 + .015 * S(t, 2), -.9 - .16 * S(t, 2), 0
    if st == 'ready': return .012 * abs(S(t)), 1 + .035 * S(t, 2), .12 + .05 * S(t), 0
    j = max(0, S(t)); return .2 * j, 1 + (.1 * j if S(t) > 0 else .16 * S(t)), .18 * j, 0

def eyes(x, y, z, r=.024, happy=False):
    for s in (1, -1):
        if happy: tube('negru', [(x, s * y - r, z - r * .4), (x + .006, s * y, z + r * .7), (x, s * y + r, z - r * .4)], r * .3)
        else: ball('negru', r, (x, s * y, z), (.7, 1, 1.15)); ball('alb', r * .34, (x + r * .6, s * y - r * .2, z + r * .45))

def rig(head_at, pitch, objs):
    """Rotește capul în jurul gâtului."""
    p = Vector(head_at); e = group([], p); e.rotation_euler = (0, -pitch, 0)
    for o in objs:
        if o.parent is None: o.parent = e; o.location = o.location - p
    return e

def body_group(rec, j, sq):
    g = rec.group(); g.location.z = j; w = 1 / math.sqrt(sq); g.scale = (w, w, sq); return g

def hen(t, st):
    j, sq, pitch, step = pose(t, st); w = mat('#fff2dd', sss=.1)
    with Rec() as r:
        blob(w, [(0, 0, .26, .24, .19, .2), (.12, 0, .36, .14, .14, .16), (-.2, 0, .38, .13, .1, .14)], .02)
        for i in range(3): leaf('#f0d3a4', .2, .05, (-.25, (i - 1) * .06, .4), (0, -.5 - .1 * i, 0), .2)
        flap = (.9 * abs(S(t, 2)) if st == 'happy' else .05 * S(t))
        for s in (1, -1): ball('#f0d3a4', .13, (-.02, s * .175, .29), (1.15, .34, .8), (s * -flap, 0, 0))
        with Rec() as h:
            blob(w, [(.17, 0, .55, .115, .112, .12), (.14, 0, .45, .1, .1, .12)], .018, 5); eyes(.255, .062, .575, .022, st == 'happy')
            cyl('portocaliu', .036, .085, (.268, 0, .54), (0, math.pi / 2, 0), r2=.005, bevel=0)
            for x, z, q in ((.225, .655, .034), (.165, .69, .042), (.1, .665, .034)): ball('rosu', q, (x, 0, z), (1, .7, 1.15))
            ball('rosu', .028, (.272, 0, .485), (.7, .8, 1.3))
        rig((.12, 0, .4), pitch, h.o)
    body_group(r, j, sq)
    for s in (1, -1):
        d = .07 * step * s; tube('portocaliu', [(0, s * .075, .14 + j), (d * .5, s * .075, .06 + j * .8), (d, s * .075, .012 + j * .8)], .015)
        for a in (-.5, 0, .5): tube('portocaliu', [(d, s * .075, .012 + j * .8), (d + .06 * math.cos(a), s * .075 + .06 * math.sin(a), .01 + j * .8)], .012, .006)
    if st == 'ready':
        for x, y in ((-.18, .27), (-.02, .33)): ball('#fbe3c0', .072, (x, y, .066), (1, 1, 1.25), (.3, .2, 0))
