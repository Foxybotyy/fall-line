"""Embossed control-surface edges, streamlined root fillets and a sealed radar fairing."""
import bpy as b
from ship import *
from math import atan,cos,sin,pi
from mathutils import Matrix
from random import Random
UMBER=Swatch('Titanium',(.137,.108,.095))
RUB=Swatch('Elastomer',(.013,.019,.021))
IVORY=Swatch('Enamel',(.781,.675,.494))
RUST=Swatch('Enamel',(.441,.057,.009))
OXIDE=Swatch('Enamel',(.85,.112,.014))
SLATE=Swatch('Titanium',(.063,.081,.096))
REDCAP=Swatch('Enamel',(.501,.009,.003))
SKY=Swatch('Titanium',(.094,.179,.236))
def bow(g,ship):
 # Blend the old needle point into a slightly blunter sealed radome.
 def fairing(v):
  u=max(0.,min(1.,(v.x-4.99)/.52))
  w,t,base,_=section(v.x)
  z0=.5*(base+t);r=.5*(t-base)
  center=-.172-.08*u+.037*u*u
  newh=.171-.135*u+.006*u*u
  neww=.284-.202*u-.024*u*u
  return V((v.x-.032*u,v.y*neww/w,center+(v.z-z0)*newh/r))
 obj=b.data.objects['Airframe | Seam-welded fuselage + belly']
 for p in obj.data.vertices:
  if p.co.x>4.99:p.co=fairing(p.co)
 obj.data.update()
 for s in [-1,1]:
  fn=side(s)
  def nose(x,v,d=0):return fairing(fn(x,v,d))
  g.skin(lambda x,t:nose(x,t,.0113),lin(5.002,5.021,4),lin(.002,.998,48),SLATE,s<0)
  g.skin(lambda x,t:nose(x,t,.0115),[5.023,5.029],lin(.002,.998,48),M,s<0)
  g.skin(lambda x,t:nose(x,t,.0114),lin(5.419,5.461,7),lin(.002,.998,64),D,s<0)
  g.skin(lambda x,t:nose(x,t,.012),lin(5.461,5.502,5),lin(.002,.998,64),M*.74,s<0)
  for v in lin(.048,.95,11):
   p,r=g.mount(nose,5.045,v,.0105,s<0)
   g.button(p,r@Z,.0046,UMBER)
  for i in [1,7]:
   v=.102+i*.08
   g.skin(lambda x,t:nose(x,t,.0112),lin(5.036,5.414,17),[v,v+.0057],UMBER,s<0)
  # Side static-pressure ports and narrow metallic reinforcing straps.
  p,r=g.mount(fn,4.665,.393,.011,s<0)
  up=r@Z
  g.lathe(p,up,[(-.006,.037),(.001,.037),(.002,.033),(.002,.021),(.003,.012),(.0021,.004),(.001,.003)],[RUB,M,STEEL,M,T,K],28)
  for v in lin(0,2*pi,6)[:-1]:
   g.button(p+up*.0018+r@V((cos(v)*.027,sin(v)*.027,0)),up,.0026,T)
  for x in (4.344,4.873):
   for k in range(6):
    pt,mat=g.mount(fn,x,.091+k*.056,.01,s<0)
    g.button(pt,mat@Z,.0055,UMBER)
  # Coarse and fine marks on the angle of attack vane.
  p,r=g.mount(fn,4.41,.492,.011,s<0)
  g.lathe(p,r@Z,[(0,.042),(.006,.042),(.007,.031),(.009,.014),(.039,.011),(.04,.005)],[T,M,SLATE,BR,T],20)
  g.prism([p+r@V((x,y,.035))for x,y in [(-.065,-.005),(-.042,.011),(.069,-.005),(.066,-.009),(-.066,-.024)]],r@Z*.003,SLATE)
  # Recessed thermal panel adjacent to the fixed landing lamp.
  g.sheet(fn,3.482,3.761,.612,.686,COAL,4,3,s<0,.0025,.014,.0,.51)
  for i in range(4):
   pt,mat=g.mount(fn,3.518+i*.067,.649,.016,s<0)
   g.box(pt,(.043,.079,.011),T,mat,.008)
   g.box(pt+mat@Z*.006,(.024,.062,.007),K,mat,.006)
  for v in (.497,.590):
   for x in lin(3.642,3.967,5):
    pt,mat=g.mount(fn,x,v,.0103,s<0)
    g.button(pt,mat@Z,.006,T)
 begin=len(g.vel)
 g.lathe((5.398,0,-.215),X,[(0,.109),(.024,.102),(.041,.096),(.057,.087),(.064,.081),(.067,.078),(.076,.075),(.087,.068),(.091,.057),(.092,.048),(.093,.036),(.098,.026),(.102,.009)],
         [T,D,D,SLATE,COAL,M,T,M,K,COAL,SKY,VOID],48)
 for i in range(begin,len(g.vel)):
  x,y,z=g.vel[i];g.vel[i]=(x,y,(z+.215)*.762-.215)
 # Small glint of the recessed forward ranging optic.
 g.tube((5.493,0,-.215),(5.501,0,-.215),.012,SKY,n=16)
 g.commit('Rescue 09 | Sealed radar housing, alpha vanes and static ports',ship)
