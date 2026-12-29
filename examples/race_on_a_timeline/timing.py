# race v2: pic.mp4 (his three clips on his words) -> layers, road = his editing timeline, dolly zoom, print texture.
# python comp.py out.mp4 from to     |     python comp.py sheet.jpg j,j,j   (frames, 25 fps, 0 = 127.0 s)
import cv2,numpy as np,sys,re
from scipy.interpolate import PchipInterpolator as P
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080;U=1400;LEN=22;F=1900.
KA=[(127.0,0),(128.7,1.85),(131.0,7.75),(132.0,9.25),(134.5,11.34),(135.2,12.75),(135.75,13.667),(136.1,14.2)]
KB=[(135.4,16.35),(135.75,16.75),(136.4,17.75),(137.2,19.1),(140.0,23.95)]
sA,sB=[P([k[0] for k in K],[k[1] for k in K]) for K in (KA,KB)]
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1))
ease=lambda a,b,x:(lambda q:q*q*q*(q*(6*q-15)+10))(min(1,max(0,(x-a)/(b-a))))
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
# road seen by the camera, read off the frames: source second, vanishing point x,y, left and right edge at y=1080
f=lambda c,n:8*c+n/24
RD=[(f(0,54),561,-900,474,1950),(f(0,60),561,-737,474,1810),(f(0,66),762,-632,390,1766),(f(0,72),866,-470,286,1789),(f(0,80),904,-233,135,1900),(f(0,90),942,33,-130,2070),(f(0,105),988,288,-755,2630),(f(0,125),985,480,-2092,3718),(f(0,150),962,515,-1703,3615),(f(0,175),963,528,-1410,3395),(f(1,0),962,532,-1284,3062),(f(1,30),985,520,-1152,2981),(f(1,60),1000,505,-1020,3090),(f(1,90),985,520,-1051,2999),(f(1,150),985,520,-1051,2999)]
RR=[(f(2,76),1000,417,-1500,2850),(f(2,84),859,414,-1332,2760),(f(2,100),831,388,-820,2215),(f(2,120),828,382,-156,1968),(f(2,145),917,388,-102,1875),(f(2,170),927,388,-3,1913),(f(2,192),937,388,-6,1902)]
rd=lambda K:P([k[0] for k in K],np.array([k[1:] for k in K],float))
RD,RR=rd(RD),rd(RR)
sx=P([0,4,8,12,16,20,24,28,32,36,37,39,41,48],[0,-10,-21,-36,-55,-80,-112,-149,-197,-254,-275,-310,-345,-470])
def mips(p):
    a=cv2.imread(p,-1).astype(np.float32)/255;a[...,:3]*=a[...,3:];o=[]
    while a.shape[0]>40:o.append((a*255).astype(np.uint8));a=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
    return o
