"""Fall Line. Cloud study. An audio audition against stills, plus the canyon A/B."""
from radio import *
FOLEY=pcm('Foley.wav')
GRIT=pcm('Grit.wav')
OLD=pcm('../flight_fxQ.wav')
TARO=pcm('Taro.wav').mean(0)
def crop(x,start,end,rms,pitch=1,lo=36,hi=15000,ai=.006,ao=.024):
 v=x[...,n(start):n(end)]
 if pitch!=1:v=resample_poly(v,1000,int(round(pitch*1000)),axis=-1)
 return matched(fade(fx.band(v,lo,hi,2),ai,ao),rms)
def fizz(length,seed):
 r=np.random.default_rng(seed)
 t=fx.clock(length)
 f=fx.band(r.normal(size=len(t)),420,5170,2)
 y=f*.5+fx.band(f,890,2117)*.46+.08*fx.band(f,2705,3671)
 return fade(y*(.85+fx.drift(t,20,.25)+fx.drift(t,96,.24)),.005,.028)
def relay(y,at,release,pan,gain):
 # Clicks surround the passing voice. An unmodulated carrier stays just above the noise floor.
 place(y,at,crop(FOLEY.mean(0),8.98,9.19,-44,.93,280,4600,.001,.023),pan,gain)
 place(y,release,crop(FOLEY.mean(0),9.375,9.58,-45,1.07,190,4250,.001,.027),pan,gain-2.4)
 place(y,at+.01,matched(fizz(release-at+.047,411),-46.8),pan,gain)
 for i,start in enumerate([at+.007,release-.007]):
  dur=(.114,.166)[i];t=fx.clock(dur)
  x=fizz(dur,133+i)*np.exp(-t/(.023+.02*i))
  place(y,start,matched(x,-40.7 if i==0 else -39),pan,gain)
def comms(x,amount):
 # Parallel communications filter, mild receiver saturation, a short reflected path inside the mask.
 z=fx.band(x,293,3650,3)
 z=fx.high(.185*np.tanh(6.3*(z+.405*fx.band(z,930,2790))),268,2)
 z+=.125*fx.band(np.roll(z,n(.0081)),620,2100)
 z=matched(z,db(fx.rms(x)))
 return (1-amount)*x+amount*z
def dialogue():
 y=np.zeros((2,n(15)))
 # The pilot's dry breaths are separate from the transmitted voice.
 tp=voice('Taro',.098,1.116,-33.6,'local')
 ta=voice('Taro',1.161,2.893,-20.45,'radio',.972)
 cp=voice('CelesteB',10.604,11.207,-33.1,'local')
 ca=voice('CelesteB',11.265,13.59,-21.04,'local',.982)
 ce=voice('CelesteB',11.265,13.59,-21.04,'radio',.982)
 relief=voice('Taro',3.269,4.71,-29.2,'radio',.96)
 place(y,2.83,tp,-.042)
 place(y,3.805,comms(ta,.77),-.044,-.2)
 place(y,6.449,cp,.028)
 place(y,7.058,.57*ca+.43*comms(ce,.91),.03,-.08)
 place(y,10.31,comms(relief,.38),-.035,.5)
 # Tight reflections from two separate canopies and helmet shells.
 for side in range(2):
  z=fx.band(y[side],236,4290)
  for d,a in ((.0041,.056),(.0087,.049),(.0163,.031),(.0236,.019),(.0449,.008)):
   k=n(d*(1+.086*side))
   y[side,k:]+=z[:-k]*a
 return y
