import sys,time; sys.path.insert(0,'/home/claude/work/v3')
import house as HO; from env import *
import scene_hero as SH
a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset()
h=HO.build('larice'); st=a.get('st','open')
S={'open':{}, 'closed':dict(roof=0,floor=0,wall=0,ends=0),'mid':dict(wall=.45,ends=0)}[st]; HO.set_state(h,**S)
SH.uliveto('tramonto')
res=[]
camera((-8.8,-7.0,2.2),(2.5,.05,1.18),34); setup(1280,720,24,'/tmp/l.png',.45,thr=.08); sc=bpy.context.scene
sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=2; sc.cycles.transparent_max_bounces=10
for i,(el,az) in enumerate([(10,250),(10,250)]):
    for o in list(bpy.data.objects):
        if o.name.startswith('sole'): bpy.data.objects.remove(o)
    sky(el,az,.10,(1.,.64,.36),4.4,.6,(1.,.78,.58)); t=time.time(); sc.render.filepath=f'/tmp/lk{i}.png'; 
    if i==1: sc.render.use_border=True; sc.render.border_min_x=.14; sc.render.border_max_x=.86; sc.render.border_min_y=.20; sc.render.border_max_y=.74; sc.render.use_crop_to_border=True; sc.cycles.adaptive_threshold=.12
    bpy.ops.render.render(write_still=True); print('T',el,az,time.time()-t,flush=True)
