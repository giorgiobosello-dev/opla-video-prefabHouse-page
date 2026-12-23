"""Oplà 37 m² — parametric Blender model of the double-wing expandable module.
Geometry follows the catalogue plan (5900 x 6420 mm open, central module 2250 mm,
wings 2085 mm) and the documented opening sequence: roof up, floor down, outer wall
raised, end walls closed. External height is illustrative (2.48 m, to be confirmed).
"""
import bpy, math, random, os
from mathutils import Vector, Euler

TEX = os.environ.get('OPLA_TEX', '/home/claude/work/tex/')
L = 5.90      # module length (x)
WC = 2.25     # central module width
HW = WC / 2
WW = 2.085    # wing width
H = 2.48      # external height (illustrative)
RT = 0.15     # roof slab thickness
FT = 0.15     # wing floor slab thickness
FHZ = 0.10    # floor hinge height
WT = 0.08     # outer wall thickness
ET = 0.08     # end wall thickness
SLOPE = math.radians(5.0)   # falde laterali inclinate verso l esterno, parallele (resa visibile, richiesta Bosello)
RDROP = 0.05                # wing roof hinge sits slightly below the central module top
WH_IN = H - RDROP - RT - (FHZ + FT)
WH_OUT = WH_IN - WW * math.tan(SLOPE)
WH = WH_OUT
EW = WW - WT               # end wall length

# ------------------------------------------------------------------ utils
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj

def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    e = bpy.data.objects.new(name, None)
    e.location = loc; e.rotation_euler = rot; e.scale = scale
    link(e)
    if parent: e.parent = parent
    return e

def box(name, x0, x1, y0, y1, z0, z1, mats, parent=None, face_mat=None, bevel=0.0):
    """mats: list of materials; face_mat: dict dir->index with dirs '+x','-x','+y','-y','+z','-z'."""
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    dirs = ['-z', '+z', '-y', '+x', '+y', '-x']
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for m in mats: me.materials.append(m)
    if face_mat:
        for i, p in enumerate(me.polygons):
            p.material_index = face_mat.get(dirs[i], 0)
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    if parent: o.parent = parent
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o

# ------------------------------------------------------------------ materials
def nodes_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links

def mat_simple(name, color, rough=0.5, metal=0.0, spec=0.5, coat=0.0):
    m, n, l = nodes_mat(name)
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    p.inputs['Coat Weight'].default_value = coat
    return m

def mat_image(name, img, scale=1.0, rough=0.55, bump=0.15, tint=None, metal=0.0, coat=0.0, proj='BOX', coat_rough=0.2):
    m, n, l = nodes_mat(name)
    p = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    it = n.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(img, check_existing=True)
    it.projection = proj; it.projection_blend = 0.05
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], it.inputs['Vector'])
    col = it.outputs['Color']
    if tint:
        mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0
        l.new(col, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1)
        col = mix.outputs[2]
    l.new(col, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = coat_rough
    if bump > 0:
        bw = n.new('ShaderNodeRGBToBW'); bn = n.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.004
        l.new(it.outputs['Color'], bw.inputs[0]); l.new(bw.outputs[0], bn.inputs['Height'])
        l.new(bn.outputs['Normal'], p.inputs['Normal'])
    return m

def mat_glass(name='glass', tint=(0.80, 0.86, 0.86)):
    m, n, l = nodes_mat(name)
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*tint, 1)
    p.inputs['Roughness'].default_value = 0.01
    p.inputs['Transmission Weight'].default_value = 1.0
    p.inputs['IOR'].default_value = 1.45
    p.inputs['Thin Wall'].default_value = True if 'Thin Wall' in p.inputs else None
    return m

def mat_emission(name, color, strength):
    m, n, l = nodes_mat(name)
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Emission Color'].default_value = (*color, 1)
    p.inputs['Emission Strength'].default_value = strength
    return m

class Mats:
    pass

def make_materials(clad='clad_hero', frame=(0.018, 0.018, 0.02), clad_tint=None):
    M = Mats()
    M.frame = mat_simple('frame_black', frame, rough=0.42, metal=0.55, spec=0.5)
    M.alu = mat_simple('alu_black', (0.015, 0.015, 0.016), rough=0.3, metal=0.7)
    M.clad = mat_image('cladding', TEX + clad + '.png', scale=1 / 2.4, rough=0.62, bump=0.35, tint=clad_tint)
    M.roof = mat_simple('roof', (0.08, 0.085, 0.09), rough=0.7, metal=0.2)
    M.white = mat_simple('interior_white', (0.82, 0.81, 0.78), rough=0.75)
    M.ceiling = mat_simple('ceiling', (0.86, 0.85, 0.83), rough=0.8)
    M.floor = mat_image('spc_floor', TEX + 'spc_natural.png', scale=1 / 1.8, rough=0.38, bump=0.05)
    M.under = mat_simple('under', (0.04, 0.04, 0.04), rough=0.8)
    M.glass = mat_glass()
    M.lattice = mat_simple('lattice', (0.75, 0.75, 0.74), rough=0.5, metal=0.4)
    return M

