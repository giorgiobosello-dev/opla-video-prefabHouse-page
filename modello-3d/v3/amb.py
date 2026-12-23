"""amb.py setting=<campagna|mare|montagna|giardino> mood=<mattina|giorno|tramonto|notte> out=... – stessa camera dell'apertura"""
import sys,time,os; sys.path.insert(0,'/home/claude/work/v3')
import house as HO, furn as FU; from env import *
import scene_hero as SH
from house import L,HW,WW,H,Z0
CAM=((-8.8,-7.0,2.2),(2.5,.05,1.18),34)
HZ={'tramonto':(.80,.60,.44),'giorno':(.55,.68,.86),'notte':(.030,.045,.085),'mattina':(.78,.76,.74)}; HS={'tramonto':.62,'giorno':.85,'notte':.35,'mattina':.75}
def cielo(mood,setting):
    if mood=='tramonto': sky(12,248,.105,(1.,.68,.42),4.8,.6,(1.,.80,.62)); return .60
    if mood=='giorno': sky(47,232,.13,(1.,.95,.87),4.2,.55,(1.,1.,1.),dust=.6); return .30
    if mood=='mattina': sky(17,205,.12,(1.,.84,.66),3.6,.7,(1.,.93,.86),dust=2.2); return .45
    sky(3,250,.0,(.55,.68,1.),.10,0,night=((.055,.070,.120),(.018,.030,.072),(.005,.010,.030),2.2)); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
    for o in bpy.data.objects:
        if o.name.startswith('sole'): o.rotation_euler=Vector((-.45,-.55,.7)).to_track_quat('Z','Y').to_euler(); o.data.angle=math.radians(2)
    return 1.75
def spotg(x,y,tx,ty,tz,w,ang=55):
    d=Vector((tx-x,ty-y,tz-.08)); FU.lamp('faro',(x,y,.08),w,.03,None,(1.,.70,.42),'SPOT',d.to_track_quat('-Z','Y').to_euler(),spot=ang)
# ---------------- mare
def mare(mood):
    def hf(x,y):
        e=11.5+2.2*hnoise(y*0+7,y,17,3,3); d=np.clip((x-e)/7.5,0,1); z=-.04+0*x; z=z-d**1.15*24-np.clip(d*(1-d)*4,0,1)*hnoise(x,y,3.4,9,4)*1.6
        head=np.clip((x-150)/420,0,1)*np.clip((-y+x*.10-40)/260,0,1); z=z+head**.8*150*(.8+.45*hnoise(x,y,240,11,5)); return z
    m=soil('macchia',(.36,.29,.20),(.24,.185,.12),(.10,.115,.05),HZ[mood],(120,1500),HS[mood]); terrain('terra',2600,420,hf,m,(6,0))
    g=G('mare'); p=g.geo('Position'); s=g.map(p,(1,1,1)); w1=g.noise(g.map(p,(.055,.028,1)),1,3,.55); w2=g.noise(g.map(p,(.42,.24,1)),1,4,.62); w3=g.noise(g.map(p,(2.4,1.5,1)),1,3,.6)
    h=g.math('ADD',g.math('ADD',g.math('MULTIPLY',w1,3.2),g.math('MULTIPLY',w2,.62)),g.math('MULTIPLY',w3,.09))
    deep={'tramonto':(.010,.035,.050),'giorno':(.006,.060,.095),'notte':(.004,.010,.020),'mattina':(.012,.050,.065)}[mood]
    g.bsdf(color=(*deep,1),rough=.12,normal=g.bump(h,.55,1.),spec=.5); hazed(g,HZ[mood],(600,5200),HS[mood]); me=box('acqua',-200,14000,-9000,9000,-22.2,-22.,g.m)
    decking(-4.3,L+3.2,-5.0,5.6,.0,seed=3)
    fx=(-4.4,L+3.3,-5.1,5.7)
    field('g1','secca',15000,(-9,12),(-16,18),[fx],.7,1.4,hf,1,-.1); 
    plants('ag','aga',agave_src,[(9.8,-3.6,-.03,1.3),(10.2,.6,-.03,1.1),(9.7,4.6,-.03,1.35),(3.4,-5.9,-.02,1.0),(-3.4,-5.7,-.02,.85),(9.6,-7.2,-.05,1.2),(6.4,6.6,-.02,1.2)],2)
    plants('st','t_stipa',tufts('stipa'),[(4.6+i*.5,-5.6-.25*math.sin(i*2),-.02,1.1) for i in range(9)]+[(9.5,-1.6+i*.45,-.03,1.1) for i in range(4)]+[(-4.9,-4.6+i*.5,-.02,1.) for i in range(4)],5)
    plants('ro','ros',rosemary,[(9.7,2.0+i*.5,-.02,1.2) for i in range(4)]+[(-3.9+i*.6,6.1,-.02,1.2) for i in range(16)],3)
    olive('u0',(-1.2,8.6,-.03),3,1.15,0,4600,1.2); olive('u1',(10.4,-9.4,-.05),8,1.0,1.,3600,1.1)
    drywall((-4.4,6.5,-.03),(8.8,6.7,-.03),.55,.44,2)
