# newspaper match-cut: many real article pages, the shared phrase locked in the middle under one red ink mark, cuts get faster
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from look import *
cfg=json.load(open(sys.argv[1],encoding='utf8'));P=json.load(open('pages.json'));PW=cfg['phrase_px'];OR=cfg['order'];A,B=cfg['voice'];hold=cfg['hold_at']-A;first=cfg['first_cut']-A;L=B-A+cfg.get('tail',.4);N=int(L*FPS)
fib=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.0);fib/=fib.std()
big=cv2.resize(rng.normal(0,1,(28,48)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);big/=big.std()
S=1.14        # pages are laid out a little bigger than the frame so the slow push stays sharp
def page(k):
    v=P[k];q=v['q'][0];im=cv2.imread(k+'.png');d=im.shape[1]/v.get('vw',1280);s=PW*S/(q[2]*d);cx,cy=(q[0]+q[2]/2)*d,(q[1]+q[3]/2)*d;w,h=int(W*S),int(H*S)
    bg=np.median(im[int(q[1]*d):int((q[1]+q[3])*d),int(max(0,q[0]-20)*d):int((q[0]+q[2]+20)*d)].reshape(-1,3),0)
    f=cv2.warpAffine(cv2.GaussianBlur(im,(0,0),max(.01,.42/s)) if s<.95 else im,np.float32([[s,0,w/2-cx*s],[0,s,h/2-cy*s]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=[float(x) for x in bg])
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;b=float(bg@[.114,.587,.299])/255
    if b<.5:g=1-g;b=1-b
    g=np.clip(g/max(b,.5),0,1);g=np.where(g<.93,g**1.9,g)
    # letters of the headline as deep black ink, photos as print dots
    y,x=np.mgrid[0:h,0:w];dot=(np.sin((x+y)*np.pi/5)*np.sin((x-y)*np.pi/5)+1)/2;soft=cv2.GaussianBlur(g,(0,0),6);ph=np.clip(1-np.abs(soft-.5)*2.6,0,1)
    g=g*(1-ph*.35)+ph*.35*np.clip((soft-dot*.8+.4)*2.2,0,1)
    row=g[int(h/2-q[3]*d*s*.36):int(h/2+q[3]*d*s*.36),:int(w/2)];inkc=np.where(row.min(0)<.45)[0];lo=0;edge=w/2-PW*S/2;last=edge
    for c in inkc[::-1]:
        if c>edge:continue
        if last-c>PW*S*.16:break
        last=c
    return g.astype(np.float32),(last-w/2)/S,q[3]*d*s/S
def redink(w,h,seed):   # a real marker stroke: three passes, dry streaks along the stroke, soaked ends, rough edges
    r=np.random.default_rng(seed);y,x=np.mgrid[0:h,0:w].astype(np.float32)
    st=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=70,sigmaY=1.1);st/=st.std();bl=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),9);bl/=bl.std();fi=r.normal(0,1,(h,w)).astype(np.float32)
    ew=cv2.GaussianBlur(r.normal(0,1,(1,w)).astype(np.float32),(0,0),14)[0];ew=ew/ew.std()*2.4;ey=cv2.GaussianBlur(r.normal(0,1,(h,1)).astype(np.float32),(0,0),3)[:,0];ey=ey/ey.std()*5
    a=np.clip((y-7-ew)/2,0,1)*np.clip((h-8+ew[::-1]-y)/2,0,1)*np.clip((x-14-ey[:,None])/3,0,1)*np.clip((w-15+ey[::-1,None]-x)/3,0,1)
    d=.86+.09*st+.05*bl+.03*fi;d*=1-.55*np.clip(st-1.35,0,1);b=np.abs(((y/h*3)%1)-.0);d+=.07*(np.minimum(b,1-b)<.05);return a*np.clip(d,.25,1.0)
