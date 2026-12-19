"""Sunset Shore: a flower-lined aisle on a beach at sunset, torches and glass lanterns, lanterns floating on the sea,
ending at a draped floral canopy facing the sun. Blender -b -P shore.py -- <out> <f0> <f1>  env FMT, FRAMES, SAMPLES, NFRAMES"""
import bpy, math, random, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = argv[0], int(argv[1]), int(argv[2])
FMT = os.environ.get('FMT', 'portrait'); N = int(os.environ.get('NFRAMES', 180)); SAMPLES = int(os.environ.get('SAMPLES', 28))
random.seed(9)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.device = 'GPU'
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'METAL')
sc.cycles.max_bounces = 5; sc.cycles.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y = (540, 960) if FMT == 'portrait' else (960, 540)
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = float(os.environ.get('EXPO', -0.3))

def mat(name, color, rough=0.6, metal=0.0, emit=None, estr=5.0, sss=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m
def bumpy(m, scale, strength, c2=None, detail=2.0):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    if c2:
        cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*b.inputs['Base Color'].default_value[:3], 1); cr.color_ramp.elements[1].color = (*c2, 1)
        nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

SAND = bumpy(mat('sand', (0.40, 0.25, 0.17), 0.85), 60, 0.35, (0.52, 0.34, 0.22))
SEA = bumpy(mat('sea', (0.02, 0.05, 0.09), 0.06), 3.5, 0.18, None, 6)
RUNNER = bumpy(mat('runner', (0.92, 0.88, 0.84), 0.8), 30, 0.1)
WOOD = mat('wood', (0.35, 0.22, 0.12), 0.7)
WHITE = mat('white', (0.90, 0.87, 0.82), 0.6)
FABRIC = mat('fabric', (0.95, 0.92, 0.88), 0.7, sss=0.3)
GOLD = mat('gold', (0.92, 0.70, 0.30), 0.3, 1.0)
LEAF = mat('leaf', (0.06, 0.20, 0.06), 0.6, sss=0.2)
ROSES = [mat('r1', (0.92, 0.45, 0.55), 0.5, sss=0.3), mat('r2', (0.98, 0.88, 0.86), 0.5, sss=0.3), mat('r3', (0.98, 0.65, 0.42), 0.5, sss=0.3), mat('r4', (0.80, 0.18, 0.30), 0.5, sss=0.3)]
PETAL = mat('petal', (0.95, 0.55, 0.62), 0.5, sss=0.4)
SUNM = mat('sun', (1, 1, 1), 0.5, emit=(1.0, 0.62, 0.28), estr=18)
FLAME = mat('flame', (1, .6, .2), 0.5, emit=(1.0, 0.55, 0.15), estr=45)
LANT = mat('lant', (1, .8, .5), 0.5, emit=(1.0, 0.68, 0.32), estr=14)
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.82, 0.55), estr=26)

def add(op, **kw): getattr(bpy.ops.mesh, op)(**kw); return bpy.context.active_object
def sph(r, loc, m, scale=(1, 1, 1), seg=10):
    o = add('primitive_uv_sphere_add', radius=r, segments=seg, ring_count=max(5, seg // 2), location=loc); o.scale = scale; o.data.materials.append(m); return o
def ico(r, loc, m, sub=1): o = add('primitive_ico_sphere_add', radius=r, subdivisions=sub, location=loc); o.data.materials.append(m); return o
def cyl(r, h, loc, m, rot=(0, 0, 0), v=16): o = add('primitive_cylinder_add', radius=r, depth=h, vertices=v, location=loc); o.rotation_euler = rot; o.data.materials.append(m); return o
def box(sz, loc, m): o = add('primitive_cube_add', size=1, location=loc); o.scale = sz; o.data.materials.append(m); return o
def cluster(c, n=26, rad=0.35):
    for i in range(n):
        p = (c[0] + random.uniform(-rad, rad), c[1] + random.uniform(-rad, rad), c[2] + random.uniform(-rad * .6, rad * .6))
        (ico(0.09, p, LEAF) if random.random() < 0.35 else ico(random.uniform(0.07, 0.11), p, random.choice(ROSES), 2))

# ---------- sky ----------
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; nt = sc.world.node_tree
bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], cr.inputs['Fac'])
els = cr.color_ramp.elements; els[0].position = 0.495; els[0].color = (1.0, 0.42, 0.12, 1); els[1].position = 0.78; els[1].color = (0.10, 0.10, 0.30, 1)
for pos, c in ((0.515, (1.0, 0.36, 0.22)), (0.55, (0.86, 0.28, 0.40)), (0.62, (0.42, 0.18, 0.46))):
    e = els.new(pos); e.color = (*c, 1)
nt.links.new(cr.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.9
sph(10, (-14, 230, 3.5), SUNM, seg=32)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.2; sun.color = (1.0, 0.6, 0.35); sun.angle = math.radians(2)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(86), 0, math.radians(183)); sc.collection.objects.link(so)

# ---------- beach and sea ----------
box((200, 36, 0.4), (0, -22, -0.2), SAND)
box((400, 400, 0.1), (0, 160, -0.42), SEA)
box((3.8, 38, 0.18), (0, 15, -0.09), WOOD)   # pier deck
for k in range(13):
    for sx in (-1, 1): cyl(0.12, 1.6, (sx * 1.9, -2 + k * 3, -0.6), WOOD, v=10)
