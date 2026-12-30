"""FALL LINE  /  45-second cut P  /  original stereo effects print
Run python -B flight_fxP.py to print the 24-bit, 48 kHz WAV next to this script.
No sample library, score or speech. Every event below is synthesized at mix rate.
Cues in seconds or one-based frame numbers at 24 fps.
"""
from pathlib import Path
import wave
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, lfilter
from scipy.interpolate import PchipInterpolator

SR=48000
N=45*SR
pi=np.pi; twopi=pi*2
rng=np.random.default_rng(5368454)
U=rng.uniform

def clock(duration):
    return np.arange(round(SR*duration),dtype=np.float64)/SR
def ease(u):
    q=np.clip(u,0.,1.)
    return q*q*(3.-2.*q)
def fade(t,attack=.009,release=.015):
    return ease(t/attack)*ease((t[-1]-t)/release)
def interp(t,pts):
    return np.interp(t,*zip(*pts))
def trace(t,knots):
    times,vals=zip(*knots)
    return PchipInterpolator(times,vals)(np.clip(t,times[0],times[-1]))
def swell(t,at,width):
    return np.exp(-.5*((t-at)/width)**2)
def drift(t,hz,depth=1.):
    x=np.arange(0,t[-1]+1/hz,1/hz)
    return np.interp(t,x,U(-depth,depth,size=len(x)))
def wavephase(hz):
    return (twopi/SR)*np.cumsum(hz)
def low(x,hz,n=2):
    return sosfilt(butter(n,hz,fs=SR,btype='lowpass',output='sos'),x)
def high(x,hz,n=2):
    return sosfilt(butter(n,hz,fs=SR,btype='highpass',output='sos'),x)
def band(x,lo,hi,n=2):
    return sosfilt(butter(n,(lo,hi),fs=SR,btype='bandpass',output='sos'),x)
def rms(x):
    return np.sqrt(np.mean(x*x)+1.e-18)
def wind(t,lo,hi,n=2):
    pad=int(min(6000,max(64,SR*2/lo)))
    a=band(rng.standard_normal(len(t)+pad),lo,hi,n)[pad:]
    return a/rms(a)
def poles(x,hz,decay):
    # Resonant surfaces excited by pressure rather than continuous sine tones.
    w=twopi*hz/SR
    q=np.exp(-1/(SR*decay))
    return lfilter([np.sin(w)],[1.,-2.*q*np.cos(w),q*q],x)
def mode(x,f,d):
    y=poles(x,f,d)
    return y/rms(y)
def scatter(t,density,roughness=.65):
    # A Poisson train of granular surface contacts. Variable excitation and sign.
    y=np.zeros_like(t)
    n=max(3,int(len(t)*density/SR))
    j=rng.integers(0,len(t),n)
    np.add.at(y,j,rng.normal(size=n)*(1+U(-roughness,roughness,n)))
    return y

# Three listening perspectives and a separate wall-reflection send.
EXT,INT,CLOSE,FIELD=[np.zeros((2,N),np.float64) for j in range(4)]
def emit(at,src,x=0.,rev=.25,bus=EXT):
    i=int(round(at*SR)); a=max(-i,0); b=min(len(src),N-i)
    if a>=b:return
    x=np.clip(x,-1,1)
    if np.ndim(x):x=x[a:b]
    for c,direction in enumerate((-1.,1.)):
        gain=np.sqrt(.5+direction*.486*x)
        y=src[a:b]*gain
        # Time of flight across a 17-cm head, weighted toward the near ear.
        # Apply a restrained fraction of the interaural delay. Keep bass aligned.
        if b-a>1800 and bus is not INT:
            rear=np.maximum(0.,-direction*x)
            if np.max(rear)>.04:
                hiss=high(y,198)
                delay=.000347*SR*rear
                sample=np.arange(len(y))
                shadow=np.interp(sample-delay,sample,hiss,left=0.)
                y=y-hiss+shadow-.285*rear*high(shadow,3010)
        bus[c,i+a:i+b]+=y
        if rev:FIELD[c,i+a:i+b]+=rev*y
def layer(t0,dur,vol,lo,hi,pan1,pan2,peak=.39,rev=.29,bus=EXT):
    t=clock(dur)
    e=fade(t,dur*peak,dur*(1-peak))
    v=wind(t,lo,hi)*e*(1+drift(t,U(9,23),.31)+drift(t,42,.11))
    emit(t0,v*vol,pan1+(pan2-pan1)*ease(t/dur),rev,bus)
def punch(at,vol,pitch=88,dec=.22,pan=0.,edge=.004,bus=EXT):
    # Short pressure front with a finite-depth low-frequency decay.
    t=clock(dec*6)
    w=wavephase(pitch*(.475+.78*np.exp(-t/.033)+.15*np.exp(-t/.114))*(1+drift(t,19,.035)))
    z=.78*np.sin(w)+.34*np.sin(1.86*w+.31)*np.exp(-t/.112)
    z+=.44*wind(t,39,103)+.37*wind(t,86,317)*np.exp(-t/.046)
    emit(at,vol*z*np.exp(-t/dec)*fade(t,edge,.03),pan*.47,.30,bus)
def shock(at,vol,pan):
    # Air popping around a fast pass. The second pressure edge trails the first.
    t=clock(.124)
    a=swell(t,.006,.0028)-.72*swell(t,.018,.0061)
    a+=.46*swell(t,.029,.002)-.22*swell(t,.054,.010)
    z=.5*wind(t,85,470)+.15*wind(t,320,4500)
    emit(at,vol*fade(t,.001,.016)*(a+z*np.exp(-t/.022)),pan,.40)
def buff(at,d,v,p):
    # Individual turbulence buffets shaking a wingtip or camera mount.
    t=clock(d)
    h=np.zeros_like(t)
    for u in U(0,d,int(d*15)+3):h+=U(.34,1.2)*swell(t,u,U(.009,.034))
    h=np.tanh(h)
    z=.79*wind(t,31,83)+.48*wind(t,71,165)+.15*wind(t,160,470)
    emit(at,v*z*h*fade(t,d*.13,d*.19),p,.13)


# Aircraft ---------------------------------------------------------------
def machinery(t,rps,load=1.,side=0,bright=1.):
    """Two imperfect spools and broad, chopped combustion pressure.
    rps controls the shaft. Intake resonances and the air tearing at the nozzle
    run on slightly different clocks. The undercarriage has its own resonances.
    """
    rps=rps*(1+side*.014+drift(t,9,.009)+drift(t,37,.005))
    a=wavephase(rps)
    b=wavephase(rps*1.713*(1+drift(t,13,.013)))
    pulses=(.52+.48*np.cos(a+.14*np.sin(b)+drift(t,61,.19)))**4
    pulses+=(.42+.38*np.cos(2.022*a+drift(t,44,.28)))**3
    exhaust=wind(t,37,119)*.47+wind(t,94,390)*.38
    exhaust+=.205*wind(t,360,1240)+.106*wind(t,1050,3610)
    exhaust*=.84+.5*pulses+.115*np.sin(3.11*b)+drift(t,24,.13)
    exhaust*=1+drift(t,5,.16)+drift(t,58,.09)
    grind=np.tanh((pulses-.36)*2.4+.33*np.sin(b)+.22*wind(t,60,340))
    grind=.52*grind+.142*np.sin(a*3.006+.51*np.sin(b))
    intake=.068*np.sin(6.84*b+drift(t,88,.55)+.21*np.sin(a))
    intake+=.039*np.sin(9.45*b+.67*np.cos(1.05*a)+drift(t,160,.71))
    intake+=.11*wind(t,743,960)*(.44+pulses)+.057*wind(t,1810,6560)
    hot=band(scatter(t,1500),220,3100)
    hot=.068*hot/rms(hot)*(1+drift(t,11,.69))
    return .82*exhaust+.78*grind+bright*intake+hot*load

def engines(start,points,v):
    # Envelope rows are t, strength, rotor rate, screen position, intake exposure.
    t=clock(points[-1][0]-start)
    a,hz,p,b=[trace(t+start,[(r[0],r[j]) for r in points]) for j in range(1,5)]
    a*=fade(t,.06,.118)
    for side in [-1,1]:
        sig=machinery(t,hz,.8+.23*a,side,b)
        emit(start,sig*v*a,p+.31*side,.31)
    # Centre mass travels through the hull. Never a constant-pitch sub.
    rum=.56*wind(t,27,68)+.48*wind(t,90,219)
    rum*=.85+.27*np.cos(wavephase(.64*hz))+drift(t,7,.28)
    emit(start,.52*v*rum*a,p*.24,.24)

def path(t,approach,speed,miss):
    # Solve reception time = emission time + acoustic path delay.
    # Offset the closest audible point so it lines up with picture.
    emission=(t-approach)*2.
    d=np.sqrt(miss**2+(emission*speed)**2)
    arrival=emission+(d-miss)/343.
    u=np.interp(t-approach,arrival,emission)
    rho=np.sqrt(miss**2+(u*speed)**2)
    return u,(u*speed)/rho,miss/rho
def travel(y,idx):
    return np.interp(idx,np.arange(len(y)),y)
def fly(cue,v,direction=1,miss=11,speed=127,freq=91,lean=.0,tail=.76,openair=False):
    # Retarded source time for both the rotating machinery AND broadband noise.
    span=miss/speed
    pre=min(1.5,.32+6.2*span);post=min(2.,.41+10.*span)
    t=clock(pre+post);start=cue-pre
    u,cos,g=path(t,pre,speed,miss)
    idx=(u-u[0])*SR
    src=clock((u[-1]-u[0])+.03)
    h=fade(t,.34*pre,.38*post)
    x=cos*direction*.87
    y=travel(machinery(src,freq*(1+drift(src,3,.051)),1.,1,1.13),idx)
    # Intake forward; nozzle roar emerges after passage. Atmospheric rolloff
    # and the two turbine wakes arrive separately.
    inlet=(.5-.5*cos)
    f=wavephase(freq*7.8*(1+drift(src,11,.022)))
    whir=travel(.27*np.sin(f+.57*np.sin(f*.104))+.103*np.sin(f*1.796),idx)
    body=.75*y+.63*low(y,363)+.43*whir*inlet
    body+=(.23*wind(t,72,254)+.08*wind(t,438,3270))*g
    body*=g**(.83+lean)*h
    emit(start,v*body,x,.16 if openair else .48)
    hotbody=wind(t,39,169)*.61+wind(t,85,713)*.39+wind(t,730,2890)*.18
    hotbody+=.10*wind(t,1535,7800)
    hotbody*=1+drift(t,17,.25)+drift(t,56,.23)
    wake=hotbody*(.52+.48*cos)*g**.69*tail*h
    emit(start+.038,v*wake,x*.89,.22 if openair else .37)
    shock(cue-.012,.46*v,-.21*direction)
    buff(cue+.024,.24+span*2.1,v*.31,.44*direction)
    if not openair:
        emit(start+.034,v*.15*band(body,69,1300),-.34*x,.28)

def shear(cue,v,direction=1,d=.86,tone=510,breath=1.,bias=0.):
    # Inert objects at varying offsets. A narrow blade of air, then buffeting.
    t=clock(d)
    u,pc,g=path(t,d*.405,U(97,153),d*U(6.5,12))
    idx=(u-u[0])*SR
    s=clock(u[-1]-u[0]+.012)
    sig=.61*wind(s,68,333)+.37*wind(s,305,954)+.21*wind(s,934,3928)*breath
    if tone:
        sig+=.34*wind(s,tone*.86,tone*1.11,3)+.145*wind(s,tone*1.51,tone*1.91)
        sig+=.067*np.sin(wavephase(tone*(1+drift(s,66,.15))))
    z=travel(sig,idx)
    x=direction*.89*pc+bias
    emit(cue-.405*d,v*z*fade(t,.14*d,.19*d)*g**1.17,x,.28)
    emit(cue-.38*d,v*.36*wind(t,36,178)*g**.68*fade(t,.21*d,.26*d),x*.59,.25)

