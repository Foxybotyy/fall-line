"""Rescue 09. Moulded visor perimeter and a flush cam, in helmet-local millimetres."""
import cloud_taro as kit
from cloud_taro import *
from math import radians as rd,exp
def sidepoint(x,z,s,depth=0):
 y=119.*sqrt(max(.0001,1.-((x-3.)/145.)**2-((z-4.)/138.)**2))
 p=v(x,s*y,z)
 return p+depth*unit((p-v(3.,0,4.))/v(145**2,119**2,138**2))
def edge_normal(p):return unit((p-v(3.,0.,4.))/v(145**2,119**2,138**2))
def join(a,offset=0.):
 # The laminate extends behind the shell. Find the visible top edge by height.
 t=shell(a,1.)
 r=visor(a,0.)
 bottom=visor(a,1.)
 depth=1.67+1.83*smooth(.676,1.,abs(a))
 frac=max(.014,min(.971,(r[2]-t[2]+depth+offset)/(r[2]-bottom[2])))
 return visor(a,frac,1.36)
def brow_piece():
 g=Mesh('Laminate gasket, brow lip and temple socket')
 # Clear visor seats against a curved return, rather than terminating at the axle.
 alpha=steps(-1.052,1.052,280)
 def profile(a,t,d):
  upper=shell(a,.993,.59)
  lower=join(a,.35)
  normal=edge_normal((upper+lower)*.5)
  return upper+(lower-upper)*t+normal*d
 rails=[(-.22,-1.6),(-.08,.021),(.052,.541),(.274,.842),(.573,.941),(.8,.756),(.976,.361),(1.074,-.261),(1.091,-1.03),(.768,-2.01)]
 g.grid([[profile(a,t,d)for a in alpha]for t,d in rails],['silicone','seal','soft edge','charcoal','charcoal','black chrome','silicone','silicone','felt'],True)
 g.tube([profile(a,.59,.926)for a in alpha],.361,'oxide',8)
 g.tube([profile(a,.164,.761)for a in alpha],.322,'titanium',9)
 g.tube([profile(a,.988,-.007)for a in alpha],.764,'silicone',10)
 # The seat for the lower half of the shield ends inside the mask at the cheek.
 span=steps(-.666,.666,136)
 for h,r,d,c in ((.998,1.93,.09,'silicone'),(.994,.504,1.94,'black chrome'),(.972,.282,1.44,'titanium')):
  g.tube([visor(a,h,d)for a in span],r,c,14)
 for s in (-1.,1.):
  # A pliable cheek bellows spans the distance from the inside seal to the visor edge.
  # Tuck its lower edge under the keeper, where it meets the two woven straps.
  def cushion(t,w,d=0):
   a=s*(.523+.512*t)
   hi=visor(a,.996,1.59)
   # Blended seal closes the opening at the end of the original gasket.
   lo=mask_point((.77+.23*smooth(0,.66,t))*s,10)
   lo=lo*(1-smooth(.61,1.,t))+v(61.,s*88.05,-33.74)*smooth(.61,1.,t)
   mid=hi*(1-w)+lo*w
   return mid+unit(v(.67,.724*s,.412))*(d+2.26*sin(w*pi))
  H=steps(0,1,80)
  g.grid([[cushion(t,u)for t in H]for u in (0.,.129,.237,.39,.512,.574,.655,.792,.974,1.06)],
         ['silicone','seal','seal','silicone','soft edge','seal','seal','silicone','felt'],s>0)
  for u,th,c in ((.26,.542,'charcoal'),(.717,.609,'seal')):
   g.tube([cushion(t,u,.07)for t in H],th,c,10)
  # A formed U-section follows the side of the lens down to the clevis.
  def lip(a,h,d=0):
   o=join(a)
   q=visor(a,0)
   frac=max(.009,min(.997,(q[2]-o[2])/(q[2]-visor(a,1.)[2])))
   return visor(a,frac+(1.-frac)*h,d)
  def support(t,u,d):
   a=.647+.402*t
   q=lip(a*s,.99,d)
   w=unit(v(.41,s*.84,.302))
   low=v(86.4-13.8*t, (75.3+19.4*t)*s,-39.6+10.78*t)
   return q+(low-q)*u+w*(sin(pi*u)*2.91+d*u)
  ts=steps(0.,1.,86)
  section=[(-.087,-.046),(-.071,1.09),(.01,2.1),(.083,2.77),(.285,2.93),(.341,2.52),(.644,1.941),(.81,1.407),(1.,.067),(1.09,-1.)]
  g.grid([[support(t,u,d)for t in ts]for u,d in section],['silicone','seal','charcoal','black chrome','oxide','charcoal','seal','silicone','silicone'],s>0)
  g.tube([support(t,.063,2.788)for t in ts],.68,'seal',9)
  # Cover the triangular region below the brow with a rounded retaining shoe.
  def rail(w,t):
   a=(.94+.152*w+.015*sin(t*pi))*s
   p=lip(a,t,.26)
   b=sidepoint(63.1,-27.36,s,-1.3)
   u=max(0.,w-.665)*2.985
   q=p+(b-p)*u*t*.655
   radius=4.03*pow(max(0.,sin(w*pi)),.613)
   return q+edge_normal(q)*radius
  g.grid([[rail(w,t) for t in steps(-.18,1.075,48)]for w in steps(0,1,18)],'charcoal',s<0)
  g.tube([rail(.081,t) for t in steps(-.041,.971,44)],.825,'silicone',10)
  g.tube([rail(.229,t) for t in steps(.031,.928,44)],.413,'titanium',9)
  p=sidepoint(72.01,-23.5,s,1.43);n=edge_normal(p)
  g.plate(p-n*4.1,n,Z,18.22,18.9,7.246,4.114,'seal',1.151)
  g.plate(p+n*2.76,n,Z,15.2,14.24,2.16,3.019,'oxide',.788)
  g.bolt(p+n*4.91,n,1.11,'brushed',.23)
  g.plate(p+n*5.067-Z*4.42,n,Z,1.406,6.418,.247,.529,'marker',.092)
 return g
