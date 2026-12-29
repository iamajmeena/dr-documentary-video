# sound of the race: his voice from his own cut, his music, SFX. Times are seconds after 127.0 on his timeline
import json,subprocess,numpy as np
SR=48000;T0=127.0;L=13.0;G='media/'
D=json.load(open('cut_list.json',encoding='utf-8'))['Full Clean Cut']
def rd(p,ss,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.4f}','-t',f'{d:.4f}','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
N=int(L*SR);voice=np.zeros((N,2))
for s,n,src,name,*_ in D['audio3']['items']:
    a,b=max(T0,s/25),min(T0+L,(s+n)/25)
    if b<=a: continue
    x=rd(G+name,src/25+a-s/25,b-a);i=int(round((a-T0)*SR));x=x[:N-i];voice[i:i+len(x)]+=x
s0=[c for c in D['audio4']['items'] if c[0]/25<=T0][-1];music=rd(G+s0[3],s0[2]/25+T0-s0[0]/25,L);music=np.pad(music,((0,max(0,N-len(music))),(0,0)))[:N]
W='Whoosh Deep Light 2.wav'
SUPER='RENESIS';ROVER='Freelander';ROAD='60 Kmh Stop Wheel Cam'
STEM={
# 1. the things themselves: supercar engine (its real gear shift at 16.3 s of the file lands on 4.5 = FASTEST CAR), 4x4 diesel, road under the tyres
'cars':[
 dict(type='bed',at=0,to=2.3,file=SUPER,db=-4,**{'from':11.8},fade_in=.15,fade_out=.25,lp=1500),                 # heard from the drone: far, dull
 dict(type='bed',at=0,to=2.3,file=ROVER,db=-6,**{'from':14},fade_in=.15,fade_out=.25,lp=1200),
 dict(type='bed',at=2.1,to=7.3,file=SUPER,db=-4,**{'from':13.9},fade_in=.25,fade_out=.12,env=[[2.1,0],[3.5,-1],[4.4,0],[5.2,2],[6.6,1],[7.0,-5],[7.3,-14]]),
 dict(type='bed',at=2.1,to=7.3,file=ROVER,db=-10,**{'from':24},fade_in=.3,fade_out=.3),
 dict(at=4.75,file='Pass By Tarmac 02',db=-2,dur=2.6,pan=-.2),
 dict(type='bed',at=8.5,to=13,file=ROVER,db=-3,**{'from':18.8},fade_in=.5,fade_out=.5,env=[[8.5,-5],[9.4,1],[11.0,-3],[11.6,3],[13,3]]),  # the strong car takes over, shifts at 11.5
 dict(type='bed',at=0,to=7.4,file=ROAD,db=-13,**{'from':25},fade_in=.2,fade_out=.1,hp=150),
 dict(type='bed',at=9.0,to=13,file=ROAD,db=-15,**{'from':34},fade_in=.6,fade_out=.8,hp=150)],
# 2. foley: every small action
'foley':[
 dict(type='bed',at=0,to=13,file='Salar Atacama',db=-17,**{'from':30},fade_in=.3,fade_out=.8,hp=120),
 dict(at=.2,file='long speed gear.wav',db=-15,pan=-.3),dict(at=.75,file='middle gear.wav',db=-15,pan=.2),dict(at=1.2,file='long speed gear.wav',db=-14,pan=.3),
 dict(at=1.35,file=W,db=-8),dict(at=1.75,file='Storm Wall.mp3',db=-10),dict(at=3.6,file='SaaS-sound-design/Swoosh, woosh.wav',db=-8,pan=-.25),
 dict(at=6.75,file='Brake Skid 04',db=-7,align='start',dur=.78,pan=-.15),                                            # brakes before MEDIA OFFLINE
 dict(at=7.5,file='Massive Debris 10',db=-1,align='start',dur=3.4,pan=-.1),dict(at=7.55,file='Ground Crack.mp3',db=-5),
 dict(type='bed',at=7.6,to=9.3,file='Heavy Rattle',db=-10,**{'from':1.2},fade_in=.05,fade_out=.9,env=[[7.6,0],[9.3,-10]],pan=-.2),
 dict(at=7.62,file='Fast Pass Through Puddle',db=-9,dur=3),dict(at=8.25,file='SaaS-sound-design/Hit.wav',db=-9,pan=-.15,pitch=.85),
 dict(type='bed',at=9.0,to=11.4,file='Gravel Focus On Wheel',db=-9,**{'from':3},fade_in=.4,fade_out=.8),
 dict(at=9.1,file='Sand Shift.mp3',db=-11,pan=.3),dict(at=9.4,file='Fast Pass Through Puddle',db=-6,dur=4,pitch=.8,pan=.25),
 dict(at=10.2,file=W,db=-11,pitch=.85),dict(at=10.35,file='middle gear.wav',db=-15,pan=-.25),dict(at=10.75,file='long speed gear.wav',db=-15),dict(at=11.1,file='middle gear.wav',db=-15,pan=.25),dict(at=11.4,file='long speed gear.wav',db=-15)],
# 3. background score: calm danger, tightens to the pothole, one breath of nothing, falls, then rises with the 4x4
'score':[
 dict(type='bed',at=0,to=7.36,file='Ambience SFX/Deep Bass Drone 2.mp3',db=-1,fade_in=.2,fade_out=.05,env=[[0,-3],[3,-2],[6,1],[7.3,4]]),
 dict(at=0,file='SaaS-sound-design/Bass Dive.wav',db=-8),dict(at=1.95,file='Up Riser 3.wav',db=-14,align='end'),
 dict(at=2.35,file='SaaS-sound-design/Impact, Bass.wav',db=-7),
 dict(at=3.6,file='Ground Pulse.mp3',db=-3),dict(at=4.5,file='Cinematic Hit 1.mp3',db=-9,dur=2.2),dict(at=5.6,file='Ground Pulse.mp3',db=-1),dict(at=6.3,file='Ground Pulse.mp3',db=0),
 dict(at=6.6,file='HITS_026-extracted/Tension Bass.wav',db=-8,dur=.76,align='start'),
 dict(at=7.36,file='Deep Low RIser.mp3',db=-5,align='end',dur=1.9),dict(at=7.2,file='Stretching.wav',db=-7,align='end',dur=2.2),
 dict(at=7.5,file='Cinematic Hit 3.mp3',db=-1,dur=3.4),dict(at=7.5,file='SUBDROP_LOW_004.wav',db=-5,dur=3),dict(at=7.58,file='Special (Saas)/Break  (Drop,  Fall).wav',db=-7,pan=-.2),
 dict(type='bed',at=7.7,to=13,file='Distant No Rain',db=-7,**{'from':80},fade_in=.3,fade_out=.8),
 dict(type='bed',at=8.6,to=13,file='Ambience SFX/Deep Bass Drone 1.mp3',db=-10,fade_in=1,fade_out=.6,env=[[8.6,-4],[11.8,2],[13,0]]),
 dict(at=11.8,file='Riser 2.mp3',db=-11,align='end',dur=2.6),dict(at=11.85,file='Deep Airy Hit.wav',db=-2,dur=1.15),dict(at=11.85,file='SaaS-sound-design/Impact, Bass.wav',db=-6)]}