for i in range(40):   # gentle dunes / footprints of light
    box((random.uniform(2, 6), random.uniform(2, 5), 0.3), (random.choice((-1, 1)) * random.uniform(5, 30), random.uniform(-38, -8), -0.12), SAND)

# ---------- aisle ----------
box((1.6, 33, 0.02), (0, 12.5, 0.01), RUNNER)
for i in range(260): sph(0.045, (random.uniform(-0.75, 0.75), random.uniform(-4, 29), 0.03), PETAL, scale=(1, .7, .2), seg=8)
for k in range(11):
    y = -2 + k * 2.6
    for sx in (-1, 1):
        x = sx * 1.4
        cyl(0.11, 0.7, (x, y, 0.35), WHITE); cyl(0.2, 0.12, (x, y, 0.76), WHITE); cluster((x, y, 0.92), 18, 0.24)
        cyl(0.025, 1.6, (x + sx * 0.2, y + 1.4, 0.8), GOLD, v=8)      # shepherd hook with a glass lantern
        cyl(0.11, 0.24, (x + sx * 0.2, y + 1.4, 1.5), LANT, v=12); cyl(0.13, 0.04, (x + sx * 0.2, y + 1.4, 1.64), GOLD, v=12)
        cyl(0.04, 1.8, (x + sx * 0.45, y + 0.7, 0.9), WOOD, v=8)        # torch on the pier edge
        sph(0.09, (x + sx * 0.45, y + 0.7, 1.9), FLAME, scale=(1, 1, 1.8), seg=10)

# ---------- canopy ----------
CY = 31
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(0.08, 3.4, (sx * 1.9, CY + sy * 1.0, 1.7), WOOD, v=10)
for sy in (-1, 1): cyl(0.07, 4.0, (0, CY + sy * 1.0, 3.4), WOOD, rot=(0, math.pi / 2, 0), v=10)
for sx in (-1, 1): cyl(0.07, 2.2, (sx * 1.9, CY, 3.4), WOOD, rot=(math.pi / 2, 0, 0), v=10)
for sx in (-1, 1):                                                 # draped fabric hanging from the side beams
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=14, y_subdivisions=24, size=1, location=(0, 0, 0)); g = bpy.context.active_object
    for v in g.data.vertices:
        u, w = v.co.x + 0.5, v.co.y + 0.5
        v.co.x = sx * 1.95 + 0.12 * math.sin(w * 18) * (1 - u) + sx * 0.25 * (1 - u) ** 2; v.co.y = CY + (w - 0.5) * 2.0 * (0.6 + 0.4 * u); v.co.z = 3.35 - (1 - u) * 3.3
    g.data.materials.append(FABRIC); bpy.ops.object.shade_smooth()
for c in ((-1.9, CY - 1.0, 3.3), (1.9, CY - 1.0, 3.3), (0, CY - 1.0, 3.45), (-1.0, CY - 1.0, 3.42), (1.0, CY - 1.0, 3.42)): cluster(c, 40, 0.38)
for i in range(70):
    t = i / 69; sph(0.025, (-1.9 + 3.8 * t, CY - 1.05, 3.3 - 0.25 * math.sin(math.pi * t)), BULB, seg=6)

# ---------- lanterns on the sea, and rising ----------
floats = []
for i in range(90):
    p = Vector((random.choice((-1, 1)) * random.uniform(2.6, 30), random.uniform(0, 150), -0.3)); o = cyl(0.16, 0.22, p, LANT, v=10); floats.append((o, p.copy(), random.uniform(0, 6.28)))
rising = []
for i in range(36):
    p = Vector((random.uniform(-20, 20), random.uniform(40, 120), random.uniform(2, 18))); o = cyl(0.3, 0.55, p, LANT, v=10); rising.append((o, p.copy(), random.uniform(.6, 1.3)))

# ---------- camera ----------
cd = bpy.data.cameras.new('cam'); cd.lens = 24 if FMT == 'portrait' else 28; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.5; cd.dof.focus_distance = 12
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def sm(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def path(t):
    y = -7 + 34 * (t * 0.85 + 0.15 * sm(t)); x = 0.25 * math.sin(t * 7) * (1 - sm((t - .8) / .2))
    z = 1.6 + 0.04 * math.sin(t * 40) + 0.5 * sm((t - .82) / .18)
    return Vector((x, y, z)), Vector((x * 0.3, y + 20, 1.9 + 1.6 * sm((t - .84) / .16)))

ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Quality'].default_value = 'Medium'; gl.inputs['Threshold'].default_value = 0.9; gl.inputs['Strength'].default_value = 0.55; gl.inputs['Size'].default_value = 8
ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], out.inputs[0])

os.makedirs(OUT, exist_ok=True)
FR = [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)
for f in FR:
    t = f / (N - 1); p, l = path(t); cam.location = p; cam.rotation_euler = (l - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    for o, p0, ph in floats: o.location = (p0.x + 0.4 * math.sin(t * 6 + ph), p0.y + 1.5 * t, -0.27 + 0.04 * math.sin(t * 20 + ph))
    for o, p0, sp in rising: o.location = (p0.x + 0.5 * math.sin(t * 4 + sp), p0.y, p0.z + 10 * t * sp)
    sc.frame_set(f); sc.render.filepath = '%s/f_%03d.png' % (OUT, f); bpy.ops.render.render(write_still=True)
print('DONE')
