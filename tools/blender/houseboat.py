"""Backwater Vows: dusk on the Kerala backwaters. A still canal lined with leaning coconut palms, floating clay diyas and lotus
leaves, a kettuvallam houseboat with a woven bamboo roof, marigold garlands and lit windows gliding ahead. The camera skims low
over the water, passes alongside the boat, then rises and glides on to a lit marigold mandap on a jetty at the end of the canal,
the sun going down behind the hills.
Blender -b -P houseboat.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

WATER = bumpy(mat('water', (0.03, 0.06, 0.07), 0.03), 1.2, 0.035, None, 4)
BANK = bumpy(mat('bank', (0.08, 0.17, 0.05), 0.9), 1.5, 0.3, (0.15, 0.24, 0.07), 4)
MUD = bumpy(mat('mud', (0.16, 0.11, 0.07), 0.9), 4, 0.3)
TRUNK = bumpy(mat('trunk', (0.26, 0.19, 0.13), 0.9), 18, 0.5, (0.17, 0.12, 0.08))
FROND = [mat('fr%d' % i, c, 0.7, sss=0.2) for i, c in enumerate([(0.07, 0.20, 0.05), (0.12, 0.27, 0.06), (0.18, 0.30, 0.08)])]
NUT = mat('nut', (0.30, 0.24, 0.08), 0.6)
HULL = bumpy(mat('hull', (0.15, 0.08, 0.04), 0.45), 10, 0.2, (0.09, 0.05, 0.03))
WOOD = bumpy(mat('wood', (0.30, 0.17, 0.08), 0.6), 8, 0.2, (0.22, 0.12, 0.06))
THATCH = bumpy(mat('thatch', (0.60, 0.42, 0.20), 0.85), 45, 0.6, (0.40, 0.27, 0.12), 6)
WIN = mat('win', (1, .8, .5), 0.5, emit=(1.0, 0.60, 0.26), estr=7)
MARI = [mat('m0', (1.0, 0.42, 0.02), 0.7, sss=0.2), mat('m1', (1.0, 0.68, 0.04), 0.7, sss=0.2)]
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.62, 0.22), estr=28)
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.76, 0.42), estr=16)
CLAY = mat('clay', (0.50, 0.22, 0.10), 0.8)
PAD = mat('pad', (0.10, 0.26, 0.07), 0.45)
LOTUS = mat('lotus', (0.98, 0.60, 0.70), 0.5, sss=0.3)
WHITE = mat('white', (0.94, 0.91, 0.86), 0.5)
DRAPE = mat('drape', (0.98, 0.86, 0.62), 0.8, sss=0.3)
HILLS = mat('hills', (0.05, 0.06, 0.09), 0.9)
SUN = mat('sundisc', (1, .7, .4), 0.5, emit=(1.0, 0.55, 0.25), estr=9)
glow(FLAME, BULB, WIN, SUN)
world((0.08, 0.10, 0.28), (0.70, 0.34, 0.38), (1.0, 0.58, 0.32), 1.0, 0.48, 0.53, 0.72)
sun = light('SUN', (0, 0, 30), 2.6, (1.0, 0.62, 0.36), 0.04); sun.rotation_euler = (math.radians(84), 0, math.radians(182))
sph(16, (-24, 430, 20), SUN, seg=24)
for i in range(9):                                                  # distant hills, dark against the sunset
    x = -260 + i * 65 + random.uniform(-15, 15); s = random.uniform(40, 80)
    sph(s, (x, 330 + random.uniform(-30, 30), -s * 0.62), HILLS, scale=(1.6, 1, 1), seg=24)

# water and banks
box((700, 700, 0.02), (0, 200, 0), WATER)
for side in (-1, 1):
    for y in range(-30, 96, 6):
        x = side * (14.5 + random.uniform(-1, 1.5))
        sph(1, (x, y, -0.35), BANK, scale=(6, 5, 1.0), seg=16)
        sph(1, (x - side * 5.2, y + random.uniform(-2, 2), -0.55), MUD, scale=(1.4, 4, 0.7), seg=12)
    box((60, 140, 1), (side * 46, 30, -0.1), BANK)
for side in (-1, 1):                                                # the lake opens up past the canal: low banks far left/right
    box((40, 60, 0.8), (side * 60, 130, -0.2), BANK)


def seg(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a
    return cyl(r, d.length, (a + b) / 2, m, rot=d.to_track_quat('Z', 'Y').to_euler(), v=8)


palm_tops = {-1: [], 1: []}


def palm(base, lean_dir, lean, h):
    pts = []
    for k in range(8):
        u = k / 7; pts.append(Vector(base) + Vector((lean_dir * math.sin(lean) * h * u ** 1.6, 0, h * u)))
    for k in range(7): smooth(seg(pts[k], pts[k + 1], 0.24 - 0.012 * k, TRUNK))
    top = pts[-1]
    for k in range(11):
        a = k * 2 * math.pi / 11 + random.uniform(-0.2, 0.2); dr = math.radians(random.uniform(18, 48)); L = random.uniform(2.4, 3.2)
        f = smooth(sph(1, top + Vector((math.cos(a) * L * math.cos(dr), math.sin(a) * L * math.cos(dr), -L * math.sin(dr) + 0.2)), FROND[k % 3],
                       scale=(L, 0.34, 0.05), seg=12))
        f.rotation_euler = (random.uniform(-0.3, 0.3), dr, a)
    for k in range(4): sph(0.2, top + Vector((random.uniform(-.3, .3), random.uniform(-.3, .3), -0.35)), NUT, seg=8)
    return top


for side in (-1, 1):
    for y in range(-26, 84, 5):
        b = (side * (11.0 + random.uniform(0, 3.5)), y + random.uniform(-1.5, 1.5), 0.2)
        palm_tops[side].append(palm(b, -side, math.radians(random.uniform(8, 26)), random.uniform(8.5, 13.5)))


def strand(a, b, n, sag, m, r):
    a, b = Vector(a), Vector(b)
    for k in range(n + 1):
        u = k / n; sph(r, a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))), m, seg=6)


for side in (-1, 1):                                                # fairy lights strung between the palms near the jetty
    tops = [p for p in palm_tops[side] if p.y > 38]
    for p, q in zip(tops, tops[1:]): strand(p - Vector((0, 0, 1.2)), q - Vector((0, 0, 1.2)), 16, 1.2, BULB, 0.07)


def boat(loc, rz=0.0, lit=True):
    e = empty(loc); e.rotation_euler = (0, 0, rz); parts = []
    parts.append(smooth(sph(1, (0, 0, 0.1), HULL, scale=(2.1, 9.5, 1.0), seg=32)))
    parts.append(smooth(cone(0.5, 2.2, (0, 9.0, 1.1), HULL, v=16, r2=0.12, rot=(math.radians(-62), 0, 0))))
    parts.append(box((3.6, 16, 0.16), (0, 0, 0.92), WOOD))
    parts.append(box((3.3, 11, 1.25), (0, -1.2, 1.6), WOOD))
    roof = smooth(cyl(1.95, 11.6, (0, -1.2, 2.25), THATCH, rot=(math.pi / 2, 0, 0), v=40)); roof.scale = (1, 1, 0.82); parts.append(roof)
    for sx in (-1, 1):
        for k in range(5):
            parts.append(box((0.05, 1.1, 0.55), (sx * 1.66, -5.4 + k * 2.1, 1.75), WIN if lit else WOOD))
        for k in range(4):                                         # marigold swags along the eaves
            a = Vector((sx * 1.95, -6.8 + k * 2.8, 2.0)); b = Vector((sx * 1.95, -4.0 + k * 2.8, 2.0))
            for j in range(15):
                u = j / 14; parts.append(sph(0.09, a.lerp(b, u) - Vector((0, 0, 0.5 * 4 * u * (1 - u))), MARI[j % 2], seg=6))
        for z in (1.15, 1.45): parts.append(cyl(0.03, 4.2, (sx * 1.6, 6.6, z), WOOD, rot=(math.pi / 2, 0, 0), v=6))
        for k in range(5): parts.append(cyl(0.035, 0.6, (sx * 1.6, 4.6 + k, 1.3), WOOD, v=6))
    for k in range(4):                                             # hanging lanterns at the front of the roof
        x = -1.2 + k * 0.8; parts.append(cyl(0.01, 0.4, (x, 4.5, 2.6), WOOD, v=4)); parts.append(sph(0.13, (x, 4.5, 2.3), BULB, scale=(1, 1, 1.3), seg=8))
    for o in parts: parent(o, e)
    if lit:
        l = light('POINT', (0, 0, 1.9), 60, (1.0, 0.62, 0.3), 0.8); parent(l, e)
        l2 = light('POINT', (0, 4.6, 2.2), 25, (1.0, 0.66, 0.32), 0.4); parent(l2, e)
    return e


BOAT = boat((3.6, 18, 0))
boat((-6.6, 56, 0), rz=math.radians(4), lit=True)

# floating diyas and lotus leaves (linked copies)
d0 = cyl(0.13, 0.07, (0, 0, -50), CLAY, v=10); f0 = sph(0.04, (0, 0, -50), FLAME, scale=(1, 1, 1.9), seg=6)
p0 = cyl(1, 0.02, (0, 0, -50), PAD, v=16); l0 = smooth(sph(0.16, (0, 0, -50), LOTUS, scale=(1, 1, 0.7), seg=10))
for i in range(190):
    x, y = random.uniform(-8.5, 8.5), random.uniform(-10, 74)
    if abs(x - 3.6) < 2.8 or (abs(x + 6.6) < 3 and abs(y - 56) < 11): continue
    inst(d0, (x, y, 0.03)); inst(f0, (x, y, 0.12))
for i in range(110):
    side = random.choice((-1, 1)); x = side * random.uniform(7.5, 10.5); y = random.uniform(-20, 80)
    if side < 0 and abs(y - 56) < 11: continue
    inst(p0, (x, y, 0.015), (0, 0, random.uniform(0, 6.3)), random.uniform(0.4, 0.9))
    if random.random() < 0.3: inst(l0, (x + random.uniform(-.3, .3), y + random.uniform(-.3, .3), 0.1))

# the jetty mandap at the end of the canal
JY = 84.0
box((12, 9, 0.35), (0, JY, 0.55), WOOD)
for k in range(3): box((5, 0.7, 0.12), (0, JY - 4.8 - k * 0.6, 0.45 - k * 0.15), WOOD)
for x in (-4.5, -1.5, 1.5, 4.5):
    for y in (JY - 4, JY + 4): cyl(0.18, 1.2, (x, y, -0.1), WOOD, v=8)
for x in (-3, 3):
    for y in (JY - 2.8, JY + 2.8): cyl(0.2, 4.0, (x, y, 2.7), WHITE, v=16)
box((7.2, 6.8, 0.25), (0, JY, 4.8), DRAPE)
for x in (-3.4, 3.4):                                              # marigold strands hanging from the canopy edge
    for j in range(12):
        y = JY - 3.2 + j * 6.4 / 11
        for k in range(10): sph(0.1, (x, y, 4.6 - k * 0.2), MARI[(j + k) % 2], seg=6)
for j in range(14):
    x = -3.2 + j * 6.4 / 13
    for k in range(10): sph(0.1, (x, JY - 3.3, 4.6 - k * 0.2), MARI[(j + k) % 2], seg=6)
for x in (-3, 3): strand((x, JY - 2.8, 4.6), (0, JY, 4.2), 14, 0.25, BULB, 0.06)
for x in (-2.2, 2.2):
    for k in range(18): sph(random.uniform(0.18, 0.3), (x + random.gauss(0, .4), JY - 2.6 + random.gauss(0, .3), 0.9 + random.uniform(0, .4)), MARI[k % 2] if k % 3 else LOTUS, seg=8)
for k in range(9): inst(d0, (-3.6 + k * 0.9, JY - 4.35, 0.75)); inst(f0, (-3.6 + k * 0.9, JY - 4.35, 0.84))
light('POINT', (0, JY, 3.6), 180, (1.0, 0.64, 0.32), 1.0)
light('POINT', (0, JY - 5, 2.0), 60, (1.0, 0.64, 0.32), 0.5)

cd.lens = 22 if PORTRAIT else 26
cd.dof.aperture_fstop = 4.0
K = [(0.00, (-1.6, -16, 1.3), (1.6, 20, 1.6)),
     (0.30, (-1.2, 3, 1.6), (3.6, 24, 1.9)),
     (0.55, (-1.0, 22, 2.2), (1.4, 52, 2.2)),
     (0.80, (0, 52, 3.4), (0, 84, 2.6)),
     (1.00, (0, 70, 3.6), (0, 86, 2.8))]


def path(t):
    p, l = keys(K, t); p.x += 0.6 * math.sin(t * math.pi * 2); return p, l


def animate(t, p, l):
    BOAT.location.y = 18 + 12 * t
    cd.dof.focus_distance = max(3.0, (l - p).length * 0.7)


run(path, animate, glare=0.5, threshold=1.0)
