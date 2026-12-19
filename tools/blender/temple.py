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
GLARE = 0.6
STONE = bumpy(mat('stone', (0.26, 0.15, 0.09), 0.75), 40, 0.25, (0.38, 0.25, 0.16))
FLOOR = bumpy(mat('floor', (0.14, 0.09, 0.06), 0.25), 10, 0.06, (0.24, 0.16, 0.11))
BRASS = mat('brass', (0.88, 0.62, 0.22), 0.28, 1.0)
MARI = [mat('m1', (1.0, 0.50, 0.04), 0.5, sss=0.3), mat('m2', (1.0, 0.74, 0.10), 0.5, sss=0.3), mat('m3', (0.92, 0.32, 0.04), 0.5, sss=0.3)]
KW = mat('kw', (0.96, 0.94, 0.90), 0.6); KR = mat('kr', (0.86, 0.12, 0.24), 0.6); KY = mat('ky', (0.98, 0.72, 0.08), 0.6)
DIYA = mat('diya', (0.50, 0.22, 0.10), 0.6)
GLOW = mat('glow', (1, .8, .5), 0.5, emit=(1.0, 0.70, 0.32), estr=2.5)
CY = 46
world((0.01, 0.008, 0.02), (0.02, 0.012, 0.025), (0.05, 0.03, 0.03), 0.4)
box((16, 130, 0.4), (0, 40, -0.2), FLOOR)
box((16, 130, 0.4), (0, 40, 4.7), STONE)
for sx in (-1, 1): box((0.5, 130, 5.2), (sx * 7.6, 40, 2.3), STONE)
box((16, 0.5, 5.2), (0, CY + 3.4, 2.3), STONE)
for k in range(17):
    y = -4 + k * 3.0
    box((15.4, 0.34, 0.34), (0, y, 4.35), STONE)   # roof beam
    for sx in (-1, 1):
        x = sx * 2.9
        box((0.95, 0.95, 0.3), (x, y, 0.15), STONE); cyl(0.29, 3.9, (x, y, 2.25), STONE, v=18)
        for z in (0.9, 3.35): cyl(0.33, 0.09, (x, y, z), BRASS, v=18)
        box((0.85, 0.85, 0.26), (x, y, 4.2), STONE)
        garland((x - sx * 0.1, y, 3.8), (x - sx * 0.1, y + 3.0, 3.8), 0.7, 14, MARI)
        for j in range(3):   # hanging strands
            gx = x - sx * (0.3 + 0.0 * j); gy = y + 0.75 + j * 0.75
            for i in range(7): ico(0.07, (gx, gy, 3.6 - i * 0.16 - 0.55 * math.sin(j)), random.choice(MARI), 1)
        lx, ly = sx * 1.5, y + 1.5                      # hanging brass lamp
        cyl(0.01, 1.3, (lx, ly, 3.9), BRASS, v=6); sph(0.17, (lx, ly, 3.2), BRASS, scale=(1, 1, .8), seg=12); sph(0.06, (lx, ly, 3.22), FLAME, scale=(1, 1, 1.6), seg=8)
        if k % 2 == 0: light('POINT', (lx, ly, 3.0), 90, (1.0, 0.62, 0.30))
        for q in range(2):                              # floor diyas
            dx, dy = sx * (1.2 + q * 0.25), y + 0.3 + q * 1.3
            cyl(0.12, 0.05, (dx, dy, 0.03), DIYA, v=12); sph(0.05, (dx, dy, 0.1), FLAME, scale=(1, 1, 1.7), seg=8)
for j in range(6):   # kolam rangoli on the floor
    cy = 1.5 + j * 8.0; rot = random.uniform(0, 3)
    for ring, (r, n, m) in enumerate(((0.5, 8, KR), (1.0, 18, KW), (1.5, 18, KY), (2.0, 28, KW), (2.5, 36, KR))):
        for i in range(n):
            a = rot + 6.283 * i / n + ring * 0.2; sph(0.06 + 0.015 * (ring % 2), (r * math.cos(a), cy + r * math.sin(a), 0.03), m, seg=8)
    for i in range(12): sph(0.05, (2.9 * math.cos(6.283 * i / 12), cy + 2.9 * math.sin(6.283 * i / 12), 0.03), KY, seg=8)
box((6.4, 6.0, 0.5), (0, CY, 0.25), STONE)                   # mandap
box((6.6, 6.2, 0.14), (0, CY, 0.55), BRASS)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 2.4, CY + sy * 2.2; cyl(0.15, 3.3, (x, y, 2.2), BRASS, v=14); cyl(0.26, 0.12, (x, y, 0.62), BRASS, v=14)
        for i in range(10): ico(0.1, (x + 0.2 * math.cos(i), y + 0.2 * math.sin(i), 3.6 - i * 0.12), random.choice(MARI), 1)
box((6.0, 5.8, 0.18), (0, CY, 3.9), BRASS)
garland((-2.4, CY - 2.2, 3.5), (2.4, CY - 2.2, 3.5), 0.8, 26, MARI, 0.1)
for sx in (-1, 1): garland((sx * 2.4, CY - 2.2, 3.5), (sx * 2.4, CY + 2.2, 3.5), 0.6, 18, MARI, 0.1)
box((5.2, 0.08, 3.0), (0, CY + 2.9, 2.2), GLOW)
for i in range(60): sph(0.03, (-2.5 + 5.0 * i / 59, CY - 2.3, 3.55 - 0.3 * math.sin(math.pi * i / 59)), BULB, seg=6)
light('POINT', (0, CY + 1.6, 2.4), 700, (1.0, 0.68, 0.34), 0.8)
for i in range(7): sph(0.17, (-1.2 + 0.4 * i, CY - 0.5, 0.75), FLAME, scale=(1, 1, 1.5), seg=8)      # row of lamps on the mandap
camlight = light('POINT', (0, 0, 2), 55, (1.0, 0.78, 0.55), 0.5)

cd = bpy.data.cameras.new('cam'); cd.lens = 24 if FMT == 'portrait' else 28; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.5; cd.dof.focus_distance = 10
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam

def path(t):
    y = -5 + 42 * (t * 0.88 + 0.12 * sm(t)); x = 0.22 * math.sin(t * 6) * (1 - sm((t - .8) / .2))
    z = 1.55 + 0.04 * math.sin(t * 38) + 0.35 * sm((t - .85) / .15)
    return Vector((x, y, z)), Vector((x * 0.3, y + 18, 1.7 + 0.8 * sm((t - .86) / .14)))
def animate(t, p): camlight.location = (p.x, p.y + 0.8, p.z + 0.6)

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