# ---------------- conifere
def conifer_src():
    R=np.random.default_rng(31); out=[]; m=leafmat('aghi',(.022,.050,.020),(.05,.085,.040),.15,.5); mb=simple('tronco',(.13,.085,.055),.95)
    for k in range(3):
        P=[(*stick((0,0,0),(0,0,9.4),.17,.02,8),1,.5)]; z=1.0
        while z<9.3:
            r=(9.6-z)*.225*R.uniform(.85,1.1)+.08; nb=int(6+r*2.5); a0=R.uniform(0,6.28)
            for i in range(nb):
                a=a0+6.283*i/nb+R.normal(0,.13); L_=r*R.uniform(.75,1.1); d=np.array([math.cos(a),math.sin(a),0]); ns=max(6,int(L_*21))
                for j in range(ns):
                    t=(j+1)/ns; c=np.array([0,0,z])+d*L_*t+np.array([0,0,-.34*L_*t*t+.10*L_*t]); sp=.30*(1.15-t*.8)*min(1,.6+r)
                    for sgn in (-1,1):
                        V,F=blade(sp*1.35,.15,.7,2); P.append((V@rotm((R.uniform(-.3,.3),1.35,0)).T@rotm((0,R.uniform(-.1,.35),a+sgn*R.uniform(.45,1.0))).T+c,F,0,R.random()))
            z+=.125+.06*R.random()
        out.append(bake(f'con{k}',P,[m,mb],False))
    return out
