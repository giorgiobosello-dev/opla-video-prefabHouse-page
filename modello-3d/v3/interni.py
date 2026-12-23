import sys,time; sys.path.insert(0,'/home/claude/work/v3')
import amb as A; from env import *; import house as HO, furn as FU, scene_hero as SH
a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset()
h=HO.build('larice'); HO.set_state(h); FU.furnish(h,on=float(a.get('on',.8)),doors=(0,0) if a.get('dc') else (0,75))
SH.uliveto('tramonto'); SH.terrace(h.M); hf=lambda x,y:0*x-.03
vineyard('filari3',(-70,-9.5),(-36,30),hf,seed=9); sky(float(a.get('el',13)),float(a.get('az',200)),.16,(1.,.76,.54),6.5,.55,(1.,.84,.68))
CAM={'living':((5.05,1.32,1.42),(.2,2.02,1.02),19),'cucina':((2.35,.75,1.42),(5.6,2.35,1.02),22),'camera':((3.12,-1.05,1.42),(5.75,-2.35,.72),19),'bagno':((3.72,-.42,1.45),(5.6,.42,.98),17),'ingresso':((.42,-.40,1.45),(4.3,1.95,1.0),19)}
EV={'living':.35,'cucina':1.0,'camera':1.1,'bagno':1.2,'ingresso':.9}
W,H_=int(a.get('w',1600)),int(a.get('h',1000)); setup(W,H_,int(a.get('spp',72)),'/tmp/i.png',.6,thr=float(a.get('thr',.04))); sc=bpy.context.scene; sc.cycles.diffuse_bounces=5; sc.cycles.max_bounces=9; sc.cycles.sample_clamp_indirect=8
for k in a['v'].split(','):
    camera(*CAM[k]); sc.view_settings.exposure=float(a.get('ev',EV[k])); sc.render.filepath=a.get('dir','/home/claude/work/v3/out')+f'/int_{k}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('T',k,round(time.time()-t),flush=True)
