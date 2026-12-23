import sys,time,os; sys.path.insert(0,'/home/claude/work/v3')
import house as HO, furn as FU; from env import *
import scene_hero as SH
a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset()
N=72; OUT='/home/claude/work/v3/anim'; os.makedirs(OUT,exist_ok=True)
def ss(t,a,b): t=max(0,min(1,(t-a)/(b-a))); return t*t*(3-2*t)
def st(i):
    t=i/(N-1); return dict(roof=ss(t,.0,.32),floor=ss(t,.27,.58),wall=ss(t,.54,.82),ends=ss(t,.78,1.))
h=HO.build('larice'); m=FU.fmats(); it=empty('int',parent=h.root); FU.shell(h,m,it,(0,0),wing=False)
SH.uliveto('tramonto'); sky(12,248,.105,(1.,.68,.42),4.8,.6,(1.,.80,.62))
CAM=((-8.8,-7.0,2.2),(2.5,.05,1.18),34)
camera(*CAM); W,Hh=int(a.get('w',1600)),int(a.get('h',900)); setup(W,Hh,int(a.get('spp',20)),'/tmp/x.png',.60,thr=float(a.get('thr',.12)))
sc=bpy.context.scene; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=2; sc.cycles.transparent_max_bounces=10
def go(i,path,border):
    HO.set_state(h,**st(i)); r=sc.render; r.use_border=border; r.use_crop_to_border=border
    r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.02,.84,.22,.74
    r.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print('T',i,round(time.time()-t,1),flush=True)
if 'one' in a: 
    for i in map(int,a['one'].split(',')): go(i,f'/tmp/an_{i:03d}.png',False)
else:
    if not os.path.exists(OUT+'/plate.png'): sc.cycles.samples=48; sc.cycles.adaptive_threshold=.05; go(0,OUT+'/plate.png',False); sc.cycles.samples=int(a.get('spp',20)); sc.cycles.adaptive_threshold=float(a.get('thr',.12))
    order=[]; 
    for s in (8,4,2,1): order+=[i for i in list(range(0,N,s))+[N-1] if i not in order]
    for i in order:
        p=f'{OUT}/c{i:03d}.png'
        if not os.path.exists(p): go(i,p,True)
