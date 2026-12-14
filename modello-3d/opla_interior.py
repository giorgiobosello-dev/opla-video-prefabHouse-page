"""Interior fit-out of Oplà 37 m² (2 bedrooms, bathroom, kitchen-living) — illustrative."""
import bpy, math
import opla_scene as S
from opla_scene import box, empty, mat_simple, mat_image, L, H, HW, RT

Z0 = 0.25            # finished floor
ZC = H - 0.06        # partitions run up to the central ceiling (they meet the sloped wing ceilings)
YB = -3.13           # bedroom outer wall inner face
YL = 3.13            # living outer wall inner face
YP0, YP1 = -0.685, -0.605   # corridor partition
XB0, XB1 = 2.58, 2.66       # partition between bedrooms
BX0, BY1 = 3.54, 0.86       # bathroom block (walls)

def mats():
    m = S.Mats()
    m.wall = mat_simple('int_wall', (0.86, 0.85, 0.82), 0.8)
    m.fabric = mat_image('fabric', S.TEX + 'fabric.png', scale=6, rough=0.95, bump=0.25, tint=(0.82, 0.78, 0.71))
    m.fabric2 = mat_image('fabric2', S.TEX + 'fabric.png', scale=6, rough=0.95, bump=0.25, tint=(0.55, 0.47, 0.38))
    m.linen = mat_image('linen', S.TEX + 'fabric.png', scale=8, rough=0.95, bump=0.2, tint=(0.93, 0.92, 0.89))
    m.throw = mat_image('throw', S.TEX + 'fabric.png', scale=7, rough=0.95, bump=0.3, tint=(0.62, 0.42, 0.30))
    m.oak = mat_image('oak', S.TEX + 'spc_natural.png', scale=1.2, rough=0.45, bump=0.03)
    m.oakdark = mat_image('oakdark', S.TEX + 'spc_dark.png', scale=1.2, rough=0.45, bump=0.03)
    m.lacq = mat_simple('lacquer', (0.86, 0.85, 0.82), 0.35, coat=0.2)
    m.sage = mat_simple('sage', (0.42, 0.47, 0.40), 0.5)
    m.top = mat_image('marble', S.TEX + 'marble.png', scale=0.8, rough=0.2, bump=0.0, coat=0.3)
    m.steel = mat_simple('steel', (0.7, 0.7, 0.7), 0.25, metal=1.0)
    m.black = mat_simple('blackm', (0.02, 0.02, 0.02), 0.4, metal=0.5)
    m.rug = mat_image('rug', S.TEX + 'fabric.png', scale=3, rough=1.0, bump=0.4, tint=(0.70, 0.66, 0.58))
    m.ceramic = mat_simple('ceramic', (0.92, 0.92, 0.91), 0.12, coat=0.5)
    m.glass = S.mat_glass('int_glass', (0.92, 0.95, 0.95))
    m.door = mat_simple('door_white', (0.84, 0.83, 0.80), 0.45)
    m.pot = mat_simple('terracotta', (0.55, 0.33, 0.22), 0.8)
    m.led = S.mat_emission('led', (1.0, 0.9, 0.75), 6)
    m.bathwall = mat_image('bathwall', S.TEX + 'marble.png', scale=0.6, rough=0.25, bump=0.0, coat=0.2)
    m.lamp = S.mat_emission('lampshade', (1.0, 0.86, 0.66), 2.5)
    return m

def bbox(name, x0, x1, y0, y1, z0, z1, mat, parent, bev=0.0):
    return box(name, x0, x1, y0, y1, z0, z1, [mat], parent, bevel=bev)

def partitions(it, m):
    w = m.wall
    # corridor partition with 2 door openings (0.8 m)
    bbox('pc1', 0.08, 1.65, YP0, YP1, Z0, ZC, w, it)
    bbox('pc2', 2.45, 2.75, YP0, YP1, Z0, ZC, w, it)
    bbox('pc3', 3.55, L - 0.08, YP0, YP1, Z0, ZC, w, it)
    for x0 in (1.65, 2.75):   # headers
        bbox('ph', x0, x0 + 0.8, YP0, YP1, Z0 + 2.05, ZC, w, it)
        door_leaf(it, m, x0, (YP0 + YP1) / 2, open_deg=70 if x0 > 2 else 0, axis='x')
    bbox('pb', XB0, XB1, YB, YP0, Z0, ZC, w, it)
    # bathroom
    bbox('bw1', BX0, BX0 + 0.08, YP1, BY1, Z0, ZC, w, it)
    bbox('bw2', BX0, L - 0.08, BY1 - 0.08, BY1, Z0, ZC, w, it)