def montagna(mood):
    def ridge(x,y,s,seed): return np.clip(1-np.abs(hnoise(x,y,s,seed,5)),.02,1)
    def hf(x,y):
        r=np.hypot(x,y); z=-.04+hnoise(x,y,45,2,3)*np.clip((r-14)/60,0,1)*1.6+np.clip((r-60)/220,0,1)**1.4*26*(.6+.5*hnoise(x,y,150,5,3))
        k=np.clip((x-420)/1700,0,1)**1.15; return z+k*(400*np.clip(.62+.42*hnoise(x,y,1500,7,3),.05,1.2)+150*ridge(x,y,620,17)**1.25+26*hnoise(x,y,130,8,4)*np.clip(k*3,0,1))
    g=G('alpi'); p=g.geo('Position'); s=g.sep(p); nz=g.sep(g.geo('Normal'))[2]; n=g.noise(p,.35,6,.6); f=g.noise(p,14,5,.7); big=g.noise(p,.018,6,.65)
    grass=g.ramp(g.math('ADD',g.math('MULTIPLY',n,.6),g.math('MULTIPLY',f,.4)),[(.35,(.055,.085,.022)),(.62,(.115,.15,.045))]); forest=(.018,.034,.016,1); rock=g.ramp(big,[(.35,(.14,.135,.135)),(.65,(.30,.285,.275))])
    c=g.mix(g.math('SMOOTHSTEP' if False else 'DIVIDE',g.math('SUBTRACT',g.math('ADD',s[2],g.math('MULTIPLY',big,60.)),48.),14.,clamp=True),grass,forest)
    c=g.mix(g.math('DIVIDE',g.math('SUBTRACT',g.math('ADD',s[2],g.math('MULTIPLY',big,260.)),200.),60.,clamp=True),c,rock)
    snow=g.math('MULTIPLY',g.math('DIVIDE',g.math('SUBTRACT',g.math('ADD',s[2],g.math('MULTIPLY',big,320.)),330.),60.,clamp=True),g.math('DIVIDE',g.math('SUBTRACT',nz,.52),.12,clamp=True)); c=g.mix(snow,c,(.80,.83,.88,1))
    g.bsdf(color=c,rough=.92,normal=g.bump(g.math('ADD',f,g.math('MULTIPLY',big,30.)),.5,.03),spec=.15); hazed(g,HZ[mood],(300,4200),HS[mood]); terrain('terra',3600,560,hf,g.m,(0,0))
    decking(-4.3,L+1.3,-4.7,5.2,.0,wood('larice_t',(.46,.33,.21),(.34,.235,.14),(.19,.12,.07),rough=.62),seed=4)
    fx=(-4.4,L+1.4,-4.8,5.3); field('g1','verde',30000,(-9,34),(-18,20),[fx],.7,1.5,hf,1); field('g2','secca',7000,(-9,30),(-16,18),[fx],.7,1.3,hf,2,.1)
    R=np.random.default_rng(6); P=[];S=[]
    for x,y,s_ in [(10.5,7.5,1.0),(13,10.5,1.25),(9.0,11.5,.95),(16,5.5,1.2),(12.5,-9.5,1.05),(16,-12.5,1.3),(20,-8.5,1.1),(-2.6,11.5,1.1),(2.6,13.5,1.2),(21,9,1.3),(24,14,1.35)]: P.append((x,y,s_))
    while len(P)<420:
        x,y=R.uniform(26,240),R.uniform(-130,150); 
        if hnoise(np.array(x),np.array(y),70,12,3)>-.05: P.append((float(x),float(y),float(R.uniform(.8,1.5))))
    scatter('abeti',[(x,y,float(hf(np.array(float(x)),np.array(float(y))))-.05) for x,y,_ in P],[(0,0,R.uniform(0,6.28)) for _ in P],[s_ for *_,s_ in P],R.integers(0,3,len(P)),src('conif',conifer_src))
    scale3_instances('massi',[((x,y,.12),(R.uniform(0,3),R.uniform(0,3),R.uniform(0,3)),(s_*1.2,s_,s_*.75),i) for i,(x,y,s_) in enumerate([(7.9,-4.9,.9),(8.6,-4.2,.6),(-4.9,-5.0,.55),(8.2,4.6,.8),(7.4,-5.7,.45)])],'sassi',stones())
    plants('st','t_stipa',tufts('stipa'),[(7.6,-3.7,0,1.),(8.9,-5.2,0,1.1),(-5.0,-4.2,0,.9),(7.9,4.0,0,1.1)],5)
# ---------------- giardino privato
def hedge(x0,x1,y0,y1,h,seed=0):
    R=np.random.default_rng(seed); box('siepe',x0+.07,x1-.07,y0+.07,y1-.07,0,h-.07,simple('siepe_n',(.012,.018,.008),1.)); A=[((x1-x0)*h,0),((x1-x0)*h,1),((y1-y0)*h,2),((y1-y0)*h,3),((x1-x0)*(y1-y0),4)]; P=[];Q=[];S=[]
    for a,f in A:
        for _ in range(int(a*330)):
            u,v=R.random(),R.random(); j=R.normal(0,.022)
            p,n={0:((x0+u*(x1-x0),y0+j,v*h),(0,-1,0)),1:((x0+u*(x1-x0),y1+j,v*h),(0,1,0)),2:((x0+j,y0+u*(y1-y0),v*h),(-1,0,0)),3:((x1+j,y0+u*(y1-y0),v*h),(1,0,0)),4:((x0+u*(x1-x0),y0+v*(y1-y0),h+j),(0,0,1))}[f]
            P.append(p); Q.append(look_rot(np.array(n)+R.normal(0,.55,3)+np.array([0,0,.35]),R.uniform(-3,3))); S.append(R.uniform(.8,1.25))
    return P,Q,S