def boost(cue,v,length=1.18,p=.0,rate=1.):
    # Bypass closes, compressors spool, ignition lights both chambers then fades.
    t=clock(.52*length);q=t/t[-1]
    up=wavephase(rate*(282+511*ease(q))*(1+drift(t,49,.019)))
    x=.25*np.sin(up+.18*np.sin(.131*up))+.117*np.sin(2.6*up)
    x+=.55*wind(t,454,1520)+.26*wind(t,1801,5924)
    emit(cue-.415*length,v*.36*x*fade(t,.376*length,.128*length),p-.22,.17)
    punch(cue,v*1.15,94*rate,.16*length,p)
    for i in (-1,1):
        t=clock(length); q=t/length
        a=wavephase(rate*(58+62*ease((q+.07)*1.29))*(1+drift(t,32,.013)+i*.019))
        blast=.46*wind(t,47,148)+.37*wind(t,161,495)+.21*wind(t,505,1989)
        blast+=.118*wind(t,1471,8894)*np.exp(-q*5)
        blast+=.24*np.sin(a+.28*np.sin(a*2.2))+.10*np.sin(a*3.08)
        blast*=1+drift(t,41,.253)+drift(t,103,.094)
        hot=band(scatter(t,2370),139,2960)
        blast+=.155*hot/rms(hot)*np.exp(-q*4.)
        emit(cue+.014+i*.013,v*blast*fade(t,.014,.82*length),p+i*.29,.36)
    shock(cue+.07,.32*v,p)


# Stone and debris -------------------------------------------------------
def chip(at,v,size,p):
    """Contact, edge ring, low rebound. Mass changes decay and resonances."""
    t=clock(.33*size);q=t/size
    impact=band(scatter(t,2100/size),690/size,min(14400,5150/size))
    attack=.69*wind(t,484/size,min(15600,3850/size))
    attack+=.35*impact/rms(impact)
    ring=.68*wind(t,152/size,541/size)
    for f in (413,703,1044):
        ring+=.113*np.sin(2*pi*f*U(.76,1.16)*q)
    body=.61*wind(t,76/size,197/size)
    sig=attack*np.exp(-q/.0073)+ring*np.exp(-q/.021)+body*np.exp(-q/.058)
    emit(at,v*sig*fade(t,.00037*size,.006),p,.38)
def shower(at,d,v,n,p=0,st=.73,direction=0):
    for i in range(n):
        a=U(0,d)
        pos=np.clip(p+U(-st,st)+(a/d-.5)*direction,-.97,.97)
        s=U(.19,.87)
        amp=v*(1-.52*a/d)*U(.15,1)*s**.24
        chip(at+a,amp,s,pos)
        if i%5==0:
            chip(at+a+U(.031,.086),amp*.36,s*.83,pos*.87)
def grit(cue,d,v,p,q):
    t=clock(d)
    exc=scatter(t,U(1140,3420))
    s=band(exc,U(921,1940),U(5450,11370))
    s=s/rms(s)*(.67+drift(t,51,.49))+.27*wind(t,486,2739)
    h=fade(t,d*.12,d*.69)
    emit(cue,v*s*h,p+(q-p)*ease(t/d),.19)
def crack(at,v,p,size=1):
    # A granular stress wave crawls sideways across the stone before it releases.
    t=clock(.84*size)
    t0=t-.19*size
    grain=scatter(t,1700)
    stress=.40*mode(grain,352/size,.008)+.32*mode(grain,862/size,.003)
    stress+=.29*wind(t,67,377)
    h=fade(t,.17*size,.36*size)*(swell(t0,-.034*size,.039*size)+.48*swell(t0,.084*size,.105*size))
    emit(at-.19*size,.40*v*stress*h,p*ease(t/.15),.38)
    for j,(delay,mag) in enumerate([(0,1),(.014,.60),(.041,.72),(.059,.42),(.146,.55),(.27,.37)]):
        chip(at+delay*size,v*mag,U(.69,1.34)*size,p*(1-j*.29))
    t=clock(.97*size);q=t/size
    w=.72*wind(t,42,123)+.54*wind(t,113,286)+.18*wind(t,215,905)
    w*=1+drift(t,22,.32)
    emit(at+.015,v*.72*w*fade(t,.026,.61*size)*np.exp(-q/.29),p*.49,.49)
    punch(at+.036,v*1.32,96/size,.213*size,p)
    shower(at+.027,.71*size,v*.35,17,p*.54)
def avalanche(start,d,v,pan1=-.63,pan2=.44):
    t=clock(d); q=t/d
    base=wind(t,29,84)*.82+wind(t,74,221)*.35+wind(t,208,621)*.17
    base*=1+drift(t,7,.31)+drift(t,27,.22)
    emit(start,v*base*fade(t,.27*d,.61*d),pan1+(pan2-pan1)*q,.5)
    for j in range(round(d*3.4)):
        a=U(.06,.82); p=pan1*(1-a)+pan2*a+U(-.34,.34)
        strength=v*(.57+.52*np.sin(a*pi))*U(.39,.94)
        chip(start+a*d,strength,U(.83,1.93),p)
        shower(start+a*d+.03,.34,strength*.39,6,p,.34)
    grit(start+.13*d,.77*d,v*.074,pan1,pan2)


# Close mechanisms, pilot and capsule ---------------------------------
def hardware(at,v,p,k=1.,ring=1.,bus=CLOSE):
    """A pin, a milled bracket, a larger body, audible in that order."""
    t=clock(.57)
    x=.50*wind(t,613,4301)*np.exp(-t/.006)+.53*wind(t,228,1194)*np.exp(-t/.016)
    for f,r,d in [(262,.28,.055),(479,.23,.072),(751,.29,.068),(1269,.148,.042),
                  (2206,.139,.043),(3021,.173,.016),(5751,.10,.013)]:
        hz=k*f*U(.988,1.017)
        x+=r*np.sin(twopi*hz*t)*np.exp(-t/(d*ring))
    x+=.21*wind(t,102,371)*np.exp(-t/.024)
    emit(at,v*x*fade(t,.00067,.016),p,.15,bus)
    # A springy return on the frame a few milliseconds later.
    x=.52*wind(t,125,390)+.36*np.sin(twopi*169*k*t)+.31*wind(t,469,1850)
    emit(at+U(.007,.016),v*.39*x*np.exp(-t/.027)*fade(t,.00081,.017),p*.8,.12,bus)
def jetvalve(at,d,v,p,reverse=False):
    """Pilot valve, screw motor under load and the air venting from one port."""
    t=clock(d);q=t/d
    face=fade(t,d*.081,d*.178)
    zz=1-q if reverse else q
    rate=(37+44*face+12*zz)*(1+drift(t,22,.019)+.04*np.sin(24.7*q))
    a=wavephase(rate)
    z=np.sin(4.23*a+.17*np.sin(a))*.26+np.sin(7.27*a)*.14+.16*np.sin(1.87*a)
    teeth=band((.5+.5*np.cos(a*1.48))**9,116,1311)
    z+=.51*teeth+.24*wind(t,327,1196)+.32*wind(t,716,3457)+.105*wind(t,2345,8800)
    z*=face*(.91+drift(t,44,.22))
    emit(at,v*z,p+.14*zz,.12,CLOSE)
    layer(at+d*.72,.15+d*.32,v*.33,591,6800,p*.66,p,.16,.096,CLOSE)
    hardware(at-.01,v*.66,p*.64,1.48,.47)
def landing(at,v,p,k=1):
    # Compound latch closes in three tight stages. Hard edges, then dull load.
    jetvalve(at-.147,.146,v*.31,p,True)
    hardware(at-.017,v*.32,p*.57,k*1.61,.62)
    hardware(at,v,p,k,.83)
    punch(at+.003,v*.78,184*k,.051,p,.0016,CLOSE)
    hardware(at+.038,v*.51,p*.58,k*.76,.71)
def flex(at,d,v,p):
    # Torsion creak and loose panel vibration as the wing loads up.
    t=clock(d);q=t/d
    e=fade(t,.36*d,.56*d)*(1+drift(t,24,.48))
    exc=band(scatter(t,440),55,2270)
    w=.52*mode(exc,U(98,155),.029)+.32*mode(exc,U(215,281),.012)+.19*mode(exc,436,.008)
    a=wavephase((173+65*np.sin(q*pi))*(1+drift(t,53,.052)))
    w+=.24*np.sin(a)+.22*np.sin(a*2.033)
    emit(at,v*w*e,p,.11)
def scrape(at,v,p,d=.405):
    # Rub, catch and release. Loose hot spall decelerates on impact.
    t=clock(d)
    exc=scatter(t,1704)
    w=.37*mode(exc,1560,.009)+.34*mode(exc,2721,.003)+.36*mode(exc,480,.006)
    a=wavephase((1920-956*t/d)*(1+drift(t,199,.073)+drift(t,24,.055)))
    w+=.38*np.sin(a+.24*np.sin(a*.021))+.27*wind(t,2301,7337)
    w*=1+drift(t,38,.48)
    emit(at,v*w*fade(t,.011,d*.49),p-.34*ease(t/d),.24)
    for n in range(33):
        t=clock(U(.015,.065))
        z=wind(t,1638,9341)+.36*np.sin(t*twopi*U(2210,6474))
        emit(at+U(0,d+.066),v*U(.13,.55)*z*fade(t,.00024,.004)*np.exp(-t/.0048),p*U(.25,1),.17)
    grit(at+.045,d+.16,v*.19,p,.1)
def beacon(at,v,p,locked=False):
    # A physical transducer struck in its shell. A brief, paired location ping,
    # not an alarm. Only one lower resonant pressure release after engagement.
    for j in range(1 if locked else 2):
        t=clock(.44 if locked else .267)
        hz=(718 if locked else 1120-19*j)
        timing=at+j*.169
        h=wavephase(hz*(1+.024*np.exp(-t/.011)+drift(t,187,.0012)))
        w=.63*np.sin(h)+.12*np.sin(1.012*h+.28)+.097*np.sin(2.052*h)+.13*np.sin(.5025*h)
        w+=.24*wind(t,885,2800)*np.exp(-t/.015)
        env=np.exp(-t/(.138 if locked else .070))*fade(t,.009,.036)
        emit(timing,w*env*v*(1-j*.27),p-j*.071,.39,EXT if not locked else CLOSE)
        t=clock(.265)
        emit(timing+.012,.24*v*wind(t,hz*.89,hz*1.12)*np.exp(-t/.043)*fade(t,.008,.017),p,.19)
def pod(at,d,v,p0,p1):
    # Tumbling air over a hollow shell, changing its angle to the camera.
    t=clock(d);q=t/d
    a=wavephase((3.3+2.6*q)*(1+drift(t,12,.15)))
    val=.5+.5*np.cos(a)
    x=.53*wind(t,111,428)+.31*wind(t,583,3230)+.21*wind(t,334,460)
    x+=.143*np.sin(wavephase((287+58*val)*(1+drift(t,27,.069))))
    emit(at,v*x*(.42+.36*val)*fade(t,d*.21,d*.4),p0+(p1-p0)*ease(q),.25)
    layer(at+.043,.89*d,v*.49,53,214,p0*.68,p1*.79,.65,.26)
