"""Interni v3 – arredo illustrativo, morbido e credibile. Coordinate casa (x lungo 0..L, y trasversale)."""
from house import *
import env as E
YB=-(HW+WW-WT)+.0; YL=-YB; ZW=lambda y: WH_IN+Z0-(abs(y)-HW)*TS if abs(y)>HW else H-.085
def pillow(name,w,d,h,mat,loc,rot=(0,0,0),parent=None,puff=2.6,corner=.10,n=26,seed=0,sag=0.):
    """cuscino con bordo cucito"""
    R=np.random.default_rng(seed); t=np.linspace(-1,1,n); U,V=np.meshgrid(t,t,indexing='ij'); e=np.clip((1-np.abs(U)**puff)*(1-np.abs(V)**puff),0,1)**.42
    nz=E.hnoise(U*1.0,V*1.0,1.1,seed,3)*.10; pin=1-corner*(U**2*V**2)
    X=U*w/2*(1-.05*(1-V**2)*0-.03*V**4)*pin; Y=V*d/2*(1-.03*U**4)*pin; top=e*h/2*(1+nz)-sag*np.exp(-(U**2+V**2)*3); bot=-e*h/2*(1+nz*.4)
    P=np.concatenate([np.stack([X,Y,top],-1).reshape(-1,3),np.stack([X,Y,bot],-1).reshape(-1,3)]); i=np.arange(n*n).reshape(n,n); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F2=(F[:,::-1]+n*n)
    o=mesh(name,P,np.concatenate([F,F2]).tolist(),[mat],parent=parent,smooth=True); o.location=loc; o.rotation_euler=rot
    s=o.modifiers.new('w','WELD'); s.merge_threshold=.0008; o.modifiers.new('s','SUBSURF').render_levels=1; return o
