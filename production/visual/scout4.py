"""Rescue 07. Twin-tail, shoulder-intake rescue scout. The crew cabin is the actual
flight lifeboat; its rail shoes detach with the pod. No optical substitutions."""
from aero4 import *
from flight import key,keyq
import race4
YEL=Swatch('Enamel',(.945,.407,.013))
J=Swatch('Enamel',(.647,.58,.439))
OX=Swatch('Enamel',(.751,.141,.011))
PALE=Swatch('Enamel',(.649,.638,.566))
REDOX=Swatch('Titanium',(.465,.098,.031))
TEAL=Swatch('Titanium',(.042,.129,.184))
BLUED=Swatch('Titanium',(.112,.138,.179))
WING=Swatch('Enamel',(.039,.055,.068))
STRIPE=Swatch('Enamel',(.643,.669,.596))
def skin_body(g):
 """Boat keel, under-carriage and tandem cockpit adaptor. Stamped pressure frame."""
 # Each section is x, half beam, hull top, bottom, bevel exponent.
 keel=[(-4.161,.137,-.289,-.36,.61),(-4.074,.291,-.162,-.522,.531),(-3.62,.773,.117,-.794,.61),(-2.78,1.103,.38,-.947,.618),(-1.42,1.309,.607,-1.088,.68),(-1.21,1.36,.549,-1.101,.771),(-1.12,1.376,.373,-1.122,.68),(-1.074,1.36,-.221,-1.178,.51),(-.836,1.299,-.68,-1.239,.612),(-.55,1.214,-.901,-1.287,.68),(-.146,1.109,-1.012,-1.289,.616),(.29,1.191,-.996,-1.243,.697),(.632,1.273,-.886,-1.178,.701),(.835,1.201,-.65,-1.137,.81),(.996,1.119,-.404,-1.109,.786),(1.106,1.089,-.127,-1.079,.779),(1.363,1.032,.027,-1.012,.836),(1.937,.773,-.061,-.853,.753),(2.369,.479,-.173,-.697,.598),(2.99,.216,-.271,-.526,.575),(3.394,.066,-.358,-.461,.801),(3.444,.039,-.371,-.439,.87)]
 def power(x,e):return abs(x)**e*(1 if x>=0 else -1)
 for s in [-1,1]:
  def bod(x,v,d=0):
   w,a,b,k=curve(keel,x)
   return V((x,s*(w+d)*power(sin(pi*v),k),(a+b)*.5+(.5*(a-b)+d)*power(cos(pi*v),k)))
  g.skin(bod,lin(-4.155,3.443,191),lin(.0,1.,72),K,s<0)
  st=[-4.151,-3.88,-3.53,-2.996,-2.802,-2.237,-1.617,-1.265,-1.138,-1.094,-1.059,-.83,-.44,.073,.49,.879,1.093,1.339,1.904,2.316,2.523,2.844,3.249,3.436]
  for j,(a,b) in enumerate(walk(st)):
   for k,(u,v) in enumerate(walk([.0002,.146,.287,.44,.662,.843,.9999])):
    color=[PALE,PALE,J,SILK,WING,D][k]
    if j in (3,16,19):color=YEL if k<4 else SLATE
    if j in (0,8,9,20,22):color=T
    if j in (1,2,7,10,11,12,13,14,15,21):color=D if k<4 else SLATE
    if j==6:color=YEL if k<=3 else WING
    if j==5 and k<2:color=WING
    if j==18 and k<2:color=YEL
    g.sheet(bod,a,b,u,v,color*g.r.uniform(.87,1.025),10 if b-a>.33 else 7,10,s<0,.0037,.012,.004,.752)
    if b-a>.176:
     g.rivet(bod,[(x,q)for x in [a+.029,b-.029] for q in [u+.021,v-.022]],.0067,COAL,s<0,.012)
     if j%3==1 and k%2==1:g.code(bod,a+.055,u+.033,.093,.027,INK,.0131)
  for x,v in [(1.58,.144),(2.201,.45),(2.719,.566),(-2.547,.133),(-1.794,.128),(-3.192,.838),(-1.47,.861)]:
   p,m=g.mount(bod,x,v,.013,s<0)
   h=m@Z
   bearing(g,p,h,.069,9)
   g.tube(p+h*.029,p+h*.035,.028,COAL,n=18)
   g.tube(p+h*.034,p+h*.038,.0174,TEAL if x>1.62 else INCO,n=16)
  # Chines and slender angle-of-attack prongs on either side of range head.
  p,m=g.mount(bod,2.426,.431,.013,s<0)
  g.lathe(p,X,[(-.102,.048),(.009,.059),(.133,.038),(.207,.021),(.257,.017),(.261,.012),(.463,.006),(.471,.003)],[D,M,WING,WARM,COAL,T,M],18)
  # Angular maintenance labels, serials and full-scale centreline graphics.
  def name(x,v,d=0):return bod(1.607-s*x,.382-v,d)
  g.mark(name,.0,.0,.335,.037,'RESCUE',WING,.0136)
  g.arrows(bod,-2.713,.112,.15,.093,WHITE,.014,3)
  g.cross(bod,1.57,.163,.367,.142,OX,.0136)
  g.skin(lambda u,v:bod(u,v,.0126),lin(1.441,2.31,17),lin(.647,.699,4),WING,s<0)
  g.skin(lambda u,v:bod(u,v,.0127),lin(1.459,2.31,17),lin(.711,.733,4),YEL,s<0)
  for x in [1.924,2.225]:
   for v in lin(.471,.615,5):
    p,m=g.pad(bod,x,v,.119,.027,.018,D,s<0,.018,.008)
    g.box(p+m@Z*.009,(.089,.008,.009),INCO,m,.002)
 g.lathe((3.331,0,-.409),X,[(0,.067),(.031,.067),(.088,.049),(.11,.043),(.126,.031),(.126,.029),(.133,.02),(.152,.018),(.392,.006),(.406,.003)],[D,T,M,COAL,INCO,T,COAL,STEEL,BR],22)
 g.lathe((-3.876,0,-.341),-X,[(0,.239),(.092,.221),(.263,.141),(.307,.121),(.32,.098),(.326,.086),(.314,.071),(.32,.046),(.327,.031)],[SLATE,T,COAL,INCO,T,K,COAL,REDLED],36)
 g.commit('07 | Pressurized keel, swept forebody and sensors')
 # Circular ejection socket stays behind. The interior remains visible in the tumble.
 g.lathe(ZERO,Z,[(-1.206,.55),(-1.024,.449),(-.978,.361),(-.964,.353),(-.964,.311),(-.999,.289),(-1.014,.205),(-1.021,.034)],
  [M,T,INCO,D,BR,T,COAL],72)
 for j in range(20):
  a=TAU*j/20
  g.button((.326*cos(a),.326*sin(a),-.958),Z,.013,BR,True)
 # Horseshoe subframe is fixed around the pod, with an unobstructed extraction direction.
 for j in range(12):
  a=TAU*j/12-pi/12;b=a+pi/6
  def socket(v,t,d=0):
   rad=1.091+.147*cos(v)+d
   return V((rad*cos(t),rad*sin(t),-.521+.13*sin(v)))
  g.skin(socket,lin(-1.7,1.84,15),lin(a,b,9),K,True)
  for u,v,c in [(-1.385,-.417,T),(-.417,1.032,STEEL if j%3 else OX),(1.032,1.619,BR)]:
   g.sheet(socket,u,v,a,b,c,7,12,True,.003,.014,.009,.62)
  n=V((cos(a),sin(a),0))
  p=n*1.14-Z*.448
  g.lathe(p,Z,[(-.123,.068),(.0,.054),(.062,.051),(.087,.054),(.092,.041),(.097,.036),(.121,.027)],[D,CH,T,UMBER,M,T],18)
  g.tube(p+n*.026+Z*.126,p-n*.124+Z*.126,.024,INCO,n=10)
 g.commit('07 | Retracting rails and scorched ejector well')

