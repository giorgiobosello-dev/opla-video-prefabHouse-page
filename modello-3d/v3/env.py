"""Ambientazioni: uliveto, mare, montagna, giardino. Tutto geometria/procedurale o CC0/MIT."""
from core import *
rng=np.random.default_rng(5)
SRC={}
def src(name,builder):
    if name not in SRC:
        c=lib(name); 
        for o in builder():
            for cc in list(o.users_collection): cc.objects.unlink(o)
            c.objects.link(o)
        SRC[name]=c
    return SRC[name]
def grid_leaf(l,w,curl=.12,fold=.18,n=4):
    """foglia lanceolata lungo x, normale z; ritorna vert (2n+n.. ) come strisce"""
    xs=np.linspace(0,l,n+1); wd=w*np.sin(np.pi*np.clip((xs/l)*.93+.05,0,1))**.75; V=[];F=[]
    for i,x in enumerate(xs):
        z=-curl*l*(x/l)**2
        V+=[(x,-wd[i]/2,z+fold*wd[i]),(x,0,z),(x,wd[i]/2,z+fold*wd[i])]
    for i in range(n):
        a=i*3; F+=[(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)]
    return np.array(V),F
def rotm(e): return np.array(Euler(e).to_matrix())
def bake(name,parts,mats,smooth=True):
    """parts: lista (V,F,midx,rnd)"""
    VV=[];FF=[];MI=[];RR=[];b=0
    for V,F,mi,r in parts:
        VV.append(V); FF+=[tuple(i+b for i in f) for f in F]; MI+=[mi]*len(F); RR+=[r]*len(F); b+=len(V)
    o=mesh(name,np.concatenate(VV),FF,mats,MI,rnd=RR,smooth=smooth); return o
def stick(p,q,r0,r1,seg=5):
    p,q=np.array(p,float),np.array(q,float); d=q-p; d/=np.linalg.norm(d)+1e-9
    a=np.cross(d,[0,0,1]) if abs(d[2])<.9 else np.cross(d,[1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a)
    t=np.arange(seg)*2*np.pi/seg; ring=np.cos(t)[:,None]*a+np.sin(t)[:,None]*b
    V=np.concatenate([p+ring*r0,q+ring*r1]); F=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]
    return V,F
# ----------------------------------------------------------------- ulivo
def olive_twigs():
    m=leafmat('ulivo_foglia',(.085,.105,.048),(.30,.325,.235),.22,.38); mb=simple('ramoscello',(.20,.165,.115),.85); R=np.random.default_rng(11); out=[]
    for k in range(6):
        parts=[]; L=.34; n=26; pts=[]; bend=R.uniform(-.25,.1)
        P=lambda t:np.array([L*t,.03*math.sin(3*t+k),bend*L*t*t])
        for i in range(6): parts.append((*stick(P(i/6),P((i+1)/6),.0028*(1-.6*i/6),.0028*(1-.6*(i+1)/6),4),1,.5))
        # rametti laterali
        subs=[(0.,None)]+[(R.uniform(.15,.6),R.uniform(-1,1)*.9) for _ in range(3)]
        for st,ang in subs:
            for i in range(n if ang is None else 11):
                if ang is None: p=P((i+1)/n); d0=0; 
                else:
                    t=(i+1)/11; dd=np.array([math.cos(ang),math.sin(ang),.1]); p=P(st)+dd*.17*t; d0=ang
                side=1 if i%2 else -1
                lv,lf=grid_leaf(R.uniform(.042,.066),R.uniform(.009,.0135),R.uniform(-.1,.25))
                e=(R.uniform(-1.2,1.2),R.uniform(-.6,.35),d0+side*R.uniform(.5,1.05)); parts.append((lv@rotm(e).T+p,lf,0,R.random()))
        out.append(bake(f'twig{k}',parts,[m,mb]))
    return out
