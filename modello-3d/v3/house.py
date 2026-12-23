"""Oplà 37 m² Luxury – modello v3 fedele alla foto reale, con perni di apertura."""
from core import *
L=5.90; WC=2.25; HW=WC/2; WW=2.085; H=2.48; RT=.12; FT=.15; FHZ=.10; WT=.08; ET=.08
SLOPE=math.radians(5.); RDROP=.05; TS=math.tan(SLOPE)
WH_IN=H-RDROP-RT-(FHZ+FT); WH_OUT=WH_IN-WW*TS; EW=WW-WT
Z0=FHZ+FT

def clip(poly,a,b,c):
    """tiene a*u+b*v<=c"""
    out=[]
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)]; dp=a*p[0]+b*p[1]-c; dq=a*q[0]+b*q[1]-c
        if dp<=1e-9: out.append(p)
        if dp*dq<-1e-14: t=dp/(dp-dq); out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return out
def prism_data(poly,t0,t1,mp):
    n=len(poly); v=[mp(u,w,t0) for u,w in poly]+[mp(u,w,t1) for u,w in poly]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return v,f
def prism(name,poly,t0,t1,mp,mat,parent,bevel=0.):
    v,f=prism_data(poly,t0,t1,mp)
    o=mesh(name,v,f,[mat],parent=parent)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if bevel:
        b=o.modifiers.new('bev','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
        o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.modifiers.new('wn','WEIGHTED_NORMAL')
    return o
def boards(name,U,topf,openings,t0,mp,mat,parent,pitch=.142,gap=.006,depth=.018,seed=0,maxlen=None):
    """rivestimento a doghe orizzontali; topf(u)=altezza"""
    rs=random.Random(seed); V=[];F=[];UV=[];R=[]
    zmax=max(topf(0),topf(U)); nrow=int(zmax/pitch)+1
    for k in range(nrow):
        z0=k*pitch+gap/2; z1=(k+1)*pitch-gap/2
        cuts=[0.,U]
        for (u,v,w,h) in openings:
            if v<z1 and v+h>z0: cuts+= [u,u+w]
        cuts=sorted(set(cuts)); rowr=rs.random()
        for a,b in zip(cuts[:-1],cuts[1:]):
            mid=(a+b)/2
            segs=[(z0,z1)]
            for (u,v,w,h) in openings:
                if u<=mid<=u+w:
                    new=[]
                    for (c,d) in segs:
                        if v>c: new.append((c,min(d,v)))
                        if v+h<d: new.append((max(c,v+h),d))
                    segs=[(c,d) for c,d in new if d-c>.004]
            for (c,d) in segs:
                # giunti di testa sfalsati
                js=[a,b]
                if maxlen and b-a>maxlen: js=[a,a+(b-a)*rs.uniform(.35,.65),b]
                for ja,jb in zip(js[:-1],js[1:]):
                    poly=[(ja+.0015,c),(jb-.0015,c),(jb-.0015,d),(ja+.0015,d)]
                    s=(topf(U)-topf(0))/U; poly=clip(poly,-s,1,topf(0))
                    if len(poly)<3: continue
                    r=(rowr+rs.random()*.55)%1.
                    n=len(poly); cu=sum(p[0] for p in poly)/n; cv=sum(p[1] for p in poly)/n
                    inn=[(p[0]+(0.0015 if p[0]<cu else -.0015),p[1]+(.004 if p[1]<cv else -.004)) for p in poly]
                    base=len(V)
                    V+= [mp(u,w,t0) for u,w in poly]+[mp(u,w,t0+depth-.004) for u,w in poly]+[mp(u,w,t0+depth) for u,w in inn]
                    fs=[(tuple(base+2*n+i for i in range(n)),inn)]
                    F.append(fs[0][0]); UV+= inn; R.append(r)
                    for i in range(n):
                        j=(i+1)%n
                        F.append((base+n+i,base+n+j,base+2*n+j,base+2*n+i)); UV+= [poly[i],poly[j],inn[j],inn[i]]; R.append(r)
                        F.append((base+i,base+j,base+n+j,base+n+i)); UV+= [poly[i],poly[j],poly[j],poly[i]]; R.append(r)
    o=mesh(name,V,F,[mat],parent=parent,uvs=UV,rnd=R)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o

class House: pass
def build(clad='larice',frame=None,interior=True,seams=True):
    h=House(); h.root=empty('opla')
    M=h.M=House()
    M.fr=powder() if frame is None else powder('powder_c',frame)
    M.alu=powder('alu',(.0105,.011,.0125),.34)
    M.roof=powder('roofm',(.030,.032,.036),.46)
    M.wood=CLADS[clad]()
    M.int=paint(); M.ceil=paint('ceil',(.84,.83,.80),.7)
    M.core=simple('core',(.03,.03,.03),.8); M.glass=glass()
    M.floor=wood('spc',(.60,.455,.30),(.48,.345,.215),(.33,.22,.13),rough=.34,grain=.8,varia=.25,knots=True)
    M.lat=simple('zinc',(.42,.43,.44),.45,.9); M.black=simple('gomma',(.008,.008,.008),.6)
    M.steel=simple('inox',(.62,.61,.59),.28,1.)
    r=h.root
    # ------------------------------------------------ modulo centrale
    cm=h.cm=empty('central',loc=(-.08,0,0),parent=r); P=.12
    for y0 in (-HW,HW-P):
        box('cb',P,L-P,y0,y0+P,.03,.23,M.fr,cm,.006); box('ct',P,L-P,y0,y0+P,H-.18,H,M.fr,cm,.006)
    for x0 in (0,L-P):
        box('cb2',x0,x0+P,-HW+P,HW-P,.03,.23,M.fr,cm,.006); box('ct2',x0,x0+P,-HW+P,HW-P,H-.18,H,M.fr,cm,.006)
        for y0 in (-HW,HW-P):
            box('post',x0,x0+P,y0,y0+P,.1,H-.1,M.fr,cm,.008)
            for z0 in (0,H-.118):       # blocchi d'angolo da container
                xa,xb=x0-.004,x0+P+.045 if x0==0 else x0+P+.004
                if x0>0: xa=x0-.045
                box('cast',xa,xb,y0-.004,y0+P+.004,z0,z0+.122,M.fr,cm,.010)
                xf=-.0045 if x0==0 else L+.0045
                hole=lathe('hole',[(0,0),(.018,0),(.0185,.0006)],M.black,parent=cm,seg=32); hole.scale=(1,1.55,1); hole.rotation_euler=(0,-math.pi/2 if x0==0 else math.pi/2,0)
                hole.rotation_euler=(0,-math.pi/2 if x0==0 else math.pi/2,0); hole.location=(xf,y0+P/2,z0+.061); hole.scale=(1.6,1,1)
                sy=-1 if y0<0 else 1
                hs=lathe('hole2',[(0,0),(.018,0),(.0185,.0006)],M.black,parent=cm,seg=32); hs.rotation_euler=(-sy*math.pi/2,0,0); hs.location=((xa+xb)/2,(y0-.0045) if sy<0 else (y0+P+.0045),z0+.061); hs.scale=(1.6,1,1)
    box('c_roof',.10,L-.10,-HW+.10,HW-.10,H-.05,H-.015,M.roof,cm)
    box('c_ceil',.12,L-.12,-HW+.1,HW-.1,H-.085,H-.05,M.ceil,cm)
    if seams:
        for i in range(1,11): box('cseam',.12+i*.52,.12+i*.52+.022,-HW+.12,HW-.12,H-.015,H+.004,M.roof,cm)
    box('c_under',P,L-P,-HW+P,HW-P,.06,.18,M.core,cm)
    planks('c_floor',.10,L-.10,-HW,HW,Z0,M.floor,cm,seed=3)
    # ingresso: due ante vetrate a tutta altezza (come nella foto reale)
    fz0,fz1=.23,H-.18; yi=HW-P
    box('jl',.02,.10,-yi,-yi+.035,fz0,fz1,M.alu,cm,.003); box('jr',.02,.10,yi-.035,yi,fz0,fz1,M.alu,cm,.003)
    box('jt',.02,.10,-yi,yi,fz1-.04,fz1,M.alu,cm,.003); box('sill',.01,.14,-yi,yi,fz0-.005,fz0+.022,M.alu,cm,.003)
    h.doors=[]
    lw=yi-.035-.003; lh0,lh1=fz0+.026,fz1-.044; fw=.075
    for s in (-1,1):
        piv=empty(f'door{s}',loc=(.035,s*(yi-.035),0),parent=cm); g=empty('dg',parent=piv,scale=(1,-s,1)); h.doors.append((piv,s))
        box('dl',0,.055,0,fw,lh0,lh1,M.alu,g,.004); box('dr',0,.055,lw-fw,lw,lh0,lh1,M.alu,g,.004)
        box('dt',0,.055,fw,lw-fw,lh1-fw,lh1,M.alu,g,.004); box('db',0,.055,fw,lw-fw,lh0,lh0+.10,M.alu,g,.004)
        box('dg',.024,.030,fw-.01,lw-fw+.01,lh0+.09,lh1-fw+.01,M.glass,g)
        hx=-.052 
        tube('hd',[(hx,lw-.042,.86),(hx,lw-.042,1.62)],.011,M.steel if False else M.alu,g,seg=16)
        for z in (.92,1.56): tube('hs',[(hx,lw-.042,z),(0,lw-.042,z)],.007,M.alu,g,seg=10)
        tube('hdi',[(.055+.045,lw-.042,.95),(.055+.045,lw-.042,1.5)],.010,M.alu,g,seg=16)
        for z in (1.0,1.45): tube('hsi',[(.1,lw-.042,z),(.05,lw-.042,z)],.006,M.alu,g,seg=10)
    # retro
    mpb=lambda u,v,t:(L-P+.02+t,-HW+P+u,fz0+v)
    ub=2*yi; op=[(ub-.95,1.28,.5,.5)]
    boards('cbk',ub,lambda u:fz1-fz0,op,.045,mpb,M.wood,cm,seed=77)
    wallcore('cbkc',ub,lambda u:fz1-fz0,op,0,.045,mpb,M.core,M.int,cm)
    window('cbw',op[0],mpb,.0,.075,M,cm,n=1)
    # ------------------------------------------------ ali
    h.wings={}
    for s in (1,-1):
        w=House(); h.wings[s]=w
        wr=empty(f'wing{s}',loc=(0,s*HW,0),parent=r,scale=(1,s,1))
        # tetto
        rp=w.roof=empty('roof_p',loc=(0,0,H-RDROP-RT),parent=wr)
        box('w_roof',-.05,L+.05,.0,WW+.07,.025,RT-.004,[M.roof],rp)
        box('w_ceil',.01,L-.01,.0,WW+.02,0,.025,M.ceil,rp)
        box('fas_o',-.09,L+.09,WW+.07,WW+.098,-.045,RT+.008,M.fr,rp,.004)      # frontalino
        box('fas_a',-.09,-.05,-.0,WW+.07,-.02,RT+.008,M.fr,rp,.004); box('fas_b',L+.05,L+.09,-.0,WW+.07,-.02,RT+.008,M.fr,rp,.004)
        box('drip',-.05,L+.05,WW+.0,WW+.07,-.012,.025,M.fr,rp)
        if seams:
            for i in range(0,12): box('seam',.05+i*.527,.05+i*.527+.022,.03,WW+.07,RT-.004,RT+.020,M.roof,rp)
        # pavimento
        fp=w.floor=empty('floor_p',loc=(0,0,FHZ),parent=wr)
        box('w_slab',0,L,.0,WW,.02,FT-.014,M.core,fp)
        planks('w_floor',.0,L,.0,WW-.01,FT,M.floor,fp,seed=10+s)
        box('fe_o',-.004,L+.004,WW-.05,WW+.004,-.02,FT+.004,M.fr,fp,.004)
        box('fe_a',-.004,.05,.0,WW-.05,-.02,FT+.002,M.fr,fp,.004); box('fe_b',L-.05,L+.004,.0,WW-.05,-.02,FT+.002,M.fr,fp,.004)
        for i in range(9):
            x=.3+i*(L-.6)/8; box('joist',x-.025,x+.025,.06,WW-.06,-.055,.02,M.lat,fp)
        for i in range(4):
            x=.35+i*(L-.7)/3; cyl('foot',.045,.012,(x,WW-.25,-.099),M.lat,fp,24); cyl('footp',.014,.06,(x,WW-.25,-.09),M.lat,fp,16)
        # parete esterna: doghe + due finestre alte
        wp=w.wall=empty('wall_p',loc=(0,WW-WT,FT),parent=fp)
        ops=[(1.10,.10,.50,WH_OUT-.32),(4.30,.10,.50,WH_OUT-.32)]
        mpw=lambda u,v,t:(u,t,v)
        tf=lambda u:WH_OUT
        wallcore('ww',L,tf,ops,0,WT-.02,mpw,M.core,M.int,wp)
        boards('wb',L,tf,ops,WT-.02,mpw,M.wood,wp,seed=20+s,maxlen=3.2)
        for o_ in ops: window('ww_o',o_,mpw,.0,WT+.006,M,wp,n=1,transom=.46)
        for x0 in (-.002,L-.068): box('wtr',x0,x0+.07,-.001,WT+.006,0,WH_OUT,M.fr,wp,.004)
        # testate
        topf=lambda u:WH_OUT+(u+WT)*TS-.004
        ea=w.endA=empty('endA_p',loc=(ET,0,0),parent=wp); eb=w.endB=empty('endB_p',loc=(L-ET,0,0),parent=wp)
        mpa=lambda u,v,t:(-t,-u,v)      # t cresce verso l'esterno (-x)
        mpc=lambda u,v,t:(t,-u,v)
        glazed('ga',EW,topf,mpa,M,ea)
        opb=[(.55,.95,.93,.93)]
        wallcore('wc',EW,topf,opb,0,ET-.02,mpc,M.core,M.int,eb); boards('wcb',EW,topf,opb,ET-.02,mpc,M.wood,eb,seed=40+s)
        window('wcw',opb[0],mpc,0,ET+.006,M,eb,n=2)
        prism('tr1',[(EW-.05,0),(EW,0),(EW,topf(EW)),(EW-.05,topf(EW-.05))],-.002,ET+.006,mpc,M.fr,eb,.003)
        prism('tr2',[(-WT*0,0),(.05,0),(.05,topf(.05)),(0,topf(0))],-.002,ET+.006,mpc,M.fr,eb,.003)
    return h
def planks(name,x0,x1,y0,y1,z,mat,parent,w=.18,seed=0,th=.014,l=1.22):
    rs=random.Random(seed); V=[];F=[];UV=[];R=[]; y=y0; k=0
    while y<y1-1e-6:
        yb=min(y+w,y1); x=x0-rs.uniform(0,l)
        while x<x1:
            a,b=max(x,x0),min(x+l,x1); x+=l
            if b-a<.005: continue
            g=.0006; r=rs.random(); n=len(V); V+=[(a+g,y+g,z),(b-g,y+g,z),(b-g,yb-g,z),(a+g,yb-g,z)]
            F.append((n,n+1,n+2,n+3)); UV+=[(a,y),(b,y),(b,yb),(a,yb)]; R.append(r)
        y=yb
    mesh(name,V,F,[mat],parent=parent,uvs=UV,rnd=R)
    box(name+'_b',x0,x1,y0,y1,z-th,z-.0015,simple('sotto',(.05,.035,.022),.9),parent)
def wallcore(name,U,topf,openings,t0,t1,mp,mout,mint,parent):
    us=sorted(set([0.,U]+[o[0] for o in openings]+[o[0]+o[2] for o in openings]))
    k=0
    for a,b in zip(us[:-1],us[1:]):
        mid=(a+b)/2; cov=[o for o in openings if o[0]<=mid<=o[0]+o[2]]; lo=0.; segs=[]
        for o in sorted(cov,key=lambda o:o[1]): segs.append((lo,o[1],o[1])); lo=o[1]+o[3]
        for (c,d,_) in segs:
            if d-c>1e-4: _wc(name,[(a,c),(b,c),(b,d),(a,d)],t0,t1,mp,mout,mint,parent)
        _wc(name,[(a,lo),(b,lo),(b,topf(b)),(a,topf(a))],t0,t1,mp,mout,mint,parent)
def _wc(name,poly,t0,t1,mp,mout,mint,parent):
    v,f=prism_data(poly,t0,t1,mp); o=mesh(name,v,f,[mout,mint],[1]+[0]*(len(f)-1),parent)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def rect(u0,u1,v0,v1): return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
def window(name,o,mp,t0,t1,M,parent,n=1,transom=None,fw=.045):
    u,v,w,h=o; tm=(t0+t1)/2
    for p in (rect(u,u+fw,v,v+h),rect(u+w-fw,u+w,v,v+h),rect(u+fw,u+w-fw,v,v+fw),rect(u+fw,u+w-fw,v+h-fw,v+h)): prism(name+'f',p,t0-.004,t1,mp,M.alu,parent,.003)
    xs=[u+fw+(w-2*fw)*i/n for i in range(1,n)]
    for x in xs: prism(name+'m',rect(x-.03,x+.03,v+fw,v+h-fw),t0+.012,t1-.012,mp,M.alu,parent,.003)
    if n==2:   # maniglia
        prism(name+'h',rect(u+w/2+.008,u+w/2+.022,v+h*.42,v+h*.55),t0-.035,t0-.02,mp,M.alu,parent,.002)
    if transom: prism(name+'t',rect(u+fw,u+w-fw,v+h*transom-.02,v+h*transom+.02),t0+.012,t1-.012,mp,M.alu,parent,.003)
    prism(name+'g',rect(u+fw-.005,u+w-fw+.005,v+fw-.005,v+h-fw+.005),tm-.003,tm+.003,mp,M.glass,parent)
def glazed(name,U,topf,mp,M,parent,nar=.47,fo=.065,tz=.98):
    """testata tutta vetro: anta stretta verso l'esterno, anta larga, traversa orizzontale"""
    t0,t1=0.,.07; tp=lambda u:topf(u)-.0
    def pr(p,a=t0,b=t1,bev=.004,m=None): prism(name,p,a,b,mp,m or M.alu,parent,bev)
    pr(rect(0,U,0,.085)); d=.075
    pr([(0,.085),(fo,.085),(fo,tp(fo)),(0,tp(0))]); pr([(U-.055,.085),(U,.085),(U,tp(U)),(U-.055,tp(U-.055))])
    pr([(fo,tp(fo)-d),(U-.055,tp(U-.055)-d),(U-.055,tp(U-.055)),(fo,tp(fo))])
    pr([(nar-.028,.085),(nar+.028,.085),(nar+.028,tp(nar+.028)-d),(nar-.028,tp(nar-.028)-d)])
    for a,b in ((fo,nar-.028),(nar+.028,U-.055)):
        pr(rect(a,b,tz-.026,tz+.026),.008,.062)
        for lo,hi in ((.085,tz-.026),(tz+.026,None)):
            q=[(a-.004,lo-.004),(b+.004,lo-.004),(b+.004,(hi or tp(b)-d)+.004),(a-.004,(hi or tp(a)-d)+.004)]
            prism(name+'g',q,.032,.038,mp,M.glass,parent)
CLADS={
 'larice':lambda:wood('larice'),
 'rovere':lambda:wood('rovere',(.66,.50,.31),(.53,.375,.215),(.36,.235,.125)),
 'teak':lambda:wood('teak',(.44,.25,.115),(.33,.175,.075),(.19,.095,.04)),
 'grigio':lambda:wood('grigio',(.34,.335,.32),(.25,.245,.235),(.15,.145,.14),knots=False),
 'noce':lambda:wood('noce',(.27,.155,.085),(.18,.095,.05),(.09,.045,.024)),
}
def ease(t): t=max(0,min(1,t)); return t*t*t*(t*(6*t-15)+10)
def set_state(h,roof=1.,floor=1.,wall=1.,ends=1.,door=0.):
    """1 = aperto, 0 = chiuso"""
    for s,w in h.wings.items():
        w.roof.rotation_euler=(-(SLOPE+(math.pi/2-SLOPE)*(1-roof)),0,0)
        w.floor.rotation_euler=(math.radians(90*(1-floor)),0,0)
        w.wall.rotation_euler=(math.radians(90*(1-wall)),0,0)
        w.endA.rotation_euler=(0,0,math.radians(90*(1-ends))); w.endB.rotation_euler=(0,0,math.radians(-90*(1-ends)))
    for p,s in h.doors: p.rotation_euler=(0,0,s*math.radians(-100*door)) 
