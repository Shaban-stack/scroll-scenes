"""Noor Arches: a moonlit Mughal arcade of cusped marble arches, glowing jaali screens and hanging lanterns, rose petals on the
floor. The camera glides through arch after arch (each one framing the next) and out into a courtyard with a reflecting pool,
fountains and a domed pavilion under a crescent moon.
Blender -b -P arches.py -- <out> <f0> <f1>   env FMT, FRAMES, SAMPLES, NFRAMES, EXPO"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MARBLE = bumpy(mat('marble', (0.88, 0.85, 0.80), 0.25), 6, 0.05, (0.80, 0.78, 0.76), 6)
MARBLE2 = bumpy(mat('marble2', (0.70, 0.68, 0.66), 0.2), 6, 0.04, (0.6, 0.6, 0.6), 6)
EMERALD = mat('emerald', (0.02, 0.22, 0.15), 0.3)
GOLD = mat('gold', (0.95, 0.70, 0.30), 0.25, 1.0)
CARPET = bumpy(mat('carpet', (0.38, 0.03, 0.06), 0.9), 60, 0.2, (0.5, 0.06, 0.08), 3)
ROSE = [mat('r1', (0.75, 0.03, 0.08), 0.5, sss=0.3), mat('r2', (0.95, 0.40, 0.50), 0.5, sss=0.3)]
WATER = bumpy(mat('water', (0.01, 0.04, 0.05), 0.02), 3, 0.08, None, 5)
LANT = mat('lant', (1, .8, .5), 0.5, emit=(1.0, 0.62, 0.28), estr=14)
FLAME = mat('flame', (1, .8, .4), 0.5, emit=(1.0, 0.65, 0.25), estr=26)
JET = mat('jet', (0.8, 0.9, 1.0), 0.1, emit=(0.6, 0.75, 1.0), estr=2.5)
STAR = mat('star', (1, 1, 1), 0.5, emit=(0.9, 0.92, 1.0), estr=10)
MOON = mat('moon', (1, 1, 1), 0.5, emit=(1.0, 0.96, 0.86), estr=8)
SKY = mat('sky', (0, 0, 0), 1.0, emit=(0.011, 0.027, 0.044), estr=1.0)


def jaali_mat():
    """Lit lattice screen: warm light through a Voronoi-cell pattern."""
    m = mat('jaali', (0.85, 0.82, 0.76), 0.5); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 4
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.06; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.08; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(v.outputs['Distance'], cr.inputs['Fac'])
    b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.28, 1)
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3.2
    nt.links.new(cr.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs['Value'], b.inputs['Emission Strength'])
    return m


JAALI = jaali_mat()
glow(LANT, FLAME, JET, STAR, MOON, JAALI, SKY)
YARD = bumpy(mat('yard', (0.55, 0.53, 0.50), 0.55), 5, 0.05, (0.45, 0.44, 0.42), 5)
world((0.005, 0.015, 0.035), (0.02, 0.05, 0.08), (0.06, 0.08, 0.12), 0.55, 0.47, 0.55, 0.8)


def arch_curve(w, hs, ha, n=44, lobes=7, c=0.22):
    """Inner outline of a cusped pointed arch, from the right springing point over the apex to the left one."""
    rise = ha - hs; e = (rise * rise - w * w / 4) / w; R = w / 2 + e; phi = math.atan2(rise, e)
    pts = []
    for i in range(n + 1):
        s = i / n
        if s <= 0.5: a = phi * (s / 0.5); x, z = -e + R * math.cos(a), hs + R * math.sin(a)
        else: a = phi * ((1 - s) / 0.5); x, z = e - R * math.cos(a), hs + R * math.sin(a)
        d = c * (1 - abs(math.sin(lobes * math.pi * s))) ** 3 if 0.04 < s < 0.96 else 0
        dx, dz = -x, (hs + rise * 0.3) - z; L = math.hypot(dx, dz) or 1
        pts.append((x + d * dx / L, z + d * dz / L))
    return pts


def arch_wall(W, Hh, w, hs, ha, th, m, name='arch'):
    """A wall W wide, Hh high, with a cusped arch opening; flat in XZ, thickness th along +y."""
    inner = arch_curve(w, hs, ha)
    pts = [(-W / 2, 0), (-w / 2, 0)] + [(-w / 2, hs * 0.5)] + list(reversed(inner)) + [(w / 2, hs * 0.5), (w / 2, 0), (W / 2, 0), (W / 2, Hh), (-W / 2, Hh)]
    # reversed(inner) runs left -> right over the apex, so the outline goes: bottom-left, up the left jamb, over the arch, down the right jamb, out and round the top
    return extrude_outline(pts, th, m, name)


BAYS, GAP = 8, 4.2
W_OPEN, HS, HA = 3.8, 3.4, 6.4
src = arch_wall(9, 9, W_OPEN, HS, HA, 0.7, MARBLE)
trim_pts = arch_curve(W_OPEN + 0.3, HS, HA + 0.25)
trim = extrude_outline([(-W_OPEN / 2 - 0.15, 0)] + list(reversed(trim_pts)) + [(W_OPEN / 2 + 0.15, 0), (W_OPEN / 2 + 0.05, 0)] + arch_curve(W_OPEN + 0.1, HS, HA + 0.08) + [(-W_OPEN / 2 - 0.05, 0)], 0.74, EMERALD, 'trim')
for o in (src, trim): o.location = (0, 0, -300)
for i in range(BAYS):
    y = i * GAP
    inst(src, (0, y, 0)); inst(trim, (0, y - 0.02, 0))
    for sx in (-1, 1):                                                         # half-columns with gold capitals
        cyl(0.22, HS, (sx * (W_OPEN / 2 + 0.3), y - 0.12, HS / 2), MARBLE2, v=12); cyl(0.3, 0.15, (sx * (W_OPEN / 2 + 0.3), y - 0.12, HS), GOLD, v=12)
    if i < BAYS - 1:
        ym = y + GAP / 2 + 0.35
        for sx in (-1, 1):                                                     # side walls: jaali screens
            box((0.15, GAP - 0.7, 5.5), (sx * 3.4, ym, 2.75), JAALI, bevel=0.01)
            box((0.3, GAP - 0.7, 0.25), (sx * 3.35, ym, 5.6), MARBLE2)
        box((7, GAP, 0.2), (0, ym, 9), MARBLE2)                                # ceiling
        # hanging lantern
        cyl(0.01, 2.5, (0, ym, 7.75), GOLD, v=4)
        lan = sph(0.3, (0, ym, 6.2), LANT, scale=(1, 1, 1.35), seg=12); smooth(lan)
        cone(0.32, 0.35, (0, ym, 6.75), GOLD, v=12); cone(0.2, 0.3, (0, ym, 5.7), GOLD, v=12, rot=(math.pi, 0, 0))
        light('POINT', (0, ym, 5.9), 38, (1.0, 0.62, 0.3), 0.3)
        for sx in (-1, 1):                                                     # candles along the walls
            for k in range(3):
                yy = ym - 1 + k
                cyl(0.06, 0.25 + 0.1 * k, (sx * 2.9, yy, 0.13 + 0.05 * k), MARBLE, v=8); sph(0.035, (sx * 2.9, yy, 0.32 + 0.1 * k), FLAME, scale=(1, 1, 1.8), seg=6)

L_TOT = (BAYS - 1) * GAP
box((7, L_TOT + 4, 0.2), (0, L_TOT / 2, -0.1), MARBLE2)
box((60, 30, 0.2), (0, -15, -0.15), MARBLE2)
box((1.6, L_TOT + 2, 0.02), (0, L_TOT / 2, 0.01), CARPET)
petal = sph(0.045, (0, 0, -300), ROSE[0], scale=(1, 0.7, 0.18), seg=6); petal2 = sph(0.045, (0, 0, -300), ROSE[1], scale=(1, 0.7, 0.18), seg=6)
for i in range(700):
    y = random.uniform(-3, L_TOT + 14); x = random.gauss(0, 0.9)
    inst(petal if i % 3 else petal2, (x, y, 0.03), (0, 0, random.uniform(0, 6.3)), random.uniform(0.7, 1.3))

# courtyard beyond the arcade: reflecting pool, fountains, domed pavilion, cypress trees
CY = L_TOT + 2
box((60, 60, 0.2), (0, CY + 26, -0.1), YARD)
box((3.2, 24, 0.1), (0, CY + 14, 0.0), WATER)
for sx in (-1.75, 1.75): box((0.3, 24, 0.18), (sx, CY + 14, 0.05), MARBLE)
for k in range(10):
    yy = CY + 7 + k * 2.0
    if k < 9: cyl(0.025, 1.2, (0, yy, 0.6), JET, v=6); sph(0.08, (0, yy, 1.2), JET, seg=6)
    for sx in (-2.3, 2.3): cyl(0.05, 0.2, (sx, yy, 0.1), MARBLE, v=8); sph(0.035, (sx, yy, 0.26), FLAME, scale=(1, 1, 1.8), seg=6)
PY = CY + 30
box((12, 9, 1.0), (0, PY, 0.5), MARBLE)
pav = arch_wall(12, 7, 3.6, 3.0, 5.4, 0.6, MARBLE, 'pav'); pav.location = (0, PY - 4.5, 1.0)
box((1.0, 0.3, 4.0), (0, PY - 4.3, 3.0), LANT)
box((12, 9, 5.5), (0, PY + 0.4, 3.75), MARBLE2)
d = smooth(sph(3.4, (0, PY, 7.3), MARBLE, scale=(1, 1, 1.25), seg=32)); cone(0.25, 2.0, (0, PY, 12.0), GOLD, v=12)
for sx in (-5.4, 5.4):
    cyl(0.4, 9, (sx, PY - 4.2, 5.5), MARBLE, v=12); smooth(sph(0.8, (sx, PY - 4.2, 10.4), MARBLE, scale=(1, 1, 1.2), seg=16)); cone(0.08, 0.8, (sx, PY - 4.2, 11.6), GOLD, v=8)
light('AREA', (0, PY - 8, 0.4), 400, (1.0, 0.7, 0.45), 6).rotation_euler = (math.radians(-80), 0, 0)
CYP = mat('cyp', (0.01, 0.05, 0.03), 0.8)
for k in range(9):
    for sx in (-6.5, 6.5): smooth(sph(0.9, (sx, CY + 4 + k * 2.8, 2.6), CYP, scale=(1, 1, 3.0), seg=10))
for sx in (-1, 1): box((0.8, 60, 3.2), (sx * 14, CY + 26, 1.6), MARBLE2)

# sky: crescent moon, stars
smooth(sph(5, (14, PY + 60, 38), MOON, seg=32)); smooth(sph(4.9, (16.4, PY + 57, 39.2), SKY, seg=32))
for i in range(260):
    a = random.uniform(0.2, math.pi - 0.2); e = random.uniform(0.12, 1.3)
    sph(random.uniform(0.2, 0.4), (150 * math.cos(a) * math.cos(e), 150 * math.sin(a) * math.cos(e), 150 * math.sin(e)), STAR, seg=4)
light('SUN', (0, 0, 40), 0.5, (0.55, 0.68, 1.0), 0.03).rotation_euler = (math.radians(50), 0, math.radians(200))
cd.dof.aperture_fstop = 2.8


def path(t):
    u = sm(t) * 0.85 + t * 0.15
    y = lerp(-5.5, CY + 3.0, u)
    x = 0.35 * math.sin(t * 9)
    z = 1.65 + 0.6 * sm((t - 0.75) / 0.25)
    return Vector((x, y, z)), Vector((x * 0.3, y + 10, lerp(2.4, 3.4, t)))


def animate(t, p, l):
    cd.dof.focus_distance = 5.5 if t < 0.8 else lerp(5.5, 18, (t - 0.8) / 0.2)


run(path, animate, glare=0.8, threshold=0.85)
