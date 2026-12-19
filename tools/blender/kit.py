"""Shared helpers for the scroll-scene scripts (love_express.py, ganga_aarti.py, popup_palace.py).
Usage inside a scene script:  import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
then build the scene, define path(t) -> (cam_pos, look_at) and animate(t, p), and call run(path, animate)."""
import bpy, math, random, sys, os, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = argv[0], int(argv[1]), int(argv[2])
FMT = os.environ.get('FMT', 'portrait'); N = int(os.environ.get('NFRAMES', 180)); SAMPLES = int(os.environ.get('SAMPLES', 28))
PORTRAIT = FMT == 'portrait'
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
if sys.platform == 'darwin':   # local Mac: Metal GPU
    sc.cycles.device = 'GPU'; _pr = bpy.context.preferences.addons['cycles'].preferences; _pr.compute_device_type = 'METAL'; _pr.get_devices()
    for _d in _pr.devices: _d.use = (_d.type == 'METAL')
else:                          # cloud runner (GitHub Actions): CPU, all threads
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'AUTO'
sc.cycles.max_bounces = 5; sc.cycles.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y = (540, 960) if PORTRAIT else (960, 540)
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = float(os.environ.get('EXPO', -0.4))


def mat(name, color, rough=0.6, metal=0.0, emit=None, estr=5.0, sss=0.0, trans=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m


def bumpy(m, scale, strength, c2=None, detail=2.0):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    if c2:
        cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*b.inputs['Base Color'].default_value[:3], 1); cr.color_ramp.elements[1].color = (*c2, 1)
        nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def add(op, **kw): getattr(bpy.ops.mesh, op)(**kw); return bpy.context.active_object
def _m(o, m):
    if m: o.data.materials.append(m)
    return o
def sph(r, loc, m, scale=(1, 1, 1), seg=12):
    o = add('primitive_uv_sphere_add', radius=r, segments=seg, ring_count=max(5, seg // 2), location=loc); o.scale = scale; return _m(o, m)
def ico(r, loc, m, sub=1): return _m(add('primitive_ico_sphere_add', radius=r, subdivisions=sub, location=loc), m)
def cyl(r, h, loc, m, rot=(0, 0, 0), v=16):
    o = add('primitive_cylinder_add', radius=r, depth=h, vertices=v, location=loc); o.rotation_euler = rot; return _m(o, m)
def cone(r, h, loc, m, v=12, r2=0.0, rot=(0, 0, 0)):
    o = add('primitive_cone_add', vertices=v, radius1=r, radius2=r2, depth=h, location=loc); o.rotation_euler = rot; return _m(o, m)
def box(sz, loc, m, rot=(0, 0, 0), bevel=0.0):
    o = add('primitive_cube_add', size=1, location=loc); o.scale = sz; o.rotation_euler = rot
    if bevel:
        bpy.ops.object.transform_apply(scale=True); md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return _m(o, m)
def torus(R, r, loc, m, rot=(0, 0, 0)):
    o = add('primitive_torus_add', major_radius=R, minor_radius=r, location=loc, major_segments=32, minor_segments=10); o.rotation_euler = rot; return _m(o, m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def extrude_outline(pts, depth, m, name='cut'):
    """A flat shape from a 2D outline (list of (x, z)) in the XZ plane, given thickness along Y. Returns the object (origin at 0)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, depth, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return _m(o, m)


def dome_pts(cx, base, w, h, n=14):
    """Outline points of an onion dome sitting on base, centred on cx (left to right over the top)."""
    out = []
    for i in range(n + 1):
        u = i / n; a = math.pi * u
        x = cx - w / 2 * math.cos(a) * (1 + 0.25 * math.sin(a)); z = base + h * math.sin(a) ** 0.8
        out.append((x, z))
    out.insert(n // 2 + 1, (cx, base + h * 1.35))
    return out


def light(kind, loc, energy, color=(1, .7, .4), size=0.3):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = color
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    if kind == 'SUN': l.angle = size
    o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o)
    o.visible_camera = False                                       # lights light the scene; they never show up as glowing blobs
    return o


def world(top, mid, hor, strength=0.9, z0=0.47, z1=0.62, z2=0.85):
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; nt = sc.world.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], cr.inputs['Fac'])
    els = cr.color_ramp.elements; els[0].position = z0; els[0].color = (*hor, 1); els[1].position = z2; els[1].color = (*top, 1)
    e = els.new(z1); e.color = (*mid, 1)
    nt.links.new(cr.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def sm(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)

def inst(src, loc, rot=(0, 0, 0), s=1.0):
    """Linked copy of src (shares the mesh, so thousands are cheap); scale is relative to src's scale."""
    o = src.copy(); o.location = loc; o.rotation_euler = rot; o.scale = tuple(v * s for v in src.scale); sc.collection.objects.link(o); return o


def glow(*ms):
    """Emissive materials that should glow without being sampled as lights (many small emitters render much faster)."""
    for m in ms: m.cycles.emission_sampling = 'NONE'


def keys(K, t):
    """Smooth camera keyframes: K = [(t, cam_pos, look_at), ...] -> (pos, look) at time t."""
    for i in range(len(K) - 1):
        t0, p0, l0 = K[i]; t1, p1, l1 = K[i + 1]
        if t <= t1:
            u = sm((t - t0) / (t1 - t0)); return vlerp(p0, p1, u), vlerp(l0, l1, u)
    return Vector(K[-1][1]), Vector(K[-1][2])


def parent(o, par):
    o.parent = par; return o


def empty(loc=(0, 0, 0)):
    e = bpy.data.objects.new('e', None); e.location = loc; sc.collection.objects.link(e); return e


cd = bpy.data.cameras.new('cam'); cd.lens = 24 if PORTRAIT else 28; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.5; cd.dof.focus_distance = 10
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
GLARE = 0.6


def run(path, animate=None, glare=None, threshold=0.9):
    ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Quality'].default_value = 'Medium'; gl.inputs['Threshold'].default_value = threshold
    gl.inputs['Strength'].default_value = GLARE if glare is None else glare; gl.inputs['Size'].default_value = 8
    ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], out.inputs[0])
    os.makedirs(OUT, exist_ok=True)
    fr = [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)
    for f in fr:
        t = f / (N - 1); p, l = path(t); cam.location = p; cam.rotation_euler = (Vector(l) - Vector(p)).normalized().to_track_quat('-Z', 'Y').to_euler()
        if animate: animate(t, Vector(p), Vector(l))
        sc.frame_set(f); sc.render.filepath = '%s/f_%03d.png' % (OUT, f); bpy.ops.render.render(write_still=True)
    print('DONE')
