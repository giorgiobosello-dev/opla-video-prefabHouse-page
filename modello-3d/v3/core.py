"""Oplà v3 – base: mesh numpy, materiali PBR procedurali, istanze."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
TEX='/home/claude/work/tex/'
EZ='/home/claude/assets/node_modules/@dgreenheck/ez-tree/src/'

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o,coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o
def empty(name,loc=(0,0,0),parent=None,rot=(0,0,0),scale=(1,1,1)):
    e=bpy.data.objects.new(name,None); e.location=loc; e.rotation_euler=rot; e.scale=scale; link(e)
    if parent: e.parent=parent
    return e
def mesh(name,verts,faces,mats=(),midx=None,parent=None,uvs=None,rnd=None,smooth=False,bevel=0,coll=None,seg=2):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float,v)) for v in verts],[],[tuple(map(int,f)) for f in faces])
    for m in mats: me.materials.append(m)
    if midx is not None: me.polygons.foreach_set('material_index',np.asarray(midx,dtype=np.int32))
    if uvs is not None:   # per-loop list
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uvs,dtype=np.float32).ravel())
    if rnd is not None:   # per-face float
        a=me.attributes.new('rnd','FLOAT','FACE'); a.data.foreach_set('value',np.asarray(rnd,dtype=np.float32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    me.update()
    o=bpy.data.objects.new(name,me); link(o,coll)
    if parent: o.parent=parent
    if bevel:
        b=o.modifiers.new('bev','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(40)
        b.harden_normals=False
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
        try:
            wn=o.modifiers.new('wn','WEIGHTED_NORMAL'); wn.keep_sharp=True
        except Exception: pass
    return o
def box(name,x0,x1,y0,y1,z0,z1,mat,parent=None,bevel=0.0,coll=None):
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    # uv: metri, asse lungo su u
    uv=[]
    for q in f:
        P=[np.array(v[i]) for i in q]; n=np.argmax(np.abs(np.cross(P[1]-P[0],P[2]-P[0])))
        ax=[a for a in range(3) if a!=n]
        ext=[x1-x0,y1-y0,z1-z0]
        if ext[ax[1]]>ext[ax[0]]: ax=ax[::-1]
        uv+= [(p[ax[0]],p[ax[1]]) for p in P]
    r=random.random()
    ms=mat if isinstance(mat,(list,tuple)) else [mat]
    return mesh(name,v,f,ms,None,parent,uv,[r]*6,bevel=bevel,coll=coll)
def cyl(name,r,h,loc,mat,parent=None,seg=48,r2=None,rot=(0,0,0),bevel=0.0,cap=True):
    r2=r if r2 is None else r2
    a=np.linspace(0,2*np.pi,seg,endpoint=False)
    v=[(r*math.cos(t),r*math.sin(t),0) for t in a]+[(r2*math.cos(t),r2*math.sin(t),h) for t in a]
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]
    if cap: f+=[tuple(range(seg-1,-1,-1)),tuple(range(seg,2*seg))]
    o=mesh(name,v,f,[mat],parent=parent,smooth=True,bevel=bevel or 0)
    if not bevel and cap:
        o.data.polygons[-1].use_smooth=False; o.data.polygons[-2].use_smooth=False
    o.location=loc; o.rotation_euler=rot
    return o
def lathe(name,prof,mat,loc=(0,0,0),parent=None,seg=64):
    """prof: lista (r,z)"""
    n=len(prof); v=[];f=[]
    for (r,z) in prof:
        for k in range(seg): t=2*math.pi*k/seg; v.append((r*math.cos(t),r*math.sin(t),z))
    for i in range(n-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    o=mesh(name,v,f,[mat],parent=parent,smooth=True); o.location=loc; return o
def tube(name,pts,rad,mat,parent=None,seg=10,smooth_res=1):
    """tubo lungo pts (lista xyz) con raggi rad (scalare o lista)"""
    P=np.array(pts,float); n=len(P); R=np.full(n,rad,float) if np.isscalar(rad) else np.array(rad,float)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    up=np.array([0,0,1.]) if abs(T[0][2])<0.9 else np.array([1.,0,0])
    N=np.cross(T[0],up);N/=np.linalg.norm(N); v=[]
    for i in range(n):
        N=N-T[i]*np.dot(N,T[i]); N/=np.linalg.norm(N)+1e-9; B=np.cross(T[i],N)
        for k in range(seg):
            a=2*math.pi*k/seg; v.append(P[i]+R[i]*(math.cos(a)*N+math.sin(a)*B))
    f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]
    f+=[tuple(range(seg-1,-1,-1)),tuple((n-1)*seg+k for k in range(seg))]
    return mesh(name,v,f,[mat],parent=parent,smooth=True)

# ---------------------------------------------------------------- materiali
def nm(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    return m,m.node_tree.nodes,m.node_tree.links
class G:
    """piccolo costruttore di nodi"""
    def __init__(s,name): s.m,s.n,s.l=nm(name); s.p=s.n['Principled BSDF']; s.out=s.n['Material Output']
    def node(s,t,**k):
        x=s.n.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def set(s,sock,val):
        if hasattr(val,'is_output'): s.l.new(val,sock)
        else:
            try: sock.default_value=val
            except Exception: sock.default_value=(*val,1)
    def math(s,op,a,b=0.0,c=None,clamp=False):
        x=s.node('ShaderNodeMath',operation=op); x.use_clamp=clamp; s.set(x.inputs[0],a); s.set(x.inputs[1],b)
        if c is not None: s.set(x.inputs[2],c)
        return x.outputs[0]
    def noise(s,vec,scale=1.0,detail=4,rough=.5,dist=0.0,out='Fac'):
        x=s.node('ShaderNodeTexNoise'); s.set(x.inputs['Vector'],vec); x.inputs['Scale'].default_value=scale
        x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist
        return x.outputs[0] if out=='Fac' else x.outputs[1]
    def map(s,vec,scale=(1,1,1),loc=(0,0,0)):
        x=s.node('ShaderNodeMapping'); s.set(x.inputs['Vector'],vec); x.inputs['Scale'].default_value=scale; x.inputs['Location'].default_value=loc
        return x.outputs[0]
    def ramp(s,fac,stops,interp='LINEAR'):
        x=s.node('ShaderNodeValToRGB'); cr=x.color_ramp; cr.interpolation=interp
        while len(cr.elements)<len(stops): cr.elements.new(.5)
        for e,(p,c) in zip(cr.elements,stops): e.position=p; e.color=(*c,1) if len(c)==3 else c
        s.set(x.inputs[0],fac); return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.node('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b)
        return x.outputs[2]
    def attr(s,name): return s.node('ShaderNodeAttribute',attribute_name=name).outputs['Fac']
    def tc(s,k='Object'): return s.node('ShaderNodeTexCoord').outputs[k]
    def geo(s,k): return s.node('ShaderNodeNewGeometry').outputs[k]
    def bump(s,h,strength=.3,dist=.002,normal=None):
        x=s.node('ShaderNodeBump'); s.set(x.inputs['Height'],h); x.inputs['Strength'].default_value=strength; x.inputs['Distance'].default_value=dist
        if normal: s.l.new(normal,x.inputs['Normal'])
        return x.outputs[0]
    def image(s,path,vec=None,noncolor=False,proj=None):
        x=s.node('ShaderNodeTexImage'); x.image=bpy.data.images.load(path,check_existing=True)
        if noncolor: x.image.colorspace_settings.name='Non-Color'
        if proj: x.projection=proj; x.projection_blend=.2
        if vec is not None: s.l.new(vec,x.inputs['Vector'])
        return x
    def bsdf(s,**k):
        M=dict(color='Base Color',rough='Roughness',metal='Metallic',normal='Normal',coat='Coat Weight',coatr='Coat Roughness',spec='Specular IOR Level',emit='Emission Color',emits='Emission Strength',sheen='Sheen Weight',trans='Transmission Weight',ior='IOR',alpha='Alpha',sss='Subsurface Weight')
        for a,b in k.items(): s.set(s.p.inputs[M[a]],b)
        return s.m
    def comb(s,x,y,z):
        c=s.node('ShaderNodeCombineXYZ'); s.set(c.inputs[0],x); s.set(c.inputs[1],y); s.set(c.inputs[2],z); return c.outputs[0]
    def sep(s,v):
        c=s.node('ShaderNodeSeparateXYZ'); s.set(c.inputs[0],v); return c.outputs
_c={}
def cached(f):
    def w(*a,**k):
        key=(f.__name__,a,tuple(sorted(k.items())))
        if key in _c:
            try: _c[key].name; return _c[key]
            except ReferenceError: pass
        _c[key]=f(*a,**k); return _c[key]
    return w
@cached
def simple(name,color,rough=.5,metal=0.,coat=0.,bump=0.,bscale=400,sheen=0.):
    g=G(name); g.bsdf(color=(*color,1),rough=rough,metal=metal,coat=coat,sheen=sheen)
    if bump: g.bsdf(normal=g.bump(g.noise(g.tc(),bscale,3),bump,.0006))
    return g.m
@cached
def wood(name,light=(.55,.385,.225),mid=(.42,.275,.148),dark=(.25,.148,.075),rough=.55,uvmode=True,grain=1.0,varia=.35,knots=True):
    """legno a doghe: UV in metri (u lungo la fibra), attributo rnd per doga"""
    g=G(name)
    r=g.attr('rnd'); uv=g.sep(g.tc('UV'))
    u=g.math('ADD',uv[0],g.math('MULTIPLY',r,37.3)); v=g.math('ADD',uv[1],g.math('MULTIPLY',r,11.7)); w=g.math('MULTIPLY',r,53.)
    warp=g.noise(g.comb(g.math('MULTIPLY',u,.9),g.math('MULTIPLY',v,5.),w),1,3,.5)
    ring=g.math('ADD',g.math('MULTIPLY',v,30.*grain),g.math('MULTIPLY',warp,3.0))
    ringn=g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',ring,6.283)),.5,.5)
    fib=g.noise(g.comb(g.math('MULTIPLY',u,2.4),g.math('MULTIPLY',v,95.*grain),w),1,5,.62)
    fine=g.noise(g.comb(g.math('MULTIPLY',u,14.),g.math('MULTIPLY',v,620.),w),1,2,.5)
    f=g.math('ADD',g.math('MULTIPLY',ringn,.20),g.math('MULTIPLY',fib,.84))
    f=g.math('ADD',f,g.math('MULTIPLY',g.math('SUBTRACT',r,.5),varia))
    col=g.ramp(f,[(.18,dark),(.48,mid),(.86,light)])
    big=g.noise(g.comb(g.math('MULTIPLY',u,.35),g.math('MULTIPLY',v,.8),w),1,2)
    col=g.mix(.35,col,g.ramp(big,[(.3,(.62,.58,.55)),(.7,(1,1,1))]),'MULTIPLY')
    if knots:
        vo=g.node('ShaderNodeTexVoronoi'); g.set(vo.inputs['Vector'],g.comb(g.math('MULTIPLY',u,1.05),g.math('MULTIPLY',v,3.6),w)); vo.inputs['Scale'].default_value=1
        k=g.ramp(vo.outputs['Distance'],[(.0,(0.16,.09,.05)),(.045,(.35,.22,.14)),(.085,(1,1,1))])
        col=g.mix(.75,col,k,'MULTIPLY')
    h=g.math('ADD',g.math('MULTIPLY',fib,.7),g.math('MULTIPLY',fine,.3))
    return g.bsdf(color=col,rough=g.math('MULTIPLY_ADD',fib,-.18,rough+.12),normal=g.bump(h,.35,.0012),spec=.35)
@cached
def powder(name='powder',color=(.0125,.0135,.0155),rough=.40):
    g=G(name); n=g.noise(g.tc(),900,2)
    big=g.noise(g.tc(),1.7,4)
    return g.bsdf(color=(*color,1),rough=g.math('MULTIPLY_ADD',big,.16,rough-.08),normal=g.bump(n,.12,.0004),spec=.45)
@cached
def glass(name='glass',tint=(.80,.845,.835),boost=1.35,base=.035):
    """vetro architettonico: trasparente per la luce + riflesso di Fresnel (due facce)"""
    g=G(name); fr=g.node('ShaderNodeFresnel'); g.set(fr.inputs[0],g.math('ADD',1.5,g.math('MULTIPLY',g.geo('Backfacing'),1/1.5-1.5)))
    f=g.math('ADD',g.math('MULTIPLY',fr.outputs[0],boost*.8),base*.6,clamp=True)
    t=g.node('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1)
    gl=g.node('ShaderNodeBsdfAnisotropic') if False else g.node('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; gl.inputs['Color'].default_value=(.94,.97,1,1)
    n=g.noise(g.tc(),1.1,1); 
    b=g.bump(n,.10,.004); g.l.new(b,gl.inputs['Normal'])
    lp=g.node('ShaderNodeLightPath')
    f=g.math('MULTIPLY',f,g.math('SUBTRACT',1.,lp.outputs['Is Shadow Ray']))
    mx=g.node('ShaderNodeMixShader'); g.set(mx.inputs[0],f); g.l.new(t.outputs[0],mx.inputs[1]); g.l.new(gl.outputs[0],mx.inputs[2]); g.l.new(mx.outputs[0],g.out.inputs[0])
    return g.m
@cached
def paint(name='wallpaint',color=(.80,.785,.75),rough=.62):
    g=G(name); n=g.noise(g.tc(),260,3); b=g.noise(g.tc(),1.2,3)
    c=g.mix(.05,(*color,1),g.ramp(b,[(.3,(.6,.6,.6)),(.7,(1,1,1))]),'MULTIPLY')
    return g.bsdf(color=c,rough=rough,normal=g.bump(n,.05,.0005),spec=.3)
@cached
def fabric(name,color,scale=700,rough=.95,sheen=.25,bump=.45,mottle=.18):
    g=G(name); t=g.tc()
    s=g.sep(t); wx=g.math('SINE',g.math('MULTIPLY',g.math('ADD',s[0],s[2]),scale*2.2)); wy=g.math('SINE',g.math('MULTIPLY',g.math('ADD',s[1],s[2]),scale*2.2))
    w=g.math('MULTIPLY',wx,wy); n=g.noise(t,scale*.25,3,.6)
    big=g.noise(t,6,4,.6)
    c=g.mix(mottle*2,(*color,1),g.ramp(g.math('ADD',g.math('MULTIPLY',n,.6),g.math('MULTIPLY',big,.4)),[(.35,(.45,.43,.40)),(.65,(1.12,1.12,1.12))]),'MULTIPLY')
    return g.bsdf(color=c,rough=rough,sheen=sheen,normal=g.bump(g.math('ADD',g.math('MULTIPLY',w,.35),n),bump,.0012),spec=.15)
@cached
def marble(name='marmo',scale=1.0,rough=.16):
    g=G(name); t=g.map(g.tc(),(scale,)*3)
    d=g.noise(t,1.1,6,.6,out='Color')
    v=g.node('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); g.set(v.inputs[0],d); v.inputs[1].default_value=(1.6,1.6,1.6); g.set(v.inputs[2],t)
    n=g.noise(v.outputs[0],.9,2,.5)
    vein=g.math('ABSOLUTE',g.math('SUBTRACT',n,.5))
    c=g.ramp(vein,[(0,(.36,.35,.35)),(.012,(.60,.59,.58)),(.05,(.83,.82,.805)),(.2,(.88,.875,.86))])
    n2=g.noise(v.outputs[0],2.6,3); vv=g.math('ABSOLUTE',g.math('SUBTRACT',n2,.5))
    c=g.mix(.35,c,g.ramp(vv,[(0,(.6,.58,.56)),(.02,(1,1,1))]),'MULTIPLY')
    return g.bsdf(color=c,rough=rough,coat=.25,coatr=.05)
@cached
def limestone(name='pietra',a=(.66,.595,.49),b=(.50,.435,.34),rough=.6,use_rnd=True):
    g=G(name); t=g.tc(); r=g.attr('rnd') if use_rnd else 0.5
    off=g.comb(g.math('MULTIPLY',r,31.),g.math('MULTIPLY',r,17.),g.math('MULTIPLY',r,7.))
    v=g.node('ShaderNodeVectorMath',operation='ADD'); g.set(v.inputs[0],t); g.set(v.inputs[1],off); t2=v.outputs[0]
    n=g.noise(g.map(t2,(1,2.6,1)),2.2,7,.62,.4); fine=g.noise(t2,75,4,.65); pits=g.noise(t2,34,3,.7)
    c=g.ramp(g.math('ADD',n,g.math('MULTIPLY',g.math('SUBTRACT',r,.5),.22)),[(.3,b),(.52,a),(.75,tuple(min(1,x*1.13) for x in a))])
    p=g.ramp(pits,[(.30,(.35,.30,.24)),(.38,(1,1,1))]); c=g.mix(.55,c,p,'MULTIPLY')
    c=g.mix(.25,c,g.ramp(fine,[(.3,(.7,.68,.64)),(.7,(1.05,1.05,1.05))]),'MULTIPLY')
    h=g.math('ADD',g.math('MULTIPLY',fine,.25),g.math('MULTIPLY',g.ramp(pits,[(.3,(0,0,0)),(.4,(1,1,1))]),.75))
    return g.bsdf(color=c,rough=g.math('MULTIPLY_ADD',n,.25,rough-.12),normal=g.bump(h,.5,.0025),spec=.4)
@cached
def leafmat(name,top,under=None,trans=.35,rough=.42):
    g=G(name); under=under or top
    oi=g.node('ShaderNodeObjectInfo').outputs['Random']; r=g.attr('rnd')
    rr=g.math('FRACT',g.math('ADD',oi,r))
    v=g.ramp(rr,[(0,(.62,.62,.55)),(.5,(1,1,1)),(1,(1.3,1.25,1.0))])
    c=g.mix(g.geo('Backfacing'),(*top,1),(*under,1)); c=g.mix(1.,c,v,'MULTIPLY')
    g.bsdf(color=c,rough=rough,spec=.4)
    tr=g.node('ShaderNodeBsdfTranslucent'); g.set(tr.inputs[0],g.mix(1.,c,(1.25,1.35,.75,1),'MULTIPLY'))
    mx=g.node('ShaderNodeMixShader'); mx.inputs[0].default_value=trans
    g.l.new(g.p.outputs[0],mx.inputs[1]); g.l.new(tr.outputs[0],mx.inputs[2]); g.l.new(mx.outputs[0],g.out.inputs[0])
    return g.m
@cached
def bark(name='bark',kind='willow',tint=(.95,.92,.86),scale=.9):
    g=G(name); d=EZ+'lib/assets/bark/'
    v=g.map(g.tc('UV'),(scale,scale,1))
    c=g.image(d+f'{kind}_color_1k.jpg',v); n=g.image(d+f'{kind}_normal_1k.jpg',v,True)
    nmn=g.node('ShaderNodeNormalMap'); nmn.inputs['Strength'].default_value=1.6; g.l.new(n.outputs[0],nmn.inputs['Color'])
    big=g.noise(g.tc(),2.5,5,.6)
    col=g.mix(1.,c.outputs[0],(*tint,1),'MULTIPLY'); col=g.mix(.5,col,g.ramp(big,[(.3,(.55,.52,.48)),(.7,(1.25,1.22,1.15))]),'MULTIPLY')
    return g.bsdf(color=col,rough=.9,normal=nmn.outputs[0],spec=.2)
@cached
def emit(name,color,strength):
    g=G(name); e=g.node('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); e.inputs[1].default_value=strength; g.l.new(e.outputs[0],g.out.inputs[0]); return g.m

# ---------------------------------------------------------------- istanze via Geometry Nodes
def scatter(name,pts,rot,scl,idx,coll):
    """istanzia gli oggetti della collection 'coll' sui punti (array numpy)"""
    n=len(pts); me=bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(pts,np.float32).ravel())
    a=me.attributes.new('rot','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(rot,np.float32).ravel())
    a=me.attributes.new('scl','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(scl,np.float32).ravel())
    a=me.attributes.new('idx','INT','POINT'); a.data.foreach_set('value',np.asarray(idx,np.int32).ravel())
    me.update(); o=bpy.data.objects.new(name,me); link(o)
    ng=bpy.data.node_groups.new('sc_'+name,'GeometryNodeTree')
    ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=ng.nodes; L=ng.links; gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput'); ip=N.new('GeometryNodeInstanceOnPoints')
    ci=N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=coll; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at(nm,t):
        x=N.new('GeometryNodeInputNamedAttribute'); x.data_type=t; x.inputs['Name'].default_value=nm; return x.outputs['Attribute']
    L.new(gi.outputs[0],ip.inputs['Points']); L.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True
    L.new(at('idx','INT'),ip.inputs['Instance Index'])
    e=N.new('FunctionNodeEulerToRotation'); L.new(at('rot','FLOAT_VECTOR'),e.inputs[0]); L.new(e.outputs[0],ip.inputs['Rotation'])
    L.new(at('scl','FLOAT'),ip.inputs['Scale']); L.new(ip.outputs[0],go.inputs[0])
    m=o.modifiers.new('gn','NODES'); m.node_group=ng
    return o
def lib(name):
    c=bpy.data.collections.new(name)   # non collegata alla scena: solo sorgente
    return c
def look_rot(d,roll=0.):
    """euler che porta l'asse X locale lungo d"""
    d=Vector(d).normalized(); q=d.to_track_quat('X','Z'); e=(q@Euler((roll,0,0)).to_quaternion()).to_euler(); return (e.x,e.y,e.z)
