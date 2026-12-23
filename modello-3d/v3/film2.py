"""Film 'La casa che si apre': dai fotogrammi renderizzati, con suono originale sintetizzato."""
import cv2,numpy as np,subprocess,glob,os
exec(open('/home/claude/work/v3/pack.py').read().split('# apertura')[0])
W,H=1600,900; fps=30
rd=lambda p,g=True:(lambda a:cv2.resize(grade(a) if g else a,(W,H),interpolation=cv2.INTER_CUBIC))(cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB))
pl=grade(cv2.cvtColor(cv2.imread('anim/plate.png'),cv2.COLOR_BGR2RGB)); x0,y0=round(.02*W),round(.26*H); cw,ch=round(.82*W),round(.52*H)
A=[]
for i in range(72):
    c=grade(cv2.cvtColor(cv2.imread(f'anim/c{i:03d}.png'),cv2.COLOR_BGR2RGB)); f=pl.copy(); f[y0:y0+ch,x0:x0+cw]=cv2.resize(c,(cw,ch),interpolation=cv2.INTER_CUBIC); A.append(f)
E=[cv2.resize(np.asarray(eg(Image.open(p),i/50)),(W,H),interpolation=cv2.INTER_CUBIC) for i,p in enumerate(sorted(glob.glob('enter51/e*.png')))]; T=rd('out/campagna-tramonto.png'); N=rd('out/campagna-notte.png')
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
cache={}
def flow(S,i):
    k=(id(S),i)
    if k not in cache:
        cache.clear(); a,b=[cv2.resize(cv2.cvtColor(S[j],cv2.COLOR_RGB2GRAY),(W//2,H//2)) for j in (i,i+1)]; cache[k]=[cv2.resize(dis.calc(p,q,None),(W,H))*2 for p,q in ((a,b),(b,a))]
    return cache[k]
def at(S,u):
    u=min(max(u,0),len(S)-1); i=int(u); t=u-i
    if t<.04 or i>=len(S)-1: return S[i]
    f,g=flow(S,i); a=cv2.remap(S[i],gx-f[...,0]*t,gy-f[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b=cv2.remap(S[i+1],gx-g[...,0]*(1-t),gy-g[...,1]*(1-t),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(a,1-t,b,t,0)
logo=Image.open('/tmp/sorgente/sito/public/img/opla_white_payoff.png').convert('RGBA'); lw=620; logo=logo.resize((lw,round(logo.height*lw/logo.width)),Image.LANCZOS); end=Image.new('RGB',(W,H),(16,17,20)); end.paste(logo,((W-lw)//2,(H-logo.height)//2),logo); end=np.asarray(end)
ss=lambda t,a,b:(lambda k:k*k*(3-2*k))(min(1,max(0,(t-a)/(b-a))))
# tempi: 0-1 chiusa | 1-9 apertura | 9.6-10.8 arredo | 12-13.6 sera | 14.6-20.6 ingresso | 21.4-22.4 logo | 25 fine
D=25.; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','noise=c0s=5:c0f=t+u','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','/tmp/film2_v.mp4'],stdin=subprocess.PIPE)
for n in range(int(D*fps)):
    t=n/fps
    if t<14.4:
        f=at(A,(t-1)/8*71)
        k=ss(t,9.4,10.8); f=cv2.addWeighted(f,1-k,T,k,0) if k>0 else f; k=ss(t,12,13.6); f=cv2.addWeighted(f,1-k,N,k,0) if k>0 else f
        z=1+.045*ss(t,0,14.4); f=cv2.warpAffine(f,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.45]]),(W,H),flags=cv2.INTER_LINEAR)
        zN=z
    else:
        u=(t-14.4)/6.2; f=at(E,ss(u,0,1)*.6*50+min(1,u)*.4*50); z=1+.045*(1-ss(t,14.4,16.4)); f=cv2.warpAffine(f,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.45]]),(W,H),flags=cv2.INTER_LINEAR); k=ss(t,14.4,14.9)
        if k<1: f=cv2.addWeighted(cv2.warpAffine(N,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.45]]),(W,H)),1-k,f,k,0)
        k=ss(t,21.2,22.1); f=cv2.addWeighted(f,1-k,end,k,0) if k>0 else f
        k=ss(t,24.3,24.95); f=cv2.addWeighted(f,1-k,np.zeros_like(f),k,0) if k>0 else f
    p.stdin.write(np.ascontiguousarray(f).tobytes())
p.stdin.close(); p.wait()
# ---- suono
sr=44100; M=int(D*sr); L=np.zeros((M,2)); V=np.zeros((M,2)); R=np.random.default_rng(4); hz=lambda m:440*2**((m-69)/12)
def add(sig,t,g=1,pan=0,wet=.35):
    i=int(t*sr); n=min(len(sig),M-i); 
    if n<=0:return
    s=np.stack([sig[:n]*math_c(pan),sig[:n]*math_s(pan)],1)*g; L[i:i+n]+=s; V[i:i+n]+=s*wet
