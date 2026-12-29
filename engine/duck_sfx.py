# from duck_sfx import tame: x = effects, vo = voice (both N x 2 at 48 kHz), g = dB on the whole layer
# effects sit under the voice: lower as a whole, and any loud stretch is pulled down further while someone speaks
import numpy as np
SR=48000
def tame(x,vo,g,lo=-27.,hi=-19.,ratio=3.):
    n=len(x);x=x*10**(g/20);w=np.hanning(int(.4*SR));w/=w.sum()
    def env(y):p=np.fft.irfft(np.fft.rfft((y**2).mean(1),1<<int(np.ceil(np.log2(n+len(w)))))*np.fft.rfft(w,1<<int(np.ceil(np.log2(n+len(w))))));return np.sqrt(np.maximum(p[len(w)//2:len(w)//2+n],1e-12))
    e=20*np.log10(env(x));v=np.clip((20*np.log10(env(vo))+32)/8,0,1);th=hi+(lo-hi)*v          # speaking: from -27 dB on; nobody speaks: from -19 dB on, so the big hits stay
    return x*(10**(-np.maximum(0,e-th)*(1-1/ratio)/20))[:,None]