# ------------------------------------------------------------------ wall with openings
def wall_openings(name, parent, U, V, T, openings, M, axis='xz', inner_sign=-1, sill_frame=0.055):
    """Builds a cladded wall in the pivot frame.
    axis 'xz': wall spans x 0..U, z 0..V, thickness y 0..T (outer face +y when inner_sign=-1)
    axis 'yz_neg': spans y -U..0, z 0..V, thickness along x [xa, xb] given via T tuple.
    openings: list of (u0, v0, w, h, kind) kind in {'win','door','glass'}"""
    # breakpoints along u
    us = sorted(set([0.0, U] + [o[0] for o in openings] + [o[0] + o[2] for o in openings]))
    pieces = []
    for i in range(len(us) - 1):
        a, b = us[i], us[i + 1]
        if b - a < 1e-6: continue
        mid = (a + b) / 2
        covering = [o for o in openings if o[0] <= mid <= o[0] + o[2]]
        vs = [0.0]
        for o in sorted(covering, key=lambda o: o[1]):
            vs += [o[1], o[1] + o[3]]
        vs.append(V)
        for j in range(0, len(vs), 2):
            c, d = vs[j], vs[j + 1]
            if d - c > 1e-6: pieces.append((a, b, c, d))
    objs = []
    for k, (a, b, c, d) in enumerate(pieces):
        objs.append(_wall_box(f'{name}_p{k}', parent, a, b, c, d, T, M, axis, [M.clad, M.white],
                              {'out': 0, 'in': 1, 'side': 0}))
    for k, (u0, v0, w, h, kind) in enumerate(openings):
        _window(f'{name}_o{k}', parent, u0, v0, w, h, T, M, axis, kind)
    return objs

def _map(axis, u0, u1, v0, v1, t0, t1):
    """returns x0,x1,y0,y1,z0,z1 for given local wall coords"""
    if axis == 'xz':   # u->x, v->z, t->y
        return u0, u1, t0, t1, v0, v1
    if axis == 'yz_neg_a':  # end wall at x=0 side: u-> -y, t-> x in [-ET,0]
        return t0 - ET, t1 - ET, -u1, -u0, v0, v1
    if axis == 'yz_neg_b':  # end wall at x=L side: t-> x in [0,ET]
        return t0, t1, -u1, -u0, v0, v1
    if axis == 'yz_c':  # center module end walls: u -> y in [-HW..HW], t-> x
        return t0, t1, u0 - HW, u1 - HW, v0, v1

def _dirs(axis, outer):
    # which face directions are outside / inside for the given axis
    if axis == 'xz': return ('+y', '-y') if outer > 0 else ('-y', '+y')
    if axis == 'yz_neg_a': return ('-x', '+x')
    if axis == 'yz_neg_b': return ('+x', '-x')
    if axis == 'yz_c_front': return ('-x', '+x')
    if axis == 'yz_c_back': return ('+x', '-x')

AXIS_OUT = {}

def _wall_box(name, parent, a, b, c, d, T, M, axis, mats, fm):
    x0, x1, y0, y1, z0, z1 = _map(axis.replace('_front', '').replace('_back', ''), a, b, c, d, 0, T)
    out, inn = _dirs(axis, AXIS_OUT.get(axis, 1))
    face = {k: fm['side'] for k in ['+x', '-x', '+y', '-y', '+z', '-z']}
    face[out] = fm['out']; face[inn] = fm['in']
    return box(name, x0, x1, y0, y1, z0, z1, mats, parent, face)

def _window(name, parent, u0, v0, w, h, T, M, axis, kind):
    ax = axis.replace('_front', '').replace('_back', '')
    fw = 0.055   # frame profile
    # frame ring
    for (a, b, c, d) in [(u0, u0 + fw, v0, v0 + h), (u0 + w - fw, u0 + w, v0, v0 + h),
                         (u0, u0 + w, v0, v0 + fw), (u0, u0 + w, v0 + h - fw, v0 + h)]:
        box(name + '_f', *_map(ax, a, b, c, d, T * 0.15, T * 0.85), [M.alu], parent)
    mullions = []
    if kind == 'win':
        mullions = [u0 + w / 2]
    elif kind == 'glass':
        n = max(1, round(w / 0.9))
        mullions = [u0 + w * i / n for i in range(1, n)]
    elif kind == 'door':
        mullions = [u0 + w / 2]
    elif kind == 'grid':
        mullions = [u0 + w / 2]
        tv = v0 + h * 0.45
        box(name + '_t', *_map(ax, u0, u0 + w, tv - 0.03, tv + 0.03, T * 0.2, T * 0.8), [M.alu], parent)
    for m in mullions:
        box(name + '_m', *_map(ax, m - 0.03, m + 0.03, v0, v0 + h, T * 0.2, T * 0.8), [M.alu], parent)
    if kind == 'door':
        # handle bars
        for m in [u0 + w / 2 - 0.09, u0 + w / 2 + 0.07]:
            box(name + '_h', *_map(ax, m, m + 0.02, v0 + 0.85, v0 + 1.25, T * 0.85, T * 1.05), [M.alu], parent)
    box(name + '_g', *_map(ax, u0 + fw, u0 + w - fw, v0 + fw, v0 + h - fw, T * 0.48, T * 0.52), [M.glass], parent)

