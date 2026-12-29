# shared look: one grade for every borrowed clip, print grain, names, captions, sound helpers
import numpy as np,cv2,subprocess,os,json
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,SR=1920,1080,25,48000
HERE=os.path.dirname(os.path.abspath(__file__))
F_BIG=os.path.join(HERE,'PlayfairDisplay-ExtraBold.ttf');F_SMALL=os.path.join(HERE,'Montserrat-Medium.ttf')
def _paths():            # engine/local.json (see local.example.json) or the environment: where the project and the sounds are on this computer
    p=os.path.join(HERE,'local.json');d=json.load(open(p,encoding='utf8')) if os.path.exists(p) else {}
    return {k:os.environ.get('DR_'+k.upper(),d.get(k,'')) for k in('sfx_lib','voice_cut','media_root')}
PATHS=_paths()
rng=np.random.default_rng(5)
GR=[np.repeat(cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.9)[:,:,None],3,2)*9 for _ in range(6)]
yy,xx=np.mgrid[0:H,0:W];VIG=(1-.42*np.clip((((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.66))**2)-.35,0,1))[:,:,None].astype(np.float32)
ease=lambda a,b,t:(lambda x:x*x*x*(x*(x*6-15)+10))(min(1,max(0,(t-a)/(b-a))))
V3=np.repeat(VIG,3,2)
def finish(f,j,dark=0.,sat=.82):      # all cv2, about 5x faster than numpy
    g=np.array([.114,.587,.299])*(1-sat);M=np.hstack([(np.vstack([g,g,g])+np.eye(3)*sat)*1.07,np.full((3,1),128-128*1.07)]).astype(np.float32)
    f=cv2.transform(f.astype(np.float32) if f.dtype!=np.float32 else f,M);f=cv2.multiply(f,V3,scale=1-dark);f=cv2.scaleAdd(GR[(j//2)%6],1-dark,f);return cv2.convertScaleAbs(cv2.max(f,0))
def frames(p,ss,n,w=W,h=H,crop=None):
    vf=f'fps={FPS},'
    if crop:z,cx,cy=crop;vf+=f"crop=iw/{z}:ih/{z}:'min(max(iw*{cx}-iw/{z}/2,0),iw-iw/{z})':'min(max(ih*{cy}-ih/{z}/2,0),ih-ih/{z})',"
    vf+=f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}'
    for tr in range(5):      # this ffmpeg build sometimes stops half way: read again
        r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-i',p,'-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True)
        if r.returncode==0 and len(r.stdout) and len(r.stdout)%(w*h*3)==0:break
    else:raise SystemExit(f'no picture from {p} at {ss}: {r.stderr[:200]}')
    a=np.frombuffer(r.stdout,np.uint8).reshape(-1,h,w,3)
    return a if len(a)>=n else np.concatenate([a,np.repeat(a[-1:],n-len(a),0)])
def text(s,size,big=True,col=(244,240,230),maxw=1560):
    while True:
        fo=ImageFont.truetype(F_BIG if big else F_SMALL,size);b=fo.getbbox(s)
        if b[2]-b[0]<=maxw:break
        size-=2
    im=Image.new('RGBA',(b[2]-b[0]+40,b[3]-b[1]+40));ImageDraw.Draw(im).text((20-b[0],20-b[1]),s,font=fo,fill=col+(255,));return np.array(im).astype(np.float32)
def put(f,t,x,y,a=1.,blur=0):
    t=cv2.GaussianBlur(t,(0,0),blur) if blur>.3 else t;h,w=t.shape[:2];x,y=int(x),int(y);al=t[:,:,3:]/255*a
    sh=cv2.GaussianBlur(t[:,:,3],(0,0),9)[:,:,None]/255*.55*a;R=f[y:y+h,x:x+w].astype(np.float32)
    f[y:y+h,x:x+w]=(R*(1-sh)*(1-al)+t[:,:,2::-1]*al).astype(np.uint8)
class writer:                # encodes in pieces of 50 frames, each checked and repeated if ffmpeg stops, then joins them
    def __init__(s,out):s.out=out;s.buf=[];s.k=0;s.stdin=s
    def write(s,b):
        s.buf.append(b)
        if len(s.buf)==50:s.flush()
    def flush(s):
        if not s.buf:return
        o=f'{s.out}.{s.k:03d}.h264'
        for tr in range(5):
            r=subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-b:v','14M','-maxrate','22M','-bufsize','28M','-bf','0','-pix_fmt','yuv420p',o],input=b''.join(s.buf),capture_output=True)
            if r.returncode==0:break
        else:raise SystemExit('encode failed '+str(r.stderr[:200]))
        s.buf=[];s.k+=1
    def close(s):s.flush()
    def wait(s):
        ps=[f'{s.out}.{i:03d}.h264' for i in range(s.k)]
        with open(s.out+'.h264','wb') as f:
            for q in ps:f.write(open(q,'rb').read());os.remove(q)
        for tr in range(5):
            if subprocess.run(['ffmpeg','-v','error','-y','-r',str(FPS),'-i',s.out+'.h264','-c','copy',s.out]).returncode==0:break
        os.remove(s.out+'.h264')
def snd(p,ss,d,speed=1.):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.4f}','-t',f'{d:.4f}','-i',p,'-ac','2','-ar',str(SR),'-af',f'atempo={speed}','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
def rms(x):return float(np.sqrt((x**2).mean())+1e-9)
def level(x,db):
    e=np.sqrt(np.convolve((x**2).mean(1),np.ones(960)/960,'same'));v=np.sqrt((x[e>e.max()*.2]**2).mean())+1e-9;return x*10**(db/20)/v
