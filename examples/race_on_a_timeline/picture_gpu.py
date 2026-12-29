# race v2 on the GPU: same timing, geometry and look as comp.py (imported from there), all pixels made in one shader on the graphics card.
# python comp_gpu.py out.mp4 from to  |  python comp_gpu.py sheet.jpg j,j,j
import sys,time,subprocess,threading,queue
import numpy as np,cv2,moderngl
import timing as Q
from timing import W,H,ease,ss,sA,sB,RD,RR,sx,PF,PR,Sf,Sr,CX,U,LEN,TH,gat,f
C=moderngl.create_standalone_context(require=330)
def tx(a,comp,dt='f1',mip=False,rep=False,aniso=1):
    t=C.texture((a.shape[1],a.shape[0]),comp,np.ascontiguousarray(a).tobytes(),dtype=dt,alignment=1);t.repeat_x=t.repeat_y=rep
    if mip:t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=aniso
    else:t.filter=(moderngl.LINEAR,moderngl.LINEAR)
    return t
def strip(p):
    a=cv2.imread(p,-1);a=cv2.resize(a,(a.shape[1]*3//4,a.shape[0]*3//4),interpolation=cv2.INTER_AREA).astype(np.float32);a[...,:3]*=a[...,3:]/255;t=tx(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGRA2RGBA),4,mip=True,aniso=16);t.repeat_x=True;return t
cur=[None,None]
def road(p):
    if cur[0]!=p:
        if cur[1]:cur[1].release()
        cur[:]=[p,strip(p)]
    return cur[1]
FS='''#version 330
uniform sampler2D I,M,P,T,A,G,B,D; out vec4 o; in vec2 uv;
uniform int mode,neg; // 0 drone 1 front 2 rear
uniform float t,zd,dx,K,C,r0,gp,op,pop,redk,front,fline,lateK,nofog,foghi,twk; uniform vec2 V,ES,EL; uniform vec4 R; uniform float S[12]; uniform vec2 goff,boff; uniform float sxx,cxp,hz; uniform vec3 SH;
const vec2 Z=vec2(1920.,1080.); const vec3 LU=vec3(.299,.587,.114);
float ss(float a,float b,float x){float q=clamp((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q);}
vec3 lo(sampler2D s,vec2 p,float l){return textureLod(s,p/Z,l).rgb;}
vec4 cub(sampler2D s,vec2 p){ // sharp bicubic
 p-=.5;vec2 f=fract(p),i=floor(p);vec4 c=vec4(0);float w=0.;
 for(int y=-1;y<3;y++)for(int x=-1;x<3;x++){vec2 d=abs(vec2(x,y)-f);vec2 k=mix(((-.75*d+3.75)*d-6.)*d+3.,(1.25*d-2.25)*d*d+1.,step(d,vec2(1)));float q=k.x*k.y;c+=q*texelFetch(s,clamp(ivec2(i)+ivec2(x,y),ivec2(0),ivec2(Z)-1),0);w+=q;}return clamp(c/w,0.,1.);}
void main(){
 vec2 g=vec2(uv.x,uv.y)*Z,b=g;
 if(mode==0)b=vec2(960.+(g.x-960.)/zd-dx,545.+(g.y-545.)/zd);
 else if(twk<.5){float q=g.y-V.y,r=max(q,.5),rs=q<=0.?q/K:(r<r0?1./(K/r-(K-1.)/r0):r),z=q<=.5?1./K:rs/r;b=vec2(V.x+(g.x-V.x)*z,V.y+rs);}
 vec2 u=b;if(SH.z>0.)u=(b-SH.xy)/1.03;
 vec3 c;if(mode==0)c=cub(I,b).rgb;else{float mm=ss(0.02,.35,textureLod(M,b/Z,3.).r)*R.z;c=mix(cub(I,b).rgb,texture(P,b/Z).rgb,mm);}
 float L=dot(c,LU),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),sat=(mx-mn)/(mx+.02),warm=clamp((c.r-c.b)/(mx+.05),0.,1.);
 float a=0.,uu=0.,gg=0.,red=0.;vec4 tl=vec4(0);bool on=true;float w=1.;
 if(mode==0){uu=(u.y-386.)/320.;float s0=(u.x-2.*0.)/320.;w=320.*zd;
  for(int i=0;i<12;i++){float s=s0+S[i];tl+=textureGrad(T,vec2(s/LEN_,uu),vec2(1./w/LEN_,0),vec2(0,1./w));}
  tl/=12.;red=exp(-pow((u.x-cxp)/320./.006,2.));}
 else{on=u.y>V.y+2.;float Y=max(u.y-V.y,1.5),q=Y/(1080.-V.y),l=V.x+(EL.x-V.x)*q,r=V.x+(EL.y-V.x)*q;w=r-l;uu=(u.x-l)/w;
  gg=(1900./w-ES.y*ES.x)/sqrt(1.-ES.x*ES.x);
  float dg=1900./(w*w)*(EL.y-EL.x)/(1080.-V.y)/sqrt(1.-ES.x*ES.x);  // road widths per screen line
  float vv=mode==1?1.-uu:uu;
  for(int i=0;i<12;i++){float s=mode==1?S[i]-gg:S[i]+gg;tl+=textureGrad(T,vec2(s/LEN_,vv),vec2(0.,1./w),vec2(dg/LEN_,0.));}
  tl/=12.;}
 float inr=(on?1.:0.)*ss(-.004,.004,uu)*(1.-ss(.996,1.004,uu));
 float fog=foghi>.5?ss(.62,.85,L)*(1.-ss(.2,.4,sat)):ss(.40,.60,L)*(1.-ss(.2,.4,sat));
 if(mode==0)fog=max(fog,ss(.33,.5,dot(lo(I,b,4.5),LU)));
 a=inr*(1.-fog)*(1.-ss(16.,40.,gg))*op;
 float lw=.012+.0035*gg,glow=0.;
 if(mode==1){red=exp(-pow((gg-gp+.03)/lw,2.));glow=exp(-abs(gg-gp+.03)/(lw*5.));a*=1.-ss(.30,.46,warm)*lateK;}
 if(mode==2){a*=ss(0.,.5,front-gg)*(1.-ss(.42,.62,warm)*.6);float e=exp(-pow((gg-gp)/lw,2.));red=e*pop;glow=exp(-abs(gg-gp)/(lw*5.))*pop;float h=exp(-pow((gg-front)/(.02+.02*gg),2.))*fline;red+=h;glow+=h;}
 if(mode==0)glow=exp(-abs(u.x-cxp)/320./.03);
 float med=R.x,ref=dot(lo(I,b,5.),LU)*.55+med*.45,rel=pow(clamp(L/max(ref,.05),.18,2.),.85),k0=mode==0?.95:.93,k1=mode==0?.95:.82;
 float al=tl.a*a*k0;c=c*(1.-al)+tl.rgb*rel*k1*a*k0;
 float rk=red*a*redk,gl=glow*a*redk*.32;c=c*(1.-rk*.95)+rk*vec3(.95,.10,.13)+gl*vec3(.8,.05,.05);
 float fb=texture(B,(g+boff)/Z).r;
 float ti=textureLod(A,g/Z,0.).r*1.,sd=textureLod(A,(g-vec2(0,10))/Z,4.5).r;
 if(R.y>.5){c*=1.-.55*sd;c=mix(c,vec3(.94,.90,.80)*(1.+.05*texture(B,g/Z).r),ti*.96);}
 float cm;vec3 cc;
 if(mode==0){cm=ss(.15,.6,texture(M,b/Z).r)*R.z;cc=clamp(cub(I,b).rgb*1.12,0.,1.);c*=1.-.7*textureLod(M,(b-vec2(8,12)/zd)/Z,3.).r*R.z;}
 else{vec2 p=(g-vec2(960,760))/C+vec2(960,760);cm=ss(.12,.85,texture(M,p/Z).r)*R.z;cc=cub(I,p).rgb;c*=1.-.45*textureLod(M,(p-vec2(0,14))/Z,4.8).r*R.z*step(V.y,g.y);}
 c=mix(c,cc,cm);c=clamp(c,0.,1.3);L=dot(c,LU);
 float rr=clamp((c.r-max(c.g,c.b))/(c.r+.05),0.,1.),rd=ss(.28,.5,rr),sun=ss(.12,.4,clamp((c.r-c.b)/(c.r+.05),0.,1.))*step(g.y,V.y+20.)*(mode==2?1.:.25);
 float s=clamp(.16+.95*rd+.56*al*(1.-cm)+.75*sun+.12*cm,0.,1.15);c=clamp(L+(c-L)*s,0.,1.2);
 c=pow(c,vec3(1.12))*1.22;vec3 q=min(c,vec3(1));c=mix(1.-1.1*(1.-q)*(1.-q)-.45*(1.-q),1.1*c*c+.45*c,step(c,vec3(.5)));c=c*vec3(.985,1.,1.03)+vec3(.014,.016,.022);
 L=clamp((c.r+c.g+c.b)/3.,0.,1.);float mid=2.4*L*(1.-L)+.4*L,h=.70710678,TP=6.2831853/6.;float ht=.5*(cos(TP*(g.x*h+g.y*h))+cos(TP*(g.x*h-g.y*h)));
 c*=1.+.21*ht*clamp(mid*1.5,.15,1.);c*=1.+.05*fb;c+=.024*texture(G,(g+goff)/Z).r;c+=.35*texture(D,g/Z).r;
 c*=1.-.62*ss(.55,1.25,length(vec2((g.x-960.)/1100.,(g.y-540.)/700.)));
 if(neg==1){c=1.-clamp(c,0.,1.);c=vec3((c.r+c.g+c.b)/3.)*vec3(1.,.95,.9);}
 o=vec4(clamp(c,0.,1.),1);}
'''.replace('LEN_','%d.'%LEN)
VS='#version 330\nout vec2 uv;void main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*2.;uv=p;gl_Position=vec4(p*2.-1.,0,1);}'
PR_=C.program(vertex_shader=VS,fragment_shader=FS);vao=C.vertex_array(PR_,[]);fbo=C.simple_framebuffer((W,H),4);fbo.use()
UN={n for n in PR_}
def un(**k):
    for n,v in k.items():
        if n in UN:PR_[n].value=v
tI=C.texture((W,H),3,alignment=1);tI.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);tI.repeat_x=tI.repeat_y=False
tM=C.texture((W,H),1,alignment=1);tM.filter=tI.filter;tM.repeat_x=tM.repeat_y=False
tA=C.texture((W,H),1,alignment=1);tA.filter=tI.filter;tA.repeat_x=tA.repeat_y=False;tA.write(np.zeros((H,W),np.uint8));tA.build_mipmaps()
tP=C.texture((240,135),3,alignment=1);tP.repeat_x=tP.repeat_y=False
tG=tx(Q.GR[0].astype(np.float16),1,'f2',rep=True);tB=tx(Q.FB.astype(np.float16),1,'f2',rep=True)
tD=[tx((np.clip(Q.dust(k),0,1)*255).astype(np.uint8),1) for k in range(12)]
for i,n in enumerate(['I','M','P','T','A','G','B','D']):PR_[n].value=i
def plate(I,m):   # small picture of what is behind the cars
    k=8;w=cv2.resize(1-m,(240,135),interpolation=cv2.INTER_AREA)[...,None];a=cv2.resize(I,(240,135),interpolation=cv2.INTER_AREA)*w;o=np.zeros_like(a);ww=np.zeros_like(w)
    for s in (2,5,12,30):b=cv2.GaussianBlur(a,(0,0),s);c=cv2.GaussianBlur(w,(0,0),s)[...,None];z=np.clip(1-ww,0,1)*np.clip(c*3,0,1);o+=b/np.maximum(c,1e-4)*z;ww=ww+z
    return np.clip(o/np.maximum(ww,1e-3),0,1)
def draw(j,I,m):
    t=127+j/25;drone=j<44;rear=t>136.6;s=float(sB(t) if rear else sA(min(t,136.1)));hide=44<=j<53
    if drone:m=m.copy();e_=int(CX(float(sA(t))*24));m[:,max(0,e_+14):]=0;m[:,:max(0,e_-250)]=0   # only the two cars, no dust in the mask
    zd=1.32+.85*ease(0,46,j);tI.write(cv2.cvtColor(I,cv2.COLOR_BGR2RGB));tI.build_mipmaps();tM.write(m);tM.build_mipmaps()
    if not drone:
        mf=m.astype(np.float32)/255*(0 if hide else 1);tP.write((plate(I[...,::-1].astype(np.float32)/255,cv2.dilate(mf,np.ones((13,13))))*255).astype(np.uint8))
    if t<136.3:K=1+.10*ease(131,133.5,t)+.34*ease(132.9,134.12,t)-.38*ease(134.14,134.56,t)-.06*ease(134.6,135.9,t);c=1+.03*ease(131,133,t)+.05*ease(132.9,134.12,t)-.02*ease(134.14,134.5,t)-.06*ease(134.6,135.9,t)
    else:K=1+.10*ease(137,140.6,t);c=1-.02*ease(137,140.6,t)
    d=t-TH;sh=(0.,0.,0.)
    if 0<=d<.6:p=16*(1-d/.6)**2;sh=(-.03*W/2+p*np.sin(d*71),-.03*H/2+p*np.cos(d*59),1.)
    Kd=RR if rear else RD;vx,vy,xl,xr=(960,540,0,1920) if drone else map(float,Kd(s));ph=np.arctan((540-vy)/1900.);h=np.cos(ph)/((xr-xl)/(1080-vy)) if not drone else 0
    op=1.;ts=[t+.02*q/12 for q in range(12)];cx=0.;gp=0.;fr=0.;pop=1.;fl=0.;late=0.
    if drone:
        S=[]
        for x in ts:n=float(sA(x))*24;S.append(-2*float(sx(n))/320+3.1)
        n=float(sA(t))*24;cx=float(CX(n))+20;op=1-ease(37,43,j)
    elif not rear:
        S=[Sf(x) for x in ts];gp=gat(RD,s,float(PF(min(s,f(1,90)))));op=ease(50,64,j)
        if t>134.48:late=.9;op*=(1-.35*ease(134.5,135.0,t))*(1-ease(135.75,136.15,t))
    else:S=[Sr(x) for x in ts];gp=gat(RR,s,float(PR(s)));fr=.2+26*ease(137.0,138.9,t)**2.2;pop=ease(137.2,137.9,t);fl=1-ease(138.3,138.9,t)
    r0=max(120.,(float(PR(s)) if rear else float(PF(min(s,f(1,90)))))-vy) if not drone else 1.
    A=Q.titles(t);has=A.max()>0
    if has:tA.write((np.clip(A,0,1)*255).astype(np.uint8));tA.build_mipmaps()
    g8=cv2.resize(I,(240,135),interpolation=cv2.INTER_AREA)@np.float32([.114,.587,.299])/255
    if drone:ro=g8[50:86];ro=ro[ro<.5]
    else:
        y,x=np.mgrid[0:135,0:240];q=(y*8+4-vy)/(1080-vy);ro=g8[(q>.05)&(x*8>vx+(xl-vx)*q)&(x*8<vx+(xr-vx)*q)]
    med=float(np.clip(np.median(ro),.1,.4)) if len(ro)>80 else .2
    g12=j//2;un(mode=0 if drone else 2 if rear else 1,neg=int(j==188),zd=zd,dx=150*(1-ease(0,46,j)),K=K,C=c,r0=r0,gp=gp,op=op,pop=pop,redk=1. if t<134.5 or rear else max(0,1-(t-134.5)/.25),front=fr,fline=fl,lateK=late,foghi=float(j>=100),twk=0.,V=(vx,vy),ES=(float(np.sin(ph)),float(h)),EL=(xl,xr),R=(med,float(has),0. if hide else 1-ease(36,40,j) if drone else 1.,0.),S=[float(v) for v in S],goff=(g12*517%W,g12*311%H),boff=(g12*311%W,g12*173%H),cxp=cx,SH=sh)
    for i,x in enumerate([tI,tM,tP,road('tl_B.png' if not drone and not rear else 'tl_A.png'),tA,tG,tB,tD[g12%12]]):x.use(i)
    vao.render(moderngl.TRIANGLE_STRIP,vertices=4 if False else 3)
    return np.frombuffer(fbo.read(components=3,alignment=1),np.uint8).reshape(H,W,3)
if __name__=='__main__':
    out=sys.argv[1];sheet=out.endswith('jpg');want=[int(x) for x in sys.argv[2].split(',')] if sheet else list(range(int(sys.argv[2]),int(sys.argv[3])));q=queue.Queue(12);Wt=set(want)
    def feed():
        v=cv2.VideoCapture('pic.mp4')
        for j in range(max(want)+1):
            I=v.read()[1]
            if j in Wt:q.put((j,I,cv2.imread(f'mask/{j:03d}.png',0)))
        q.put(None)
    threading.Thread(target=feed,daemon=True).start();o=[]
    if not sheet:E=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','16','-b:v','0','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    t0=time.time();n=0
    while (x:=q.get()):
        r=draw(*x);n+=1
        if sheet:o.append(cv2.resize(r[...,::-1],(960,540),interpolation=cv2.INTER_AREA))
        else:E.stdin.write(r.tobytes())
    if not sheet:E.stdin.close();E.wait()
    print(f'{n} frames in {time.time()-t0:.1f}s = {n/(time.time()-t0):.1f} fps',C.error)
    if sheet:
        while len(o)%3:o.append(o[0]*0)
        cv2.imwrite(out,np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,93])
