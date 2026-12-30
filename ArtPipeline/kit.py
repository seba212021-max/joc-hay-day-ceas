"""Trusa comună: o cameră, o lumină, o paletă și forme rotunjite de jucărie. Rulează cu modulul `bpy`, fără interfață."""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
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

_m = {}
def mat(c, rough=.42, metal=0.0, glow=0.0, coat=.25, sss=0.0, noise=0.0, alpha=1.0):
    """Material lucios de jucărie. `c` este un nume din paletă sau un #hex."""
    k = (c, rough, metal, glow, coat, sss, noise, alpha)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(str(k)); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; col = hexc(PAL.get(c, c))
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .25
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .06, .04)
    if glow: b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = glow
    if noise:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 3
        g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], n.inputs['Vector'])
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = col
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 1 - noise; r.inputs['To Max'].default_value = 1 + noise
        nt.links.new(n.outputs[0], r.inputs['Value']); nt.links.new(r.outputs[0], h.inputs['Value']); nt.links.new(h.outputs[0], b.inputs['Base Color'])
    _m[k] = m; return m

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
    bg.inputs[0].default_value = (.80, .86, 1, 1); bg.inputs[1].default_value = .6
    def sun(e, col, ang, rot):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = ang
        o = bpy.data.objects.new('s', l); o.rotation_euler = rot; sc.collection.objects.link(o); return o
    # soare cald din stânga-sus a ecranului, umplere rece din dreapta
    sun(4.0, (1, .86, .64), .16, (math.radians(46), 0, math.radians(-8)))
    sun(.55, (.95, .9, 1), 1.2, (math.radians(55), 0, math.radians(100)))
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

def down(im, w, h):
    """Reducere cu alfa premultiplicat, ca marginile să nu capete halou."""
    a = np.asarray(im, np.float32) / 255; a[..., :3] = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4); a[..., :3] *= a[..., 3:]
    ch = [np.asarray(Image.fromarray(a[..., i], 'F').resize((w, h), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1); out = np.zeros((h, w, 4), np.float32); out[..., 3] = al
    for i in range(3): out[..., i] = np.clip(ch[i], 0, None) / np.maximum(al, 1e-4)
    lum = out[..., :3] @ np.array([.21, .72, .07], np.float32); out[..., :3] = lum[..., None] + (out[..., :3] - lum[..., None]) * 1.12
    rgb = np.clip(out[..., :3], 0, 1); out[..., :3] = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
    out[al < .012] = 0
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

def objs(): return [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE')]

def clear():
    for o in list(bpy.data.objects):
        if o.type in ('MESH', 'CURVE', 'EMPTY'): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves):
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
