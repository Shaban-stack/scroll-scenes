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
sc.view_settings.exposure = float(os.environ.get('EXPO', -0.55))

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


def cone(r, h, loc, m, v=10): o = add('primitive_cone_add', vertices=v, radius1=r, radius2=0, depth=h, location=loc); o.data.materials.append(m); return o
def rbox(sz, loc, m, rot=(0, 0, 0)): o = box(sz, loc, m); o.rotation_euler = rot; return o
def garland(p0, p1, sag, n, mats, r=0.08):
    for i in range(n + 1):
        u = i / n; q = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u - sag * math.sin(math.pi * u))
        ico(r * random.uniform(.85, 1.2), q, random.choice(mats), 1)

def sm(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def light(kind, loc, energy, color=(1, .7, .4), size=0.3):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = color
    if kind == 'POINT': l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o); return o
def world(top, mid, hor, strength=0.9, z0=0.47, z1=0.62, z2=0.85):
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; nt = sc.world.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector']); nt.links.new(sep.outputs['Z'], cr.inputs['Fac'])
    els = cr.color_ramp.elements; els[0].position = z0; els[0].color = (*hor, 1); els[1].position = z2; els[1].color = (*top, 1)
    e = els.new(z1); e.color = (*mid, 1)
    nt.links.new(cr.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
GLARE = 0.5
SNOW = bumpy(mat('snow', (0.80, 0.86, 0.96), 0.55, sss=0.2), 22, 0.12, (0.94, 0.97, 1.0))
LANE = bumpy(mat('lane', (0.62, 0.68, 0.84), 0.5), 30, 0.08, (0.74, 0.80, 0.94))
PINE = mat('pine', (0.03, 0.13, 0.09), 0.7); PINE2 = mat('pine2', (0.05, 0.19, 0.12), 0.7)
CAP = mat('cap', (0.9, 0.94, 1.0), 0.6)
LOG = mat('log', (0.30, 0.17, 0.09), 0.8)
WARM = mat('warm', (1, .8, .5), 0.5, emit=(1.0, 0.72, 0.34), estr=4)
SNOWF = mat('snowf', (1, 1, 1), 0.5, emit=(0.85, 0.92, 1.0), estr=4)
FAIRY = mat('fairy', (1, .9, .7), 0.5, emit=(1.0, 0.82, 0.5), estr=40)
RED = mat('red', (0.7, 0.08, 0.10), 0.6)
CY = 52
world((0.015, 0.025, 0.09), (0.07, 0.10, 0.26), (0.22, 0.28, 0.52), 0.9, 0.47, 0.6, 0.85)
moon = sph(7, (-40, 260, 120), mat('moon', (1, 1, 1), 0.5, emit=(0.85, 0.92, 1.0), estr=14), seg=32)
ml = bpy.data.lights.new('moon', 'SUN'); ml.energy = 1.6; ml.color = (0.62, 0.72, 1.0); ml.angle = math.radians(3)
mo = bpy.data.objects.new('moon', ml); mo.rotation_euler = (math.radians(62), 0, math.radians(-155)); sc.collection.objects.link(mo)
box((300, 300, 0.4), (0, 60, -0.2), SNOW)
for i in range(45): box((random.uniform(3, 9), random.uniform(3, 8), random.uniform(.25, .5)), (random.choice((-1, 1)) * random.uniform(6, 34), random.uniform(-10, 80), -0.12), SNOW)
box((2.6, 70, 0.03), (0, 24, 0.01), LANE)
def pine(x, y, h):
    cyl(0.12 * h / 4, h * 0.25, (x, y, h * 0.12), LOG, v=8)
    for k in range(5):
        r = (0.62 - k * 0.1) * h / 3.2; z = h * (0.18 + k * 0.17)
        cone(r, h * 0.34, (x, y, z + h * 0.15), random.choice((PINE, PINE2)), 11)
        cone(r * 0.72, h * 0.16, (x, y, z + h * 0.22), CAP, 11)
for i in range(140):
    x = random.choice((-1, 1)) * random.uniform(4.2, 34); y = random.uniform(-12, 85)
    if abs(x) < 6 and y > CY - 6: continue
    pine(x, y, random.uniform(3.2, 8.0))
for k in range(14):
    y = -3 + k * 3.4
    for sx in (-1, 1):
        x = sx * 1.7
        cyl(0.05, 2.3, (x, y, 1.15), LOG, v=8); sph(0.14, (x, y, 2.4), FAIRY, seg=10)
        if k % 2 == 0: light('POINT', (x, y, 2.3), 60, (1.0, 0.75, 0.42))
        if k < 13: garland((x, y, 2.28), (x, y + 3.4, 2.28), 0.35, 12, [FAIRY], 0.035)
    if k < 13:
        for u in range(3): sph(0.12, (0.0, y + 0.6 + u * 1.0, 2.2 + 0.0), FAIRY, seg=6) if False else None
# cabin
box((7, 5.4, 3.2), (0, CY, 1.6), LOG)
rbox((7.8, 3.5, 0.34), (0, CY - 1.15, 4.05), CAP, (math.radians(38), 0, 0)); rbox((7.8, 3.5, 0.34), (0, CY + 1.15, 4.05), CAP, (math.radians(-38), 0, 0))
box((6.9, 0.3, 1.5), (0, CY - 2.65, 3.75), LOG); box((6.9, 0.3, 1.5), (0, CY + 2.65, 3.75), LOG)
box((0.7, 0.7, 2.0), (2.3, CY + 1.4, 4.4), LOG); box((0.9, 0.9, 0.2), (2.3, CY + 1.4, 5.45), CAP)
box((1.1, 0.12, 2.0), (0, CY - 2.72, 1.0), WARM)
for sx in (-1, 1): box((1.2, 0.1, 1.2), (sx * 2.2, CY - 2.72, 1.7), WARM)
for i in range(30): sph(0.04, (-3.7 + 7.4 * i / 29, CY - 2.85, 3.0 - 0.12 * math.sin(math.pi * i / 29)), FAIRY, seg=6)
light('POINT', (0, CY - 4.2, 1.6), 600, (1.0, 0.70, 0.38), 0.7)
for sx in (-1, 1):   # lit trees by the cabin
    x = sx * 5.2; cone(1.3, 4.2, (x, CY - 3.5, 2.2), PINE, 12); cone(1.0, 1.5, (x, CY - 3.5, 3.6), CAP, 12)
    for i in range(34):
        a = random.uniform(0, 6.28); h = random.uniform(0.3, 3.8); r = 1.25 * (1 - h / 4.4)
        sph(0.045, (x + r * math.cos(a), CY - 3.5 + r * math.sin(a), 0.3 + h), FAIRY, seg=6)
    box((0.6, 0.6, 0.5), (x, CY - 3.5, 0.25), RED)
camlight = light('POINT', (0, 0, 2), 90, (0.80, 0.86, 1.0), 0.5)
flakes = [(random.uniform(-7, 7), random.uniform(0.6, 15), random.uniform(0, 7), sph(0.028, (0, 0, 0), SNOWF, seg=6)) for _ in range(420)]

cd = bpy.data.cameras.new('cam'); cd.lens = 24 if FMT == 'portrait' else 28; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.5; cd.dof.focus_distance = 10
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam

def path(t):
    y = -6 + 46 * (t * 0.9 + 0.1 * sm(t)); x = 0.18 * math.sin(t * 6) * (1 - sm((t - .8) / .2))
    z = 1.55 + 0.04 * math.sin(t * 38) + 0.3 * sm((t - .85) / .15)
    return Vector((x, y, z)), Vector((x * 0.3, y + 18, 1.9 + 0.5 * sm((t - .86) / .14)))
def animate(t, p):
    camlight.location = (p.x, p.y + 0.5, p.z + 0.8)
    for ox, oy, oz, o in flakes: o.location = (p.x + ox + 0.5 * math.sin(t * 9 + oz), p.y + oy, p.z - 1.2 + ((oz - 14 * t) % 7))

ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); out = ng.nodes.new('NodeGroupOutput')
gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Quality'].default_value = 'Medium'; gl.inputs['Threshold'].default_value = 0.9; gl.inputs['Strength'].default_value = GLARE; gl.inputs['Size'].default_value = 8
ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], out.inputs[0])
os.makedirs(OUT, exist_ok=True)
FR = [int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)
for f in FR:
    t = f / (N - 1); p, l = path(t); cam.location = p; cam.rotation_euler = (l - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    animate(t, p)
    sc.frame_set(f); sc.render.filepath = '%s/f_%03d.png' % (OUT, f); bpy.ops.render.render(write_still=True)
print('DONE')