def surfaces(g,s,root,breakup):
 """Swept main planes, breakaway tips and inverted-camber roll surfaces."""
 def wing(u,v,h,d=0):
  y=1.053+u*3.028
  # Cranked arrow with anhedral tips and variable taper.
  a,b,bend,r=curve([(0,1.683,-3.498,-.337,.234),(.123,.927,-3.178,-.19,.203),(.277,.325,-3.124,-.126,.159),(.512,-.592,-3.026,-.085,.11),(.748,-1.302,-3.068,-.14,.083),(1.,-2.197,-3.192,-.412,.036)],u)
  return V((form(a,b,v),s*y,bend+.05*sin(v*pi)+h*(.019+r*air(v)+d)))
 # The spar under every individual plate.
 for cut in (False,True):
  lo,hi=(.734,1.)if cut else (.0,.734)
  for h in (1,-1):
   def fn(u,v,d=0):return wing(u,v,h,d)
   flip=s*h<0
   us=([.734,.759,.836,.891,.955,.999] if cut else [0,.131,.248,.34,.556,.648,.734])
   g.skin(fn,lin(lo,hi,27),[.5-.5*cos(j*pi/50)for j in range(51)],K,flip)
   for j,(a,b) in enumerate(walk(us)):
    for k,(c,d) in enumerate(walk([0,.014,.057,.183,.407,.674,.814,.843,.984])):
     col=[INCO,WING,PALE,STRIPE,PALE,J,WING,SLATE][k]
     if k in (2,3,4,5):
      if not cut and j in (0,1):col=[INCO,WING,J,WING,SLATE,WING,COAL,T][k]
      if cut:col=[YEL,YEL,WING,WHITE,YEL][j]
     if not cut and j==5 and k>2:col=YEL if k<6 else WING
     if cut and k==7 and j in [0,1,2]:col=WING
     g.sheet(fn,a,b,c,d,col*g.r.uniform(.782,1.02),8,10,flip,.003,.008,.005,.841)
     if k in (2,4,5,7) and b-a>.08:
      g.rivet(fn,[(j,i)for i in (c+.019,d-.019)for j in [a+.008,b-.009]],.007,T,flip,.0081)
    if b-a>.041:
     g.rivet(fn,[(u,.083)for u in lin(a+.009,b-.009,6)],.0057,COAL,flip,.0081)
     g.rivet(fn,[(u,.954)for u in lin(a+.009,b-.009,5)],.005,COAL,flip,.0082)
   if not cut:
    # Distress chevrons identify the aircraft through haze.
    def mark(x,v,d=0):return fn(.47+s*v,.514-x,d)
    g.mark(mark,0,0,.224,.165,'07',WING,.0091,.161)
    g.mark(mark,-.006,-.116,.214,.036,'RESCUE',INK,.0087)
    g.arrows(fn,.375,.273,.092,.131,OX,.009,3)
    g.code(fn,.564,.728,.05,.047,INK,.009)
    g.cross(fn,.425,.741,.104,.108,OX,.009)
    # Inner ramps and transport hardpoints.
    for a in [.251,.293,.689]:
     for v in [.235,.716]:
      p,r=g.pad(fn,a,v,.063,.171,.023,SLATE,flip,.0174,.015)
      g.box(p+r@Z*.014,(.024,.113,.017),T,r,.006)
      for j in [-1,1]:g.button(p+r@V((0.,j*.047,.023)),r@Z,.008,M,True)
    for a in (.361,.597):
     p=fn(a,.912,.007)
     x=(fn(a,.738)-fn(a,.95)).normalized()
     g.lathe(p,x,[(-.432,.009),(-.263,.042),(-.087,.062),(-.04,.062),(-.02,.068),(.104,.069),(.261,.027),(.288,.009)],[T,D,M,INCO,SLATE,WING,INCO],22,True)
     g.tube(p-x*.142,p-x*.167,.056,T,n=18)
    # Distinct leading slats, rear trim strips and emergency hydraulic release strip.
    g.skin(lambda u,v:fn(u,v,.0092),lin(.251,.733,20),lin(.146,.178,4),YEL,flip)
    for v in [.046,.072,.833]:
     g.rail(fn,[(u,v) for u in lin(.089,.719,29)],.009,.0027,T)
   else:
    g.arrows(fn,.916,.46,.018,.342,INK,.009,3)
    for u in [.789,.908]:
     g.rivet(fn,[(u,v)for v in lin(.369,.97,6)],.006,T,flip,.008)
  for u in [lo,hi]:
   g.skin(lambda v,t:wing(u,v,1).lerp(wing(u,v,-1),t),lin(0,1,41),[0,1],COAL)
  for v in [0.,1.]:
   g.skin(lambda u,t:wing(u,v,1).lerp(wing(u,v,-1),t),lin(lo,hi,25),[0,1],T)
  if cut:
   p=wing(.989,.486,1,-.055)
   g.lathe(p,X,[(-.946,.004),(-.812,.026),(-.701,.041),(-.544,.062),(-.312,.09),(.269,.092),(.318,.098),(.413,.092),(.499,.089),(.611,.067),(.69,.033),(.734,.009)],[M,T,COAL,M,WING,O,YEL,WING,M,INCO,D],23)
   for j in [-.174,.196]:g.tube(p+j*X,p+X*(j+.024),.095,M,n=20)
   for j in [-.109,-.026,.061,.149]:g.tube(p+X*j+Y*s*.083,p+X*j+Y*s*.103,.029,LIME if s<0 else REDLED,n=12)
   o=g.commit('07 | Port sensor boom' if s>0 else '07 | Starboard outer panel',root)
   if s<0:breakup.append((o,56,p,V((-3.,-9.,1.8)),V((.4,2.7,2.))))
  else:g.commit('07 | Port speed brakes' if s>0 else '07 | Starboard speed brakes',root)
 # Ruptured spar edge with fractured carbon web and cable loom.
 if s<0:
  for j in range(22):
   v=.1+j*.038
   p=wing(.7337,v,1,-.064)
   g.tube(p+Y*.045,p+V((g.r.uniform(-.156,.012),g.r.uniform(-.23,-.067),g.r.uniform(-.063,.043))),g.r.uniform(.006,.023),g.r.choice((COAL,D,BR,T,HYD)),end=.004,n=7)
  g.commit('07 | Torn outboard spars and fluid lines',root)
 # Outboard vertical surfaces rise above the dorsal nozzles.
 def fin(u,v,h,d=0):
  lead=-1.48-1.62*u
  x=form(lead,-3.677-.339*u,v)
  n=V((0,1*s,-.412)).normalized()
  return V((x,(1.196+u*.732)*s,.042+1.464*u))+n*h*((.122-.079*u)*air(v)+.009+d)
 for h in [-1,1]:
  def fn(u,v,d=0):return fin(u,v,h,d)
  flip=s*h>0
  g.skin(fn,lin(0.,1.,23),[.5-.5*cos(j*pi/29)for j in range(30)],K,flip)
  for j,(a,b) in enumerate(walk([0,.16,.273,.684,.723,.863,.964,1.])):
   for k,(v,w) in enumerate(walk([0,.047,.211,.676,.711,1.])):
    c=[WING,SLATE,PALE,WING,YEL,OX,D][j]
    if k==0:c=M
    if k==3:c=COAL
    if k==4 and j==2:c=J
    g.sheet(fn,a,b,v,w,c,8,8,flip,.0026,.007,.004,.72)
    if k in [1,2,4] and j in [1,2,4,5]:g.rivet(fn,[(u,t)for t in (v+.03,w-.032)for u in lin(a+.014,b-.014,3)],.0062,COAL,flip,.007)
  def stencil(x,y,d=0):return fn(.473+y,.421+s*h*x-.221*y,d)
  g.mark(stencil,0,0,.332,.18,'07',INK,.0086,.174)
  g.mark(stencil,0,-.127,.282,.044,'RESCUE',INK,.0084)
  g.code(fn,.897,.391,.053,.105,W,.0083)
  for u in (.289,.658,.88):
   p,m=g.pad(fn,u,.719,.087,.053,.026,T,flip,.0162,.015)
   g.button(p+m@Z*.014,m@Z,.009,M)
 for u in (0,1):
  g.skin(lambda v,h:fin(u,v,h),lin(0,1,31),[-1,1],T)
 for v in (0,1):
  g.skin(lambda u,h:fin(u,v,h),lin(0,1,26),[-1,1],COAL)
 lip=fin(.995,.526,0)
 g.lathe(lip,X,[(-.743,.004),(-.477,.037),(-.417,.051),(-.237,.055),(.183,.053),(.211,.052),(.329,.039),(.395,.016)],[M,COAL,M,WING,O,INCO,REDLED if s>0 else LIME],20)
 g.commit('07 | Splayed vertical rudder and beacon',root)

