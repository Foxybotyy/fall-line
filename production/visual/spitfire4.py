"""Rescue 07. Reacting fuel, soot, cold core exhaust, pyrotechnic separation,
fast metal from the disintegrating outboard wing and falling fairings."""
import bpy
from aero4 import *
from flight import key,keyq
from gasnodes import Network
from race4 import scout,loadpos
def source(t,v):
 p,q=scout(t);return p+q@v
def velocity(t,fn):return (fn(t+.007)-fn(t-.007))/.014
def env(t,c):
 return curve(c,t)[0]
def fuel():
 g=Network('07  /  fuel fire and entrained carbon')
 pwr,time,burn=g.ctrl
 P=g.tc
 x,y,z=g.split(P,0)
 q=g.vm(P,(7.924,1.58,1.58),1)
 q=g.va(q,g.combine(g.mul(time,-.943,1),0,0,2),3)
 t=g.mul(time,.772,2)
 rough=g.noise(q,1.128,3.73,t,4,'Rolling eddies',True,.637)
 cone=g.map(x,0,1,.335,1.246,2,'LINEAR')
 curl=g.va(rough,(-.5,-.5,-.5),5)
 tide=g.map(x,.0,.682,.59,2.432,3)
 turbulence=g.vm(curl,tide,6)
 # Stream rolls off the bare metal and mixes with cold air. Distort before clipping.
 pos=g.va(g.vm(P,(0,1,1),4),g.vm(turbulence,(0,1,1),7),8)
 radius=g.length(pos,9)
 q0=g.va(q,g.vm(curl,.47,6),7)
 f=g.noise(q0,1.924,3.37,t,8,'Ignition eddies',False,.632)
 high=g.noise(g.vm(q0,(.671,1.14,1.14),8),4.89,2.31,t,9,'Spray',False,.613)
 variation=g.add(g.mul(f,.721,10),g.mul(high,.279,10),11)
 fr=g.map(variation,.331,.659,-.241,.296,12)
 domain=g.op('DIVIDE',radius,cone,10)
 d=g.add(g.mul(x,1.135,12),g.mul(domain,.353,13),14)
 a=g.sub(g.add(g.add(.213,g.mul(pwr,.087,11),12),fr,13),d,15)
 hot=g.map(a,-.029,.249,.0,1.,16)
 inlet=g.map(x,.465,.984,1.,.0,3)
 shape=g.map(domain,.379,1.242,1.,.0,11)
 volume=g.mul(inlet,shape,12)
 temp=g.mul(g.mul(hot,volume,17),burn,18)
 emiss=g.ramp(hot,[(0,(.016,.002,.0003)),(.132,(.434,.019,.001)),(.267,(.932,.079,.002)),(.416,(1,.194,.003)),(.668,(1.,.212,.005)),(.892,(1.,.384,.092)),(1,(1.,.698,.247))],17,'Reheat')
 incand=g.mul(g.mul(temp,temp,19),g.add(8.39,g.mul(pwr,11.3,17),18),20)
 smoke=g.map(variation,.434,.615,.0,1.45,13)
 black=g.mul(g.mul(smoke,volume,14),g.mul(g.map(hot,.131,.58,.891,.023,17),g.add(.013,g.mul(pwr,.448,16),17),18),19)
 return g.volume(emiss,incand,21,black,(.049,.04,.032,1),.884)
def exhaust():
 g=Network('07   /   kerosene bleed')
 pwr,t,boost=g.ctrl;P=g.tc
 x,y,z=g.split(P,0);r=g.length(g.vm(P,(0,1.,1.43),1),2)
 N=g.noise(g.vm(P,(1.06,2.2,2.71),1),4.927,2.81,t,3,'Cold core')
 q=g.add(g.mul(N,.391,4),g.add(.121,g.mul(g.op('COSINE',g.mul(x,19.91,2),0,3),.049,4),5),6)
 shape=g.map(g.op('DIVIDE',r,q,7),.0,1.,1.,.0,8)
 ax=g.add(x,g.mul(g.sub(.523,N,4),.511,5),6)
 flow=g.mul(g.mul(shape,g.map(ax,.02,.831,.641,.0,7),9),g.mul(pwr,3.03,4),10)
 col=g.ramp(ax,[(0,(.244,.494,1.)),(.187,(.319,.476,.869)),(.367,(.57,.391,.634)),(.544,(1.,.394,.102)),(1.,(1.,.213,.056))],9,'Afterglow')
 return g.volume(col,flow,11,step=.881)
