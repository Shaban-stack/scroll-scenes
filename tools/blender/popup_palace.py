"""Pop-up Palace: a leather-bound book on a candle-lit table. Seen from above, the cover swings open and a layered palace rises
off the page: a night sky with a moon, domes and minarets, a wall of glowing arches, two elephants with howdahs and a border of
lotuses. The camera comes down from overhead to eye level and pushes in between the layers.
Blender -b -P popup_palace.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

TABLE = bumpy(mat('table', (0.10, 0.05, 0.03), 0.62), 3, 0.08, (0.16, 0.08, 0.04), 6)
LEATHER = bumpy(mat('leather', (0.28, 0.03, 0.05), 0.55), 40, 0.15, (0.20, 0.02, 0.04))
PAGES = bumpy(mat('pages', (0.90, 0.85, 0.74), 0.8), 400, 0.2, (0.80, 0.74, 0.62), 1)
PAPER = mat('paper', (0.93, 0.89, 0.80), 0.8, sss=0.15)
FOIL = mat('foil', (0.95, 0.70, 0.30), 0.25, 1.0)
SKY = mat('skyp', (0.04, 0.07, 0.20), 0.8, sss=0.1)
IVORY = mat('ivory', (0.96, 0.90, 0.78), 0.75, sss=0.2)
ROSE = mat('rose', (0.88, 0.38, 0.45), 0.75, sss=0.2)
SAFFRON = mat('saffron', (0.98, 0.58, 0.10), 0.75, sss=0.2)
TEAL = mat('teal', (0.05, 0.42, 0.42), 0.75, sss=0.2)
LOTUS = mat('lotus', (0.95, 0.55, 0.65), 0.75, sss=0.25)
LEAF = mat('leafp', (0.18, 0.45, 0.22), 0.75, sss=0.2)
WIN = mat('win', (1, .85, .6), 0.5, emit=(1.0, 0.70, 0.34), estr=7)
MOONP = mat('moonp', (1, .97, .9), 0.5, emit=(1.0, 0.94, 0.80), estr=3)
STARG = mat('starg', (1, .9, .6), 0.3, emit=(1.0, 0.82, 0.45), estr=10)
BULB = mat('bulb', (1, .9, .7), 0.5, emit=(1.0, 0.80, 0.50), estr=28)
FLAME = mat('flame', (1, .6, .2), 0.5, emit=(1.0, 0.55, 0.15), estr=40)
WAX = mat('wax', (0.95, 0.92, 0.85), 0.5, sss=0.4)
PETAL = mat('petal', (0.75, 0.08, 0.14), 0.5, sss=0.3)
MARI = [mat('m1', (1.0, 0.50, 0.04), 0.5, sss=0.3), mat('m2', (1.0, 0.74, 0.10), 0.5, sss=0.3)]

world((0.01, 0.006, 0.004), (0.02, 0.012, 0.008), (0.03, 0.018, 0.012), 0.3)
box((90, 90, 1), (0, 10, -0.5), TABLE)
for i in range(90):   # far fairy lights (bokeh)
    sph(0.12, (random.uniform(-40, 40), random.uniform(28, 40), random.uniform(1, 18)), BULB, seg=6)
box((90, 1, 40), (0, 42, 15), mat('wall', (0.05, 0.025, 0.02), 0.9))
for (x, y, h) in ((-11.5, -3, 2.4), (-12.5, -0.5, 1.6), (11.8, 2.5, 2.8), (12.6, 5, 1.8)):   # candles
    cyl(0.45, h, (x, y, h / 2), WAX, v=20); sph(0.12, (x, y, h + 0.22), FLAME, scale=(1, 1, 2.2), seg=10)
    light('POINT', (x, y, h + 0.5), 140, (1.0, 0.55, 0.22), 0.25)
for i in range(60):
    p = sph(0.22, (random.uniform(-14, 14), random.uniform(-14, -9) if random.random() < .7 else random.uniform(-14, 10), 0.02), PETAL, scale=(1, 0.7, 0.12), seg=8)
    if abs(p.location.x) < 9 and -9 < p.location.y < 9: p.location.z = -1
key = light('AREA', (0, -8, 16), 1700, (1.0, 0.78, 0.55), 8); key.rotation_euler = (math.radians(35), 0, 0)

H = 0.9                                     # height of the page stack
box((16.6, 8.4, 0.25), (0, 4.2, 0.125), LEATHER, bevel=0.05)          # back cover
box((16.0, 8.0, H - 0.25), (0, 4.1, 0.25 + (H - 0.25) / 2), PAGES)     # back pages
# front half (cover + pages) rotates about the spine
front = bpy.data.objects.new('front', None); sc.collection.objects.link(front)
fp = [box((16.6, 8.4, 0.25), (0, -4.2, -H + 0.125), LEATHER, bevel=0.05), box((16.0, 8.0, H - 0.25), (0, -4.1, -H + 0.25 + (H - 0.25) / 2), PAGES)]
for r, w in ((2.4, 0.06), (1.9, 0.04), (1.2, 0.05)): fp.append(torus(r, w, (0, -4.2, -H - 0.01), FOIL))   # gold mandala on the outside
for i in range(16):
    a = 6.283 * i / 16; fp.append(sph(0.16, (2.15 * math.cos(a), -4.2 + 2.15 * math.sin(a), -H - 0.02), FOIL, scale=(1, 1, .3), seg=8))
    fp.append(sph(0.1, (3.0 * math.cos(a + .2), -4.2 + 3.0 * math.sin(a + .2), -H - 0.02), FOIL, scale=(1, 1, .3), seg=8))
for sx in (-1, 1):
    for sy in (-1, 1): fp.append(box((1.2, 0.08, 0.05), (sx * 7.2, -4.2 + sy * 3.6, -H - 0.02), FOIL))
def border(y0, y1, z, out):   # gold foil border + corner rosettes printed on a page
    for (w, d, x, y) in ((14.6, 0.08, 0, y0 + 0.5), (14.6, 0.08, 0, y1 - 0.5), (0.08, abs(y1 - y0) - 1, -7.3, (y0 + y1) / 2), (0.08, abs(y1 - y0) - 1, 7.3, (y0 + y1) / 2)):
        out.append(box((w, d, 0.01), (x, y, z), FOIL))
    for (x, y) in ((-7.3, y0 + 0.5), (7.3, y0 + 0.5), (-7.3, y1 - 0.5), (7.3, y1 - 0.5)):
        out.append(torus(0.28, 0.03, (x, y, z), FOIL))
        for k in range(8): a = 6.283 * k / 8; out.append(sph(0.06, (x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), z), FOIL, scale=(1, 1, .3), seg=6))
border(-8.0, 0.0, 0.006, fp)
for r, n in ((2.2, 24), (1.6, 16), (1.0, 10)):     # a printed lotus mandala in the middle of the front page
    fp.append(torus(r, 0.025, (0, -4.0, 0.006), FOIL))
    for k in range(n):
        a = 6.283 * k / n; o = sph(0.09, (r * math.cos(a), -4.0 + r * math.sin(a), 0.006), random.choice([ROSE, SAFFRON, FOIL]), scale=(1.6, 0.7, .2), seg=8); o.rotation_euler = (0, 0, a); fp.append(o)
for o in fp: o.parent = front
bk = []; border(0.0, 8.0, H + 0.003, bk)


def rim(pts, s=1.05):
    cx = sum(p[0] for p in pts) / len(pts); cz = min(p[1] for p in pts)
    return [(cx + (x - cx) * s, cz + (z - cz) * s) for x, z in pts]


def arch_pts(cx, w, h, z0=0.0):
    out = [(cx - w / 2, z0), (cx - w / 2, z0 + h - w / 2)]
    for i in range(1, 12): a = math.pi * i / 12; out.append((cx - w / 2 * math.cos(a), z0 + h - w / 2 + w / 2 * math.sin(a)))
    out += [(cx + w / 2, z0 + h - w / 2), (cx + w / 2, z0)]
    return out


layers = []
def layer(y, objs):
    e = bpy.data.objects.new('L', None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = (0, y, H + 0.006 * (6 - len(layers))); layers.append(e); return e


def card(pts, m, trim=True, d=0.04):
    out = [extrude_outline(pts, d, m)]
    if trim: o = extrude_outline(rim(pts), 0.02, FOIL); o.location.y = d; out.append(o)
    return out


# L0 night sky arch with moon and stars
sky = arch_pts(0, 15, 9.5); objs = card(sky, SKY)
m = cyl(1.0, 0.03, (3.8, -0.02, 7.4), MOONP, rot=(math.pi / 2, 0, 0), v=32); objs.append(m)
for i in range(70):
    x = random.uniform(-7, 7); z = random.uniform(3.5, 9.0)
    if z > 9.5 - 7.5 + math.sqrt(max(0, 56.25 - x * x)) - 0.3: continue
    objs.append(ico(random.uniform(0.04, 0.09), (x, -0.03, z), STARG, 1))
layer(6.9, objs)

# L1 palace silhouette: minarets, side domes, a big central dome
top = [(-6.6, 0), (-6.6, 4.8), (-6.3, 5.7), (-6.0, 4.8), (-6.0, 3.0), (-4.4, 3.0)] + dome_pts(-3.4, 3.0, 2.0, 1.5) + [(-1.6, 3.0), (-1.6, 3.7)] \
    + dome_pts(0, 3.7, 3.0, 2.3) + [(1.6, 3.7), (1.6, 3.0)] + dome_pts(3.4, 3.0, 2.0, 1.5) + [(4.4, 3.0), (6.0, 3.0), (6.0, 4.8), (6.3, 5.7), (6.6, 4.8), (6.6, 0)]
top = [p for i, p in enumerate(top) if i == 0 or (abs(p[0] - top[i - 1][0]) > 1e-4 or abs(p[1] - top[i - 1][1]) > 1e-4)]
objs = card(top, IVORY)
for x in (-6.3, 6.3):
    for z in (1.2, 2.4, 3.6): objs.append(extrude_outline(arch_pts(x, 0.3, 0.6, z), 0.01, WIN)); objs[-1].location.y = -0.02
for x in (-4.8, -3.4, -2.0, 2.0, 3.4, 4.8): objs.append(extrude_outline(arch_pts(x, 0.6, 1.2, 1.4), 0.01, WIN)); objs[-1].location.y = -0.02
objs.append(extrude_outline(arch_pts(0, 1.0, 1.8, 3.9), 0.01, WIN)); objs[-1].location.y = -0.02
for i in range(40): objs.append(sph(0.05, (-6.0 + i * 0.3, -0.06, 3.0 - 0.25 * math.sin(math.pi * (i % 10) / 10)), BULB, seg=6))
layer(5.3, objs)

# L2 front wall with crenellations and glowing arches
wall = [(-7.2, 0)]
x = -7.2; up = False
while x < 7.19:
    z = 3.55 if up else 3.2; wall += [(x, z), (min(x + 0.6, 7.2), z)]; x += 0.6; up = not up
wall += [(7.2, 0)]
objs = card(wall, ROSE)
for k in range(-3, 4):
    w, h = (1.5, 2.6) if k == 0 else (0.9, 1.8)
    objs.append(extrude_outline(arch_pts(k * 1.9, w, h, 0.0 if k == 0 else 0.4), 0.01, WIN)); objs[-1].location.y = -0.02
    objs.append(extrude_outline(rim(arch_pts(k * 1.9, w, h, 0.0 if k == 0 else 0.4), 1.12), 0.01, FOIL)); objs[-1].location.y = -0.01
for i in range(48): objs.append(ico(0.07, (-7.0 + i * 0.3, -0.07, 3.0 - 0.3 * math.sin(math.pi * (i % 8) / 8)), random.choice(MARI), 1))
layer(3.7, objs)

# L3 two elephants with howdahs facing each other
E = [(0.0, 0.0), (0.45, 0.0), (0.5, 0.7), (1.3, 0.7), (1.35, 0.0), (1.8, 0.0), (1.85, 0.85), (2.1, 0.95), (2.3, 0.5), (2.32, 0.1),
     (2.5, 0.05), (2.55, 0.45), (2.58, 1.0), (2.5, 1.55), (2.3, 1.9), (1.95, 2.0), (1.7, 1.85), (1.2, 2.05), (0.6, 1.95), (0.15, 1.6),
     (0.02, 1.15), (-0.18, 0.95), (-0.12, 0.88), (0.0, 0.95)]
objs = []
for side in (-1, 1):   # left one faces right (trunk toward the centre), right one is its mirror
    s = 1.45; pts = [(side * -(x * s - 4.6), z * s) for x, z in E]
    if side > 0: pts = pts[::-1]
    objs += card(pts, SAFFRON)
    hx = side * 3.2
    objs += card([(hx - 0.7, 2.75), (hx - 0.7, 3.45)] + dome_pts(hx, 3.45, 1.1, 0.8) + [(hx + 0.7, 3.45), (hx + 0.7, 2.75)], TEAL)
    objs.append(extrude_outline([(hx - 0.85, 2.6), (hx - 0.85, 2.85), (hx + 0.85, 2.85), (hx + 0.85, 2.6)], 0.01, FOIL)); objs[-1].location.y = -0.02
    objs.append(sph(0.09, (side * 1.75, -0.05, 2.45), FOIL, scale=(1, .3, 1), seg=8))
for i in range(22): objs.append(ico(0.08, (-1.0 + i * 0.095, -0.06, 1.75 - 0.55 * math.sin(math.pi * i / 21)), random.choice(MARI), 1))
layer(2.2, objs)

# L4 border of lotuses
lot = [(-7.6, 0)]
for i in range(181):
    x = -7.6 + 15.2 * i / 180; ph = (x + 7.6) / 1.27 % 1.0
    lot.append((x, 0.35 + 0.9 * math.sin(math.pi * ph) ** 0.7))
lot += [(7.6, 0)]
objs = card(lot, LOTUS)
lv = [(-7.7, 0)] + [(-7.7 + 15.4 * i / 60, 0.35 + 0.18 * math.sin(i * 1.3)) for i in range(61)] + [(7.7, 0)]
objs.append(extrude_outline(lv, 0.03, LEAF)); objs[-1].location.y = -0.05
layer(0.9, objs)

cd.lens = 26 if PORTRAIT else 30
cd.dof.aperture_fstop = 2.2

K = [   # (t, camera, look-at)
    (0.00, (0, -1.0, 18), (0, 1.2, 0)),
    (0.30, (0, -13, 13), (0, 3, 1.5)),
    (0.62, (0, -12.5, 3.0), (0, 3, 3.4)),
    (1.00, (0.3, -5.2, 2.0), (0, 5, 3.4)),
]


def path(t):
    for i in range(len(K) - 1):
        t0, p0, l0 = K[i]; t1, p1, l1 = K[i + 1]
        if t <= t1:
            u = sm((t - t0) / (t1 - t0)); return vlerp(p0, p1, u), vlerp(l0, l1, u)
    return Vector(K[-1][1]), Vector(K[-1][2])


def animate(t, p, l):
    o = sm((t - 0.03) / 0.27)                         # the cover opens
    front.rotation_euler.x = math.pi * (1 - o); front.location = (0, 0, H + 0.2 * (1 - o))
    n = len(layers)
    for i, e in enumerate(layers):                    # back layers rise first
        u = sm((t - 0.14 - 0.05 * i) / 0.26)
        e.rotation_euler.x = -math.pi / 2 * (1 - u); e.scale = (1, 1, max(0.01, u))   # unfolds up out of the page
    cd.dof.focus_distance = (Vector((0, 3.0, 2.5)) - p).length if t > 0.3 else (Vector((0, 2, H)) - p).length


run(path, animate, glare=0.55)
