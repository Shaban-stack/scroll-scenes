"""Sugar Tiers: a towering five-tier wedding cake in a candle-lit ballroom, ivory fondant with pearl beading and gold leaf,
a cascade of sugar roses spiralling down the tiers, two gold rings on top. The camera starts above the rings and spirals down
around the cake to the table, with chandeliers and soft bokeh behind.
Blender -b -P cake.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

FONDANT = bumpy(mat('fondant', (0.95, 0.91, 0.85), 0.45, sss=0.15), 30, 0.04, (0.93, 0.88, 0.82), 3)
PEARL = mat('pearl', (0.95, 0.93, 0.9), 0.15, 0.6)
GOLD = mat('gold', (0.98, 0.74, 0.36), 0.22, 1.0)
GOLDLEAF = bumpy(mat('goldleaf', (0.95, 0.70, 0.32), 0.35, 1.0), 40, 0.4, (0.8, 0.55, 0.2), 4)
ROSES = [bumpy(mat('r%d' % i, c, 0.5, sss=0.35), 18, 0.5, None, 3) for i, c in enumerate([(0.95, 0.55, 0.60), (0.98, 0.78, 0.72), (0.96, 0.93, 0.88), (0.80, 0.30, 0.40)])]
LEAF = mat('leaf', (0.25, 0.40, 0.22), 0.5, sss=0.2)
LINEN = bumpy(mat('linen', (0.62, 0.56, 0.50), 0.85), 80, 0.1)
STAND = mat('stand', (0.9, 0.88, 0.85), 0.2, 0.9)
FLOOR = mat('floor', (0.06, 0.04, 0.04), 0.3)
WALL = mat('wall', (0.08, 0.035, 0.03), 0.9)
BOKEH = [mat('b%d' % i, (1, 1, 1), 0.5, emit=c, estr=14) for i, c in enumerate([(1.0, 0.72, 0.42), (1.0, 0.60, 0.35), (1.0, 0.85, 0.65)])]
CRYSTAL = mat('crystal', (1, .9, .8), 0.5, emit=(1.0, 0.80, 0.55), estr=20)
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.65, 0.25), estr=26)
glow(*BOKEH, CRYSTAL, FLAME)
world((0.03, 0.015, 0.012), (0.05, 0.025, 0.02), (0.08, 0.04, 0.03), 0.6, 0.47, 0.55, 0.8)

TABLE = 0.0
TIERS = [(3.0, 1.5), (2.45, 1.4), (1.95, 1.3), (1.45, 1.2), (1.0, 1.1)]   # radius, height
cyl(8.5, 2.2, (0, 0, TABLE - 1.1), LINEN, v=96)
cyl(3.5, 0.25, (0, 0, TABLE + 0.125), STAND, v=64); cyl(3.3, 0.06, (0, 0, TABLE + 0.28), GOLD, v=64)
pearl = sph(0.055, (0, 0, -300), PEARL, seg=8); smooth(pearl)
z = TABLE + 0.25; tops = []
for k, (r, h) in enumerate(TIERS):
    t = smooth(cyl(r, h, (0, 0, z + h / 2), FONDANT, v=96))
    bv = t.modifiers.new('b', 'BEVEL'); bv.width = 0.06; bv.segments = 4
    n = int(2 * math.pi * r / 0.11)
    for i in range(n):                                                     # pearl rows at the base and top of each tier
        a = 2 * math.pi * i / n
        inst(pearl, (r * math.cos(a), r * math.sin(a), z + 0.06))
        if k % 2 == 0: inst(pearl, ((r + 0.01) * math.cos(a), (r + 0.01) * math.sin(a), z + h - 0.1), s=0.7)
    if k % 2 == 1:                                                         # gold-leaf band
        cyl(r + 0.015, h * 0.35, (0, 0, z + h * 0.55), GOLDLEAF, v=96)
    else:                                                                  # piped swags
        for i in range(12):
            a0 = 2 * math.pi * i / 12
            for j in range(9):
                u = j / 8; a = a0 + u * 2 * math.pi / 12
                inst(pearl, ((r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a), z + h * 0.72 - 0.35 * math.sin(math.pi * u)), s=0.55)
    z += h; tops.append((r, z))

# sugar roses cascading in a spiral from the top tier down to the base
roses = []
def rose(p, s, m):
    """A sugar rose facing outward from the cake axis: a tight bud and two rings of cupped petals."""
    out = Vector((p[0], p[1], 0)).normalized() if (p[0] or p[1]) else Vector((0, 0, 1))
    e = empty(p); e.rotation_euler = out.to_track_quat('Z', 'Y').to_euler()
    parent(smooth(sph(s * 0.42, (0, 0, s * 0.15), m, scale=(1, 1, 1.3), seg=12)), e)
    for ring_i, (n, rr, sz, tilt) in enumerate(((5, 0.38, 0.5, 0.5), (7, 0.72, 0.62, 1.0))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring_i) / n
            pt = smooth(sph(s * sz, (s * rr * math.cos(a), s * rr * math.sin(a), 0), m, scale=(1, 0.35, 0.75), seg=10))
            pt.rotation_euler = (tilt, 0, a + math.pi / 2); parent(pt, e)
    return e


for i in range(70):
    u = i / 69
    a = u * 2.6 * math.pi + random.uniform(-.15, .15)
    zz = lerp(tops[-1][1] - 0.2, TABLE + 0.5, u)
    rr = next((r for r, zt in tops if zt >= zz), tops[0][0])                # radius of the tier at that height
    rad = rr + 0.12
    s = random.uniform(0.17, 0.28) * (1.25 if i % 5 == 0 else 1)
    m = ROSES[i % 4]
    rose((rad * math.cos(a), rad * math.sin(a), zz), s, m)
    for k in range(2):
        b = a + random.uniform(-.5, .5)
        lf = sph(0.16, ((rad + 0.06) * math.cos(b), (rad + 0.06) * math.sin(b), zz + random.uniform(-.2, .2)), LEAF, scale=(1, 0.4, 0.12), seg=8); lf.rotation_euler = (random.uniform(0, 1), 0.6, b)
# topper: two interlocked gold rings on a little rose bed
zt = tops[-1][1]
for k in range(6): rose((0.45 * math.cos(k * 1.05), 0.45 * math.sin(k * 1.05), zt + 0.12), 0.2, ROSES[k % 3])
torus(0.42, 0.05, (-0.22, 0, zt + 0.75), GOLD, rot=(math.pi / 2, 0, 0.3)); torus(0.42, 0.05, (0.22, 0, zt + 0.75), GOLD, rot=(math.pi / 2, 0, -0.3 + math.pi / 2))
smooth(ico(0.08, (-0.22, 0, zt + 1.18), CRYSTAL, sub=1))

# ballroom: candles on the table, chandeliers, bokeh fairy lights, warm walls
for i in range(14):
    a = 2 * math.pi * i / 14; r = random.uniform(4.6, 6.2)
    hgt = random.uniform(0.3, 0.8); cyl(0.08, hgt, (r * math.cos(a), r * math.sin(a), hgt / 2), FONDANT, v=10); sph(0.04, (r * math.cos(a), r * math.sin(a), hgt + 0.06), FLAME, scale=(1, 1, 1.8), seg=6)
box((80, 80, 0.2), (0, 0, -2.2), FLOOR)
for i in range(4):
    a = i * math.pi / 2 + .4
    box((60, 0.5, 30), (32 * math.cos(a), 32 * math.sin(a), 12), WALL, rot=(0, 0, a + math.pi / 2))
for cx, cy in ((-12, 14), (13, 12), (-14, -12), (12, -15), (0, 22), (22, 0), (-22, 2)):
    for ring, rr, zz in ((0, 1.6, 9.0), (1, 1.1, 8.4), (2, 0.6, 7.8)):
        for k in range(14 - ring * 4):
            a = 2 * math.pi * k / (14 - ring * 4); sph(0.09, (cx + rr * math.cos(a), cy + rr * math.sin(a), zz), CRYSTAL, seg=6)
    light('POINT', (cx, cy, 8.2), 450, (1.0, 0.72, 0.45), 1.0)
for i in range(400):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(16, 30)
    sph(random.uniform(0.05, 0.12), (r * math.cos(a), r * math.sin(a), random.uniform(1.5, 12)), BOKEH[i % 3], seg=6)
key = light('AREA', (4, -5, 9), 650, (1.0, 0.85, 0.7), 4); key.rotation_euler = (math.radians(40), 0, math.radians(38))
rim = light('AREA', (-4, 6, 6), 500, (1.0, 0.6, 0.35), 3); rim.rotation_euler = (math.radians(-55), 0, math.radians(215))
cd.dof.aperture_fstop = 2.0


def path(t):
    u = sm(t)
    a = math.radians(-70) + u * 1.2 * 2 * math.pi
    zc = lerp(zt + 4.5, TABLE + 1.8, u)
    R = lerp(3.0, 9.6 if PORTRAIT else 8.6, sm(t * 1.1))
    zl = lerp(zt + 0.6, TABLE + (2.4 if PORTRAIT else 3.6), sm((t - 0.05) / 0.95))
    return Vector((R * math.cos(a), R * math.sin(a), zc)), Vector((0, 0, zl))


def animate(t, p, l):
    cd.dof.focus_distance = max(2.0, (Vector((l.x, l.y, l.z)) - p).length - 2.2)


run(path, animate, glare=0.65, threshold=0.9)
