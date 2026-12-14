"""Bake an equirectangular HDR environment (Mediterranean late-afternoon sky over a warm
stone ground) used for reflections and image-based lighting in the web viewer."""
import sys, math
sys.path.insert(0, '/home/claude/work')
import bpy
import opla_scene as S

out = sys.argv[1]
w = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
S.reset()
scn = bpy.context.scene
S.world_sky(elev=24, rot=215, strength=1.0)
# soft ground disc so the lower hemisphere is warm stone, not black
me = bpy.data.meshes.new('g'); import bmesh
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=400, segments=64); bm.to_mesh(me); bm.free()
g = bpy.data.objects.new('ground', me); scn.collection.objects.link(g); g.location.z = -1.6
m = S.mat_simple('ground', (0.42, 0.38, 0.33), rough=0.9); me.materials.append(m)
cam_d = bpy.data.cameras.new('pano'); cam_d.type = 'PANO'
try:
    cam_d.panorama_type = 'EQUIRECTANGULAR'
except Exception:
    cam_d.cycles.panorama_type = 'EQUIRECTANGULAR'
cam = bpy.data.objects.new('pano', cam_d); scn.collection.objects.link(cam)
cam.location = (0, 0, 0); cam.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
scn.camera = cam
scn.render.engine = 'CYCLES'; scn.cycles.samples = 48; scn.cycles.use_denoising = True
scn.render.resolution_x = w; scn.render.resolution_y = w // 2; scn.render.resolution_percentage = 100
scn.render.image_settings.file_format = 'HDR'
scn.view_settings.view_transform = 'Standard'
scn.render.filepath = out
bpy.ops.render.render(write_still=True)
print('ENV', out)
