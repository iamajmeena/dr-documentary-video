# name montage: his "Opus 5.6", then 14 other people say it, cuts get faster, then the wall of all of them at once
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from look import *
V='vid/op/'
# 15 clips: file (without .mp4), second the word starts, second it ends, name on screen, crop (zoom, x, y) or None
C=[(f'person{k:02d}',1.00,2.05,f'Channel {k+1}',None) for k in range(15)]
TITLE='person00'          # clip that lies under the host's own word
A0,A1,B0,B1=41.225,42.345,42.362,46.80;SP=1.12     # host: word from A0 to A1, his next words B0 to B1 (seconds in myvoice.wav). A1 sits after the closing 's' of his "six": cutting earlier made it sound like 5.6 again
iv=[.80,.74,.68,.62,.56,.50,.45,.41,.37,.34,.31,.29,.27,.26];st=[A1-A0+.10]
for d in iv:st.append(st[-1]+d)
TW=st[-1];TV=TW+1.45;L=TV+(B1-A1)+.35;N=int(L*FPS)
if __name__=='__main__':
    order=C;hi=[];lo=[]
    for k,(f,a,b,n,c) in enumerate(order):
        d=(st[k+1] if k<14 else TW+.6)-st[k];hi.append(frames(V+f+'.mp4',a-.04,int(d*FPS)+3,crop=c));lo.append(frames(V+f+'.mp4',max(0,a-.3),50,640,360))
    title=frames(V+TITLE+'.mp4',.9,60)
    tags=[text(o[3],34,False) for o in order]
    p=writer('opus_pic.mp4');G=16;cw=(W-6*G)/5;ch=cw*9/16;top=(H-3*ch-2*G)/2
    cell=lambda k:(G+(k%5)*(cw+G),top+(k//5)*(ch+G))
    pos=[7,1,13,5,9,3,11,0,14,6,8,2,12,4,10]     # where each person sits; the last one (row 3, first column) is where the pull-back starts
    from concurrent.futures import ThreadPoolExecutor;cv2.setNumThreads(1)
    def one(j):
        t=j/FPS
        if t<st[0]:
            z=1+.05*t/st[0];f=cv2.resize(title[min(j,59)],None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR);y=(f.shape[0]-H)//2;x=(f.shape[1]-W)//2;f=f[y:y+H,x:x+W].copy();f=printed(f,j,.6)
        elif t<TW:
            k=max(i for i in range(14) if st[i]<=t+1e-6);q=t-st[k];z=1+.07*q/iv[k]*(1+k*.05);src=hi[k][min(int(q*FPS*SP),len(hi[k])-1)]
            f=cv2.resize(src,None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR);y=(f.shape[0]-H)//2;x=(f.shape[1]-W)//2;f=slip(printed(f[y:y+H,x:x+W],j,.6),int(round(q*FPS)) if k else 9);put(f,tags[k],70,H-120)
        else:
            q=t-TW;e=ease(0,.95,q);x0,y0=cell(10);zz=(W/cw)*(1-e)+e*(1.0-.05*ease(1.2,6,q)) if e<1 else 1.0-.05*ease(1.2,6,q)
            zz=np.exp(np.log(W/cw)*(1-e)+np.log(1.5)*e)*(1-.10*ease(.95,6.5,q));cx=(x0+cw/2)*(1-e)+W/2*e;cy=(y0+ch/2)*(1-e)+H/2*e
            f=np.full((H,W,3),(17,17,18),np.uint8)
            for k in range(15):
                x,y=cell(pos[k]);X=(x-cx)*zz+W/2;Y=(y-cy)*zz+H/2;w=cw*zz;h=ch*zz
                if X>=W or Y>=H or X+w<=0 or Y+h<=0:continue
                m=int(q*FPS*SP)+7;m=m%98;m=m if m<49 else 98-m;s=lo[k][min(m,49)]
                if k==14 and q<.5:s=hi[14][min(int(q*FPS*SP),len(hi[14])-1)]
                M=np.float32([[w/s.shape[1],0,X],[0,h/s.shape[0],Y]]);r=[max(0,int(X)),max(0,int(Y)),min(W,int(X+w)),min(H,int(Y+h))]
                M[:,2]-=r[:2];s2=cv2.GaussianBlur(s,(0,0),.6) if w<600 and s.shape[1]<700 else s
                f[r[1]:r[3],r[0]:r[2]]=cv2.warpAffine(s2,M,(r[2]-r[0],r[3]-r[1]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            u=ease(TV-.1,TV+1.6,t);f=printed(f,j,.6+.35*u,dark=.16*u)      # colour drains when he says everyone is scared
        return f.tobytes()
    with ThreadPoolExecutor(8) as P:
        for x in P.map(one,range(N)):p.write(x)
    p.stdin.close();p.wait()
    n=int(L*SR);ppl=np.zeros((n,2));vo=np.zeros((n,2))
    a=snd('myvoice.wav',A0,A1-A0);b=snd('myvoice.wav',B0,B1-B0);r=-20;add(vo,fade(level(a,r)),0);add(vo,fade(level(b,r)),TV)
    for k,(f,x,y,_,_) in enumerate(order):
        s=fade(level(snd(V+f+'.mp4',x-.02,y-x+.03,SP),r-.5),.01,.05);nxt=st[k+1]-st[k] if k<14 else 9;g=np.ones(len(s));i=int(nxt*SR);g[i:]=.5;g=np.convolve(np.pad(g,2400,'edge'),np.ones(2400)/2400,'same')[2400:-2400]
        add(ppl,s*g[:,None],st[k])
    for k,(f,x,y,_,_) in enumerate(order[:14]):add(ppl,fade(level(snd(V+f+'.mp4',x-.02,y-x+.03,SP),r-12)),TW+.12+.012*(k%5))
    D='Shutters/';cu=[dict(type='bed',at=0,to=TW+.9,file='Ambience SFX/Deep Bass Drone 2.mp3',db=-6,fade_in=.3,fade_out=.2,env=[[0,-6],[TW,3]]),dict(at=TW,file='Risers/Speeding Riser.mp3',db=-10,align='end',dur=4),
      dict(at=TW+.1,file='SaaS-sound-design/Impact, Bass.wav',db=-3),dict(at=TW+.35,file='Whoosh Deep Light 2.wav',db=-6),dict(at=TV-.08,file='SUBDROP_LOW_004.wav',db=-6,dur=3),
      dict(type='bed',at=TV,to=L,file='Ambience SFX/Deep Bass Drone 1.mp3',db=-9,fade_in=.6,fade_out=.4),dict(at=TV+(B1-A1-.82),file='Special (Saas)/Negative.wav',db=-9)]
    sh=['Shutter 4.wav','Chunky Shutter 1.wav','Shutter 2.mp3','Chunky Shutter 2.wav'];cu+=[dict(at=st[k],file=sh[k%4],db=-13+k*.35,align='start',dur=.35,pan=(-.3 if k%2 else .3)) for k in range(14)]
    fx=sfx(cu,'opus SFX.wav',L);fx=level(fx,r-7);wav('opus SFX.wav',fx);mu=level(his(A0,L),r-18);m=vo+ppl+fx+mu;m[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]
    final('opus_pic.mp4',m,'opus_v2.mp4');json.dump(dict(cuts=st,wall=TW,voice_back=TV,length=L),open('opus_times.json','w'));print(N,L,st)
