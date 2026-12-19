"""Snow Globe: a cozy room on a winter night, candles and fairy lights, a snow globe on a walnut table. The camera pushes in
through the glass into the miniature inside: a snowy village of red-roofed cottages and pines, lamp posts glowing along the
path, snow drifting down, ending at the lit door of a little white chapel.
Blender -b -P globe.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

WOOD = bumpy(mat('wood', (0.16, 0.08, 0.04), 0.35), 3, 0.08, (0.11, 0.05, 0.03), 6)
BASE = bumpy(mat('base', (0.24, 0.12, 0.05), 0.3), 8, 0.08, (0.16, 0.08, 0.04))
GOLD = mat('gold', (0.95, 0.74, 0.38), 0.22, 1.0)
WALL = bumpy(mat('wall', (0.22, 0.07, 0.06), 0.9), 30, 0.1, (0.17, 0.05, 0.05))
SNOW = bumpy(mat('snow', (0.90, 0.92, 0.97), 0.6, sss=0.2), 6, 0.25, (0.80, 0.84, 0.93), 4)
PINE = [mat('p0', (0.03, 0.13, 0.07), 0.8), mat('p1', (0.05, 0.19, 0.09), 0.8)]
CHALK = mat('chalk', (0.93, 0.89, 0.83), 0.7)
ROOF = mat('roof', (0.50, 0.09, 0.08), 0.6)
WIN = mat('win', (1, .8, .5), 0.5, emit=(1.0, 0.64, 0.28), estr=9)
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.76, 0.42), estr=18)
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.62, 0.22), estr=30)
WAX = mat('wax', (0.95, 0.90, 0.80), 0.5, sss=0.4)
FLAKE = mat('flake', (1, 1, 1), 0.5, emit=(0.9, 0.95, 1.0), estr=1.2)
NIGHT = mat('night', (0.02, 0.04, 0.10), 1.0, emit=(0.03, 0.07, 0.20), estr=1.0)
FRAME = mat('frame', (0.85, 0.82, 0.76), 0.6)
BERRY = mat('berry', (0.60, 0.03, 0.05), 0.3)
glow(WIN, BULB, FLAME, FLAKE, NIGHT)
world((0.01, 0.012, 0.02), (0.015, 0.015, 0.025), (0.02, 0.016, 0.016), 0.4)


def glass_mat():
    """Clear glass as a fresnel-weighted transparent surface: faint face-on, bright at the rim, and it lets light through."""
    m = mat('glass', (1, 1, 1), 0.02); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.05; mr.inputs['To Max'].default_value = 0.55
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Alpha'])
    return m


GLASS = glass_mat()

# the room: walnut table, deep red wall, a night window, fairy lights
box((14, 7, 0.1), (0, 1.5, -0.05), WOOD)
box((16, 0.2, 9), (0, 4.6, 3.5), WALL)
box((1.8, 0.05, 2.4), (-1.9, 4.48, 2.5), NIGHT)
for x in (-2.85, -1.9, -0.95): box((0.08, 0.08, 2.5), (x, 4.44, 2.5), FRAME)
for z in (1.27, 2.5, 3.73): box((1.98, 0.08, 0.08), (-1.9, 4.44, z), FRAME)
for k in range(60):
    sph(0.012, (-1.9 + random.uniform(-0.85, 0.85), 4.46, 2.5 + random.uniform(-1.15, 1.15)), FLAKE, seg=6)
for zs, sag in ((3.5, 0.5), (3.0, 0.4), (2.4, 0.35)):
    for xa in (-6.0, -2.0, 2.0):
        a = Vector((xa, 4.4, zs)); b = Vector((xa + 4.0, 4.4, zs))
        for k in range(33):
            u = k / 32; sph(0.025, a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))), BULB, seg=6)
light('POINT', (-2, 4.0, 3.0), 30, (1.0, 0.72, 0.4), 1.0)
light('POINT', (2, 4.0, 3.0), 30, (1.0, 0.72, 0.4), 1.0)
key = light('AREA', (-2.4, -2.6, 3.2), 120, (1.0, 0.78, 0.55), 2.0); key.rotation_euler = (math.radians(50), 0, math.radians(-40))
moon = light('AREA', (-1.9, 3.6, 3.4), 40, (0.6, 0.72, 1.0), 1.5); moon.rotation_euler = (math.radians(-40), 0, 0)

for (x, y, h) in [(-1.0, 0.4, 0.34), (-1.35, 1.3, 0.55), (1.1, 0.85, 0.42), (1.5, 0.1, 0.28), (0.55, 1.9, 0.62), (-0.4, 2.2, 0.48)]:
    smooth(cyl(0.11, h, (x, y, h / 2), WAX, v=20)); sph(0.025, (x, y, h + 0.06), FLAME, scale=(1, 1, 2.0), seg=8)
    light('POINT', (x, y, h + 0.12), 4, (1.0, 0.62, 0.3), 0.05)
for k in range(26):                                                # pine sprigs and berries around the base
    a = random.uniform(0, 2 * math.pi); r = random.uniform(1.0, 1.35)
    c = cone(0.05, 0.3, (r * math.cos(a), r * math.sin(a), 0.03), PINE[k % 2], v=6); c.rotation_euler = (math.pi / 2, 0, a + random.uniform(-1, 1))
    if k % 2: sph(0.03, (r * math.cos(a) + 0.08, r * math.sin(a), 0.03), BERRY, seg=8)

# the globe: walnut base, gold ring and plaque, glass sphere
CZ, R = 1.25, 1.0
smooth(cyl(0.92, 0.42, (0, 0, 0.21), BASE, v=48)); smooth(cyl(0.98, 0.06, (0, 0, 0.03), BASE, v=48))
torus(0.88, 0.035, (0, 0, 0.43), GOLD); torus(0.96, 0.02, (0, 0, 0.07), GOLD)
box((0.5, 0.02, 0.14), (0, -0.935, 0.22), GOLD)
smooth(sph(R, (0, 0, CZ), GLASS, seg=64))


# the village inside
def gz(x, y):
    r = math.hypot(x, y); return 0.55 + 0.23 * math.sqrt(max(0.0, 1 - (r / 0.92) ** 2))


smooth(sph(0.92, (0, 0, 0.55), SNOW, scale=(1, 1, 0.25), seg=48))


def house(x, y, w, d, h, rz=0.0, steeple=False):
    z = gz(x, y) - 0.01; e = empty((x, y, z)); e.rotation_euler = (0, 0, rz); ps = []
    ps.append(box((w, d, h), (0, 0, h / 2), CHALK))
    pitch = math.radians(38); rl = (w / 2) / math.cos(pitch) + 0.015
    for sx in (-1, 1):
        ps.append(box((rl, d + 0.03, 0.018), (sx * w / 4, 0, h + (w / 4) * math.tan(pitch)), ROOF, rot=(0, -sx * pitch, 0)))
        ps.append(box((rl * 0.9, d + 0.035, 0.012), (sx * w / 4, 0, h + (w / 4) * math.tan(pitch) + 0.014), SNOW, rot=(0, -sx * pitch, 0)))
    tri = extrude_outline([(-w / 2, h), (w / 2, h), (0, h + (w / 2) * math.tan(pitch))], d * 0.98, CHALK); tri.location = (0, -d * 0.49, 0); ps.append(tri)
    for sx in (-1, 1):
        for k in range(2 if d > 0.18 else 1):
            ps.append(box((0.004, 0.035, 0.045), (sx * (w / 2 + 0.001), -d / 4 + k * d / 2 if d > 0.18 else 0, h * 0.55), WIN))
    ps.append(box((0.045, 0.004, 0.07), (0, -d / 2 - 0.001, 0.035), WIN))
    if steeple:
        ps.append(box((0.07, 0.07, 0.16), (0, -d / 2 + 0.035, h + 0.12), CHALK))
        sp = cone(0.06, 0.14, (0, -d / 2 + 0.035, h + 0.27), ROOF, v=4); sp.rotation_euler = (0, 0, math.pi / 4); ps.append(sp)
        ps.append(box((0.03, 0.004, 0.04), (0, -d / 2 - 0.001, h + 0.13), WIN))
    for o in ps: parent(o, e)
    l = light('POINT', (0, -d / 2 - 0.05, h * 0.45), 0.5, (1.0, 0.62, 0.3), 0.02); parent(l, e)
    return e


house(0, 0.26, 0.2, 0.3, 0.17, steeple=True)
for (x, y, w, d, h, rz) in [(-0.4, 0.02, 0.13, 0.15, 0.1, 0.4), (0.41, 0.1, 0.12, 0.14, 0.1, -0.5), (-0.24, 0.5, 0.12, 0.13, 0.09, 0.2), (0.3, 0.48, 0.12, 0.14, 0.1, -0.2), (-0.5, -0.32, 0.1, 0.12, 0.08, 0.8)]:
    house(x, y, w, d, h, rz)


def pine(x, y, h):
    z = gz(x, y) - 0.005
    for k in range(3):
        r = h * (0.36 - 0.09 * k); zz = z + h * (0.22 + 0.27 * k)
        cone(r, h * 0.42, (x, y, zz), PINE[k % 2], v=10); cone(r * 0.55, h * 0.16, (x, y, zz + h * 0.14), SNOW, v=10)


placed = 0
while placed < 30:
    x, y = random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8)
    if math.hypot(x, y) > 0.78: continue
    if abs(x) < 0.16 and y < 0.45: continue
    if min(math.hypot(x - a, y - b) for a, b in [(0, 0.26), (-0.4, 0.02), (0.41, 0.1), (-0.24, 0.5), (0.3, 0.48), (-0.5, -0.32)]) < 0.17: continue
    pine(x, y, random.uniform(0.13, 0.3)); placed += 1
for y in (-0.55, -0.33, -0.11):
    for sx in (-1, 1):
        x = sx * 0.1; z = gz(x, y)
        cyl(0.005, 0.12, (x, y, z + 0.06), GOLD, v=6); sph(0.012, (x, y, z + 0.125), BULB, seg=8)
    light('POINT', (0, y, gz(0, y) + 0.13), 0.35, (1.0, 0.7, 0.36), 0.02)

flakes = []
f0 = sph(0.005, (0, 0, -9), FLAKE, seg=6)
while len(flakes) < 320:
    x, y, z = random.uniform(-0.55, 0.55), random.uniform(-0.55, 0.55), random.uniform(0.8, 1.95)
    if math.hypot(x, y) > 0.55: continue
    if abs(x) < 0.07 and y < -0.2 and z < 1.2: continue
    flakes.append((inst(f0, (x, y, z)), Vector((x, y, z)), random.uniform(0.6, 1.4), random.uniform(0, 6.3)))

cam.data.clip_start = 0.005
cd.lens = 24 if PORTRAIT else 30
K = [(0.00, (0, -4.3, 1.95), (0, 0, 1.1)),
     (0.40, (0, -1.7, 1.38), (0, 0.2, 1.0)),
     (0.55, (0, -0.86, 1.12), (0, 0.3, 0.9)),
     (0.80, (0.1, -0.5, 0.97), (0, 0.22, 0.86)),
     (1.00, (0.02, -0.32, 0.92), (0, 0.2, 0.86))]


def path(t):
    return keys(K, t)


def animate(t, p, l):
    for o, b, sp, ph in flakes:
        z = 0.8 + ((b.z - 0.8 - 0.5 * t * sp) % 1.15)
        o.location = (b.x + 0.03 * math.sin(t * 6 + ph), b.y + 0.03 * math.cos(t * 5 + ph), z)
    cd.dof.focus_distance = max(0.15, (l - p).length * 0.85)
    cd.dof.aperture_fstop = lerp(2.8, 6.0, sm((t - 0.35) / 0.3))


run(path, animate, glare=0.55, threshold=1.0)