def tree_skeleton(R,levels,trunk_h,trunk_r,spread,nlimb=4,gn=.35,up=.25,droop=0.):
    """rami come polilinee (pts,rad). ritorna rami, punte(pos,dir)"""
    br=[];tips=[]
    def grow(p,d,l,r,lev):
        n=7; pts=[p.copy()]; rad=[r]; dd=d.copy()
        for i in range(n):
            dd=dd+R.normal(0,gn*.5,3)*(1 if lev else .6)+np.array([0,0,up*(.5 if lev<2 else .15)-droop*lev*.1]); dd/=np.linalg.norm(dd)
            p=p+dd*l/n; pts.append(p.copy()); rad.append(r*(1-(i+1)/n*.55))
            if lev>=levels-1 and i>=1: tips.append((p.copy(),dd.copy(),lev))
        br.append((np.array(pts),np.array(rad),lev))
        if lev<levels:
            k=[nlimb,4,4,3][min(lev,3)]
            for j in range(k):
                i=R.integers(3 if lev else n-1,n+1); q=pts[i]
                a=R.uniform(0,2*np.pi) if lev else 2*np.pi*(j+R.uniform(-.25,.25))/k
                e=np.array([math.cos(a),math.sin(a),0]); nd=dd*(.55 if lev else .5)+e*spread*(1 if lev else .95); nd/=np.linalg.norm(nd)
                grow(q,nd,l*R.uniform(.62,.85) if lev else l*R.uniform(.75,1.05),rad[i]*R.uniform(.55,.72),lev+1)
    grow(np.zeros(3),np.array([R.uniform(-.15,.15),R.uniform(-.15,.15),1.]),trunk_h,trunk_r,0)
    return br,tips
def olive(name,loc,seed=1,scale=1.,rotz=0.,twigs=2600,age=1.):
    R=np.random.default_rng(seed); root=empty(name,loc,rot=(0,0,rotz),scale=(scale,)*3); mb=bark('bark_ulivo','willow',(.80,.76,.69),1.1)
    th=R.uniform(1.05,1.35); tr=.21*age
    br,tips=tree_skeleton(R,3,th,tr,.95,nlimb=4,gn=.42,up=.22)
    # tronco nodoso: sezione lobata e contorta
    pts,rad,_=br[0]; nz=70; seg=72; t=np.linspace(0,1,nz); P=np.stack([np.interp(t,np.linspace(0,1,len(pts)),pts[:,i]) for i in range(3)],1)
    P=np.apply_along_axis(lambda x:np.convolve(np.pad(x,6,'edge'),np.ones(13)/13,'valid'),0,P); rr=np.interp(t,np.linspace(0,1,len(rad)),rad)
    ph=R.uniform(0,6.28,8); V=[];UV=[];F=[]
    for i in range(nz):
        z=t[i]; flare=1+1.05*math.exp(-z*7)+.30*max(0,z-.72)/.28
        for k in range(seg):
            a=2*np.pi*k/seg; tw=a+z*2.1
            f=1+.20*math.cos(3*tw+ph[0])+.13*math.cos(5*tw-1.4*z*3+ph[1])+.07*math.cos(9*tw+4*z+ph[2])+.045*math.cos(17*tw+9*z+ph[3])+.10*math.sin(7*z+2*a+ph[4])
            f+= -.16*max(0,math.cos(2*tw+3*z+ph[5]))**6
            r=rr[i]*flare*f; V.append((P[i,0]+r*math.cos(a),P[i,1]+r*math.sin(a),P[i,2]-(.06 if i==0 else 0)))
    for i in range(nz-1):
        for k in range(seg):
            F.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k)); UV+=[(k/seg*2,t[i]*th*1.5),((k+1)/seg*2,t[i]*th*1.5),((k+1)/seg*2,t[i+1]*th*1.5),(k/seg*2,t[i+1]*th*1.5)]
    o=mesh(name+'_tronco',V,F,[mb],parent=root,uvs=UV,smooth=True)
    d=o.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('tb','CLOUDS'); tx.noise_scale=.07; tx.noise_depth=4; d.texture=tx; d.strength=.035
    branches_mesh(name+'_rami',br[1:],mb,root)
    tips=[(p,d) for p,d,l in tips]; n=len(tips); idx=R.integers(0,n,twigs); pos=[];rot=[];sc=[]
    c=np.mean([p for p,_ in tips],0)
    for i in idx:
        p,d=tips[i]; q=p+R.normal(0,.10,3); out=(q-c); out/=np.linalg.norm(out)+1e-6
        dr=d*.5+out*.75+R.normal(0,.42,3)+np.array([0,0,-.28]); pos.append(q); rot.append(look_rot(dr,R.uniform(-.8,.8))); sc.append(R.uniform(.75,1.35))
    s=scatter(name+'_f',pos,rot,sc,R.integers(0,6,twigs),src('twigs',olive_twigs)); s.parent=root
    return root