def cloud():
 clean()
 air=pcm('chaseBed.wav')
 f=np.zeros((2,n(15)))
 # A fine windshield spray fanned across the two canopy panes.
 for a,p,k,g in [(2.252,.42,.927,-37),(2.418,-.6,1.047,-39.1)]:
  place(f,a,crop(FOLEY.mean(0),5.29,8.28,g,k,667,12372,.072,.41),p)
 # Seat webbing and buckle, PTT and open mic edge.
 place(f,2.52,crop(FOLEY.mean(0),.242,1.22,-37.6,.88,113,5320,.02,.15),-.37)
 place(f,5.982,crop(FOLEY.mean(0),5.406,6.107,-44,.63,420,6730,.11,.15),.32)
 relay(f,3.634,5.492,-.085,.9)
 relay(f,6.393,9.292,.08,.35)
 place(f,5.508,matched(fizz(.934,231),-47.9),.05)
 fx.hardware(2.555,.021,.23,.72,.54,fx.INT)
 fx.flex(2.51,.46,.026,-.3)
 fx.layer(2.483,.512,.014,132,1581,.48,-.41,.57,.0,fx.INT)
 fx.punch(2.545,.042,83,.144,-.15,.015,fx.INT)
 # A close air valve under the return of breath. A tiny release before daylight.
 fx.layer(6.568,.432,.009,181,1490,.19,-.14,.64,0,fx.INT)
 fx.hardware(10.481,.012,-.37,1.36,.44,fx.INT)
 fx.layer(10.452,.96,.008,201,796,-.21,.12,.37,.0,fx.INT)
 f+=fx.EXT[:,:n(15)]+fx.INT[:,:n(15)]
 voiceBus=dialogue()
 atm=air[:,n(3):].copy()
 t=fx.clock(15)
 # Key the close air gently from the voice. Keep lower frequencies under the entire exchange.
 env=uniform_filter1d(maximum_filter1d(np.abs(voiceBus).max(0),n(.121)),n(.135))
 follow=np.clip(env/.16,0,1)
 atm-=.28*fx.high(atm,367)*follow
 # Rise in focus on Celeste. Taro's relief bridges the return to open sky.
 f*=curve(t,(0,.5),(2.22,1),(6,1),(10.94,.95),(11.5,0),(15,0))
 out=cap(atm+voiceBus+f)
 return out,air[:,:n(3)]
