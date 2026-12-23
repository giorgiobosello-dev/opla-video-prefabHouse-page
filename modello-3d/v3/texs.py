import sys,time; sys.path.insert(0,'/home/claude/work/v3')
from env import *; import house as HO
reset(); W={'legno_chiaro':wood('a'),'legno_scuro':wood('b',(.205,.140,.118),(.140,.092,.080),(.075,.048,.043),varia=.25,knots=False)}
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN'); l.energy=2.2; l.angle=.12; o=bpy.data.objects.new('s',l); link(o); o.rotation_euler=(math.radians(42),0,math.radians(20))
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.4; co=bpy.data.objects.new('c',c); link(co); co.location=(1.2,-4,1.2); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
for k,m in W.items():
    for x in [x for x in bpy.data.objects if x.type=='MESH']: bpy.data.objects.remove(x)
    HO.boards('b',2.4,lambda u:2.4,[],0,lambda u,v,t:(u,-t,v),m,None,pitch=.15,seed=3); box('n',0,2.4,0.0,.02,0,2.4,simple('n',(.02,.018,.015),1.))
    setup(1024,1024,48,f'/home/claude/work/v3/out/tex_{k}.png',0,look='None'); sc.view_settings.view_transform='Standard'; bpy.ops.render.render(write_still=True)