def mount():
 g=Mesh('09 articulating lock and streamlined flush base')
 for s in (-1.,1.):
  # A compact tapered base is formed directly on the composite wall.
  x0=66.38;z0=23.16
  p=sidepoint(x0,z0,s)
  n=edge_normal(p);a,b,_=frame(n,X)
  def field(t,h,d):
   x=cos(t);z=sin(t)
   amp=18.6+3.66*cos(t-.357)+9.87*exp(-((z+.89)/.35)**2)*max(0.,1-x*x)
   return sidepoint(x0+h*x*(amp+4.94),z0+h*z*(amp+.84),s,d)
  th=steps(0.,TAU,108)
  vals=[(1.062,-4.96),(1.058,-.2),(1.046,.696),(1.027,1.238),(.983,1.904),(.962,2.164),(.938,2.124),(.926,2.698),(.864,3.03),(.819,3.63),(.75,4.074),(.586,4.316),(.346,4.638),(.05,4.71)]
  g.grid([[field(t,h,d)for t in th]for h,d in vals],
      ['felt','silicone','seal','soft edge','seal','silicone','void','black chrome','oxide','charcoal','slate','slate','slate'],s>0)
  g.tube([field(t,.958,2.25)for t in th[:-1]],.421,'seal',9,True)
  g.tube([field(t,.795,3.937)for t in th[:-1]],.242,'oxide',7,True)
  # Mask anchor and ear cup fasten to a shaped plate. No support projects onto the temple.
  for t in (.18,1.786,3.386,4.756):
   loc=field(t,.831,3.676);normal=edge_normal(loc)
   g.bolt(loc,normal,.873,'titanium',1.21*t)
  g.lathe(p,n,[(3.13,15.01),(4.04,14.998),(4.467,14.521),(4.603,13.908),(4.717,13.43),(4.709,13.095),(5.249,12.88),(5.54,12.524),(5.792,12.218),(5.793,11.292),(5.28,11.045),(5.27,10.74),(5.86,10.42),(6.141,10.16),(6.14,9.76),(5.69,9.38),(5.76,7.18)],
       ['silicone','oxide','oxide','black chrome','void','titanium','brushed','titanium','steel','black chrome','void','black chrome','oxide','oxide','charcoal','charcoal'],78)
  for j in range(38):
   d=cos(j*TAU/38.)*a+sin(j*TAU/38.)*b
   g.tube([p+d*13.541+n*4.31,p+d*13.34+n*4.86],.14,'black chrome',6)
  g.lathe(p,n,[(5.28,8.326),(6.63,8.12),(6.94,7.756),(6.94,6.385),(6.59,6.172),(6.296,5.991),(6.289,5.22),(5.08,4.8)],
           ['silicone','black chrome','steel','oxide','steel','titanium','black chrome'],64,caps=False)
  # Broad lock bar across the hub, captive drive and orange witness at the locked stop.
  g.lathe(p,n,[(4.98,5.528),(6.12,5.433),(6.79,4.57),(6.79,3.48),(6.34,3.28)],['black chrome','oxide','black chrome','void'],52)
  g.bolt(p+n*6.48,n,1.318,'brushed',.54)
  g.arc(p+n*6.036,n,11.81,.604,1.151,.496,'marker',16,X)
  for j,t in enumerate([1.26,1.396,1.522,1.671]):
   dv=a*cos(t)+b*sin(t)
   g.plate(p+n*6.01+dv*11.974,n,dv,.913,.238,.142,.088,'brushed',.052)
  p2=field(4.692,.60,4.078)
  g.plate(p2,n,X,8.342,3.137,1.286,1.268,'silicone',.417)
  g.plate(p2+n*1.3,n,X,5.787,1.038,.37,.279,'marker',.129)
  # Angular cut on the lowest sector of the slide meets the bayonet body.
  seat=sidepoint(66.82,-7.8,s,1.65)
  g.plate(seat-n*4.27,n,Z,36.72,20.84,7.254,7.67,'seal',1.552)
  g.plate(seat+n*2.59,n,Z,34.32,18.11,2.282,6.27,'oxide',.669)
  g.plate(seat+n*4.553,n,Z,29.596,15.57,1.19,5.029,'charcoal',.541)
  for j in range(-3,4):
   g.plate(seat+n*5.77+Z*(j*2.677),n,X,8.021,1.73,.656,.581,'seal',.29)
  g.bolt(seat+n*5.854+Z*11.918,n,.728,'titanium',.71)
  g.bolt(seat+n*5.854-Z*11.918,n,.728,'titanium',1.68)
 return g
def defender():
 g=headset()
 for s in (-1.,1.):
  p=v(8.,s*93.42,-13.);n=Y*s
  for r,d,a,c in [(54.8,23.26,.439,'seal'),(49.2,24.23,.638,'oxide'),(48.7,24.83,.321,'steel'),(45.3,25.06,.428,'void')]:
   g.arc(p+n*d,n,r,0,TAU,a,c,125,X,True)
  for t in steps(-.826,.726,18):
   d=X*cos(t)+Z*sin(t)
   g.plate(p+n*23.9+d*51.581,n,d,3.176,.61,.448,.164,'charcoal',.176)
  for t in (-.75,.008,.647,1.29,2.46,3.19,3.52,4.71):
   d=X*cos(t)+Z*sin(t)
   g.bolt(p+n*23.89+d*51.6,n,.72,'titanium',t)
 return g
def hardware():
 return [fn()for fn in (crown,brow_piece,mount,defender,facepiece,straps,suspension,microphone,demand)]
def upgrade(s):
 import gear_taro as press
 old=kit.hardware;kit.hardware=hardware
 try:press.upgrade(s)
 finally:kit.hardware=old
if __name__=='__main__':
 for g in hardware():print(g.name,len(g.validate()),flush=True)
