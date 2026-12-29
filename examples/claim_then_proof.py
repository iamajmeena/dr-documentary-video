# claim, then proof: his line about the stocks with real news low under it, then the same voices come up loud one after the other
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from look import *
V='vid/st/';A,B=54.06,61.60
LOW=[('low0',1.,1.95,'CHANNEL A',None),('low1',1.,1.95,'CHANNEL B',(1.6,.5,0)),('low2',1.,1.75,'CHANNEL C',None),('low3',1.,1.89,'CHANNEL D',None)]
# clip, from, to, name, crop, caption, word under the red ink, when that word is spoken (clip time), speed
LOUD=[('loud0',2.12,5.36,'NEWS CHANNEL',(1.42,.5,0),'“THE LONG SENTENCE OF THE ANCHOR”','ANCHOR',3.5,1.),
('loud1',1.,3.8,'CHANNEL E',None,'“IT CRASHED FOR THE SECOND TIME”','CRASHED',2.9,1.25),
('loud2',0,2.24,'CHANNEL F',None,'“THE BUBBLE IS BURSTING”','BURSTING',.9,1.25),
('loud3',0,1.98,'CHANNEL G',None,'“THE BUBBLE HAS BURST”','BURST',1.44,1.2)]
seg=[];t=0
for f,a,d,n,c in LOW:seg.append((t,d,f,a,n,c,None,None,0,1.));t+=d
T1=t
for f,a,b,n,c,cap,key,kt,sp in LOUD:seg.append((t,(b-a)/sp,f,a,n,c,cap,key,(kt-a)/sp,sp));t+=(b-a)/sp
L=t+.6;N=int(L*FPS)
grad=np.clip((yy/H-.55)/.45,0,1)[:,:,None].astype(np.float32)*.9
from concurrent.futures import ThreadPoolExecutor;POOL=ThreadPoolExecutor(8);cv2.setNumThreads(1)
p=writer('crash_pic.mp4');j=0;PIC='sound' not in sys.argv      # python crash.py sound = only the sound again
for i,(s,d,f,a,n,c,cap,key,kt,sp) in enumerate(seg if PIC else []):
    e=N if i==len(seg)-1 else int(round((s+d)*FPS));m=e-j;fr=frames('./'+V+f+'.mp4',a,int(m*sp)+2,crop=c)
    mb=fr[:12,::16,::16].mean((1,2,3));ok=int(np.argmax(mb>.85*fr[12:20,::16,::16].mean())) if m>20 else 0
    if ok:fr=np.concatenate([np.repeat(fr[ok:ok+1],ok,0),fr[ok:]])     # a clip that fades in from black starts on its first full frame
    tg=text(n or ' ',30,False);cp=text(cap,92) if cap else None
    if cap:kx,kw=word_span(cap,key,92);ink=redink(int(kw+58),cp.shape[0]+16,i)
    def one(q,j0=j):
        z=1+(.07 if cap else .05)*q/m;x=cv2.resize(fr[min(int(q*sp),len(fr)-1)],None,fx=z,fy=z);y0=(x.shape[0]-H)//2;x0=(x.shape[1]-W)//2;x=x[y0:y0+H,x0:x0+W]
        if cap:x=(x*(1-grad)).astype(np.uint8)
        x=slip(printed(x,j0+q,.85 if cap else .9,0 if cap else .18),q);u=ease(0,.28 if cap else .45,q/FPS)
        if cap:
            X=(W-cp.shape[1])/2;stroke(x,ink,X+kx-29,H-250-8,ease(kt-.04,kt+.24,q/FPS));put(x,cp,X,H-250+10*(1-u),u,7*(1-u));put(x,tg,(W-tg.shape[1])/2,H-126,u)
        else:put(x,tg,(W-tg.shape[1])/2,H-126,u)
        return x.tobytes()
    for x in POOL.map(one,range(m)):p.stdin.write(x)
    j=e
PIC and (p.close(),p.wait())
n=int(L*SR);r=-20;vo=np.zeros((n,2));lo=np.zeros((n,2));add(vo,fade(level(snd('myvoice.wav',A,B-A),r)),0)
for s,d,f,a,_,_,cap,_,_,sp in seg:add(lo,fade(level(snd('./'+V+f+'.mp4',a,d*sp,sp),r if cap else r-13),.012,.05),s)
I='Detail SFX/IRL/';D='Detail SFX/UI/'
cu=[dict(type='bed',at=0,to=T1+3,file='Ambience SFX/Deep Bass Drone 3.mp3',db=-9,fade_in=.4,fade_out=1),dict(type='bed',at=T1+2.5,to=L,file='Ambience SFX/Deep Bass Drone 1.mp3',db=-10,fade_in=1,fade_out=.5),
 dict(at=T1,file='Risers/Deep Low RIser.mp3',db=-10,align='end',dur=2),dict(at=T1,file='Cinematic Hit 4.mp3',db=-5,dur=3)]
cam=['CAMERA_001.wav','CAMERA_007.wav','CAMERA_013.wav','CAMERA_018.wav','CAMERA_028.wav','CAMERA_039.wav']
for i,x in enumerate(seg):          # every cut: a sheet of paper lands, a press camera fires
    if i:cu+=[dict(at=x[0],file=I+['Old Book Page.wav','Paper Tear 2.mp3'][i%2],db=-9,align='peak',dur=.5,pan=(-.3 if i%2 else .3)),dict(at=x[0]+.03,file='Camera/'+cam[i%6],db=-12,align='peak',dur=.5,pan=(.4 if i%2 else -.4))]
    if x[6]:cu.append(dict(at=x[0]+x[8]-.02,file=I+'Marker Pencil Write.mp3',db=-8,align='start',dur=.34,pitch=1+.05*(i%3)))
K=[x[0]+x[8] for x in seg if x[6]]            # when each key word is spoken: its own blow, the last one the biggest
for i,t in enumerate(K):cu.append(dict(at=t,file=['SaaS-sound-design/Impact, Bass.wav','Ground Crack.mp3',I+'Glass Shatter.wav'][i%3],db=-8,dur=1.2))
cu.append(dict(at=K[-1],file='Cinematic Hit 3.mp3',db=-5))
fx=level(sfx(cu,'crash SFX.wav',L),r-7);wav('crash SFX.wav',fx);mu=level(his(A,L),r-18);m=vo+lo+fx+mu;m[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None];final('crash_pic.mp4',m,'crash_v2.mp4');print(N,L)
