"""Export the parametric Oplà model to glTF/GLB (+ USDZ for AR Quick Look).
Usage: python3 export_glb.py <cfg: luxury|standard> <out_dir>
Open configuration (roof/floor/wall/ends = 0) with named hinge pivots so the web viewer
can animate the real opening sequence (roof -> floor -> wall -> end walls)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import opla_scene as S
from PIL import Image

cfg = sys.argv[1] if len(sys.argv) > 1 else 'luxury'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/work/web3d/out'
os.makedirs(OUT, exist_ok=True)
TEXO = os.path.join(OUT, 'tex'); os.makedirs(TEXO, exist_ok=True)

S.reset()
frame = (0.018, 0.018, 0.02) if cfg == 'luxury' else (0.86, 0.86, 0.84)
M = S.make_materials(clad='clad_hero', frame=frame)
state = dict(roof=0.0, floor=0.0, wall=0.0, ends=0.0)
root = S.build_house(state, M, interior=False, name='opla', fitout=True, cfg=cfg)
# the central module is shifted 8 cm forward: align the fit-out with it (bathroom panels stay inside)
bpy.data.objects['fitout'].location.x = -0.08

# ---------- remove lights, particle helpers and non-mesh clutter
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.particle_systems or o.name.startswith(('plant', 'shrub'))):
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.users_collection == () :
        pass

# ---------- unique, meaningful names for hinge pivots
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o.name.startswith('wing'):
        side = 'L' if o.scale.y < 0 else 'R'     # +1 -> living side (R), -1 -> bedroom side (L)
        o.name = f'wing_{side}'
        def walk(p):
            for c in p.children:
                base = c.name.split('.')[0]
                if c.type == 'EMPTY' and base.endswith('_pivot'):
                    c.name = f'{base}_{side}'
                walk(c)
        walk(o)

# ---------- tinted / downscaled textures for every image material
def tex_for(mat):
    if not mat.use_nodes: return None
    nt = mat.node_tree
    it = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
    if not it: return None
    mp = next((n for n in nt.nodes if n.type == 'MAPPING'), None)
    scale = mp.inputs['Scale'].default_value[0] if mp else 1.0
    tint = None
    for n in nt.nodes:
        if n.type == 'MIX' and n.blend_type == 'MULTIPLY':
            tint = tuple(n.inputs[7].default_value[:3])
    src = bpy.path.abspath(it.image.filepath)
    key = os.path.splitext(os.path.basename(src))[0] + ('' if not tint else '_t' + ''.join(f'{int(c*99):02d}' for c in tint))
    dst = os.path.join(TEXO, key + '.jpg')
    if not os.path.exists(dst):
        im = Image.open(src).convert('RGB')
        size = 1024 if any(k in key for k in ('clad', 'spc', 'marble', 'wpc')) else 512
        im.thumbnail((size, size))
        if tint:
            import numpy as np
            a = (np.asarray(im).astype('float32') * np.array(tint, 'float32')).clip(0, 255).astype('uint8')
            im = Image.fromarray(a)
        im.save(dst, quality=86)
    return dst, scale

def principled(mat):
    p = mat.node_tree.nodes.get('Principled BSDF')
    return p

newmats = {}
def export_material(mat):
    if mat.name in newmats: return newmats[mat.name]
    t = tex_for(mat)
    p = principled(mat)
    nm = bpy.data.materials.new('x_' + mat.name); nm.use_nodes = True
    q = nm.node_tree.nodes['Principled BSDF']
    for k in ('Base Color', 'Roughness', 'Metallic', 'Coat Weight', 'Coat Roughness', 'Emission Color', 'Emission Strength', 'Transmission Weight', 'IOR'):
        try: q.inputs[k].default_value = p.inputs[k].default_value
        except Exception: pass
    if t:
        it = nm.node_tree.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(t[0], check_existing=True)
        nm.node_tree.links.new(it.outputs['Color'], q.inputs['Base Color'])
    if 'glass' in mat.name:
        # web/AR friendly glass: dark tinted, alpha blended (black glazing on the Luxury)
        q.inputs['Transmission Weight'].default_value = 0.0
        q.inputs['Base Color'].default_value = (0.05, 0.07, 0.08, 1) if cfg == 'luxury' else (0.32, 0.40, 0.42, 1)
        q.inputs['Alpha'].default_value = 0.42 if cfg == 'luxury' else 0.30
        q.inputs['Roughness'].default_value = 0.03
        q.inputs['Metallic'].default_value = 0.0
        nm.surface_render_method = 'BLENDED'
    newmats[mat.name] = (nm, t[1] if t else 1.0)
    return newmats[mat.name]

# ---------- world-space box UVs (scaled per material) + material swap
deps = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    # apply modifiers (bevels) so UVs cover the final mesh
    if o.modifiers:
        ev = o.evaluated_get(deps)
        me = bpy.data.meshes.new_from_object(ev)
        o.modifiers.clear(); o.data = me
    me = o.data
    if me.users > 1:
        o.data = me = me.copy()
    scales = []
    for i, m in enumerate(me.materials):
        if m is None: scales.append(1.0); continue
        nm, sc = export_material(m)
        me.materials[i] = nm
        scales.append(sc)
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.new('UVMap') if not bm.loops.layers.uv else bm.loops.layers.uv[0]
    mw = o.matrix_world; rot = mw.to_3x3()
    for f in bm.faces:
        n = (rot @ f.normal).normalized()
        ax = max(range(3), key=lambda k: abs(n[k]))
        sc = scales[f.material_index] if f.material_index < len(scales) else 1.0
        for lp in f.loops:
            w = mw @ lp.vert.co
            if ax == 0: u, v = w.y, w.z
            elif ax == 1: u, v = w.x, w.z
            else: u, v = w.x, w.y
            lp[uv].uv = (u * sc, v * sc)
    bm.to_mesh(me); bm.free()

# ---------- custom properties used by the web viewer (exploded view categories)
def category(o):
    n = o.name.split('.')[0]
    chain = []
    p = o
    while p: chain.append(p.name.split('.')[0]); p = p.parent
    if 'fitout' in chain:
        if any(c in chain for c in ('bed', 'chair', 'sofa', 'mbed', 'sbed')) or n.startswith(('b_', 's_', 'c_l', 'c_bk', 'c_seat', 'ns')) or n in ('rug', 'coffee', 'ns', 'ns_lampst', 'wd', 'desk', 'desk_l', 'desk_l2') or n.startswith('Cylinder'):
            return 'arredo'
        return 'interni'
    if n.endswith('_g') or 'glass' in n: return 'vetri'
    if n.endswith(('_f', '_m', '_t', '_h')) or n.startswith('c_door') or n.startswith('c_glass') and not n.endswith('_g'): return 'infissi'
    if n.startswith(('w_roof', 'w_fascia', 'c_roof')): return 'copertura'
    if n.startswith(('c_base', 'c_top', 'c_post', 'w_trim', 'w_endA_trim', 'w_endB_trim', 'w_endA_otrim', 'w_endB_otrim')): return 'struttura'
    if n.startswith(('w_floor', 'c_floor', 'joist')): return 'pavimento'
    if n.startswith(('w_wall', 'w_endA', 'w_endB', 'c_backwall')): return 'pareti'
    return 'altro'
for o in meshes:
    o['cat'] = category(o)

# orphan cleanup
for m in list(bpy.data.materials):
    if not m.name.startswith('x_') and m.users == 0:
        bpy.data.materials.remove(m)

glb = os.path.join(OUT, f'opla_{cfg}.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_extras=True, export_apply=True,
                          export_image_format='JPEG', export_lights=False, export_cameras=False,
                          export_yup=True)
print('GLB', glb, os.path.getsize(glb))
try:
    usd = os.path.join(OUT, f'opla_{cfg}.usdz')
    # AR (Quick Look) model: same geometry, real-world metres
    bpy.ops.wm.usd_export(filepath=usd, export_materials=True)
    print('USDZ', usd, os.path.getsize(usd))
except Exception as e:
    print('USDZ failed', e)
