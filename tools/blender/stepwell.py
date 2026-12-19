"""Baori Lights: an ancient Rajasthani stepwell at night, its zigzag stairs lined with hundreds of diyas and marigold strings.
The camera starts at the rim looking down into the geometric pit and descends the terraces to a little mandap on the water,
with the carved palace facade glowing ahead.
Blender -b -P stepwell.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

STONE = bumpy(mat('stone', (0.50, 0.33, 0.21), 0.85), 14, 0.35, (0.38, 0.24, 0.16), 4)
STONE2 = bumpy(mat('stone2', (0.58, 0.40, 0.26), 0.8), 20, 0.3, (0.45, 0.30, 0.2), 3)
DARK = mat('dark', (0.03, 0.02, 0.02), 0.9)
WATER = bumpy(mat('water', (0.02, 0.05, 0.06), 0.03), 3, 0.12, None, 5)
CLAY = mat('clay', (0.45, 0.18, 0.08), 0.8)
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.62, 0.22), estr=28)
WARM = mat('warm', (1, .7, .4), 0.5, emit=(1.0, 0.55, 0.22), estr=4)
MARI = [mat('m1', (1.0, 0.45, 0.03), 0.5, sss=0.3), mat('m2', (1.0, 0.72, 0.08), 0.5, sss=0.3)]
RED = mat('red', (0.6, 0.04, 0.05), 0.5, sss=0.2)
GOLD = mat('gold', (0.95, 0.68, 0.28), 0.3, 1.0)
STAR = mat('star', (1, 1, 1), 0.5, emit=(0.9, 0.92, 1.0), estr=10)
MOON = mat('moon', (1, 1, 1), 0.5, emit=(1.0, 0.95, 0.85), estr=5)
glow(FLAME, WARM, STAR, MOON)
world((0.004, 0.007, 0.03), (0.015, 0.02, 0.06), (0.05, 0.04, 0.07), 0.5, 0.47, 0.55, 0.8)

S0, D, H, L = 15.0, 0.7, 1.0, 13          # top half-size, inset per level, level height, number of levels
FY = 6.0                                    # north palace facade plane
BOT = -L * H
s = lambda k: S0 - k * D
# ground around the pit
for (sx, sy, cx, cy) in ((80, 30, 0, -S0 - 15), (80, 40, 0, FY + 20), (30, 60, -S0 - 15, 0), (30, 60, S0 + 15, 0)):
    box((sx, sy, 2), (cx, cy, -1), STONE2)
# terraces: solid blocks on S, E and W faces (their inner faces make the risers)
for k in range(L):
    z = -k * H; a, b = s(k), s(k + 1); hh = z - (BOT - 1)
    box((2 * a, a - b, hh), (0, -(a + b) / 2, z - hh / 2), STONE)
    for sg in (-1, 1):
        ylo, yhi = -a, FY
        box((a - b, yhi - ylo, hh), (sg * (a + b) / 2, (ylo + yhi) / 2, z - hh / 2), STONE)
    box((2 * a, 0.06, 0.06), (0, -b - 0.02, z + 0.03), STONE2)

# one V-shaped double flight of stairs, joined, reused as linked copies on every riser
parts = []
for side in (-1, 1):
    for j in range(4):
        hgt = (j + 1) * H / 4
        parts.append(box((0.26, 0.34, hgt), (side * (1.0 - 0.26 * j), 0.17, -H + hgt / 2), STONE2))
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); unit = bpy.context.active_object; unit.location = (0, 0, -500)
diya = cyl(0.07, 0.05, (0, 0, -500), CLAY, v=8); flame = sph(0.03, (0, 0, -500), FLAME, scale=(1, 1, 1.8), seg=6)
mari = sph(0.05, (0, 0, -500), MARI[0], seg=6); mari2 = sph(0.05, (0, 0, -500), MARI[1], seg=6)

def put_diya(x, y, z):
    inst(diya, (x, y, z + 0.025)); inst(flame, (x, y, z + 0.1))

for k in range(L):
    z = -k * H; b = s(k + 1)
    n = int((2 * b - 1.5) // 2.3)
    for i in range(n):                                          # stairs on the south riser
        x = -b + 1.2 + i * 2.3 + (k % 2) * 1.15
        if abs(x) < b - 1.0: inst(unit, (x, -b, z))
    for sg in (-1, 1):                                          # east / west risers
        m = int((b + FY - 1.5) // 2.3)
        for i in range(m):
            y = -b + 1.2 + i * 2.3 + (k % 2) * 1.15
            if y < FY - 1.0: inst(unit, (sg * b, y, z), (0, 0, -sg * math.pi / 2))
    # diyas along the terrace edges
    step = 0.9
    for i in range(int(2 * b / step)):
        put_diya(-b + step * (i + .5), -b - 0.25, z)
    for sg in (-1, 1):
        for i in range(int((b + FY) / step)):
            put_diya(sg * (b + 0.25), -b + step * (i + .5), z)
    # marigold garlands draped every few levels
    if k % 3 == 1:
        for i in range(int(2 * b / 0.12)):
            u = i * 0.12 / (2 * b); x = -b + 2 * b * u
            inst(mari if i % 2 else mari2, (x, -b - 0.05, z - 0.25 - 0.18 * math.sin(math.pi * (u * 8 % 1))))

# palace facade on the north: tiers of arched galleries with warm light inside
box((2 * S0 + 4, 3, 20), (0, FY + 1.5, BOT + 8), STONE)
for r in range(6):
    zr = BOT + 1.3 + r * 2.6; w = 5.5 + r * 1.6; n = 3 + r
    box((2 * w + 0.6, 0.6, 0.25), (0, FY - 0.3, zr + 2.15), STONE2)                     # balcony ledge
    for i in range(n):
        x = -w + (2 * w) * (i + .5) / n
        box((1.0, 0.2, 1.6), (x, FY - 0.02, zr + 0.8), WARM if (i + r) % 3 else DARK)
        sph(0.5, (x, FY - 0.05, zr + 1.6), WARM if (i + r) % 3 else DARK, scale=(1, 0.2, 0.7), seg=12)
        for sx in (-0.62, 0.62): box((0.22, 0.4, 2.0), (x + sx, FY - 0.2, zr + 1.0), STONE2)
        put_diya(x, FY - 0.45, zr + 2.28)
for i in range(7):                                              # chhatri kiosks along the top
    x = -12 + i * 4
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 0.7): cyl(0.1, 1.6, (x + sx, FY + 1 + sy, 5.8), STONE2, v=8)
    box((2, 2, 0.2), (x, FY + 1, 6.7), STONE2); smooth(sph(1.0, (x, FY + 1, 6.9), STONE2, scale=(1, 1, 0.75), seg=16)); cone(0.2, 0.6, (x, FY + 1, 7.8), GOLD)

# water at the bottom with floating diyas and petals, and a little mandap on a platform
box((2 * s(L), FY + s(L), 0.2), (0, (FY - s(L)) / 2, BOT - 0.25), WATER)
for i in range(120):
    x = random.uniform(-s(L) + .3, s(L) - .3); y = random.uniform(-s(L) + .3, FY - .5)
    if math.hypot(x, y - 1.5) < 2.0: continue
    if i % 3: put_diya(x, y, BOT - 0.2)
    else: inst(mari, (x, y, BOT - 0.15), s=0.7)
box((3.2, 3.2, 0.3), (0, 1.5, BOT - 0.05), STONE2, bevel=0.05)
for sx in (-1.3, 1.3):
    for sy in (-1.3, 1.3):
        cyl(0.08, 2.4, (sx, 1.5 + sy, BOT + 1.3), GOLD, v=8)
        for k in range(10): inst(mari if k % 2 else mari2, (sx, 1.5 + sy, BOT + 0.2 + k * 0.23), s=1.2)
canopy = box((3.0, 3.0, 0.1), (0, 1.5, BOT + 2.5), RED)
cone(2.1, 0.9, (0, 1.5, BOT + 3.0), RED, v=4).rotation_euler = (0, 0, math.pi / 4)
for i in range(4):                                              # sacred fire in the centre
    put_diya(math.cos(i * 1.57) * 0.5, 1.5 + math.sin(i * 1.57) * 0.5, BOT + 0.1)
sph(0.18, (0, 1.5, BOT + 0.3), FLAME, scale=(1, 1, 1.6), seg=8)

# sky
smooth(sph(4, (-25, 80, 45), MOON, seg=24))
for i in range(260):
    a = random.uniform(0, 2 * math.pi); e = random.uniform(0.2, 1.4)
    sph(random.uniform(0.15, 0.3), (120 * math.cos(a) * math.cos(e), 120 * math.sin(a) * math.cos(e), 120 * math.sin(e)), STAR, seg=4)

# real lights (the diyas only glow): warm pools down the pit, cool moonlight from above
for k in (1, 4, 7, 10, 12):
    z = -k * H + 0.8
    for x, y in ((0, -s(k) + 1.2), (s(k) - 1.2, 0), (-s(k) + 1.2, 0), (0, FY - 1.5)):
        light('POINT', (x, y, z), 60 + 8 * k, (1.0, 0.6, 0.28), 0.6)
light('POINT', (0, 1.5, BOT + 1.8), 180, (1.0, 0.55, 0.25), 0.4)
light('SUN', (0, 0, 40), 0.25, (0.6, 0.7, 1.0), 0.04).rotation_euler = (math.radians(35), 0, math.radians(160))
cd.dof.aperture_fstop = 3.2

def path(t):
    """Descend the south terraces: height follows the terrace slope (always ~1.4 above the steps), with an extra lift at the rim."""
    u = sm(t)
    y = lerp(-S0 - 0.5, -6.3, u)
    z = -(y + S0) / D * H + 1.8 + 4.5 * (1 - sm(t / 0.35))
    x = 2.2 * math.sin(math.pi * t)
    return Vector((x, y, z)), Vector((0.4 * x, lerp(1.5, 3.5, u), lerp(-9.5, z - 0.3, sm((t - 0.2) / 0.8))))


def animate(t, p, l):
    cd.dof.focus_distance = max(3.0, (l - p).length * 0.7)


run(path, animate, glare=0.8, threshold=0.8)