def door_leaf(it, m, x0, y, open_deg=0, axis='x'):
    piv = empty('door', loc=(x0 + 0.02, y, Z0), parent=it, rot=(0, 0, math.radians(-open_deg)))
    bbox('leaf', 0, 0.76, -0.02, 0.02, 0, 2.03, m.door, piv)
    bbox('handle', 0.64, 0.74, 0.02, 0.05, 1.0, 1.02, m.black, piv)
    bbox('handle2', 0.64, 0.74, -0.05, -0.02, 1.0, 1.02, m.black, piv)

def kitchen(it, m):
    # straight run along back end wall of the living wing (x=L-0.08), under the window
    xb = L - 0.08
    y0, y1 = 1.0, YL
    bbox('k_base', xb - 0.58, xb, y0, y1, Z0 + 0.1, Z0 + 0.86, m.lacq, it, 0.004)
    bbox('k_plinth', xb - 0.55, xb, y0, y1, Z0, Z0 + 0.1, m.black, it)
    bbox('k_top', xb - 0.62, xb, y0 - 0.02, y1, Z0 + 0.86, Z0 + 0.9, m.top, it, 0.003)
    # door lines
    n = 4
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        bbox('k_gap', xb - 0.585, xb - 0.575, y - 0.002, y + 0.002, Z0 + 0.12, Z0 + 0.84, m.black, it)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        bbox('k_hdl', xb - 0.6, xb - 0.585, y - 0.08, y + 0.08, Z0 + 0.78, Z0 + 0.795, m.black, it)
    # sink + tap
    bbox('k_sink', xb - 0.5, xb - 0.12, 2.1, 2.62, Z0 + 0.88, Z0 + 0.905, m.steel, it)
    bbox('k_tap', xb - 0.1, xb - 0.06, 2.34, 2.38, Z0 + 0.9, Z0 + 1.2, m.black, it)
    bbox('k_tap2', xb - 0.3, xb - 0.06, 2.34, 2.38, Z0 + 1.17, Z0 + 1.2, m.black, it)
    # wall units beside the window
    bbox('k_wall1', xb - 0.34, xb, 1.02, 1.6, Z0 + 1.45, Z0 + 2.05, m.lacq, it, 0.004)
    bbox('k_wall2', xb - 0.34, xb, 2.66, YL, Z0 + 1.45, Z0 + 2.05, m.lacq, it, 0.004)
    # backsplash
    bbox('k_splash', xb - 0.012, xb, y0, y1, Z0 + 0.9, Z0 + 1.42, m.top, it)

def bathroom(it, m):
    xb = L - 0.08
    # marble-effect wall panels
    bbox('bt_w1', xb - 0.01, xb, YP1, BY1 - 0.08, Z0, ZC, m.bathwall, it)
    bbox('bt_w2', BX0 + 0.08, xb, YP1, YP1 + 0.01, Z0, ZC, m.bathwall, it)
    # shower tray + glass
    bbox('sh_tray', xb - 0.9, xb, YP1 + 0.01, YP1 + 0.9, Z0, Z0 + 0.05, m.ceramic, it, 0.01)
    bbox('sh_glass', xb - 0.91, xb - 0.9, YP1 + 0.01, YP1 + 0.9, Z0 + 0.05, Z0 + 2.0, m.glass, it)
    bbox('sh_glass2', xb - 0.9, xb, YP1 + 0.9, YP1 + 0.91, Z0 + 0.05, Z0 + 2.0, m.glass, it)
    bbox('sh_bar', xb - 0.05, xb - 0.03, YP1 + 0.4, YP1 + 0.42, Z0 + 0.9, Z0 + 2.1, m.black, it)
    bbox('sh_head', xb - 0.35, xb - 0.05, YP1 + 0.28, YP1 + 0.55, Z0 + 2.08, Z0 + 2.1, m.black, it)
    # vanity 60 cm + LED mirror on wall y=BY1-0.08 (facing -y)
    yv = BY1 - 0.08
    bbox('van', 3.85, 4.45, yv - 0.46, yv, Z0 + 0.45, Z0 + 0.85, m.oak, it, 0.005)
    bbox('basin', 3.86, 4.44, yv - 0.47, yv, Z0 + 0.85, Z0 + 0.9, m.ceramic, it, 0.01)
    bbox('mirror', 3.88, 4.42, yv - 0.02, yv, Z0 + 1.15, Z0 + 1.85, m.glass, it)
    bbox('mirror_led', 3.86, 4.44, yv - 0.012, yv - 0.002, Z0 + 1.13, Z0 + 1.87, m.led, it)
    # WC
    bbox('wc', 4.75, 5.12, yv - 0.55, yv, Z0 + 0.0, Z0 + 0.42, m.ceramic, it, 0.06)
    bbox('wc_tank', 4.72, 5.15, yv - 0.18, yv, Z0 + 0.42, Z0 + 0.82, m.ceramic, it, 0.03)