def wedge(name, parent, axis, U, v_lo, v_hi, T, mat):
    """Triangular top of a trapezoid end wall: from (0,v_lo) (outer) to (U,v_hi) (inner)."""
    pts = [(0, v_lo), (U, v_lo), (U, v_hi)]
    verts = []
    for t in (0, T):
        for (u, v) in pts:
            x0, x1, y0, y1, z0, z1 = _map(axis, u, u, v, v, t, t)
            verts.append((x0, y0, z0))
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat); me.update()
    me.validate(); 
    o = bpy.data.objects.new(name, me); link(o); o.parent = parent
    return o

def _poly(name, parent, axis, pts, t0, t1, mat):
    v = []
    for t in (t0, t1):
        for (u, w) in pts:
            x0, x1, y0, y1, z0, z1 = _map(axis, u, u, w, w, t, t); v.append((x0, y0, z0))
    n = len(pts)
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    import bmesh
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    o = bpy.data.objects.new(name, me); link(o); o.parent = parent
    return o

def glazed_end(name, parent, M, axis='yz_neg_a', nar=0.47, tz=0.98):
    """Testata Luxury come nella foto reale: tutto vetro fino alla falda inclinata,
    anta stretta verso l'esterno, anta larga, una traversa orizzontale."""
    U = EW; top = lambda u: WH_OUT + (u + WT) * math.tan(SLOPE) - 0.004
    a, b, d = 0.0, 0.07, 0.075
    R = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    fr = lambda s, p, t0=a, t1=b: _poly(name + s, parent, axis, p, t0, t1, M.alu)
    fr('_f1_f', R(0, U, 0, 0.085)); fr('_f2_f', [(0, .085), (.065, .085), (.065, top(.065)), (0, top(0))])
    fr('_f3_f', [(U - .055, .085), (U, .085), (U, top(U)), (U - .055, top(U - .055))])
    fr('_f4_f', [(.065, top(.065) - d), (U - .055, top(U - .055) - d), (U - .055, top(U - .055)), (.065, top(.065))])
    fr('_m1_m', [(nar - .028, .085), (nar + .028, .085), (nar + .028, top(nar + .028) - d), (nar - .028, top(nar - .028) - d)])
    for k, (p, q) in enumerate(((.065, nar - .028), (nar + .028, U - .055))):
        fr(f'_t{k}_t', R(p, q, tz - .026, tz + .026), .008, .062)
        _poly(f'{name}_v{k}_g', parent, axis, R(p, q, .085, tz - .026), .032, .038, M.glass)
        _poly(f'{name}_w{k}_g', parent, axis, [(p, tz + .026), (q, tz + .026), (q, top(q) - d), (p, top(p) - d)], .032, .038, M.glass)