def mask(at,d,v,inhale=True):
    """Turbulence passes through the breathing tube, mouth and mask cavity.
    Pure air, irregular in time, weighted by the diaphragm and little valve."""
    t=clock(d); q=t/d
    pulses=[(0.,0),(.09,.44),(.32,.84),(.69,1),(.87,.82),(1,0)] if inhale else [
            (0.,0),(.053,.69),(.18,1.),(.34,.86),(.48,.54),(.67,.35),(.85,.21),(1.,0)]
    env=trace(q,pulses)
    env*=fade(t,.012,.033)*(1+drift(t,34,.135)+drift(t,11,.14))
    x=wind(t,110,6440)
    a=mode(x,365 if inhale else 268,.0036)*.35
    a+=.49*mode(x,944 if inhale else 688,.0019)
    a+=.34*mode(x,1741 if inhale else 983,.0011)
    a+=.146*mode(x,2882,.00067)+.122*mode(x,4302,.00031)
    a+=wind(t,87,384)*.28
    filt=(.39+.61*q) if inhale else (1-.76*q)
    y=.31*mode(x,1510 if inhale else 471,.0034)
    y+=.17*wind(t,2434,5530)
    a=band(a+filt*y,151,6218)
    a+=.22*np.interp(t-.00184,t,a,left=0)
    emit(at,v*env*a,-.025,.0,INT)
    t=clock(.048)
    emit(at+.017,v*.3*wind(t,481,2894)*np.exp(-t/.014)*fade(t,.0008,.005),-.03,0,INT)
def cockpit(at,d,v):
    """A pair of structure-borne brush tones, pressurized air, helmet rattle."""
    t=clock(d)
    env=fade(t,.103,.145)
    y=.50*wind(t,39,93)+.37*wind(t,104,169)+.19*wind(t,130,431)
    y+=.23*np.sin(wavephase(117*(1+drift(t,6,.021))))
    emit(at,v*y*env,0,0,INT)
    for p in [-.72,.72]:
        emit(at,v*.19*env*wind(t,116,1417),p,0,INT)
    for j in range(6):
        t=clock(.055)
        z=wind(t,391,2156)*np.exp(-t/.009)+.4*np.sin(2*pi*t*U(566,883))*np.exp(-t/.014)
        emit(at+U(.09,d-.103),v*.21*fade(t,.001,.008)*z,U(-.42,.42),0,INT)
    # Fabric/harness flex.
    layer(at+.062,.28,.23*v,753,4272,-.28,.25,.38,.0,INT)


# Editorial cue sheet ---------------------------------------------------
def atmosphere():
    knots=[(0,.24),(.54,.68),(1.72,.51),(2.41,.39),(3.1,.27),(4.8,.56),
           (6.13,.71),(7.56,.84),(8.08,.62),(9.4,.39),(10.6,.58),(11.65,.41),
           (13.1,.64),(14.6,.42),(15.82,.73),(17.35,.46),(18.49,.62),
           (20.66,.36),(21.59,.13),(22.32,.021),(22.96,.22),(23.44,.62),
           (24.88,.86),(25.54,.71),(26.72,.98),(27.72,.64),(29.42,.78),(30.73,.57),
           (31.85,.30),(33.41,.58),(34.49,.53),(35.23,.28),(36.61,.49),(38.83,.70),
           (39.57,.67),(40.95,.26),(42.62,.19),(43.28,.18),(44.98,.07)]
    for begin,end in [(0,15.8),(15.52,31.7),(31.42,45)]:
        t=clock(end-begin)
        env=trace(t+begin,knots)*fade(t,.183 if begin else .021,.17)
        for p in (-.78,.78):
            y=.036*wind(t,118,308)+.018*wind(t,275,833)+.0078*wind(t,772,3941)
            y*=1+drift(t,3,.29)+drift(t,14,.17)
            emit(begin,env*y,p,.11)
        emit(begin,env*.038*wind(t,31,122),drift(t,2,.32),.04)

def change_seed(seed):
    global rng,U
    rng=np.random.default_rng(42199+seed)
    U=rng.uniform

