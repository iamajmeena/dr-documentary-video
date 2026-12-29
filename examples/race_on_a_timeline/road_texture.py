# the timeline that becomes the road. Two strips (his real clips and real waveforms): tl_A.png for drone + rear view, tl_B.png for the front view.
import numpy as np,subprocess,glob,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
U=1400;LEN=22;W=U*LEN;R='thumbnails/'
def font(s,b=True):
    for f in ['C:/Windows/Fonts/Montserrat-SemiBold.ttf','C:/Windows/Fonts/seguisb.ttf']:
        try:return ImageFont.truetype(f,s)
        except OSError:pass
names={n:f'PROJECT {n:02d}' for n in range(1,33)}      # names on the clips; pictures: thumbnails/01_*.jpg ...
pics=[(n,sorted(glob.glob(f'{R}{n:02d}_*.jpg'))) for n in names];pics=[(n,p[0]) for n,p in pics if p]
def wav(p,ss,d):
    a=np.abs(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',p,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32));k=len(a)//(W//7);return a[:k*(W//7)].reshape(-1,k).max(1)
G='media/';V=wav(G+'voice.wav',545,60);M=wav(G+'music.wav',20,60);V/=V.max();M/=M.max()
def strip(T,out,off):
    rnd=random.Random(7);im=Image.new('RGBA',(W,U),(0,0,0,0));d=ImageDraw.Draw(im);f=font(34)
    def box(x0,x1,t,fill,line):d.rounded_rectangle([x0+5,T[t][0]*U,x1-5,T[t][1]*U],14,fill=fill,outline=line,width=5)
    # picture track: clips cut to different lengths, thumbnails repeat like in an edit page
    y0,y1=[int(v*U) for v in T['V1']];h=y1-y0;bar=58;x=0;k=0;order=pics*4;off0,off1=[int(v*U) for v in off]
    while x<W:
        w=int(rnd.choice([.75,1.05,1.4,1.9])*U);e=min(W,x+w)
        if x<off0<e:e=off0
        if off0<=x<off1:
            e=off1;d.rounded_rectangle([x+5,y0,e-5,y1],14,fill=(196,20,24,255),outline=(255,120,110,255),width=6)
            for q in range(x-h,e,110):d.line([q,y1,q+h,y0],fill=(150,8,12,255),width=26)
            d.rectangle([x+5,y0,e-5,y0+20],fill=(150,8,12,255));
            if out=='tl_B.png':   # painted like road lettering: stands up for the camera in front
                q=Image.new('RGBA',(h-40,230),(0,0,0,0));e2=ImageDraw.Draw(q);F=font(86)
                for i,wd in enumerate(('MEDIA','OFFLINE')):bb=e2.textbbox((0,0),wd,font=F);e2.text(((q.width-bb[2])//2,i*104),wd,font=F,fill=(255,255,255,255))
                q=q.resize((q.width,460),Image.LANCZOS).rotate(90,expand=True)
                for xx in range(x+60,e-470,700):im.alpha_composite(q,(xx,y0+20))
            else:
                F=font(150);s='MEDIA OFFLINE';b=d.textbbox((0,0),s,font=F);d.text(((x+e-b[2])//2,(y0+y1-b[3])//2),s,font=F,fill=(255,255,255,255))
        else:
            n,p=order[k%len(order)];k+=1;t=Image.open(p).convert('RGB');t=t.resize((int((h-bar)*16/9),h-bar),Image.LANCZOS);c=Image.new('RGBA',(e-x-10,h),(28,27,26,255))
            for q in range(0,c.width,t.width+6):c.paste(t,(q,0))
            m=Image.new('L',c.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,c.width-1,h-1],14,fill=255);im.paste(c,(x+5,y0),m);box(x,e,'V1',None,(238,232,220,255));d.text((x+28,y1-51),names[n]+f'_{rnd.randint(1,48):02d}.mov',font=f,fill=(240,235,225,255))
        x=e
    x=0
    while x<W:   # title track, with holes
        w=int(rnd.choice([.6,.9,1.3])*U);e=min(W,x+w);s=rnd.choice(['TITLE 01','LUT  REC709','SPEED RAMP  200%','CROSS DISSOLVE','TITLE 02',None,None])
        if s and not(e>off0 and x<off1):box(x,e,'V2',(214,164,58,255),(255,222,150,255));d.text((x+26,(T['V2'][0]+T['V2'][1])/2*U-22),s,font=f,fill=(30,22,8,255))
        x=e
    for t,w8,col,edge in (('A1',V,(44,42,40,255),(150,144,134,255)),('A2',M,(34,33,32,255),(110,106,100,255))):
        x=0;c=(T[t][0]+T[t][1])/2*U;hh=(T[t][1]-T[t][0])*U/2-16
        while x<W:
            e=min(W,x+int(rnd.choice([1.2,2.1,2.8])*U));box(x,e,t,col,edge);x=e
        for i,a in enumerate(w8[:W//7]):
            q=max(2,a**.8*hh)
            if i%2==0:d.line([i*7,c-q,i*7,c+q],fill=(232,226,212,255),width=8)
    for a,b in (T['R1'],T['R2']):   # rulers with timecode, painted like road marking
        d.rectangle([0,a*U,W,b*U],fill=(18,18,18,235))
        for i in range(LEN*20):
            x=i*U//20;big=i%10==0;d.rectangle([x,a*U,x+(8 if big else 4),(a+(b-a)*(.95 if big else .4))*U],fill=(240,236,226,255))
            if big:d.text((x+22,(a+(b-a)*.36)*U),f'00:{i//10//4:02d}:{(i//10*5)%60:02d}:00',font=font(36),fill=(240,236,226,255))
    im.save(out);im.resize((W//12,U//12)).save(out.replace('.png','_s.png'))
LA=dict(R1=(0,.055),V2=(.075,.165),V1=(.185,.50),A1=(.53,.74),A2=(.76,.925),R2=(.945,1.))
LB={k:(round(1-b,4),round(1-a,4)) for k,(a,b) in LA.items()}
if __name__=='__main__':
    OFF=(17.0,18.6)
    strip(LA,'tl_A.png',OFF);strip(LB,'tl_B.png',OFF)
    a=[Image.open(f'tl_{c}_s.png') for c in 'AB'];s=Image.new('RGB',(a[0].width,240),(60,60,60));s.paste(a[0],(0,0),a[0]);s.paste(a[1],(0,122),a[1]);s.save('chk/tl.png')
