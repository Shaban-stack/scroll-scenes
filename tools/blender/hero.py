"""Home page hero: a phone lies on the page and a whole wedding rises out of its screen: stage, striped canopy, flower ring,
bride and groom, a dressed-up elephant, diyas, paper lanterns and petals. Rendered on a transparent background with a shadow
catcher, so the page colour comes from CSS. One square format.
Blender -b -P hero.py -- <out> <f0> <f1>   env FRAMES, SAMPLES, NFRAMES, SIZE"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Matrix
from contextlib import contextmanager

S = int(os.environ.get('SIZE', 1080)); sc.render.resolution_x = sc.render.resolution_y = S
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.cycles.max_bounces = 7
try: sc.view_settings.look = 'None'; sc.view_settings.view_transform = 'Khronos PBR Neutral'
except Exception as e: print('Error view', e); sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = float(os.environ.get('EXPO', 0.0))
TAU = math.tau


def hx(h, k=1.0):   # sRGB hex -> linear
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in v)


PINK = mat('pink', hx('D9195F'), .55, sss=.08); ROSE = mat('rose', hx('F2709C'), .55, sss=.15); CREAM = mat('cream', hx('FFF3E0'), .6, sss=.1)
RED = mat('red', hx('C8102E'), .5, sss=.05); GOLD = mat('gold', hx('F2B134'), .24, 1.0); TEAL = mat('teal', hx('0F8A83'), .5, sss=.05); PLUM = mat('plum', hx('5A1040'), .5)
SKIN = mat('skin', hx('C98556'), .5, sss=.25); HAIR = mat('hair', hx('1E1014'), .38); INK = mat('ink', hx('2A1016'), .4); BLUSH = mat('blush', hx('D9604F'), .6)
ELE = bumpy(mat('ele', hx('8E93B8'), .7, sss=.1), 9, .06); LEAF = mat('leaf', hx('2E7D4F'), .5, sss=.1); LEAF2 = mat('leaf2', hx('62A85C'), .5, sss=.1); TERRA = mat('terra', hx('C65A2E'), .6)
MARI = mat('mari', hx('F26A0A'), .6, sss=.2); MARI2 = mat('mari2', hx('FFC21A'), .6, sss=.2); JAS = mat('jas', hx('FFFBF2'), .6, sss=.25)
SCREEN = mat('screen', hx('E0246B'), .16, emit=hx('E0246B'), estr=.22); FRAME = mat('frame', hx('3A0F2C'), .2, .55); GLASS = mat('bezel', hx('1B0714'), .12)
FLAME = mat('flame', (1, .6, .2), .5, emit=(1, .56, .16), estr=16); PRINT = mat('print', hx('FFE3B0'), .5, emit=hx('FFE3B0'), estr=.25)
LANT = [mat('ln%d' % i, hx(c), .7, sss=.3, emit=hx(c), estr=.9) for i, c in enumerate(('FF8A3D', 'FFF0D0', 'F25C8A'))]
glow(FLAME, SCREEN, PRINT, *LANT)

groups = []
@contextmanager
def grp(t0, dur, pivot, gain=1.0, shift=(0, 0, 0)):
    """Everything made inside grows out of `pivot` between frames t0 and t0 + dur."""
    before = set(sc.collection.objects); yield
    e = empty(pivot); inv = Matrix.Translation(-Vector(pivot)); new = [o for o in sc.collection.objects if o not in before and o is not e]
    for o in new:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = inv
    groups.append((t0, dur, e, new, gain)); e.location = Vector(pivot) + Vector(shift)


def surf(fn, nu, nv, mats, mi=None, wrap=True, thick=0.0, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Smooth surface from fn(u, v) -> (x, y, z). mi(u, v) picks a material index."""
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + (0 if wrap else 1))]; w = nu if wrap else nu + 1; fs = []; ms = []
    for j in range(nv):
        for i in range(nu):
            k = (i + 1) % w; fs.append((j * w + i, j * w + k, (j + 1) * w + k, (j + 1) * w + i)); ms.append(mi((i + .5) / nu, (j + .5) / nv) if mi else 0)
    me = bpy.data.meshes.new('s'); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new('s', me); sc.collection.objects.link(o)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    for p, k in zip(me.polygons, ms): p.use_smooth = True; p.material_index = k
    if thick: md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s); return o