# Shot-specific recording positions, edition P. The first sample of every
# picture frame is exact at this sample rate. Frame 1081 is the out point.
FPS=24
assert SR%FPS==0 and N==1080*(SR//FPS)
def F(frame):return (frame-1)/FPS

# The camera tracks below are sampled from the editorial camera offsets and
# aircraft orientation in the original lensN.py / flight.py for these retained shots. The two nacelle centres sit at
# (-0.65, +/-2.75, 0.09) in the airframe. Columns are frame, pair of distances
# in metres, projected left/right positions and cosine to each intake axis.
# The starboard engine is first in each pair. Intermediate positions interpolate
# continuously. No picture, source recording or other script is needed to print.
LINEUP=[
  (456,30.117,33.575,0.246,0.053,-0.818,-0.734),
  (460,28.701,32.183,0.264,0.051,-0.817,-0.729),
  (469,26.451,30.045,0.29,0.058,-0.785,-0.691),
  (481,21.694,25.67,0.299,0.056,-0.566,-0.478),
  (491,16.48,20.722,0.215,0.006,-0.102,-0.082),
  (500,12.319,16.722,0.137,-0.037,0.222,0.164),
  (508,9.121,13.821,0.073,-0.084,0.358,0.236),
  (515,6.849,11.747,0.028,-0.063,0.475,0.277),
  (523,5.049,10.08,-0.152,-0.028,0.56,0.28),
  (529,4.347,9.393,-0.29,-0.006,0.567,0.262),
  (538,3.901,8.944,-0.34,-0.026,0.578,0.252),
  (548,3.682,8.726,-0.249,-0.122,0.596,0.251),
  (557,3.565,8.223,-0.04,-0.238,0.539,0.234),
]
BANK=[
  (674,14.736,15.019,0.262,-0.325,-0.965,-0.947),
  (679,13.921,15.275,0.254,-0.321,-0.974,-0.888),
  (686,12.871,15.627,0.232,-0.282,-0.923,-0.76),
  (692,12.638,16.678,0.15,-0.229,-0.773,-0.586),
  (698,13.738,18.662,0.057,-0.143,-0.478,-0.352),
  (703,13.521,18.664,0.004,-0.079,-0.209,-0.152),
  (708,12.998,18.087,-0.09,-0.047,0.103,0.074),
  (710,12.78,17.772,-0.139,-0.037,0.25,0.18),
  (714,12.696,17.305,-0.244,0.001,0.557,0.409),
  (718,12.684,16.729,-0.356,0.047,0.772,0.585),
  (722,12.414,14.985,-0.414,0.101,0.921,0.763),
  (727,13.229,14.617,-0.297,0.124,0.978,0.885),
  (733,14.056,15.563,-0.159,0.07,0.977,0.883),
  (738,14.716,16.005,-0.082,0.032,0.975,0.897),
  (744,15.269,16.189,-0.054,0.04,0.989,0.932),
  (748,15.73,16.41,-0.101,0.113,0.999,0.957),
]
CLEAR=[
  (955,17.818,18.328,0.15,-0.2,-0.993,-0.965),
  (958,16.785,16.793,0.133,-0.21,-0.967,-0.967),
  (963,17.378,16.628,0.122,-0.233,-0.865,-0.903),
  (967,17.731,17.049,0.137,-0.258,-0.729,-0.759),
  (972,17.246,17.964,0.148,-0.261,-0.431,-0.414),
  (977,17.207,19.932,0.084,-0.178,-0.045,-0.039),
  (982,17.092,21.34,-0.092,-0.056,0.369,0.296),
  (987,17.668,21.981,-0.244,0.025,0.678,0.545),
  (992,17.672,20.854,-0.291,0.049,0.863,0.732),
  (995,17.281,19.855,-0.301,0.053,0.899,0.783),
  (998,15.486,17.892,-0.344,0.039,0.875,0.758),
  (1001,12.741,15.375,-0.426,0.001,0.773,0.641),
  (1003,11.037,14.096,-0.473,-0.038,0.639,0.5),
  (1005,9.762,13.607,-0.434,-0.074,0.376,0.27),
  (1007,10.052,14.572,-0.262,-0.097,-0.038,-0.026),
  (1010,13.215,17.844,-0.057,-0.094,-0.45,-0.333),
  (1015,19.362,23.742,-0.009,-0.131,-0.655,-0.535),
  (1021,26.916,30.629,0.046,-0.126,-0.764,-0.672),
  (1033,40.18,40.98,0.141,-0.067,-0.891,-0.873),
  (1041,46.836,46.213,0.15,-0.037,-0.908,-0.92),
  (1050,54.005,52.49,0.143,-0.014,-0.902,-0.928),
  (1067,69.158,66.854,0.122,0.01,-0.876,-0.906),
  (1080,83.552,80.973,0.11,0.021,-0.862,-0.89),
]

def follow(motion,curve,level,reference,sends,entry=.203,exit=.244):
    """Close to the aircraft, the airflow, intake and exhaust do not peak together.
    Use the moving listening position to delay each whole source, rather than
    pitch-shifting isolated partials. Curve rows are frame, power, shaft rate.
    """
    frame0=motion[0][0]
    start=F(frame0)
    d=F(motion[-1][0])-start
    t=clock(d)
    f=frame0+FPS*t
    def series(table,j):
        return trace(f,[(r[0],r[j])for r in table])
    env=series(curve,1)*fade(t,entry,exit)
    rate=series(curve,2)
    masses=[]
    for i,side in enumerate((-1,1)):
        distance=series(motion,1+i)
        x=series(motion,3+i)
        angle=series(motion,5+i)
        # Solve retarded source time in the listening frame. Keep the
        # differential time of arrival between the nacelles at the first key.
        src_time=t-(distance-distance[0])/343.
        assert np.all(np.diff(src_time)>0)
        idx=src_time*SR
        src=clock(src_time[-1]+.035)
        shaft=np.interp(src,src_time,rate)*(1+side*.006+drift(src,8,.010))
        body=machinery(src,shaft,1.08,side,.57)
        # Light blade wash leaks through the intake. Wide, irregular squeezing
        # pulses form in the exhaust and dominate the low frequencies aft.
        fan=wavephase(shaft*(9.03+drift(src,28,.19)))
        rasp=.11*np.sin(fan+.38*np.cos(.08421*fan))+.071*np.sin(.683*fan)
        rasp+=.16*wind(src,561,1497)+.073*wind(src,1790,4131)
        rasp*=1+drift(src,13,.28)+drift(src,57,.135)
        fire=.50*wind(src,34,113)+.32*wind(src,93,467)+.143*wind(src,302,1662)
        fire+=.073*wind(src,1160,5851)+.026*wind(src,3816,10700)
        grains=band(scatter(src,3960),270,2860)
        fire+=.069*grains/rms(grains)
        fire*=1+drift(src,9,.24)+drift(src,64,.17)
        fore=ease((angle+.46)/1.23)
        aft=ease((.48-angle)/1.28)
        direct=travel(body,idx)*.83+fore*travel(rasp,idx)+aft*travel(fire,idx)
        gain=(reference/np.maximum(distance,2.9))**.884
        # High altitude exposes more air absorption, more diffuse noise and
        # less canyon energy. Leave the low pulse audible under the tail.
        far=ease((distance-14.)/58.)
        filtered=direct+.83*far*(low(direct,693)-direct)
        beam=1+.137*aft+.085*fore
        sound=filtered*gain*beam*env*level
        emit(start,sound,x,sends)
        masses.append(gain)
        backwash=band(sound,96,1497)
        emit(start+.018+i*.006,backwash*.119*(1-.85*far),-.53*x,.078)
    a=wind(t,32,104)*.522+wind(t,71,233)*.318
    a*=1+drift(t,9,.33)+.25*np.sin(wavephase(.559*rate))
    emit(start,.221*level*a*env*(masses[0]+masses[1]),0.,sends*.53)

def moving_aircraft():
    # A second uninterrupted trajectory closes from 30 m to the landing deck.
    # The engines unload faster than the distance falls, exposing the actuators.
    change_seed(102)
    follow(LINEUP,[(456,.321,86),(462,.921,84),(481,.735,76),(499,.404,67),
                    (509,.218,59),(518,.093,56),(526,.019,51),(533,0.,48),(557,0.,48)],
           .114,14.01,.164,.368,.34)
    shell_fall()
    # Starboard bank. One continuous pair of spools rotates from exhaust
    # to inlet. The wingtip and the ridge pass in opposing directions.
    change_seed(103)
    follow(BANK,[(674,.23,80),(679,.66,87),(689,.804,93),(700,.777,91),
                 (710,1.043,97),(718,.772,92),(728,.708,84),(739,.842,91),(748,.31,97)],
            .113,13.4,.324,.24,.274)
    layer(F(689),1.16,.047,88,435,.73,-.79,.58,.191)
    shear(F(710),.115,-1,.711,478,.51)
    buff(F(709)+.009,.348,.042,-.26)
    layer(F(715),1.103,.032,374,1582,-.59,.24,.69,.219)
    # High aerial retreat. A single track overtakes the aircraft, then lets it
    # pass beneath us. The leading wing hits first, then the two loaded fans.
    change_seed(104)
    follow(CLEAR,[(955,.54,83),(960,.82,96),(975,.981,109),(984,.748,103),
                  (994,.693,101),(1000,.849,104),(1003,1.137,98),(1010,.887,95),
                  (1020,.783,88),(1040,.613,82),(1060,.518,81),(1080,.29,77)],
           .147,12.31,.158,.291,.443)
    t0=F(1003)
    shear(t0,.165,1,.945,389,.76)
    shock(t0-.007,.097,-.236)
    punch(t0+.012,.168,92,.124,-.031,.014)
    buff(t0+.053,.577,.072,.497)
    layer(t0+.031,.949,.066,81,434,-.16,.71,.189,.116)
    # The end holds the thinning wash. Widen the sparse air over the rim
    # without cutting back inside the helmet.
    layer(t0+.391,2.812,.019,121,483,-.52,.56,.27,.024)
    layer(t0+.608,2.621,.009,634,2011,.66,-.46,.38,.012)
    layer(t0+1.096,2.073,.012,67,221,.21,-.5,.403,.014)

def shell_fall():
    # Air pressure evens out at the contact point. The last small sound is
    # the play of a guide shoe beside the ears, independent of turbine level.
    change_seed(106)
    t=clock(2.857)
    start=F(467)
    f=467+24*t
    a=trace(f,[(467,0),(476,.46),(496,1.),(506,.71),(519,.38),(530,.19),(535,0.)])
    x=trace(f,[(467,.48),(485,.218),(504,.037),(518,-.12),(535,-.026)])
    a*=1+drift(t,11,.18)
    spin=wavephase(trace(f,[(467,3.214),(485,2.423),(501,1.273),(519,.27),(535,.1)]))
    p=(.53+.33*np.cos(spin))*(.39*wind(t,88,320)+.23*wind(t,241,839))
    p+=.16*mode(scatter(t,593),352,.016)
    emit(start,.057*a*p,x,.077)
    layer(F(493),1.291,.013,178,684,.26,-.36,.368,.009,CLOSE)
    hardware(F(513)+.013,.028,.285,.618,.32,CLOSE)
    layer(F(516),.563,.009,207,762,-.34,.08,.184,.009,CLOSE)

def throttle():
    """Right glove on the lever. The rail moves only on frames 98 to 104.
    Align the stop, detent and spring return to the hand, sample-accurately."""
    change_seed(107)
    a=F(98);b=F(104)
    t=clock(.598)
    start=F(96)-.032
    f=(start+t)*FPS+1
    q=ease((f-98)/6.)
    x=-.094+.494*q
    # Worn glove grain and a fabric sleeve brushing the side of the console.
    pressure=trace(f,[(95,0),(97,.68),(98,1),(99,.58),(101,.42),
                      (103,.22),(104,.54),(106,.12),(109,0)])
    leather=band(scatter(t,2030),144,4771)
    crease=mode(leather,419,.0053)*.28+mode(leather,755,.0023)*.23
    slide=.53*wind(t,311,1321)+.239*wind(t,953,4618)+.09*wind(t,2890,8781)
    crease+=.12*np.sin(wavephase((279+231*q)*(1+drift(t,68,.134))))
    cloth=(crease+slide)*pressure*fade(t,.033,.04)*(1+drift(t,47,.31))
    emit(start,.052*cloth,x-.137,0.,INT)
    # Thumb catches a safety gate at the start of the stroke.
    hardware(a-.018,.052,-.18,1.704,.29,INT)
    hardware(a+.003,.077,-.108,.96,.37,INT)
    # Friction on the quadrant follows hand speed. The metal track has a
    # distinct short midrange resonance with briefer, uneven runner contacts.
    t=clock(b-a)
    q=ease(t/(b-a))
    speed=4.*t/(b-a)*(1.-t/(b-a))
    x=-.091+.463*q
    burr=band(scatter(t,1747),382,5143)
    slide=.32*mode(burr,608,.0048)+.167*mode(burr,1382,.0024)
    slide+=.217*wind(t,387,3734)+.106*wind(t,2278,7627)
    slide+=.26*mode(burr,204,.014)
    rail=wavephase((57.+108*speed)*(1+drift(t,38,.042)))
    slide+=.12*np.sin(rail*1.61+.417*np.sin(rail))
    emit(a,.118*slide*speed*(1+drift(t,65,.34)),x,0.,INT)
    for delta,v in [(.029,.041),(.072,.047),(.104,.054),(.131,.041),(.162,.053),(.203,.056)]:
        t=clock(.074)
        u=np.interp(delta,[0,b-a],[-.061,.377])
        click=wind(t,502,3143)*.424+wind(t,2201,6724)*.211
        click+=.32*mode(scatter(t,731),917*U(.95,1.06),.0027)
        emit(a+delta,v*click*fade(t,.0004,.007)*np.exp(-t/.009),u,0,INT)
    # Mechanical stop, positive catch, rebound. Short and dry against the
    # much broader asymmetric low end of the two engines coming online.
    hardware(b,.198,.394,.728,.43,INT)
    punch(b+.0016,.136,157,.054,.39,.0013,INT)
    t=clock(.246)
    y=.31*wind(t,151,560)+.37*mode(scatter(t,310),146,.032)
    emit(b+.006,.088*y*fade(t,.002,.022)*np.exp(-t/.053),.14,0.,INT)
    hardware(F(105),.154,.451,1.536,.357,INT)
    hardware(F(106),.063,.302,.873,.321,INT)
    layer(F(106)-.011,.166,.017,527,2832,.32,.07,.185,.0,INT)

def windscreen(begin,end,second=False):
    """A vibration path through the windscreen, an air path in the helmet.
    Very little canyon return reaches either of the rider's ears."""
    change_seed(108+second)
    a=F(begin)-.106
    d=F(end+1)-a+.124
    t=clock(d)
    f=begin+(t-.106)*FPS
    if second:
        rates=[(793,96),(801,106),(806,88),(813,87),(820,95),(827,85),(835,77)]
        g=[(793,.26),(798,.64),(804,.749),(806,.63),(810,.84),(815,1),(823,.623),(827,.47),(831,.37),(835,0)]
        swing=[(806,.25),(813,.18),(818,-.337),(824,.06),(831,-.017)]
    else:
        rates=[(135,90),(139,95),(148,83),(156,102),(164,99)]
        g=[(135,.48),(141,.745),(148,.931),(152,.69),(156,1),(164,.88),(168,.95),(176,.536)]
        swing=[(135,-.11),(142,-.17),(148,.289),(154,.085),(161,-.142)]
    intensity=trace(f,g)*fade(t,.111,.133)
    angle=trace(f,swing)
    a1=wavephase(trace(f,rates)*(1+drift(t,18,.013)))
    panel=band(scatter(t,932),62,1858)
    mode1=.48*mode(panel,93,.027)+.277*mode(panel,203,.019)+.097*mode(panel,627,.004)
    y=mode1+.23*np.sin(a1*1.13+.24*np.sin(a1*2.07))+.17*wind(t,163,694)
    emit(a,(.069 if second else .078)*intensity*y,angle,0.,INT)
    for k in [-1,1]:
        duct=.47*wind(t,117,748)+.228*wind(t,543,1248)
        duct*=1+drift(t,18,.31)
        emit(a,.027*duct*intensity,angle*.3+k*.604,0,INT)
    if not second:
        mask(F(139)-.041,.722,.052,False)
        # Slab across the sightline. The outside air is filtered in space().
        shear(F(148),.203,1,.63,291,.61)
        buff(F(146),.365,.103,.48)
        cockpit_taps(147,1)
        layer(F(150),.439,.038,334,1307,.41,-.28,.7,.03,INT)
        mask(F(155)-.016,.304,.036,True)
    else:
        mask(F(810)-.068,.548,.055,True)
        # A bank through loose grit. One small contact with the windscreen
        # on the turn, then the latch settles as the sight steadies.
        cockpit_taps(814,-1)
        hardware(F(824),.041,.177,1.24,.32,INT)
        layer(F(823),.313,.017,551,2801,.27,-.16,.27,0.,INT)
        # A low structural groan J-cuts the wide failure of the arch.
        layer(F(826),.501,.054,35,119,.145,-.32,.47,.116,INT)

def cockpit_taps(frame,direction):
    for j,offset in enumerate((0,.027,.039,.091,.148)):
        t=clock(.118)
        strike=scatter(t,1901)
        z=.39*mode(strike,467,.0026)+.287*mode(strike,1192,.00138)
        z+=.266*wind(t,1131,3929)+.071*wind(t,2274,6966)
        emit(F(frame)+offset,z*fade(t,.00051,.02)*np.exp(-t/.013)*(.083 if j==1 else .038),
             direction*(-.468+offset*5.5),0.,INT)

# The smaller rescue craft has a thinner-walled hull and a quicker spool.
# Re-use that shell resonance for both inserts so the second pilot can be
# recognised by ear, before and after the transfer between the two craft.
def cabin07(first=True):
    change_seed(338 if first else 339)
    frame=27 if first else 578
    start=F(frame)-.078
    d=(F(47 if first else 605)-start)+.057
    t=clock(d);q=t/d
    env=fade(t,.119,.133)
    # Sound in the suspended seat. The trace of the engine through the floor
    # changes on the second visit: now it is 09 carrying the same pressure shell.
    rpm=(143-24*q+5*np.sin(q*8.6) if first else 91+22*q)
    shaft=wavephase(rpm*(1+drift(t,11,.023)))
    body=.274*wind(t,53,162)+.18*wind(t,114,412)
    body+=.183*mode(wind(t,138,588),216,.009)
    body+=.218*np.sin(shaft+.21*np.sin(shaft*1.076))
    body+=.101*np.sin(shaft*1.43+drift(t,30,.167))
    body*=1+.16*np.cos(shaft*.139)+drift(t,13,.25)
    emit(start,.084*env*body,-.044,.0,INT)
    for p in [-.68,.68]:
        valve=.39*wind(t,277,1307)+.106*wind(t,1419,3620)
        valve+=.248*mode(wind(t,235,1670),510,.003)
        emit(start,.024*env*valve,p,0,INT)
    if first:
        # Pilot turns toward the fault lamp at frame 33. The check comes
        # through a pair of very short, interrupted annunciator vibrations.
        for f,level in [(32.31,.053),(38.04,.047)]:
            y=clock(.119)
            contact=wind(y,648,2630)*np.exp(-y/.005)
            buzzer=mode(scatter(y,9107),1350,.0033)*.367
            buzz=.141*mode(scatter(y,6667),2113,.0019)
            vib=wavephase((722+42*np.exp(-y/.018))*(1+drift(y,92,.012)))
            horn=(.44*np.sin(vib)+.279*np.sin(1.974*vib+.34))
            z=.43*contact+(horn+buzzer+buzz)*fade(y,.009,.073)
            emit(F(f),level*z,.334,.0,INT)
        hardware(F(34)+.027,.028,-.21,1.392,.27,INT)
        layer(F(28),.348,.017,567,3214,-.43,.093,.66,.0,INT)
        layer(F(40),.24,.016,133,821,.31,.077,.24,.0,INT)
        # The breath stops just as the panel leaves the engine.
        air07(31.4,43.12,.106,True)
        hardware(F(43)+.015,.033,.164,.916,.32,INT)
    else:
        # The clamp load arrives through the cradle. The pressure suit
        # settles against the pilot's shoulder as the eyelids lower.
        hardware(F(579)+.009,.041,-.21,.711,.47,INT)
        layer(F(580),.347,.023,66,232,-.21,.118,.24,.0,INT)
        layer(F(583),.327,.013,586,2402,-.13,.355,.46,.0,INT)
        air07(584.71,603.5,.121,False)
        layer(F(596),.323,.017,143,612,.11,-.16,.66,.0,INT)
        hardware(F(601),.021,.248,1.307,.4,INT)

def air07(first,last,v,inhale):
    """Unvoiced regulator air, keyed by the two separate performance beats."""
    at=F(first);d=F(last)-at;t=clock(d);q=t/d
    knots=([(0,0),(.114,.52),(.24,.949),(.303,.815),(.424,1),
            (.632,.88),(.72,.631),(.82,.414),(.938,.064),(1,0)] if inhale else
           [(0,0),(.052,.466),(.113,.89),(.232,1),(.358,.782),(.442,.507),
            (.548,.492),(.694,.297),(.82,.156),(.912,.123),(1,0)])
    pressure=trace(q,knots)*fade(t,.012,.017)
    pressure*=1+drift(t,24,.161)+drift(t,9,.091)
    x=wind(t,159,6332)
    # Broad unpitched cavity bands from the valve through the short mask.
    lowband=.401*mode(x,482 if inhale else 332,.0024)
    lowband+=.351*mode(x,907 if inhale else 647,.0012)
    lowband+=.243*wind(t,142,432)
    lip=.34*mode(x,1618 if inhale else 1108,.0016)+.228*mode(x,2391,.00081)
    lip+=.157*wind(t,2155,5171)+.106*mode(x,3561,.00044)
    brightness=.49+.55*ease(q) if inhale else .967-.638*ease(q)
    air=lowband+lip*brightness
    air+=.119*np.interp(t-.0027,t,air,left=0)
    air+=.079*np.interp(t-.0041,t,air,left=0)
    emit(at,v*pressure*band(air,148,6091),-.061+.081*ease(q),0,INT)
    y=clock(.065)
    motion=(.34*wind(y,249,1961)+.23*mode(scatter(y,2374),638,.0025))
    motion*=np.exp(-y/.019)*fade(y,.001,.023)
    emit(at+.013,.486*v*motion,.048,0,INT)
    emit(at+.91*d,.237*v*motion,-.092,0,INT)

def flame(at,d,v,pan,hot=True):
    """Burn of an unsteady jet in crossflow, with discrete flame-outs.
    Keep the pressure pulses apart from the bright crackle of debris.
    """
    t=clock(d);q=t/d
    flow=fade(t,.018 if hot else .136,.23*d)
    pressure=.362*wind(t,37,131)+.381*wind(t,124,507)
    pressure+=.207*wind(t,392,1128)+.134*wind(t,1510,4438)
    pockets=.112+np.maximum(0,.691+drift(t,18.3,.763)+drift(t,37,.386))
    tongue=band(scatter(t,1266),381,6122)
    tongue*=.198/rms(tongue)
    z=np.tanh((pressure+.617*tongue)*(1.166 if hot else .9))
    z*=pockets*(1.-.204*q)
    emit(at,v*flow*z,pan,.229)
    for offset,scale in [(0,.73),(.064,.5),(.169,.281),(.308,.353)]:
        if offset>.84*d:break
        length=min(.25,d-offset)
        x=clock(length)
        y=.56*wind(x,49,163)+.39*wind(x,274,1867)
        y+=.137*wind(x,1157,5872)
        y*=np.exp(-x/U(.045,.126))*fade(x,.0018,.012)
        loc=pan if np.ndim(pan)==0 else pan[int(offset*SR)]
        emit(at+offset,scale*v*y,loc,.329)

def crippled(at,d,v,p0,p1,spin0,spin1,peak=.48):
    """Repeatable damaged bearing and asymmetric fan flutter.
    This identifies the same wreck in three different camera positions.
    """
    t=clock(d);q=t/d
    x=p0+(p1-p0)*ease(q)
    sig=trace(q,[(0,0),(.46*peak,.481),(peak,1.),(.67+.33*peak,.517),(1,0)])
    hz=spin0+(spin1-spin0)*ease((q-.09)/.814)
    a=wavephase(hz*(1+drift(t,19,.042)+drift(t,6,.071)))
    flap=(.5+.5*np.cos(a*.36+.84*np.sin(a*.125)))**7
    drag=(.514+.453*np.sin(a+.23*np.sin(1.515*a)))**5
    combustion=.361*wind(t,55,227)+.19*wind(t,316,1061)
    combustion+=.31*np.sin(a+.49*np.sin(a*.603))+.135*np.sin(3.243*a)
    combustion*=.172+.69*flap+.631*drag+drift(t,26,.252)
    tooth=band(scatter(t,1937),455,6383);tooth*=1/(rms(tooth)+1.e-8)
    whack=.262*mode(tooth,483,.016)+.162*mode(tooth,831,.0068)
    whack+=.115*mode(tooth,1917,.003)+.094*tooth
    whack*=.213+1.126*flap+drift(t,13,.29)
    shade=.48+.28*np.sin(a*.036)+.142*np.sin(a*.077+.351)
    z=.797*combustion+shade*whack
    emit(at,v*sig*z,x,.347)
    # Shorter isolated combustion coughs break up the rotation.
    for fraction,scale in [(.121,.389),(.342,.701),(.419,.376),(.621,.683),(.859,.295)]:
        y=clock(min(.168,.13*d));onset=at+fraction*d
        core=.45*wind(y,63,229)+.294*wind(y,354,1753)
        core+=.24*mode(scatter(y,2291),316,.0081)
        core*=np.exp(-y/U(.026,.064))*fade(y,.003,.023)
        emit(onset,v*scale*core,p0+fraction*(p1-p0),.243)

def failure():
    change_seed(344)
    # Rear starboard view. A casing door shears loose on 54, the combustion
    # front hits on 55, and the outer wing starts to tear away on 56.
    start=F(44);t=clock(F(79)-start);f=44+24*t
    level=trace(f,[(44,0),(47,.42),(52,.868),(55,1.),(59,.657),(63,.692),
                   (67,.379),(72,.346),(76,.26),(79,0)])
    rpm=trace(f,[(44,108),(50,134),(53,146),(55,141),(56,104),
               (59,87),(63,63),(72,48),(79,37)])
    p=trace(f,[(44,.238),(54,.383),(61,.217),(71,.075),(79,-.266)])
    normal=machinery(t,rpm,.96,+1,1.11)
    emit(start,.146*level*normal,p,.236)
    mate=machinery(t,121-27*ease((f-56)/18),.98,-1,.713)
    emit(start,.077*level*mate,p-.487,.273)
    layer(F(46),.479,.041,91,489,-.486,.417,.671,.343)
    flex(F(48),.362,.057,.293)
    hardware(F(54),.151,.413,1.49,.609,EXT)
    hardware(F(54)+.0191,.102,.332,.911,.656,EXT)
    punch(F(55),.321,105,.184,.293,.0021)
    shock(F(55)+.001,.206,.373)
    flame(F(55)+.011,1.032,.149,.367,True)
    layer(F(55)-.012,.394,.091,73,366,.573,.183,.113,.44)
    # Tear progressing across a stressed spar. Drive a short sequence
    # of longer and lower discrete resonances as the root lets go.
    t=clock(.326);gate=fade(t,.008,.167)
    tear=band(scatter(t,2531),176,5894)
    snap=.281*mode(tear,191,.012)+.38*mode(tear,411,.011)
    snap+=.232*mode(tear,1172,.006)+.11*mode(tear,2316,.004)
    snap+=.179*wind(t,1153,4438)
    snap*=.62+drift(t,44,.571)+drift(t,11,.24)
    emit(F(56),.146*gate*snap,.392+.496*ease(t/.236),.34)
    for ms,mag,ratio,p0 in [(0,.163,.603,.335),(19,.116,1.23,.467),
                 (38,.107,.815,.55),(74,.091,.733,.672),(116,.067,1.336,.812)]:
        hardware(F(56)+ms*.001,mag,p0,ratio,.693,EXT)
    shear(F(59.35),.129,1,.48,413,.77,.137)
    layer(F(58),.433,.058,149,1571,.31,.956,.377,.34)
    buff(F(59),.468,.097,.468)
    crippled(F(55.55),.981,.199,.449,-.12,109,37,.507)
    layer(F(65),.593,.042,384,2024,.511,-.311,.408,.18)
    flex(F(71),.334,.056,-.233)

def eject():
    change_seed(345)
    # Shift from 09's lever detent to the damaged engine and the release rail.
    # A short terminal howl is replaced by the much faster catapult shock.
    boost(F(108.3),.105,.571,.101,1.073)
    crippled(F(106),.778,.132,.477,.298,79,53,.354)
    flex(F(107.65),.347,.063,-.377)
    t=clock(.219)
    valve=.47*wind(t,301,1307)+.27*wind(t,1230,4701)
    emit(F(109)-.006,.074*valve*fade(t,.032,.064),-.118,.137)
    for f,mag,p,k in [(110.38,.071,-.242,1.191),(111.32,.101,.262,.871),
                        (112.47,.083,-.362,1.43),(113.231,.055,.05,1.11)]:
        hardware(F(f),mag,p,k,.526,EXT)
    # Initiator, structural impulse, explosive bolts and the launch gas jet.
    cue=F(114)
    shock(cue,.211,-.086)
    punch(cue+.0009,.356,134,.112,-.069,.00145)
    hardware(cue+.002,.189,-.226,.821,.688,EXT)
    hardware(cue+.009,.17,.247,1.13,.688,EXT)
    t=clock(.392)
    blast=.371*wind(t,84,340)+.369*wind(t,350,1750)
    blast+=.271*wind(t,1410,7410)+.097*wind(t,4381,11114)
    blast+=.116*mode(scatter(t,6700),649,.004)
    blast*=np.exp(-t/.095)*fade(t,.0013,.047)
    emit(cue+.004,.211*blast,-.164+.34*ease(t/.296),.274)
    layer(cue+.018,.336,.095,64,274,-.277,.16,.152,.317)
    layer(cue+.031,.296,.066,714,5402,.196,-.207,.206,.198)
    # Rail travel and the lighter rebound after the pod clears the stops.
    t=clock(.234)
    wheel=wavephase((138+469*ease(t/.168))*(1+drift(t,112,.039)))
    motion=.32*np.sin(wheel)+.29*wind(t,163,986)
    motion+=.226*mode(scatter(t,3881),981,.0031)+.122*wind(t,1411,6312)
    motion*=fade(t,.018,.097)*(1+drift(t,35,.31))
    emit(cue+.011,.104*motion,-.128+.427*ease(t/.203),.171)
    hardware(F(117.11),.119,.169,1.378,.558,EXT)
    hardware(F(117.68),.058,-.337,.782,.499,EXT)
    shear(F(119),.118,1,.445,372,.749,.015)
    buff(F(118),.477,.056,-.09)
    # Rising capsule and falling wreck are now different sources.
    pod(F(116),.955,.102,-.172,.151)
    layer(F(121),.795,.068,157,813,-.468,.174,.464,.224)
    layer(F(124),.613,.033,476,1917,.316,-.255,.492,.126)
    t=clock(.799)
    bearing=.382*mode(scatter(t,837),257,.014)+.166*mode(scatter(t,1198),929,.009)
    bearing*=.382+.322*np.cos(wavephase(3.64+drift(t,22,.78)))
    emit(F(120),.068*bearing*fade(t,.207,.242),.138,.134)
    flame(F(117),.74,.064,.321,False)
    crippled(F(118),.892,.102,.198,.529,74,43,.242)

def crossing():
    change_seed(346)
    # Filter this first drift through the rescue windscreen. The locater
    # reaches the rescue headset just after the pilot brings the cue on-axis.
    crippled(F(137),1.098,.129,-.22,.847,73,41,.434)
    layer(F(138),.95,.061,81,314,-.462,.844,.454,.179)
    hardware(F(148.45),.044,.431,1.32,.46,EXT)
    for f,v in [(143,.050),(147,.038)]:
        t=clock(.113)
        y=wavephase((1107+32*np.exp(-t/.011))*(1+drift(t,71,.002)))
        sig=(.663*np.sin(y)+.247*np.sin(y*.501)+.109*wind(t,991,1943))
        emit(F(f),v*sig*np.exp(-t/.046)*fade(t,.007,.018),.043,.0,INT)
    # The trailing machine closes on the unpowered ship. Catch the sounds
    # of the loose wing root on the right, below the receiving aircraft.
    crippled(F(158),1.452,.144,.745,.058,82,39,.484)
    flame(F(164),.883,.058,.513,False)
    shear(F(173.71),.092,-1,.764,303,.67,.175)
    layer(F(177),.533,.047,314,1625,.599,-.14,.585,.172)
    # Screen-left to screen-right crossing immediately before the jaw misses.
    # The warped rotor slows as it passes. Keep the existing f304 latch clear.
    crippled(F(283),1.491,.176,-.873,.872,94,34,.449)
    shear(F(299.47),.133,1,.893,291,.677)
    t=clock(1.361)
    f=285+t*24
    a=trace(f,[(285,0),(291,.371),(295,.64),(299,.989),(302,.516),
              (304,.29),(309,.174),(315,.061),(318,0)])
    p=trace(f,[(285,-.79),(293,-.58),(298,-.207),(302,.434),(309,.787),(318,.881)])
    noise=wind(t,56,261)*.44+wind(t,274,983)*.21
    noise+=.245*mode(scatter(t,677),142,.012)+.24*mode(scatter(t,1093),493,.008)
    env=.7+drift(t,21,.291)+.233*np.sin(wavephase(5.837+drift(t,17,.44)))
    emit(F(285),.132*a*noise*env,p,.291)
    hardware(F(292.1),.071,-.514,.665,.637,EXT)
    hardware(F(297.7),.064,-.225,1.323,.567,EXT)
    hardware(F(303.19),.05,.582,.855,.521,EXT)
    buff(F(299),.313,.055,.307)
    flame(F(303.4),.503,.056,.691,False)
    layer(F(307),.444,.029,106,517,.562,.861,.32,.141)

def opening():
    change_seed(332)
    # 07 crosses first, just above the rock; 09 follows eight frames later.
    # Different rotor mass and distance make the first pass leaner and faster.
    fly(F(10),.188,1,6.91,103,132,lean=.113,tail=.586)
    punch(F(10)+.012,.078,126,.108,-.13,.006)
    layer(F(4),.474,.045,415,2476,-.728,.671,.58,.316)
    fly(F(19.21),.255,1,9.1,121,91,tail=.78)
    punch(F(19.44),.153,103,.127,.136)
    layer(F(17),.438,.061,71,304,-.35,.52,.439,.282)
    layer(F(20),.381,.033,610,2931,.15,.84,.594,.31)
    cabin07()
    failure()
    # A valve flickers as the camera closes on the eye. One breath is held
    # through the lever throw and released into the first windscreen shot.
    change_seed(112)
    cockpit(F(77)-.13,1.531,.061)
    mask(F(77)+.036,.669,.086,True)
    layer(F(87),.417,.011,122,383,.27,-.227,.65,.0,INT)
    hardware(F(91)+.011,.033,.169,1.537,.39,INT)
    throttle()
    change_seed(113)
    engines(3.762,[(3.762,.14,50,-.21,.31),(4.126,.356,62,.084,.72),
              (4.36,.624,86,.18,1.09),(4.68,.485,101,.04,.75),
              (5.23,.41,85,.17,.42),(5.72,.588,94,-.492,.66),
              (5.99,.64,87,.16,.46),(6.55,.603,81,.54,.5),(6.88,.63,84,.27,.3)],.112)
    eject()
    windscreen(138,174)
    # Pursuit, followed by a sudden change of distance above the gorge.
    change_seed(114)
    t=clock(1.645)
    load=wavephase((84.93+8.1*ease(t/.6))*(1+drift(t,27,.017)))
    y=wind(t,98,528)*.29+wind(t,511,2423)*.18+wind(t,1821,7437)*.071
    pulse=.43+.52*np.sin(load+.437*np.cos(load*1.707))
    y*=1+.24*np.cos(load*2.312)+.47*pulse**4+drift(t,28,.24)
    y+=.218*np.sin(load+.141*np.sin(load*1.193))+.101*np.sin(4.49*load)
    y+=.171*mode(scatter(t,718),571,.006)
    emit(F(158),.104*y*fade(t,.19,.394),-.25+.401*ease(t/.82),.148)
    layer(F(158),1.22,.047,131,346,.54,-.44,.282)
    buff(F(164),.438,.054,-.28)
    flex(F(179),.382,.045,.36)
    layer(F(187),.709,.049,87,285,-.59,.33,.328)
    # A distant slab and the high, open air above it. The acoustic width
    # expands while the aircraft itself collapses toward the middle.
    for k in [-1,1]:
        layer(F(189),1.032,.019,179,1158,k*.84,k*.46,.424,.072,CLOSE)
    layer(F(198),.745,.042,42,176,.23,-.46,.512,.311)
    layer(F(209)-.021,.293,.037,211,2139,.41,-.58,.472,.237)

def arch_run():
    change_seed(115)
    # In pursuit the engines do not cross the lens. The nozzle turbulence
    # rolls into the glass as the arch fills the pilot's field of view.
    for k in (-1,1):
        t=clock(1.18)
        pressure=.46*wind(t,102,489)+.189*wind(t,435,1612)+.057*wind(t,1747,6631)
        pressure+=.173*mode(scatter(t,3114),167,.023)
        pressure*=1+drift(t,29,.214)
        emit(F(785),.081*pressure*fade(t,.261,.411),.45*k,.269)
    buff(F(794),.586,.074,-.281)
    layer(F(799),.51,.042,163,827,-.41,.51,.47,.164)
    windscreen(797,831,True)

def missed():
    change_seed(2)
    engines(6.46,[(6.46,.22,53,.27,.37),(6.94,.79,82,.36,.55),
             (7.42,.49,91,-.12,.36),(7.827,.37,81,-.13,.42),
             (8.177,.79,96,-.27,.58),(8.724,.59,83,.28,.45),
             (9.11,.76,79,.34,.71),(9.49,.25,67,.42,.18),
             (10.17,.55,85,.17,.61),(10.56,.49,72,-.41,.53),
             (11.38,.58,67,-.35,.49),(11.826,.38,62,-.02,.22),
             (12.526,.26,73,.06,.3),(13.24,.68,94,.30,.64),
             (13.81,.74,81,.57,.29),(14.29,.61,69,.25,.23),(14.78,.13,59,.1,.22)],.112)
    # A close engine-side slab. The second slab is heard from high above.
    shear(7.198,.142,1,.902,253,.55)
    chip(7.312,.084,1.57,.68)
    buff(7.31,.551,.079,-.41)
    layer(7.49,.601,.061,358,1712,-.77,.44,.431)
    shower(8.024,.78,.036,15,-.18,.87,.65)
    shear(8.594,.105,-1,.708,921,1.14)
    chip(8.645,.104,.64,-.75)
    flex(8.672,.6,.048,.52)
    layer(8.704,.889,.078,66,365,-.92,.92,.43)
    pod(9.136,.988,.096,-.66,.68)
    beacon(9.405,.106,-.116)
    shear(10.068,.112,1,.957,334,.43)
    layer(10.371,1.019,.029,147,1032,-.65,.67)
    pod(10.834,1.274,.059,.46,.04)
    # Extension interrupted at the first latch, with a much lighter transient.
    jetvalve(11.491,.395,.118,-.31)
    hardware(11.895,.119,-.28,1.09,.48)
    flex(12.045,.553,.038,.19)
    jetvalve(12.385,.232,.079,.3)
    hardware(12.625,.157,.32,1.3,.63)
    layer(12.651,.233,.041,1300,4399,.12,.54,.09,.14,CLOSE)
    shear(13.052,.222,-1,.86,882,1.015)
    buff(13.094,.504,.062,-.48)
    # Stone hits the nacelle first, then the scrape splinters into hot spall.
    chip(13.548,.169,.77,.56)
    hardware(13.576,.147,.53,.76,.75)
    punch(13.583,.247,118,.122,.57)
    scrape(13.75,.136,.63,.346)
    hardware(13.857,.074,.47,1.51,.83)
    flex(13.996,.758,.046,.26)
    shower(14.032,.37,.034,9,.24)
    cockpit(14.358,.924,.069)
    mask(14.492,.451,.111,True)
    hardware(14.895,.037,-.37,1.33,.38,INT)
def rescue():
    change_seed(3)
    engines(14.905,[(14.905,.32,67,.21,.39),(15.41,.92,87,.19,1.),
             (15.76,.79,93,-.32,.62),(16.31,.69,105,.13,.58),
             (16.82,.38,87,.17,.24),(17.339,.18,63,-.48,.23),
             (17.995,.45,73,-.56,.37),(18.71,.69,91,.19,.58),
             (19.36,.212,76,.35,.42),(20.01,.169,72,.1,.24),
             (20.66,.137,65,.07,.29),(21.35,.091,60,.0,.2),
             (21.95,.04,47,0,.12)],.119)
    boost(15.25,.209,1.075,.144,1.057)
    layer(15.62,.897,.055,60,403,-.56,.45,.63)
    buff(16.03,.54,.054,-.4)
    fly(16.875,.231,1,8.47,156,96,lean=.033,tail=.8)
    pod(17.089,.905,.095,-.33,.71)
    beacon(17.359,.114,.31)
    # Let the thrust fade back in from behind the capsule to show the pass.
    shear(18.433,.129,-1,1.368,381,.5)
    flex(19.013,.746,.032,.16)
    jetvalve(19.563,.591,.081,.44,True)
    hardware(20.129,.126,.414,.918,.63)
    jetvalve(19.948,.531,.094,-.31)
    hardware(20.494,.14,-.3,1.137,.71)
    pod(20.193,1.104,.063,.37,-.26)
    buff(20.728,.676,.05,.46)
    # Matching the fall. Gravity and the last air movement before impact.
    layer(20.94,1.568,.036,32,78,.16,-.12,.38,.02,CLOSE)
    mask(21.473,.379,.024,True)
    jetvalve(22.19,.159,.032,-.12)
    # Heavy mass lands; exact two-step positive lock.
    punch(22.375,.409,105,.184,.12,.0025,CLOSE)
    hardware(22.375,.24,.12,.636,.68)
    buff(22.402,.163,.098,-.06)
    landing(22.56,.309,-.44,1.16)
    landing(22.88,.336,.45,.852)
    beacon(22.966,.175,.03,True)
def pullout():
    change_seed(4)
    # Pivot leads the nozzle close-up, with the release air after the mechanical lock.
    jetvalve(23.069,.286,.078,.41,True)
    engines(22.957,[(22.957,.09,58,.04,.11),(23.26,.72,74,.22,.64),
              (23.661,.9,96,-.25,.61),(24.14,.76,106,-.11,.79),
              (24.614,.64,112,.1,.63),(25.062,.42,117,.06,.39),
              (25.64,.89,109,.49,.88),(26.19,.81,96,.24,.51),
              (26.767,.58,88,-.17,.43),(27.434,.91,111,-.55,.92),
              (27.951,.49,99,-.22,.71),(28.749,.2,76,.34,.17)],.109)
    boost(23.201,.179,1.17,.072,.891)
    hardware(23.361,.094,-.42,1.04,.59)
    layer(23.849,1.191,.051,191,934,.58,-.29,.46)
    # A breath as the pilot feels the restraint take the load. The engine
    # progressively returns below the shell, rushing toward the valley floor.
    cabin07(False)
    change_seed(4_317)
    buff(24.524,.832,.084,-.25)
    layer(24.584,.769,.075,446,1829,.76,-.48,.65)
    flex(25.069,1.09,.066,.19)
    shear(25.941,.129,-1,1.248,206,.44)
    # Compressing ground effect against the floor. Grit, undercarriage, afterwash.
    punch(26.446,.173,83,.161,.16,.019)
    layer(26.104,.846,.134,58,239,-.69,.82,.53)
    layer(26.262,.612,.081,369,2079,-.78,.77,.38)
    buff(26.286,.826,.114,.61)
    shower(26.384,.726,.071,22,-.02,.97)
    grit(26.477,.549,.041,-.64,.86)
    flex(26.67,.678,.037,-.45)
    layer(27.013,.724,.058,85,511,.49,-.76,.44)
    grit(27.335,.214,.018,-.52,.72)
    # The pass over the wash peaks on the cut to the rear of the aircraft.
    fly(F(679)-.027,.213,1,9.09,163,94,lean=.22,tail=.539)
    punch(F(679)-.012,.097,85,.158,-.06,.009)
def canyons():
    change_seed(5)
    engines(28.26,[(28.26,.083,66,.11,.36),(28.76,.061,88,.17,.49),
            (29.38,.031,94,-.29,.59),(29.81,.056,72,.42,.74),
            (30.413,.117,87,-.24,.54),(30.927,.577,94,-.45,.72),
            (31.345,.61,89,-.34,.49),(31.817,.21,66,.28,.22),
            (32.158,.23,63,.49,.29),(32.594,.68,87,-.19,.76),
            (33.36,.58,99,-.29,.41),(33.921,.59,73,.39,.39),
            (34.41,.57,82,-.18,.53),(34.773,.19,68,.16,.19),
            (35.734,.28,64,-.39,.28),(36.461,.55,75,-.11,.42),
            (37.17,.48,81,-.04,.45),(37.82,.21,74,.12,.24)],.109)
    # Rock and boundary air trace the wall below the camera orbit.
    layer(28.753,1.067,.024,204,855,.76,-.87,.62)
    shear(29.687,.078,1,1.16,358,.55)
    buff(29.577,.448,.043,-.35)
    shower(29.663,.389,.031,9,-.55)
    flex(29.934,.564,.043,.22)
    layer(30.486,.811,.085,76,359,-.76,.94,.71)
    grit(30.918,.437,.037,.6,-.73)
    shear(31.,.149,1,.69,1154,1.18)
    chip(31.101,.092,.81,.69)
    buff(31.12,.311,.08,.36)
    # Rise to a vantage point well above the ridge, then the knife-edge turn.
    layer(31.594,.958,.036,52,241,-.81,.45,.43)
    flex(32.346,.477,.046,.24)
    shear(32.75,.177,-1,.813,501,.8)
    grit(32.722,.261,.034,-.93,-.26)
    shower(32.814,.24,.048,5,-.48)
    fly(33.477,.029,-1,12.61,112,86,lean=.17,tail=.31)
    layer(33.595,.843,.045,146,1048,-.68,.90,.56)
    buff(33.82,.509,.069,.59)
    chip(34.007,.119,1.35,.61)
    shower(34.069,.349,.042,10,.46)
    # Stress crack arrives just before the fractured span fills the image.
    crack(34.625,.237,-.44,1.172)
    chip(34.907,.131,1.17,.61)
    avalanche(34.753,1.846,.145,-.52,.71)
    punch(35.195,.196,73,.349,.47,.025)
    cockpit(35.716,1.925,.065)
    mask(35.911,.649,.09,True)
    hardware(36.938,.037,.3,1.5,.48,INT)
    shower(36.084,1.208,.074,22,.04)
    punch(36.238,.153,76,.161,.56,.005)
    shear(36.55,.131,1,.91,235,.47)
    layer(36.629,.929,.054,36,168,.57,-.53)
    flex(36.799,.514,.039,.49)
def breakout():
    change_seed(6)
    engines(37.11,[(37.11,.21,68,.06,.13),(37.519,.74,91,.29,.84),
             (37.974,.69,104,.17,.62),(38.35,.48,84,-.26,.42),
             (38.798,.72,93,-.27,.53),(39.436,.65,103,.19,.61),
             (39.994,.123,95,-.28,.48),(40.576,.052,119,.05,.67),
             (40.946,.041,91,.15,.41),(41.335,.031,87,.33,.53),
             (41.915,.023,70,.46,.16),(42.553,.013,63,-.24,.14),
             (43.002,.011,48,.13,.08),(44.63,.005,41,.13,.05)],.115)
    boost(37.5,.185,.87,.24,.961)
    fly(38.35,.175,-1,11.2,136,86,lean=.25,tail=.72)
    grit(38.392,.427,.041,.77,-.41)
    shear(39.081,.179,1,.806,483,.62)
    chip(39.185,.141,1.38,.67)
    grit(39.233,.331,.023,-.73,.40)
    layer(39.102,.879,.071,44,238,.84,-.57)
    shower(39.403,.621,.067,13,-.21)
    # The gate fails BEHIND the aircraft. High end trails away before the sky.
    crack(39.875,.253,.3,1.04)
    avalanche(39.94,1.747,.117,.74,-.42)
    punch(40.111,.198,78,.341,-.39,.012)
    chip(40.226,.102,1.84,-.42)
    # Sudden change in airflow as the wall drops away. The final pass is
    # driven by moving_aircraft() all the way to the last frame.
    shear(40.75,.078,1,1.34,665,.8)
    layer(40.538,1.109,.027,104,879,-.68,.71)

def fine_detail():
    """Overlapping gestures carry a motor, cable or fragment across a cut."""
    change_seed(39)
    def intake(at,d,v,freq1,freq2,pan1,pan2,atk=.51):
        t=clock(d);q=t/d
        # Uneven, inharmonic blade-passing bands and inlet howl in acceleration.
        hz=freq1+(freq2-freq1)*ease(q)
        h=wavephase(hz*(1+drift(t,46,.017)+drift(t,6,.011)))
        x=np.zeros_like(t)
        for k,w in [(.287,.34),(.519,.41),(.971,.37),(1.058,.21),(1.382,.25),(2.149,.12)]:
            x+=w*np.sin(k*h+drift(t,82,.97)+U(-3,3))*(1+drift(t,17,.38))
        x+=.21*wind(t,min(freq1,freq2),max(freq1,freq2))
        x*=fade(t,d*atk,d*(1-atk))
        emit(at,v*x,pan1+(pan2-pan1)*ease(q),.334)
    def gritline(at,d,v,p):
        # Discrete detents accelerating and then stopping under load.
        for j in range(7):
            t=clock(.048)
            z=.32*wind(t,432,2103)+.28*np.sin(U(3500,5300)*t)+.25*wind(t,1356,7382)
            emit(at+d*(j/7)**.823,v*z*np.exp(-t/.009)*fade(t,.00045,.021),p,.073,CLOSE)
    def nozzle(first,second,v,p):
        intake(first-.19,second-first+.49,v*.77,266,744,-p,p,.67)
        intake(first+.059,second-first+.804,v,494,1306,p*.21,p+.14,.59)
        t=clock(.601);q=t/.601
        pulse=band(scatter(t,1471),164,884)
        pulse*=.24+drift(t,37,.23)
        x=.59*pulse/(rms(pulse)+1e-8)+.36*wind(t,481,2127)
        emit(second+.031,v*x*fade(t,.11,.47),p,.33)
    # Stable signature tone appears at high load, then drops away with Doppler.
    intake(-.158,.734,.049,1043,537,-.754,.683,.645)
    intake(.388,.653,.055,772,316,-.53,.79,.571)
    nozzle(3.854,4.496,.057,.23)
    intake(5.743,.98,.035,341,831,.19,-.23,.54)
    intake(7.213,.861,.047,421,885,-.47,.24,.586)
    intake(8.647,.942,.057,910,301,-.53,.77,.31)
    intake(10.31,1.23,.047,710,414,-.44,.24,.39)
    nozzle(15.019,15.25,.068,.35)
    intake(16.297,1.064,.071,1168,347,-.58,.75,.52)
    intake(18.011,1.686,.042,560,253,-.39,.61,.42)
    nozzle(23.073,23.261,.074,-.35)
    intake(24.014,1.75,.046,390,901,.25,-.36,.51)
    intake(25.424,1.291,.054,827,245,-.67,.53,.45)
    intake(27.694,.94,.071,1181,285,-.73,.69,.55)
    intake(29.174,1.289,.041,476,905,.24,-.42,.439)
    intake(30.341,1.042,.039,405,846,-.58,.83,.51)
    intake(32.279,1.064,.046,924,334,.71,-.70,.46)
    nozzle(37.229,37.5,.071,.36)
    intake(37.838,1.133,.058,1067,432,.67,-.71,.39)
    intake(39.464,1.621,.057,379,876,-.31,.48,.62)
    intake(41.033,1.537,.059,1041,315,-.56,.68,.47)
    for a,d,v,p in [(11.552,.29,.073,-.47),(12.412,.23,.049,.42),
                    (19.576,.42,.055,.31),(20.02,.45,.056,-.42),
                    (22.425,.141,.12,-.47),(22.73,.15,.128,.46),(23.075,.26,.105,.27)]:
        gritline(a,d,v,p)
    # Interior belt and valve releases; minute grains of rock crossing near field.
    for a,v,p in [(3.615,.039,-.29),(14.86,.051,.31),(35.928,.042,.26),(6.423,.028,.131)]:
        hardware(a,v,p,1.5,.38,INT)
        layer(a-.044,.191,v*.39,620,2901,p,-p,.26,0,INT)
    for t,v,p in [(F(57.2),.036,.6),(F(59.33),.041,.718),(8.043,.031,.42),(13.68,.037,.5),
                  (26.715,.034,-.72),(31.25,.031,.56),(34.83,.037,-.47),(39.681,.051,.53)]:
        chip(t,v,U(.24,.47),p)
        grit(t+.022,.208,v*.44,p,p*.71)
    # Deep bending stresses before the second arch lets go.
    flex(34.131,.81,.073,.25)
    flex(35.01,.76,.046,-.61)
    layer(39.283,1.162,.057,62,181,-.53,.63,.62)
    # A measure of open sky after the pressure has gone.
    layer(41.092,2.948,.012,471,1371,.62,-.41,.43,0,CLOSE)

def detail_P():
    """Tiny high-frequency contacts sit on the frame, outside the canyon send."""
    change_seed(116)
    # Steel tongue coming clear of a spring-loaded stop. A very short high
    # partial separates the f105 detent from the mass striking the f104 stop.
    for frame,mass,az in [(98,.067,-.17),(104,.061,.34),(105,.119,.46),(106,.044,.28)]:
        t=clock(.119)
        jolt=.58*wind(t,1648,6720)*np.exp(-t/.0038)
        jolt+=.39*wind(t,803,2178)*np.exp(-t/.0083)
        for freq,mag in [(1214,.42),(1783,.27),(2753,.22),(4843,.16)]:
            ring=U(.991,1.021)*freq
            jolt+=mag*np.sin(twopi*ring*t)*np.exp(-t/(.018*1214/freq))
        emit(F(frame)+.0018,mass*jolt*fade(t,.00025,.007),az,.0,INT)
    # The wreck slews across the framed field of view. Vibration follows
    # the passing pressure front through the pilot's seat and the glass.
    t=clock(.483)
    y=mode(scatter(t,1578),298,.012)*.41
    y+=.307*wind(t,113,461)+.159*wind(t,387,1016)
    e=fade(t,.145,.268)*(1+drift(t,34,.23))
    emit(F(148)-.179,.077*y*e,-.669+1.339*ease(t/.386),.0,INT)
    layer(F(148)-.137,.266,.024,621,2191,-.58,.623,.533,0,INT)
    layer(F(154),.205,.017,482,1327,.249,-.373,.424,0,INT)
    # A moment of compression as power hands over to the nacelle camera.
    punch(F(175)+.009,.104,113,.083,-.295,.018)
    layer(F(175)-.047,.353,.038,446,1836,.33,-.53,.242,.19)
    # In the sight of the second bridge the harness pulls tight. Air leaks
    # through the pilot valve while the sight rolls toward the centre.
    t=clock(.717)
    r=band(scatter(t,610),148,1557)
    y=.264*mode(r,241,.016)+.36*mode(r,588,.0041)+.286*wind(t,338,1133)
    y*=fade(t,.331,.295)*(1+drift(t,32,.537))
    emit(F(810)-.022,.043*y,.475-.634*ease(t/.527),.0,INT)
    layer(F(820)-.039,.353,.022,794,3795,-.19,.09,.22,0,INT)
    # On the outside of the turn we travel across the propulsive wake.
    # At the end we pass behind the tip, under open sky. One turbulent wake
    # for each of the flying surfaces, with sightline-dependent arrival.
    vortex(F(710),.108,-1,11.2,46.3,.831,.289)
    vortex(F(1003),.184,1,7.7,82.1,1.066,.179)
    layer(F(1003)-.044,.194,.064,338,3584,-.51,.72,.22,.091)
    layer(F(1003)+.054,.479,.041,1105,5241,.122,.719,.287,.042)
    layer(F(1003)+.176,.531,.055,72,313,.69,-.169,.34,.037)

def vortex(cue,v,direction,miss,speed,d,rev):
    """Leading edge, octave-wide pressure resonance and shedding wake."""
    pre=.488*d
    t=clock(d)
    u,side,gain=path(t,pre,speed,miss)
    ind=(u-u[0])*SR
    z=clock(u[-1]-u[0]+.032)
    cavity=band(scatter(z,1952),147,2636)
    rush=.361*wind(z,71,296)+.229*wind(z,279,719)+.179*wind(z,807,3638)
    rush+=.257*mode(cavity,438,.0033)+.175*mode(cavity,808,.0027)
    # Fast pressure flutter, with no sustained pitched component.
    splash=.592*wind(z,117,1169)+.111*wind(z,1607,7132)
    splash*=1+.41*drift(z,16)+.22*drift(z,89)
    wake=travel(rush,ind)+travel(splash,ind)*ease((side+.17)/.86)
    wake*=gain**1.62*fade(t,.184*d,.322*d)
    emit(cue-pre,v*wake,.847*direction*side,rev)
    # A quieter second vortex on the other side of the camera.
    emit(cue-pre+.026,.382*v*low(wake,1072),-.576*direction*side,rev*.68)

def space():
    """Three distances of canyon reflections. Collapse from wide atmosphere
    into the narrow, air-starved cockpit over a few frames on each close-up.
    """
    change_seed(7)
    t=clock(45)
    wetness=trace(t,[(0,.61),(1.22,.93),(4.8,.94),(8.6,1.13),(12.5,.91),(15,.82),
                     (18.5,1.),(22.1,.61),(24.61,.81),(26.72,1.19),(29.46,.87),
                     (32.2,.75),(34.63,1.2),(36.5,1),(39.92,1.18),(41.36,.14),(45,.04)])
    for c,d in enumerate((-1,1)):
        x=FIELD[c];z=FIELD[1-c]
        for i,(delay,amt,fc,spread) in enumerate([
              (.024,.306,3620,.86),(.056,.33,2937,.22),(.097,.291,2501,.63),
              (.179,.271,1500,.32),(.256,.194,2144,.73),(.392,.151,1262,.2),(.508,.094,956,.43)]):
            # Early specular wall slap, then progressively more occluded bounce.
            shift=round(SR*(delay+U(-.004,.006)))
            y=band(x*spread+z*(1-spread),52,fc)
            EXT[c,shift:]+=amt*wetness[shift:]*y[:-shift]
        # Stereo diffuse decay is shorter at high frequencies.
        tr=clock(2.38)
        for lo,hi,tail,amt in [(54,323,.61,.51),(241,1430,.37,.41),(1045,4423,.184,.22)]:
            ir=rng.normal(size=len(tr))*np.exp(-tr/tail)*ease((tr-.071)/.101)
            ir*=amt*1.15/np.linalg.norm(ir)
            EXT[c]+=wetness*fftconvolve(band(x*.46+z*.54,lo,hi),ir)[:N]
    def gate(start,end,lead=.081,fadein=.124,lift=.119,tail=.044):
        return ease((t-start+lead)/fadein)*ease((end+tail-t)/lift)
    inside=gate(F(77),4.451)+gate(14.5,15.25)+gate(35.85,37.412)
    inside+=gate(F(27),F(47),.079,.144,.141,.063)
    inside+=gate(F(578),F(605),.121,.184,.177,.08)
    shield=gate(F(138),F(175),.073,.128,.143,.076)
    shield+=gate(F(797),F(832),.097,.153,.158,.067)
    shield+=gate(F(605),F(637),.085,.118,.111,.072)
    aerial=gate(F(191),F(211),.097,.177,.165,.057)
    # Use a damped sum of exterior vibration and cabin pressure during alignment.
    hold=ease((t-20.936)/.67)*ease((22.539-t)/.193)
    drysky=ease((t-40.30)/.87)
    air=EXT.mean(0)
    for c in range(2):
        core=EXT[c]
        muted=low(.63*air+.37*core,267)
        sky=low(core,765)
        core+=.32*(sky-core)*drysky
        core+=(.315*muted-core)*inside
        # Through the curved glass: low, nearly centred motor pressure, a
        # narrow shoulder around the frame resonances, then a little upper air.
        glass=.473*muted+.179*band(.53*air+.47*core,236,1028)
        glass+=.058*band(core,974,2681)
        core+=(glass-core)*shield
        # The lens pulls straight overhead for twenty frames.
        craned=.618*low(.523*core+.477*air,1038)+.171*core
        core+=(craned-core)*aerial
        core+=(.37*muted-core)*hold
        core+=CLOSE[c]+INT[c]
    # Preserve compatibility with mono playback. Tame the lowest stereo bass.
    sub=low((EXT[0]-EXT[1])*.5,84)
    EXT[0]-=.78*sub; EXT[1]+=.78*sub
    return EXT
def sidewind():
    """Independent cabin reflections, overpressure and control feel for the three eye shots."""
    change_seed(5919)
    # The exposed tank on the wreck ignites beyond the pilot. Air reaches camera a frame later.
    cue=F(296)+.0398
    punch(cue,.265,78,.259,.334,.0025)
    shock(cue+.0019,.233,.31)
    layer(cue-.002,.589,.106,58,361,.53,.224,.164,.49)
    layer(cue+.004,.357,.079,621,3089,.412,.036,.183,.47)
    flame(cue+.035,.595,.101,.322,True)
    shower(cue+.062,.613,.049,21,.365,.513,-.51)
    # Primary ignition has an expanding column of low, turbulent air.
    punch(F(55.53),.154,54,.231,.229,.0067)
    layer(F(55.21),.428,.087,97,357,.343,-.159,.153,.51)
    # The second cabin sits on articulating mounts. Vibrations arrive through the collar.
    at=F(605)-.091
    t=clock(1.507)
    pressure=trace(t,[(0,.29),(.17,.74),(.42,.54),(.8,1.),(1.22,.78),(1.6,.26)])
    pressure*=fade(t,.105,.176)
    tremor=wind(t,49,186)*.402+wind(t,766,1801)*.089
    tremor+=.302*mode(scatter(t,217),191,.029)+.193*mode(scatter(t,173),319,.019)
    emit(at,.103*tremor*pressure,.212-.386*ease(t/1.4),0.,INT)
    emit(at+.005,.018*tremor*pressure,-.203,0.,INT)
    layer(at,.887,.041,431,1390,.19,-.517,.431,0,INT)
    air07(608,629,.049,True)
    for fr,pitch,pan in [(607,97,.27),(615.2,163,.457),(617.1,131,.411),(628.8,71,-.36)]:
        punch(F(fr),.038,pitch,.066,pan,.002,INT)
        hardware(F(fr)+.004,.028,pan,1.214,.468,INT)
    layer(F(613),.227,.021,943,4380,.391,.311,.48,0.,INT)
    mask(F(164),.424,.035,True)
    mask(F(798),.428,.029,False)

def deliver():
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    y=space()
    for c in range(2):
        z=high(y[c],25,3)
        # Small amount of body saturation, no wide-band distortion on the cargo lock.
        body=band(z,50,460)
        z+=.078*np.tanh(body*4.31)-.229*body
        z=low(z,18300,2)
        y[c]=z-.089*band(z,2040,4120)
    y*=fade(clock(45),.009,.407)
    # Soft, stereo-linked look-ahead. Keep transients proportional, RMS unforced.
    y*=.84
    peak=maximum_filter1d(np.max(abs(y),axis=0),int(.048*SR)+1)
    gain=np.minimum(1.,(.596/(peak+1e-10))**.76)
    gain=uniform_filter1d(uniform_filter1d(gain,round(.016*SR)),round(.009*SR))
    y*=gain
    y=.79*np.tanh(y/.79)
    top=max(np.max(np.abs(resample_poly(z,4,1))) for z in y)
    y*=.705/top
    db=lambda a:20*np.log10(np.maximum(a,1.e-10))
    print('Global RMS %.2f dBFS, sample peak %.2f dBFS, 4x peak %.2f dBTP' % (db(rms(y)),db(np.max(abs(y))),db(.705)))
    print('Stereo correlation',np.corrcoef(y)[0,1])
    print('Per sec dB RMS',db(np.sqrt(np.mean(y.reshape(2,45,SR)**2,axis=(0,2)))).round(1))
    print('Per .25 sec dB RMS')
    print(db(np.sqrt(np.mean(y.reshape(2,45,4,SR//4)**2,axis=(0,3)))).round(1))
    dither=U(-.5,.5,y.shape)+U(-.5,.5,y.shape)
    frames=np.rint(y.T*8388607+dither.T).astype('<i4')
    packed=np.ascontiguousarray(frames).view('u1').reshape(-1,4)[:,:3].tobytes()
    path=Path(__file__).parent/'flight_fxQ.wav'
    with wave.open(str(path),'wb') as w:
        w.setparams((2,3,SR,N,'NONE','not compressed'))
        w.writeframes(packed)
    with wave.open(str(path),'rb') as w:
        print(w.getparams())
        assert (w.getnframes(),w.getsampwidth(),w.getnchannels(),w.getframerate())==(N,3,2,SR)
if __name__=='__main__':
    atmosphere()
    opening()
    missed()
    rescue()
    pullout()
    canyons()
    breakout()
    arch_run()
    moving_aircraft()
    fine_detail()
    detail_P()
    crossing()
    sidewind()
    deliver()
