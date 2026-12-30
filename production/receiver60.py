"""Fall Line. Two flight-crew ADR treatments over the approved FX. No change outside this call."""
from pathlib import Path
import sys,numpy as np,os,wave
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base/'cloudRadio'))
import pass02 as p
from sonic import *
from scipy.signal import iirpeak,freqz
original=pcm('soundboardB.wav');reply=p.dialogue();relay=p.relay
def dbu(y):return float(db(fx.rms(y)))
def wire(x):
 # Pressure gradient capsule, peak compression, speech-band transmit limiter.
 # Keep unvoiced consonants. Don't let the gain follower pump between words.
 v=fx.high(x,117,2)
 x=matched(v,-24.)
 v=fx.band(x,267,4050,3)
 v=.895*v+.387*fx.band(x,840,2950,2)+.148*fx.band(x,2030,3290,2)
 peak=uniform_filter1d(maximum_filter1d(np.abs(v),n(.023)),n(.019))
 rms=np.sqrt(np.maximum(0.,uniform_filter1d(v*v,n(.056))))
 g=np.maximum(peak*.51,rms)
 level=np.clip((.110/(g+1.e-5))**.531,.464,1.066)
 v=v*level
 # Slightly asymmetric microphone protection. Remove its DC before filtering.
 w=.207*(np.tanh(6.14*v+.051)-np.tanh(.051))
 w=fx.band(w,336,3350,4)
 # Earphone cup resonance in the pilot's ear. Zero dry voice mixed back in.
 z=w*.795+.368*fx.band(w,633,1402,1)+.271*fx.band(w,2030,2945,1)
 z+=.122*np.roll(fx.band(w,787,2930,1),n(.00089))-.059*np.roll(w,n(.00268))
 return fx.band(z,302,3490,3)
def radio_air(y,on,release):
 # Re-use the hardware transients already heard on the first receive channel.
 relay(y,on,release,.046,.6)
 # Fine grain only exists from squelch-open to squelch-close.
 rng=np.random.default_rng(9177)
 t=fx.clock(release-on+.086)
 haze=fx.band(rng.normal(size=len(t)),455,3610,4)
 churn=fx.band(rng.normal(size=len(t)),915,2220,2)
 hum=fx.band(rng.normal(size=len(t)),285,820,3)
 buff=uniform_filter1d(rng.normal(size=len(t)),n(.011))
 k=np.clip(1.+2.03*buff,.656,1.363)
 open_t=curve(t,(0,0),(.012,1.62),(.038,.94),(.093,.69),(.182,.48),(.43,.52),(len(t)/sr-.172,.5),(len(t)/sr-.077,1.44),(len(t)/sr-.042,.93),(len(t)/sr,0))
 y0=matched((.68*haze+.23*churn+.21*hum)*k*open_t,-39.62)
 place(y,on-.003,y0,.019)
 # Short double click of the relay and a clipped tail.
 for start,pitch,level in [(on-.003,2212,-38.3),(on+.012,1194,-42.),(release+.011,1802,-39.9)]:
  t0=fx.clock(.041)
  r=fx.mode(fx.band(rng.normal(size=len(t0)),330,4622),pitch,.003)*np.exp(-t0/.0035)
  place(y,start,matched(fade(r,.00023,.003),level),.015)
def play(key):
 # One take, including its own breaths, in real time. No pitch or speed changes.
 route={'C':('FlightLineC',.956,3.19,6.426,.926,2.05,-32.9,-21.1),
        'E':('FlightLineE',.582,3.297,6.402,1.456,2.521,-31.3,-21.47)}
 src,a,b,placeat,onset,end,breathlevel,target=route[key]
 # E | transfer to film time by t + 50.820.
 v=pcm(src+'.wav').mean(0)[n(a):n(b)]
 word=fade(wire(fade(v,.009,.041)),.01,.025)
 pre=word[:n(onset-.079)]
 boost=mag(breathlevel-dbu(pre))
 gain=mag(target-dbu(word[n(onset):n(end)]))
 t=fx.clock(len(word)/sr)
 env=curve(t,(0,boost),(onset-.102,boost),(onset-.038,gain),(b-a,gain))
 word=word*env
 work=reply.copy();work[:,n(6.25):n(9.65)]=0.
 place(work,placeat,word,.018)
 # Only slight acoustic crossfeed from the band-limited earphones.
 for i in range(2):
  mask=fx.band(work[i,n(6.25):n(9.93)],430,2820,3)
  for d,g in [(n(.00187)+i*10,.063),(n(.00318)+i*17,-.032)]:
   work[i,n(6.25)+d:n(9.93)]+=mask[:-d]*g
 def flight_gate(y,at,release,pan,g):
  if at<6.:return relay(y,at,release,pan,g)
  radio_air(y,placeat+.023,placeat+end+.139)
 p.dialogue=lambda:work.copy()
 p.relay=flight_gate
 air,_=p.cloud()
 # Preserve every original 24-bit sample elsewhere, including the other pilot.
 out=original.copy()
 a0,b0=n(6.26),n(9.655)
 span=slice(n(45)+a0,n(45)+b0)
 mix=fade(np.ones(b0-a0),.041,.066)
 out[:,span]+=(air[:,a0:b0]-original[:,span])*mix
 print('Receiver',key,'under breath',round(dbu(word[:n(onset-.079)]),2),'phrase',round(dbu(word[n(onset):n(end)]),2),'peak',round(db(abs(word).max()),2),flush=True)
 assert abs(out[:,span]).max()<.682
 path='Receiver'+key
 save(path+'-check.wav',fade(out[:,n(47.88):n(56.73)],.063,.102))
 save(path+'-clip.wav',fade(out[:,n(51):n(56)],.021,.076))
 save(path+'-bus.wav',work[:,n(6):n(10)])
 save(path+'-temp.wav',out[:,span])
 with wave.open('soundboardB.wav','rb')as w:
  spec=w.getparams();raw=w.readframes(w.getnframes())
 with wave.open(path+'-temp.wav','rb')as w:insert=w.readframes(w.getnframes())
 assert len(insert)==6*(b0-a0)
 with wave.open(path+'.wav','wb')as w:
  w.setparams(spec);w.writeframes(raw[:span.start*6]+insert+raw[span.stop*6:])
 final=pcm(path+'.wav')
 assert np.array_equal(final[:,:span.start],original[:,:span.start])
 assert np.array_equal(final[:,span.stop:],original[:,span.stop:])
 print('Confirmed sample identity to',span.start/sr,'and from',span.stop/sr,flush=True)
for x in sys.argv[1:]:play(x)