if __name__=='__main__':
    n=len(OR)-1;f0,h0=round(first*FPS),round(hold*FPS);cf=[f0]      # frames: first articles as slow as he liked, then a machine gun
    for g in cfg['slow_gaps']:cf.append(cf[-1]+g)
    rest=h0-cf[-1];fast=[]
    while sum(fast)<rest:fast.append(2 if len(fast)<cfg['twos'] else 1)
    for g in fast:cf.append(min(h0,cf[-1]+g))
    cf=sorted(set(cf));cuts=[c/FPS for c in cf];need=len(cuts)+1;mid=OR[1:-1];print('cuts',len(cuts),'articles',len(OR),cf)
    pc={k:page(k) for k in OR};sq=[OR[0]]+[mid[i%len(mid)] for i in range(need-2)]+[OR[-1]];pg=[pc[k] for k in sq]
    hh=int(max(p[2] for p in pg)*1.12);ink=redink(PW+64,hh,2);fl=pg[-1][1];lw=int(PW/2+32-fl+34);inkL=redink(lw,hh,2);p=writer(cfg['name']+'_pic.mp4')
    yy2=np.abs(np.mgrid[0:H,0:W][0]-H/2)/(H/2);mask=np.clip((yy2-.34)/.5,0,1)[:,:,None].astype(np.float32)
    for j in range(N):
        t=j/FPS;k=sum(t>=c-1e-6 for c in cuts);g=pg[k][0];z=(1+.10*t/L+.03*ease(hold,L,t))/S;px=-(pg[-1][1]+PW/2)/2*z*S*ease(hold+.05,hold+1.15,t)   # the camera slides so the whole line ends in the middle
        f=cv2.warpAffine(g,np.float32([[z,0,W/2-g.shape[1]/2*z+px],[0,z,H/2-g.shape[0]/2*z]]),(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR,borderValue=1.)
        off=(k*173)%400;tone=.91+.009*np.roll(big,off,1)+.034*np.roll(fib,off,0)+[0,-.025,.015,-.012][k%4]
        ink3=f[:,:,None]*(1-.07)+.07;c=ink3*np.stack([tone*.86,tone*.955,tone],2)*255
        c=c*(1-mask)+cv2.GaussianBlur(c.astype(np.float32),(0,0),5)*mask
        q=ease(.10,first-.06,t);zz=z*S
        if t>=hold:im,ww,x1=inkL,ease(hold+.05,hold+.55,t)*(lw-(PW+64))+(PW+64),PW/2+32;sw=1
        else:im,ww,x1=ink,PW+64,PW/2+32;sw=q
        a=np.zeros((H,W),np.float32);iw=im.shape[1];M=np.float32([[zz,0,W/2+(x1-iw)*zz+px],[0,zz,H/2-hh/2*zz]]);a=cv2.warpAffine(im.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR)
        xl=W/2+(x1-ww)*zz+px;X=np.arange(W,dtype=np.float32)
        if t<hold:a*=np.clip((xl+ (ww*zz)*sw-X)/10+.5,0,1)[None]
        else:a*=np.clip((X-xl)/10+.5,0,1)[None]
        red=np.array([34,38,226],np.float32)/255;c=c*(1-a[:,:,None]*(1-red)*(1+.03*fib[:,:,None]))
        fr=finish(c,j,sat=1.);p.stdin.write(fr.tobytes())
    p.stdin.close();p.wait()
    n=int(L*SR);r=-20;v=np.zeros((n,2));add(v,fade(level(snd(cfg['voice_file'],A,B-A),r)),0)
    pap=['Old Book Page.wav','Paper Tear.mp3'];sh=['Shutter 4.wav','Chunky Shutter 1.wav','Shutter 2.mp3','Chunky Shutter 2.wav']
    q0=cuts[len(cfg['slow_gaps'])]
    cu=[dict(at=q0,file='IRL/Marker Pencil Write.mp3',db=-30,align='start',dur=.2),dict(type='bed',at=0,to=hold,file='Ambience SFX/Deep Bass Drone 2.mp3',db=-7,fade_in=.2,fade_out=.08,env=[[0,-5],[hold,3]]),dict(at=.12,file='IRL/Paper Tear 2.mp3',db=-15,align='start',dur=.5),dict(at=hold,file='Risers/Speeding Riser.mp3',db=-12,align='end',dur=2),
      dict(at=hold,file='Cinematic Hit 3.mp3',db=-4,dur=3),dict(at=hold,file='SaaS-sound-design/Impact, Bass.wav',db=-5),dict(at=hold+.08,file='IRL/Paper Tear 2.mp3',db=-12,align='start',dur=.55),dict(type='bed',at=hold+.2,to=L,file='Ambience SFX/Deep Bass Drone 1.mp3',db=-10,fade_in=.5,fade_out=.3)]
    for i,c in enumerate(cuts):cu+=[dict(at=c,file=sh[i%4],db=-12-(5 if i>4 else 0)+min(5,i*.25),align='start',dur=.3,pan=(-.25 if i%2 else .25)),dict(at=c,file='IRL/Old Book Page.wav',db=-11-(3 if i>4 else 0),align='peak',dur=.4,pitch=1+.05*(i%4))]
    fx=level(sfx(cu,cfg['name']+' SFX.wav',L),r-6);wav(cfg['name']+' SFX.wav',fx);mu=level(his(A,L),r-18);m=v+fx+mu;m[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None];final(cfg['name']+'_pic.mp4',m,cfg['name']+'_v2.mp4');print(N,L)
