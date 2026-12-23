import sys,time,os; sys.path.insert(0,'/home/claude/work/v3')
import amb as A; from env import *; import house as HO
a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset(); E=int(a.get('E',26)); OUT=a.get('od','/home/claude/work/v3/enter'); os.makedirs(OUT,exist_ok=True)
h,ex=A.build('campagna','notte',doors=(0,0)); K=[(0,(-8.8,-7.0,2.2),(2.5,.05,1.18),34),(.22,(-8.2,-3.6,1.85),(1.6,0,1.25),32),(.45,(-5.6,-.85,1.62),(1.8,.05,1.30),29),(.66,(-2.7,-.05,1.55),(2.4,.25,1.25),25),(.84,(-.25,.10,1.52),(3.0,1.15,1.12),22),(1.,(.75,.12,1.48),(3.7,2.05,1.02),21)]
def ip(t,c):
    ks=[k[0] for k in K]; v=np.array([np.atleast_1d(np.array(k[c],float)) for k in K]); i=min(len(K)-2,max(0,np.searchsorted(ks,t,'right')-1)); u=(t-ks[i])/(ks[i+1]-ks[i]); m=lambda j: (v[min(j+1,len(v)-1)]-v[max(j-1,0)])/(ks[min(j+1,len(v)-1)]-ks[max(j-1,0)]) if 0<j<len(v)-1 else 0*v[0]
    d=ks[i+1]-ks[i]; return (2*u**3-3*u**2+1)*v[i]+(u**3-2*u**2+u)*d*m(i)+(-2*u**3+3*u**2)*v[i+1]+(u**3-u**2)*d*m(i+1)
c=camera((0,0,2),(1,0,1),30); setup(int(a.get('w',1280)),int(a.get('h',720)),int(a.get('spp',16)),'/tmp/x.png',ex,thr=float(a.get('thr',.12))); sc=bpy.context.scene; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=3
order=[]; 
for s in (8,4,2,1): order+=[i for i in list(range(0,E,s))+[E-1] if i not in order]
if 'one' in a: order=list(map(int,a['one'].split(',')))
for i in order:
    p=f"{a.get('dir',OUT)}/e{i:03d}.png"
    if os.path.exists(p) and 'one' not in a: continue
    t=i/(E-1); L=ip(t,1); T=ip(t,2); c.location=L; c.data.lens=float(ip(t,3)[0]); c.rotation_euler=(Vector(T)-Vector(L)).to_track_quat('-Z','Y').to_euler(); u=min(1,max(0,(t-.12)/.38)); HO.set_state(h,door=u*u*(3-2*u)); sc.view_settings.exposure=ex-.45*max(0,(t-.7)/.3); sc.render.filepath=p; q=time.time(); bpy.ops.render.render(write_still=True); print('T',i,round(time.time()-q),flush=True)