def cushion(name,x0,x1,y0,y1,z0,z1,mat,parent,crown=.025,r=.045,seed=0):
    """seduta imbottita: scatola smussata con bombatura e pieghe"""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=14,use_grid_fill=True); S=np.array([x1-x0,y1-y0,z1-z0]); C=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])
    co=np.array([v.co for v in bm.verts])*S; q=np.abs(co)-(S/2-r); inner=np.clip(np.abs(co),0,S/2-r)*np.sign(co); out=co-inner; ln=np.linalg.norm(out,axis=1); m=ln>1e-6; out[m]=out[m]/ln[m][:,None]*np.minimum(ln[m],r)[:,None]; p=inner+out
    u=np.clip(1-(2*co[:,0]/S[0])**2,0,1)*np.clip(1-(2*co[:,1]/S[1])**2,0,1); k=np.argsort(S)[0]
    if k==2: p[:,2]+=np.sign(co[:,2])*u*crown*(co[:,2]>0)
    elif k==1: u=np.clip(1-(2*co[:,0]/S[0])**2,0,1)*np.clip(1-(2*co[:,2]/S[2])**2,0,1); p[:,1]+=np.sign(co[:,1])*u*crown
    p+= (E.hnoise(p[:,0],p[:,1]+p[:,2],.45,seed,3)*.0035)[:,None]*np.sign(co)
    for v,a in zip(bm.verts,p+C): v.co=a
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=bpy.data.objects.new(name,me); link(o); o.parent=parent; return o
def curtain(name,p0,p1,z0,z1,mat,parent=None,folds=11,amp=.035,seed=0,open_=1.,wind=0.):
    """tenda a onde lungo p0->p1 (xy)"""
    R=np.random.default_rng(seed); p0=np.array(p0,float);p1=np.array(p1,float); d=p1-p0;L_=np.linalg.norm(d);u=d/L_;nn=np.array([-u[1],u[0]]); nu,nv=folds*16,24; s=np.linspace(0,1,nu); t=np.linspace(0,1,nv); V=[]
    ph=np.cumsum(R.uniform(.8,1.2,nu)); ph=ph/ph[-1]*folds*2*np.pi
    for j in range(nv):
        a=amp*(.55+.55*(1-t[j])); w=wind*(1-t[j])**2*np.sin(s*3.1+.4)
        off=a*np.sin(ph+.35*np.sin(t[j]*4+s*7))+w
        for i in range(nu):
            q=p0+u*(s[i]*L_+.012*math.sin(ph[i]*2))+nn*off[i]; V.append((q[0],q[1],z0+(z1-z0)*t[j]))
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    return mesh(name,V,F,[mat],parent=parent,smooth=True)
@cached
def sheer(name='tenda',col=(.86,.83,.77),op=.52):
    g=G(name); t=g.node('ShaderNodeBsdfTransparent'); tr=g.node('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(*col,1); df=g.node('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(*col,1)
    a=g.node('ShaderNodeMixShader'); a.inputs[0].default_value=.5; g.l.new(df.outputs[0],a.inputs[1]); g.l.new(tr.outputs[0],a.inputs[2]); lw=g.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35
    f=g.math('ADD',op,g.math('MULTIPLY',lw.outputs['Facing'],.45),clamp=True); b=g.node('ShaderNodeMixShader'); g.set(b.inputs[0],f); g.l.new(t.outputs[0],b.inputs[1]); g.l.new(a.outputs[0],b.inputs[2]); g.l.new(b.outputs[0],g.out.inputs[0]); return g.m
def cloth_over(name,x0,x1,y0,y1,z,drop,mat,parent,n=(70,70),seed=0,thick=.02,wr=.012,sides=(1,1,1,1)):
    """coperta drappeggiata: superficie sopra il letto con caduta ai lati e pieghe"""
    sx,sy=x1-x0,y1-y0; a=np.linspace(-drop*sides[0],sx+drop*sides[1],n[0]); b=np.linspace(-drop*sides[2],sy+drop*sides[3],n[1]); U,V=np.meshgrid(a,b,indexing='ij'); r=.05
    def fold(t,L):   # t lungo la stoffa -> (posizione, discesa)
        pos=np.clip(t,0,L); ex=np.where(t<0,-t,np.where(t>L,t-L,0)); sg=np.where(t<0,-1,np.where(t>L,1,0)); q=np.minimum(ex/(r*1.57),1); return pos+sg*r*np.sin(q*np.pi/2),r*(1-np.cos(q*np.pi/2))+np.maximum(ex-r*1.57,0),ex,sg
    X,dx,ex,sgx=fold(U,sx); Y,dy,ey,sgy=fold(V,sy); Z=z-np.maximum(dx,dy)
    w=E.hnoise(U,V*1.6,.55,seed,4)*wr+E.hnoise(U*2.2+V,V*.8-U,.40,seed+5,3)*wr*.7; Z=Z+np.where((ex<=0)&(ey<=0),w+.010,w*.3)
    X=X+sgx*np.where(ex>0,.022*np.sin(V*19+seed)*np.clip(ex/.2,0,1)+.012,0); Y=Y+sgy*np.where(ey>0,.026*np.sin(U*17+seed)*np.clip(ey/.2,0,1)+.012,0)
    P=np.stack([X+x0,Y+y0,Z],-1).reshape(-1,3); i=np.arange(n[0]*n[1]).reshape(n); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); o=mesh(name,P,F.tolist(),[mat],parent=parent,smooth=True)
    s=o.modifiers.new('so','SOLIDIFY'); s.thickness=thick; s.offset=-1; o.modifiers.new('ss','SUBSURF').render_levels=1; return o
def fmats():
    m=House(); m.lin=fabric('lino_avorio',(.74,.69,.60)); m.boucle=fabric('boucle',(.78,.73,.65),320,.98,.35,.9,.10); m.sab=fabric('sabbia',(.52,.42,.30)); m.oliva=fabric('oliva',(.20,.215,.125)); m.terra=fabric('terracotta',(.42,.19,.10)); m.graf=fabric('grafite',(.06,.062,.068)); m.bed=fabric('percalle',(.83,.81,.76),1100,.9,.15,.18,.05)
    m.oak=wood('rovere_a',(.60,.44,.27),(.49,.34,.19),(.34,.22,.115),rough=.42,knots=False,varia=.15); m.wal=wood('noce_a',(.27,.155,.085),(.18,.098,.052),(.09,.046,.025),rough=.4,knots=False,varia=.15)
    m.blk=powder('nero_op',(.012,.012,.013),.45); m.brass=simple('ottone',(.62,.42,.18),.3,1.); m.lac=paint('laccato',(.80,.785,.75),.32); m.mar=marble(); m.cer=simple('ceramica',(.84,.83,.80),.09,coat=.5); m.stone=limestone('gres',(.50,.46,.40),(.40,.36,.30),.5,False); m.ter=simple('cotto',(.45,.23,.13),.85,bump=.3,bscale=60); m.clay=simple('argilla',(.63,.56,.47),.9,bump=.35,bscale=45)
    m.steel=simple('inox',(.62,.61,.59),.28,1.); m.mirror=simple('specchio',(.92,.93,.93),.0,1.); m.rug=fabric('tappeto',(.66,.60,.50),260,1.,.3,1.2,.22); m.g=glass('vetro_int',(.94,.965,.955),1.,.0); m.door=paint('porta',(.77,.755,.72),.4)
    m.book=[simple(f'libro{i}',c,.7) for i,c in enumerate([(.55,.48,.38),(.12,.14,.13),(.35,.14,.08),(.72,.68,.6),(.18,.22,.16)])]
    return m
