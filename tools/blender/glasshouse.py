"""Glasshouse Bloom: a Victorian iron-and-glass conservatory at golden hour, full of palms and flowering plants, a long dinner
table dressed with candles and a flower runner, floral chandeliers hanging from the vault and a flower arch at the far end.
The camera steps in at the door, then cranes up and over the table and ends high under the glass vault, looking down at the arch.
Blender -b -P glasshouse.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

IRON = mat('iron', (0.90, 0.90, 0.86), 0.35, 0.3)
GLASS = mat('glass', (0.85, 0.95, 0.92), 0.05, alpha=0.10)
TILE = bumpy(mat('tile', (0.62, 0.42, 0.32), 0.6), 6, 0.2, (0.50, 0.34, 0.26), 2)
GRASS = bumpy(mat('grass', (0.20, 0.32, 0.10), 0.9), 18, 0.3, (0.30, 0.40, 0.12))
LINEN = bumpy(mat('linen', (0.95, 0.93, 0.89), 0.8), 80, 0.1)
WOOD = mat('wood', (0.35, 0.20, 0.10), 0.5)
POT = bumpy(mat('pot', (0.66, 0.32, 0.18), 0.8), 20, 0.2)
TRUNK = bumpy(mat('trunk', (0.32, 0.24, 0.16), 0.9), 25, 0.5)
LEAVES = [mat('l%d' % i, c, 0.6, sss=0.25) for i, c in enumerate([(0.08, 0.30, 0.08), (0.16, 0.40, 0.12), (0.26, 0.46, 0.14)])]
FLOW = [mat('f%d' % i, c, 0.5, sss=0.3) for i, c in enumerate([(0.98, 0.95, 0.92), (0.96, 0.60, 0.66), (0.98, 0.80, 0.70), (0.80, 0.25, 0.40), (0.98, 0.88, 0.45)])]
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.68, 0.30), estr=24)
FAIRY = mat('fairy', (1, .9, .7), 0.5, emit=(1.0, 0.80, 0.50), estr=16)
GOLD = mat('gold', (0.95, 0.72, 0.36), 0.25, 1.0)
CRYST = mat('cryst', (1, 1, 1), 0.0, trans=1.0)
glow(FLAME, FAIRY)
world((0.25, 0.35, 0.55), (0.95, 0.65, 0.42), (1.0, 0.78, 0.50), 1.0, 0.48, 0.56, 0.78)
sun = light('SUN', (0, 0, 20), 4.5, (1.0, 0.74, 0.48), 0.03); sun.rotation_euler = (math.radians(68), 0, math.radians(-62))

W, L, WH, VR = 10.0, 26.0, 4.0, 5.0          # width, length, wall height, vault radius
box((120, 120, 1), (0, 10, -0.5), GRASS)
box((W, L, 0.06), (0, L / 2, 0.03), TILE)
# iron frame: wall posts and vault ribs every 1.6 m, purlins along the length, glass skin
NSEG = 14
for i in range(int(L / 1.6) + 1):
    y = i * 1.6
    for sx in (-1, 1): box((0.12, 0.12, WH), (sx * W / 2, y, WH / 2), IRON)
    for k in range(NSEG):                                                       # rib as straight segments along the half circle
        a0, a1 = math.pi * k / NSEG, math.pi * (k + 1) / NSEG
        p0 = Vector((VR * math.cos(a0), y, WH + VR * math.sin(a0))); p1 = Vector((VR * math.cos(a1), y, WH + VR * math.sin(a1)))
        m = (p0 + p1) / 2; d = p1 - p0
        box((0.1, 0.1, d.length + 0.02), m, IRON, rot=(0, math.atan2(d.x, d.z), 0))
    for sx in (-1, 1): box((0.08, 0.08, 0.08), (sx * W / 2, y, WH), IRON)
for k in range(NSEG + 1):
    a = math.pi * k / NSEG
    box((0.07, L, 0.07), (VR * math.cos(a), L / 2, WH + VR * math.sin(a)), IRON)
for sx in (-1, 1):
    for z in (0.6, 2.2, 3.9): box((0.07, L, 0.07), (sx * W / 2, L / 2, z), IRON)
    box((0.03, L, WH), (sx * W / 2, L / 2, WH / 2), GLASS)
    box((0.3, L, 0.6), (sx * (W / 2 - 0.1), L / 2, 0.3), TILE)                 # low brick plinth
for k in range(NSEG):
    a0, a1 = math.pi * k / NSEG, math.pi * (k + 1) / NSEG; am = (a0 + a1) / 2
    box((0.02, L, 2 * VR * math.sin(math.pi / NSEG / 2)), (VR * math.cos(am), L / 2, WH + VR * math.sin(am)), GLASS, rot=(0, -am, 0))
# end walls: glass with a door frame at the front, fan window at the back
for y in (0, L):
    box((W, 0.03, WH), (0, y, WH / 2), GLASS) if y == L else None
    for x in (-3.5, -1.2, 1.2, 3.5): box((0.1, 0.1, WH + VR * math.sqrt(max(0, 1 - (x / VR) ** 2))), (x, y, (WH + VR * math.sqrt(max(0, 1 - (x / VR) ** 2))) / 2), IRON)
for k in range(10):
    a = math.pi * k / 9; box((0.06, 0.06, VR), (VR / 2 * math.cos(a), L, WH + VR / 2 * math.sin(a)), IRON, rot=(0, -a + math.pi / 2, 0))

# fairy lights along the purlins
fl = sph(0.035, (0, 0, -300), FAIRY, seg=6)
for k in range(2, NSEG - 1, 2):
    a = math.pi * k / NSEG
    for j in range(60):
        y = j * L / 60; inst(fl, ((VR - 0.12) * math.cos(a), y, WH + (VR - 0.12) * math.sin(a) - 0.12 * abs(math.sin(j * 1.3))))

# plants: palms, potted shrubs in bloom, ferns
def palm(x, y, h):
    cyl(0.5, 0.6, (x, y, 0.3), POT, v=16)
    for k in range(6): cyl(0.14 - k * 0.012, h / 6 + 0.02, (x + 0.05 * k, y, 0.6 + h / 6 * (k + .5)), TRUNK, v=8)
    top = Vector((x + 0.3, y, 0.6 + h))
    for k in range(9):
        a = 2 * math.pi * k / 9
        for j in range(5):
            u = (j + 1) / 5; d = Vector((math.cos(a) * u * 2.0, math.sin(a) * u * 2.0, 0.4 * u - 1.4 * u * u))
            lf = sph(0.5 - 0.06 * j, top + d, LEAVES[k % 3], scale=(1, 0.32, 0.06), seg=8); lf.rotation_euler = (0.3, -0.5 * u, a)
def shrub(x, y, s, fm):
    cyl(0.35 * s, 0.5 * s, (x, y, 0.25 * s), POT, v=14)
    b = smooth(ico(0.6 * s, (x, y, 0.5 * s + 0.55 * s), LEAVES[1], sub=2)); b.scale = (1, 1, 0.9)
    for k in range(int(26 * s)):
        th = random.uniform(0, 2 * math.pi); ph = random.uniform(0, 1.3)
        p = Vector((x, y, 1.05 * s)) + 0.6 * s * Vector((math.cos(th) * math.sin(ph + .3), math.sin(th) * math.sin(ph + .3), math.cos(ph + .3)))
        sph(0.07 * s + 0.02, p, fm, seg=8)
for y in (2.5, 9.0, 16.0, 23.0):
    for sx in (-1, 1): palm(sx * 3.9, y + random.uniform(-.5, .5), random.uniform(3.6, 4.6))
for i in range(20):
    y = 1.0 + i * 1.25
    for sx in (-1, 1):
        if random.random() < 0.8: shrub(sx * random.uniform(3.0, 4.3), y + random.uniform(-.3, .3), random.uniform(0.7, 1.1), FLOW[random.randrange(5)])

# dinner table down the middle
TY0, TY1 = 4.0, 19.0
box((1.6, TY1 - TY0, 0.06), (0, (TY0 + TY1) / 2, 0.76), LINEN)
box((1.64, TY1 - TY0 + 0.04, 0.5), (0, (TY0 + TY1) / 2, 0.52), LINEN)
for i in range(int(TY1 - TY0)):
    y = TY0 + 0.5 + i
    for sx in (-1, 1):
        box((0.45, 0.45, 0.05), (sx * 1.15, y, 0.46), WOOD)
        box((0.45, 0.05, 0.6), (sx * 1.38, y, 0.78), WOOD, rot=(0, 0, math.pi / 2))
        cyl(0.13, 0.015, (sx * 0.5, y, 0.8), FLOW[0], v=20); cyl(0.04, 0.2, (sx * 0.5 - 0.2 * sx, y + 0.2, 0.9), CRYST, v=10)
    for k in range(3):
        yy = y - 0.33 + k * 0.33
        h = 0.2 + 0.15 * ((i + k) % 3)
        cyl(0.03, h, (0.12 * (k - 1), yy, 0.79 + h / 2), LINEN, v=8); sph(0.02, (0.12 * (k - 1), yy, 0.79 + h + 0.04), FLAME, scale=(1, 1, 1.8), seg=6)
    for k in range(7):
        sph(random.uniform(0.05, 0.09), (random.gauss(0, 0.12), y + random.uniform(-.5, .5), 0.85), FLOW[random.randrange(5)], seg=8)
        sph(0.07, (random.gauss(0, 0.15), y + random.uniform(-.5, .5), 0.82), LEAVES[random.randrange(3)], scale=(1, 0.5, 0.2), seg=6)
for i in range(4):                                                              # floral chandeliers
    y = TY0 + 1.8 + i * 3.8
    cyl(0.01, 2.6, (0, y, 7.2), GOLD, v=4)
    torus(0.9, 0.04, (0, y, 5.9), GOLD)
    for k in range(40):
        a = 2 * math.pi * k / 40
        sph(0.11, (0.9 * math.cos(a), y + 0.9 * math.sin(a), 5.9 + random.uniform(-.06, .1)), FLOW[k % 5], seg=8)
        if k % 3 == 0:
            for j in range(4): sph(0.05, (0.9 * math.cos(a), y + 0.9 * math.sin(a), 5.7 - j * 0.22), LEAVES[j % 3], scale=(1, 0.5, 1.4), seg=6)
        if k % 5 == 0: sph(0.04, (0.9 * math.cos(a), y + 0.9 * math.sin(a), 6.02), FLAME, scale=(1, 1, 1.8), seg=6)
    light('POINT', (0, y, 5.5), 60, (1.0, 0.72, 0.42), 0.4)
# flower arch at the far end
AY = 22.0
for k in range(120):
    u = k / 119; a = math.pi * u
    p = Vector((1.9 * math.cos(a), AY, 0.2 + 3.4 * math.sin(a) ** 0.85 + (0 if 0.05 < u < 0.95 else 0)))
    for j in range(3):
        sph(random.uniform(0.11, 0.18), p + Vector((random.gauss(0, .12), random.gauss(0, .15), random.gauss(0, .12))), FLOW[random.randrange(5)], seg=8)
    sph(0.14, p + Vector((random.gauss(0, .2), random.gauss(0, .2), random.gauss(0, .15))), LEAVES[k % 3], scale=(1, 0.5, 0.3), seg=6)
petal = sph(0.04, (0, 0, -300), FLOW[1], scale=(1, 0.7, 0.15), seg=6); petal2 = sph(0.04, (0, 0, -300), FLOW[0], scale=(1, 0.7, 0.15), seg=6)
for i in range(500):
    inst(petal if i % 2 else petal2, (random.gauss(0, 0.9), random.uniform(19.3, 24.5), 0.07), (0, 0, random.uniform(0, 6.3)), random.uniform(0.8, 1.3))
# trees outside
for i in range(40):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(16, 40)
    x, y = r * math.cos(a), 12 + r * math.sin(a); s = random.uniform(3, 6)
    cyl(0.25, s, (x, y, s / 2), TRUNK, v=8); smooth(ico(s * 0.55, (x, y, s * 1.1), LEAVES[i % 3], sub=2))
cd.dof.aperture_fstop = 3.5

K = [(0.00, (0.3, 0.6, 1.5), (0, 10, 2.6)),
     (0.38, (1.9, 6.0, 3.2), (0, 14, 2.2)),
     (0.72, (1.8, 11.2, 6.6), (0, 17.5, 1.4)),
     (1.00, (0.0, 14.8, 7.9), (0, 21.0, 1.2))]
for _o in bpy.data.objects:                       # smooth every sphere-ish mesh (flowers, leaves, bushes)
    if _o.type == 'MESH' and _o.data.name.startswith(('Sphere', 'Icosphere')):
        for _p in _o.data.polygons: _p.use_smooth = True


def path(t):
    return keys(K, t)


def animate(t, p, l):
    cd.dof.focus_distance = max(3.0, (l - p).length * 0.8)


run(path, animate, glare=0.5, threshold=1.0)