# ------------------------------------------------------------------ house
def build_house(state, M, interior=True, name='opla', roof=True, fitout=None, cfg='luxury'):
    """state dict: roof (0 open..1 closed), floor, wall, ends (fold fractions)."""
    root = empty(name)
    # central module -------------------------------------------------
    cm = empty('central', loc=(-0.08, 0, 0), parent=root)
    P = 0.12
    # base & top frames
    box('c_base_f', 0, L, -HW, -HW + P, 0, 0.25, [M.frame], cm)
    box('c_base_b', 0, L, HW - P, HW, 0, 0.25, [M.frame], cm)
    box('c_base_e1', 0, P, -HW, HW, 0, 0.25, [M.frame], cm)
    box('c_base_e2', L - P, L, -HW, HW, 0, 0.25, [M.frame], cm)
    if roof:
        box('c_top_f', 0, L, -HW, -HW + P, H - 0.2, H, [M.frame], cm)
        box('c_top_b', 0, L, HW - P, HW, H - 0.2, H, [M.frame], cm)
    box('c_top_e1', 0, P, -HW, HW, H - 0.2, H, [M.frame], cm)
    box('c_top_e2', L - P, L, -HW, HW, H - 0.2, H, [M.frame], cm)
    for (x, y) in [(0, -HW), (L - P, -HW), (0, HW - P), (L - P, HW - P)]:
        box('c_post', x, x + P, y, y + P, 0, H, [M.frame], cm)
    if roof: box('c_roof', P, L - P, -HW + P, HW - P, H - 0.06, H - 0.02, [M.roof, M.ceiling], cm, {'-z': 1})
    box('c_floor', P, L - P, -HW + P, HW - P, 0.10, 0.25, [M.floor, M.under], cm, {'-z': 1, '-x': 1, '+x': 1, '-y': 1, '+y': 1})
    # front entrance (x=0): glazing between posts
    AXIS_OUT['yz_c_front'] = 1
    fu0, fu1 = P, WC - P
    fv0, fv1 = 0.25, H - 0.2
    gw = fu1 - fu0
    dw = 1.20
    side = (gw - dw) / 2
    th = 0.06
    def cface(axis, u0, v0, w, h, kind):
        _window('c_' + kind, cm, u0, v0, w, h, th, M, axis, kind)
    if cfg == 'luxury':   # due ante vetrate a tutta altezza (foto reale)
        cface('yz_c_front', fu0, fv0, gw, fv1 - fv0, 'door')
    else:                 # porta + fissi laterali + sopraluce
        cface('yz_c_front', fu0 + side, fv0, dw, 2.05, 'door')
        cface('yz_c_front', fu0, fv0, side, 2.05, 'glass')
        cface('yz_c_front', fu1 - side, fv0, side, 2.05, 'glass')
        cface('yz_c_front', fu0, fv0 + 2.05, gw, fv1 - fv0 - 2.05, 'glass')
    # back end (x=L): cladded wall with small window
    bk = empty('c_back', loc=(L - P, 0, 0), parent=cm)
    AXIS_OUT['yz_c_back'] = 1
    wall_openings('c_backwall', bk, WC - 2 * P, fv1 - fv0, 0.06, [(0.85, 1.45, 0.55, 0.55, 'win')], M, axis='yz_c_back')
    for o in bk.children: o.location.y += P; o.location.z += fv0
    # wings ----------------------------------------------------------
    EWg = EW - 0.24
    if cfg == 'luxury':
        specs = {
            +1: dict(wall=[(1.15, 0.12, 0.55, 1.6, 'glass'), (4.15, 0.12, 0.55, 1.6, 'glass')],
                     endA=[(0.12, 0.06, EWg, WH_OUT - 0.14, 'grid')], endB=[(0.55, 0.95, 0.93, 0.93, 'win')]),
            -1: dict(wall=[(1.15, 0.12, 0.55, 1.6, 'glass'), (4.15, 0.12, 0.55, 1.6, 'glass')],
                     endA=[(0.12, 0.06, EWg, WH_OUT - 0.14, 'grid')], endB=[(0.55, 0.95, 0.93, 0.93, 'win')]),
        }
    elif cfg == 'standard':
        specs = {
            +1: dict(wall=[(1.6, 1.05, 0.5, 0.75, 'glass'), (3.9, 1.05, 0.5, 0.75, 'glass')],
                     endA=[(0.55, 0.85, 0.93, 0.93, 'win')], endB=[(0.55, 0.85, 0.93, 0.93, 'win')]),
            -1: dict(wall=[(1.6, 1.05, 0.5, 0.75, 'glass'), (3.9, 1.05, 0.5, 0.75, 'glass')],
                     endA=[(0.55, 0.85, 0.93, 0.93, 'win')], endB=[(0.55, 0.85, 0.93, 0.93, 'win')]),
        }
    else:
        specs = {
            +1: dict(wall=[(0.55, 0.0, 1.9, 2.0, 'glass'), (3.25, 0.0, 1.9, 2.0, 'glass')],
                     endA=[(0.55, 0.85, 0.93, 0.93, 'win')], endB=[(0.55, 0.85, 0.93, 0.93, 'win')]),
            -1: dict(wall=[(0.95, 0.85, 0.93, 0.93, 'win'), (4.0, 0.85, 0.93, 0.93, 'win')],
                     endA=[(0.55, 0.85, 0.93, 0.93, 'win')], endB=[(0.55, 0.85, 0.93, 0.93, 'win')]),
        }
    for sgn in (+1, -1):
        wr = empty(f'wing{sgn}', loc=(0, sgn * HW, 0), parent=root, scale=(1, sgn, 1))
        sp = specs[sgn]
        fL = L / 5.90
        if 1.01 < fL < 1.8:
            sp = dict(sp); sp['wall'] = [(u0 * fL + (w * fL - w) / 2, v0, w, h, kd) for (u0, v0, w, h, kd) in specs[sgn]['wall']]
        elif fL >= 1.8:
            reps = int(round(fL))
            sp = dict(sp); sp['wall'] = [(u0 + k * (L / reps), v0, w, h, kd) for k in range(reps) for (u0, v0, w, h, kd) in specs[sgn]['wall'] if u0 + k * (L / reps) + w < L - 0.2]
        # roof
        rang = -(SLOPE + (math.pi / 2 - SLOPE) * state['roof'])
        rp = empty('roof_pivot', loc=(0, 0, H - RDROP - RT), parent=wr, rot=(rang, 0, 0))
        if roof:
            box('w_roof', 0, L, 0.0, WW + 0.06, 0.0, RT, [M.roof, M.ceiling, M.frame], rp, {'-z': 1, '+y': 2, '-x': 2, '+x': 2, '-y': 2})
            box('w_fascia', -0.02, L + 0.02, WW - 0.02, WW + 0.08, -0.06, RT + 0.01, [M.frame], rp)
        # floor
        fp = empty('floor_pivot', loc=(0, 0, FHZ), parent=wr, rot=(math.radians(90 * state['floor']), 0, 0))
        box('w_floor', 0, L, 0.0, WW, 0.0, FT, [M.floor, M.under, M.frame], fp, {'-z': 1, '+y': 2, '-x': 2, '+x': 2, '-y': 2})
        if state['floor'] > 0.01:
            # visible joist lattice on underside when folded
            for i in range(6):
                x = 0.25 + i * (L - 0.5) / 5
                box('joist', x, x + 0.06, 0.05, WW - 0.05, -0.06, 0.0, [M.lattice], fp)
        # outer wall
        wp = empty('wall_pivot', loc=(0, WW - WT, FT), parent=fp, rot=(math.radians(90 * state['wall']), 0, 0))
        AXIS_OUT['xz'] = 1
        wall_openings('w_wall', wp, L, WH, WT, sp['wall'], M, axis='xz')
        # black corner trims on wall
        box('w_trim_a', 0, 0.09, -0.005, WT + 0.012, 0, WH, [M.frame], wp)
        box('w_trim_b', L - 0.09, L, -0.005, WT + 0.012, 0, WH, [M.frame], wp)
        box('w_trim_bot', 0, L, WT - 0.004, WT + 0.012, 0, 0.07, [M.frame], wp)
        # end walls
        ea = empty('endA_pivot', loc=(ET, 0, 0), parent=wp, rot=(0, 0, math.radians(90 * state['ends'])))
        if cfg == 'luxury':
            glazed_end('w_endA', ea, M)
        else:
            wall_openings('w_endA', ea, EW, WH, ET, sp['endA'], M, axis='yz_neg_a')
            wedge('w_endA_wedge', ea, 'yz_neg_a', EW, WH_OUT, WH_IN, ET, M.clad)
        box('w_endA_trim', -ET - 0.012, 0.004, -EW, -EW + 0.07, 0, WH_IN, [M.frame], ea)
        box('w_endA_otrim', -ET - 0.012, 0.004, -0.07, 0.0, 0, WH_OUT, [M.frame], ea)
        eb = empty('endB_pivot', loc=(L - ET, 0, 0), parent=wp, rot=(0, 0, math.radians(-90 * state['ends'])))
        wall_openings('w_endB', eb, EW, WH, ET, sp['endB'], M, axis='yz_neg_b')
        wedge('w_endB_wedge', eb, 'yz_neg_b', EW, WH_OUT, WH_IN, ET, M.clad)
        box('w_endB_trim', -0.004, ET + 0.012, -EW, -EW + 0.07, 0, WH_IN, [M.frame], eb)
        box('w_endB_otrim', -0.004, ET + 0.012, -0.07, 0.0, 0, WH_OUT, [M.frame], eb)
    if fitout is not None and state['wall'] < 0.05:
        import opla_interior
        opla_interior.build(root, furnished=fitout)
    elif interior and state['wall'] < 0.05:
        build_interior(root, M)
    return root