def lathe(prof, m, seg=56, pleat=0, amp=0.0, mi=None, **kw):
    """Revolve a (radius, height) profile; pleat/amp add cloth folds that fade towards the top."""
    n = len(prof) - 1; sub = 5
    def P(v):
        x = min(v * n, n - 1e-6); i = int(x); f = x - i; p = [prof[max(0, min(n, i + d))] for d in (-1, 0, 1, 2)]
        return [0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * f + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * f * f + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * f ** 3) for k in (0, 1)]
    def fn(u, v):
        r, z = P(v); a = TAU * u; r = max(r, .001) * (1 + amp * (1 - v) * math.cos(pleat * a)); return (r * math.cos(a), r * math.sin(a), z)
    return surf(fn, seg if not pleat else pleat * 8, n * sub, m, mi, **kw)


def tube(pts, r, m, cyclic=False, taper=None):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS' if len(pts) > 2 else 'POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for i, (q, p) in enumerate(zip(sp.points, pts)): q.co = (*p, 1); q.radius = taper(i / max(1, len(pts) - 1)) if taper else 1
    if len(pts) > 2: sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True; sp.resolution_u = 6
    cu.materials.append(m); o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); return o


def rbox(w, d, h, r, loc, m, bev=.05):
    """Rounded rectangle slab lying flat; loc is the centre of its underside."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(11): a = math.radians(a0 + 9 * k); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    n = len(pts); me = bpy.data.meshes.new('rb'); me.from_pydata([(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts], [], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    o = bpy.data.objects.new('rb', me); sc.collection.objects.link(o); me.materials.append(m); o.location = loc
    if bev: md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 4; md.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o


def text(s, size, loc, m, font=None, rot=(0, 0, 0), ext=.012):
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ext
    if font: cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', font))
    cu.materials.append(m); o = bpy.data.objects.new('x', cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o


def pom_mesh(m, n=70, seed=1):
    """A marigold: a ball of small curled petals. Shared mesh, so thousands are cheap."""
    rr = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z))
        M = Matrix.Translation(d * .78) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(rr.uniform(-.5, .5), 4, 'X') @ Matrix.Diagonal((.27, .2, .3, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1, matrix=M)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.8)
    me = bpy.data.meshes.new('pom'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return me
POM = {k: pom_mesh(m, seed=i) for i, (k, m) in enumerate((('o', MARI), ('y', MARI2), ('w', JAS), ('p', PINK), ('r', ROSE)))}
def pom(k, loc, r):
    o = bpy.data.objects.new('pom', POM[k]); o.location = loc; o.scale = (r, r, r); o.rotation_euler = (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)); sc.collection.objects.link(o); return o
def garland(p0, p1, sag, r, cols='oow'):
    p0, p1 = Vector(p0), Vector(p1); n = max(3, int(((p1 - p0).length + sag * 1.4) / (r * 1.5)))
    for i in range(n + 1): u = i / n; p = p0.lerp(p1, u); p.z -= sag * 4 * u * (1 - u); pom(cols[i % len(cols)], p, r)


# ---------------------------------------------------------------- the phone
H = .62
rbox(8.6, 16.6, H, 1.25, (0, 0, 0), FRAME, .16); rbox(8.32, 16.32, .05, 1.12, (0, 0, H - .02), GLASS, .02)
rbox(7.9, 15.9, .05, .95, (0, 0, H + .015), SCREEN, .015); Z = H + .065
rbox(1.7, .36, .03, .18, (0, 7.45, Z), GLASS, .01)
for r, w in ((3.55, .035), (3.35, .015)): torus(r, w, (0, 1.9, Z), PRINT).scale.z = .3
for k in range(40):   # printed rangoli around the stage
    a = TAU * k / 40; o = sph(.13, (3.78 * math.cos(a), 1.9 + 3.78 * math.sin(a), Z), PRINT, (1.7, .75, .12), 12); o.rotation_euler.z = a; smooth(o)
with grp(12, 16, (0, -5.6, Z)):
    text('Anaya & Rohan', 1.12, (0, -5.0, Z + .02), CREAM, 'RozhaOne-Regular.ttf'); text('Sunday, 21 February', .46, (0, -5.95, Z + .02), PRINT, 'RozhaOne-Regular.ttf')
    rbox(3.1, .82, .1, .4, (0, -7.0, Z), CREAM, .04); text("We'll be there", .42, (0, -7.0, Z + .11), PINK, 'RozhaOne-Regular.ttf')

# ---------------------------------------------------------------- the stage and canopy
CY = 1.9; T1 = Z + .34; T2 = T1 + .3
with grp(6, 16, (0, CY, Z)):
    rbox(6.7, 5.7, .34, .7, (0, CY, Z), CREAM, .05); rbox(6.72, 5.72, .07, .7, (0, CY, Z + .13), GOLD, .02); rbox(6.0, 5.0, .3, .6, (0, CY, T1), ROSE, .05); rbox(6.02, 5.02, .06, .6, (0, CY, T1 + .11), GOLD, .02)
    rbox(1.9, 1.0, .17, .15, (0, CY - 3.1, Z), CREAM, .03)
with grp(18, 18, (0, CY - 3, Z)):
    rbox(1.55, 3.0, .03, .06, (0, -2.6, Z), RED, .01); rbox(1.75, 3.1, .02, .06, (0, -2.6, Z), GOLD, .005)
PX, PY, PH = 2.62, 2.05, 4.95; ZR = T2 + PH
for i, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
    x, y = sx * PX, CY + sy * PY
    with grp(16 + i * 3, 18, (x, y, T2)):
        lathe([(.3, 0), (.32, .08), (.2, .2), (.17, .4), (.15, 2), (.15, 3.8), (.19, 4.05), (.27, 4.2), (.27, PH)], CREAM, 32, loc=(x, y, T2))
        for zz in (.24, 3.98): torus(.21, .045, (x, y, T2 + zz), GOLD)
        for k in range(46): a = k * .62; pom('oowoop'[k % 6], (x + .2 * math.cos(a), y + .2 * math.sin(a), T2 + .45 + k * .074), .095)

def sq(a, n=4.5): return (abs(math.cos(a)) ** n + abs(math.sin(a)) ** n) ** (-1 / n)
RX, RY, RH, NS = 3.25, 2.7, 2.75, 28
def roof(u, v):
    a = TAU * u; q = 1 - v; k = lerp(1, sq(a), min(1, q * 1.4)); f = u * NS % 1
    z = RH * v ** 1.75 - .16 * math.sin(math.pi * f) * q * v * 3; return (RX * q * k * math.cos(a), RY * q * k * math.sin(a), z)
def val(u, v):
    a = TAU * u; f = u * NS % 1; k = sq(a) * (1 + .03 * math.sin(math.pi * f) * v); d = .22 + .42 * math.sqrt(max(0, 1 - (2 * f - 1) ** 2)); return (RX * k * math.cos(a), RY * k * math.sin(a), .03 - v * d)
with grp(32, 24, (0, CY, ZR)):
    surf(roof, NS * 8, 26, [PINK, CREAM], lambda u, v: int(u * NS) % 2, thick=.03, loc=(0, CY, ZR)); surf(val, NS * 10, 5, [CREAM, PINK], lambda u, v: int(u * NS) % 2, thick=.03, loc=(0, CY, ZR))
    tube([(RX * sq(TAU * k / 96) * 1.01 * math.cos(TAU * k / 96), CY + RY * sq(TAU * k / 96) * 1.01 * math.sin(TAU * k / 96), ZR + .03) for k in range(96)], .055, GOLD, True)
    for k in range(NS):
        a = TAU * k / NS; pom('oy'[k % 2], (RX * sq(a) * 1.02 * math.cos(a), CY + RY * sq(a) * 1.02 * math.sin(a), ZR - .26), .1)
    lathe([(.24, 0), (.2, .12), (.1, .2), (.24, .4), (.26, .55), (.12, .72), (.05, .85), (.012, 1.25)], GOLD, 32, loc=(0, CY, ZR + RH - .16))
    light('POINT', (0, CY - .3, ZR - .5), 130, (1, .74, .45), .8)
for i, sx in enumerate((-1, 1)):   # tied-back curtains
    with grp(44 + i * 3, 20, (sx * PX, CY - PY - .1, ZR)):
        def cur(u, v, sx=sx):
            a = TAU * u; pin = 1 - .74 * math.exp(-((v - .56) / .17) ** 2); w = .62 * pin * (1 - .1 * v); f = 1 + .13 * math.cos(11 * a); return (-sx * (.42 * (1 - abs(v - .56) * 1.3) * -1 + .3) + w * f * math.cos(a), .2 * pin * f * math.sin(a), -v * (PH - .1))
        surf(cur, 132, 44, PINK, loc=(sx * PX, CY - PY - .16, ZR + .02)); o = torus(.19, .05, (sx * PX - sx * (.3 - .42), CY - PY - .16, ZR - .56 * PH), GOLD); o.scale = (1, .6, 1.6)
with grp(56, 20, (0, CY - PY, ZR)):
    for x0, x1, sg in ((-2.4, 0, .42), (0, 2.4, .42)): garland((x0, CY - PY - .32, ZR - .32), (x1, CY - PY - .32, ZR - .32), sg, .12, 'oowooy')
    for x, n in ((0, 4), (-1.2, 2), (1.2, 2)):
        z0 = ZR - .4 if x == 0 else ZR - .8
        for k in range(n): pom('oyw'[k % 3], (x, CY - PY - .32, z0 - k * .15), .09)

rng = random.Random(5); RC = Vector((0, CY + 1.55, T2 + 2.75))   # the flower ring behind the couple
for s in range(6):
    with grp(46 + s * 3, 14, (RC.x + 1.8 * math.cos(TAU * s / 6 - 1.57), RC.y, RC.z + 1.8 * math.sin(TAU * s / 6 - 1.57))):
        for k in range(34):
            a = TAU * (s + k / 34) / 6 - 1.57; R = 1.95 + rng.uniform(-.2, .2); r = rng.uniform(.12, .27)
            pom(rng.choice('pprrwwoy'), (RC.x + R * math.cos(a), RC.y + rng.uniform(-.2, .12), RC.z + R * math.sin(a)), r)
            if k % 2 == 0: o = sph(.24, (RC.x + (R + rng.choice((-.3, .3))) * math.cos(a), RC.y + .05, RC.z + (R + .1) * math.sin(a)), rng.choice((LEAF, LEAF2)), (1, .4, .16), 12); o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)); smooth(o)


# ---------------------------------------------------------------- bride and groom (front is -y)
def face(x, y, z, r):
    F = y - r * .93
    for s in (-1, 1):
        tube([(x + s * .135 + k * .024, F - .012 + abs(k) * .006 + .02, z + .035 - .012 * (k / 2) ** 2 * 1.6 + .01) for k in (-2, -1, 0, 1, 2)], .0135, INK)
        o = sph(.055, (x + s * .2, F + .075, z - .075), BLUSH, (1, .3, .7), 14); smooth(o)
        tube([(x + s * .07, F + .005, z + .125), (x + s * .14, F + .015, z + .15), (x + s * .205, F + .05, z + .125)], .011, HAIR)
    tube([(x + k * .03, F - .002 + abs(k) * .006, z - .115 + .011 * k * k) for k in (-2, -1, 0, 1, 2)], .0135, RED); smooth(sph(.03, (x, F - .012, z - .025), SKIN, seg=12))
BY = CY - .75
with grp(62, 22, (-.62, BY, T2), 1.42, (-.26, -.72, 0)):
    X = -.62; L = (X, BY, T2)
    for s in (-1, 1): smooth(sph(.15, (X + s * .16, BY - .14, T2 + .07), PLUM, (.8, 1.35, .5), 16))
    lathe([(.38, .1), (.44, .14), (.41, .55), (.335, 1.02), (.36, 1.36), (.3, 1.56), (.15, 1.66), (.14, 1.74)], CREAM, loc=L)
    tube([(X, BY - .335 - .1 * max(0, (1 - z)), T2 + z) for z in (.2, .5, .8, 1.05, 1.3, 1.5)], .03, GOLD)
    for z in (1.1, 1.24, 1.38): smooth(sph(.032, (X, BY - .385, T2 + z), RED, seg=10))
    lathe([(.40, .12), (.455, .15), (.445, .26), (.43, .28)], GOLD, loc=L)
    tube([(X + .34, BY - .05, T2 + 1.5), (X + .2, BY - .31, T2 + 1.3), (X - .02, BY - .4, T2 + 1.05), (X - .26, BY - .36, T2 + .82), (X - .42, BY - .1, T2 + .74)], .085, PINK)
    smooth(sph(.355, (X, BY, T2 + 2.0), SKIN, (1, .95, 1.04), 32)); face(X, BY, T2 + 1.98, .34)
    for s in (-1, 1): smooth(sph(.07, (X + s * .345, BY + .02, T2 + 1.98), SKIN, (.5, .8, 1), 12))
    def turb(u, v): a = TAU * u; q = math.sin(math.pi * min(.995, .1 + v * .9)) ** .7; r = .425 * q * (1 + .045 * math.sin(9 * a + v * 9)); return (r * math.cos(a), r * math.sin(a), v * .44)
    surf(turb, 120, 22, [PINK, MARI2], lambda u, v: int(u * 9 + v * 9 / TAU + .25) % 3 == 0, loc=(X, BY, T2 + 2.13), rot=(.1, 0, 0))
    smooth(sph(.06, (X, BY - .41, T2 + 2.36), GOLD, (1, .6, 1.3), 14)); tube([(X, BY - .4, T2 + 2.42), (X + .02, BY - .39, T2 + 2.62), (X + .1, BY - .34, T2 + 2.8)], .045, JAS, taper=lambda u: .5 + math.sin(math.pi * u) * .9)
    tube([(X - .33, BY, T2 + 1.47), (X - .52, BY - .06, T2 + 1.15), (X - .44, BY - .3, T2 + .96), (X - .3, BY - .42, T2 + 1.02)], .1, CREAM); smooth(sph(.1, (X - .26, BY - .45, T2 + 1.04), SKIN, seg=16))
    tube([(X + .33, BY, T2 + 1.47), (X + .48, BY - .08, T2 + 1.18), (X + .56, BY - .26, T2 + 1.02)], .1, CREAM); smooth(sph(.1, (X + .6, BY - .32, T2 + .99), SKIN, seg=16))
    for k in range(17): u = k / 16; a = math.pi * u; pom('or'[k % 2], (X - .27 * math.cos(a), BY - .22 - .2 * math.sin(a), T2 + 1.6 - .62 * math.sin(a)), .062)
with grp(68, 22, (.68, BY, T2), 1.42, (.26, -.72, 0)):
    X = .68; L = (X, BY, T2)
    lathe([(.84, .02), (.83, .1), (.7, .4), (.48, .78), (.27, 1.06), (.245, 1.12)], [RED, GOLD], pleat=18, amp=.075, mi=lambda u, v: int(v < .1 or .2 < v < .25), loc=L)
    lathe([(.25, 1.1), (.275, 1.28), (.29, 1.42), (.24, 1.55), (.12, 1.62), (.12, 1.7)], TEAL, loc=L); torus(.262, .03, (X, BY, T2 + 1.11), GOLD)
    smooth(sph(.335, (X, BY, T2 + 1.93), SKIN, (1, .95, 1.04), 32)); face(X, BY, T2 + 1.91, .32); smooth(sph(.365, (X, BY + .06, T2 + 1.985), HAIR, (1, .95, 1.03), 32))
    smooth(sph(.024, (X, BY - .345, T2 + 2.03), RED, seg=10)); tube([(X, BY - .1, T2 + 2.36), (X, BY - .28, T2 + 2.27), (X, BY - .35, T2 + 2.14)], .014, GOLD); smooth(sph(.035, (X, BY - .355, T2 + 2.12), GOLD, seg=12))
    for s in (-1, 1): smooth(sph(.045, (X + s * .325, BY - .08, T2 + 1.82), GOLD, (1, 1, 1.5), 12))
    for r, z in ((.17, 1.6), (.22, 1.54)): o = torus(r, .024, (X, BY - .03, T2 + z), GOLD); o.rotation_euler.x = .3
    def veil(u, v): a = math.radians(-32 + 244 * u); R = lerp(.395, .66, sm(v)) * (1 + .035 * math.cos(20 * a) * v) if v > .22 else .395 * math.sin(math.pi / 2 * min(1, .12 + v / .22 * .88)); z = 2.0 + .385 * math.cos(math.pi / 2 * min(1, v / .22)) if v < .22 else lerp(2.0, .3, (v - .22) / .78); return (R * math.cos(a), R * math.sin(a) + .05, z)
    surf(veil, 100, 40, [ROSE, GOLD], lambda u, v: int(u < .025 or u > .975 or v > .965), wrap=False, thick=.018, loc=L)
    tube([(X - .27, BY, T2 + 1.42), (X - .4, BY - .1, T2 + 1.16), (X - .56, BY - .27, T2 + 1.0)], .08, TEAL); smooth(sph(.09, (X - .63, BY - .34, T2 + .97), SKIN, seg=16))
    tube([(X + .27, BY, T2 + 1.42), (X + .45, BY - .08, T2 + 1.14), (X + .38, BY - .34, T2 + 1.0), (X + .22, BY - .44, T2 + 1.05)], .08, TEAL); smooth(sph(.09, (X + .17, BY - .47, T2 + 1.07), SKIN, seg=16))
    for k in range(17): u = k / 16; a = math.pi * u; pom('wo'[k % 2], (X - .25 * math.cos(a), BY - .2 - .19 * math.sin(a), T2 + 1.56 - .6 * math.sin(a)), .058)

# ---------------------------------------------------------------- the elephant (faces -y, then turned)
EX, EY = 2.75, -3.05
with grp(76, 24, (EX, EY, Z)):
    eg = empty((EX, EY, Z)); eg.rotation_euler.z = math.radians(-34); eg.scale = (.98, .98, .98); b4 = set(sc.collection.objects)
    bm = bmesh.new()
    def blob(p, s, sub=3): bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1, matrix=Matrix.Translation(p) @ Matrix.Diagonal((*s, 1)))
    blob((0, .1, 1.42), (.84, 1.08, .8)); blob((0, -1.02, 1.9), (.63, .62, .66)); blob((0, -1.0, 2.25), (.45, .42, .4)); blob((0, -.65, 1.65), (.6, .6, .6))
    for sx in (-1, 1):
        for y in (-.5, .72):
            for k in range(7): blob((sx * .43, y, .16 + k * .16), (.3 + .03 * (k == 0), .31 + .03 * (k == 0), .2), 2)
    tp = [(0, -1.5, 1.78), (0, -1.78, 1.45), (0, -1.88, 1.05), (0, -1.95, .72), (0, -2.15, .52), (0, -2.42, .56), (0, -2.55, .76)]
    for i in range(len(tp) - 1):
        for k in range(5): u = (i + k / 5) / (len(tp) - 1); p = Vector(tp[i]).lerp(Vector(tp[i + 1]), k / 5); r = lerp(.33, .125, u ** .7); blob(p, (r, r, r), 2)
    me = bpy.data.meshes.new('ele'); bm.to_mesh(me); bm.free(); me.materials.append(ELE); eo = bpy.data.objects.new('ele', me); sc.collection.objects.link(eo)
    md = eo.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .045; md.use_smooth_shade = True; md = eo.modifiers.new('s', 'SMOOTH'); md.factor = .6; md.iterations = 14
    for s in (-1, 1):
        o = sph(.58, (s * .8, -.86, 1.92), ELE, (.95, .16, 1.08), 32); o.rotation_euler = (0, s * .2, s * .42); smooth(o); o = sph(.42, (s * .82, -.95, 1.9), ROSE, (.9, .1, 1.05), 32); o.rotation_euler = (0, s * .2, s * .42); smooth(o)
        smooth(sph(.062, (s * .36, -1.53, 1.98), INK, seg=16)); smooth(sph(.018, (s * .36 - .02, -1.588, 2.01), JAS, seg=8)); tube([(s * .3, -1.42, 1.6), (s * .4, -1.72, 1.42), (s * .4, -1.95, 1.5)], .075, JAS, taper=lambda u: 1 - .7 * u)
        for y in (-.5, .72): torus(.34, .05, (s * .43, y, .3), GOLD)
    def cloth(u, v): a = math.radians(-78 + 336 * 0 + 0) if False else math.pi * (u * 1.24 - .12); y = lerp(-.52, .78, v); q = math.sqrt(max(.05, 1 - ((y - .1) / 1.17) ** 2)); return (.95 * q * math.cos(a), y, 1.42 + .91 * q * math.sin(a))
    surf(cloth, 60, 24, [TEAL, GOLD, PINK], lambda u, v: 1 if (u < .05 or u > .95 or v < .07 or v > .93) else (2 if (.1 < u < .16 or .84 < u < .9 or .14 < v < .2 or .8 < v < .86) else 0), wrap=False, thick=.04)
    for s in (0, 1):
        for k in range(7): p = cloth(s, (k + .5) / 7); pom('oy'[k % 2], (p[0], p[1], p[2] - .06), .075)
    lathe([(.5, 0), (.52, .07), (.4, .16), (.3, .2)], RED, 40, loc=(0, .1, 2.27)); lathe([(.3, .18), (.34, .28), (.24, .36), (.05, .42)], GOLD, 40, loc=(0, .1, 2.27))
    def cap(u, v): a = math.pi * (.14 + .72 * u); w = .66 - .1 * v; return (.56 * math.cos(a) * (1 - .75 * v), -1.06 - .62 * math.sin(math.pi / 2 * (.12 + .84 * v)) * 1.03, 1.98 + .72 * math.sin(a) * math.cos(math.pi / 2 * v * .78) - v * .1)
    surf(cap, 30, 16, [PINK, GOLD], lambda u, v: int(u < .08 or u > .92 or v > .88), wrap=False, thick=.03); smooth(sph(.07, (0, -1.72, 2.02), GOLD, (1, .6, 1.3), 14))
    for k in range(19): u = k / 18; a = math.pi * u; pom('oyw'[k % 3], (-.6 * math.cos(a), -1.0 - .42 * math.sin(a), 1.72 - .62 * math.sin(a)), .085)
    tube([(0, 1.12, 1.6), (0, 1.3, 1.3), (.05, 1.32, .95)], .05, ELE); smooth(sph(.09, (.05, 1.32, .9), HAIR, (1, 1, 1.4), 12))
    for o in list(sc.collection.objects):
        if o not in b4: o.parent = eg

# ---------------------------------------------------------------- plants, bowl, diyas
def tree(x, y, h, t0, cols):
    with grp(t0, 20, (x, y, Z)):
        lathe([(.3, 0), (.36, .1), (.44, .5), (.48, .56), (.48, .66), (.4, .66)], TERRA, 36, loc=(x, y, Z)); torus(.47, .03, (x, y, Z + .3), GOLD); smooth(sph(.41, (x, y, Z + .62), LEAF, (1, 1, .3), 20))
        cyl(.06, h, (x, y, Z + .6 + h / 2), TERRA); c = Vector((x, y, Z + .75 + h)); r2 = random.Random(int(x * 10) + 3)
        for i in range(210):
            z = 1 - 2 * (i + .5) / 210; a = i * 2.39996; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z)); R = .62
            if r2.random() < .27: pom(r2.choice(cols), c + d * R, r2.uniform(.1, .16))
            else: o = inst(LEAFO[i % 2], c + d * R * r2.uniform(.86, 1.0)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('X', 'Z') @ Matrix.Rotation(r2.uniform(-.9, .9), 4, 'Y').to_quaternion()
        smooth(sph(.55, c, LEAF, seg=20))
LEAFO = [smooth(sph(.2, (0, 0, -40), m, (1, .5, .14), 10)) for m in (LEAF, LEAF2)]
tree(-3.15, -1.75, .95, 78, 'pprw'); tree(-3.2, -3.55, .5, 84, 'ooyw')
with grp(86, 18, (-1.75, -3.25, Z)):   # a brass bowl of floating flowers
    lathe([(.3, 0), (.34, .06), (.2, .12), (.5, .3), (.66, .5), (.7, .54), (.6, .5), (.02, .46)], GOLD, 48, loc=(-1.75, -3.25, Z))
    for k in range(13): a = k * 2.4; r = .15 * math.sqrt(k); pom('pwoyr'[k % 5], (-1.75 + r * math.cos(a), -3.25 + r * math.sin(a), Z + .55), .12)
flames = []
def diya(x, y, z, t0, s=1.0):
    with grp(t0, 12, (x, y, z)):
        lathe([(.1, 0), (.2, .05), (.27, .16), (.25, .17), (.17, .1), (.01, .09)], TERRA, 28, loc=(x, y, z), s=s); torus(.262 * s, .018, (x, y, z + .165 * s), GOLD)
        f = lathe([(.02, 0), (.062, .07), (.05, .16), (.02, .25), (.002, .33)], FLAME, 16, loc=(x, y, z + .13 * s), s=s); flames.append((f, random.uniform(0, 6)))
for k in range(4):
    for s in (-1, 1): diya(s * 1.08, -1.75 - k * .72, Z, 88 + k * 4 + (s > 0), .85)
for k, (x, y) in enumerate(((-2.75, -.72), (-1.6, -.86), (1.6, -.86), (2.75, -.72))): diya(x, y + .02, T1 - .34 + .34 if False else T1, 96 + k * 2, .72)
light('POINT', (0, -2.6, Z + 1.2), 26, (1, .6, .25), .7)

# ---------------------------------------------------------------- paper lanterns that float up, and petals
lanterns = []
for i, (x, y, z, r, c, t0) in enumerate(((-4.1, 1.2, 5.9, .55, 2, 84), (4.05, 1.0, 6.2, .5, 0, 90), (-3.5, 3.5, 8.2, .42, 1, 98), (3.3, 3.8, 8.7, .46, 2, 102), (-5.0, -.6, 3.9, .36, 0, 106), (4.9, -.4, 4.4, .34, 1, 110), (-1.9, 2.2, 9.9, .32, 0, 114), (2.0, 2.0, 10.3, .3, 1, 118))):
    e = empty((x, y, z)); parts = [surf(lambda u, v, r=r: (r * math.sin(math.pi * (.13 + .74 * v)) * (1 + .035 * math.cos(14 * TAU * u)) * math.cos(TAU * u), r * math.sin(math.pi * (.13 + .74 * v)) * (1 + .035 * math.cos(14 * TAU * u)) * math.sin(TAU * u), -r * 1.12 * math.cos(math.pi * (.13 + .74 * v))), 112, 20, LANT[c]), torus(r * .42, r * .06, (0, 0, r * 1.02), GOLD), torus(r * .42, r * .06, (0, 0, -r * 1.02), GOLD), tube([(0, 0, -r), (0, 0, -r * 1.7)], r * .02, GOLD)]
    parts += [pom('oyp'[k % 3], (0, 0, -r * (1.35 + .22 * k)), r * .14) for k in range(3)]
    for o in parts: o.parent = e
    lanterns.append((e, Vector((x, y, z)), t0, i * 1.7, parts))
petals = []; pr = random.Random(21)
PT = [smooth(sph(.17, (0, 0, -40), m, (1, .68, .13), 12)) for m in (PINK, ROSE, MARI, CREAM)]
for i in range(58):
    while True:
        x, y = pr.uniform(-6.6, 6.4), pr.uniform(-7.6, 5.0)
        if abs(x) > 4.7 or y < -8.7: break
    o = inst(PT[i % 4], (x, y, .03), s=pr.uniform(.7, 1.25)); petals.append((o, Vector((x, y, .035)), pr.uniform(92, 128), pr.uniform(5, 9), pr.uniform(0, TAU), pr.uniform(-.25, .25)))

fl = box((200, 200, .02), (0, 0, -.012), mat('floor', (1, 1, 1), .9)); fl.is_shadow_catcher = True
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (1, .93, .84, 1); bg.inputs['Strength'].default_value = .62
def area(loc, tgt, e, c, size): o = light('AREA', loc, e, c, size); o.data.size = size; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-13, -13, 17), (0, 0, 2.5), 3600, (1, .95, .87), 7); area((14, -6, 9), (0, 0, 3), 700, (1, .78, .8), 8); area((3, 15, 13), (0, 1, 4), 1500, (1, .84, .62), 6)


def back(u, s=1.55):   # easeOutBack
    u = max(0, min(1, u)) - 1; return 1 + (s + 1) * u ** 3 + s * u * u
def animate(f):
    for t0, dur, e, obs, gain in groups:
        u = (f - t0) / dur; k = max(.0005, back(u)) if u > 0 else .0005
        e.scale = (lerp(.35, 1, min(1, u * 1.6)) * k if u < 1 else 1, lerp(.35, 1, min(1, u * 1.6)) * k if u < 1 else 1, k) if u > 0 else (.0005,) * 3
        e.scale = tuple(c * gain for c in e.scale)
        for o in obs: o.hide_render = u <= 0
    for i, (fo, ph) in enumerate(flames): w = .07 * math.sin(f * .55 + ph) + .05 * math.sin(f * .93 + ph * 2); fo.scale.z = fo.scale.x * (1 + w * 1.5); fo.rotation_euler = (w * .8, w, 0)
    for e, p, t0, ph, parts in lanterns:
        u = max(0, min(1, (f - t0) / 62)); q = 1 - (1 - u) ** 3; settle = 1 if f < 150 else 1 - .6 * sm((f - 150) / 29)
        s0 = Vector((p.x * .35, CY + 1.2, ZR * .5)); e.location = s0.lerp(p, q) + Vector((math.sin(f * .045 + ph) * .1, 0, math.sin(f * .06 + ph) * .1 * settle)); e.scale = (max(.0005, q ** .6),) * 3; e.rotation_euler = (0, math.sin(f * .05 + ph) * .06, f * .006)
        for o in parts: o.hide_render = u <= 0
    for o, p, t0, h, ph, d in petals:
        u = max(0, min(1, (f - t0) / 48)); o.hide_render = f < t0; q = 1 - u; o.location = p + Vector((math.sin(u * 9 + ph) * .7 * q, math.cos(u * 7 + ph) * .5 * q, h * q)); o.rotation_euler = (q * 5 * math.sin(ph) + .12 * math.cos(ph), q * 6 + .12 * math.sin(ph), ph + q * 3)
    k = sm(f / 179); az = math.radians(lerp(33, 20, k)); el = math.radians(lerp(33, 20.5, k)); D = lerp(41, 36.2, k); tg = Vector((.0, -.9, 3.75))
    cam.location = tg + Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * D; cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()

cd.lens = 78; cd.dof.use_dof = False
os.makedirs(OUT, exist_ok=True)
for f in ([int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)):
    animate(f); sc.render.filepath = '%s/f_%03d.png' % (OUT, f); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
print('DONE')