def box_leaf():
    R=np.random.default_rng(2); m=leafmat('bosso',(.040,.085,.022),(.09,.14,.05),.3,.35); out=[]
    for k in range(4):
        Pp=[]
        for i in range(9):
            V,F=grid_leaf(R.uniform(.022,.034),R.uniform(.012,.017),.1,.2,3); Pp.append((V@rotm((R.uniform(-1,1),R.uniform(-.8,.2),i*2.4)).T+np.array([i*.006,0,0]),F,0,R.random()))
        out.append(bake(f'bo{k}',Pp,[m]))
    return out
def cypress_src():
    R=np.random.default_rng(13); m=leafmat('cipr',(.022,.042,.016),(.05,.075,.03),.12,.55); out=[]
    for k in range(2):
        P=[(*stick((0,0,0),(0,0,1.),.11,.10,8),0,.1)]
        for i in range(30000):
            z=.35+7.2*R.beta(1.15,1.35); r=.62*math.sin(math.pi*min(1,max(.02,(z+.7)/8.6)))**.75*(1 if z<4 else max(.05,(7.9-z)/3.9)**.8); a=R.uniform(0,6.28); rr=r*(.90+.16*R.random())*(1+.09*math.sin(a*5+z*2)+.05*math.sin(a*11-z*7)); V,F=blade(R.uniform(.10,.22),.040,.35,1)
            P.append((V@rotm((0,R.uniform(.1,.55),a)).T+np.array([rr*math.cos(a),rr*math.sin(a),z]),F,0,R.random()))
        out.append(bake(f'cip{k}',P,[m],False))
    return out
def giardino(mood):
    hf=lambda x,y:-.035+0*x
    m=soil('terra_g',(.10,.12,.045),(.065,.085,.03),None,HZ[mood],(120,1200),HS[mood]); terrain('terra',900,200,lambda x,y:-.035+np.clip((np.hypot(x,y)-60)/400,0,1)**1.3*40*(.7+.5*hnoise(x,y,240,4,4)),m)
    paving(-3.6,L+1.0,-4.2,4.8,.0,tw=.8,tl=1.6,mat=limestone('gres_ch',(.60,.57,.52),(.48,.45,.405),.5),seed=6)
    fx=(-3.65,L+1.05,-4.25,4.85); pool=(-3.4,5.2,-10.4,-6.8)
    field('p1','prato',110000,(-8.4,-1.5),(-9,4.6),[fx,pool],.8,1.25,hf,1); field('p2','prato',42000,(-1.5,15),(-6.8,10),[fx,pool],.9,1.4,hf,2); field('p3','prato',16000,(-8.2,3),(4.5,11),[fx],.8,1.3,hf,3)
    # piscina
    st=limestone('bordo',(.62,.59,.53),(.52,.48,.42),.5,False); a,b,c,d=pool
    for q in ((a-.35,b+.35,c-.35,c),(a-.35,b+.35,d,d+.35),(a-.35,a,c,d),(b,b+.35,c,d)): box('bp',q[0],q[1],q[2],q[3],-.05,.02,st,None,.006)
    g=G('acqua_p'); n=g.noise(g.geo('Position'),1.7,4,.6); g.bsdf(color=(.02,.16,.19,1),rough=.03,normal=g.bump(n,.25,.05),spec=.6); box('acq',a,b,c,d,-.2,-.06,g.m)
    P=[];Q=[];S=[]
    for i,h in enumerate([(10.2,10.9,-13,9.4,1.7),(-5,10.9,9.4,10.1,1.7)]): p,q,s=hedge(*h,seed=i); P+=p;Q+=q;S+=s
    scatter('siepi',P,Q,S,np.random.default_rng(1).integers(0,4,len(P)),src('bosso',box_leaf))
    scatter('cipressi',[(12.4,y,0) for y in (-11,-8.2,-5.4,5.2,7.6)]+[(x,11.6,0) for x in (-1.5,1.2,3.9,6.6,9.3)],[(0,0,i*1.1) for i in range(10)],[.95+.12*math.sin(i*2.3) for i in range(10)],[i%2 for i in range(10)],src('cipressi',cypress_src))
    for (x,y) in [(12.4,y) for y in (-11,-8.2,-5.4,5.2,7.6)]+[(x,11.6) for x in (-1.5,1.2,3.9,6.6,9.3)]: lathe('cip_n',[(0,.3),(.28,.5),(.42,2.2),(.42,3.6),(.28,5.4),(.08,6.6),(0,7.0)],simple('cip_n',(.008,.014,.006),1.),(x,y,0),None,16)
    # bordura fiorita e ulivo ornamentale
    plants('lv','lav',lavender,[(9.6,-4.6+i*.48,-.02,1.1) for i in range(18)]+[(-3.2+i*.5,5.25,-.02,1.05) for i in range(20)],4); plants('st','t_stipa',tufts('stipa'),[(9.1,-6+i*.55,-.02,1.) for i in range(10)],5)
    olive('u0',(8.4,-2.9,-.03),8,.95,.5,4200,1.1); olive('u1',(-1.2,7.4,-.03),17,1.05,0,4200,1.1)
    # villa sullo sfondo: volume neutro, solo per dare contesto
    w=paint('int_villa',(.66,.62,.55),.85); box('villa',26,38,-14,2,0,6.2,w); box('villa2',25.6,38.4,-14.4,2.4,6.2,6.5,limestone('cornice',(.6,.55,.47),(.5,.45,.38),.7,False)); 
    for y in (-12,-8.6,-5.2,-1.8):
        for z in (.8,3.9): box('fin',25.96,26.05,y,y+1.3,z,z+1.7,simple('finv',(.02,.025,.03),.1)); box('pers',25.9,25.98,y-.65,y-.02,z,z+1.7,simple('persiana',(.075,.10,.075),.6)); box('pers',25.9,25.98,y+1.32,y+1.95,z,z+1.7,simple('persiana',(.075,.10,.075),.6))
