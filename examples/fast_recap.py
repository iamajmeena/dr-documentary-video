# the fast mix before his own introduction: 33 shots of this very film in 4.6 s, boom, then one quiet line
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from look import *
# film second, frames. Order = the film's own story: people, money, year, launches, faces, crash, answers, race
SH=[(4.6,7),(6.8,6),(18.5,6),(36.6,6),(39.4,5),(41.7,5),(42.9,5),(44.5,5),(47.0,4),(48.5,4),(49.7,4),(61.4,4),(72.8,4),(75.7,4),(78.9,3),(80.9,3),(83.4,3),(107.0,3),(96.6,3),(103.0,3),(130.6,3),(132.8,3),
 (154.4,2),(150.4,2),(157.2,2),(64.6,2),(158.5,2),(28.9,2),(151.0,2),(160.5,2),(161.9,2),(33.5,2),(39.9,2)]
M=sum(n for _,n in SH);TX=66;N=M+TX        # 115 frames of mix + 66 of text
ST=[sum(n for _,n in SH[:i]) for i in range(len(SH))]
WORDS='This video is also edited with AI'.split()
if __name__=='__main__':
    cap=cv2.VideoCapture('film.mp4');p=writer('mix_pic.mp4');last=None;C=(W/2,H/2)
    for k,(t,n) in enumerate(SH):
        sp=1.6 if n>3 else 2.2;want=[round(t*25+i*sp) for i in range(n)];cap.set(cv2.CAP_PROP_POS_FRAMES,want[0]);got={}
        for q in range(want[0],want[-1]+1):
            ok,f=cap.read()
            if q in want:got[q]=f
        for i in range(n):
            j=ST[k]+i;f=got[want[i]].astype(np.float32);z=1.02+.055*(i/max(1,n-1))+.05*(j/M)        # every shot pushes in, the push grows over the whole mix
            s=[.085,.03][i] if i<2 and n>2 else .022;acc=0                    # speed streaks out of the middle on the cut
            for u in range(7):acc=acc+cv2.warpAffine(f,cv2.getRotationMatrix2D(C,0,z+s*u/6),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            f=cv2.convertScaleAbs(acc/7);p.write(f.tobytes());last=f
    # boom: the set is switched off, the picture falls into a line, then a dot
    cream=(244,240,230);S=64;im=[text(w,S,False,cream) for w in WORDS];fo=ImageFont.truetype(F_SMALL,S);asc=fo.getbbox('Tdi')
    gap=fo.getlength(' ');ww=[fo.getlength(w) for w in WORDS];tot=sum(ww)+gap*(len(ww)-1);x=W/2-tot/2;X=[]
    for w in ww:X.append(x);x+=w+gap
    base=H/2;ink=redink(int(ww[-1])+52,S+30,11)
    for i in range(TX):
        bg=np.full((H,W,3),(19,18,17),np.float32)*(.55+.45*V3);f=bg.copy()
        if i<8:
            h=[1.,.30,.05,.012,.007,.006,.005,.004][i];w=[1.,1.,1.,.9,.45,.16,.05,.02][i];hh=max(4,int(H*h));wd=max(8,int(W*w));q=cv2.resize(last,(wd,hh)).astype(np.float32)
            q=np.clip(q*(1+.8*min(i,3))+[0,50,120,170,170,140,90,40][i],0,255);y0=(H-hh)//2;x0=(W-wd)//2;f[y0:y0+hh,x0:x0+wd]=q;g=cv2.GaussianBlur(cv2.resize(f,(W//4,H//4)),(0,0),9);f=f+cv2.resize(g,(W,H))*.55
        f=cv2.convertScaleAbs(cv2.max(cv2.scaleAdd(GR[(i//2)%6],.55,f.astype(np.float32)),0))
        sw=ease(33,42,i)
        if sw>0:stroke(f,ink,X[-1]-26,base-(S+30)/2+2,sw)
        for k,w in enumerate(WORDS):
            e=ease(11+k*2.6,18+k*2.6,i)
            if e>0:
                b=fo.getbbox(w);put(f,im[k],X[k]+b[0]-20,base-S*.72+b[1]-20+6*(1-e),e,5*(1-e))
        if i>TX-6:f=cv2.convertScaleAbs(f,alpha=(TX-i)/6)
        p.write(f.tobytes())
    p.close();p.wait();print(M,N,ST)