def soot():
 g=Network('07   /   torn smoke')
 k,t,h=g.ctrl;P=g.tc
 dna=g.noise(P,1.27,2.51,t,1,'Billow distortion',True,.615)
 offset=g.vm(g.va(dna,(-.5,-.5,-.5),2),.653,3)
 d=g.length(g.va(P,offset,4),5)
 n=g.noise(P,1.863,3.17,t,1,'Wind',False,.674)
 b=g.noise(P,3.82,2.62,t,1,'Turbulence')
 a=g.add(g.mul(n,.738,2),g.mul(b,.262,2),3)
 clip=g.map(d,.345,.937,1.,.0,6)
 f=g.mul(clip,g.map(a,.41,.649,.0,1.18,4),7)
 den=g.mul(k,g.mul(f,1.47,6),7)
 intensity=g.mul(g.mul(h,g.map(a,.383,.647,.0,4.5,5),6),f,7)
 return g.volume((1,.241,.035,1),intensity,8,den,(.084,.077,.076,1),.961)
def cartridge():
 g=Network('07  /  solid-propellant ejector pulse')
 k,t,h=g.ctrl;P=g.tc
 x,y,z=g.split(P,0)
 d=g.length(g.vm(P,(0,1,1),1),2)
 n=g.noise(g.vm(P,(2.7,1.3,1.3),1),2.33,2.54,t,2,'Charge')
 a=g.map(d,.12,1.06,.99,.0,3)
 e=g.mul(g.mul(g.map(x,0,1,1,.0,2),a,4),g.map(n,.329,.665,.0,.97,4),5)
 power=g.mul(e,k,6)
 return g.volume((1,.441,.112,1),g.mul(power,31.3,7),8,g.mul(power,.081,7),(.58,.57,.483,1),.892)
def tube_mesh(title,material,N=22):
 stations=[(0,.583),(.126,1.087),(.46,1.929),(1.,2.818)]
 if N==18:stations=[(0,.564),(1.,.564)]
 elif N==16:stations=[(0,1.08),(1.,1.08)]
 vs=[];fs=[]
 for j,(x,r) in enumerate(stations):
  for k in range(N):
   a=TAU*k/N
   vs.append((x,r*cos(a),r*sin(a)))
   if j:
    i=j*N;u=(k+1)%N
    fs.append((i-N+k,i-N+u,i+u,i+k))
 fs.extend([list(reversed(range(N))),list(range((len(stations)-1)*N,len(stations)*N))])
 me=bpy.data.meshes.new(title);me.from_pydata(vs,[],fs);me.update();me.materials.append(material)
 return me
def sphere(title,ma):
 import bmesh
 bm=bmesh.new()
 bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.)
 m=bpy.data.meshes.new(title);bm.to_mesh(m);bm.free();m.update();m.materials.append(ma)
 return m
def gate(o,a,b):
 for name in ('hide_render','hide_viewport'):
  if a>0:
   key(o,name,True,a-1);key(o,name,False,a)
  key(o,name,False,b);key(o,name,True,b+1)
def new(c,title,me,p=None,gas=True):
 ob=bpy.data.objects.new(title,me);c.objects.link(ob);ob.parent=p
 if gas:
  ob.display_type='WIRE';ob.visible_shadow=False;ob.visible_diffuse=False
 return ob
def flare(c,f0,f1,track,base,col,period=0.):
 light=bpy.data.lights.new('07   /   emissive bounce','POINT')
 light.color=col;light.shadow_soft_size=.735
 ob=new(c,'07   /   hot spill',light,gas=False)
 gate(ob,f0,f1)
 for fr in range(f0-1,f1+2):
  t=(fr-1)/24
  p=track(t)
  key(ob,'location',p,fr)
  key(light,'energy',max(0,env(fr,base))*(1+period*sin(53*t)+period*.48*cos(71*t)),fr)
