"""Open exhaust nozzles, heated ceramic faces, moving shear and fuel-rich streaks.
Each local simulation rides its engine. Aft flow is -X in the nacelle frame."""
from aero4 import *
from gasnodes import Network
from rotors4 import trim
def exhaust():
 g=Network('Thrust   /   broken reheat, slip lines and entrainment')
 k,time,spike=g.ctrl
 P=g.tc
 x,y,z=g.split(P,0)
 ax=g.mul(x,-1,1)
 # The object is lengthened by its keyframed throttle. The energy map is animated
 # in the nozzle frame, so turbulence convects past the fixed hardware.
 timer=g.mul(time,2.436,1)
 v=g.vm(P,(2.313,2.83,2.83),1)
 adv=g.combine(g.mul(time,1.93,1),0.,0.,2)
 q=g.va(v,adv,3)
 n=g.noise(q,1.943,3.775,timer,4,'Fuel delivery',True)
 front=g.noise(q,3.273,2.64,timer,4,'Broken vapour')
 streak=g.noise(g.vm(q,(.394,1.32,1.32),4),4.4,2.734,timer,5,'Axial tongues')
 curl=g.vm(g.va(n,(-.5,-.5,-.5),5),g.map(ax,0.,.859,.211,.921,4),6)
 field=g.va(g.vm(P,(0.,1.,1.),3),curl,7)
 field=g.vm(field,(0,1,1),8);r=g.length(field,9)
 a=g.add(ax,g.mul(g.sub(front,.5,5),.044,6),7)
 # Shock train. Offset between the bright central knots and the outer slip lines.
 phase=g.add(g.mul(a,20.241,8),g.mul(a,g.mul(a,5.21,6),7),9)
 wave=g.op('COSINE',phase,0.,10)
 rad=g.add(g.add(.259,g.mul(wave,.049,11),12),g.mul(a,-.0781,10),13)
 tip=g.op('DIVIDE',r,rad,14)
 cone=g.map(tip,.321,1.257,1,0,15)
 sheath=g.map(g.op('ABSOLUTE',g.sub(tip,.947,15),0,16),.012,.483,1.,0.,17)
 core=g.map(tip,.116,.741,1.,0.,15)
 focal=g.map(wave,-.879,.403,1.,.085,12)
 jets=g.mul(g.mul(core,focal,16),1.582,17)
 part=g.mul(g.add(front,streak,6),.5,7)
 t=g.map(streak,.392,.623,.004,2.191,8)
 flick=g.map(part,.378,.609,.022,2.061,8)
 halo=g.mul(sheath,g.mul(t,.789,11),18)
 column=g.add(g.add(g.mul(cone,.497,16),jets,18),halo,19)
 fuel=g.add(a,g.mul(g.sub(.51,part,9),.71,10),11)
 end=g.map(fuel,.026,.928,1.0,.0,12)
 high=g.map(ax,.772,1.,1.,.0,12)
 frontboost=g.map(a,.008,.32,1.383,.62,11)
 power=g.add(.122,g.mul(g.mul(k,k,3),2.372,4),5)
 flow=g.mul(g.mul(flick,end,15),g.mul(frontboost,high,14),18)
 p=g.noise(g.vm(q,(.242,1.781,1.781),4),5.12,2.446,timer,7,'Slip lines')
 burst=g.map(p,.396,.645,.116,1.882,13)
 amount=g.mul(g.mul(g.mul(flow,power,19),column,20),burst,21)
 # Blue at the base, pale violet in shock cells. Hot yellow-orange at the
 # intermittent edges rather than a solid cone. A slight red bias on overload.
 colour=g.ramp(g.add(g.add(g.mul(ax,.913,12),g.mul(tip,.031,15),16),g.mul(g.sub(streak,.48,11),.461,12),17),
 [(0,(.172,.252,.717)),(.117,(.334,.417,.91)),(.249,(.431,.244,.568)),(.407,(1,.303,.071)),(.623,(1,.183,.018)),(1,(.74,.069,.012))],18,'Mixture by distance')
 bright=g.mix(colour,(.979,.775,.541,1),g.mul(g.mul(core,focal,17),.692,18),19)
 bright=g.mix(bright,(1.,.231,.019,1),spike,20)
 return g.volume(bright,amount,21,step=.336)
def crown():
 g=Network('Turbine   /   flame wall and radial quench')
 k,t,spike=g.ctrl;P=g.tc
 r=g.length(g.vm(P,(0,1,1),1),2)
 shift=g.mul(t,2.933,1)
 hot=g.noise(P,8.1,3.74,t,2,'Primary flame holders')
 grain=g.noise(P,29.86,2.9,shift,2,'Ignition texture')
 heat=g.add(g.mul(hot,.756,3),g.mul(grain,.244,3),4)
 # Rough-edged light on the inner liner, no infinitely bright backplate.
 fade=g.map(r,.125,.412,1.,0.,3)
 intensity=g.mul(g.map(heat,.29,.703,.103,1.61,5),g.mul(fade,g.add(1.032,g.mul(k,4.721,3),4),5),6)
 T=g.add(g.mul(heat,.687,5),g.mul(fade,.277,4),6)
 coal=g.ramp(T,[(0,(.047,.014,.008)),(.32,(.302,.039,.008)),(.441,(.969,.214,.035)),(.604,(1.,.496,.154)),(.772,(1.,.806,.441)),(.94,(.91,.956,1.))],7,'Fuel and quench')
 return g.emit(coal,intensity,8)