TA,TB=mips('tl_A.png'),mips('tl_B.png')
def tex(T,s,u,lv):
    out=np.zeros((H,W,4),np.float32);lv=np.clip(lv,0,len(T)-1.01);l0=np.floor(lv)
    for l in range(int(l0.min()),int(l0.max())+2):
        w=np.clip(1-np.abs(lv-l),0,1)
        if w.max()<=0:continue
        t=T[l];k=t.shape[0]/U;x=np.mod(s*U,LEN*U)*k;o=cv2.remap(t,x.astype(np.float32),(u*t.shape[0]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);out+=o.astype(np.float32)*w[...,None]
    return out/255
def ground(K,s,by,bx):   # screen -> road: across 0..1, distance along in road widths, px per width
    vx,vy,xl,xr=K(s);Y=np.maximum(by-vy,1.5);q=Y/(1080-vy);l=vx+(xl-vx)*q;r=vx+(xr-vx)*q;w=r-l
    ph=np.arctan((540-vy)/F);h=np.cos(ph)/((xr-xl)/(1080-vy));g=(F/w-h*np.sin(ph))/np.cos(ph)
    return (bx-l)/w,g,w,by>vy+2
gat=lambda K,s,y:float(ground(K,s,np.float32([[y]]),np.float32([[900]]))[1][0,0])
OFFC=17.35;TH=134.5
_t=np.arange(127,136.4,.01);_v=np.array([1.05*float(sA(x+.01)-sA(x))/.01 for x in _t])*(1-ss(134.5,135.15,_t));_S=np.cumsum(_v)*.01
S0=OFFC+gat(RD,float(sA(TH)),815)-np.interp(TH,_t,_S);Sf=lambda t:S0+np.interp(t,_t,_S)
_r=np.arange(137,140.1,.01);_Q=np.cumsum(2.3*(1-.55*ss(138.4,140,_r)))*.01;Sr=lambda t:19.2+np.interp(t,_r,_Q)
PF=P([f(0,54),f(0,66),f(0,80),f(0,105),f(0,125),f(0,191),f(1,30),f(1,60),f(1,80),f(1,90)],[700,694,560,548,590,742,776,852,800,800])   # playhead = front bumper of the supercar (y)
PR=P([f(2,76),f(2,100),f(2,120),f(2,145),f(2,170),f(2,192)],[740,724,712,708,650,585])                                             # then the 4x4 carries it
import glob
_f=glob.glob('fonts/*.ttf');FT=lambda s:ImageFont.truetype(_f[0],s)
SAFE=1500
def word(txt,size):
    fo=FT(size);b=fo.getbbox(txt);im=Image.new('L',(b[2]+80,int(size*1.5)));ImageDraw.Draw(im).text((40,10),txt,font=fo,fill=255);return np.asarray(im,np.float32)/255
# English line, size, y of the line, words with their times, out time
TT=[(150,112,[('THE',127.45),('RACE',127.53),('HAS',128.0),('CHANGED',128.2)],128.95),(235,205,[('THE',130.6),('FASTEST',130.76),('CAR',131.3)],132.0),(220,215,[('KNOW',132.6),('THE',133.3),('TRACK',133.7)],134.6),(215,175,[('THE',136.75),('RIGHT',136.95),('CAR',137.3)],139.75)]
WC={};WZ={}
def titles(t):
    A=np.zeros((H,W),np.float32)
    for n,(size,cy,ws,end) in enumerate(TT):
        if not(ws[0][1]-.05<t<end+.35):continue
        if n not in WC:
            z=1.
            for _ in range(2):
                WC[n]=[word(w,int(size*z)) for w,_ in ws];tt=sum(a.shape[1]-80 for a in WC[n])+int(size*z*.26)*(len(ws)-1);z*=min(1,SAFE/tt)
            WZ[n]=z
        size=int(size*WZ[n]);tot=sum(a.shape[1]-80 for a in WC[n])+int(size*.26)*(len(ws)-1);x=(W-tot)/2
        for a,(w,t0) in zip(WC[n],ws):
            q=ease(t0-.08,t0+.42,t);o=1-ease(end,end+.3,t)
            if q>0:
                b=a if q>.98 else cv2.GaussianBlur(a,(0,0),.1+14*(1-q))
                M=np.float32([[1,0,x-40],[0,1,cy-a.shape[0]*.5+(1-q)*46]]);A=np.maximum(A,cv2.warpAffine(b,M,(W,H))*q*o)
            x+=a.shape[1]-80+size*.26
    return A
def fill(I,m):   # what is behind the cars
    k=8;w=cv2.resize(1-m,(W//k,H//k),interpolation=cv2.INTER_AREA)[...,None];a=cv2.resize(I,(W//k,H//k),interpolation=cv2.INTER_AREA)*w;o=np.zeros_like(a);ww=np.zeros_like(w)
    for s in (2,5,12,30):
        b=cv2.GaussianBlur(a,(0,0),s);c=cv2.GaussianBlur(w,(0,0),s)[...,None];z=np.clip(1-ww*1.0,0,1)*np.clip(c*3,0,1);o+=b/np.maximum(c,1e-4)*z;ww=ww+z
    return cv2.resize(o/np.maximum(ww,1e-3),(W,H))
rng=np.random.default_rng(3);GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*1.7+cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),2.2)*2 for _ in range(6)]
wb=lambda sx_,sy_:cv2.GaussianBlur(np.pad(rng.normal(0,1,(H,W)).astype(np.float32),200,mode='wrap'),(0,0),sigmaX=sx_,sigmaY=sy_)[200:-200,200:-200]
FB=(lambda p,q:(p/p.std()+q/q.std())*.5)(wb(14,1.1),wb(50,50))   # paper fibre, tiles without a seam
a45=np.pi/4;px=6.0;HT=(np.cos(2*np.pi*(gx*np.cos(a45)+gy*np.sin(a45))/px)+np.cos(2*np.pi*(gx*np.sin(a45)-gy*np.cos(a45))/px))*.5
VG=1-.62*ss(.55,1.25,np.hypot((gx-960)/1100,(gy-540)/700))
def dust(k):
    r=np.random.default_rng(100+k);a=np.zeros((H,W),np.float32)
    for _ in range(26):cv2.circle(a,(int(r.integers(W)),int(r.integers(H))),int(r.integers(1,3)),float(r.uniform(.2,.7)),-1,cv2.LINE_AA)
    for _ in range(3):
        x,y=r.integers(W),r.integers(H);p=np.cumsum(r.normal(0,7,(14,2)),0)+[x,y];cv2.polylines(a,[p.astype(np.int32)],False,.4,1,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),.7)
