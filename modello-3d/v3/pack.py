"""comprime i render in sito/public/scene"""
import os,glob,json,cv2,numpy as np
from PIL import Image
R='/home/claude/work/v3/'; O='/tmp/sorgente/sito/public/scene/'
rng=np.random.default_rng(1); GR=(rng.normal(0,1,(1400,1700,1))*2.1).astype(np.float32)
x=np.arange(256)/255.; y=x**.86; y=y+.055*np.sin((y-.5)*2*np.pi)*-1*-1*0+ (y*y*(3-2*y)-y)*.28; LUT=(np.clip(y,0,1)*255).astype(np.uint8)
def grade(a,sat=1.14):
    a=cv2.LUT(a,LUT); g=cv2.cvtColor(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB); return cv2.addWeighted(a,sat,g,1-sat,0)
LD=(np.clip((x**1.06+(x*x*(3-2*x)-x)*.22),0,1)*255).astype(np.uint8)
def fin(im,w=None,grain=True,sharp=.45,gr=True):
    a=np.asarray(im.convert('RGB'))
    if gr=='day': a=cv2.LUT(a,LD); q=cv2.cvtColor(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB); a=cv2.addWeighted(a,1.06,q,-.06,0)
    elif gr: a=grade(a)
    if w and w!=im.width: a=cv2.resize(a,(w,round(im.height*w/im.width)),interpolation=cv2.INTER_LANCZOS4 if w>im.width else cv2.INTER_AREA)
    b=cv2.GaussianBlur(a,(0,0),1.1); a=cv2.addWeighted(a,1+sharp,b,-sharp,0)
    if grain: h,ww=a.shape[:2]; g=GR if ww<=1700 else cv2.resize(GR,(ww,h))[...,None]; a=np.clip(a.astype(np.float32)+g[:h,:ww],0,255).astype(np.uint8)
    return Image.fromarray(a)
def eg(im,t):
    a=np.asarray(im.convert('RGB')); k=float(np.clip((t-.45)/.35,0,1)); return Image.fromarray(cv2.addWeighted(grade(a),1-k,a,k,0))
def sv(im,p,q): os.makedirs(os.path.dirname(p),exist_ok=True); im.save(p,quality=q,method=5)
# apertura
F=sorted(glob.glob(R+'anim/c*.png')); E=sorted(glob.glob(R+'enter51/e*.png')); E=E if len(E)==51 else sorted(glob.glob(R+'enter/e*.png'))
def mid(a,b):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(0); g=[cv2.cvtColor(x,cv2.COLOR_RGB2GRAY) for x in (a,b)]; h,w=g[0].shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=d.calc(g[0],g[1],None); r=d.calc(g[1],g[0],None)
    A=cv2.remap(a,X-f[...,0]*.5,Y-f[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,X-r[...,0]*.5,Y-r[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # dove le due stime non concordano tengo il fotogramma piu' vicino (niente doppie immagini)
    df=cv2.GaussianBlur(np.abs(A.astype(np.int16)-B).max(2).astype(np.float32),(0,0),2); m=np.clip((df-14)/14,0,1)[...,None]; return np.clip((A*.5+B*.5)*(1-m)+A*m,0,255).astype(np.uint8)
os.makedirs(R+'anim2',exist_ok=True)
if len(F)==72 and len(glob.glob(R+'anim2/*.png'))<143:
    P=[np.asarray(Image.open(f).convert('RGB')) for f in F]
    for i in range(72):
        Image.fromarray(P[i]).save(f'{R}anim2/c{2*i:03d}.png',compress_level=1)
        if i<71: Image.fromarray(mid(P[i],P[i+1])).save(f'{R}anim2/c{2*i+1:03d}.png',compress_level=1)
F=sorted(glob.glob(R+'anim2/c*.png')); A=O+'apertura/'
if F:
    n=143; have={int(f[-7:-4]):f for f in F}
    for d,W,q in (('d',1600,70),('m',960,62)):
        pl=Image.open(R+'anim/plate.png'); sv(fin(pl,W,False),f'{A}{d}/plate.webp',q+6)
        cw=round(W*.82)
        for i,f in have.items(): sv(fin(Image.open(f),cw,False),f'{A}{d}/c{i:03d}.webp',q)
        for i,f in enumerate(E): sv(fin(eg(Image.open(f),i/max(1,len(E)-1)),1440 if d=='d' else 860,False,.35,False),f'{A}{d}/e{i:03d}.webp',q-2)
        for m in ('tramonto','notte'):
            p=R+f'out/campagna-{m}.png'
            if os.path.exists(p): sv(fin(Image.open(p),W,False),f'{A}{d}/{m}.webp',q+6)
    json.dump(dict(frames=n,enter=len(E),crop=[.02,.26,.82,.52],cx=.50,cy=.50,tramonto=os.path.exists(A+'d/tramonto.webp'),notte=os.path.exists(A+'d/notte.webp')),open(A+'meta.json','w'))
L={}
for f in sorted(glob.glob(R+'out/*-*.png')):
    s,m=os.path.basename(f)[:-4].split('-')
    if s not in('campagna','mare','montagna','giardino'): continue
    L.setdefault(s,[]).append(m); im=Image.open(f)
    for w in (960,1600): sv(fin(im,w,True,.45,'day' if m in('giorno','mattina') else True),f'{O}ambienti/{s}-{m}-{w}.webp',80)
if L: json.dump(dict(list=L,start=['campagna','tramonto'] if 'tramonto' in L.get('campagna',[]) else [next(iter(L)),L[next(iter(L))][0]]),open(O+'ambienti/meta.json','w'))
I={}
for f in sorted(glob.glob(R+'out/int_*.png')):
    k=os.path.basename(f)[4:-4]; im=Image.open(f); im=im.crop((0,0,round(im.width*.795),im.height)) if k=='cucina' else im; I[k]=round(im.width/im.height,4)
    for w in (800,1600): sv(fin(im,w,True,.45,False),f'{O}interni/{k}-{w}.webp',82)
if I: json.dump(I,open(O+'interni/meta.json','w'))
print(len(F),len(E),L,I); os.system(f'du -sh {A}d {A}m {O}ambienti {O}interni 2>/dev/null')
# immagini del sito rifatte con i nuovi render
IM='/tmp/sorgente/sito/public/img/'
def rep(src,name,sizes,crop=None,g=True):
    if not os.path.exists(R+'out/'+src): return
    im=Image.open(R+'out/'+src).convert('RGB'); im=fin(im,None,False,.3,g)
    if crop: im=im.crop(crop)
    for w in sizes:
        k=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); k.save(f'{IM}{name}-{w}.webp',quality=80,method=5); k.save(f'{IM}{name}-{w}.avif',quality=62)
rep('campagna-tramonto.png','render-open',(960,1600)); rep('pv.png','acc-pv',(700,1008))
for k in ('legno_chiaro','legno_scuro'):
    f=R+f'out/tex_{k}.png'
    if os.path.exists(f):
        im=Image.open(f).convert('RGB'); im.save(f'/tmp/sorgente/sito/public/models/tex/clad_v3_{k}.webp',quality=86); c=im.crop((0,0,440,440)).resize((320,320),Image.LANCZOS); nm='sw-clad-'+k.replace('_','-'); c.save(f'{IM}{nm}-320.webp',quality=84); c.save(f'{IM}{nm}-320.avif',quality=66)