def branches_mesh(name,br,mat,root):
    V=[];F=[];UV=[];b=0
    for pts,rad,lev in br:
        seg=[12,10,7,5][min(lev,3)]; n=len(pts); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        N=np.cross(T[0],[0.3,.2,1]); N/=np.linalg.norm(N)+1e-9; L=0
        for i in range(n):
            N=N-T[i]*np.dot(N,T[i]); N/=np.linalg.norm(N)+1e-9; B=np.cross(T[i],N)
            for k in range(seg): a=2*np.pi*k/seg; V.append(pts[i]+rad[i]*(math.cos(a)*N+math.sin(a)*B))
        for i in range(n-1):
            for k in range(seg):
                F.append((b+i*seg+k,b+i*seg+(k+1)%seg,b+(i+1)*seg+(k+1)%seg,b+(i+1)*seg+k)); w=max(.3,rad[i]*6)
                UV+=[(k/seg*w,i*.25),((k+1)/seg*w,i*.25),((k+1)/seg*w,(i+1)*.25),(k/seg*w,(i+1)*.25)]
        b+=n*seg
    o=mesh(name,V,F,[mat],parent=root,uvs=UV,smooth=True); return o
# ----------------------------------------------------------------- erbe e arbusti
def blade(l,w,bend,seg=5):
    t=np.linspace(0,1,seg+1); ang=bend*t; dz=np.cumsum(np.cos(ang))/(seg+1)*l; dx=np.cumsum(np.sin(ang))/(seg+1)*l; dz-=dz[0]; dx-=dx[0]; ww=w*(1-t**1.6)+.0004; V=[]
    for i in range(seg+1): V+=[(dx[i],-ww[i]/2,dz[i]),(dx[i],ww[i]/2,dz[i])]
    return np.array(V),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)]
def tufts(kind):
    def f():
        R=np.random.default_rng(hash(kind)%999); out=[]
        C={'secca':((.40,.31,.145),(.46,.37,.19),.4),'verde':((.095,.135,.035),(.13,.18,.05),.35),'prato':((.085,.135,.030),(.115,.17,.045),.4),'stipa':((.42,.35,.20),(.5,.43,.27),.45)}[kind]
        m=leafmat('erba_'+kind,C[0],C[1],C[2],.55)
        for k in range(5):
            P=[]; n={'secca':38,'verde':42,'prato':60,'stipa':190}[kind]
            for i in range(n):
                if kind=='prato': l,w,b,s=R.uniform(.025,.055),.0028,R.uniform(.1,1.0),.055
                elif kind=='stipa': l,w,b,s=R.uniform(.35,.75),.0026,R.uniform(.35,1.7),.05
                else: l,w,b,s=R.uniform(.05,.24),.0032,R.uniform(.1,1.3),.06
                V,F=blade(l,w,b,7 if kind=='stipa' else 4); a=R.uniform(0,6.28); V=V@rotm((R.normal(0,.12),R.normal(0,.12),a)).T; V[:,:2]+=R.normal(0,s,2)
                P.append((V,F,0,R.random()))
            out.append(bake(f'{kind}{k}',P,[m]))
        return out
    return f
def lavender():
    R=np.random.default_rng(8); out=[]; mg=leafmat('lav_foglia',(.17,.20,.125),(.24,.27,.19),.2,.6); mf=leafmat('lav_fiore',(.155,.085,.30),(.2,.12,.36),.25,.7)
    for k in range(4):
        P=[]
        for i in range(210):
            a=R.uniform(0,6.28); sp=R.uniform(0,.75); l=R.uniform(.22,.40); d=np.array([math.cos(a)*math.sin(sp),math.sin(a)*math.sin(sp),math.cos(sp)]); b=np.array([math.cos(a),math.sin(a),0])*R.uniform(0,.09)
            q=b+d*l; P.append((*stick(b,q,.0013,.0010,3),0,R.random()))
            for j in range(5):
                V,F=blade(R.uniform(.03,.055),.0035,.5,2); t=R.uniform(.05,.6); P.append((V@rotm((R.uniform(-1,1),R.uniform(-.2,1.1),R.uniform(0,6.28))).T+b+d*l*t,F,0,R.random()))
            if R.random()<.78:
                for j in range(9):
                    V,F=blade(.012,.007,.6,1); P.append((V@rotm((R.uniform(-.6,.6),R.uniform(.3,1.0),j*2.4)).T+q+d*(j*.0058-.012),F,1,R.random()))
        out.append(bake(f'lav{k}',P,[mg,mf]))
    return out
def rosemary():
    R=np.random.default_rng(9); out=[]; m=leafmat('rosm',(.050,.075,.034),(.17,.19,.13),.2,.45); mb=simple('rosm_b',(.19,.14,.09),.9)
    for k in range(3):
        P=[]
        for i in range(120):
            a=R.uniform(0,6.28); sp=abs(R.normal(0,.65)); l=R.uniform(.25,.48); d=np.array([math.cos(a)*math.sin(sp),math.sin(a)*math.sin(sp),math.cos(sp)]); b=np.array([math.cos(a),math.sin(a),0])*R.uniform(0,.10)
            P.append((*stick(b,b+d*l,.0025,.0012,3),1,.5))
            for j in range(34):
                V,F=blade(R.uniform(.018,.030),.0030,.4,1); t=.2+.8*j/34; P.append((V@rotm((R.uniform(-1.2,1.2),R.uniform(0,1.3),R.uniform(0,6.28))).T+b+d*l*t,F,0,R.random()))
        out.append(bake(f'ros{k}',P,[m,mb]))
    return out