def build(ship):
 s=bpy.context.scene;ref=s.objects['07   /   Scout']
 c=bpy.data.collections.new('10  /  Engine failure  •  Flight 07')
 s.collection.children.link(c)
 emit=fuel();sootm=soot();ex=exhaust()
 feed=tube_mesh('Trailing fuel and cinders',emit)
 jet=tube_mesh('Ejection shoe',cartridge(),16)
 fast=tube_mesh('Small wake envelope',ex,18)
 smoke=sphere('Lofting hot soot',sootm)
 for u in [-1,1]:
  o=new(c,'07  |  vector exhaust',fast,ref)
  o.rotation_euler.z=pi;o.location=(-4.233,1.27*u,-.322)
  stop=55 if u<0 else 116
  gate(o,-1,stop+1)
  for i in range(-2,stop+4,2):
   v=.771+.114*sin(i*2.81)+.17*sin(.51*i)
   if i>=stop:v=.0
   key(o,'scale',(max(.082,2.92*v),1.213,.969),i)
   key(o,'color',(v,i*.124,0,1),i)
 # Centre of the fuel fire is lifted above the torn hatch. Follow local relative wind.
 rupture=V((-1.882,-1.33,.475))
 def plume(t):return source(t,rupture)
 def wind(t):return (-velocity(t,plume)+V((0,-3,5.5))).normalized()
 strength=[(49,.0),(52,.003),(54,.217),(56,1.348),(61,.994),(68,.785),(79,.819),(90,.674),(106,.797),(117,.761),(126,.991),(153,.639),(183,.761),(207,.476),(251,.51),(282,.377),(305,.664),(317,.522),(331,.391),(355,.197),(366,0.)]
 for j,(phase,radius,orient) in enumerate([(0.,1.,ZERO),(9.4,.466,V((.173,-.159,-.06)))]):
  o=new(c,'07 | Thermal plume %02d'%(j+1),feed)
  gate(o,52+j,354 if j==0 else 131)
  last=None
  for f in range(50,(357 if j==0 else 134)):
   t=(f-1)/24
   k=max(.0,env(f,strength))
   p0,w=scout(t)
   p=plume(t)
   flight=wind(t)
   anchor=p+w@orient
   axis=(flight+w@orient*.662).normalized()
   if j:axis=(axis+V((.0,.121*sin(22.4*t+phase),.137*sin(27.1*t+phase)))).normalized()
   last=keyq(o,axis.to_track_quat('X','Z'),f,last)
   weight=.854+.103*sin(t*39.3+phase)+.069*sin(t*28.8+phase)
   long=max(.161,(3.275+10.49*k)*weight*radius)
   scale=max(.06,(.242+1.082*k)*weight*radius)
   key(o,'location',anchor,f);key(o,'scale',(long,scale,scale),f)
   key(o,'color',(k,phase+t*5.51,weight*min(1,k*2.07),1.),f)
 flare(c,52,345,lambda t:plume(t)+wind(t)*.689+V((0,-.216,.181)),[(50,0),(53,31),(56,1924),(59,655),(65,417),(98,205),(114,527),(146,457),(184,384),(229,268),(271,151),(307,402),(345,116)],(1.,.221,.029),.286)
 # Separated smoke rolls, carried by the wind rather than the tumbling craft.
 rng=Random(43279)
 for j in range(54,346,3):
  o=new(c,'07 | Eddying smoke',smoke)
  duration=rng.randint(11,23);orig=(j-1)/24;pos=plume(orig);axis=wind(orig)
  gate(o,j,j+duration)
  v=-axis*rng.uniform(3.4,7.9)+V((1.,rng.uniform(-3.7,3.7),rng.uniform(1.5,5.42)))
  gain=rng.uniform(.53,1.171)*max(.157,env(j,strength))**.531
  size=rng.uniform(2.41,3.63)*gain
  for d in [0,1,3,6,9,duration-1,duration]:
   u=d/duration;f=j+d
   t=d/24;h=.411+size*(.24*u+.742*sqrt(u))
   key(o,'location',pos+axis*2.861+v*t+Z*3.621*t*t,f)
   key(o,'rotation_euler',(j*3.+.41*u,.678*u,j*4.1+.76*u),f)
   key(o,'scale',(h*1.56,h,h*1.13),f)
   key(o,'color',(gain*(.378 if 100<j<138 else .816)*min(1.,u*11.)*(1-u)**1.556,j*.32+t*1.151,.163*max(0.,1-u*5.1),1),f)
 # The separation charge lights the hull for a single beat, then fades beneath
 # the cabin. Thin white propellant from the rail shoes.
 def blast(t):
  p,r=scout(t)
  u,v=loadpos(t)
  return p.lerp(u,.358)+r@V((.091,0,.23))
 flare(c,113,123,blast,[(112,0),(114,221),(115,4113),(116,2254),(119,163),(122,0.)],(1.,.556,.225),.107)
 for i in range(4):
  a=TAU*i/4+.76
  o=new(c,'07 | Separation flash',jet)
  gate(o,114,123);prev=None
  for f in range(113,125):
   t=(f-1)/24;h=(f-114)
   p,q=scout(t);u,r=loadpos(t)
   direction=(q@V((.323*cos(a),.323*sin(a),-1))).normalized()
   p0=u+q@V((.314*cos(a),.314*sin(a),-.773))
   key(o,'location',p0,f);prev=keyq(o,direction.to_track_quat('X','Z'),f,prev)
   k=.183+.144*ease(h/4)
   key(o,'scale',(max(.05,.715*h),k,k),f)
   k=max(0,.896*exp(-((h-2.11)/2.427)**2))
   key(o,'color',(k,t*7.9+i*.2,k,1),f)
 # Metal shredding and spark streaks use true trajectories and inherited velocity.
 for part in (0,1,2):
  m=bpy.data.materials.new(['07  /  Burning magnesium','07  /  Copper sparks','07  /  Sheet shrapnel'][part])
  if not m.node_tree:m.use_nodes=True
  bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  bs.inputs['Base Color'].default_value=(.113,.103,.087,1);bs.inputs['Metallic'].default_value=.784;bs.inputs['Roughness'].default_value=.336
  bs.inputs['Emission Color'].default_value=[(1.,.701,.241,1),(1.,.187,.023,1),(.084,.039,.018,1)][part]
  bs.inputs['Emission Strength'].default_value=[19.1,11.1,.17][part]
  m.cycles.emission_sampling='NONE'
  me=bpy.data.meshes.new('Hot fragment')
  me.from_pydata([(1,0,0),(-.72,.83,.181),(-1,-.212,.629),(-.38,-.682,-.341),(-.82,.652,-.61)],[],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,4,3,2)])
  me.update();me.materials.append(m)
  for i in range([104,119,52][part]):
   if i<.6*[104,119,52][part]:j=rng.randint(54,64)
   elif i<.736*[104,119,52][part]:j=rng.randint(114,116)
   elif i<.876*[104,119,52][part]:j=rng.randint(67,172)
   else:j=rng.randint(277,310)
   o=new(c,'07 | Shards',me,gas=False)
   t0=(j-1)/24
   charge=113<=j<=117
   duration=rng.randint(6,20) if part<2 else rng.randint(16,38)
   gate(o,j,j+duration)
   p,q=scout(t0);p0=source(t0,(V((0,0,.51)) if charge else rupture)+V([rng.uniform(-.34,.34) for k in range(3)]))
   v=velocity(t0,lambda t:scout(t)[0])*.781
   push=q@V((rng.uniform(-12,3),rng.uniform(-23,13),rng.uniform(-4,19)))
   if not charge:v+=q@V((-18.,-2,0))
   mag=rng.uniform(.038,.207) if part<2 else rng.uniform(.081,.314)
   h=rng.uniform(.0071,.0189) if part<2 else rng.uniform(.043,.147)
   prev=None
   spin=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()
   for fr in [j-1,j,j+1,j+4,j+7,j+duration-1,j+duration,j+duration+1]:
    t=(fr-j)/24
    pv=p0+v*(1.-exp(-t*2.41))*.415+push*t-Z*4.905*t*t
    axis=v*exp(-t*2.41)+push-Z*9.81*t
    orient=axis.to_track_quat('X','Z') if part<2 else q@Quaternion(spin,t*22.)
    prev=keyq(o,orient,fr,prev);key(o,'location',pv,fr)
    fade=max(0,min(1,4*(1-(fr-j)/duration)))
    if part==2:fade=1.
    key(o,'scale',(mag*max(.12,fade),h*fade,h*fade*.61),fr)
 s.frame_set(1)