def fade(x,a=.012,b=.04):
    x=x.copy();n=int(a*SR);m=int(b*SR);x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
def add(m,x,t):i=int(round(t*SR));x=x[:max(0,len(m)-i)];m[i:i+len(x)]+=x
def wav(p,x):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=x.astype(np.float32).tobytes())
def his(T,d,cut=None,root=None,track='audio4'):    # d seconds of the project's own music track from second T of the cut list
    cut=cut or PATHS['voice_cut'];root=root or PATHS['media_root']
    D=json.load(open(cut,encoding='utf-8'))['Full Clean Cut'];s0=[c for c in D[track]['items'] if c[0]/25<=T][-1];x=snd(root+s0[3],s0[2]/25+T-s0[0]/25,d);n=int(d*SR);return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def sfx(cues,out,L):
    json.dump(cues,open(out[:-4]+'.json','w'),indent=1)
    r=subprocess.run(['python',os.path.join(HERE,'mix.py'),out[:-4]+'.json',out,'--lib',PATHS['sfx_lib'],'--len',str(L),'--gain','-6'],capture_output=True,text=True,encoding='utf8',errors='replace');print((r.stdout+r.stderr).strip().splitlines()[-1]);x=snd(out,0,L);n=int(L*SR);return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def final(pic,m,out):
    wav(out+'.tmp.wav',m)
    subprocess.run(['ffmpeg','-v','error','-y','-i',pic,'-i',out+'.tmp.wav','-c:v','copy','-af','loudnorm=I=-14.5:TP=-1:LRA=11,aresample=48000','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out]);os.remove(out+'.tmp.wav')

# one print shop for every borrowed clip: ink on cream paper, dots in the mid tones, only red keeps its colour
_a=np.pi/4;_u=(xx*np.cos(_a)+yy*np.sin(_a))*2*np.pi/6.5;_v=(-xx*np.sin(_a)+yy*np.cos(_a))*2*np.pi/6.5
DOT=((np.sin(_u)*np.sin(_v))*.5).astype(np.float32)
_f=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1);_f/=_f.std();_b=cv2.resize(rng.normal(0,1,(27,48)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);_b/=_b.std()
PAPER=[np.roll(1+.034*_f+.012*_b,(37*i,91*i),(0,1)).astype(np.float32) for i in range(4)]
def printed(f,j,k=.85,dark=0.):
    f=f.astype(np.float32);B,G,R=cv2.split(f);g=(B*.114+G*.587+R*.299)/255;red=np.clip((.50-cv2.max(G,B)/(R+1))/.12,0,1)*np.clip((R-70)/50,0,1)     # only true red; skin (G/R above .55) must never turn red
    c=np.clip((g-.5)*1.16+.5,0,1);t=np.clip(c+DOT*.30*(1-np.abs(2*c-1)),0,1);p=PAPER[(j//3)%4]
    o=np.empty_like(f)
    for i,(ink,cream) in enumerate(((20,196),(20,224),(23,236))):o[:,:,i]=(ink+(cream-ink)*t)
    rk=red*k;d=.35+.65*c
    for i,v in enumerate((38,34,214)):o[:,:,i]=o[:,:,i]*(1-rk)+v*d*rk
    o=o*k+f*(1-k);o*=p[:,:,None]*V3*(1-dark);return cv2.convertScaleAbs(cv2.max(o,0))
def slip(f,q):          # the sheet lands: two frames of vertical slip on a cut
    d=(26,9)[q] if q<2 else 0
    return f if not d else cv2.warpAffine(f,np.float32([[1.03,0,-.015*W],[0,1.03,d-.015*H]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def redink(w,h,seed):   # marker stroke with dry streaks and rough ends, 0-1 density
    r=np.random.default_rng(seed);y,x=np.mgrid[0:h,0:w].astype(np.float32)
    st=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=70,sigmaY=1.1);st/=st.std();bl=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),9);bl/=bl.std()
    ew=cv2.GaussianBlur(r.normal(0,1,(1,w)).astype(np.float32),(0,0),14)[0];ew=ew/ew.std()*2.4;ey=cv2.GaussianBlur(r.normal(0,1,(h,1)).astype(np.float32),(0,0),3)[:,0];ey=ey/ey.std()*5
    a=np.clip((y-7-ew)/2,0,1)*np.clip((h-8+ew[::-1]-y)/2,0,1)*np.clip((x-14-ey[:,None])/3,0,1)*np.clip((w-15+ey[::-1,None]-x)/3,0,1)
    return a*np.clip((.9+.09*st+.05*bl)*(1-.5*np.clip(st-1.35,0,1)),.25,1)
def word_span(s,word,size,maxw=1560):   # x-range of one word inside text(s,size)
    while True:
        fo=ImageFont.truetype(F_BIG,size);b=fo.getbbox(s)
        if b[2]-b[0]<=maxw:break
        size-=2
    i=s.index(word);return 20-b[0]+fo.getlength(s[:i]),fo.getlength(word)
def stroke(f,ink,x,y,sweep):
    h,w=ink.shape;n=int(w*sweep)
    if n<4:return
    x,y=int(x),int(y);R=f[y:y+h,x:x+n].astype(np.float32);a=ink[:,:n,None];f[y:y+h,x:x+n]=(R*(1-a)+np.array([34,30,196],np.float32)*a).astype(np.uint8)