def stem(k):
    json.dump(STEM[k],open(f'cues_{k}.json','w'))
    r=subprocess.run(['python','../../engine/mix.py',f'cues_{k}.json',f'race {k.upper()}.wav','--lib','sounds','--lib','sfx','--len',str(L),'--gain','-6'],capture_output=True,text=True,encoding='utf-8',errors='replace');return k,r.stdout+r.stderr
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex:
    for k,o in ex.map(stem,STEM):print('==',k);print(o)
def fit(x):return np.pad(x,((0,max(0,N-len(x))),(0,0)))[:N]
S={k:fit(rd(f'race {k.upper()}.wav',0,L)) for k in STEM}
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);v0=db(voice)
e=np.sqrt(np.convolve((voice**2).mean(1),np.ones(4800)/4800,'same'));g=1-.2*np.clip(e/(e.max()*.25),0,1);g=np.convolve(g,np.ones(7200)/7200,'same')[:,None]
LV={'cars':-6,'foley':-7,'score':-8}      # dB against the voice
tot=np.zeros((N,2))
for k in S:
    S[k]=S[k]*10**((v0+LV[k]-db(S[k]))/20)*g;tot+=S[k]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',f'race {k.upper()}.wav'],input=S[k].astype(np.float32).tobytes())
mus=music*10**((v0-18-db(music))/20)
print('voice minus, dB: second | cars | foley | score | all')
for a in np.arange(0,L,1.):
    q=slice(int(a*SR),int((a+1)*SR));print('%3d'%a,*['%6.1f'%(db(voice[q])-db(x[q])) for x in [S['cars'],S['foley'],S['score'],tot]])
m=voice+mus+tot;m[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14.5:TP=-1:LRA=11,aresample=48000','mix3.wav'],input=m.astype(np.float32).tobytes())
