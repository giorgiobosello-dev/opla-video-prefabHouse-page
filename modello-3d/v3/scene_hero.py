import sys,time; sys.path.insert(0,'/home/claude/work/v3')
import house as HO, furn as FU; from env import *
from house import L,HW,WW,H,Z0
def uliveto(mood='tramonto',cam=None):
    HZ={'tramonto':(.80,.60,.44),'giorno':(.55,.68,.86),'notte':(.02,.032,.06),'mattina':(.80,.74,.68)}[mood]
    hf=lambda x,y: hnoise(x,y,90,1,3)*np.clip((np.hypot(x-3,y)-22)/90,0,1)**1.2*2.6-.03+np.clip((np.hypot(x,y)-150)/600,0,1)**1.25*78*(.62+.5*hnoise(x,y,520,4,4))
    terrain('terra',1500,340,hf,soil(a=(.27,.20,.12),b=(.17,.12,.07),haze=HZ,hz=(110,1050),hstr={'tramonto':.62,'giorno':.8,'notte':.25,'mattina':.8}[mood]),(0,0))
    paving(-4.2,L+1.2,-4.6,5.2,.0,seed=2)
    T=[(-3.2,-9.4,3,1.25,1.4,5200),(3.6,8.6,8,1.45,1.3,5600),(10.6,-7.2,12,1.35,1.2,4600),(11.5,8.2,17,1.45,1.3,4600),(-3.9,10.2,5,1.3,1.4,5000),(19,14,41,1.3,1.1,2800),(20,-19,43,1.35,1.1,2800)]
    for k,(x,y,s,sc,a,t) in enumerate(T): olive(f'u{k}',(x,y,-.03),seed=s,scale=sc,rotz=k*1.3,twigs=t,age=a)
    drywall((-4.3,5.75,-.03),(8.6,6.05,-.03),.62,.46,2); drywall((8.8,-9.5,-.03),(9.0,6.1,-.03),.70,.46,3)
    vineyard('filari',(12.5,95),(-46,46),hf,avoid=[(17,21,12,16),(18,22,-21,-17)]); vineyard('filari2',(-30,95),(13.5,52),hf,seed=4,avoid=[(12,95,-46,46)])
    fx=(-4.25,L+1.25,-4.65,5.25)
    field('g1','secca',26000,(-9,34),(-20,20),[fx],.7,1.5,hf,1,-.25); field('g2','verde',14000,(-9,26),(-14,15),[fx],.6,1.2,hf,2,.05)
    lav=[(-3.7+i*.44+.05*math.sin(i*3),5.42+.06*math.sin(i*2.1),-.02,1.15+.12*math.sin(i*1.7)) for i in range(19)]
    plants('lv','lav',lavender,lav,4); plants('ro','ros',rosemary,[(2.6+i*.58,-4.98+.10*math.sin(i*2),-.02,1.1) for i in range(8)],3); plants('st','t_stipa',tufts('stipa'),[(-4.7,-4.9,-.02,1.0),(-5.2,-4.0,-.02,1.05),(7.6,-4.8,0,1.2),(7.2,-5.6,0,1.2),(8.1,-3.9,0,1.1)],5); plants('ag','aga',agave_src,[(1.7,-5.1,-.02,.95),(7.2,4.7,-.02,1.1)],2)
def terrace(M):
    m=FU.fmats()
    # due poltroncine e vasi in cotto: scala umana, stile mediterraneo
    for (x,y,r) in ((-2.0,2.75,-1.15),(-1.55,3.95,-2.0)):
        p=empty('polt',(x,y,0),None,(0,0,r)); 
        cushion_=FU.cushion; cushion_('ps',-.31,.31,-.32,.30,.30,.42,m.lin,p,.02,.045); o=cushion_('pb',-.31,.31,-.06,.06,0,.46,m.lin,p,.03,.05); o.location=(0,.30,.40); o.rotation_euler=(math.radians(-14),0,0)
        for a in (-.36,.36):
            tube('br',[(a,-.36,0),(a,-.34,.56),(a,.0,.575),(a,.38,.55),(a,.44,0)],.016,m.wal,p,12)
        for y_ in (-.30,.32): tube('tr',[(-.36,y_,.27),(.36,y_,.27)],.014,m.wal,p,10)
    cyl('tavb',.24,.02,(-2.45,3.55,.36),m.stone,None,64,bevel=.004); lathe('tavp',[(0,0),(.16,0),(.03,.02),(.02,.36)],m.blk,(-2.45,3.55,0)); 
    for (x,y,s,h) in ((-.55,-3.55,1.15,.42),(-.62,3.95,1.25,.5),(-.55,-2.95,.8,.32)):
        lathe('vaso_t',[(0,0),(.13*s,0),(.17*s,.12*s),(.205*s,h-.05),(.225*s,h-.045),(.228*s,h),(.205*s,h),(.19*s,h-.08),(0,h-.08)],m.ter,(x,y,0))
    plants('vag','aga',agave_src,[(-.55,-2.95,.24,.42)],2); plants('vro','ros',rosemary,[(-.55,-3.55,.34,1.0)],3); plants('vla','lav',lavender,[(-.62,3.95,.40,1.05),(-.60,3.98,.40,1.0)],4)
if __name__=='__main__':
    a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset(); t=time.time()
    mood=a.get('mood','tramonto'); h=HO.build(a.get('clad','larice')); HO.set_state(h); FU.furnish(h,on={'tramonto':2.2,'giorno':.6,'notte':1.4,'mattina':.8}[mood]); uliveto(mood); terrace(h.M)
    if mood=='tramonto': sky(float(a.get('el',11)),float(a.get('az',205)),.10,(1.,.66,.38),4.4,.6,(1.,.78,.58)); ex=.45
    C={'hero':((-9.6,-6.9,1.45),(2.0,.15,1.30),30),'fronte':((-10.5,.6,1.5),(2.,.2,1.35),32),'basso':((-8.4,-7.2,.75),(2.2,.2,1.45),28)}[a.get('cam','hero')]
    camera(*C); setup(int(a.get('w',1280)),int(a.get('h',720)),int(a.get('spp',40)),a.get('out','/tmp/hero.png'),float(a.get('ev',ex)),thr=float(a.get('thr',.05)))
    print('B',time.time()-t,flush=True); bpy.ops.render.render(write_still=True); print('T',time.time()-t)
