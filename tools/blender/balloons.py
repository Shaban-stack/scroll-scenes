"""Sky Balloons: sunrise above a sea of clouds, striped hot-air balloons drifting all around. The camera floats among them, then
descends through a gap in the clouds and comes down over a green valley with a lake, to a meadow aisle lined with chairs and a
flower arch, balloons still rising in the sky beyond.
Blender -b -P balloons.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

CLOUD = mat('cloud', (1.0, 0.96, 0.94), 0.9, sss=0.6, emit=(1.0, 0.93, 0.88), estr=0.45)
CLOUD2 = mat('cloud2', (1.0, 0.88, 0.82), 0.9, sss=0.6, emit=(1.0, 0.84, 0.76), estr=0.45)
RUNNER = mat('runner', (0.96, 0.80, 0.78), 0.8)
GOLD = mat('gold', (0.85, 0.62, 0.28), 0.3, metal=1.0)
GRASS = bumpy(mat('grass', (0.18, 0.36, 0.10), 0.9), 0.6, 0.2, (0.30, 0.44, 0.12), 4)
HILL = bumpy(mat('hill', (0.14, 0.30, 0.10), 0.9), 0.3, 0.2, (0.24, 0.38, 0.12), 4)
WATER = bumpy(mat('water', (0.20, 0.40, 0.55), 0.04), 0.5, 0.08, None, 5)
WICKER = bumpy(mat('wicker', (0.50, 0.33, 0.16), 0.8), 30, 0.4)
WHITE = mat('white', (0.95, 0.94, 0.90), 0.5)
TRUNK = mat('trunk', (0.30, 0.20, 0.12), 0.9)
TREE = [mat('t%d' % i, c, 0.8) for i, c in enumerate([(0.08, 0.24, 0.07), (0.14, 0.32, 0.08)])]
FLOW = [mat('f%d' % i, c, 0.5, sss=0.3) for i, c in enumerate([(0.98, 0.95, 0.92), (0.96, 0.58, 0.64), (0.98, 0.78, 0.55), (0.75, 0.25, 0.40)])]
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.6, 0.2), estr=20)
PAL = [((0.85, 0.10, 0.12), (0.98, 0.80, 0.20)), ((0.10, 0.35, 0.70), (0.98, 0.96, 0.92)), ((0.95, 0.45, 0.10), (0.55, 0.10, 0.45)),
       ((0.10, 0.55, 0.40), (0.98, 0.85, 0.30)), ((0.92, 0.40, 0.55), (0.98, 0.96, 0.92)), ((0.40, 0.15, 0.55), (0.98, 0.65, 0.20))]
PMATS = [(mat('pa%d' % i, a, 0.55, sss=0.15), mat('pb%d' % i, b, 0.55, sss=0.15)) for i, (a, b) in enumerate(PAL)]
glow(FLAME, CLOUD, CLOUD2)
world((0.20, 0.36, 0.70), (0.95, 0.66, 0.50), (1.0, 0.80, 0.55), 1.1, 0.48, 0.55, 0.75)
sun = light('SUN', (0, 0, 50), 4.0, (1.0, 0.78, 0.55), 0.03); sun.rotation_euler = (math.radians(72), 0, math.radians(200))


def balloon(p, r, k):
    a, b = PMATS[k % len(PMATS)]
    env = smooth(sph(r, (0, 0, 0), a, scale=(1, 1, 1.18), seg=24)); env.data.materials.append(b)
    for f in env.data.polygons:                                      # vertical gores: alternate colours by longitude
        ang = math.atan2(f.center.y, f.center.x); f.material_index = int((ang + math.pi) / (2 * math.pi) * 12) % 2
    neck = cone(r * 0.42, r * 0.7, (0, 0, -r * 1.2), b, v=24, r2=r * 0.16)
    basket = box((r * 0.28, r * 0.28, r * 0.22), (0, 0, -r * 1.85), WICKER, bevel=0.03)
    parts = [env, neck, basket]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cyl(0.02 * r, r * 0.5, (sx * r * 0.13, sy * r * 0.13, -r * 1.6), TRUNK, v=4))
    parts.append(sph(r * 0.06, (0, 0, -r * 1.52), FLAME, scale=(1, 1, 1.8), seg=8))
    e = empty(p)
    for o in parts: parent(o, e)
    return e


# ground: valley, hills, lake, trees
box((600, 600, 1), (0, 100, -0.5), GRASS)
for i in range(24):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(95, 200)
    x, y = r * math.cos(a), 60 + r * math.sin(a); s = random.uniform(25, 60)
    sph(s, (x, y, -s * 0.72), HILL, scale=(1.4, 1, 1), seg=24)
box((60, 40, 0.1), (-38, 70, 0.02), WATER)
for i in range(260):
    x, y = random.uniform(-90, 90), random.uniform(-20, 160)
    if abs(x) < 9 and 20 < y < 70: continue
    if -68 < x < -8 and 50 < y < 90: continue
    s = random.uniform(2.0, 4.5); cyl(0.3, s, (x, y, s / 2), TRUNK, v=6); smooth(ico(s * 0.6, (x, y, s * 1.15), TREE[i % 2], sub=2))
# the meadow ceremony: aisle, chairs, flower arch
AY = 46.0
box((1.4, 15, 0.03), (0, AY - 8, 0.02), RUNNER)
for row in range(6):
    y = AY - 13 + row * 1.9
    for side in (-1, 1):
        for c in range(3):
            x = side * (1.5 + c * 0.85)
            box((0.46, 0.44, 0.05), (x, y, 0.46), WHITE)
            for lx in (-0.2, 0.2):
                cyl(0.025, 0.46, (x + lx, y - 0.19, 0.23), GOLD, v=6); cyl(0.025, 1.0, (x + lx, y + 0.2, 0.5), GOLD, v=6)
            for hz in (0.72, 0.86, 1.0): box((0.42, 0.03, 0.03), (x, y + 0.2, hz), GOLD)
    for side in (-1, 1):
        for k in range(6): sph(0.16, (side * 1.3 + random.gauss(0, .08), y + random.gauss(0, .1), 0.15 + random.uniform(0, .1)), FLOW[k % 4], seg=8)
for k in range(140):
    u = k / 139; a = math.pi * u
    p = Vector((2.6 * math.cos(a), AY, 0.1 + 4.2 * math.sin(a) ** 0.85))
    for j in range(2): sph(random.uniform(0.18, 0.28), p + Vector((random.gauss(0, .15), random.gauss(0, .2), random.gauss(0, .15))), FLOW[random.randrange(4)], seg=8)
    sph(0.22, p + Vector((random.gauss(0, .25), random.gauss(0, .25), random.gauss(0, .2))), TREE[k % 2], scale=(1, 0.6, 0.4), seg=6)

# clouds: a layer of puffy clusters around z 34-44, leaving a gap along the camera's descent
GAP = lambda x, y: math.hypot(x - 0.0, (y - 14.0) * 0.9) < 18
for i in range(260):
    x, y = random.uniform(-150, 150), random.uniform(-90, 240)
    if GAP(x, y): continue
    z = random.uniform(36, 43); n = random.randint(4, 8)
    for k in range(n):
        s = random.uniform(4, 9)
        smooth(ico(s, (x + random.uniform(-9, 9), y + random.uniform(-6, 6), z + random.uniform(-1, 3)), CLOUD if k % 3 else CLOUD2, sub=2)).scale = (1.3, 1, 0.62)

# balloons above and below the clouds
balloons = []
SPOTS = [(-9, -12, 66, 3.2), (12, -4, 72, 3.6), (-18, 14, 60, 4.0), (22, 22, 64, 3.8), (-4, 32, 74, 4.2), (8, 50, 58, 4.0), (-28, 44, 70, 4.4),
         (34, 48, 76, 4.6), (-12, 70, 64, 4.0), (16, 84, 70, 4.2), (-6, 18, 52, 2.6), (6, 56, 24, 3.6), (-14, 70, 30, 3.8), (18, 80, 18, 4.0), (-24, 96, 26, 4.2), (4, 110, 34, 4.4)]
for i, (x, y, z, r) in enumerate(SPOTS):
    balloons.append((balloon((x, y, z), r, i), Vector((x, y, z)), random.uniform(0.6, 1.4)))
cd.dof.aperture_fstop = 5.6
cd.lens = 22 if PORTRAIT else 26

K = [(0.00, (0, -30, 62), (4, 40, 64)),
     (0.30, (0, -6, 56), (0, 26, 44)),
     (0.55, (0, 6, 36), (0, 30, 14)),
     (0.80, (0, 16, 12), (0, 40, 3)),
     (1.00, (0, 26, 3.2), (0, 46, 2.6))]


def path(t):
    p, l = keys(K, t); p.x += 2.5 * math.sin(t * math.pi * 1.5); return p, l


def animate(t, p, l):
    for e, b, sp in balloons: e.location = (b.x + 3 * t * sp, b.y + 2 * math.sin(t * 3 + b.x), b.z + 8 * t * sp)
    cd.dof.focus_distance = max(8.0, (l - p).length * 0.6)


run(path, animate, glare=0.45, threshold=1.1)