def sofa(it, m, x0, y0, w=2.0, d=0.88, facing='+y'):
    p = empty('sofa', loc=(x0, y0, Z0), parent=it)
    bbox('s_base', 0, w, 0, d, 0.06, 0.40, m.fabric, p, 0.04)
    bbox('s_back', 0, w, 0, 0.2, 0.40, 0.82, m.fabric, p, 0.05)
    bbox('s_arm1', 0, 0.16, 0, d, 0.40, 0.62, m.fabric, p, 0.05)
    bbox('s_arm2', w - 0.16, w, 0, d, 0.40, 0.62, m.fabric, p, 0.05)
    for i in range(2):
        bbox('s_cush', 0.18 + i * (w - 0.36) / 2 + 0.01, 0.18 + (i + 1) * (w - 0.36) / 2 - 0.01, 0.2, d - 0.02, 0.40, 0.52, m.fabric, p, 0.05)
        bbox('s_bcush', 0.2 + i * (w - 0.4) / 2 + 0.02, 0.2 + (i + 1) * (w - 0.4) / 2 - 0.02, 0.18, 0.34, 0.50, 0.80, m.fabric, p, 0.06)
    bbox('s_pillow', 0.25, 0.65, 0.3, 0.42, 0.52, 0.86, m.throw, p, 0.06)
    for (x, y) in [(0.06, 0.06), (w - 0.1, 0.06), (0.06, d - 0.1), (w - 0.1, d - 0.1)]:
        bbox('s_leg', x, x + 0.04, y, y + 0.04, 0, 0.06, m.black, p)
    return p

def round_table(it, m, cx, cy, r=0.45, h=0.75):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.035, location=(cx, cy, Z0 + h - 0.0175), vertices=64)
    t = bpy.context.active_object; t.data.materials.append(m.oak); t.parent = it
    b = t.modifiers.new('b', 'BEVEL'); b.width = 0.008; b.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=h - 0.05, location=(cx, cy, Z0 + (h - 0.05) / 2), vertices=24)
    c = bpy.context.active_object; c.data.materials.append(m.black); c.parent = it
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.02, location=(cx, cy, Z0 + 0.01), vertices=48)
    c = bpy.context.active_object; c.data.materials.append(m.black); c.parent = it

def chair(it, m, cx, cy, rot=0):
    p = empty('chair', loc=(cx, cy, Z0), parent=it, rot=(0, 0, rot))
    bbox('c_seat', -0.21, 0.21, -0.2, 0.2, 0.43, 0.47, m.oak, p, 0.01)
    bbox('c_back', -0.2, 0.2, 0.16, 0.2, 0.47, 0.82, m.oak, p, 0.01)
    for (x, y) in [(-0.19, -0.18), (0.17, -0.18), (-0.19, 0.16), (0.17, 0.16)]:
        bbox('c_leg', x, x + 0.025, y, y + 0.025, 0, 0.43, m.black, p)

def bed(it, m, x0, y0, w, l=2.0, head='-y'):
    """bed with headboard on the low-y side, spanning x0..x0+w, y0..y0+l"""
    p = empty('bed', loc=(x0, y0, Z0), parent=it)
    bbox('b_frame', 0, w, 0.06, l, 0.08, 0.32, m.oak, p, 0.01)
    bbox('b_matt', 0.03, w - 0.03, 0.1, l - 0.03, 0.32, 0.52, m.linen, p, 0.06)
    bbox('b_duvet', 0.0, w, 0.65, l + 0.02, 0.44, 0.58, m.linen, p, 0.07)
    bbox('b_throw', -0.02, w + 0.02, l - 0.55, l + 0.03, 0.55, 0.6, m.throw, p, 0.02)
    bbox('b_head', -0.02, w + 0.02, 0.0, 0.07, 0.08, 0.92, m.fabric2, p, 0.03)
    n = 2 if w > 1.3 else 1
    for i in range(n):
        a = 0.08 + i * (w - 0.16) / n
        bbox('b_pil', a + 0.03, a + (w - 0.16) / n - 0.03, 0.12, 0.5, 0.52, 0.7, m.linen, p, 0.07)
    for (x, y) in [(0.04, 0.1), (w - 0.08, 0.1), (0.04, l - 0.06), (w - 0.08, l - 0.06)]:
        bbox('b_leg', x, x + 0.04, y, y + 0.04, 0, 0.08, m.black, p)
    return p

