"""Fall Line | sound test for four static cloud boards. Stereo 48 kHz."""
from pathlib import Path as P
import numpy as np
import os,sys,math,wave
from scipy.signal import resample_poly,sosfilt,butter,fftconvolve,lfilter
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.interpolate import PchipInterpolator
base=P(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
import flight_fxQ as fx
os.chdir(base)
sr=48000
def n(t):return int(round(sr*t))
def db(x):return 20*np.log10(np.maximum(1e-10,x))
def mag(d):return 10**(d/20.)
def curve(t,*points):
 x,y=zip(*points)
 return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
def pcm(path):
 rate,a=wavfile.read(path)
 if a.dtype.kind=='i':a=a.astype(float)/(2**(a.dtype.itemsize*8-1))
 else:a=a.astype(float)
 if rate!=sr:a=resample_poly(a,sr,rate,axis=0)
 if a.ndim==1:a=np.repeat(a[:,None],2,axis=1)
 return np.ascontiguousarray(a.T)
def save(p,x):
 assert np.isfinite(x).all()
 if x.ndim==1:x=np.stack([x,x])
 rng=np.random.default_rng(16750)
 z=np.rint(x.T*8388607+rng.triangular(-1.,0,1,(x.shape[1],2))).clip(-8388608,8388607).astype('<i4')
 with wave.open(str(p),'wb')as out:
  out.setparams((2,3,sr,z.shape[0],'NONE','not compressed'))
  out.writeframes(z.view('u1').reshape(-1,4)[:,:3].tobytes())
 print(p,'%.4fs, RMS %.2f dBFS peak %.2f dBFS, LR %.3f'%(x.shape[-1]/sr,db(fx.rms(x)),db(np.max(abs(x))),np.corrcoef(x)[0,1]))
def fade(x,ai=.018,ao=.027):
 return x*fx.fade(fx.clock(x.shape[-1]/sr),ai,ao)
def matched(x,rms):
 return x*mag(rms)/fx.rms(x)
def place(bus,t,x,p=0,d=0):
 if x.ndim==1:
  x=x[None,:]*np.sqrt(1+np.array([[-1.],[1.]])*np.clip(p,-1,1))
 i=n(t);left=max(0,-i);right=min(x.shape[-1],bus.shape[-1]-i)
 if right>left:bus[:,i+left:i+right]+=x[:,left:right]*mag(d)
def cap(x,ceiling=-2.9,force=False):
 # A stereo-linked ceiling. Preserve the turbulence and the long quiet spaces.
 top=mag(ceiling)
 peak=maximum_filter1d(abs(x).max(axis=0),n(.035)+1)
 gain=np.minimum(1.,top*.96/(peak+1.e-12))
 y=x*uniform_filter1d(uniform_filter1d(gain,n(.008)),n(.003))
 true=max(np.max(abs(resample_poly(z,4,1)))for z in y)
 y*=top/true if force else min(1.,top/true)
 return y
def clean():
 fx.change_seed(6269)
 for buf in (fx.INT,fx.EXT,fx.CLOSE,fx.FIELD):buf[:]=0
def engine():
 # Map local clock 0..18 to the end of the old pullout, then the proposed 360 new frames.
 clean()
 start=3.
 pts=[(0,.065,58,.09,.15),(.62,.108,60,.08,.18),(1.4,.32,69,-.06,.25),
 (2.7,.76,85,-.23,.31),(3.08,.90,90,-.24,.34),(3.86,1.0,99,-.08,.34),
 (4.56,.95,103,.02,.29),(5.16,.89,106,.23,.19),(5.81,.71,102,.04,.14),
 (6.65,.64,97,.04,.11),(7.98,.45,95,.01,.1),(8.98,.37,93,.024,.08),
 (9.76,.34,89,-.04,.08),(11.42,.35,88,.012,.08),(12.74,.4,90,.035,.15),
 (13.56,.56,91,.05,.19),(14.01,.9,94,-.31,.23),(14.69,.79,90,-.24,.26),
 (15.91,.53,83,.08,.22),(17.3,.35,75,.46,.14),(18,.22,73,.50,.12)]
 fx.engines(0,pts,.132)
 fx.cockpit(5.4,3.89,.065);fx.cockpit(8.91,5.36,.033)
 fx.flex(4.36,1.07,.049,.12)
 fx.layer(3.9,1.85,.034,286,3042,-.72,.93,.44,0,fx.EXT)
 fx.layer(3.83,1.54,.059,38,181,-.63,.47,.51,0,fx.EXT)
 fx.layer(13.84,2.35,.034,121,927,-.8,.75,.253,0,fx.EXT)
 fx.layer(13.93,2.20,.016,670,3416,.31,-.43,.29,0,fx.EXT)
 t=fx.clock(18)
 # Exterior, damped through helmet, then a more distant, steady pass.
 exterior=curve(t,(0,1),(5.39,1),(5.56,0),(13.96,0),(14.13,1),(18,1))
 level=curve(t,(0,.59),(3,.88),(5.47,.87),(5.60,.55),(6.12,.47),
 (6.58,.29),(8.77,.29),(9.27,.2),(10.12,.19),(11.97,.21),(12.85,.25),
 (13.85,.27),(14.16,.42),(14.81,.48),(16.5,.36),(18,.21))
 air=fx.EXT[:,:len(t)].copy()
 air=air*exterior+fx.low(air,338,3)*(1-exterior)
 air=air*level+fx.INT[:,:len(t)]*curve(t,(0,.46),(6.4,.64),(7.35,.43),(9.33,.58),(13.62,.75),(18,.49))
 # Little asymmetric eddies. The cloud has no intrinsic sound.
 for i in range(2):
  w=fx.wind(t,183,1818)*.132+fx.wind(t,440,5000)*.051+fx.wind(t,66,388)*.20
  air[i]+=w*curve(t,(0,0),(2.62,.027),(4.41,.078),(5.38,.041),(5.58,.009),(9,.008),(11.51,.005),(13.96,.01),(14.17,.054),(16,.035),(18,.018))*(1+fx.drift(t,8,.2))
 return fade(fx.high(air,26,2),.055,.43)
if __name__=='__main__' and 'bed' in sys.argv:
 save('chaseBed.wav',cap(engine()))