def tail(g,ship):
 # The sharp leading edges use a shallow curved, riveted protective strip.
 for s in (-1,1):
  for qc,frac0,frac1,c in [(1,.018,.888,RUST),(2,.89,1.,T)]:
   def foil(u,v,d=0):
    x=-3.027-.867*u
    y=.231+u*1.376
    # Swept leading edge. A slight flare where the foil meets the fuselage.
    return V((x+(.091-.038*u+d)*cos(v),s*(y+.012*cos(v)),.39+(.063+d)*sin(v)))
   g.skin(foil,lin(frac0,frac1,24),lin(-pi*.52,pi*.52,17),c,s>0)
   for v in (.971,-.971):
    g.skin(lambda a,t:foil(a,t,.001),lin(frac0,frac1,15),[v,v+.047],BR)
  for u in lin(.184,.937,12):
   pt=foil(u,1.174,.0002)
   g.button(pt,V((.27,.12*s,.93)),.0054,T)
  # Tips and horizontal stabilizer fasteners.
  for h in [-1,1]:
   for y in lin(.41,1.562,13):
    g.button((-4.069,s*y,.39+h*.0627),Z*h,.006,T)
   for y in (.665,1.019,1.313):
    x=-3.031-.867*(y-.231)/1.376
    g.box(((x-4.109)*.5,y*s,.39+h*.0628),(4.109+x,.0046,.0019),RUST)
  # Stamped removable inspection door and fasteners.
  for h,r,m in [(.452,.114,COAL),(.454,.107,OXIDE*.91)]:
   g.lathe((-3.802,s*.77,h),Z,[(-.002,r),(.001,r),(.002,r*.981)],[COAL,m],36)
  for a in lin(0,TAU,9)[:-1]:
   g.button((-3.802+.093*cos(a),s*.77+.093*sin(a),.4563),Z,.005,M)
  # Root fairing and a short articulated trim tab on the moving elevator.
  for u in (-3.863,-3.725,-3.591):
   g.box((u,.439*s,.455),(.083,.036,.006),T,corner=.011)
  g.box((-4.119,s*1.61,.398),(.101,.161,.136),COAL,corner=.033)
  g.box((-4.081,s*1.687,.398),(.165,.026,.072),T,corner=.011)
  g.box((-4.08,s*1.7,.398),(.142,.012,.055),K,corner=.008)
  g.box((-4.08,s*1.708,.398),(.129,.014,.041),REDLED if s>0 else LIME,corner=.006)
  for x in (-4.151,-4.009):g.button((x,1.707*s,.395),Y*s,.006,BR)
  for j in range(3):
   g.box((-4.119+.039*j,1.718*s,.399),(.004,.004,.044),COAL)
  for j in (.521,.977,1.441):
   g.box((-4.101,s*j,.456),(.071,.051,.011),M,corner=.008)
   g.button((-4.089,s*j,.462),Z,.006,BR)
  g.commit(('Port' if s>0 else 'Starboard')+' | Leading edge and position light',ship,.0017)
  tab=b.data.objects[('Port'if s>0 else 'Starboard')+' | Elevator hinge']
  for j in [.642,.884,1.188]:
   g.box((-.243,j*s,.045),(.058,.032,.006),T,corner=.004)
   g.button((-.232,j*s,.049),Z,.005,BR)
  for j in [.514,1.049,1.555]:
   g.lathe((-.271,j*s,0),-X,[(0,.017),(.039,.015),(.044,.009),(.073,.008),(.087,.0048),(.213,.0026),(.223,.0049),(.23,.0031)],
           [RUST,M,T,BR,K,M,COAL],9)
  g.commit(('Port'if s>0 else 'Starboard')+' | Elevator contacts and static dissipators',tab)
 # Vertical stabilizer rolling leading edge, panel tip and rotation-limit stops.
 def roll(u,a,d=0):
  x=-2.732-1.014*u;z=.661+1.093*u
  return V((x+(.063+d)*cos(a),(.082+d)*sin(a),z+(.018+d)*cos(a)))
 for k,(i,j,c) in enumerate([(0,.559,OXIDE*.86),(.559,.699,W*.756),(.699,.956,OXIDE*.835),(.956,1.,T)]):
  g.skin(roll,lin(i,j,9),lin(-1.67,1.67,19),c)
 for s in [-1,1]:
  for u in lin(.084,.926,15):g.button(roll(u,s*1.17,.001),V((.346,s*.924,.092)),.0054,T)
  # Mounts and hinge plates support the trailing rudder.
  for z in (.795,1.201,1.624):
   g.box((-4.007,.084*s,z),(.089,.009,.049),RUST,corner=.006)
   for xx in (-4.029,-3.984):g.button((xx,.089*s,z),Y*s,.0068,STEEL)
  g.box((-3.573,.085*s,.785),(.299,.008,.024),RUST)
  for x in lin(-3.998,-2.931,15):g.button((x,.142*s,.663),Y*s,.0068,T)
  # Ground loop reinforcement around the dorsal handles.
  for x,z in [(-2.958,.681),(-2.061,.766)]:
   g.lathe((x,.203*s,z),Z,[(-.016,.053),(.021,.053),(.023,.044),(.029,.043),(.036,.034)],[T,BR,K,M],16)
  g.tube((-2.823,.203*s,.863),(-2.28,.203*s,.896),.0358,T,n=14)
  for x in (-2.767,-2.738,-2.347,-2.319):
   z=.863+.061*(x+2.823)
   g.tube((x,.203*s,z),(x+.013,.203*s,z+.00091),.037,IVORY*.65,n=12)
 g.lathe((-4.054,0,1.834),Z,[(0,.096),(.014,.092),(.018,.079),(.029,.073),(.033,.062),(.036,.059),(.058,.054),(.065,.042)],
         [COAL,M,T,BR,REDCAP,REDLED,REDCAP],28)
 g.lathe((-4.512,0,.253),-X,[(.055,.117),(.071,.114),(.074,.098),(.08,.086),(.077,.077),(.074,.06),(.079,.052),(.08,.04)],
          [COAL,M,T,BR,SLATE,K,SKY],36)
 for k in range(10):
  a=k*TAU/10
  g.button((-4.586,.102*sin(a),.253+.102*cos(a)),-X,.0066,T)
 g.commit('Rescue 09 | Sweep fairings, hinges, aft beacons and ground loops',ship,.0015)
def build(ship):
 g=Shop(ship)
 bow(g,ship);tail(g,ship)
 print('Tail and forward assemblies installed',flush=True)

