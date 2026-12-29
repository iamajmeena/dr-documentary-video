# puts sound samples on times and writes one WAV:  python mix.py cues.json out.wav --lib <folder> [--lib <folder>] [--len 12] [--gain -6]
# hit: {"at": 3.2, "file": "part of the name", "db": -8, "align": "peak|start|end", "dur": 1.2, "pan": -.3, "pitch": .9, "lp": 2600, "hp": 120}
# bed: {"type": "bed", "at": 0, "to": 7.4, "file": ..., "db": -10, "from": 25, "fade_in": .3, "fade_out": .5, "env": [[0,-5],[7,3]], "pan": 0}
import argparse,json,os,subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt
SR=48000;EXT=('.wav','.mp3','.flac','.aif','.aiff')
def library(roots):
    return sorted(os.path.join(d,f).replace('\\','/') for r in roots for d,_,fs in os.walk(r) for f in fs if f.lower().endswith(EXT) and not f.startswith('._'))
def pick(files,name,n=0):
    k=name.lower();hit=[f for f in files if k in (f if '/' in k else f.rsplit('/',1)[-1]).lower()]
    if not hit:sys.exit('no sample called '+name)
    return hit[min(n,len(hit)-1)]
def read(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).reshape(-1,2).astype(float);return x/(np.abs(x).max()+1e-9)
def shape(x,c):
    k=c.get('pitch',1)
    if k!=1:i=np.arange(int(len(x)/k))*k;x=np.stack([np.interp(i,np.arange(len(x)),x[:,q]) for q in(0,1)],1)
    for key,kind in(('lp','low'),('hp','high')):
        if c.get(key):x=sosfilt(butter(2,c[key]/(SR/2),kind,output='sos'),x,axis=0)
    return x
def anchor(x,how):                       # the sample that has to sit on the beat
    n=SR//100;e=np.convolve(np.abs(x).max(1),np.ones(n)/n,'same')
    if how=='start':return int(np.argmax(e>e.max()*.08))
    if how=='end':return int(np.nonzero(e>e.max()*.05)[0][-1])
    return int(np.argmax(e))
amp=lambda db:10**(np.asarray(db,float)/20)
def pan(x,p):return x*np.sqrt([1-p,1+p])
def bed(x,c,L):
    a,b=c['at'],c.get('to',L);n=int((b-a)*SR);x=x[int(c.get('from',0)*SR):] if c.get('from',0)*SR<len(x) else x
    x=np.tile(x,(n//len(x)+1,1))[:n]*amp(c['db']);t=a+np.arange(n)/SR
    if c.get('env'):p=np.array(sorted(c['env']),float);x=x*amp(np.interp(t,p[:,0],p[:,1]))[:,None]
    i,o=int(c.get('fade_in',.5)*SR),int(c.get('fade_out',1)*SR);g=np.ones(n)
    if i:g[:i]*=np.linspace(0,1,i)[:n]**2
    if o:g[-o:]*=np.linspace(1,0,o)[-n:]**2
    return x*g[:,None]
def main():
    q=argparse.ArgumentParser();q.add_argument('cues');q.add_argument('out');q.add_argument('--lib',action='append',required=True);q.add_argument('--len',type=float,default=20);q.add_argument('--gain',type=float,default=0);o=q.parse_args()
    files=library(o.lib);N=int(o.len*SR);m=np.zeros((N,2));C={};cues=json.load(open(o.cues,encoding='utf8'))
    for c in cues:
        f=pick(files,c['file'],c.get('pick',0));C[f]=C[f] if f in C else read(f);x=shape(C[f],c)
        if c.get('type')=='bed':x=pan(bed(x,c,o.len),c.get('pan',0));s=int(c['at']*SR)
        else:
            if c.get('dur'):n=min(len(x),int(c['dur']*SR));x=x[:n].copy();k=min(n,int(.08*SR));x[-k:]*=np.linspace(1,0,k)[:,None]
            x=pan(x*amp(c['db']),c.get('pan',0));s=int(c['at']*SR)-anchor(x,c.get('align','peak'))
        if s<0:x=x[-s:];s=0
        x=x[:max(0,N-s)];m[s:s+len(x)]+=x
        print(f"{c['at']:7.2f}  {c.get('type','hit'):4} {c['db']:+6.1f} dB  {f.rsplit('/',1)[-1]}")
    m*=amp(o.gain);k=min(N,int(.6*SR));m[-k:]*=np.linspace(1,0,k)[:,None];p=np.abs(m).max()+1e-9;m*=min(1,.89/p)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',o.out],input=m.astype(np.float32).tobytes(),check=True)
    print(f'{len(cues)} sounds, {o.len} s, peak {20*np.log10(np.abs(m).max()+1e-9):.1f} dBFS')
if __name__=='__main__':main()