def agave_src():
    R=np.random.default_rng(4); out=[]; g=G('agave'); uv=g.tc(); n=g.noise(uv,9,4); g.bsdf(color=g.ramp(n,[(.3,(.115,.165,.125)),(.7,(.20,.265,.205))]),rough=.45); m=g.m
    for k in range(2):
        P=[]
        for i in range(34):
            a=i*2.39996; e=1.35-i/34*1.25; L=R.uniform(.55,.75)*(.75+.25*math.sin(math.pi*i/34)); w=.115; ns=9; V=[]
            t=np.linspace(0,1,ns+1); wd=w*np.sin(np.pi*np.clip(t*.72+.24,0,1))**.8*(1-t**7); 
            for j in range(ns+1):
                x=L*t[j]; z=.12*L*t[j]**2; V+=[(x,-wd[j]/2,z+wd[j]*.28),(x,-wd[j]*.25,z+.05*wd[j]),(x,0,z),(x,wd[j]*.25,z+.05*wd[j]),(x,wd[j]/2,z+wd[j]*.28)]
                V+=[(x,0,z-.035*(1-t[j]))]
            V=np.array(V); F=[]
            for j in range(ns):
                A=j*6;B=A+6
                for c in range(4): F.append((A+c,B+c,B+c+1,A+c+1))
                F+=[(A+0,A+5,B+5,B+0),(A+5,A+4,B+4,B+5)]
            P.append((V@rotm((0,-(math.pi/2-e),0)).T@rotm((0,0,a)).T,F,0,R.random()))
        out.append(bake(f'agave{k}',P,[m]))
    return out
def stones(kind='muro'):
    def f():
        out=[]; R=np.random.default_rng(21); m=limestone('sasso_'+kind,(.52,.47,.385),(.34,.30,.24),.85)
        for k in range(12):
            import bmesh
            bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
            ph=R.uniform(0,9,9); pl=[(R.normal(0,1,3),R.uniform(.40,.52)) for _ in range(9)]
            for v in bm.verts:
                c=np.array(v.co); c=c/ (np.linalg.norm(c*2,ord=9)+1e-9)
                for nn,dd in pl:
                    nn=nn/np.linalg.norm(nn); s=np.dot(c,nn)-dd*.95
                    if s>0: c=c-nn*s*.85
                c+=.018*np.sin(c[[1,2,0]]*14+ph[:3])+.010*np.sin(c[[2,0,1]]*31+ph[3:6]); v.co=c
            me=bpy.data.meshes.new(f'sasso{k}'); bm.to_mesh(me); bm.free(); me.materials.append(m); a=me.attributes.new('rnd','FLOAT','FACE'); a.data.foreach_set('value',np.full(len(me.polygons),R.random(),np.float32))
            me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=bpy.data.objects.new(f'sasso{k}',me); link(o)
            s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=1; out.append(o)
        return out
    return f
def scale3_instances(name,items,srcname,builder):
    """istanze con scala non uniforme: oggetti linkati (per i muretti)"""
    c=src(srcname,builder); obs=list(c.objects)
    for (p,e,s,i) in items:
        o=bpy.data.objects.new(name,obs[i%len(obs)].data); link(o); o.location=p; o.rotation_euler=e; o.scale=s
def drywall(p0,p1,h=.85,th=.45,seed=0):
    R=np.random.default_rng(seed); p0=np.array(p0,float); p1=np.array(p1,float); d=p1-p0; L=np.linalg.norm(d[:2]); u=d/np.linalg.norm(d); ang=math.atan2(u[1],u[0]); nrm=np.array([-u[1],u[0],0]); it=[]; z=0.
    while z<h:
        rh=R.uniform(.10,.19) if z<h-.12 else R.uniform(.07,.10)
        for side in (-1,1):
            x=-R.uniform(0,.2)
            while x<L:
                w=R.uniform(.16,.42) if z<h-.12 else R.uniform(.3,.55); dep=th*(.62 if z<h-.12 else 1.0)*R.uniform(.9,1.1)
                p=p0+u*(x+w/2)+nrm*side*(th*.23 if z<h-.12 else 0)+np.array([0,0,z+rh/2+R.normal(0,.006)])
                it.append((p,(R.normal(0,.05)+ (math.pi if R.random()<.5 else 0),R.normal(0,.05),ang+R.normal(0,.05)),(w*1.13,dep*1.1,rh*1.17),int(R.integers(0,12)))); x+=w
            if z>=h-.12: break
        z+=rh
    scale3_instances('muro',it,'sassi',stones())
    # nucleo scuro
    b=box('nucleo',0,L,-th*.28,th*.28,0,h*.9,simple('terra_s',(.05,.04,.03),1.)); b.location=p0; b.rotation_euler=(0,0,ang)
