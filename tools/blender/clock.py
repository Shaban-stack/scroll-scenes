"""Clockwork Forever: a giant gold pocket watch. The camera faces the ivory dial (hands at ten past ten), dives through the open
skeleton centre and travels down through layer after layer of turning brass gears, ruby jewels and springs, slowly rolling, until it
reaches two interlocked gold rings glowing at the heart of the movement.
Blender -b -P clock.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Quaternion

BRASS = bumpy(mat('brass', (0.80, 0.58, 0.28), 0.3, 1.0), 60, 0.08, (0.72, 0.50, 0.22), 3)
BRASS2 = bumpy(mat('brass2', (0.92, 0.72, 0.40), 0.25, 1.0), 60, 0.06, None, 3)
STEEL = mat('steel', (0.55, 0.58, 0.65), 0.25, 1.0)
BLUE = mat('blue', (0.05, 0.10, 0.45), 0.2, 1.0)
GOLD = mat('gold', (1.0, 0.76, 0.38), 0.18, 1.0)
DIAL = bumpy(mat('dial', (0.93, 0.89, 0.80), 0.35), 50, 0.05, (0.88, 0.84, 0.74), 3)
INK = mat('ink', (0.05, 0.04, 0.04), 0.4)
RUBY = mat('ruby', (0.8, 0.02, 0.08), 0.05, emit=(0.9, 0.05, 0.12), estr=1.5, trans=0.3)
VELVET = bumpy(mat('velvet', (0.10, 0.02, 0.04), 0.95), 40, 0.2)
WARM = mat('warm', (1, .8, .5), 0.5, emit=(1.0, 0.70, 0.40), estr=10)
BOKEH = mat('bokeh', (1, 1, 1), 0.5, emit=(1.0, 0.75, 0.45), estr=10)
glow(WARM, BOKEH, RUBY)
world((0.02, 0.012, 0.012), (0.03, 0.018, 0.016), (0.05, 0.03, 0.025), 0.5, 0.47, 0.55, 0.8)


def ring(r_in, r_out, depth, loc, m, n=96):
    """A flat washer facing -y (the camera), depth along +y."""
    me = bpy.data.meshes.new('ring'); bm = bmesh.new(); vs = []
    for y in (0, depth):
        vs.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for r in (r_in, r_out) for i in range(n)])
    for L in vs:
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((L[i], L[j], L[n + j], L[n + i]))
    for k in (0, n):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((vs[0][k + i], vs[1][k + i], vs[1][k + j], vs[0][k + j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('ring', me); o.location = loc; sc.collection.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = False
    return o


def gear(r, teeth, depth, m, spokes=True):
    """Gear in the XZ plane (axis along y): toothed rim, hub and spokes, as one object at the origin."""
    tooth = 0.12 + r * 0.06; pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4); rr = r + (tooth if i % 4 in (1, 2) else 0)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    rim_o = extrude_outline(pts, depth, m, 'g')
    if spokes:   # open the gear: cut the middle with a smaller dark disc illusion -> real spokes instead
        bpy.ops.object.select_all(action='DESELECT')
        hole = cyl(r * 0.78, depth * 3, (0, depth / 2, 0), None, rot=(math.pi / 2, 0, 0), v=48)
        md = rim_o.modifiers.new('cut', 'BOOLEAN'); md.object = hole; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = rim_o; bpy.ops.object.modifier_apply(modifier='cut'); bpy.data.objects.remove(hole)
        parts = [rim_o, cyl(r * 0.18, depth * 1.4, (0, depth / 2, 0), m, rot=(math.pi / 2, 0, 0), v=24)]
        ns = 5 if r > 1 else 4
        for k in range(ns):
            a = 2 * math.pi * k / ns
            parts.append(box((r * 0.8, depth * 0.9, r * 0.09), (r * 0.42 * math.cos(a), depth / 2, r * 0.42 * math.sin(a)), m, rot=(0, -a, 0)))
        bpy.ops.object.select_all(action='DESELECT')
        for p in parts: p.select_set(True)
        bpy.context.view_layer.objects.active = rim_o; bpy.ops.object.join(); rim_o = bpy.context.active_object
    return rim_o


# the watch: case, crown, dial with an open centre, ticks, hands
R = 6.0
ring(R, R + 0.55, 1.2, (0, -0.6, 0), GOLD, n=128)
torus(R + 0.3, 0.32, (0, -0.65, 0), GOLD, rot=(math.pi / 2, 0, 0))
cyl(0.45, 0.9, (0, 0, R + 1.0), GOLD, v=24); torus(0.7, 0.15, (0, 0, R + 1.75), GOLD, rot=(math.pi / 2, 0, 0))
torus(0.5, 0.06, (0, 0, R + 0.62), GOLD)
ring(1.7, R, 0.12, (0, 0, 0), DIAL, n=128)
ring(1.55, 1.75, 0.16, (0, -0.02, 0), GOLD)
for i in range(60):
    a = 2 * math.pi * i / 60; big = i % 5 == 0
    L = 0.55 if big else 0.22; rr = R - 0.45 - L / 2
    box((0.12 if big else 0.04, 0.03, L), (rr * math.cos(a), -0.02, rr * math.sin(a)), GOLD if big else INK, rot=(0, -a + math.pi / 2, 0))
for a_deg, L, w in ((150, 3.2, 0.14), (30, 4.6, 0.09)):      # hour and minute hands at 10:10, blued steel
    a = math.radians(a_deg); box((w, 0.04, L), (L / 2 * math.cos(a), -0.12, L / 2 * math.sin(a)), BLUE, rot=(0, -a + math.pi / 2, 0))
cyl(0.18, 0.2, (0, -0.12, 0), BLUE, rot=(math.pi / 2, 0, 0))

# movement: layers of gears around the axis, leaving a clear path along the lower-right of centre
LAYERS = [(2.2, [(2.6, 2.2, 0.6), (2.9, 1.6, 2.4), (3.4, 2.4, 4.2)]),
          (4.0, [(2.8, 1.8, 1.4), (3.2, 2.6, 3.4), (2.4, 1.3, 5.4)]),
          (5.8, [(3.0, 2.4, 0.2), (2.7, 1.7, 2.0), (3.6, 2.8, 3.7), (2.3, 1.2, 5.2)]),
          (7.6, [(2.9, 2.0, 1.0), (3.4, 2.6, 2.9), (2.5, 1.5, 4.9)]),
          (9.4, [(3.1, 2.5, 0.5), (2.6, 1.4, 2.3), (3.2, 2.2, 4.0), (2.6, 1.5, 5.6)]),
          (11.2, [(2.8, 1.9, 1.5), (3.5, 2.7, 3.5), (2.4, 1.3, 5.6)])]
OFF = Vector((0.55, 0, -0.55))            # the camera's clear lane, lower right of the axis
gears = []
for li, (y, gs) in enumerate(LAYERS):
    for gi, (d, r, ang) in enumerate(gs):
        r = min(r, d - 0.9)
        g = gear(r, int(10 + r * 9), 0.22, BRASS if (li + gi) % 2 else BRASS2)
        c = Vector((d * math.cos(ang), y, d * math.sin(ang))) + OFF * 0.5
        g.location = c; spin = (1 if (li + gi) % 2 else -1) * (2.2 / r)
        gears.append((g, spin, random.uniform(0, 6.3)))
        cyl(0.1, 2.0, (c.x, y + 0.9, c.z), STEEL, rot=(math.pi / 2, 0, 0), v=12)                  # arbor
        cyl(0.16, 0.08, (c.x, y - 0.06, c.z), RUBY, rot=(math.pi / 2, 0, 0), v=16)                 # jewel
    # bridges: curved brass plates spanning part of the ring, screws
    a0 = li * 1.3
    for k in range(3):
        a = a0 + k * 2.1
        box((0.5, 0.15, 3.2), (4.6 * math.cos(a), y + 0.5, 4.6 * math.sin(a)), BRASS2, rot=(0, -a, 0), bevel=0.08)
        cyl(0.12, 0.2, (5.6 * math.cos(a), y + 0.4, 5.6 * math.sin(a)), BLUE, rot=(math.pi / 2, 0, 0), v=12)
    ring(R - 0.4, R + 0.3, 0.3, (0, y + 0.6, 0), BRASS)                                         # the case wall continues inward
    light('POINT', (OFF.x - 2.0, y + 0.9, OFF.z + 1.5), 60, (1.0, 0.72, 0.45), 0.6)
    light('POINT', (OFF.x + 2.4, y + 0.9, OFF.z - 1.2), 40, (1.0, 0.8, 0.6), 0.6)
# hairspring + balance wheel near the end
bal = empty((OFF.x, 13.2, OFF.z + 2.6))
parent(ring(1.25, 1.45, 0.14, (0, 0, 0), GOLD), bal)
for k in range(3): parent(box((2.5, 0.1, 0.08), (0, 0.07, 0), GOLD, rot=(0, k * math.pi / 3, 0)), bal)
for k in range(140):
    u = k / 139; a = u * 6 * 2 * math.pi; r = 0.15 + u * 0.9
    sph(0.025, (OFF.x + r * math.cos(a), 13.0, OFF.z + 2.6 + r * math.sin(a)), STEEL, seg=4)
# the heart of it: two gold rings, warm glow behind
HY = 15.5
for _r in (torus(0.75, 0.11, (OFF.x - 0.38, HY, OFF.z), GOLD, rot=(0.35, 0, 0.25)), torus(0.75, 0.11, (OFF.x + 0.38, HY, OFF.z), GOLD, rot=(math.pi / 2 - 0.7, 0.2, -0.25))):
    _r.modifiers.new('s', 'SUBSURF').levels = 2; smooth(_r)
smooth(ico(0.14, (OFF.x - 0.38, HY, OFF.z + 0.86), WARM, sub=2))
ring(0, R, 0.2, (0, HY + 2.0, 0), BRASS2)
for k in range(24):
    a = 2 * math.pi * k / 24; ico(0.05, (0.9 * R * math.cos(a), HY + 1.9, 0.9 * R * math.sin(a)), WARM)
light('POINT', (OFF.x, HY - 0.4, OFF.z + 1.2), 120, (1.0, 0.7, 0.4), 0.3)
light('POINT', (OFF.x, HY + 1.2, OFF.z), 200, (1.0, 0.6, 0.3), 1.5)
# outside: velvet, chain, bokeh
box((80, 1, 80), (0, 18.5, 0), VELVET)
for k in range(40):
    u = k / 39; x = lerp(0, 14, u); z = R + 2.0 + 3.0 * math.sin(math.pi * u * 0.9) - u * 10
    torus(0.32, 0.08, (x, 1.0, z), GOLD, rot=(math.pi / 2 if k % 2 else 0, 0, 0.3))
for i in range(160):
    a = random.uniform(0, 2 * math.pi); r = random.uniform(11, 30)
    sph(random.uniform(0.08, 0.2), (r * math.cos(a), random.uniform(10, 18), r * math.sin(a)), BOKEH, seg=6)
key = light('AREA', (-5, -10, 7), 1100, (1.0, 0.9, 0.8), 5); key.rotation_euler = (math.radians(65), 0, math.radians(-30))
cd.dof.aperture_fstop = 2.4


def path(t):
    u = sm(t)
    y = lerp(-13 if PORTRAIT else -11, HY - 3.6, u)
    lane = OFF * sm(t / 0.35)
    p = Vector((lane.x, y, lane.z))
    return p, p + Vector((0, 6, 0)) + (Vector((-0.2, 0, 0.1)) if t > 0.85 else Vector((0, 0, 0)))


def animate(t, p, l):
    roll = math.radians(25) * math.sin(math.pi * sm((t - 0.25) / 0.75)) + math.radians(40) * sm((t - 0.3) / 0.7)
    q = cam.rotation_euler.to_quaternion() @ Quaternion((0, 0, 1), roll); cam.rotation_euler = q.to_euler()
    for g, sp, ph in gears: g.rotation_euler = (0, ph + sp * t * 2.0, 0)
    bal.rotation_euler = (0, 0.9 * math.sin(t * 60), 0)
    cd.dof.focus_distance = 3.0 if t < 0.85 else lerp(3.0, 2.6, (t - 0.85) / 0.15)


run(path, animate, glare=0.6, threshold=0.9)
