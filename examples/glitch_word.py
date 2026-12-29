# the word AI does not get a red marker, it arrives as a signal fault: torn slices, wrong letters, flicker, then still
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from look import *
TX,I0,I1=66,8,66;ON=31      # first text frame of the film, length, frames redrawn, AI starts
S=64;WORDS='This video is also edited with AI'.split();cream=(244,240,230);red=(226,44,36)
im=[text(w,S,False,cream) for w in WORDS];fo=ImageFont.truetype(F_SMALL,S);gap=fo.getlength(' ');ww=[fo.getlength(w) for w in WORDS];x=W/2-(sum(ww)+gap*(len(ww)-1))/2;X=[]
for w in ww:X.append(x);x+=w+gap
base=H/2;by=fo.getbbox('A')[1];Y=int(base-S*.72+by-20);PX,PY=230,90
def tile(s,col):             # AI on a wide empty strip, so its slices have room to slide
    t=np.zeros((int(S*1.2)+2*PY,int(ww[-1])+2*PX,4),np.float32);k=text(s,S,False,col);h,w=k.shape[:2];t[PY-20:PY-20+h,PX-20:PX-20+w]=k;return t
FORMS=['4!','A|','/\\1','#I','A1','\\I','AI'];T={(s,c):tile(s,col) for s in FORMS for c,col in(('c',cream),('r',red))}
def over(f,t,x,y,a):
    h,w=t.shape[:2];al=t[:,:,3:]/255*a;R=f[y:y+h,x:x+w].astype(np.float32);f[y:y+h,x:x+w]=np.clip(R*(1-al)+t[:,:,2::-1]*al,0,255).astype(np.uint8)
def slices(t,r,amp,n):       # the strip breaks into bands, each pushed sideways
    o=np.zeros_like(t);c=np.sort(r.choice(np.arange(PY-16,PY+74),n-1,False));e=[0,*c,len(t)]
    for a,b in zip(e,e[1:]):o[a:b]=np.roll(t[a:b],int(r.normal(0,amp)) if r.random()<.72 else 0,1)
    return o
#      frame since ON: strength of the fault, shown or not, letters
P={0:(1.,1,'#I'),1:(1.,1,'4!'),2:(0,0,''),3:(1.,1,'/\\1'),4:(.9,1,'A|'),5:(0,0,''),6:(.9,1,'\\I'),7:(.8,1,'AI'),8:(.65,1,'A1'),9:(0,0,''),10:(.7,1,'AI'),11:(.45,1,'AI'),12:(.25,1,'AI'),13:(.12,1,'AI'),21:(.55,1,'AI'),22:(.8,1,'4!'),23:(.3,1,'AI'),32:(.6,1,'AI'),33:(.9,1,'#I'),34:(.8,1,'AI')}
def frame(i):
    f=cv2.convertScaleAbs(cv2.max(cv2.scaleAdd(GR[(i//2)%6],.55,np.full((H,W,3),(19,18,17),np.float32)*(.55+.45*V3)),0))
    for k,w in enumerate(WORDS[:-1]):
        e=ease(11+k*2.6,18+k*2.6,i)
        if e>0:b=fo.getbbox(w);put(f,im[k],X[k]+b[0]-20,base-S*.72+b[1]-20+6*(1-e),e,5*(1-e))
    q=i-ON
    if q>=0:
        g,on,s=P.get(q,(0,1,'AI'));r=np.random.default_rng(100+q);x0,y0=int(X[-1])-PX+fo.getbbox('A')[0],Y+20-PY
        if on:
            if g>0:
                d=int(5+20*g);over(f,slices(T[s,'r'],r,26*g,7),x0-d,y0+int(r.integers(-3,4)),.9);over(f,slices(T[s,'c'],r,34*g,9),x0+int(d*.35),y0,1)
                for _ in range(int(9*g)):       # torn blocks and one scan line around the word
                    bw,bh=int(r.integers(14,150)*g)+6,int(r.choice([2,3,4,7,12]));bx=int(X[-1]+ww[-1]/2+r.normal(0,85));yy_=int(base+r.normal(0,30));c=red if r.random()<.55 else cream;bx=max(int(X[-1])-14,bx)
                    f[yy_:yy_+bh,bx:bx+bw]=(f[yy_:yy_+bh,bx:bx+bw]*.25+np.array(c[::-1])*.75).astype(np.uint8)
                if g>.6:                        # the fault pulls the whole line for a frame
                    y1=int(base+r.integers(-22,14));f[y1:y1+9]=np.roll(f[y1:y1+9],int(r.choice([-1,1])*(14+18*g)),1)
            else:over(f,T['AI','r'],x0,y0,1)
    if i>TX-6:f=cv2.convertScaleAbs(f,alpha=(TX-i)/6)
    return f
if __name__=='__main__':
    p=writer('AI glitch.mp4');[p.write(frame(i).tobytes()) for i in range(I0,I1)];p.close();p.wait()