def paving(x0,x1,y0,y1,z=0.0,tw=.9,tl=1.35,mat=None,seed=0,gap=.007,hole=None,th=.03):
    rs=random.Random(seed); V=[];F=[];UV=[];R=[]; mat=mat or limestone(); y=y0; k=0
    while y<y1-.02:
        yb=min(y+tw,y1); x=x0-(tl*.5 if k%2 else 0)
        while x<x1-.01:
            a,b=max(x,x0),min(x+tl,x1); x+=tl
            if b-a<.06: continue
            if hole and a>hole[0] and b<hole[1] and y>hole[2] and yb<hole[3]: continue
            r=rs.random(); dz=rs.uniform(-.0012,.0012); g=gap/2; c=.0035; n=len(V); A,B,C,D=a+g,b-g,y+g,yb-g
            V+=[(A,C,z-th),(B,C,z-th),(B,D,z-th),(A,D,z-th),(A,C,z-c+dz),(B,C,z-c+dz),(B,D,z-c+dz),(A,D,z-c+dz),(A+c,C+c,z+dz),(B-c,C+c,z+dz),(B-c,D-c,z+dz),(A+c,D-c,z+dz)]
            F.append((n+8,n+9,n+10,n+11)); R.append(r)
            for i in range(4):
                j=(i+1)%4; F+=[(n+i,n+j,n+4+j,n+4+i),(n+4+i,n+4+j,n+8+j,n+8+i)]; R+=[r,r]
        y=yb;k+=1
    mesh('lastre',V,F,[mat],rnd=R); box('fuga',x0,x1,y0,y1,z-th-.05,z-.009,simple('fuga',(.16,.135,.10),.95))
def decking(x0,x1,y0,y1,z,mat=None,w=.14,along='y',seed=0):
    rs=random.Random(seed); V=[];F=[];UV=[];R=[]; mat=mat or wood('decking',(.42,.27,.155),(.31,.19,.105),(.17,.10,.055),rough=.6)
    a0,a1,b0,b1=(x0,x1,y0,y1) if along=='y' else (y0,y1,x0,x1); a=a0
    while a<a1-.02:
        js=[b0,b0+(b1-b0)*rs.uniform(.3,.7),b1] if b1-b0>3.5 else [b0,b1]
        for p,q in zip(js[:-1],js[1:]):
            r=rs.random(); c=.003; A,B,C,D=a+.003,min(a+w,a1)-.003,p+.002,q-.002; n=len(V)
            vv=[(A,C,z-.025),(B,C,z-.025),(B,D,z-.025),(A,D,z-.025),(A,C,z-c),(B,C,z-c),(B,D,z-c),(A,D,z-c),(A+c,C+c,z),(B-c,C+c,z),(B-c,D-c,z),(A+c,D-c,z)]
            V+= vv if along=='y' else [(v,u,t) for u,v,t in vv]
            fs=[(8,9,10,11)]+[f for i in range(4) for f in ((i,(i+1)%4,4+(i+1)%4,4+i),(4+i,4+(i+1)%4,8+(i+1)%4,8+i))]
            for f in fs: F.append(tuple(n+i for i in f)); R.append(r); UV+=[(vv[i][1],vv[i][0]) for i in f]
        a+=w
    o=mesh('deck',V,F,[mat],rnd=R,uvs=UV)
    if along!='y': 
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    box('deck_b',x0+.02,x1-.02,y0+.02,y1-.02,z-.2,z-.026,simple('deckb',(.02,.016,.012),.95))
# ----------------------------------------------------------------- terreno
def hnoise(x,y,sc,seed=0,oct=4):
    """rumore liscio veloce"""
    R=np.random.default_rng(seed); x=np.asarray(x,float); y=np.asarray(y,float); z=np.zeros(np.broadcast(x,y).shape); a=1.
    for o in range(oct):
        for _ in range(4):
            th=R.uniform(0,6.28); ph=R.uniform(0,6.28,2); k=2**o/sc; z+=a*np.sin((x*math.cos(th)+y*math.sin(th))*k*6.28+ph[0]+1.3*np.sin((x*math.sin(th)-y*math.cos(th))*k*4.1+ph[1]))/4
        a*=.5
    return z