def vase(loc,m,parent,h=.26,branch=True,seed=1):
    lathe('vaso',[(0,0),(.055,0),(.085,.05),(.098,.12),(.080,.19),(.036,.235),(.034,h),(.028,h),(.028,.2)],m.clay,loc,parent)
    if branch:
        R=np.random.default_rng(seed); P=[];Rr=[];S=[]; 
        for i in range(9):
            a=R.uniform(0,6.28); sp=R.uniform(.15,.6); d=np.array([math.cos(a)*sp,math.sin(a)*sp,1.]); d/=np.linalg.norm(d); q=np.array(loc)+np.array([0,0,h-.02])
            for j in range(3): P.append(q+d*(.02+.2*j)); Rr.append(E.look_rot(d+R.normal(0,.16,3),R.uniform(-1,1))); S.append(R.uniform(.8,1.1))
        s=E.scatter('rami_vaso',P,Rr,S,R.integers(0,6,len(P)),E.src('twigs',E.olive_twigs)); s.parent=parent
def pendant(x,y,z,m,parent,zc,on,r=.17):
    lathe('paralume',[(.02,.16),(.05,.155),(r*.8,.09),(r,0),(r-.006,0),(r*.78,.085),(.045,.148)],m.blk,(x,y,z),parent); tube('cavo',[(x,y,z+.15),(x,y,zc)],.0025,m.blk,parent,seg=6)
    if on: lamp('bulbo',(x,y,z+.03),on,.05,parent)
LAMPS=[]
def lamp(name,loc,watt,size,parent=None,color=(1.,.72,.44),kind='POINT',rot=None,sx=None,sy=None,spot=None):
    d=bpy.data.lights.new(name,kind); d.energy=watt; d.color=color
    if kind=='AREA':
        d.shape='RECTANGLE'; d.size=sx; d.size_y=sy
    elif kind=='SPOT': d.spot_size=math.radians(spot or 60); d.spot_blend=.8; d.shadow_soft_size=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d); link(o); o.location=loc
    if rot: o.rotation_euler=rot
    if parent: o.parent=parent
    LAMPS.append((o,watt)); return o
def chair(m,x,y,rot,parent):
    p=empty('sedia',(x,y,Z0),parent,(0,0,rot)); mt=m.oak
    for (a,b,h) in ((-.19,-.18,.44),(.19,-.18,.44)): tube('g',[(a*1.12,b*1.15,0),(a,b,h)],[.011,.016],mt,p,12)
    for a in (-.19,.19): tube('g',[(a*1.12,.23,0),(a,.17,.42),(a*.98,.20,.62),(a*.92,.235,.74)],[.011,.016,.015,.013],mt,p,12)
    t=np.linspace(-1,1,17); tube('sch',[(s*.235,.255-.13*s*s*1.0,.735+.012*math.cos(s*1.5)) for s in t],[.016+.006*(1-abs(s)) for s in t],mt,p,12)
    cushion('sed',-.215,.215,-.205,.2,.42,.465,m.sab,p,.012,.02)
