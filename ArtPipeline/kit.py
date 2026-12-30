"""Trusa comună: o cameră, o lumină, o paletă și forme rotunjite de jucărie. Rulează cu modulul `bpy`, fără interfață."""
import colorsys, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from PIL import Image

TILE_W, TILE_H = 128, 82                      # rombul unei celule la zoom maxim, în pixeli
ELEV = math.asin(TILE_H / TILE_W)             # înclinarea camerei
PPU = TILE_W / math.sqrt(2)                   # pixeli pe unitate (o celulă are latura 1)
UP = math.cos(ELEV) * PPU                     # pixeli pe unitate de înălțime

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)

PAL = dict(
    var='#f6efe0', var2='#e9dcc3', albastru='#3f7fc4', albastru2='#8fc3ea', mov='#8d6cc9', mov2='#b79be6',
    lemn='#b87642', lemn2='#8a5230', lemn3='#d9a066', sita='#a9683f', sita2='#c4824f', rosu='#d8483a', rosu2='#a92f2a',
    caramida='#cf6f4a', galben='#f7c63c', auriu='#f2a51f', portocaliu='#f08a2c', verde='#6cab3b', verde2='#4a8a34',
    verde3='#97cc4f', iarba='#7fbf45', piatra='#a9a7a0', piatra2='#827f7b', negru='#2e2a2c', alb='#fffaf0',
    roz='#f3a6ad', roz2='#e57f8d', maro='#7a4a2c', pamant='#8a5a38', pamant2='#6d4329', apa='#57b9d8', apa2='#3691bd',
    crem='#f8dca8', paine='#d99243', paine2='#b06a2a', metal='#c3ccd3', metal2='#7f8b96', paie='#e8c25a', paie2='#c79a3a',
    lapte='#fffdf6', unt='#ffe07a', bordo='#8c2540', turcoaz='#3fb3a2', gri='#d9d6cf')

def shift(c, dh=0, ks=1, kv=1):
    """Schimbă nuanța, saturația și luminozitatea unei culori liniare."""
    r, g, b = [(1.055 * x ** (1 / 2.4) - .055 if x > .0031308 else 12.92 * x) for x in c[:3]]; h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in colorsys.hsv_to_rgb((h + dh) % 1, min(1, s * ks), min(1, v * kv))) + (1,)