def nightstand(it, m, x, y, lamp=True):
    bbox('ns', x, x + 0.42, y, y + 0.38, Z0, Z0 + 0.48, m.oak, it, 0.008)
    if lamp:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.18, location=(x + 0.21, y + 0.19, Z0 + 0.48 + 0.3), vertices=32)
        l = bpy.context.active_object; l.data.materials.append(m.lamp); l.parent = it
        bbox('ns_lampst', x + 0.2, x + 0.22, y + 0.18, y + 0.2, Z0 + 0.48, Z0 + 0.71, m.black, it)

def wardrobe(it, m, x0, x1, y0, y1):
    bbox('wd', x0, x1, y0, y1, Z0, Z0 + 2.05, m.lacq, it, 0.005)

def plant(it, m, x, y, h=1.0, r=0.32, seed=1):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.34, location=(x, y, Z0 + 0.17), vertices=32)
    p = bpy.context.active_object; p.data.materials.append(m.pot); p.parent = it
    sh = S.shrub(f'plant{seed}', (x, y, Z0 + 0.34 + h * 0.45), r, (0.10, 0.18, 0.07), seed=seed, count=1500)
    sh.scale = (0.8, 0.8, h * 1.4)
    sh.parent = it

def rug(it, m, x0, x1, y0, y1):
    bbox('rug', x0, x1, y0, y1, Z0, Z0 + 0.012, m.rug, it, 0.004)

def build(root, furnished=True, extra_lights=True):
    m = mats()
    it = empty('fitout', parent=root)
    partitions(it, m)
    kitchen(it, m)
    bathroom(it, m)
    if furnished:
        # living
        sofa(it, m, 0.55, 1.35, w=2.0, d=0.88)
        rug(it, m, 0.35, 2.75, 1.25, 3.0)
        bbox('coffee', 1.15, 1.95, 2.45, 2.85, Z0, Z0 + 0.36, m.oak, it, 0.01)
        round_table(it, m, 3.75, 2.15)
        for a in (0, 1, 2, 3):
            ang = a * math.pi / 2 + math.pi / 4
            chair(it, m, 3.75 + math.cos(ang) * 0.58, 2.15 + math.sin(ang) * 0.58, rot=ang + math.pi / 2)
        plant(it, m, 2.85, 2.88, h=1.1, seed=11)
        # master bedroom (back): headboard against back end wall, as in catalogue plan
        pb = empty('mbed', loc=(L - 0.08, -2.7, 0), parent=it, rot=(0, 0, math.radians(90)))
        bed(pb, m, 0, 0, 1.6)
        nightstand(it, m, L - 0.50, -1.08)
        nightstand(it, m, L - 0.50, -3.12)
        wardrobe(it, m, XB1, XB1 + 0.6, YB, -1.85)
        rug(it, m, 3.4, 4.0, -2.9, -0.95)
        # second bedroom (front): headboard against front end wall
        ps = empty('sbed', loc=(0.08, -1.2, 0), parent=it, rot=(0, 0, math.radians(-90)))
        bed(ps, m, 0, 0, 1.4)
        nightstand(it, m, 0.1, -1.18)
        bbox('desk', XB0 - 0.5, XB0, -2.9, -1.9, Z0 + 0.72, Z0 + 0.75, m.oak, it, 0.004)
        bbox('desk_l', XB0 - 0.5, XB0, -2.9, -2.86, Z0, Z0 + 0.72, m.oak, it)
        bbox('desk_l2', XB0 - 0.5, XB0, -1.94, -1.9, Z0, Z0 + 0.72, m.oak, it)
    if extra_lights:
        for (x, y, e) in [(1.4, 2.1, 25), (3.8, 2.1, 25), (4.4, -2.0, 18), (1.3, -2.0, 18), (4.7, 0.1, 12), (2.0, 0.2, 15)]:
            ld = bpy.data.lights.new('il', 'AREA'); ld.size = 0.6; ld.energy = e; ld.color = (1.0, 0.86, 0.7)
            lo = bpy.data.objects.new('il', ld); lo.location = (x, y, 2.12 if abs(y) > 1.1 else 2.36); lo.rotation_euler = (0, 0, 0)
            lo.rotation_euler = (math.pi, 0, 0); S.link(lo); lo.parent = it
    return it
