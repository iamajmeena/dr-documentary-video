# worn-tape look for clips that play on an old CRT TV:  python old_tv.py clip.mp4 start seconds out_folder  -> numbered jpg for the glass of the 3D set
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from look import *
TW_,TH=1280,933
R=np.random.default_rng(3);NOI=[cv2.resize(np.clip(R.normal(110,75,(TH//3,TW_//5)),0,255).astype(np.uint8),(TW_,TH),interpolation=cv2.INTER_NEAREST)[:,:,None].repeat(3,2) for _ in range(8)]
SN=[cv2.GaussianBlur(R.normal(0,1,(TH,TW_)).astype(np.float32),(0,0),1.6,sigmaY=.6)[:,:,None].repeat(3,2)*22 for _ in range(6)]
Y=np.arange(TH,dtype=np.float32)[:,None].repeat(TW_,1);X=np.arange(TW_,dtype=np.float32)[None].repeat(TH,0)
def fit(x):          # 16:9 picture whole, black above and below
    o=np.zeros((TH,TW_,3),np.uint8);o[106:826]=cv2.resize(x,(TW_,720),interpolation=cv2.INTER_AREA);return o
def old(f,j,q,left=99,amt=1.,bad=0.):     # worn tape: soft colour, bleeding red, wavy lines, a tracking band, snow on every channel change
    f=f.astype(np.float32);g=f@np.array([.114,.587,.299],np.float32);s=1-.42*amt
    f=g[:,:,None]*(1-s)+f*s;f=(f-128)*(1+.10*amt)+128+6*amt;f*=np.array([1-.13*amt,1.,1-.01*amt],np.float32)
    c=cv2.blur(f,(15,1));yl=f.mean(2,keepdims=True);f=yl+(np.roll(c,4,1)-cv2.blur(yl,(15,1))[:,:,None])*amt+(f-yl)*(1-amt)
    r=np.random.default_rng(j);band=((j*17)%1500)-200;jit=np.sin(Y*.021+j*.9)*1.3+cv2.resize(r.normal(0,1.1,(TH//4,1)).astype(np.float32),(1,TH))
    jit=jit+np.exp(-((Y-band)/26)**2)*(16+6*np.sin(j))+bad*(np.sin(Y*.05+j*1.7)*70+r.normal(0,30)*(np.sin(Y*.013+j)>.2))
    k=max(0,1-q/3) if q<3 else 0;roll=(k*TH*.55 if q else 0)+bad*TH*.35*np.sin(j*.7)
    f=cv2.remap(f,(X+jit*amt).astype(np.float32),((Y+roll)%TH).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=f+SN[j%6]*amt+np.exp(-((Y-band)/20)**2)[:,:,None]*(NOI[j%8]-60)*.35*amt
    a=max({0:1.,1:.55,2:.2}.get(q,0),bad*.5);f=f*(1-a)+NOI[(j*3)%8]*a
    return cv2.convertScaleAbs(cv2.max(f,0))
if __name__=='__main__':
    p,a,d,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];os.makedirs(out,exist_ok=True)
    for j,f in enumerate(frames(p,a,int(d*FPS))):cv2.imwrite(f'{out}/{j:05d}.jpg',old(fit(f),j,j),[1,92])      # j = frames since the cut: snow and a roll on the first three