def frame(j,I,m):
    t=127+j/25;I=I.astype(np.float32)/255;I3=I;m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.0);drone=j<44;rear=t>136.6
    s=float(sB(t) if rear else sA(min(t,136.1)))
    if 44<=j<53:m=m*0
    # --- cameras of the layers: K = far layer, C = cars
    zd=1.32+.85*ease(0,46,j) if j<48 else 1.
    if t<136.3:K=1+.10*ease(131,133.5,t)+.34*ease(132.9,134.12,t)-.38*ease(134.14,134.56,t)-.06*ease(134.6,135.9,t);C=1+.03*ease(131,133,t)+.05*ease(132.9,134.12,t)-.02*ease(134.14,134.5,t)-.06*ease(134.6,135.9,t)
    else:K=1+.10*ease(137,140.6,t);C=1-.02*ease(137,140.6,t)
    vx,vy=(960,540) if drone else (RR if rear else RD)(s)[:2]
    if j<48:bx,by=960+(gx-960)/zd-150*(1-ease(0,46,j)),545+(gy-545)/zd
    else:
        q=np.maximum(gy-vy,.5);r0=max(120.,(float(PR(s)) if rear else float(PF(min(s,f(1,90)))))-vy);rs=np.where(gy<=vy,(gy-vy)/K,np.where(q<r0,1/(K/q-(K-1)/r0),q));z=np.where(gy<=vy+.5,1/K,rs/q)
        bx=vx+(gx-vx)*z;by=vy+rs   # a true dolly zoom: the ground keeps its lines, distance is squeezed, sky and hills come forward
    d=t-TH;sh=(0,0)
    ux,uy=bx,by
    if 0<=d<.6:   # the hit shake is already in the picture; undo it for the road maths
        p=16*(1-d/.6)**2;ux=(bx-(-.03*W/2+p*np.sin(d*71)))/1.03;uy=(by-(-.03*H/2+p*np.cos(d*59)))/1.03
    plate=fill(I,cv2.dilate(m,np.ones((13,13)))) if not drone else I
    mm=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),2)[...,None];bg0=I if drone else I*(1-mm)+plate*mm
    rm=lambda A:cv2.remap(A,bx.astype(np.float32),by.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    B=np.clip(rm(bg0),0,1);L=B@np.float32([.114,.587,.299])
    # --- the timeline on the road
    N=3 if drone else 5;T=0;red=0
    for q in range(N):
        tt=t+.02*q/N
        if drone:
            n=float(sA(tt))*24;u=(uy-386)/320;sg=(ux-2*float(sx(n)))/320*1.0+3.1;lv=np.full((H,W),np.log2(U/(320*zd)),np.float32);on=np.ones((H,W),bool);g=np.zeros((H,W),np.float32);T=T+tex(TA,sg,u,lv)
            red=red+np.exp(-((sg-((float(CX(n))+20-2*float(sx(n)))/320+3.1))/.006)**2)
        elif not rear:
            u,g,w,on=ground(RD,s,uy,ux);sg=Sf(tt)-g;lv=np.log2(U/np.maximum(w,30))+np.clip(np.log2(np.maximum(g,.4)*1.1),0,1.6)*.55;T=T+tex(TB,sg,1-u,lv);gp=gat(RD,s,float(PF(min(s,f(1,90)))));red=red+np.exp(-((g-gp+.03)/(.012+.0035*g))**2)
        else:
            u,g,w,on=ground(RR,s,uy,ux);sg=Sr(tt)+g;lv=np.log2(U/np.maximum(w,30))+np.clip(np.log2(np.maximum(g,.4)*1.1),0,1.6)*.55;T=T+tex(TA,sg,u,lv);gp=gat(RR,s,float(PR(s)));red=red+np.exp(-((g-gp)/(.012+.0035*g))**2)
    T/=N;red=red/N;inr=on*ss(-.004,.004,u)*(1-ss(.996,1.004,u));sat=(B.max(2)-B.min(2))/(B.max(2)+.02);warm=np.clip((B[...,2]-B[...,0])/(B.max(2)+.05),0,1)
    fog=ss(.40,.60,L)*(1-ss(.2,.4,sat)) if j<100 else ss(.62,.85,L)*(1-ss(.2,.4,sat))
    if drone:fog=np.maximum(fog,ss(.33,.5,cv2.GaussianBlur(L,(0,0),14)))
    a=inr*(1-fog)*(1-ss(16,40,g))
    if drone:a*=1-ease(37,43,j)
    elif not rear:
        a*=ease(50,64,j)
        if t>134.48:a*=(1-ss(.30,.46,warm)*.9)*(1-.35*ease(134.5,135.0,t))*(1-ease(135.75,136.15,t))
    else:
        front=.2+26*ease(137.0,138.9,t)**2.2;a*=ss(0,.5,front-g)*(1-ss(.42,.62,warm)*.6);red=np.where(t<138.5,red*ease(137.2,137.9,t)+1.0*np.exp(-((g-front)/(.02+.02*g))**2)*(1-ease(138.3,138.9,t)),red)
    ro=(inr*(1-fog)>.6);med=float(np.median(L[ro])) if ro.sum()>5000 else .2;med=np.clip(med,.1,.4)
    ref=cv2.GaussianBlur(L,(0,0),30)*.55+med*.45;rel=np.clip(L/np.maximum(ref,.05),.18,2.0)**.85
    al=T[...,3]*a*(.95 if drone else .93);col=T[...,:3]*rel[...,None]*(.95 if drone else .82)*a[...,None]*(.95 if drone else .93)
    B=B*(1-al[...,None]*1.0)+col
    rk=(red*a*(1.0 if t<134.5 or rear else max(0,1-(t-134.5)/.25)))[...,None]*inr[...,None];glow=cv2.GaussianBlur(rk,(0,0),16)
    B=B*(1-rk[...,0:1]*.95)+rk[...,0:1]*np.float32([.13,.10,.95]);B=B+(glow if glow.ndim==3 else glow[...,None])*np.float32([.05,.05,.8])*1.6
    # --- words stand behind the cars, in front of the sky
    A=titles(t)
    if drone:A=A*(1-fog)*(1-ease(36,42,j))
    if A.max()>0:
        sd=cv2.GaussianBlur(np.roll(A,(10,0),(0,1)),(0,0),16)[...,None];B=B*(1-.55*sd);B=B*(1-A[...,None]*.96)+A[...,None]*.96*np.float32([.80,.90,.94])*(1+.05*FB[...,None])
    # --- cars, nearest layer
    if not drone:
        q=lambda A_:cv2.warpAffine(A_,np.float32([[C,0,(1-C)*960],[0,C,(1-C)*760]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);cm=np.clip(q(m),0,1);cm=ss(.12,.85,cm)
        sd=cv2.GaussianBlur(np.roll(cm,14,0),(0,0),18)*(gy>vy);B=B*(1-.45*sd[...,None]);B=B*(1-cm[...,None])+np.clip(q(I3),0,1)*cm[...,None]
    else:cm=np.clip(rm(m),0,1);cm=ss(.15,.6,cm);o=np.clip(rm(I3)*1.12,0,1);B=B*(1-.7*cv2.GaussianBlur(np.roll(cm,(12,8),(0,1)),(0,0),9))[...,None];B=B*(1-cm[...,None])+o*cm[...,None]
    # --- grade: graphite world, red car, his clips keep colour, gold sun
    B=np.clip(B,0,1.3);L=B@np.float32([.114,.587,.299]);r=np.clip((B[...,2]-np.maximum(B[...,1],B[...,0]))/(B[...,2]+.05),0,1);redk=ss(.28,.5,r)
    sun=ss(.12,.4,np.clip((B[...,2]-B[...,0])/(B[...,2]+.05),0,1))*(gy<vy+20)*(1. if rear else .25)
    S=np.clip(.16+.95*redk+.56*al*(1-cm)+.75*sun+.12*cm,0,1.15)[...,None];B=L[...,None]+(B-L[...,None])*S
    B=np.clip(B,0,1.2);B=B**1.12;B=B*1.22;B=np.where(B<.5,2*B*B*.55+B*.45,1-(2*(1-np.minimum(B,1))**2)*.55-(1-np.minimum(B,1))*.45);B=B*np.float32([1.03,1.0,.985])+np.float32([.022,.016,.014])
    # --- print: dots, fibre, grain, dust at 12 per second, soft red/blue misregister
    g12=j//2;mi=cv2.warpAffine(B[...,2],np.float32([[1,0,1.6],[0,1,.4]]),(W,H),borderMode=cv2.BORDER_REPLICATE);B[...,2]=mi
    L=np.clip(B.mean(2),0,1);mid=4*L*(1-L)*.6+.4*L;B=B*(1+(.21*HT*np.clip(mid*1.5,.15,1))[...,None]);B=B*(1+.05*np.roll(FB,(g12*173%H,g12*311%W),(0,1)))[...,None]+(GR[g12%6]*.024)[...,None]
    dd=dust(g12);B=B+(dd*.35)[...,None];B=B*VG[...,None]
    if j==188:B=1-np.clip(B,0,1);B=B.mean(2,keepdims=True)*np.float32([.9,.95,1])
    return (np.clip(B,0,1)*255).astype(np.uint8)
CX=None
def carx():   # x of the two cars from above (front bumper), from the masks
    X=[];Y=[]
    for j in range(0,40,3):
        m=cv2.imread(f'mask/{j:03d}.png',0)
        if m is None:continue
        c=np.where((m[480:530]>140).sum(0)>12)[0]
        if len(c):X.append(float(sA(127+j/25))*24+.001*j);Y.append(np.percentile(c,98))
    X=np.float32(X);Y=np.float32(Y);k=np.polyfit(X,Y,2);e=abs(Y-np.polyval(k,X));g=e<np.sort(e)[-3];k=np.polyfit(X[g],Y[g],2);e=abs(Y-np.polyval(k,X));g=e<25;k=np.polyfit(X[g],Y[g],2);print('car x',np.round(Y),'fit',np.round(np.polyval(k,X)));return lambda n:np.polyval(k,n)
CX=carx()
if __name__=='__main__':
    v=cv2.VideoCapture('pic.mp4');out=sys.argv[1];sheet=out.endswith('jpg')
    want=[int(x) for x in sys.argv[2].split(',')] if sheet else range(int(sys.argv[2]),int(sys.argv[3]));last=max(want);want=set(want);o=[]
    if not sheet:
        import subprocess;E=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','16','-b:v','0','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for j in range(last+1):
        ok,I=v.read()
        if j in want:
            r=frame(j,I,cv2.imread(f'mask/{j:03d}.png',0))
            if sheet:o.append(r)
            else:E.stdin.write(r.tobytes())
    if sheet:
        o=[cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA) for x in o]
        while len(o)%3:o.append(o[0]*0)
        cv2.imwrite(out,np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,93])
    else:E.stdin.close();E.wait()