math_c=lambda p:np.cos((p+1)*np.pi/4); math_s=lambda p:np.sin((p+1)*np.pi/4)
def tone(f,d,a=.01,ty='sin',slide=1.):
    t=np.arange(int(d*sr))/sr; ph=2*np.pi*f*(t if slide==1 else d*(slide**(t/d)-1)/np.log(slide)); w=np.sin(ph) if ty=='sin' else 2/np.pi*np.arcsin(np.sin(ph)); return w*np.minimum(t/a,1)*np.exp(-t*5/d)
def felt(m,t,g,pan=0):
    f=hz(m); add(tone(f,3.4,.018),t,g,pan,.6); add(tone(f*2.001,1.8,.014),t,.3*g,pan,.6); add(tone(f*3.003,.9),t,.09*g,pan,.6)
def lp(x,fc):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X/(1+(fr/fc)**4)**.5,len(x))
def pad(ms,t,d,g):
    tt=np.arange(int(d*sr))/sr; e=np.sin(np.pi*tt/d)**1.2; s=sum(2/np.pi*np.arcsin(np.sin(2*np.pi*hz(m)*2**(c/1200)*tt+R.uniform(0,6))) for m in ms for c in(-5,6)); add(lp(s,900)*e,t,g,0,.7)
w=np.cumsum(R.normal(0,1,M)); w=w-lp(w,18); w=lp(w,620); w/=np.abs(w).max(); en=np.interp(np.arange(M)/sr,[0,1,13,14.5,17.5,19,24.4,25],[0,.09,.085,.07,.04,.012,.01,0])*(1+.35*np.sin(np.arange(M)/sr*.9)); L+=np.stack([w*en,np.roll(w,900)*en],1)
C=[([50,57,61,64,66],0,8.6),([47,54,57,61,64],6.6,7.4),([43,50,54,57,61],12,7),([45,52,54,59,61],17.0,5.2),([50,57,62,66,69],20.8,4.2)]
for c,t,d in C: pad(c,t,d,.019); add(tone(hz(c[0]-12),d,.9),t,.10,0,.2)
for t,m,p in [(1.6,74,-.3),(3.0,78,0),(4.6,81,.3),(6.2,76,-.2),(7.4,73,.2),(9.2,74,-.4),(9.5,78,-.2),(9.8,81,0),(10.1,86,.2),(12.6,71,-.3),(13.6,78,.2),(15.2,74,0),(16.8,69,-.2),(18.4,76,.2),(19.8,73,0)]: felt(m,t,.10,p)
# meccanica
n=int(8.2*sr); tt=np.arange(n)/sr; sp=np.interp(tt/8,[0,.05,.16,.29,.33,.44,.56,.6,.69,.80,.84,.91,1],[0,.6,1,.15,.7,1,.15,.7,1,.15,.7,1,0]); mo=lp(((tt*47)%1-.5)+.6*np.sin(2*np.pi*94.6*tt)+.5*R.normal(0,1,n),330)*sp; add(mo,1.,.075,0,.3)
def clunk(t,g=1): add(tone(86,.36,.004,slide=.55),t,.42*g,0,.4); add(lp(R.normal(0,1,int(.14*sr)),900)*np.exp(-np.arange(int(.14*sr))/sr*30),t,.12*g); add(tone(612,.2,.002,'tri'),t,.03*g); add(tone(1371,.14,.002),t,.014*g)
for t in (3.55,5.6,7.5,9.0): clunk(t)
for i,t in enumerate((12.2,12.6,13.0)): add(tone(2350,.05,.002,'tri'),t,.03,(-.4,0,.4)[i]); felt(81+i*2,t+.03,.045,(-.4,0,.4)[i])
add(tone(420,.08,.002,'tri'),15.4,.07); add(lp(R.normal(0,1,int(1.1*sr)),700)*np.sin(np.pi*np.arange(int(1.1*sr))/(1.1*sr)),15.5,.03)
# firma sonora
s=21.5; add(tone(hz(38),1.1,.10),s,.24); add(tone(hz(57),.7,.09,'tri'),s,.10); k=s+.62; add(tone(hz(50),2.,.012),k,.18); [felt(n_,k+i*.045,.12-.015*i,(i-1.5)*.35) for i,n_ in enumerate((66,69,74,78))]; add(tone(hz(90),1.6,.2),k+.2,.014)
ir=R.normal(0,1,(int(2.8*sr),2))*np.exp(-np.arange(int(2.8*sr))/sr*2.2)[:,None]; nf=1<<int(np.ceil(np.log2(M+len(ir)))); wet=np.stack([np.fft.irfft(np.fft.rfft(V[:,c],nf)*np.fft.rfft(ir[:,c],nf),nf)[:M] for c in(0,1)],1); wet*=.35/np.sqrt((ir**2).sum(0).mean()); X=L+wet; X*=np.interp(np.arange(M)/sr,[0,.3,24.4,25],[0,1,1,0])[:,None]; X=np.tanh(X/np.abs(X).max()*1.5)*.82
import wave; wv=wave.open('/tmp/film2.wav','wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((X*32767).astype(np.int16).tobytes()); wv.close()
os.system('ffmpeg -v error -y -i /tmp/film2_v.mp4 -i /tmp/film2.wav -c:v libx264 -crf 24 -preset slow -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest /home/claude/work/v3/out/film_apertura.mp4'); print('T film',os.path.getsize('/home/claude/work/v3/out/film_apertura.mp4')//1024,'KB')