def build(setting,mood,lights=None,doors=(0,70),door=0.,clad='larice'):
    h=HO.build(clad); HO.set_state(h,door=door); on={'tramonto':1.5,'giorno':.5,'notte':1.15,'mattina':.7}[mood] if lights is None else lights
    FU.furnish(h,on=on,doors=doors)
    {'campagna':SH.uliveto,'mare':mare,'montagna':montagna,'giardino':giardino}[setting](mood); SH.terrace(h.M)
    ex=cielo(mood,setting)
    if mood=='notte':
        for q in {'campagna':[(-2.2,-8.6,-3.2,-9.4,2.6,45),(2.7,7.6,3.6,8.6,3.,60),(-3.,9.3,-3.9,10.2,2.8,45),(9.9,-6.4,10.6,-7.2,2.6,40),(7.6,-3.4,8.8,-2.,.6,9)],'mare':[(-.6,7.7,-1.2,8.6,2.6,45),(9.2,-3.,9.8,-3.6,.6,8),(9.2,4.,9.7,4.6,.6,8),(2.8,-5.4,3.4,-5.9,.5,6)],'montagna':[(9.6,6.8,10.5,7.5,4,70),(11.6,-8.7,12.5,-9.5,4,70),(-2.,10.6,-2.6,11.5,4,60)],'giardino':[(7.7,-2.4,8.4,-2.9,2.2,40),(-.6,6.7,-1.2,7.4,2.4,40),(11.4,-5.2,12.4,-5.4,4,45),(11.4,5.,12.4,5.2,4,45),(9.4,1.,10.2,1.,1.,20)]}[setting]: spotg(*q)
        if setting=='giardino': FU.lamp('pisc',(1.,-8.6,-.10),30,.4,None,(.45,.85,1.))
    return h,ex
if __name__=='__main__':
    a=dict(x.split('=') for x in sys.argv[sys.argv.index('--')+1:]); reset(); t=time.time()
    h,ex=build(a['setting'],a['mood']); camera(*CAM); setup(int(a.get('w',1600)),int(a.get('h',900)),int(a.get('spp',40)),a['out'],float(a.get('ev',ex)),thr=float(a.get('thr',.05)))
    bpy.ops.render.render(write_still=True); print('T',a['setting'],a['mood'],round(time.time()-t),flush=True)
