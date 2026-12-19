"""Vinyl Love: a vintage record player in a warm retro room at night. The camera starts at needle height, skimming the shining
grooves of the spinning record beside the stylus, then lifts and pulls away to reveal the turntable, a stack of sleeves, a lamp,
fairy lights and city lights through the window.
Blender -b -P vinyl.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def vinyl_mat():
    """Black vinyl with visible grooves: fine rings drive bump and alternate the gloss; a few wide smooth bands mark the tracks."""
    m = mat('vinyl', (0.010, 0.010, 0.012), 0.2); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.inputs['Scale'].default_value = 140; w.inputs['Distortion'].default_value = 0.0
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    trk = nt.nodes.new('ShaderNodeTexWave'); trk.wave_type = 'RINGS'; trk.inputs['Scale'].default_value = 4.5; trk.wave_profile = 'SAW'
    nt.links.new(tc.outputs['Object'], trk.inputs['Vector'])
    gate = nt.nodes.new('ShaderNodeMath'); gate.operation = 'GREATER_THAN'; gate.inputs[1].default_value = 0.06; nt.links.new(trk.outputs['Fac'], gate.inputs[0])
    g = nt.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; nt.links.new(w.outputs['Fac'], g.inputs[0]); nt.links.new(gate.outputs['Value'], g.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(g.outputs['Value'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.12; rr.inputs['To Max'].default_value = 0.42
    nt.links.new(g.outputs['Value'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    return m


VINYL = vinyl_mat()
LABEL = mat('label', (0.62, 0.06, 0.10), 0.5)
LABEL2 = mat('label2', (0.95, 0.85, 0.6), 0.4)
GOLD = mat('gold', (0.95, 0.72, 0.36), 0.25, 1.0)
CHROME = mat('chrome', (0.85, 0.86, 0.9), 0.12, 1.0)
WOOD = bumpy(mat('wood', (0.30, 0.15, 0.07), 0.45), 3, 0.05, (0.22, 0.10, 0.05), 6)
WOOD2 = bumpy(mat('wood2', (0.42, 0.22, 0.10), 0.5), 3, 0.05, (0.30, 0.15, 0.07), 6)
FELT = mat('felt', (0.05, 0.05, 0.05), 0.95)
WALL = bumpy(mat('wall', (0.03, 0.13, 0.14), 0.9), 4, 0.1, (0.02, 0.10, 0.11), 3)
RUG = bumpy(mat('rug', (0.55, 0.32, 0.12), 0.95), 50, 0.2, (0.45, 0.10, 0.08), 3)
SLEEVES = [mat('s%d' % i, c, 0.5) for i, c in enumerate([(0.85, 0.45, 0.10), (0.10, 0.35, 0.45), (0.80, 0.70, 0.55), (0.55, 0.12, 0.20), (0.20, 0.45, 0.30)])]
SHADE = mat('shade', (0.95, 0.75, 0.45), 0.6, emit=(1.0, 0.65, 0.30), estr=3)
FAIRY = mat('fairy', (1, .9, .7), 0.5, emit=(1.0, 0.75, 0.40), estr=16)
CITY = [mat('c%d' % i, (1, 1, 1), 0.5, emit=c, estr=8) for i, c in enumerate([(1.0, 0.75, 0.45), (0.6, 0.75, 1.0), (1.0, 0.5, 0.4)])]
NIGHT = mat('night', (0, 0, 0), 1.0, emit=(0.015, 0.025, 0.06), estr=1)
LEAF = mat('leaf', (0.08, 0.25, 0.08), 0.6, sss=0.2)
glow(SHADE, FAIRY, NIGHT, *CITY)
world((0.02, 0.012, 0.01), (0.03, 0.018, 0.012), (0.04, 0.025, 0.015), 0.5, 0.47, 0.55, 0.8)

# the turntable (record radius 1.5, centre at origin, top of record at z=0)
box((4.6, 3.6, 0.5), (0.4, 0, -0.42), WOOD, bevel=0.06)
cyl(1.58, 0.1, (0, 0, -0.1), CHROME, v=96)
cyl(1.55, 0.03, (0, 0, -0.035), FELT, v=96)
REC = empty((0, 0, 0))
parent(smooth(cyl(1.5, 0.02, (0, 0, -0.01), VINYL, v=128)), REC)
parent(cyl(0.5, 0.022, (0, 0, -0.008), LABEL, v=64), REC)
parent(torus(0.42, 0.012, (0, 0, 0.004), LABEL2), REC)
parent(torus(0.3, 0.006, (0, 0, 0.004), LABEL2), REC)
for k in range(5):                                                       # little gold marks on the label so the spin reads
    a = k * 2 * math.pi / 5; parent(box((0.12, 0.03, 0.004), (0.18 * math.cos(a), 0.18 * math.sin(a), 0.004), LABEL2, rot=(0, 0, a)), REC)
cyl(0.03, 0.06, (0, 0, 0.02), CHROME, v=12)
# tonearm from the back right, stylus resting at radius ~1.15
PIV = Vector((2.0, 1.3, 0.25))
cyl(0.18, 0.4, (PIV.x, PIV.y, 0.0), CHROME, v=24); cyl(0.12, 0.15, (PIV.x, PIV.y, 0.25), CHROME, v=24)
stylus = Vector((0.55, -1.0, 0.03))
d = stylus - PIV; d.z = 0; L = d.length; ang = math.atan2(d.y, d.x)
cyl(0.03, L - 0.3, ((PIV.x + stylus.x) / 2 + 0.1 * math.cos(ang), (PIV.y + stylus.y) / 2 + 0.1 * math.sin(ang), 0.2), CHROME, rot=(0, math.pi / 2, ang), v=12)
cyl(0.09, 0.35, (PIV.x - 0.3 * math.cos(ang), PIV.y - 0.3 * math.sin(ang), 0.2), CHROME, rot=(0, math.pi / 2, ang), v=16)   # counterweight
box((0.3, 0.12, 0.06), (stylus.x, stylus.y, 0.12), CHROME, rot=(0, 0, ang + 0.4), bevel=0.01)
box((0.08, 0.06, 0.08), (stylus.x, stylus.y, 0.06), GOLD)
cone(0.012, 0.05, (stylus.x, stylus.y, 0.02), GOLD, v=8, rot=(math.pi, 0, 0))
for k, x in enumerate((2.3, 2.6)): cyl(0.08, 0.06, (x, -1.4, -0.14), CHROME, v=16)

# sideboard, room, props
box((9, 4.5, 0.12), (0.5, 0, -0.73), WOOD2)
box((9, 4.5, 2.4), (0.5, 0, -2.0), WOOD2)
box((40, 40, 0.1), (0, 0, -3.25), RUG)
box((40, 0.3, 14), (0, 3.2, 3.5), WALL)
box((0.3, 40, 14), (-7.5, 0, 3.5), WALL)
# window with night city
box((5.0, 0.1, 3.4), (2.5, 3.0, 3.0), NIGHT)
for x in (0.0, 2.5, 5.0): box((0.12, 0.2, 3.5), (x, 2.95, 3.0), WOOD)
for z in (1.3, 4.7): box((5.2, 0.2, 0.12), (2.5, 2.95, z), WOOD)
for i in range(160):
    sph(random.uniform(0.02, 0.05), (random.uniform(0.1, 4.9), 2.93 - random.uniform(0, 0.02), random.uniform(1.4, 2.9) + (0.6 if random.random() < 0.2 else 0)), CITY[i % 3], seg=4)
# lamp
cyl(0.35, 0.08, (-2.9, 1.2, -0.63), GOLD, v=24); cyl(0.04, 2.2, (-2.9, 1.2, 0.5), GOLD, v=8)
cone(0.9, 0.9, (-2.9, 1.2, 1.9), SHADE, v=32, r2=0.45)
light('POINT', (-2.9, 1.2, 1.7), 220, (1.0, 0.68, 0.38), 0.4)
# record sleeves stacked and leaning
for k in range(5):
    box((2.2, 2.2, 0.035), (-3.0 + random.uniform(-.1, .1), -0.9, -0.64 + 0.04 * k), SLEEVES[k], rot=(0, 0, random.uniform(-.25, .25)))
for k in range(4):
    box((0.04, 2.2, 2.2), (4.2 + 0.08 * k, 1.0, 0.45), SLEEVES[(k + 2) % 5], rot=(0, -0.18 - 0.03 * k, 0))
# plant
cyl(0.35, 0.6, (-5.5, 1.8, -0.4), WOOD, v=16)
for k in range(18):
    a = random.uniform(0, 2 * math.pi); u = random.uniform(.3, 1)
    lf = sph(0.35, (-5.5 + 0.5 * u * math.cos(a), 1.8 + 0.5 * u * math.sin(a), 0.2 + u * 1.2), LEAF, scale=(1, 0.35, 0.08), seg=8); lf.rotation_euler = (0.5, -0.6, a)
# fairy lights swagged on the wall
for s in range(3):
    for j in range(40):
        u = j / 39; x = lerp(-7, 6, u); sph(0.04, (x, 3.0, 6.0 - s * 0.5 - 0.6 * math.sin(math.pi * ((u * 3) % 1))), FAIRY, seg=6)
key = light('AREA', (3, -4, 4), 320, (1.0, 0.86, 0.7), 3); key.rotation_euler = (math.radians(50), 0, math.radians(35))
rim = light('AREA', (-2, 3, 1.5), 120, (1.0, 0.6, 0.35), 2); rim.rotation_euler = (math.radians(-70), 0, math.radians(200))
cd.dof.aperture_fstop = 2.0

# camera: groove-level skim behind the stylus, then lift and pull back
S = stylus
# a soft panel low beyond the record, hidden from the camera: its reflection rakes across the grooves in the close-up
gl = light('AREA', S + Vector((3.0, 1.4, 0.35)), 160, (1.0, 0.82, 0.62), 1.6)
gl.rotation_euler = (Vector((S.x - 0.2, S.y - 0.1, 0.0)) - gl.location).to_track_quat('-Z', 'Y').to_euler()
gl2 = light('AREA', S + Vector((2.0, 0.9, 1.3)), 110, (1.0, 0.8, 0.6), 2.4)
gl2.rotation_euler = (Vector((S.x - 0.4, S.y - 0.2, 0.0)) - gl2.location).to_track_quat('-Z', 'Y').to_euler()
K = [(0.00, (S.x - 0.55, S.y - 0.25, 0.06), (S.x + 0.1, S.y + 0.05, 0.03)),
     (0.22, (S.x - 0.75, S.y - 0.55, 0.12), (S.x, S.y, 0.04)),
     (0.55, (-0.8, -2.6, 0.9), (0.3, -0.2, 0.0)),
     (1.00, (-1.6, -5.6 if PORTRAIT else -5.0, 2.6), (0.4, 0.4, 0.2))]


def path(t):
    return keys(K, t)


def animate(t, p, l):
    REC.rotation_euler = (0, 0, -t * 2 * math.pi * 3.0)
    cd.dof.focus_distance = (Vector(S) - p).length if t < 0.5 else lerp((Vector(S) - p).length, (l - p).length, sm((t - 0.5) / 0.5))
    cd.dof.aperture_fstop = lerp(3.2, 4.0, sm(t))


run(path, animate, glare=0.6, threshold=0.9)