def engines(g,s,root,breakup):
 """Twin low-bypass, variable-area, rectangular thrust channels."""
 core=V((-2.,s*1.271,-.303))
 # Use the same eased quadrilateral from shoulder intake to nozzle, narrowing into a slit.
 def taper(x):
  return curve([(-4.14,.48,.31,-.32),(-3.93,.542,.347,-.302),(-3.636,.555,.39,-.27),(-3.143,.624,.461,-.259),(-2.73,.653,.518,-.227),(-2.206,.651,.543,-.224),(-1.428,.683,.547,-.231),(-1.174,.663,.541,-.253),(-.977,.651,.49,-.273),(-.747,.548,.473,-.288),(-.25,.36,.424,-.314),(.529,.281,.381,-.345),(1.268,.172,.229,-.416),(1.593,.076,.13,-.422)],x)
 def body(x,a,d=0):
  b,h,z=taper(x)
  y=1.272+.083*ease((x+1.5)*2.1)-.133*ease((x-.19)*.93)
  def rounded(p):return abs(p)**.568*(1 if p>0 else -1)
  return V((x,s*(y+(b+d)*rounded(sin(a))),z+(h+d)*rounded(cos(a))))
 flip=s<0
 g.skin(body,lin(-4.077,1.548,96),lin(-pi,pi,69),K,flip)
 for j,(a,b) in enumerate(walk([-4.123,-3.931,-3.63,-3.511,-3.25,-2.832,-2.319,-1.796,-1.369,-1.071,-.691,-.224,.422,1.197,1.55])):
  for k,(v,w) in enumerate(walk([-pi,-2.21,-1.576,-.624,-.251,.261,.941,1.341,1.857,2.47,pi])):
   c=[INCO,T,M,WING,SLATE,D,J,PALE,YEL,WING,D,STRIPE,YEL,WING][j]
   if k in (0,1,8,9) and j>2:c=WING
   if k==7 and j>3:c=PALE
   if k in (3,4,5)and j in (6,7):c=WING
   g.sheet(body,a,b,v,w,c*g.r.uniform(.832,1.023),8,8,flip,.003,.012,.005,.723)
   if k in [4,5,7,8,9] and j>0 and b-a>.174:
    g.rivet(body,[(x,t)for x in (a+.031,b-.031) for t in (v+.036,w-.036)],.0068,COAL,flip,.012)
 for a in (.372,.903,2.482):
  for r in (.014,.078):
   g.rail(body,[(x,a+r)for x in lin(-3.784,-.836,33)],.023,.014,T if r>.032 else WARM)
  for x in (-3.569,-2.874,-.98,-1.672):
   g.pad(body,x,a+.036,.071,.132,.039,COAL,flip,.049,.014)
 # Low slung chin intake and curved diverter. Raised geometry stands off the wing root.
 def trunk(t,a,d=0):
  W,H=curve([(0,.531,.311),(.32,.47,.362),(.72,.421,.317),(1.,.332,.297)],t)
  cy=s*(1.384+.092*sin(pi*t))
  cz=-.544-.058*sin(pi*t)
  X=-1.331+2.55*t+.30*(t**4)*cos(a)
  return V((X,cy+s*(W+d)*sin(a),cz+(H+d)*cos(a)))
 for a,b,c in [(0,.376,SLATE),(.376,.531,YEL),(.531,.883,PALE),(.883,.961,D),(.961,1.,M)]:
  for i in range(6):
   j=TAU/6
   g.sheet(trunk,a,b,j*i,j*(i+1),c,11,9,flip,.0039,.015,.005,.71)
 g.skin(trunk,lin(0,1,32),lin(0,TAU,66),T,flip)
 # Bell mouth. Lip curves inward, with a set-back screen and variable ramps.
 g.skin(lambda a,d:trunk(1,a,d),lin(0,TAU,51),[-.059,.008],M,flip)
 g.skin(lambda u,a:trunk(u,a,-.059),lin(.899,1,12),lin(0,TAU,57),WING,not flip)
 g.skin(lambda a,d:trunk(.949,a,d),lin(0,TAU,52),lin(-.341,-.054,10),VOID)
 for a in lin(-1.27,1.27,14):
  v=trunk(.96,a,-.059)
  z=trunk(.96,pi-a,-.061)
  g.tube(v,z,.0069,INCO,n=7)
 for a in [1.078,1.45,-.782]:
  g.code(body,-3.212,a,.212,.121,W,.0136)
 for v in (1.247,1.844,2.422):
  g.arrows(body,-2.61,v,.132,.149,WHITE,.0132,3)
 for m in (1.353,1.652):
  for j in range(9):
   x=-3.52+j*.114
   p,r=g.pad(body,x,m,.091,.172,.032,K,flip,.018,.017)
   g.box(p+r@Z*.023,(.027,.143,.024),M,r@Euler((0,.631,0)).to_matrix(),.003)
 # Throat walls terminate around a recessed grille.
 def frame(x,t,d=0):
  scale=max(.0,x-3.95)
  def rc(c):return abs(c)**.537*(1 if c>0 else -1)
  return V((-x,s*(1.263+(.51-.148*scale+d)*rc(sin(t))),-.331+(.339-.215*scale+d)*rc(cos(t))))
 g.skin(frame,lin(3.977,4.483,12),lin(-pi,pi,73),COAL,not flip)
 for i in range(16):
  a,b=i*pi/8,(i+1)*pi/8
  for x0,x1,c in [(4.076,4.157,M),(4.157,4.423,g.r.choice([INCO,WARM,T,BLUED])),(4.423,4.517,T)]:
   g.sheet(frame,x0,x1,a,b,c,6,7,not flip,.005,.012,.006,.641)
  g.joint(frame(4.015,a,.03),frame(4.347,a,.029),.012,BR,.263)
  g.rivet(frame,[(4.484,a+.105),(4.484,b-.094)],.006,M,not flip,.013)
 g.skin(lambda t,d:frame(4.517,t,d),lin(0,TAU,78),[-.041,.009],M)
 g.skin(lambda x,a:frame(x,a,-.039),lin(4.123,4.517,9),lin(0,TAU,64),COAL)
 p=V((-4.208,1.263*s,-.331))
 g.box(p,(.081,.944,.561),VOID,corner=.019)
 for j in range(-4,5):
  v=p+V((-.047,.083*j,0))
  g.box(v,(.021,.072,.411 if abs(j)<4 else .261),ALERT,corner=.019)
  g.box(v-X*.012,(.026,.062,.146),LIGHT,corner=.017)
 for j in range(-4,5):g.box(p+V((-.082,0,.049*j)),(.031,.853 if abs(j)<4 else .722,.012),COAL)
 g.commit('07 | Vector nozzle and shoulder intake',root)
 # Top accessory bay. Its outer door blows free when the engine fails.
 def hot(x,y,d=0):return V((x,s*y,.35+d+.045*sin((x+2.63)*pi/1.32)))
 g.sheet(hot,-2.643,-1.29,.713,1.752,WING,11,9,flip,.008,.021,.012)
 g.box((-1.965,s*1.213,.379),(1.281,.924,.099),D,corner=.084)
 for j in range(8):
  a=1.04+.089*j
  p=V((-2.49,a*s,.45));q=V((-1.445,a*s,.45))
  g.joint(p,q,.028,BR if j%3==2 else T,.571)
  for v in [.29,.759]:
   k=p.lerp(q,v)
   g.cable([k+V((-.12,.03*s,0)),k+V((-.06,.04*s,.063)),k+V((.05,.04*s,.033)),k+V((.08,-.02*s,0))],.013,K if j%2 else HYD,8)
 for j in range(8):
  x=-2.511+.144*j
  g.box((x,s*.828,.426),(.106,.174,.033),T,corner=.014)
  g.box((x,s*.828,.447),(.067,.138,.017),K,corner=.014)
 g.commit('07 | Motor housings, control valves and harness',root)
 # Contoured heat shield.
 def lid(a,y,d=0):
  return V((a,s*y,.331+.309*max(0,cos((y-1.18)*2.177))**.681*(max(0,cos((a+1.908)*1.522))**.65)+d))
 g.skin(lid,lin(-2.868,-.902,32),lin(.492,1.876,21),K,flip)
 # Turned edge around access hatch. Reinforced pillars support its weight.
 for y in (.495,1.873):
  g.skin(lambda x,d:lid(x,y,d),lin(-2.86,-.934,32),[-.063,0],WING)
  for x in [-2.4,-1.85,-1.319,-1.108]:
   p=lid(x,y,-.01)
   g.lathe(p,-Z,[(.0,.048),(.031,.056),(.059,.043),(.111,.038),(.172,.049),(.37,.044)],[INCO,WING,T,D,K],10)
 for x in (-2.859,-.964):
  g.skin(lambda y,d:lid(x,y,d),lin(.495,1.87,27),[-.049,0],T)
 # Inner rail guard carries pulses from the pressure ejector to the tail.
 for y in [.721,1.651]:
  g.rail(lid,[(x,y)for x in lin(-2.784,-1.11,19)],.015,.0083,INCO)
  for x in lin(-2.678,-1.163,7):
   g.pad(lid,x,y,.023,.062,.025,T,flip,.026,.004)
 for i in range(5):
  x=-1.726-i*.087
  p,m=g.pad(lid,x,1.811,.058,.091,.024,WING,flip,.019,.009)
  g.box(p+m@Z*.014,(.037,.071,.014),INCO,m,.006)
 for a,b,c in [(-2.884,-2.652,WING),(-2.652,-2.224,J),(-2.224,-1.901,PALE),(-1.901,-1.642,YEL),(-1.642,-1.048,PALE),(-1.048,-.911,D)]:
  for lo,hi in walk([.479,.831,1.39,1.887]):
   g.sheet(lid,a,b,lo,hi,c,7,11,flip,.003,.011,.004,.833)
   g.rivet(lid,[(x,t) for x in [a+.031,b-.031] for t in [lo+.028,hi-.028]],.008,T,flip,.011)
 g.sheet(lambda x,y,d=0:lid(x,y,.011+d),-2.511,-1.943,.911,1.309,K,7,8,flip,.003,.012,.002)
 for j in range(8):
  x=-2.503+j*.068
  g.sheet(lambda x,y,d=0:lid(x,y,.037+d),x,x+.041,.934,1.292,T,3,6,flip,.003,.007,.005,.613)
 g.cross(lid,-1.355,1.19,.444,.366,OX,.0127)
 for h in (.65,1.59):
  g.rail(lid,[(x,h)for x in lin(-2.644,-1.013,17)],.014,.0075,INCO)
  g.code(lid,-2.497,h+.029,.183,.119,INK,.0135)
 o=g.commit('07 | Engine access hatch',root)
 if s<0:breakup.append((o,54,V((-1.81,-1.151,.429)),V((-1.34,-1.89,9.1)),V((.91,1.83,.35))))