def terrain(name,size,n,hf,mat,center=(0,0)):
    # griglia concentrata al centro
    t=np.linspace(-1,1,n); g=np.sign(t)*np.abs(t)**2.4*size; X,Y=np.meshgrid(g,g,indexing='ij'); X=X+center[0]; Y=Y+center[1]; Z=hf(X,Y)
    V=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); i=np.arange(n*n).reshape(n,n); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True)
    me.materials.append(mat); o=bpy.data.objects.new(name,me); link(o); return o
def soil(name='terra',a=(.30,.215,.13),b=(.19,.13,.075),green=None,haze=(.80,.62,.45),hz=(60,900),hstr=.9):
    """terreno con foschia atmosferica proporzionale alla distanza"""
    g=G(name); p=g.geo('Position'); n=g.noise(p,.45,6,.6); f=g.noise(p,16,6,.7); peb=g.noise(p,70,3,.7)
    c=g.ramp(g.math('ADD',g.math('MULTIPLY',n,.6),g.math('MULTIPLY',f,.4)),[(.35,b),(.62,a)])
    if green: c=g.mix(g.ramp(g.noise(p,.22,5,.65),[(.42,(0,0,0)),(.56,(1,1,1))]),c,(*green,1))
    far=g.noise(p,.055,6,.7); c=g.mix(g.math('MULTIPLY',g.ramp(g.node('ShaderNodeCameraData').outputs['View Distance'],[(0,(0,0,0)),(1,(1,1,1))]),0),c,c)
    dist=g.node('ShaderNodeCameraData').outputs['View Distance']; fd=g.math('DIVIDE',g.math('SUBTRACT',dist,40.),160.,clamp=True)
    vo=g.node('ShaderNodeTexVoronoi'); g.set(vo.inputs['Vector'],p); vo.inputs['Scale'].default_value=.105; vo.inputs['Randomness'].default_value=.55
    trees=g.ramp(vo.outputs['Distance'],[(.26,(1,1,1)),(.40,(0,0,0))]); patch=g.noise(p,.012,3,.5); gp=g.ramp(patch,[(.36,(.070,.092,.030)),(.45,(.115,.130,.045)),(.52,(.25,.205,.10)),(.60,(.105,.12,.042))])
    msk=g.math('MULTIPLY',g.node('ShaderNodeRGBToBW').outputs[0] if False else trees,g.ramp(g.noise(p,.02,3,.5),[(.33,(0,0,0)),(.42,(1,1,1))])); veg=g.mix(msk,g.mix(.35,gp,far,'OVERLAY'),(.045,.056,.028,1)); c=g.mix(fd,c,veg)
    g.bsdf(color=c,rough=.95,normal=g.bump(g.math('ADD',f,g.math('MULTIPLY',peb,.6)),.6,.02),spec=.15)
    return hazed(g,haze,hz,hstr)
def hazed(g,haze,hz,hstr):
    dist=g.node('ShaderNodeCameraData').outputs['View Distance']
    k=g.math('SUBTRACT',1.,g.math('EXPONENT',g.math('DIVIDE',g.math('MULTIPLY',g.math('MAXIMUM',g.math('SUBTRACT',dist,hz[0]),0.),-1.),hz[1])))
    e=g.node('ShaderNodeEmission'); e.inputs[0].default_value=(*haze,1); e.inputs[1].default_value=hstr
    mx=g.node('ShaderNodeMixShader'); g.set(mx.inputs[0],k); g.l.new(g.p.outputs[0],mx.inputs[1]); g.l.new(e.outputs[0],mx.inputs[2]); g.l.new(mx.outputs[0],g.out.inputs[0]); return g.m
def field(name,kind,n,xr,yr,avoid,smin,smax,hf=None,seed=0,clump=.0,R=None):
    R=np.random.default_rng(seed); x=R.uniform(*xr,n*3); y=R.uniform(*yr,n*3)
    keep=np.ones(len(x),bool)
    for a in avoid: keep&=~((x>a[0])&(x<a[1])&(y>a[2])&(y<a[3]))
    if clump: keep&=hnoise(x,y,3.5,seed+3,3)>clump
    x,y=x[keep][:n],y[keep][:n]; z=hf(x,y) if hf else np.zeros_like(x); m=len(x)
    return scatter(name,np.stack([x,y,z],1),np.stack([R.normal(0,.1,m),R.normal(0,.1,m),R.uniform(0,6.28,m)],1),R.uniform(smin,smax,m),R.integers(0,5,m),src('t_'+kind,tufts(kind)))