def copy_drive(o,source,i):
 # Keys are local to the two motors and survive offline rendering and packing.
 curves={c.array_index:c for lay in source.animation_data.action.layers for st in lay.strips for b in st.channelbags for c in b.fcurves if c.data_path=='color'}
 for fr in range(-1,1083,3):
  t=(fr-1)/24
  k=curves[0].evaluate(fr)
  surge=(.86*exp(-((t-13.762)/.146)**2) if i else .0)+.231*exp(-((t-15.331)/.206)**2)+.184*exp(-((t-37.597)/.239)**2)
  o.color=(k,curves[1].evaluate(fr),surge,1)
  o.keyframe_insert(data_path='color',frame=fr)
def nozzle(g,n,heat,gas,s):
 hub=bpy.data.objects[n]
 bell=bpy.data.objects[n+' | Bell, shroud, inlet lip and diffuser']
 wake=bpy.data.objects[n+'    /    turbine wake']
 inject=bpy.data.objects[n+' | Cobalt heat seams, injector annulus and wear']
 for ob in (bell,inject):
  trim(ob,lambda p:p.x<-.943 and p.y**2+p.z**2<.435**2)
  # Disable any remnants of the blue burner in the turnover and lips.
  for i,m in enumerate(ob.data.materials):
   if m and 'flame front' in m.name:ob.data.materials[i]=g.materials['Titanium']
 # A recessed combustion zone past the second throat. Soot protects the rim.
 hot=Swatch('Thrust membrane',(1,.56,.213))
 g.materials[hot.kind]=heat
 g.lathe(ZERO,-X,[(.951,.006),(.968,.089),(.983,.167),(1.012,.228),(1.048,.317),(1.139,.388),(1.248,.401)],[hot]*6,88,True)
 panel=g.commit(n+' | Recessed continuous flame',hub)
 # Caps on the outer end of this concave wall must stay open.
 trim(panel,lambda p:p.x<-1.245)
 copy_drive(panel,wake,s<0)
 g.lathe(ZERO,-X,[(1.157,.384),(1.223,.392),(1.296,.388),(1.389,.421),(1.464,.445),(1.522,.453),(1.631,.456),(1.648,.474),(1.64,.488),(1.581,.513),(1.462,.539)],[COAL,UMBER,T,COAL,INCO,T,T,INCO,T,COAL],90,False)
 for j in range(18):
  a=TAU*(j+.5)/18
  w=TAU/18
  def flap(x,t,d=0):
   r=.439+.331*(x-1.42)+.082*max(0,x-1.533)-d
   return cir(-x,r,t)
  # Contrasting scorched tiles, pinned petal backs and an inner silver exposed edge.
  c=g.r.choice([UMBER*.794,T*.66,INCO*.843,UMBER*.574])
  g.sheet(flap,1.226,1.432,a,a+w,c,8,7,False,.0025,.013,.005,.52)
  g.sheet(flap,1.433,1.609,a,a+w,COAL,9,8,False,.0021,.012,.005,.356)
  def outside(x,t,d=0):
   u=(t-a)/w
   r=.558-.345*(x-1.437)+d+.006*cos((u-.5)*pi)
   return cir(-x-(.018*u+.019)*ease((x-1.53)/.126),r,t)
  for x,y,m in [(1.432,1.501,T*.637),(1.502,1.546,WARM*.614),(1.547,1.621,c),(1.622,1.644,INCO*.591)]:
   g.sheet(outside,x,y,a+.001,a+w-.001,m,4,7,True,.0021,.009,.004,.461)
  for t in [a+.04,a+.144,a+.283]:
   p,m=g.mount(outside,1.57,t,.01,True)
   g.button(p,m@Z,.005,INCO)
  # A slim brass wear strip and overlapping seal at the petal joint.
  g.rail(outside,[(x,a+.012)for x in lin(1.439,1.636,9)],.0091,.003,UMBER)
  if j%2==0:
   g.skin(lambda x,t:outside(x,t,.011),lin(1.526,1.628,8),[a+.178,a+.188],T*.574,True)
  # Internal swirl vanes and pilot injectors, keep the centre unbroken.
  for t in (a+.082,a+.201):
   g.tube(cir(-1.094,.323,t),cir(-1.229,.392,t+.026),.0071,COAL,end=.009,n=8)
   g.button(cir(-1.137,.343,t),-X,.0095,INCO)
 g.commit(n+' | Diverging ceramic petals and nozzle seal',hub)
 # Increase flow volume to include a shear layer around the reacting fuel.
 vs=[];faces=[];N=32
 stations=[(.0,.367),(-.16,.548),(-.424,.614),(-.81,.702),(-1.,.722)]
 for j,(x,r) in enumerate(stations):
  for k in range(N):
   d=TAU*k/N
   vs.append((x,r*cos(d),-r*sin(d)))
   if j:
    u=j*N;h=(k+1)%N
    faces.append((u-N+k,u-N+h,u+h,u+k))
 faces.extend([list(reversed(range(N))),list(range(N*(len(stations)-1),N*len(stations)))])
 me=bpy.data.meshes.new('Twin plume envelope   /   '+n)
 me.from_pydata(vs,[],faces);me.update()
 me.materials.append(gas);wake.data=me;wake.location.x=-1.339
 wake.visible_shadow=False;wake.visible_diffuse=False
 # A fuel-rich pulse on the damaged engine.
 if s<0:
  for fr in range(321,345):
   wake.color[2]=.842*exp(-((fr-331.24)/3.49)**2)
   wake.keyframe_insert(data_path='color',index=2,frame=fr)
def build(ship):
 g=Bench(ship)
 glow=crown();gas=exhaust()
 for s,n in [(-1,'StarMotor'),(1,'PortMotor')]:nozzle(g,n,glow,gas,s)
