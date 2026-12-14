from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np, random
rng=np.random.default_rng(3)
def smooth_noise(h,w,sx,sy,seed):
    r=np.random.default_rng(seed)
    small=r.random((max(2,int(h/sy)),max(2,int(w/sx))))
    im=Image.fromarray((small*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)
    return np.asarray(im).astype(np.float32)/255
def wood_planks(base, out, W=2048, H=2048, plank_h=171, plank_len=(900,1600), contrast=0.22, seed=1, groove=(0,0,0), gw=2):
    random.seed(seed)
    base=np.array(base,dtype=np.float32)/255
    img=np.zeros((H,W,3),np.float32)
    for yi,y in enumerate(range(0,H,plank_h)):
        x=-random.randint(0,800)
        while x<W:
            ln=random.randint(*plank_len)
            g1=smooth_noise(plank_h,ln,300,4,random.randint(0,99999))
            g2=smooth_noise(plank_h,ln,60,1.5,random.randint(0,99999))
            g=0.6*g1+0.4*g2
            tone=random.uniform(0.9,1.08)
            col=base[None,None,:]*(1-contrast/2+contrast*g[...,None])*tone
            xa,xb=max(0,x),min(W,x+ln); ya,yb=y,min(H,y+plank_h)
            img[ya:yb,xa:xb]=col[:yb-ya, xa-x:xb-x]
            img[ya:yb,max(0,x):max(0,x)+gw]*=0.75
            x+=ln
        img[y:y+gw]*=0.7
    Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(out)
def swatch_mean(path, box):
    im=Image.open(path).convert('RGB').crop(box); a=np.asarray(im).reshape(-1,3); return tuple(np.median(a,0)/255*255)
p29='cimg/p29_1.jpeg'
light=swatch_mean(p29,(905,120,1000,185)); nat=swatch_mean(p29,(910,330,1000,410)); dark=swatch_mean(p29,(310,560,400,640))
print(light,nat,dark)
wood_planks(light,'tex/spc_light.png',seed=1)
wood_planks(nat,'tex/spc_natural.png',seed=2)
wood_planks(dark,'tex/spc_dark.png',seed=3,contrast=0.28)
# cladding long planks from WPC swatches
def clad(src,out,tint=None,bright=1.0,plank_h=128,seed=1):
    random.seed(seed)
    s=Image.open(src).convert('RGB'); s=s.resize((s.width*3,s.height*3),Image.LANCZOS)
    W=H=2048; tex=Image.new('RGB',(W,H))
    for y in range(0,H,plank_h):
        sy=random.randint(0,s.height-plank_h//2-1)
        strip=s.crop((0,sy,s.width,sy+plank_h//2)).resize((W,plank_h),Image.LANCZOS)
        if random.random()<.5: strip=strip.transpose(Image.FLIP_LEFT_RIGHT)
        strip=ImageEnhance.Brightness(strip).enhance(random.uniform(0.94,1.05)*bright)
        tex.paste(strip,(0,y))
    d=ImageDraw.Draw(tex)
    for y in range(0,H,plank_h):
        d.rectangle([0,y,W,y+4],fill=(20,16,14)); d.rectangle([0,y+5,W,y+6],fill=(70,60,52))
    if tint: tex=Image.blend(tex,Image.new('RGB',tex.size,tint),0.28)
    tex.save(out)
clad('tex/wpc_palissandro.png','tex/clad_hero.png',tint=(92,60,40),bright=0.92)
for n,t in [('rovere',None),('teak',None),('ebano',None),('bianco_sporco',None),('canfora',None),('noce',None),('acero',None)]:
    clad(f'tex/wpc_{n}.png',f'tex/clad_{n}.png',tint=t)
# white smooth cladding (lamiera bianco/grigio chiaro)
clad('tex/lam_grigio_chiaro_7042.png','tex/clad_white.png',bright=1.08)
# anthracite lamiera
clad('tex/lam_grigio_ferro.png','tex/clad_anthracite.png',bright=1.6)
# stone texture tiled from pietra ricostruita (mirror tile 2x2)
s=Image.open('tex/lam_pietra_ricostruita.png').convert('RGB'); s=s.resize((s.width*2,s.height*2))
t=Image.new('RGB',(s.width*2,s.height*2)); t.paste(s,(0,0)); t.paste(s.transpose(Image.FLIP_LEFT_RIGHT),(s.width,0)); t.paste(s.transpose(Image.FLIP_TOP_BOTTOM),(0,s.height)); t.paste(s.transpose(Image.ROTATE_180),(s.width,s.height))
t.save('tex/stone.png')
# bark procedural
h,w=1024,1024
n1=smooth_noise(h,w,8,80,5); n2=smooth_noise(h,w,3,25,6); n3=smooth_noise(h,w,60,60,7)
v=0.5*n1+0.3*n2+0.2*n3
col=np.stack([0.28+0.25*v,0.25+0.22*v,0.20+0.17*v],-1)
Image.fromarray((col*255).astype(np.uint8)).save('tex/bark.png')
print('done')