def plants(name,srcn,builder,items,ns):
    R=np.random.default_rng(len(items)); p=[(a,b,c) for a,b,c,_ in items]
    return scatter(name,p,[(R.normal(0,.06),R.normal(0,.06),R.uniform(0,6.28)) for _ in items],[s for *_,s in items],R.integers(0,ns,len(items)),src(srcn,builder))
# ----------------------------------------------------------------- cielo
def sky(elev=9.,az=0.,strength=.12,sunc=(1.,.72,.46),sune=5.,clouds=.35,cloudc=(1.,.80,.62),angle=.6,dust=1.6,air=1.,night=None,cloud_scale=1.):
    """az = direzione orizzontale (gradi, da +x antiorario) da cui ARRIVA il sole"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; bg=n['Background']
    d=Vector((math.cos(math.radians(az))*math.cos(math.radians(elev)),math.sin(math.radians(az))*math.cos(math.radians(elev)),math.sin(math.radians(elev))))
    st=n.new('ShaderNodeTexSky')
    for t in ('MULTIPLE_SCATTERING','NISHITA','SINGLE_SCATTERING'):
        try: st.sky_type=t; break
        except Exception: pass
    st.sun_disc=False; st.sun_elevation=math.radians(max(elev,.5 if night is None else -6)); st.sun_rotation=math.radians(90-az); st.altitude=100
    for a,b in (('air_density',air),('dust_density',dust),('aerosol_density',dust),('ozone_density',1.2)):
        if hasattr(st,a): setattr(st,a,b)
    out=st.outputs[0]
    if clouds>0:
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0])
        def M(op,a,b=0.,clamp=False):
            x=n.new('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
            for s,v in zip(x.inputs,(a,b)):
                if hasattr(v,'is_output'): l.new(v,s)
                else: s.default_value=v
            return x.outputs[0]
        z=M('MAXIMUM',sp.outputs[2],.02); zz=M('ADD',z,.12); cx=M('DIVIDE',sp.outputs[0],zz); cy=M('DIVIDE',sp.outputs[1],zz)
        cb=n.new('ShaderNodeCombineXYZ'); l.new(M('MULTIPLY',cx,.55*cloud_scale),cb.inputs[0]); l.new(M('MULTIPLY',cy,1.5*cloud_scale),cb.inputs[1])
        ns=n.new('ShaderNodeTexNoise'); l.new(cb.outputs[0],ns.inputs['Vector']); ns.inputs['Scale'].default_value=1.3; ns.inputs['Detail'].default_value=9; ns.inputs['Roughness'].default_value=.60; ns.inputs['Distortion'].default_value=.5
        cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.50; cr.color_ramp.elements[1].position=.78; l.new(ns.outputs[0],cr.inputs[0])
        fade=M('MULTIPLY',M('MULTIPLY',cr.outputs[0],clouds),M('DIVIDE',sp.outputs[2],.16,True))
        # nuvole = luminosità del cielo, tinta calda
        mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; 
        bw=n.new('ShaderNodeRGBToBW'); l.new(out,bw.inputs[0]); k=n.new('ShaderNodeCombineColor')
        for i in range(3): l.new(M('MULTIPLY',bw.outputs[0],cloudc[i]*1.75),k.inputs[i])
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(fade,mx.inputs[0]); l.new(out,mx.inputs[6]); l.new(k.outputs[0],mx.inputs[7]); out=mx.outputs[2]
    if night:
        # gradiente blu + stelle
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0])
        cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(*night[0],1); e[1].position=.55; e[1].color=(*night[2],1); q=e.new(.16); q.color=(*night[1],1); l.new(sp.outputs[2],cr.inputs[0])
        vo=n.new('ShaderNodeTexVoronoi'); l.new(tc.outputs['Generated'],vo.inputs['Vector']); vo.inputs['Scale'].default_value=170
        s=n.new('ShaderNodeValToRGB'); s.color_ramp.elements[0].color=(1,1,1,1); s.color_ramp.elements[0].position=.0; s.color_ramp.elements[1].color=(0,0,0,1); s.color_ramp.elements[1].position=.055; l.new(vo.outputs['Distance'],s.inputs[0])
        wn=n.new('ShaderNodeMath'); wn.operation='POWER'; sc2=n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'],sc2.inputs[0]); l.new(sc2.outputs[0],wn.inputs[0]); wn.inputs[1].default_value=6
        m1=n.new('ShaderNodeMath'); m1.operation='MULTIPLY'; l.new(s.outputs[0],m1.inputs[0]); l.new(wn.outputs[0],m1.inputs[1])
        m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(m1.outputs[0],m2.inputs[0]); 
        mm=n.new('ShaderNodeMapRange'); l.new(sp.outputs[2],mm.inputs[0]); mm.inputs[1].default_value=.10; mm.inputs[2].default_value=.5; mm.inputs[4].default_value=night[3]; l.new(mm.outputs[0],m2.inputs[1])
        ad=n.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1.; l.new(cr.outputs[0],ad.inputs[6]); cc=n.new('ShaderNodeCombineColor'); [l.new(m2.outputs[0],cc.inputs[i]) for i in range(3)]; l.new(cc.outputs[0],ad.inputs[7]); out=ad.outputs[2]
    l.new(out,bg.inputs[0]); bg.inputs[1].default_value=strength
    if sune>0:
        s=bpy.data.lights.new('sole','SUN'); s.energy=sune; s.color=sunc; s.angle=math.radians(angle); o=bpy.data.objects.new('sole',s); link(o); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return d
def camera(loc,tgt,lens=35,dof=None,shift=(0,0),name='cam'):
    c=bpy.data.cameras.new(name); c.lens=lens; c.shift_x,c.shift_y=shift; c.clip_end=20000; c.clip_start=.02; o=bpy.data.objects.new(name,c); link(o); o.location=loc; d=Vector(tgt)-Vector(loc)
    o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof[0]; c.dof.aperture_fstop=dof[1]
    return o
def setup(w,h,spp,path,exposure=0.,look='AgX - Medium High Contrast',thr=.03,png=True):
    sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; cy=sc.cycles; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    try: cy.denoising_prefilter='ACCURATE'
    except Exception: pass
    cy.use_adaptive_sampling=True; cy.adaptive_threshold=thr; cy.max_bounces=8; cy.diffuse_bounces=3; cy.glossy_bounces=3; cy.transmission_bounces=4; cy.transparent_max_bounces=14; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6
    r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.use_persistent_data=True; r.filepath=path; r.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look=look; sc.view_settings.exposure=exposure
def vine_src():
    R=np.random.default_rng(15); out=[]; m=leafmat('vite',(.075,.125,.028),(.14,.19,.075),.42,.45); mb=simple('tralcio',(.11,.075,.05),.9); mp=simple('palo',(.21,.17,.125),.9)
    ang=np.array([0,.5,.85,1.25,1.65,2.15,2.7]); rad=np.array([1.,.72,.92,.60,.78,.55,.45])
    pts=[(r*math.cos(a),r*math.sin(a)) for a,r in zip(ang,rad)]+[(-.12,0)]+[(r*math.cos(-a),r*math.sin(-a)) for a,r in list(zip(ang,rad))[:0:-1]]
    for k in range(4):
        P=[(*stick((0,0,0),(.03,.02,.72),.028,.02,7),1,.5),(*stick((-.5,0,.72),(.5,0,.74),.012,.012,5),1,.5),(*stick((-.5,0,1.5),(.5,0,1.5),.0015,.0015,3),2,.5)]
        if k==0: P.append((*stick((.45,0,0),(.45,0,1.75),.035,.03,6),2,.4))
        for i in range(430):
            x=R.uniform(-.62,.62); z=.62+1.05*R.beta(1.5,1.4); y=R.normal(0,.15)*(1.15-.35*abs(z-1.1)); s=R.uniform(.045,.082)
            V=np.array([(0,0,0)]+[(a*s,b*s,-.18*s*(a*a+b*b)) for a,b in pts]); n=len(pts); F=[(0,1+j,1+(j+1)%n) for j in range(n)]
            e=(R.normal(0,.5)+(1.15 if y>0 else -1.15)*-1,R.normal(.5,.5),R.uniform(0,6.28)); P.append((V@rotm(e).T+np.array([x,y,z]),F,0,R.random()))
        out.append(bake(f'vite{k}',P,[m,mb,mp],False))
    return out
def vineyard(name,xr,yr,hf,rowgap=2.3,seed=0,avoid=()):
    R=np.random.default_rng(seed); P=[];Q=[];S=[];I=[]
    y=yr[0]
    while y<yr[1]:
        x=xr[0]+R.uniform(0,.5)
        while x<xr[1]:
            if not any(a[0]<x<a[1] and a[2]<y<a[3] for a in avoid) and R.random()>.02:
                P.append((x,y+R.normal(0,.03),float(hf(np.array(x),np.array(y)))-.02)); Q.append((R.normal(0,.03),R.normal(0,.03),(math.pi if R.random()<.5 else 0)+R.normal(0,.04))); S.append(R.uniform(.9,1.12)); I.append(int(R.integers(0,4)))
            x+=1.02
        y+=rowgap
    return scatter(name,P,Q,S,I,src('vite',vine_src))