def flameout(g,root,parts):
 for o,f,mid,kick,tumble in parts:
  # Same transform as craft until release. Aerodynamic drag takes the panel
  # back past the tail while preserving its tangential departure velocity.
  o.parent=None
  o.data.transform(Matrix.Translation(-mid))
  p,r=race4.scout((f-1)/24)
  v=(race4.scout(f/24)[0]-race4.scout((f-2)/24)[0])*12
  prev=None
  for k in range(-1,f+66):
   t=(k-1)/24
   if k<=f:
    a,m=race4.scout(t);b=a+m@mid
   else:
    u=(k-f)/24
    b=p+r@mid+v*((1-exp(-u*2.67))*.375)+r@kick*u-V((0,0,4.905*u*u))
    m=r@Quaternion(tumble.normalized(),u*tumble.length*2.49)
   key(o,'location',b,k);prev=keyq(o,m,k,prev)
  key(o,'hide_render',False,f+39);key(o,'hide_render',True,f+40)
  key(o,'hide_viewport',False,f+39);key(o,'hide_viewport',True,f+40)
def install(s):
 c=bpy.data.collections.new('09  /  Rescue 07     •     Scout and breakaway panels')
 s.collection.children.link(c)
 ref=bpy.data.objects.new('07   /   Scout',None);c.objects.link(ref)
 ref.empty_display_size=.63
 g=Bench(ref,'SAR 07')
 breakup=[]
 skin_body(g)
 for j in [-1,1]:
  surfaces(g,j,ref,breakup)
  engines(g,j,ref,breakup)
 race4.animate(s,ref)
 flameout(g,ref,breakup)
 for ob in list(ref.children):
  for keypath in ['hide_render','hide_viewport']:
   key(ob,keypath,False,363);key(ob,keypath,True,364)
 s.frame_set(1)
 return ref
def build(ship):
 s=bpy.context.scene
 import lander
 lander.upgrade(s)
 install(s)

