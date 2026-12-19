"""Love Express: a toy train rolls through a tilt-shift miniature world at golden hour (mustard fields, a little town, a river
bridge) and pulls into a wedding station strung with lights. The camera tracks sideways with the train, then lifts to show the station.
Blender -b -P love_express.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

GRASS = bumpy(mat('grass', (0.20, 0.36, 0.10), 0.9), 18, 0.3, (0.32, 0.46, 0.14))
MUSTARD = bumpy(mat('mustard', (0.85, 0.66, 0.06), 0.8), 40, 0.6, (0.55, 0.55, 0.08), 4)
SOIL = bumpy(mat('soil', (0.30, 0.18, 0.10), 0.95), 30, 0.3)
WATER = bumpy(mat('water', (0.08, 0.22, 0.30), 0.05), 4, 0.15, None, 5)
RAIL = mat('rail', (0.55, 0.52, 0.5), 0.35, 0.9)
SLEEPER = mat('sleeper', (0.25, 0.15, 0.08), 0.8)
RED = mat('red', (0.62, 0.05, 0.06), 0.35)
CREAM = mat('cream', (0.92, 0.84, 0.68), 0.5)
MAROON = mat('maroon', (0.35, 0.04, 0.08), 0.4)
TEAL = mat('teal', (0.04, 0.30, 0.30), 0.4)
GOLD = mat('gold', (0.92, 0.68, 0.28), 0.28, 1.0)
BLACK = mat('black', (0.03, 0.03, 0.035), 0.4)
WIN = mat('win', (1, .85, .6), 0.5, emit=(1.0, 0.72, 0.38), estr=6)
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.80, 0.50), estr=30)
TRUNK = mat('trunk', (0.28, 0.17, 0.09), 0.8)
LEAVES = [mat('t1', (0.10, 0.30, 0.08), 0.7, sss=0.2), mat('t2', (0.18, 0.38, 0.10), 0.7, sss=0.2), mat('t3', (0.30, 0.42, 0.10), 0.7, sss=0.2)]
WALLS = [mat('w%d' % i, c, 0.7) for i, c in enumerate([(0.92, 0.55, 0.45), (0.95, 0.82, 0.55), (0.55, 0.75, 0.80), (0.95, 0.92, 0.85), (0.78, 0.60, 0.85), (0.60, 0.82, 0.55)])]
ROOF = [mat('rf1', (0.55, 0.16, 0.08), 0.7), mat('rf2', (0.20, 0.25, 0.35), 0.7), mat('rf3', (0.45, 0.30, 0.15), 0.7)]
MARI = [mat('m1', (1.0, 0.50, 0.04), 0.5, sss=0.3), mat('m2', (1.0, 0.74, 0.10), 0.5, sss=0.3)]
PINK = mat('pink', (0.95, 0.45, 0.60), 0.5, sss=0.3)
STATION = bumpy(mat('station', (0.85, 0.42, 0.25), 0.7), 25, 0.1)
WHITE = mat('white', (0.95, 0.93, 0.88), 0.55)
CANOPY = mat('canopy', (0.98, 0.90, 0.80), 0.7, sss=0.3)

world((0.06, 0.10, 0.30), (0.85, 0.38, 0.32), (1.0, 0.62, 0.30), 0.75, 0.48, 0.56, 0.78)
sun = light('SUN', (0, 0, 10), 3.2, (1.0, 0.72, 0.45), 0.06); sun.rotation_euler = (math.radians(74), 0, math.radians(-125))

END = 118.0
RIVER = (68.0, 80.0)
# ground with a river channel
box((RIVER[0] + 40, 70, 1), ((RIVER[0] - 40) / 2, 10, -0.5), GRASS)
box((160 - RIVER[1], 70, 1), ((160 + RIVER[1]) / 2, 10, -0.5), GRASS)
box((RIVER[1] - RIVER[0] + 2, 70, 0.2), ((RIVER[0] + RIVER[1]) / 2, 10, -1.6), WATER)
for sx in RIVER: box((1.2, 70, 1.6), (sx, 10, -0.8), SOIL)
# track
for x0 in range(-30, 150):
    x = x0 + 0.5
    if RIVER[0] < x < RIVER[1]: continue
    box((0.16, 1.5, 0.08), (x, 0, 0.04), SLEEPER)
for sy in (-0.45, 0.45): box((180, 0.07, 0.09), (60, sy, 0.13), RAIL)
box((180, 2.0, 0.06), (60, 0, 0.01), SOIL)

# bridge over the river: deck + truss
bx0, bx1 = RIVER[0] - 0.6, RIVER[1] + 0.6
box((bx1 - bx0, 1.8, 0.2), ((bx0 + bx1) / 2, 0, -0.05), RED)
for sy in (-1.0, 1.0):
    box((bx1 - bx0, 0.12, 0.12), ((bx0 + bx1) / 2, sy, 2.2), RED)
    n = 8
    for i in range(n + 1):
        x = bx0 + (bx1 - bx0) * i / n
        box((0.1, 0.1, 2.3), (x, sy, 1.1), RED)
        if i < n:
            xm = x + (bx1 - bx0) / n / 2; L = math.hypot((bx1 - bx0) / n, 2.2)
            box((0.08, 0.08, L), (xm, sy, 1.1), RED, rot=(0, (1 if i % 2 else -1) * math.atan2((bx1 - bx0) / n, 2.2), 0))
for i in range(9): box((0.08, 2.0, 0.08), (bx0 + (bx1 - bx0) * i / 8, 0, 2.2), RED)
for i in range(3): cyl(0.35, 1.8, (bx0 + 3 + i * 3.4, 0, -0.95), CREAM, v=12)
for i in range(14):   # little boats with lamps on the river
    x = random.uniform(RIVER[0] + 1, RIVER[1] - 1); y = random.uniform(4, 22)
    box((1.0, 0.4, 0.2), (x, y, -1.4), random.choice(WALLS), bevel=0.06); sph(0.06, (x, y, -1.2), BULB, seg=8)


def tree(x, y, s=1.0):
    cyl(0.07 * s, 0.8 * s, (x, y, 0.4 * s), TRUNK, v=8)
    m = random.choice(LEAVES)
    if random.random() < 0.5: smooth(sph(0.55 * s, (x, y, 1.1 * s), m, scale=(1, 1, 1.15), seg=14))
    else: cone(0.55 * s, 1.6 * s, (x, y, 1.3 * s), m, v=12)


def house(x, y, w, d, h):
    box((w, d, h), (x, y, h / 2), random.choice(WALLS), bevel=0.04)
    r = cone(max(w, d) * 0.78, h * 0.6, (x, y, h + h * 0.3), random.choice(ROOF), v=4); r.rotation_euler = (0, 0, math.pi / 4); r.scale = (w / max(w, d), d / max(w, d), 1)
    for k in range(max(1, int(w / 0.5))):
        box((0.18, 0.03, 0.24), (x - w / 2 + 0.3 + k * 0.5, y - d / 2 - 0.01, h * 0.55), WIN)


# zone 1: mustard fields, trees and a farmhouse (x -30..35)
for f in range(5):                                   # mustard fields in rows
    fx = -26 + f * 12; fy = 6 + (f % 2) * 7
    for r in range(9): box((9, 0.35, 0.16), (fx, fy + r * 0.6, 0.08), MUSTARD)
for i in range(26):                                  # distant hills close the horizon
    smooth(sph(random.uniform(8, 16), (-40 + i * 7.5, random.uniform(48, 62), -3), random.choice(LEAVES), scale=(1.2, 0.6, 0.45), seg=16))
for i in range(60):
    x = random.uniform(-30, 64); y = random.choice([random.uniform(3, 30), random.uniform(-14, -6)])
    tree(x, y, random.uniform(0.7, 1.3))
house(10, 6, 2.2, 1.6, 1.3); house(26, 9, 1.8, 1.6, 1.1)
# zone 2: the little town (x 35..66)
for i in range(18):
    x = 36 + i * 1.7 + random.uniform(-.2, .2); row = i % 3
    house(x, 4.5 + row * 3.0, random.uniform(1.2, 1.6), 1.4, random.uniform(1.4, 2.6))
cyl(0.5, 4.0, (50, 15, 2.0), CREAM, v=16); smooth(sph(0.7, (50, 15, 4.3), GOLD, scale=(1, 1, 1.2), seg=16))   # town clock tower / dome
for i in range(40): x = 36 + i * 0.75; sph(0.05, (x, 3.2, 1.6 + 0.2 * math.sin(i)), BULB, seg=6)   # festive lights across the street
# zone 3 beyond the river: orchards
for i in range(30): tree(random.uniform(82, 104), random.uniform(5, 28), random.uniform(.8, 1.2))
# foreground (between camera and track; blurred by the tilt-shift)
for i in range(220):
    x = random.uniform(-30, 125); y = random.uniform(-7.5, -2.2)
    if RIVER[0] - 1 < x < RIVER[1] + 1: continue
    if random.random() < 0.5: smooth(sph(random.uniform(.2, .4), (x, y, 0.15), random.choice(LEAVES), scale=(1.3, 1, .8), seg=10))
    else:
        for k in range(5): ico(0.09, (x + random.uniform(-.25, .25), y + random.uniform(-.2, .2), 0.25 + random.uniform(0, .2)), random.choice(MARI + [PINK]), 1)
for i in range(25): tree(random.uniform(-30, 125), random.uniform(-9, -6), random.uniform(.6, .9))
for i in range(60): x = -30 + i * 2.2; (box((0.08, 0.08, 0.6), (x, -1.7, 0.3), WHITE) if not (RIVER[0] - 1 < x < RIVER[1] + 1) else None)

# the wedding station (x 108..132)
SX = END + 1
box((24, 2.4, 0.5), (SX, 2.3, 0.25), CREAM, bevel=0.03)                     # platform
box((24, 0.15, 0.06), (SX, 1.15, 0.53), GOLD)
box((14, 4.5, 3.2), (SX, 6.2, 1.6), STATION, bevel=0.06)                     # station building
for k in range(7):                                                            # arched doorways, lit
    x = SX - 6 + k * 2.0; box((0.9, 0.05, 1.5), (x, 3.94, 1.0), WIN); cyl(0.45, 0.05, (x, 3.94, 1.75), WIN, rot=(math.pi / 2, 0, 0), v=20)
box((14.6, 5.0, 0.3), (SX, 6.2, 3.35), WHITE, bevel=0.04)
for k, (dx, r) in enumerate(((-5.5, 0.8), (0, 1.5), (5.5, 0.8))):            # three domes
    cyl(r * 0.9, 0.7, (SX + dx, 6.2, 3.85), WHITE, v=24); smooth(sph(r, (SX + dx, 6.2, 4.3 + r * 0.2), WHITE, scale=(1, 1, 1.15), seg=24))
    cone(0.12, 0.8 * r, (SX + dx, 6.2, 4.6 + r * 1.35), GOLD, v=10)
for k in range(9):                                                            # platform canopy posts + roof
    x = SX - 11 + k * 2.75; cyl(0.06, 2.6, (x, 3.2, 1.8), GOLD, v=10)
    for j in range(8): ico(0.07, (x + 0.12 * math.cos(j), 3.2 + 0.12 * math.sin(j), 2.9 - j * 0.26), random.choice(MARI), 1)
box((24, 2.0, 0.08), (SX, 2.6, 3.12), CANOPY)
for k in range(48):                                                           # bulb strings along the canopy edge
    x = SX - 12 + k * 0.5; sph(0.05, (x, 1.55, 3.0 - 0.18 * math.sin(math.pi * (k % 6) / 6)), BULB, seg=6)
for k in range(5):                                                            # lamp posts
    x = SX - 10 + k * 5; cyl(0.04, 2.0, (x, 1.4, 1.5), BLACK, v=8); sph(0.14, (x, 1.4, 2.55), BULB, seg=10)
    light('POINT', (x, 1.2, 2.4), 60, (1.0, 0.75, 0.45), 0.3)
box((5, 0.08, 1.0), (SX, 3.98, 2.6), MAROON)                                   # station sign board
box((4.6, 0.1, 0.7), (SX, 3.93, 2.6), GOLD)
for i in range(40): ico(0.08, (SX - 3 + i * 0.15, 3.9, 3.1 - 0.4 * math.sin(math.pi * i / 39)), random.choice(MARI), 1)
light('AREA', (SX, 2.5, 2.9), 110, (1.0, 0.72, 0.42), 6).rotation_euler = (0, 0, 0)

# the train (built around x=0, moved in animate)
train = bpy.data.objects.new('train', None); sc.collection.objects.link(train)
parts = []
def P(o): parts.append(o); return o
# locomotive: nose at +x
P(box((2.4, 0.9, 0.5), (0, 0, 0.55), BLACK, bevel=0.03))
P(cyl(0.42, 1.8, (0.25, 0, 1.15), RED, rot=(0, math.pi / 2, 0), v=24))
for gx in (-0.3, 0.4, 1.0): P(cyl(0.45, 0.06, (gx, 0, 1.15), GOLD, rot=(0, math.pi / 2, 0), v=24))
P(cone(0.22, 0.6, (0.8, 0, 1.85), BLACK, v=16, r2=0.14)); P(cyl(0.2, 0.08, (0.8, 0, 2.17), GOLD, v=16))
P(smooth(sph(0.2, (0.15, 0, 1.6), GOLD, seg=14)))
P(box((0.9, 1.0, 1.25), (-0.95, 0, 1.25), RED, bevel=0.04)); P(box((1.05, 1.1, 0.1), (-0.95, 0, 1.92), BLACK, bevel=0.03))
P(box((0.35, 1.02, 0.35), (-0.95, 0, 1.45), WIN))
P(smooth(sph(0.12, (1.18, 0, 1.15), BULB, seg=10)))
P(cone(0.5, 0.4, (1.35, 0, 0.45), RED, v=3, rot=(0, math.pi / 2, 0)))
for wx in (-0.9, -0.2, 0.5):
    for sy in (-0.48, 0.48): P(cyl(0.28, 0.08, (wx, sy, 0.38), RED, rot=(math.pi / 2, 0, 0), v=20)); P(cyl(0.1, 0.1, (wx, sy * 1.04, 0.38), GOLD, rot=(math.pi / 2, 0, 0), v=12))
P(box((1.6, 0.06, 0.06), (-0.2, -0.53, 0.38), GOLD))
headlamp = light('SPOT', (1.3, 0, 1.15), 80, (1.0, 0.8, 0.5)); headlamp.rotation_euler = (0, math.radians(-90), 0); parts.append(headlamp)
# carriages
for c, body in enumerate((MAROON, TEAL, MAROON)):
    cx = -3.4 - c * 2.6
    P(box((2.3, 0.95, 1.05), (cx, 0, 0.98), body, bevel=0.05)); P(box((2.4, 1.05, 0.12), (cx, 0, 1.56), CREAM, bevel=0.04))
    P(box((2.32, 0.97, 0.08), (cx, 0, 0.62), GOLD))
    for k in range(4): P(box((0.34, 0.99, 0.32), (cx - 0.8 + k * 0.53, 0, 1.12), WIN))
    for k in range(16): P(ico(0.06, (cx - 1.1 + k * 0.147, -0.5, 1.45 - 0.1 * math.sin(math.pi * (k % 8) / 8)), random.choice(MARI), 1))
    for wx in (-0.75, 0.75):
        for sy in (-0.46, 0.46): P(cyl(0.2, 0.07, (cx + wx, sy, 0.3), BLACK, rot=(math.pi / 2, 0, 0), v=16))
    P(box((0.3, 0.3, 0.1), (cx + 1.3, 0, 0.45), BLACK))
    l = light('POINT', (cx, 0, 1.1), 18, (1.0, 0.7, 0.4), 0.3); parts.append(l)
# the last carriage carries a "Just married" style heart
P(smooth(sph(0.22, (-3.4 - 2 * 2.6 - 1.25, 0, 1.2), PINK, scale=(0.4, 1, 1), seg=14)))
for o in parts: o.parent = train
train.location = (0, 0, 0.17)
puffs = [smooth(sph(0.3, (0, 0, -20), WHITE, seg=12)) for _ in range(6)]

cd.lens = 38 if PORTRAIT else 34
cd.dof.aperture_fstop = 0.14
WBG = sc.world.node_tree.nodes['Background']
# Bengal village touches: haystacks, palms by the river, a pond
for i in range(14): x = random.uniform(-28, 30); y = random.uniform(3, 12); cone(0.55, 0.9, (x, y, 0.45), MUSTARD, v=12); cyl(0.5, 0.3, (x, y, 0.15), MUSTARD, v=12)
for i in range(16):
    x = random.choice([random.uniform(RIVER[0] - 6, RIVER[0] - 1.5), random.uniform(RIVER[1] + 1.5, RIVER[1] + 6)]); y = random.uniform(2.5, 18); h = random.uniform(1.8, 2.6)
    cyl(0.06, h, (x, y, h / 2), TRUNK, v=8, rot=(random.uniform(-.15, .15), random.uniform(-.15, .15), 0))
    for k in range(7):
        a = 6.283 * k / 7; box((0.9, 0.18, 0.03), (x + 0.4 * math.cos(a), y + 0.4 * math.sin(a), h - 0.05), LEAVES[0], rot=(0, -0.45, a))
box((4, 3, 0.05), (16, 13, 0.03), WATER)


def tx(t):   # train nose position: rolls steadily, then eases into the station
    return lerp(-8.0, END, 0.86 * t + 0.14 * sm(t))


def path(t):
    x = tx(t); u = sm((t - 0.76) / 0.24)
    p = vlerp((x - 1.8, -7.8, 7.4) if PORTRAIT else (x - 1.8, -8.6, 5.4), (END, -15.5, 10.5) if PORTRAIT else (END, -14.5, 8.2), u)
    l = vlerp((x - 1.4, 3.2, 0.0) if PORTRAIT else (x - 1.4, 1.2, 0.6), (END + 1.0, 4.5, 1.0) if PORTRAIT else (END + 1.0, 3.6, 1.6), u)
    return Vector(p), Vector(l)


def animate(t, p, l):
    x = tx(t); train.location.x = x
    focus = Vector((x - 1.4, 0, 0.9)).lerp(Vector((END + 0.5, 2.6, 1.4)), sm((t - 0.76) / 0.24))
    cd.dof.focus_distance = (focus - p).length
    cd.dof.aperture_fstop = lerp(0.14, 0.3, sm((t - 0.76) / 0.24))
    dusk = sm((t - 0.25) / 0.7)                       # the sun goes down during the journey
    sun.data.energy = lerp(3.4, 0.35, dusk); sun.data.color = (1.0, lerp(0.72, 0.45, dusk), lerp(0.45, 0.30, dusk))
    sun.rotation_euler = (math.radians(lerp(70, 84, dusk)), 0, math.radians(-125))
    WBG.inputs['Strength'].default_value = lerp(0.75, 0.3, dusk)
    for i, pf in enumerate(puffs):   # steam puffs trailing from the chimney
        a = ((t * 40 + i / len(puffs)) % 1.0)
        pf.location = (x + 0.8 - a * 3.0, 0.1 * math.sin(i), 2.3 + a * 1.4); pf.scale = [0.3 + a * 0.9] * 3
        if t > 0.93: pf.location.z = -20


run(path, animate, glare=0.5)