_m = {}
class Nodes:
    """Scurtături pentru construirea unui material din noduri."""
    def __init__(s, name): s.m = bpy.data.materials.new(name[:60]); s.m.use_nodes = True; s.nt = s.m.node_tree; s.b = s.nt.nodes['Principled BSDF']; s.geo = s.new('NewGeometry')
    def new(s, t, **k): n = s.nt.nodes.new('ShaderNode' + t); [setattr(n, a, v) for a, v in k.items()]; return n
    def put(s, inp, v): s.nt.links.new(v, inp) if isinstance(v, bpy.types.NodeSocket) else setattr(inp, 'default_value', v)
    def mix(s, f, a, b, mode='MIX'): n = s.new('Mix', data_type='RGBA', blend_type=mode); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def rng(s, v, a, b, c, d): n = s.new('MapRange'); s.put(n.inputs[0], v); [setattr(n.inputs[i + 1], 'default_value', x) for i, x in enumerate((a, b, c, d))]; return n.outputs[0]
    def noise(s, scale, detail=4, stretch=None):
        n = s.new('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; v = s.geo.outputs['Position']
        if stretch: q = s.new('VectorMath', operation='MULTIPLY'); s.put(q.inputs[0], v); q.inputs[1].default_value = stretch; v = q.outputs[0]
        s.put(n.inputs['Vector'], v); return n.outputs[0]
    def ao(s, dist=.22): n = s.new('AmbientOcclusion'); n.inputs['Distance'].default_value = dist; n.samples = 6; return n.outputs['AO']
    def edge(s, r=.028): n = s.new('Bevel'); n.samples = 4; n.inputs['Radius'].default_value = r; d = s.new('VectorMath', operation='DOT_PRODUCT'); s.put(d.inputs[0], n.outputs[0]); s.put(d.inputs[1], s.geo.outputs['Normal']); return d.outputs['Value']
VEG = dict(edge=0, ao=0, brush=0, rough=.8)   # vegetație: fără umbrire proprie, altfel desișul se înnegrește
def mat(c, rough=.55, metal=0.0, glow=0.0, coat=0, sss=0.0, noise=0.0, alpha=1.0, edge=.5, ao=.6, brush=.022, grain=None, col=None):
    """Material pictat: umbră caldă în adâncituri, muchii deschise, urme de pensulă. `grain` ('x', 'y', 'z') trage fibra lemnului pe axa dată.
    `col` este numele unui atribut de culoare pus pe vârfuri. `coat` rămâne doar pentru apelurile vechi."""
    k = (c, rough, metal, glow, sss, noise, alpha, edge, ao, brush, grain, col)
    if k in _m: return _m[k]
    q = Nodes(str(k)); b = q.b; base = hexc(PAL.get(c, c)); h = colorsys.rgb_to_hsv(*base[:3])[0]; warm = -.045 if .12 < h < .5 else (.03 if h > .9 else -.02)
    dark, light = shift(base, warm, 1.25, .52), shift(base, .012, .64, 1.3); cur = base
    if col: a = q.new('VertexColor', layer_name=col); cur = a.outputs[0]; dark = q.mix(1, cur, (.42, .27, .2, 1), 'MULTIPLY'); light = q.mix(.35, cur, (1, .97, .88, 1))
    if ao: cur = q.mix(q.rng(q.ao(), .25, .95, ao, 0), cur, dark)
    n = max(brush, noise * .3)
    if n: t = q.noise(7); cur = q.mix(q.rng(t, .42, .62, 0, n * 3), cur, light); cur = q.mix(q.rng(t, .5, .35, 0, n * 3), cur, dark)
    if grain: v = {'x': (1.2, 15, 15), 'y': (15, 1.2, 15), 'z': (15, 15, 1.2)}[grain]; t = q.noise(1.6, 5, v); cur = q.mix(q.rng(t, .5, .34, 0, .5), cur, dark); cur = q.mix(q.rng(t, .52, .7, 0, .4), cur, light)
    if edge: cur = q.mix(q.rng(q.edge(), .985, .86, 0, edge), cur, light)
    q.put(b.inputs['Base Color'], cur); b.inputs['Roughness'].default_value = rough if metal or rough < .16 else max(rough, .42); b.inputs['Metallic'].default_value = metal * .6
    b.inputs['Specular IOR Level'].default_value = .5 if metal or rough < .16 else .22
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .06, .04)
    if glow: q.put(b.inputs['Emission Color'], cur if col else base); b.inputs['Emission Strength'].default_value = glow
    _m[k] = q.m; return q.m

def M(c): return c if isinstance(c, bpy.types.Material) else mat(c)

def _add(me_or_bm, name, c, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True, bevel=0, seg=3, sub=0):
    if isinstance(me_or_bm, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name); me_or_bm.to_mesh(me); me_or_bm.free()
    else: me = me_or_bm
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale; me.materials.append(M(c))
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .6; b.harden_normals = True
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o

def box(c, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.03, seg=3):
    """Cutie rotunjită; `loc` este centrul bazei."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z = (v.co.z + .5) * size[2]
    return _add(bm, 'box', c, loc, rot, bevel=min(bevel, min(size) * .45), seg=seg)

def ball(c, r, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), seg=28):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=r)
    return _add(bm, 'ball', c, loc, rot, scale)

def cyl(c, r, h, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, bevel=.02, seg=28, scale=(1, 1, 1)):
    """Cilindru sau con cu baza în `loc`."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts: v.co.z += h / 2
    return _add(bm, 'cyl', c, loc, rot, scale, bevel=bevel)