def build_interior(root, M):
    it = empty('interior', parent=root)
    z0 = 0.25; zc = H - RT - 0.005
    wm = M.white
    # partition between the two bedrooms (bedroom wing = -y) and bathroom block
    # bedroom wing spans y -HW-WW .. -HW ; partition at x = 3.02
    box('part_bed', 3.0, 3.08, -HW - WW + WT, -HW + 0.4, z0, zc, [wm], it)
    # corridor wall separating bedrooms from central space (with door gaps)
    box('part_c1', 0.0 + 0.1, 1.9, -HW + 0.36, -HW + 0.44, z0, zc, [wm], it)
    box('part_c2', 2.8, 3.9, -HW + 0.36, -HW + 0.44, z0, zc, [wm], it)
    box('part_c3', 4.8, L - 0.1, -HW + 0.36, -HW + 0.44, z0, zc, [wm], it)
    # bathroom box at back of central module
    box('bath_w1', 3.9, 3.98, -HW + 0.44, HW - 0.25, z0, zc, [wm], it)
    # warm interior lights (ceiling)
    for (x, y) in [(1.5, 2.2), (4.2, 2.2), (1.5, -2.2), (4.4, -2.2), (2.2, 0.2)]:
        ld = bpy.data.lights.new('il', 'AREA'); ld.size = 0.5; ld.energy = 45; ld.color = (1.0, 0.82, 0.62)
        lo = bpy.data.objects.new('il', ld); lo.location = (x, y, zc - 0.02); lo.rotation_euler = (math.pi, 0, 0)
        link(lo); lo.parent = it