def sofa(m,x0,y0,w,d,parent,rot=0.):
    p=empty('divano',(x0,y0,Z0),parent,(0,0,rot)); c=m.boucle
    cushion('b',0,w,0,d,.10,.30,c,p,.0,.04); cushion('br1',0,.15,0,d,.10,.56,c,p,.01,.05,1); cushion('br2',w-.15,w,0,d,.10,.56,c,p,.01,.05,2); cushion('sc',0,w,0,.17,.10,.72,c,p,.01,.06,3)
    n=2; ww=(w-.30)/n
    for i in range(n):
        cushion('s',.15+i*ww+.004,.15+(i+1)*ww-.004,.16,d+.015,.29,.445,c,p,.030,.05,4+i); o=cushion('sb',-ww/2+.01,ww/2-.01,-.085,.085,0,.42,c,p,.035,.07,8+i); o.location=(.15+(i+.5)*ww,.245,.44); o.rotation_euler=(math.radians(-10),0,0)
    pillow('cu1',.48,.48,.17,m.terra,(.40,.40,.63),(math.radians(68),math.radians(8),math.radians(12)),p,seed=3); pillow('cu2',.44,.44,.16,m.lin,(w-.42,.41,.62),(math.radians(66),math.radians(-10),math.radians(-14)),p,seed=4); pillow('cu3',.52,.32,.13,m.oliva,(w-.62,.52,.57),(math.radians(58),0,math.radians(-4)),p,seed=5)
    for a in (.08,w-.08):
        for b in (.08,d-.08): cyl('pie',.014,.10,(a,b,0),m.blk,p,16)
    return p
def bed(m,w,l,parent,throw=None,head=True):
    """letto: testata in y=0, si estende verso +y"""
    th=throw or m.terra
    box('gir',-.03,w+.03,.04,l+.02,.10,.26,m.oak,parent,.012); cushion('mat',0,w,.06,l,.26,.47,m.bed,parent,.0,.05)
    if head: cushion('test',-.08,w+.08,-.02,.075,.12,1.02,m.sab,parent,.012,.035,7)
    cloth_over('piumone',.0,w,.62,l,.545,.26,m.bed,parent,seed=2,thick=.045,wr=.016,sides=(1,1,0,1)); cloth_over('risv',.0,w,.50,.80,.585,.22,m.bed,parent,(60,26),seed=9,thick=.02,wr=.007,sides=(1,1,.12,.12))
    cloth_over('plaid',.0,w,l-.62,l-.10,.590,.34,th,parent,(70,40),seed=5,thick=.012,wr=.012,sides=(1,1,.1,.1))
    n=2 if w>1.2 else 1
    for i in range(n):
        c=(i+.5)*w/n; pillow('g1',w/n-.10,.46,.19,m.bed,(c,.27,.60),(math.radians(24),0,0),parent,3.4,.06,seed=20+i); pillow('g2',w/n-.18,.40,.17,m.lin,(c+.02,.36,.70),(math.radians(42),0,math.radians(3 if i else -4)),parent,3.2,.07,seed=30+i)
    pillow('g3',.46,.28,.12,th,(w*.5,.56,.70),(math.radians(48),0,.05),parent,seed=41)
def bedside(m,x,y,parent,on,h=.42,rot=0.):
    p=empty('com',(x,y,Z0),parent,(0,0,rot)); cyl('com',.20,h,(0,0,0),m.oak,p,48,bevel=.006); lathe('lb',[(0,0),(.055,0),(.075,.05),(.07,.11),(.02,.15),(.012,.2)],m.clay,(-.05,0,h),p); lathe('lp',[(.085,.36),(.125,.20),(.122,.20),(.082,.36)],shade(),(-.05,0,h),p)
    box('lib',.0,.15,-.07,.05,h,h+.022,m.book[0],p,.002); box('lib2',.012,.14,-.06,.045,h+.022,h+.04,m.book[2],p,.002)
    if on: lamp('com_l',(-.05,0,h+.27),on,.05,p)
@cached
def shade():
    g=G('paralume'); t=g.node('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.85,.74,.58,1); d=g.node('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.82,.76,.66,1); a=g.node('ShaderNodeMixShader'); a.inputs[0].default_value=.6; g.l.new(d.outputs[0],a.inputs[1]); g.l.new(t.outputs[0],a.inputs[2]); g.l.new(a.outputs[0],g.out.inputs[0]); return g.m
