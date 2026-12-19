"""Ganga Aarti: dusk on a Kolkata river ghat. The camera starts at water level among hundreds of floating diyas, glides to the
ghat steps (straw umbrellas, brass aarti lamps, marigolds), rises past the temple spires and keeps climbing into a sky of floating
lanterns under a full moon, with Howrah Bridge lit up on the far bank. A vertical ascent rather than a walk forward.
Blender -b -P ganga_aarti.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

WATER = bumpy(mat('water', (0.010, 0.016, 0.030), 0.04), 2.2, 0.10, None, 6)
STEP = bumpy(mat('step', (0.42, 0.30, 0.22), 0.8), 14, 0.25, (0.55, 0.40, 0.30))
TEMPLE = bumpy(mat('temple', (0.62, 0.36, 0.22), 0.75), 9, 0.3, (0.75, 0.48, 0.30))
WHITE = mat('white', (0.85, 0.80, 0.72), 0.6)
CLAY = mat('clay', (0.45, 0.18, 0.08), 0.7)
BRASS = mat('brass', (0.90, 0.64, 0.24), 0.25, 1.0)
STRAW = bumpy(mat('straw', (0.62, 0.48, 0.24), 0.85), 50, 0.4, (0.48, 0.34, 0.15))
POLE = mat('pole', (0.30, 0.20, 0.10), 0.7)
FLAME = mat('flame', (1, .6, .2), 0.5, emit=(1.0, 0.52, 0.12), estr=40)
LANT = mat('lant', (1, .7, .4), 0.5, emit=(1.0, 0.50, 0.16), estr=9)
MOON = mat('moon', (1, 1, 1), 0.5, emit=(1.0, 0.93, 0.80), estr=6)
STAR = mat('star', (1, 1, 1), 0.5, emit=(0.85, 0.9, 1.0), estr=12)
BRIDGE = mat('bridge', (0.10, 0.10, 0.12), 0.6)
BLIGHT = mat('blight', (1, .9, .7), 0.5, emit=(1.0, 0.80, 0.50), estr=18)
MARI = [mat('m1', (1.0, 0.48, 0.03), 0.5, sss=0.3), mat('m2', (1.0, 0.72, 0.08), 0.5, sss=0.3), mat('m3', (0.85, 0.12, 0.10), 0.5, sss=0.3)]
CLOTH = [mat('c1', (0.85, 0.15, 0.10), 0.8, sss=0.2), mat('c2', (0.95, 0.65, 0.10), 0.8, sss=0.2), mat('c3', (0.95, 0.92, 0.85), 0.8, sss=0.2)]
BOAT = bumpy(mat('boat', (0.20, 0.12, 0.07), 0.7), 12, 0.2)

for _m in (FLAME, LANT, STAR, BLIGHT): _m.cycles.emission_sampling = 'NONE'   # glow without acting as thousands of lights (much faster)
world((0.006, 0.010, 0.035), (0.03, 0.024, 0.07), (0.11, 0.045, 0.06), 0.5, 0.48, 0.53, 0.74)


def inst(src, loc, rot=(0, 0, 0), s=1.0):
    o = src.copy(); o.location = loc; o.rotation_euler = rot; o.scale = tuple(v * s for v in src.scale); sc.collection.objects.link(o); return o


# river
box((400, 300, 0.2), (0, -60, -0.1), WATER)
# floating diyas (linked copies of one clay cup + flame)
d_cup = cyl(0.13, 0.07, (0, 0, -50), CLAY, v=12); d_fl = sph(0.045, (0, 0, -50), FLAME, scale=(1, 1, 1.8), seg=8)
d_leaf = cyl(0.2, 0.015, (0, 0, -50), mat('lotusleaf', (0.10, 0.28, 0.08), 0.5), v=14)
diyas = []
for i in range(420):
    x = random.gauss(0, 7); y = random.uniform(-34, 4.5)
    if abs(x) > 22: continue
    a = random.uniform(0, 6.28)
    c = inst(d_cup, (x, y, 0.04)); f = inst(d_fl, (x, y, 0.13)); lf = inst(d_leaf, (x, y, 0.005), (0, 0, a))
    diyas.append((c, f, lf, random.uniform(0, 6.28)))
    if i % 40 == 0: light('POINT', (x, y, 0.3), 10, (1.0, 0.6, 0.25), 0.1)
# moored boats
for i in range(4):
    x = random.choice([-1, 1]) * random.uniform(11, 19); y = random.uniform(-2, 4)
    b = box((1.1, 4.2, 0.45), (x, y, 0.15), BOAT, bevel=0.2); b.rotation_euler = (0, 0, random.uniform(-.3, .3))
    cone(0.2, 0.4, (x, y + 2.1, 0.3), BOAT, v=6, rot=(math.pi / 2, 0, 0))

# ghat steps: y 6..18 rising to z 6
NST = 24
for k in range(NST):
    box((46, 18 - k * 0.5, 0.25), (0, 6 + k * 0.5 + (18 - k * 0.5) / 2, 0.125 + k * 0.25), STEP)
box((46, 18, 1), (0, 27, 5.5), STEP)
# side walls of the ghat with lamp niches
for sx in (-1, 1):
    box((2, 14, 7.5), (sx * 23.5, 12, 3.4), TEMPLE)
    for k in range(5): box((0.4, 0.1, 0.6), (sx * 22.45, 6.5 + k * 2.5, 4.5), FLAME)
# lamps lining every few steps
lamp_c = cyl(0.11, 0.06, (0, 0, -50), CLAY, v=10); lamp_f = sph(0.04, (0, 0, -50), FLAME, scale=(1, 1, 1.8), seg=8)
for k in range(0, NST, 3):
    z = 0.25 + k * 0.25; y = 6 + k * 0.5 + 0.2
    for i in range(46):
        x = -22 + i * 0.97 + random.uniform(-.08, .08)
        inst(lamp_c, (x, y, z + 0.03)); inst(lamp_f, (x, y, z + 0.11))
    if k % 6 == 0:
        for i in range(0, 46, 9): light('POINT', (-22 + i * 0.97, y, z + 0.4), 30, (1.0, 0.6, 0.25), 0.2)


# straw umbrellas (chhatri) that stand on the ghats
def umbrella(x, y, z, r=1.6):
    cyl(0.05, 2.6, (x, y, z + 1.3), POLE, v=8)
    u = cone(r, 0.55, (x, y, z + 2.75), STRAW, v=20, r2=0.05); smooth(u)
    cyl(r * 0.25, 0.2, (x, y, z + 0.1), POLE, v=12)
for (x, k) in ((-15, 5), (-9, 2), (-3.5, 11), (6, 4), (12, 9), (17, 2), (-18, 14), (9, 16), (-7, 19)):
    umbrella(x, 6 + k * 0.5 + 0.3, 0.25 + k * 0.25, random.uniform(1.3, 1.8))
# aarti platforms: wooden chowki, five brass tiered lamps with many flames
for i in range(5):
    x = -10 + i * 5; y = 6.6; z = 0.25
    box((1.6, 1.6, 0.5), (x, y, z + 0.25), POLE, bevel=0.03); box((1.7, 1.7, 0.06), (x, y, z + 0.52), random.choice(CLOTH))
    cyl(0.06, 1.2, (x, y, z + 1.15), BRASS, v=10)
    for tier, (rr, hz, n) in enumerate(((0.38, 1.25, 12), (0.28, 1.5, 9), (0.18, 1.72, 6))):
        torus(rr, 0.03, (x, y, z + hz), BRASS)
        for j in range(n):
            a = 6.283 * j / n; sph(0.05, (x + rr * math.cos(a), y + rr * math.sin(a), z + hz + 0.08), FLAME, scale=(1, 1, 2), seg=8)
    sph(0.09, (x, y, z + 1.95), FLAME, scale=(1, 1, 2), seg=8)
    light('POINT', (x, y - 0.3, z + 1.7), 160, (1.0, 0.58, 0.22), 0.5)
    for j in range(14): ico(0.08, (x - 0.75 + j * 0.115, y - 0.82, z + 0.45 - 0.12 * math.sin(math.pi * j / 13)), random.choice(MARI), 1)
# bells and garland strings across the steps
for k in range(4):
    y = 8 + k * 2.5; z = 4.6 + k * 0.6
    for i in range(70): ico(0.07, (-20 + i * 0.58, y, z - 0.6 * math.sin(math.pi * (i % 14) / 14)), random.choice(MARI), 1)


# temples on top: curved shikhara spires
def shikhara(x, y, base, h, w):
    box((w * 1.5, w * 1.5, h * 0.25), (x, y, base + h * 0.125), TEMPLE, bevel=0.1)
    for j in range(10):
        u = j / 10; r = w * (0.72 - 0.55 * u ** 1.4)
        o = cyl(r, h * 0.075, (x, y, base + h * 0.25 + u * h * 0.7), TEMPLE, v=12); o.rotation_euler = (0, 0, 0.26)
    smooth(sph(w * 0.24, (x, y, base + h * 0.98), TEMPLE, scale=(1, 1, 0.55), seg=16)); cone(0.08 * w, h * 0.16, (x, y, base + h * 1.08), BRASS, v=8)
    box((w * 0.5, 0.1, h * 0.12), (x, y - w * 0.76, base + h * 0.07), FLAME)   # glowing doorway
    light('POINT', (x, y - w * 1.2, base + 1.2), 120, (1.0, 0.55, 0.2), 0.6)
    for i in range(24):   # light strings down the spire
        u = i / 23; sph(0.05, (x - w * 0.75 * (1 - u * 0.8), y - w * 0.6 * (1 - u * .8), base + h * 0.25 + u * h * 0.7), STAR if i % 2 else FLAME, seg=6)
shikhara(0, 28, 6, 15, 3.4)
shikhara(-10, 26, 6, 10, 2.4); shikhara(10, 26, 6, 10, 2.4)
shikhara(-19, 30, 6, 8, 2.0); shikhara(19, 30, 6, 8, 2.0)
for i in range(30): box((random.uniform(2, 4), random.uniform(2, 4), random.uniform(3, 7)), (random.uniform(-40, 40), random.uniform(34, 60), 6), TEMPLE)

# Howrah Bridge on the far left, lit
BX, BY = -70, 40
for sy in (-1, 1):
    for side in (-1, 1):
        box((0.8, 0.8, 26), (BX + side * 18, BY + sy * 4, 13), BRIDGE)
box((120, 9, 0.8), (BX, BY, 8), BRIDGE)
for side in (-1, 1):
    for i in range(13):
        u = i / 12; x0 = BX + side * 18; x1 = BX + side * (18 + 40 * u if u else 18)
        z = 26 - 18 * u ** 0.9
        for sy in (-1, 1): sph(0.25, (BX + side * (18 + 36 * u), BY + sy * 4, z), BLIGHT, seg=6); sph(0.25, (BX + side * (18 - 16 * u), BY + sy * 4, 26 - 18 * u ** 0.9), BLIGHT, seg=6)
for i in range(60): sph(0.22, (BX - 60 + i * 2, BY - 4.6, 8.6), BLIGHT, seg=6)

# sky lanterns and the moon
lan = cone(0.32, 0.75, (0, 0, -80), LANT, v=12, r2=0.42); lan.rotation_euler = (math.pi, 0, 0)
lanterns = []
for i in range(130):
    p = Vector((random.uniform(-45, 45), random.uniform(30, 130), random.uniform(16, 80)))
    o = inst(lan, p.copy(), (math.pi + random.uniform(-.15, .15), random.uniform(-.15, .15), 0), random.uniform(0.8, 1.4)); lanterns.append((o, p, random.uniform(0.6, 1.4)))
smooth(sph(9, (-22, 190, 85), MOON, seg=32))
light('SUN', (0, 0, 50), 0.25, (0.65, 0.72, 1.0), 0.02).rotation_euler = (math.radians(65), 0, math.radians(170))
for i in range(260):
    a = random.uniform(0, 6.28); e = random.uniform(0.15, 1.4); R = 400
    sph(random.uniform(0.3, 0.6), (R * math.cos(e) * math.cos(a), abs(R * math.cos(e) * math.sin(a)) + 60, R * math.sin(e)), STAR, seg=6)

cd.lens = 22 if PORTRAIT else 26
cd.dof.aperture_fstop = 2.0

K = [   # (t, camera, look-at)
    (0.00, (0, -30, 0.45), (0, 10, 2.2)),
    (0.30, (0, -9, 1.2), (0, 10, 3.0)),
    (0.55, (0, 4, 6.5), (0, 22, 8.5)),
    (0.78, (0, 14, 17), (0, 36, 22)),
    (1.00, (-3, 18, 30), (-10, 80, 58)),
]


def key(t):
    for i in range(len(K) - 1):
        t0, p0, l0 = K[i]; t1, p1, l1 = K[i + 1]
        if t <= t1:
            u = sm((t - t0) / (t1 - t0)); return vlerp(p0, p1, u), vlerp(l0, l1, u)
    return Vector(K[-1][1]), Vector(K[-1][2])


def path(t):
    p, l = key(t); p.x += 0.4 * math.sin(t * 5); return p, l


def animate(t, p, l):
    for c, f, lf, ph in diyas:   # gentle bobbing on the water
        dz = 0.02 * math.sin(t * 40 + ph); c.location.z = 0.04 + dz; f.location.z = 0.13 + dz; lf.location.z = 0.005 + dz
    for o, b, sp in lanterns:    # lanterns keep rising
        o.location = (b.x + 1.5 * math.sin(t * 3 + b.y), b.y, b.z + t * 10 * sp)
    cd.dof.focus_distance = max(3.0, (l - p).length * 0.6)


run(path, animate, glare=0.7, threshold=0.8)