# ------------------------------------------------------------------ environment
def world_sky(elev=22, rot=200, strength=1.0):
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']
    sky = n.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(rot)
    sky.sun_disc = False
    sky.air_density = 1.2; sky.aerosol_density = 2.0
    l.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w

def sun(elev=22, rot=200, energy=4.0, color=(1.0, 0.86, 0.70), angle=0.6):
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = energy; ld.color = color
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', ld); link(o)
    # direction: elevation & azimuth (rot measured like sky node: 0 = +y?)
    az = math.radians(rot)
    d = Vector((math.sin(az) * math.cos(math.radians(elev)), math.cos(az) * math.cos(math.radians(elev)), math.sin(math.radians(elev))))
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o

def plane(name, x0, x1, y0, y1, z, mat, sub=0):
    o = box(name, x0, x1, y0, y1, z - 0.02, z, [mat])
    return o

def mat_travertine():
    m, n, l = nodes_mat('travertine')
    p = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.2; br.inputs['Row Height'].default_value = 0.6
    br.inputs['Mortar Size'].default_value = 0.012; br.offset = 0.5
    br.inputs['Color1'].default_value = (0.60, 0.52, 0.42, 1); br.inputs['Color2'].default_value = (0.55, 0.48, 0.38, 1)
    br.inputs['Mortar'].default_value = (0.55, 0.50, 0.42, 1)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 10
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.35
    l.new(tc.outputs['Object'], br.inputs['Vector']); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    l.new(br.outputs['Color'], mix.inputs[6]); l.new(nz.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.6
    bmp = n.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25
    l.new(br.outputs['Fac'], bmp.inputs['Height']); l.new(bmp.outputs['Normal'], p.inputs['Normal'])
    return m

def mat_gravel():
    m, n, l = nodes_mat('gravel')
    p = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60
    vo2 = n.new('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value = 110
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.36, 0.32, 0.27, 1); cr.color_ramp.elements[1].color = (0.62, 0.57, 0.49, 1)
    l.new(tc.outputs['Object'], vo.inputs['Vector']); l.new(tc.outputs['Object'], vo2.inputs['Vector'])
    l.new(vo.outputs['Color'], cr.inputs['Fac'])
    l.new(cr.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.85
    bmp = n.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.9; bmp.inputs['Distance'].default_value = 0.02
    mx = n.new('ShaderNodeMath'); mx.operation = 'MINIMUM'
    l.new(vo.outputs['Distance'], mx.inputs[0]); l.new(vo2.outputs['Distance'], mx.inputs[1])
    inv = n.new('ShaderNodeMath'); inv.operation = 'POWER'; inv.inputs[1].default_value = 0.5
    l.new(mx.outputs[0], inv.inputs[0])
    l.new(inv.outputs[0], bmp.inputs['Height']); l.new(bmp.outputs['Normal'], p.inputs['Normal'])
    return m

def mat_grass_ground():
    m, n, l = nodes_mat('lawn_ground')
    p = n['Principled BSDF']
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 8
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.10, 0.14, 0.04, 1); cr.color_ramp.elements[1].color = (0.24, 0.27, 0.09, 1)
    l.new(nz.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.9
    return m

def mat_hills():
    m, n, l = nodes_mat('hills')
    p = n['Principled BSDF']
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 6
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.16, 0.18, 0.10, 1); cr.color_ramp.elements[1].color = (0.36, 0.33, 0.22, 1)
    l.new(nz.outputs['Fac'], cr.inputs['Fac'])
    # haze by distance
    cd = n.new('ShaderNodeCameraData')
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 30; mr.inputs['From Max'].default_value = 260
    mr.inputs['To Min'].default_value = 0.25; mr.inputs['To Max'].default_value = 0.85
    l.new(cd.outputs['View Distance'], mr.inputs['Value'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    l.new(mr.outputs['Result'], mix.inputs['Factor']); l.new(cr.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = (0.62, 0.66, 0.70, 1)
    l.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 1.0
    return m

def leaf_object(name, color, size=(0.07, 0.016), translucent=0.3):
    me = bpy.data.meshes.new(name)
    w, h = size
    me.from_pydata([(0, -h / 2, 0), (w * 0.5, -h / 2 * 1.1, 0), (w, 0, 0), (w * 0.5, h / 2 * 1.1, 0), (0, h / 2, 0)], [], [(0, 1, 2, 3, 4)])
    o = bpy.data.objects.new(name, me); link(o)
    m, n, l = nodes_mat(name + '_m')
    p = n['Principled BSDF']; p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = 0.55
    p.inputs['Subsurface Weight'].default_value = 0.0
    # translucency via mix
    out = n['Material Output']
    tr = n.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (color[0] * 1.3, color[1] * 1.4, color[2] * 0.9, 1)
    mx = n.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = translucent
    l.new(p.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs['Surface'])
    me.materials.append(m)
    o.location = (0, 0, -50); o.hide_render = False
    return o

def scatter_on(emitter, inst, count, size=1.0, size_rand=0.4, seed=0, hide_emitter=True, rot_rand=1.0):
    ps = emitter.modifiers.new('ps', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.type = 'HAIR'; st.use_advanced_hair = True
    st.count = count; st.hair_length = 1.0
    st.render_type = 'OBJECT'; st.instance_object = inst
    st.particle_size = size; st.size_random = size_rand
    st.use_rotations = True; st.rotation_mode = 'NOR'; st.rotation_factor_random = rot_rand
    st.phase_factor_random = 2.0
    st.emit_from = 'FACE'; st.use_emit_random = True
    ps.seed = seed
    emitter.show_instancer_for_render = not hide_emitter
    return ps

def olive_tree(name, loc, scale=1.0, seed=1):
    random.seed(seed)
    root = empty(name, loc=loc, scale=(scale, scale, scale))
    bark = mat_image('bark', TEX + 'bark.png', scale=2.0, rough=0.9, bump=0.8, proj='BOX') if 'bark' not in bpy.data.materials else bpy.data.materials['bark']
    leaf = bpy.data.objects.get('olive_leaf') or leaf_object('olive_leaf', (0.15, 0.17, 0.10))
    leaf2 = bpy.data.objects.get('olive_leaf2') or leaf_object('olive_leaf2', (0.33, 0.35, 0.27))
    # trunk + branches as curves
    def branch(pts, r0, r1):
        cu = bpy.data.curves.new('br', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = 1.0; cu.bevel_resolution = 4; cu.resolution_u = 8
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            t = i / (len(pts) - 1)
            sp.points[i].co = (*p, 1); sp.points[i].radius = r0 + (r1 - r0) * t
        sp.use_smooth = True
        o = bpy.data.objects.new('br', cu); link(o); o.parent = root
        cu.materials.append(bark)
        return o
    trunk = [(0, 0, 0), (0.08, 0.03, 0.5), (-0.05, 0.06, 1.0), (0.05, -0.02, 1.45)]
    branch(trunk, 0.24, 0.14)
    tips = []
    for k in range(6):
        a = k / 6 * math.tau + random.uniform(-0.4, 0.4)
        lr = random.uniform(0.9, 1.6)
        p0 = Vector(trunk[-1])
        p1 = p0 + Vector((math.cos(a) * lr * 0.45, math.sin(a) * lr * 0.45, random.uniform(0.4, 0.7)))
        p2 = p1 + Vector((math.cos(a) * lr * 0.55, math.sin(a) * lr * 0.55, random.uniform(0.3, 0.7)))
        branch([tuple(p0), tuple(p1), tuple(p2)], 0.11, 0.035)
        tips.append(p2)
    tips.append(Vector((0, 0, 2.9)))
    for i, t in enumerate(tips):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, 0))
        cl = bpy.context.active_object
        cl.name = 'canopy'; cl.parent = root
        cl.location = t + Vector((0, 0, 0.15))
        cl.scale = (random.uniform(0.6, 0.85), random.uniform(0.6, 0.85), random.uniform(0.55, 0.75))
        d = cl.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('cn', 'CLOUDS'); tx.noise_scale = 0.4
        d.texture = tx; d.strength = 0.35
        scatter_on(cl, leaf if i % 2 == 0 else leaf2, 7000, size=2.6, size_rand=0.45, seed=seed * 10 + i)
        ps2 = scatter_on(cl, leaf2 if i % 2 == 0 else leaf, 3500, size=2.2, size_rand=0.5, seed=seed * 10 + i + 5)
    return root

def shrub(name, loc, radius, color, flower=None, seed=0, count=2500):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = (1, 1, 0.65)
    d = o.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('sn', 'CLOUDS'); tx.noise_scale = 0.25
    d.texture = tx; d.strength = radius * 0.25
    lf = bpy.data.objects.get('shrub_leaf_' + str(color)) or leaf_object('shrub_leaf_' + str(color), color, size=(0.05, 0.012))
    scatter_on(o, lf, count, size=2.0, size_rand=0.5, seed=seed)
    if flower:
        fl = bpy.data.objects.get('flower_' + str(flower)) or leaf_object('flower_' + str(flower), flower, size=(0.06, 0.01), translucent=0.1)
        scatter_on(o, fl, count // 2, size=1.6, size_rand=0.4, seed=seed + 7, hide_emitter=True)
    return o

def grass_patch(name, x0, x1, y0, y1, density=220, seed=3, children=10, hair=True):
    o = box(name, x0, x1, y0, y1, -0.02, 0.0, [mat_grass_ground()])
    if not hair: return o
    ps = o.modifiers.new('grass', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.type = 'HAIR'; st.count = int((x1 - x0) * (y1 - y0) * density); st.hair_length = 0.07
    st.root_radius = 1.0; st.tip_radius = 0.0; st.radius_scale = 0.003
    st.use_advanced_hair = True; st.factor_random = 0.01; st.normal_factor = 0.11; st.hair_length = 0.11
    st.child_type = 'INTERPOLATED'; st.rendered_child_count = children; st.child_length = 0.9; st.child_length_threshold = 0.4
    st.roughness_2 = 0.03; st.roughness_endpoint = 0.02
    st.child_parting_factor = 0
    gm, n, l = nodes_mat('grass_hair')
    p = n['Principled BSDF']
    hi = n.new('ShaderNodeHairInfo')
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.03, 0.05, 0.015, 1); cr.color_ramp.elements[1].color = (0.20, 0.24, 0.07, 1)
    rnd = n.new('ShaderNodeMath'); rnd.operation = 'MULTIPLY'
    l.new(hi.outputs['Intercept'], cr.inputs['Fac'])
    l.new(cr.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.6
    o.data.materials.append(gm)
    st.material = 2
    ps.seed = seed
    return o

def build_environment(terrace=True, garden=True):
    trav = mat_travertine(); grav = mat_gravel()
    # ground base (gravel) large
    plane('ground', -60, 60, -60, 60, -0.001, grav)
    if terrace:
        # travertine terrace in front & around (house sits on it)
        plane('terrace', -3.2, L + 1.0, -HW - WW - 1.0, HW + WW + 2.6, 0.012, trav)
    if garden:
        grass_patch('lawn1', -14, -3.6, 4.2, 14, density=180)
        grass_patch('lawn1b', -12.5, -6.0, 2.0, 4.2, density=900, children=12)
        grass_patch('lawn2', -14, -3.6, -14, -4.6, density=150)
        grass_patch('lawn3', L + 1.6, 18, -14, 14, hair=False)
        # low dry-stone wall far back
        st = mat_image('stonewall', TEX + 'stone.png', scale=1.2, rough=0.9, bump=0.8)
        box('stonewall', 12, 12.6, -30, 30, 0, 0.9, [st])
        box('stonewall2', -30, 12, 15, 15.6, 0, 0.9, [st])
        # hills
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=260, size=600, location=(0, 0, -2))
        h = bpy.context.active_object; h.name = 'hills'
        d = h.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('hl', 'CLOUDS'); tx.noise_scale = 60
        d.texture = tx; d.strength = 26; d.mid_level = 0.55
        tx.noise_basis = 'ORIGINAL_PERLIN'; tx.noise_depth = 3
        # flatten near area via vertex weight: simple approach -> move hills ring outward with a mask texture
        for v in h.data.vertices:
            r = math.hypot(v.co.x, v.co.y)
            v.co.z = -50 if r < 70 else 0
        h.data.materials.append(mat_hills())
        for poly in h.data.polygons: poly.use_smooth = True
        return trav

def camera(loc, target, lens=35, shift=(0, 0), name='cam', dof=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.shift_x, cd.shift_y = shift
    cd.sensor_width = 36
    o = bpy.data.objects.new(name, cd); link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_distance = d.length; cd.dof.aperture_fstop = dof
    bpy.context.scene.camera = o
    return o

def render_setup(w, h, samples=64, path='/tmp/r.png', exposure=0.0, look='AgX - Medium High Contrast', film_transparent=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 6; sc.cycles.glossy_bounces = 3
    sc.cycles.diffuse_bounces = 3
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = film_transparent
    sc.render.image_settings.file_format = 'PNG'
    if film_transparent: sc.render.image_settings.color_mode = 'RGBA'
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = look
    except Exception as e:
        print('view transform', e)
    sc.view_settings.exposure = exposure
    sc.render.filepath = path
    sc.cycles.texture_limit_render = '4096'
    sc.render.threads_mode = 'AUTO'

STATES = {
    'closed': dict(roof=1, floor=1, wall=1, ends=1),
    'roof':   dict(roof=0, floor=1, wall=1, ends=1),
    'floor':  dict(roof=0, floor=0, wall=1, ends=1),
    'walls':  dict(roof=0, floor=0, wall=0, ends=0.55),
    'open':   dict(roof=0, floor=0, wall=0, ends=0),
}