YP0,YP1=-.685,-.605; XB0,XB1=2.58,2.66; BX0,BY1=3.54,.86
def shell(h,m,it,doors=(0,70),wing=True):
    w=h.M.int
    def wall(x0,x1,y0,y1,z0=Z0,z1=None,mat=w):
        ze=lambda y:min(ZW(y),H-.085)+.02; v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1 or ze(y0)),(x1,y0,z1 or ze(y0)),(x1,y1,z1 or ze(y1)),(x0,y1,z1 or ze(y1))]
        return mesh('part',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[mat],parent=it)
    zc=H-.085
    for a,b in ((.06,1.65),(2.45,2.75),(3.55,L-.08)): wall(a,b,YP0,YP1,z1=zc)
    for k,x0 in enumerate((1.65,2.75)):
        wall(x0,x0+.8,YP0,YP1,Z0+2.03,zc)
        for a,b in ((x0-.05,x0+.012),(x0+.788,x0+.85)): box('stip',a,b,YP0-.012,YP1+.012,Z0,Z0+2.08,m.door,it,.003)
        box('stip',x0-.05,x0+.85,YP0-.012,YP1+.012,Z0+2.018,Z0+2.08,m.door,it,.003)
        pv=empty('porta',(x0+.014+(.772 if k==0 else 0),(YP0+YP1)/2,Z0),it,(0,0,math.radians(doors[k] if k==0 else -doors[k]))); sg=-1 if k==0 else 1
        a,b=sorted((0,sg*.77)); box('anta',a,b,-.02,.02,.006,2.014,m.door,pv,.002)
        for s in (-1,1): tube('man',[(sg*.70,s*.02,1.0),(sg*.70,s*.06,1.0),(sg*.60,s*.06,1.0)],.008,m.blk,pv,12)
    # divisorio camere (segue il soffitto inclinato)
    if wing: mesh('part',[(XB0,YB,Z0),(XB1,YB,Z0),(XB1,-HW,Z0),(XB0,-HW,Z0),(XB0,YB,ZW(YB)),(XB1,YB,ZW(YB)),(XB1,-HW,ZW(-HW-.001)),(XB0,-HW,ZW(-HW-.001))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[w],parent=it); wall(XB0,XB1,-HW,YP0,z1=zc)
    # bagno
    wall(BX0,BX0+.08,YP1,-.52,z1=zc); wall(BX0,BX0+.08,.22,BY1,z1=zc); wall(BX0,BX0+.08,-.52,.22,Z0+2.03,zc); wall(BX0,L-.08,BY1-.08,BY1,z1=zc)
    box('anta_b',BX0+.022,BX0+.062,-.505,.205,Z0+.006,Z0+2.02,m.door,it,.002); 
    for a,b in ((-.565,-.505),(.205,.265)): box('stip',BX0-.012,BX0+.092,a,b,Z0,Z0+2.08,m.door,it,.003)
    box('stip',BX0-.012,BX0+.092,-.565,.265,Z0+2.02,Z0+2.08,m.door,it,.003); tube('man',[(BX0+.02,.14,Z0+1.),(BX0-.03,.14,Z0+1.),(BX0-.03,.04,Z0+1.)],.008,m.blk,it,12)
    # montanti neri del modulo (veri, visibili nelle foto)
    for s in (1,-1): box('trave',.05,L-.13,s*HW-.05,s*HW+.05,H-.20,H-.09,h.M.fr,it,.004)
    # battiscopa neri
    for a in (((.02,L-.08,YL-.012,YL),(.02,L-.08,YB,YB+.012)) if wing else ()): box('bs',a[0],a[1],a[2],a[3],Z0,Z0+.06,h.M.fr,it)
    for a in ((.06,1.60),(2.5,2.70),(3.6,L-.1)): box('bs',a[0],a[1],YP0-.01,YP0,Z0,Z0+.06,h.M.fr,it)
    for a in ((.06,1.60),(2.5,2.70)): box('bs',a[0],a[1],YP1,YP1+.01,Z0,Z0+.06,h.M.fr,it)
def kitchen(h,m,it,on):
    xb=L-.09; y0,y1=1.02,YL-.02
    box('kb',xb-.56,xb,y0,y1,Z0+.10,Z0+.86,m.blk,it); box('kp',xb-.50,xb,y0+.02,y1,Z0,Z0+.10,m.blk,it); n=4; dw=(y1-y0)/n
    for i in range(n):
        a,b=y0+i*dw+.002,y0+(i+1)*dw-.002
        if i==1:
            for (c,d) in ((.105,.36),(.364,.62),(.624,.835)): box('kf',xb-.582,xb-.56,a,b,Z0+c,Z0+d,m.oak,it,.002)
        else: box('kf',xb-.582,xb-.56,a,b,Z0+.105,Z0+.835,m.oak,it,.002)
    box('kt',xb-.61,xb,y0-.02,y1,Z0+.86,Z0+.88,m.mar,it,.003); box('ksp',xb-.014,xb,y0,y1,Z0+.88,Z0+1.36,m.mar,it)
    box('lv',xb-.47,xb-.13,2.02,2.52,Z0+.8805,Z0+.8815,simple('lav_s',(.03,.03,.03),.35,.6),it); tube('rub',[(xb-.09,2.27,Z0+.88),(xb-.09,2.27,Z0+1.16),(xb-.10,2.27,Z0+1.20),(xb-.14,2.27,Z0+1.22),(xb-.25,2.27,Z0+1.22),(xb-.28,2.27,Z0+1.20),(xb-.285,2.27,Z0+1.16)],.011,m.blk,it,14)
    box('pc',xb-.52,xb-.09,1.22,1.76,Z0+.88,Z0+.8845,simple('vetroc',(.008,.008,.009),.06,coat=1.),it,.002)
    box('ps',xb-.32,xb,1.04,1.66,Z0+1.40,Z0+1.94,m.lac,it,.003); box('ps2',xb-.32,xb,2.62,y1,Z0+1.40,Z0+1.94,m.lac,it,.003)
    if on: lamp('led_k',(xb-.16,1.35,Z0+1.39),on*.5,.02,it,kind='AREA',sx=.03,sy=.58); lamp('led_k2',(xb-.16,2.85,Z0+1.39),on*.4,.02,it,kind='AREA',sx=.03,sy=.4)
    box('tagl',xb-.10,xb-.075,1.80,2.02,Z0+.885,Z0+1.22,m.wal,it,.004).rotation_euler=(0,0,0); vase((xb-.22,2.80,Z0+.88),m,it,.24,True,5); lathe('ciot',[(0,.0),(.05,0),(.10,.045),(.115,.07),(.108,.07),(.09,.045),(.0,.012)],m.clay,(xb-.33,2.62,Z0+.88),it)
    for i in range(4):
        s=lathe('limone',[(0,-.034),(.012,-.03),(.026,-.012),(.028,.006),(.02,.024),(.006,.034),(0,.036)],simple('limone',(.80,.58,.05),.45,bump=.2,bscale=300),(xb-.33+.035*math.cos(i*1.57),2.62+.035*math.sin(i*1.57),Z0+.945),it,20); s.rotation_euler=(1.2,i,0)
def bathroom(h,m,it,on):
    xb=L-.10; zc=H-.085; yv=BY1-.08
    box('bw',xb-.012,xb,YP1,yv,Z0,zc,m.mar,it); box('bw',BX0+.08,xb,YP1,YP1+.012,Z0,zc,m.mar,it); box('bw',BX0+.08,xb,yv-.012,yv,Z0,zc,m.mar,it)
    box('pia',xb-.86,xb-.012,YP1+.012,yv-.012,Z0,Z0+.035,m.stone,it,.006); box('vd',xb-.87,xb-.862,YP1+.012,YP1+.86,Z0+.035,Z0+2.0,m.g,it)
    box('vdp',xb-.874,xb-.858,YP1+.012,YP1+.86,Z0+2.0,Z0+2.012,m.blk,it)
    tube('ast',[(xb-.05,.12,Z0+.95),(xb-.05,.12,Z0+2.05),(xb-.08,.12,Z0+2.09),(xb-.32,.12,Z0+2.09)],.010,m.blk,it,14); cyl('sof',.115,.012,(xb-.33,.12,Z0+2.065),m.blk,it,48); cyl('mix',.022,.05,(xb-.075,.12,Z0+1.08),m.blk,it,24,rot=(0,math.pi/2,0)); box('mix2',xb-.10,xb-.012,.0,.24,Z0+1.05,Z0+1.085,m.blk,it,.006)
    box('mob',3.72,4.40,yv-.45,yv-.012,Z0+.42,Z0+.78,m.oak,it,.004); box('mob2',3.715,4.405,yv-.453,yv-.012,Z0+.597,Z0+.603,m.blk,it); box('top',3.71,4.41,yv-.46,yv-.012,Z0+.78,Z0+.80,m.mar,it,.003); lathe('bac',[(0,.012),(.14,.02),(.185,.07),(.195,.12),(.188,.12),(.17,.07),(.0,.03)],m.cer,(4.06,yv-.24,Z0+.80),it)
    tube('rb',[(4.06,yv-.012,Z0+1.02),(4.06,yv-.16,Z0+1.02),(4.06,yv-.165,Z0+1.0)],.010,m.blk,it,14); s=cyl('spe',.31,.008,(4.06,yv-.036,Z0+1.52),m.mirror,it,96,rot=(math.pi/2,0,0)); s2=cyl('spr',.325,.02,(4.06,yv-.014,Z0+1.52),m.blk,it,96,rot=(math.pi/2,0,0))
    if on: lamp('spl',(4.06,yv-.06,Z0+1.95),on*.5,.05,it); 
    cushion('wc',4.55,4.90,yv-.52,yv-.16,Z0+.12,Z0+.42,m.cer,it,.0,.12); cushion('wcs',4.545,4.905,yv-.525,yv-.16,Z0+.415,Z0+.445,m.cer,it,.0,.014); box('wct',4.54,4.91,yv-.17,yv-.012,Z0,Z0+1.0,m.lac,it,.004); box('wcp',4.68,4.77,yv-.176,yv-.17,Z0+.86,Z0+.92,m.blk,it,.002)
    pillow('asc',.40,.12,.05,m.lin,(3.92,yv-.12,Z0+.62),(0,0,0),it); 
def furnish(h,on=1.,curt=True,doors=(0,70)):
    """on: intensità luci interne (0 = spente)"""
    m=fmats(); it=h.it=empty('arredo',parent=h.root); shell(h,m,it,doors); kitchen(h,m,it,9*on); bathroom(h,m,it,14*on)
    # soggiorno (ala +y davanti)
    p=sofa(m,2.62,YL-.06,1.95,.86,it,math.pi); p.location=(2.72,YL-.04,Z0)
    o=box('tapp',.55,2.95,1.28,2.95,Z0,Z0+.014,m.rug,it,.006)
    cyl('tav',.36,.022,(1.62,1.78,Z0+.33),m.wal,it,72,bevel=.006)
    for a in range(3): t=a*2.09+.4; tube('tg',[(1.62+.27*math.cos(t),1.78+.27*math.sin(t),Z0),(1.62+.19*math.cos(t),1.78+.19*math.sin(t),Z0+.33)],[.012,.016],m.wal,it,12)
    vase((1.70,1.86,Z0+.352),m,it,.24,True,2); box('l1',1.40,1.60,1.62,1.77,Z0+.352,Z0+.374,m.book[1],it,.002); box('l2',1.42,1.60,1.63,1.77,Z0+.374,Z0+.392,m.book[3],it,.002)
    # tavolo pranzo
    cx,cy=3.95,2.02; cyl('tp',.44,.026,(cx,cy,Z0+.715),m.oak,it,96,bevel=.008); lathe('tb',[(0,0),(.24,0),(.245,.012),(.06,.03),(.04,.10),(.035,.6),(.07,.715)],m.blk,(cx,cy,Z0),it)
    for a in (.35,1.92,3.49,5.06): chair(m,cx+.60*math.cos(a),cy+.60*math.sin(a),a-math.pi/2,it)
    lathe('ct',[(0,0),(.06,0),(.13,.05),(.15,.085),(.143,.085),(.12,.05),(0,.015)],m.clay,(cx,cy,Z0+.741),it); pendant(cx,cy,Z0+1.42,m,it,ZW(cy)+.02,16*on)
    # lampada da terra ad arco e pianta
    lathe('lt',[(0,0),(.13,0),(.135,.012),(.014,.022),(.010,1.38)],m.blk,(.42,2.86,Z0),it); lathe('ltp',[(.12,.30),(.19,0),(.187,0),(.117,.30)],shade(),(.42,2.86,Z0+1.30),it)
    if on: lamp('lt_l',(.42,2.86,Z0+1.42),20*on,.06,it)
    lathe('vp',[(0,0),(.13,0),(.17,.10),(.185,.30),(.178,.30),(.16,.27),(0,.27)],m.clay,(3.10,2.88,Z0),it); R=np.random.default_rng(7); P=[];Q=[];S=[]
    # olivo da interno
    tube('ol',[(3.10,2.88,Z0+.25),(3.12,2.87,Z0+.6),(3.08,2.89,Z0+.95),(3.10,2.88,Z0+1.2)],[.018,.015,.012,.007],bark('bark_ulivo','willow',(.80,.76,.69),1.1),it)
    for i in range(85):
        a=R.uniform(0,6.28); z=R.uniform(.72,1.42); r=R.uniform(0,.20)*(1-abs(z-1.05)*.9); P.append((3.10+r*math.cos(a),2.88+r*math.sin(a)*.8,Z0+z)); d=(math.cos(a),math.sin(a),R.uniform(-.1,.9)); Q.append(E.look_rot(d,R.uniform(-1,1))); S.append(R.uniform(.55,.85))
    E.scatter('olivo_int',P,Q,S,R.integers(0,6,85),E.src('twigs',E.olive_twigs)).parent=it
    # quadro
    box('qd',2.02,2.40,YP1+.001,YP1+.02,Z0+1.2,Z0+1.7,m.oak,it,.002) if False else None
    # camera matrimoniale (dietro): testata sul fondo
    pb=empty('mbed',(L-.10,-2.78,Z0),it,(0,0,math.radians(90))); bed(m,1.55,2.0,pb,m.terra)
    bedside(m,L-.33,-.98,it,8*on,rot=math.pi); pendant(L-.35,-2.98,Z0+.95,m,it,ZW(-2.98)+.02,7*on,.09)
    box('arm',XB1,XB1+.56,YB+.01,-1.95,Z0,Z0+1.98,m.lac,it,.003); box('arm2',XB1+.56,XB1+.565,-2.52,-2.516,Z0+.02,Z0+1.96,m.blk,it)
    for y in (-2.56,-2.47): box('arh',XB1+.56,XB1+.578,y-.006,y+.006,Z0+.85,Z0+1.15,m.blk,it,.002)
    box('tapp2',3.55,4.15,-2.95,-1.0,Z0,Z0+.014,m.rug,it,.006)
    # seconda camera / studio (davanti)
    ps=empty('sbed',(.95,YB+.03,Z0),it,(0,0,0)); bed(m,1.35,1.62,ps,m.oliva) if False else None
    ps=empty('sbed',(XB0-.01,-2.80,Z0),it,(0,0,math.radians(90))); bed(m,1.25,1.92,ps,m.oliva); bedside(m,XB0-.24,-1.28,it,8*on,rot=math.pi)
    # soffitto: faretti a filo
    if on:
        for (x,y) in ((1.6,2.1),(1.2,-2.1),(4.35,-2.0),(1.2,.1),(2.9,.1),(4.6,.12)):
            z=ZW(y)-.012; lathe('fa',[(0,.004),(.10,.004),(.108,.0),(.112,.010)],emit('plaf',(1.,.80,.56),7*on),(x,y,z-.004),it,48); lamp('pl',(x,y,z-.03),(15 if y>1 else 10)*on,.10,it,(1.,.76,.50),'AREA',None,.2,.2)
    if curt:
        s=sheer(); zt=lambda y:ZW(y)-.03
        # tende di lino alle vetrate frontali
        curtain('t1',(.17,YL-.06),(.17,YL-.50),Z0+.012,zt(YL-.3),s,it,9,.030,1); curtain('t2',(.17,HW+.52),(.17,HW+.08),Z0+.012,zt(YL-.4),s,it,9,.030,2)
        curtain('t3',(.17,YB+.06),(.17,YB+.62),Z0+.012,zt(YL-.3),s,it,11,.030,3); curtain('t4',(.17,-HW-.75),(.17,-HW-.05),Z0+.012,zt(YL-.4),s,it,13,.030,4)
        tube('bin',[(.17,YL-.02,ZW(YL)-.02),(.17,HW+.05,ZW(HW+.05)-.02)],.008,m.blk,it,8); tube('bin',[(.17,YB+.02,ZW(YB)-.02),(.17,-HW-.05,ZW(HW+.05)-.02)],.008,m.blk,it,8)
    return m