def lathe(c, prof, loc=(0, 0, 0), rot=(0, 0, 0), seg=32, sub=1, scale=(1, 1, 1)):
    """Corp de rotație din puncte (rază, înălțime)."""
    bm = bmesh.new(); rings = []
    for r, z in prof: rings.append([bm.verts.new((max(r, 1e-4) * math.cos(a), max(r, 1e-4) * math.sin(a), z)) for a in (2 * math.pi * i / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return _add(bm, 'lathe', c, loc, rot, scale, sub=sub)

def poly(c, pts, h, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.02):
    """Contur 2D (x, z) extrudat pe y, centrat."""
    bm = bmesh.new(); f = [bm.verts.new((x, -h / 2, z)) for x, z in pts]; b = [bm.verts.new((x, h / 2, z)) for x, z in pts]; n = len(pts)
    bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _add(bm, 'poly', c, loc, rot, bevel=bevel)

def tube(c, pts, r, r2=None, seg=10):
    """Tub neted prin puncte; raza poate scădea spre capăt."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 5; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); n = len(pts)
    for i, (p, q) in enumerate(zip(s.bezier_points, pts)):
        p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'; p.radius = r + ((r2 if r2 is not None else r) - r) * i / max(1, n - 1)
    o = bpy.data.objects.new('tube', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(M(c)); return o

def leaf(c, L, w, loc=(0, 0, 0), rot=(0, 0, 0), bend=.3, seg=8):
    """Frunză lungă, arcuită; pornește din `loc` în sus."""
    bm = bmesh.new(); prev = None
    for i in range(seg + 1):
        t = i / seg; ww = w * math.sin(math.pi * min(1, .12 + t * .88)) ** .8 * (1 if t < 1 else 0) + .001
        a = bend * t * t * L; z = L * t * (1 - .25 * abs(bend) * t)
        row = [bm.verts.new((-ww, a + ww * .25, z)), bm.verts.new((0, a, z)), bm.verts.new((ww, a + ww * .25, z))]
        if prev:
            for k in (0, 1): bm.faces.new((prev[k], prev[k + 1], row[k + 1], row[k]))
        prev = row
    o = _add(bm, 'leaf', c, loc, rot); s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = w * .22; return o

def blob(c, parts, voxel=.03, smooth=8, scale=1.0):
    """Contopește elipsoizi [(x,y,z,rx,ry,rz)] într-un corp moale, de vinil."""
    bm = bmesh.new()
    for p in parts:
        x, y, z, rx, ry, rz = p[:6]; mt = Matrix.Translation((x, y, z)) @ (Matrix.Rotation(p[6], 4, 'Y') if len(p) > 6 else Matrix()) @ Matrix.Diagonal((rx, ry, rz, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1, matrix=mt)
    o = _add(bm, 'blob', c)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .5
    return o

def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    e = bpy.data.objects.new('g', None); bpy.context.scene.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
    return e

class Rec:
    """Adună obiectele create într-un bloc `with`, ca să fie grupate."""
    def __enter__(s): s.a = set(bpy.data.objects); return s
    def __exit__(s, *_): s.o = [o for o in bpy.data.objects if o not in s.a]
    def group(s, **k): return group([o for o in s.o if o.parent is None], **k)

# ---------- desiș și forme strâmbe ----------
def tone(c, dv=0, dh=0, ds=0):
    """Variantă apropiată a unei culori #hex."""
    c = PAL.get(c, c).lstrip('#'); h, s, v = colorsys.rgb_to_hsv(*[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return '#%02x%02x%02x' % tuple(int(x * 255 + .5) for x in colorsys.hsv_to_rgb((h + dh) % 1, min(1, max(0, s + ds)), min(1, max(0, v + dv))))
def bake(objects, name='j'):
    """Unește obiectele, cu modificatorii aplicați, într-un singur mesh care păstrează materialele."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in objects:
        if o.type not in ('MESH', 'CURVE'): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); src = [m for m in me.materials] or [M('alb')]
        [mats.append(m) for m in src if m not in mats]; n = len(bm.faces); idx = [mats.index(m) for m in src]; bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index = idx[min(f.material_index, len(idx) - 1)]; f.smooth = True
        bpy.data.meshes.remove(me)
    for o in objects: bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def proto(f):
    """Prototip ascuns, pentru instanțe."""
    with Rec() as r: f()
    o = bake(r.o, 'proto'); o.hide_render = True; return o
def _scatter(o):
    """Grup de noduri: câte o instanță a obiectului `o` pe fiecare punct, cu rotația și scara din atribute."""
    g = bpy.data.node_groups.new('inst', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; L = g.links.new
    i, u, p, q = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeObjectInfo'); q.inputs['Object'].default_value = o; q.inputs['As Instance'].default_value = True; e = N('FunctionNodeEulerToRotation'); at = []
    for n in ('rot', 'scl'): a = N('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT_VECTOR'; a.inputs['Name'].default_value = n; at.append(next(x for x in a.outputs if x.enabled and x.name == 'Attribute'))
    L(i.outputs[0], p.inputs['Points']); L(q.outputs['Geometry'], p.inputs['Instance']); L(at[0], e.inputs[0]); L(e.outputs[0], p.inputs['Rotation']); L(at[1], p.inputs['Scale']); L(p.outputs[0], u.inputs[0]); return g
def inst(p, items, shadow=True):
    """Așază copii ale prototipurilor: (poziție, scară, rotație Euler sau matrice 3×3). Un singur obiect pe prototip, deci merge și cu zeci de mii de fire."""
    p = p if isinstance(p, (list, tuple)) else [p]
    for k, o in enumerate(p):
        part = items[k::len(p)]
        if not part: continue
        me = bpy.data.meshes.new('puncte'); me.vertices.add(len(part)); me.vertices.foreach_set('co', np.array([tuple(t[0]) for t in part], np.float32).ravel())
        for n, v in (('rot', [tuple(t[2].to_euler()) if isinstance(t[2], Matrix) else tuple(t[2]) for t in part]), ('scl', [tuple(t[1]) if hasattr(t[1], '__len__') else (t[1],) * 3 for t in part])): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(v, np.float32).ravel())
        q = bpy.data.objects.new('inst', me); bpy.context.scene.collection.objects.link(q); q.modifiers.new('g', 'NODES').node_group = _scatter(o); q.visible_shadow = o.visible_shadow = q.visible_diffuse = o.visible_diffuse = shadow
def vcol(o, fn):
    """Culoare pe vârfuri: `fn(poziții Nx3) -> culori #hex sau Nx3 liniar`; aplică modificatorii."""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); c = np.ones((n, 4), np.float32); c[:, :3] = fn(v.reshape(-1, 3))
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel()); q = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o, do_unlink=True); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return q
def fur(o, protos, n, flow, size=1.0, lift=.35, seed=1, keep=None, pick=None):
    """Smocuri pe suprafața unui obiect, culcate după direcția `flow(p)`. `keep(p, n)` alege locurile, `pick(p)` alege prototipul."""
    r = random.Random(seed); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); mw = o.matrix_world; F = [(mw @ f.center, (mw.to_3x3() @ f.normal).normalized(), f.area) for f in me.polygons]; sets = [[] for _ in protos]
    for p, nm, _ in r.choices(F, [f[2] for f in F], k=n):
        if keep and not keep(p, nm): continue
        d = Vector(flow(p)); d = d - nm * d.dot(nm)
        if d.length < .05: continue
        z = (d.normalized() + nm * lift + Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.2, .2)))).normalized(); x = nm.cross(z).normalized(); y = z.cross(x); k = pick(p) if pick else r.randrange(len(protos)); sets[k].append((p - nm * .006, size * r.uniform(.75, 1.25), Matrix((x, y, z)).transposed()))
    for p, s in zip(protos, sets): inst(p, s)
def warp(objects, fn, cut=.22, amp=.012, seed=0):
    """Strâmbă o construcție întreagă: taie muchiile lungi, apoi mută vârfurile cu `fn` și un tremur lent, ca nicio linie să nu fie perfect dreaptă."""
    from mathutils import noise as N
    o = bake(objects, 'strâmb'); bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3):
        L = [e for e in bm.edges if e.calc_length() > cut * 1.6]
        if not L: break
        bmesh.ops.subdivide_edges(bm, edges=L, cuts=1, use_grid_fill=True)
    for v in bm.verts: v.co = Vector(fn(v.co)) + N.noise_vector(v.co * 1.7 + Vector((seed, 0, 0))) * amp * min(1, max(0, v.co.z * 4))
    bm.to_mesh(o.data); bm.free(); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False; return o
def paintover(im, r=2, k=.6):
    """Filtru Kuwahara: adună pixelii în pete mici, ca urmele unei pensule. Lucrează pe imaginea mărită, cu alfa premultiplicat."""
    a = np.asarray(im.convert('RGBA'), np.float32) / 255; a[..., :3] *= a[..., 3:]; h, w = a.shape[:2]; P = np.pad(a, ((r, r), (r, r), (0, 0)), 'edge'); lum = P[..., :3] @ np.array([.3, .59, .11], np.float32); D = np.dstack([P, lum * lum, lum]); C = np.pad(D.astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0), (0, 0))); n = r + 1; best = np.full((h, w), 9e9); out = np.zeros_like(a)
    for y0 in (0, r):
        for x0 in (0, r):
            B = (C[y0 + n:y0 + n + h, x0 + n:x0 + n + w] - C[y0:y0 + h, x0 + n:x0 + n + w] - C[y0 + n:y0 + n + h, x0:x0 + w] + C[y0:y0 + h, x0:x0 + w]) / (n * n); var = B[..., 4] - B[..., 5] ** 2; m = var < best; best[m] = var[m]; out[m] = B[..., :4][m]
    out = a * (1 - k) + out * k; out[..., :3] /= np.maximum(out[..., 3:], 1e-4); return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

# ---------- scena ----------
def setup(spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    sc.cycles.sample_clamp_indirect = 3
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = False
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (1, .95, .86, 1); bg.inputs[1].default_value = .72
    def sun(e, col, ang, rot):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = ang
        o = bpy.data.objects.new('s', l); o.rotation_euler = rot; sc.collection.objects.link(o); return o
    # soare cald din stânga-sus a ecranului, umplere caldă din dreapta
    sun(2.75, (1, .93, .78), .35, (math.radians(38), 0, math.radians(-8)))
    sun(.85, (1, .92, .82), 1.2, (math.radians(55), 0, math.radians(100)))
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; c = bpy.data.objects.new('c', cd); sc.collection.objects.link(c); sc.camera = c
    # camera privește de pe diagonala (+x,+y): x crește spre dreapta-jos, y spre stânga-jos
    c.rotation_euler = (math.pi / 2 - ELEV, 0, math.radians(135)); cd.clip_end = 400
    return sc

def frame(sc, w, h, ax, ay, ss=4, at=(0, 0, 0)):
    """Cadru de w×h pixeli în care punctul lumii `at` cade la (ax, ay) față de stânga-sus."""
    c = sc.camera; sc.render.resolution_x, sc.render.resolution_y = w * ss, h * ss; sc.render.resolution_percentage = 100
    c.data.ortho_scale = max(w, h) / PPU
    r = c.rotation_euler.to_matrix(); cx, cy = (w / 2 - ax) / PPU, (ay - h / 2) / PPU
    c.location = Vector(at) + r @ Vector((cx, cy, 60))

def shoot(sc, path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGBA')

def down(im, w, h, sat=1.04):
    """Reducere cu alfa premultiplicat, ca marginile să nu capete halou."""
    a = np.asarray(im, np.float32) / 255; a[..., :3] = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4); a[..., :3] *= a[..., 3:]
    ch = [np.asarray(Image.fromarray(a[..., i], 'F').resize((w, h), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1); out = np.zeros((h, w, 4), np.float32); out[..., 3] = al
    for i in range(3): out[..., i] = np.clip(ch[i], 0, None) / np.maximum(al, 1e-4)
    lum = out[..., :3] @ np.array([.21, .72, .07], np.float32); out[..., :3] = lum[..., None] + (out[..., :3] - lum[..., None]) * sat
    rgb = np.clip(out[..., :3], 0, 1); out[..., :3] = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
    out[al < .012] = 0
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

def objs(): return [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE')]

def clear():
    for o in list(bpy.data.objects):
        if o.type in ('MESH', 'CURVE', 'EMPTY'): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves):   # prototipurile rămân doar cât au instanțe
        for d in list(coll):
            if d.users == 0: coll.remove(d)

def plane(sz, c, loc=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=sz); return _add(bm, 'floor', c, loc)

def bounds(sc):
    """Dreptunghiul din ecran ocupat de obiecte, în pixeli față de origine (x dreapta, y jos)."""
    dg = bpy.context.evaluated_depsgraph_get(); r = sc.camera.rotation_euler.to_matrix().transposed(); lo = np.array([1e9, 1e9]); hi = -lo
    for o in objs():
        e = o.evaluated_get(dg)
        try: me = e.to_mesh()
        except RuntimeError: continue
        n = len(me.vertices)
        if n:
            v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
            mw = np.array(e.matrix_world); v = v @ mw[:3, :3].T + mw[:3, 3]; s = v @ np.array(r).T
            p = np.stack([s[:, 0], -s[:, 1]], 1) * PPU; lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
        e.to_mesh_clear()
    return lo, hi
