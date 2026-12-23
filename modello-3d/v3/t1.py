import sys; sys.path.insert(0,'/home/claude/work/v3')
from core import *; import house as Hh, time
reset(); h=Hh.build(); a=sys.argv[-1]
st={'open':{}, 'closed':dict(roof=0,floor=0,wall=0,ends=0),'roof':dict(floor=0,wall=0,ends=0),'floor':dict(wall=0,ends=0),'half':dict(ends=.4)}[a if a in('open','closed','roof','floor','half') else 'open']
Hh.set_state(h,**st)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
n=w.node_tree.nodes; e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load('/home/claude/assets/hdri/sunset.exr'); w.node_tree.links.new(e.outputs[0],n['Background'].inputs[0])
box('g',-40,40,-40,40,-.05,0,simple('gr',(.35,.33,.3),.8))
c=bpy.data.cameras.new('c'); c.lens=32; o=bpy.data.objects.new('c',c); link(o); o.location=(-8.2,-5.6,1.6); o.rotation_euler=(Vector((1.7,-.2,1.2))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
l=bpy.data.lights.new('s','SUN'); l.energy=3; l.angle=.01; lo=bpy.data.objects.new('s',l); link(lo); lo.rotation_euler=(math.radians(65),0,math.radians(-60))
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.render.resolution_x=1200; sc.render.resolution_y=700; sc.view_settings.view_transform='AgX'
sc.render.filepath=f'/tmp/v3_{a}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('T',time.time()-t)