def lowpass():
 # Exactly seven seconds from 24.50, including the existing close-up and the end of the bank.
 clean()
 x=OLD[:,n(24.5):n(31.5)].copy()
 t=fx.clock(7)
 s=t+24.5
 # Point of hearing moves from the open ravine to the jacketing of the aircraft, then out again.
 under=curve(s,(24.5,0),(25.22,0),(25.56,.11),(26.25,.20),(26.44,.52),(26.62,.57),(26.92,.59),(27.38,.31),(27.90,.12),(28.25,.04),(29.10,.05),(29.49,.22),(29.75,0),(31.50,0))
 y=x*(1-under)+fx.low(x,374,3)*under*.8
 # Retune the two cockpit alerts to a fixed warning pitch, with a shrinking interval.
 w=np.zeros_like(x)
 for i,(at,d,vol) in enumerate([(25.334,.127,-29.4),(25.813,.117,-29),(26.186,.104,-28.3),(26.441,.096,-27.6),(26.634,.095,-26.1),(26.813,.096,-28.2)]):
  q=fx.clock(d+.024)
  phase=fx.wavephase((943+11*np.exp(-q/.0039))*(1+fx.drift(q,113,.00086)))
  sig=np.sin(phase)+.16*np.sin(2.004*phase)+.118*np.sin(3.007*phase)+.07*fx.wind(q,970,1856)
  sig=fx.low(sig,3370)*fx.fade(q,.008,.038)
  place(w,at-24.5,matched(sig,vol),-.164)
  place(w,at-24.5+.031,matched(fx.band(sig,244,1500),vol-15),.53)
 # The breath locks before the first strike on the underside.
 place(w,25.793-24.5,crop(TARO,.08,1.139,-31.8,.9,145,4886,.016,.104),.07)
 place(w,26.174-24.5,crop(FOLEY.mean(0),.262,1.043,-31.8,.76,117,3217,.005,.129),-.39)
 # Do not change the path of the jet. It clears the wash without striking the ground.
 wash=crop(GRIT,.253,2.759,-29.9,1.28,163,7500,.026,.121)
 wash=.205*np.tanh(wash/.205)
 place(w,25.925-24.5,wash)
 place(w,26.272-24.5,crop(GRIT,.35,1.042,-36.7,1.067,504,9912,.03,.013)[:,::-1],d=-.75)
 for at,d,p,v,k in [(26.541,.103,-.58,.103,1.01),(26.638,.153,-.11,.081,1.39),(26.791,.108,.41,.119,.79)]:
  q=fx.clock(d)
  r=fx.scatter(q,253)
  plate=fx.mode(r,334*k,.025)+.45*fx.mode(r,611*k,.019)+.28*fx.mode(r,1118*k,.009)
  place(w,at-24.5,plate*fx.fade(q,.002,.03)*np.exp(-q/.033)*v,p)
  fx.punch(at-24.5+.014,v*.93,115*k,.079,p*.5,.002,fx.INT)
 fx.flex(1.924,.613,.065,.362)
 fx.layer(1.857,.877,.047,43,91,-.17,.21,.39,.02,fx.INT)
 fx.layer(3.403,.68,.033,75,147,-.45,.48,.61,0,fx.INT)
 fx.punch(4.979,.083,77,.128,.29,.005,fx.INT)
 # The ground comes up once more in the bank. Two short pulses clear before the wing rises.
 for at,g in [(29.064,-28.8),(29.359,-27.3)]:
  place(w,at-24.5,matched(sig,g),-.26)
 fx.layer(4.527,.676,.057,43,136,.3,-.25,.56,.009,fx.INT)
 fx.flex(4.892,.382,.035,-.43)
 fx.layer(5.026,.90,.025,355,3064,-.95,.88,.34,.04,fx.INT)
 # Near-ground pressure is continuous. A hard knock would announce a crash.
 pressure=fx.clock(3.25)
 amp=curve(pressure,(0,0),(.51,.14),(.94,.31),(1.21,.75),(1.34,1),(1.69,.88),(2.04,.51),(2.76,.17),(3.25,0))
 floor=fx.wavephase(83-32*amp+4*fx.drift(pressure,9,.79))
 flutter=.68+.26*np.sin(fx.wavephase(12+17*amp))+.15*fx.drift(pressure,24,.89)
 v=(.76*fx.wind(pressure,38,67)+.61*np.sin(floor+.4*np.cos(floor*.37))+.54*fx.wind(pressure,95,199)+.22*fx.wind(pressure,265,491))*flutter
 v+=.31*fx.mode(fx.scatter(pressure,218),136,.023)
 place(w,.711,v*.092*amp)
 place(w,4.64,crop(GRIT,.38,1.69,-35,.92,310,4940,.085,.129)[:,::-1])
 gr=fx.EXT[:,:len(t)]+fx.INT[:,:len(t)]
 # Short buildup under the original pass. Match level so the comparison is fair.
 out=cap(y+w+gr)
 return x,out
def main(label):
 theme,pre=cloud()
 x,b=lowpass()
 arm=OLD.copy()
 arm[:,n(24.5):n(31.5)]=b
 arm[:,n(42):]+=pre
 full=np.concatenate([arm,theme],axis=1)
 assert full.shape==(2,n(60))
 # Continuous handoff at the last old frame. No change to any previous sound source.
 main=cap(full,-2.77)
 clip=fade(main[:,n(45):].copy(),.024,.152)
 save('cloud'+label+'.wav',clip)
 save('soundboard'+label+'.wav',main)
 save('lowA'+label+'.wav',fade(x,.04,.098))
 save('lowB'+label+'.wav',fade(b,.04,.098))
 print('B-A rms dB',round(float(db(fx.rms(b)/fx.rms(x))),2))
 print('One-second RMS',db(np.sqrt((clip**2).reshape(2,15,-1).mean(axis=(0,2)))).round(2))
if __name__=='__main__':main(sys.argv[1])

