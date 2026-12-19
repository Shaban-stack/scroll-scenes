"""Carousel Nights: a vintage carousel turning at a night fair, ringed with bulbs, a Ferris wheel and strings of lights behind.
The camera orbits the carousel as it turns (horses rising and falling), drifting closer and higher, and ends facing it head-on.
Blender -b -P carousel.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

GROUND = bumpy(mat('ground', (0.05, 0.05, 0.07), 0.35), 30, 0.25, (0.09, 0.08, 0.1), 4)
GRASS = bumpy(mat('grass', (0.03, 0.07, 0.04), 0.9), 20, 0.3)
GOLD = mat('gold', (0.95, 0.70, 0.30), 0.25, 1.0)
CREAM = mat('cream', (0.95, 0.88, 0.75), 0.45)
RED = mat('red', (0.62, 0.04, 0.08), 0.4)
WHITE = mat('white', (0.95, 0.94, 0.92), 0.4)
TEAL = mat('teal', (0.05, 0.38, 0.40), 0.4)
PINK = mat('pink', (0.92, 0.45, 0.58), 0.4)
MIRROR = mat('mirror', (0.9, 0.9, 0.95), 0.05, 1.0)
HORSE = [mat('h1', (0.96, 0.94, 0.90), 0.35), mat('h2', (0.92, 0.80, 0.62), 0.35), mat('h3', (0.30, 0.20, 0.14), 0.35)]
SADDLE = [RED, TEAL, PINK]
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.78, 0.45), estr=22)
BULB2 = mat('bulb2', (1, .8, .9), 0.5, emit=(1.0, 0.45, 0.60), estr=18)
STAR = mat('star', (1, 1, 1), 0.5, emit=(0.9, 0.92, 1.0), estr=12)
TREE = mat('tree', (0.02, 0.05, 0.03), 0.8)
glow(BULB, BULB2, STAR)

world((0.004, 0.008, 0.03), (0.02, 0.03, 0.09), (0.10, 0.06, 0.12), 0.6, 0.47, 0.55, 0.8)

box((80, 80, 1), (0, 0, -0.5), GRASS)
cyl(9, 0.04, (0, 0, 0.02), GROUND, v=64)                          # paved circle around the ride

C = empty()                                                        # everything that turns
_m = lambda o: parent(o, C)
_m(cyl(4.2, 0.45, (0, 0, 0.25), CREAM, v=48)); _m(cyl(4.25, 0.12, (0, 0, 0.48), GOLD, v=48))
for i in range(32):                                                # step-skirt bulbs
    a = 2 * math.pi * i / 32; _m(sph(0.05, (4.24 * math.cos(a), 4.24 * math.sin(a), 0.25), BULB, seg=6))
# centre column: mirrored panels with bulbs
_m(cyl(1.05, 3.4, (0, 0, 2.15), GOLD, v=12))
for i in range(12):
    a = 2 * math.pi * (i + .5) / 12
    pnl = _m(box((0.42, 0.04, 2.6), (1.07 * math.cos(a), 1.07 * math.sin(a), 2.2), MIRROR, rot=(0, 0, a + math.pi / 2)))
    for k in range(5): _m(sph(0.045, (1.12 * math.cos(a), 1.12 * math.sin(a), 1.1 + k * 0.55), BULB, seg=6))
# canopy: striped cone + scalloped rim with bulbs
roof = _m(cone(4.6, 1.8, (0, 0, 4.75), RED, v=32)); roof.data.materials.append(WHITE)
for i, p in enumerate(roof.data.polygons): p.material_index = i % 2
_m(cyl(4.5, 0.7, (0, 0, 3.7), CREAM, v=48)); _m(cyl(4.55, 0.1, (0, 0, 4.05), GOLD, v=48)); _m(cyl(4.55, 0.1, (0, 0, 3.35), GOLD, v=48))
for i in range(24):
    a = 2 * math.pi * (i + .5) / 24
    _m(smooth(sph(0.42, (4.5 * math.cos(a), 4.5 * math.sin(a), 3.3), RED if i % 2 else WHITE, scale=(1, 1, 0.55), seg=16)))
for i in range(48):
    a = 2 * math.pi * i / 48; _m(sph(0.06, (4.58 * math.cos(a), 4.58 * math.sin(a), 3.72), BULB if i % 3 else BULB2, seg=6))
for i in range(24):                                                # bulbs along the roof ribs
    a = 2 * math.pi * i / 24
    for k in range(1, 5):
        r = 4.6 * (1 - k / 5); _m(sph(0.045, (r * math.cos(a), r * math.sin(a), 3.85 + 1.8 * k / 5), BULB, seg=6))
_m(sph(0.28, (0, 0, 5.85), GOLD)); _m(cyl(0.03, 0.8, (0, 0, 6.3), GOLD)); _m(box((0.02, 0.5, 0.3), (0, 0.25, 6.55), RED))

# horses: flat carved silhouettes on twisted gold poles, two rings
HS = [(-.95, .45), (-.75, .62), (-.55, .55), (-.2, .62), (.25, .62), (.45, .78), (.55, 1.05), (.75, 1.12), (.82, .98), (.62, .82),
      (.7, .62), (.6, .3), (.5, 0), (.62, -.35), (.5, -.38), (.38, -.05), (.3, .2), (-.3, .2), (-.42, -.05), (-.55, -.38),
      (-.66, -.35), (-.55, 0), (-.68, .28), (-.95, .3), (-1.15, .1), (-1.05, .38)]
horses = []
for ring, R, n in ((0, 3.4, 10), (1, 2.25, 8)):
    for i in range(n):
        a = 2 * math.pi * (i + ring * .5) / n
        ph = i * 1.7 + ring
        h = extrude_outline([(x * 0.62, z * 0.62) for x, z in HS], 0.22, HORSE[(i + ring) % 3], 'horse')
        h.location = (R * math.cos(a), R * math.sin(a), 1.6); h.rotation_euler = (0, 0, a + math.pi / 2)
        bevel = h.modifiers.new('b', 'BEVEL'); bevel.width = 0.04; bevel.segments = 2
        sd = box((0.34, 0.26, 0.1), (0, 0.11, 0.45), SADDLE[(i + ring) % 3]); parent(sd, h)
        mn = box((0.36, 0.26, 0.08), (0.36, 0.11, 0.6), GOLD, rot=(0, 0.9, 0)); parent(mn, h)
        _m(h); horses.append((h, ph))
        _m(cyl(0.045, 2.9, (R * math.cos(a), R * math.sin(a), 1.95), GOLD, v=8))

# lamp posts with bulbs strung to the canopy top
posts = []
for i in range(10):
    a = 2 * math.pi * i / 10 + 0.3; R = 11
    x, y = R * math.cos(a), R * math.sin(a)
    cyl(0.07, 4.2, (x, y, 2.1), GOLD, v=8); sph(0.22, (x, y, 4.3), BULB, seg=10); posts.append((x, y))
for x, y in posts:                                                 # catenary of bulbs from post to the canopy finial
    for k in range(1, 24):
        u = k / 24; px, py = lerp(x, 0, u), lerp(y, 0, u); pz = lerp(4.3, 6.0, u) - 0.6 * math.sin(math.pi * u)
        sph(0.05, (px, py, pz), BULB if k % 2 else BULB2, seg=6)

# Ferris wheel behind
FW = empty((6, 26, 9.5))
for k, ang in enumerate([0, 0]):
    torus(8, 0.12, (0, -0.6 + 1.2 * k, 0), WHITE, rot=(math.pi / 2, 0, 0)).parent = FW
for i in range(16):
    a = 2 * math.pi * i / 16
    for sy in (-0.6, 0.6): parent(box((0.08, 0.08, 8), (4 * math.cos(a), sy, 4 * math.sin(a)), WHITE, rot=(0, -a + math.pi / 2, 0)), FW)
    for k in range(6): parent(sph(0.09, ((1.3 + k * 1.3) * math.cos(a), -0.7, (1.3 + k * 1.3) * math.sin(a)), BULB2 if i % 2 else BULB, seg=6), FW)
    g = box((0.7, 0.9, 0.6), (8.4 * math.cos(a), 0, 8.4 * math.sin(a) - 0.5), [RED, TEAL, PINK, CREAM][i % 4], bevel=0.1); parent(g, FW)
for sx in (-3, 3): cyl(0.15, 12, (6 + sx, 26, 4), WHITE, rot=(0, math.radians(-14 if sx > 0 else 14), 0))

# tents and trees on the edges
for i, (x, y, c) in enumerate([(-14, 14, RED), (-8, 20, TEAL), (16, 12, PINK), (-18, 4, CREAM), (18, 22, RED)]):
    box((3, 3, 2), (x, y, 1), c); cone(2.4, 1.6, (x, y, 2.8), WHITE, v=4).rotation_euler = (0, 0, math.pi / 4)
    for k in range(8): sph(0.06, (x - 1.4 + k * 0.4, y - 1.55, 1.9), BULB, seg=6)
for i in range(40):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(22, 34)
    x, y = r * math.cos(a), r * math.sin(a); s = random.uniform(2, 4)
    cone(s * 0.6, s * 2, (x, y, s), TREE, v=8)
for i in range(160):
    a = random.uniform(0, 2 * math.pi); e = random.uniform(0.25, 1.2)
    sph(random.uniform(0.08, 0.18), (90 * math.cos(a) * math.cos(e), 90 * math.sin(a) * math.cos(e), 90 * math.sin(e)), STAR, seg=4)

# lights: warm under the canopy, cool moon, warm fill from the fair
light('POINT', (0, 0, 3.0), 900, (1.0, 0.72, 0.42), 1.5)
for i in range(4):
    a = math.pi / 2 * i + .4; light('POINT', (6 * math.cos(a), 6 * math.sin(a), 4.2), 260, (1.0, 0.7, 0.45), 1.0)
light('SUN', (0, 0, 30), 0.35, (0.6, 0.7, 1.0), 0.05).rotation_euler = (math.radians(55), 0, math.radians(200))
cd.dof.aperture_fstop = 2.8


def path(t):
    a = math.radians(lerp(-300, -90, sm(t)))                          # orbit counter-clockwise, ending front-on at -y (Ferris wheel behind)
    R = lerp(10.0 if PORTRAIT else 12.5, 7.2 if PORTRAIT else 9.6, sm(t))
    h = lerp(2.0, 3.0, sm(t)) + 0.5 * math.sin(t * math.pi)
    return Vector((R * math.cos(a), R * math.sin(a), h)), Vector((0, 0, lerp(2.2, 2.9, t)))


def animate(t, p, l):
    C.rotation_euler = (0, 0, -t * 2 * math.pi * 0.9)
    for h, ph in horses: h.location.z = 1.6 + 0.32 * math.sin(t * 2 * math.pi * 4 + ph)
    FW.rotation_euler = (0, t * 2 * math.pi * 0.12, 0)
    cd.dof.focus_distance = (l - p).length * 0.85


run(path, animate, glare=0.75, threshold=0.85)
