"""Macro hardware pass for 09, the three Taro inserts only.
The workshop below measures every part in millimetres in Taro's head space.
Nothing here drives the actor, hose or lights. Only insert hardware is gated.
"""
from math import sin,cos,sqrt,acos,asin,pi
import numpy as np

WINDOWS=((77,96),(349,366),(861,900))
COL='03F  /  Taro   •   Pressure equipment'
LABEL='09   /   Helmet   /   '
HEAD='Helmet   /   articulated'
REPLACE=('Helmet   /   comms and visor latches',
         'Oxygen   /   gasket and fireproof straps',
         'Oxygen   /   demand and pressure valves',
         'Shield   /   retainer and seals')
TAU=2*pi
X,Y,Z=np.eye(3)
def v(*p):return np.asarray(p,float)
def unit(a):
    return np.asarray(a)/max(1.e-12,float(np.linalg.norm(a)))
def frame(n,basis=None):
    d=unit(n)
    if basis is None:basis=Y if abs(d[1])<.82 else X
    a=unit(basis-d*np.dot(d,basis));return a,np.cross(d,a),d
def smooth(a,b,t):
    f=max(0.,min(1.,(t-a)/(b-a)))
    return f*f*(3.-2.*f)
def steps(a,b,n):return [a+(b-a)*j/n for j in range(n+1)]
def circle(n,start=0.):
    ang=np.arange(n)*(TAU/n)+start
    return np.stack((np.cos(ang),np.sin(ang)),axis=1)
def curve(points,count):
    pts=np.vstack((points[0],points,points[-1]))
    out=[]
    for i in range(len(points)-1):
        a,b,c,d=pts[i:i+4]
        for t in steps(0,1,count)[:-1]:
            out.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    return out+[np.asarray(points[-1])]

# Albedo, metallic fraction, roughness, microrelief height in microns.
PALETTE={
'void':((.0045,.005,.0057),.03,.79,18),
'felt':((.011,.0125,.014),.0,.796,127),
'silicone':((.018,.019,.020),.01,.542,41),
'seal':((.030,.033,.033),.012,.504,37),
'soft edge':((.046,.048,.047),.007,.448,48),
'charcoal':((.038,.043,.046),.038,.411,54),
'slate':((.072,.079,.079),.044,.439,62),
'phenolic':((.086,.080,.064),.097,.493,69),
'steel':((.22,.236,.239),.84,.331,34),
'brushed':((.347,.375,.378),.904,.343,23),
'titanium':((.181,.172,.145),.773,.394,28),
'oxide':((.078,.085,.09),.716,.392,37),
'black chrome':((.038,.042,.047),.713,.361,31),
'perforations':((.112,.127,.133),.66,.392,24),
'cut edge':((.138,.151,.153),.571,.447,23),
'bronze':((.391,.236,.116),.807,.368,35),
'copper':((.286,.127,.061),.645,.417,25),
'filament':((.180,.130,.083),.077,.696,43),
'web':((.065,.052,.037),.002,.774,241),
'warp':((.097,.079,.055),.002,.717,183),
'welt':((.031,.027,.019),.002,.723,111),
'marker':((.604,.111,.016),.107,.384,24),
'ivory':((.659,.565,.419),.029,.425,56),
}

class Mesh:
    def __init__(self,name):
        self.name=name
        self.points=[]
        self.faces=[]
        self.materials=[]
        self.smooth=[]
    def verts(self,pts):
        i=len(self.points)
        self.points.extend(pts)
        return list(range(i,len(self.points)))
    def face(self,ids,col,sm=False):
        self.faces.append(tuple(ids));self.materials.append(col);self.smooth.append(sm)
    def side(self,pre,nxt,col,sm=True,loop=True,rev=False):
        n=len(pre)
        assert len(nxt)==n
        for i in range(n if loop else n-1):
            j=(i+1)%n
            row=(pre[i],pre[j],nxt[j],nxt[i])
            self.face(row[::-1] if rev else row,col,sm)
    def grid(self,rows,col,rev=False,sm=True):
        last=None
        for i,row in enumerate(rows):
            now=self.verts(row)
            if last is not None:
                self.side(last,now,col if isinstance(col,str)else col[i-1],sm,False,rev)
            last=now
    def lathe(self,p,n,profile,col,res=48,caps=True,angle=0.,base=None):
        a,b,n=frame(n,base)
        ring=circle(res,angle)@np.stack((a,b))
        colors=[col]*(len(profile)-1)if isinstance(col,str)else col
        assert len(colors)==len(profile)-1,(self.name,len(profile),len(colors))
        for i,(z,r) in enumerate(profile):
            row=self.verts(p+z*n+r*ring)
            if i==0:
                if caps:self.face(row[::-1],colors[0])
            else:
                flat=abs(z-profile[i-1][0])<.0001
                self.side(last,row,colors[i-1],res>=12 and not flat)
            last=row
        if caps:self.face(last,colors[-1])
    def tube(self,pts,r,col,n=10,closed=False):
        pts=np.array(pts,float)
        tangents=np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0)
        if not closed:
            tangents[0]=pts[1]-pts[0];tangents[-1]=pts[-1]-pts[-2]
        xy=circle(n)
        basis=None
        for i,(p,tangent) in enumerate(zip(pts,tangents)):
            basis,bit,_=frame(tangent,basis)
            radius=r if np.isscalar(r)else r[i]
            row=self.verts(p+radius*(xy@np.stack((basis,bit))))
            if i==0:
                start=row
                if not closed:self.face(row[::-1],col)
            else:self.side(last,row,col)
            last=row
        if closed:self.side(last,start,col)
        else:self.face(last,col)
    def arc(self,p,n,r,a,b,wire,col,steps_,base=None,closed=False):
        x,y,n=frame(n,base)
        pts=[p+r*(cos(t)*x+sin(t)*y)for t in steps(a,b,steps_)]
        self.tube(pts[:-1]if closed else pts,wire,col,8,closed)
    def plate(self,p,n,axis,w,h,z,r,col,edge=.25):
        # Machine a rounded rectangle with a real outboard bevel.
        x,y,n=frame(n,axis)
        r=min(r,w*.477,h*.477);e=min(edge,r*.75,z*.7)
        corners=[(1,1),(-1,1),(-1,-1),(1,-1)]
        def path(s):
            return [p+x*((w*.5-r)*a+(r-s)*cos(t))+y*((h*.5-r)*b+(r-s)*sin(t))
                    for k,(a,b) in enumerate(corners)for t in steps(k*pi*.5,(k+1)*pi*.5,4)]
        outer=path(0.)
        a=self.verts(outer);b=self.verts([q+(z-e)*n for q in outer])
        c=self.verts([q+z*n for q in path(e)])
        self.face(a[::-1],col)
        self.side(a,b,col,True)
        self.side(b,c,col,True)
        self.face(c,col)
    def bolt(self,p,n,size=1.,shade='steel',twist=0.):
        # Captive socket and washer. A blind hex cut has walls and a dark base.
        n=unit(n)
        self.lathe(p,n,[(a*size,b*size) for a,b in
                     [(-.73,2.38),(.09,2.35),(.25,2.18),(.25,1.93),
                      (.37,1.85),(.69,1.79),(.81,1.55),(.81,1.21)]],
                   ['void','black chrome','oxide','void',shade,shade,shade],24,False,twist)
        a,b,_=frame(n)
        basis=np.stack((a,b))
        hexagon=circle(6,twist)@basis
        outline=np.stack([hexagon+(np.roll(hexagon,-1,axis=0)-hexagon)*t
                          for t in (0.,.25,.5,.75)],axis=1).reshape(24,3)
        top=self.verts(p+size*(.81*n+1.21*(circle(24,twist)@basis)))
        cut=self.verts(p+size*(.81*n+1.014*outline))
        wall=self.verts(p+size*(.677*n+.91*outline))
        floor=self.verts(p+size*(.115*n+.91*outline))
        self.side(top,cut,shade,False)
        self.side(cut,wall,'oxide',False)
        self.side(wall,floor,'black chrome',False)
        axle=self.verts([p+size*.115*n])[0]
        for i,j in zip(floor,floor[1:]+floor[:1]):self.face((axle,i,j),'void')
    def validate(self):
        assert self.faces and not(set(self.materials)-PALETTE.keys())
        a=np.array(self.points)
        assert np.isfinite(a).all() and np.max(np.abs(a))<300
        assert all(len(face)>=3 and len(set(face))==len(face) and max(face)<len(a)for face in self.faces)
        return a

def shell(a,u,d=0.):
    h=abs((a+pi)%TAU-pi)
    z=43.+2*cos(3*a)-103.*smooth(.676,1.39,h)-21.*smooth(1.7,2.68,h)
    q=acos((z-4)/138.)*u
    return v(3.+(145.+d)*cos(a)*sin(q),(119.+d)*sin(a)*sin(q),4.+(138.+d)*cos(q))

def visor(a,t,d=0.):
    # Matching interface to the live canopy laminate, in mm.
    u=abs(a)/1.073
    top=45.7-17.7*smooth(.37,1.,u)
    foot=-9.1-25.3*smooth(0.,.306,u)-8.1*smooth(.31,.556,u)+24.6*smooth(.51,1.,u)
    z=top+(foot-top)*t
    x=2.+(142.8+9.8*sin(pi*t)*(.69+.31*cos(a))+d)*cos(a)+4.1*t
    y=(115.6+d*.77)*sin(a)
    f=min(1.,abs(y)/69.)
    end=132.1-14.*smooth(0,.4,f)-7.*smooth(.44,.79,f)-42.3*smooth(.748,1.057,f)+10.6*smooth(.91,1.,f)
    x+=(end+d-x)*smooth(.4,1.,t)*(.98-.95*smooth(.61,.97,u))
    return v(x,y,z)

def crown():
    g=Mesh('Swept brow race and recessed air inlets')
    for s in (-1,1):
        # The lower and upper lips of each original slot catch different light.
        for k in range(6):
            a=s*(1.29+.065*k)
            for u in (.459,.512):
                p=shell(a,u,.49)
                n=unit((p-3.*X)/v(145**2,119**2,138**2))
                across=unit(shell(a+.004,u)-shell(a-.004,u))
                # Follow the ellipsoid. Only the aft, hooded end is raised.
                ring=[]
                for su,sv in ((1,1),(-1,1),(-1,-1),(1,-1)):
                    j=len(ring)//5
                    for ang in steps(j*pi*.5,(j+1)*pi*.5,4):
                        da=su*.0065+.0073*cos(ang)
                        du=sv*.013+.0034*sin(ang)
                        ring.append(shell(a+da,u+du,.44+.34*smooth(.002,.014,-s*da)))
                g.tube(ring,.264,'titanium',7,True)
                g.plate(p,n,across,2.2,8.41,.157,.53,'void',.047)
                g.tube([shell(a-s*.0095,u+du,.76) for du in (-.011,0,.011)],
                       .33,'oxide',8)
        # Slender removable trim, countersunk beneath two flush end stops.
        for i in [0,1]:
            g.tube([shell(s*a,.823+.0103*i,.63) for a in steps(.504,.926,47)],
                    .47 if i==0 else .40,'oxide'if i==0 else 'titanium',8)
        for a in (.505,.926):
            p=shell(s*a,.827,.52)
            g.bolt(p,unit((p-3.*X)/v(145**2,119**2,138**2)),.54,'oxide',a*4.)
        # Replace the flat heads on the brow with recessed socket drives.
        for i,a in enumerate((.338,.569,.79,.931,1.017,1.238,1.797,2.25)):
            p=shell(s*a,.936,.49);n=unit(p)
            g.lathe(p+.74*n,n,[(-.15,1.38),(.22,1.36),(.32,1.12)],'titanium',18)
            g.lathe(p+1.07*n,n,[(-.19,.92),(.03,.87)],'void',6,angle=a*4.)
        # A thin sacrificial gasket, compressed right where the shell is turned.
        g.tube([shell(s*a,.995,.208)for a in steps(.002,1.485,96)],.615,'silicone',10)
    return g

def visor_hardware():
    g=Mesh('Heated laminate • edge channels and captive hinge')
    path=steps(-1.073,1.073,140)
    for h,r,d,c in [(.009,2.36,.04,'silicone'),(.039,.62,.99,'oxide'),
                    (.998,1.95,.08,'silicone'),(.994,.51,1.94,'black chrome')]:
        g.tube([visor(a,h,d)for a in path],r,c,14)
    # Fine line at the outer lip follows the clear shield, not the mask.
    g.tube([visor(a,.972,1.44)for a in path],.276,'titanium',8)
    g.tube([visor(a,.028,2.30)for a in path],.278,'steel',8)
    for s in (-1,1):
        # Tapered hinge cheek and a soft double seal all the way to the brow.
        levels=steps(0.,1.,32)
        sections=[(.969,.05),(.979,1.82),(.989,2.21),(1.018,2.71),
                  (1.049,2.94),(1.073,2.48),(1.084,1.73),(1.087,-3.)]
        rows=[[visor(a*s,.019+.97*t,d)for t in levels] for a,d in sections]
        g.grid(rows,['silicone','black chrome','charcoal','charcoal','oxide','black chrome','silicone'],s<0)
        for a,w,d,c in ((.981,.71,1.58,'silicone'),(1.073,1.39,2.02,'seal'),
                         (1.004,.314,2.61,'titanium')):
            g.tube([visor(s*a,.013+.975*t,d)for t in levels],w,c,10)
        for j,h in enumerate((.432,.73,.917)):
            p=visor(1.039*s,h,2.68)
            g.bolt(p,v(.45,.90*s,0.),.593,'titanium',.71*j)
        # Eliminate the exposed tether end. The lower rail disappears inside
        # a bonded, empty-jaw hinge ferrule.
        heel=visor(s*1.05,.978,1.27); d=unit(v(.46,.885*s,-.03))
        g.plate(heel-d*2.,d,Z,7.9,11.6,3.91,2.1,'charcoal',.67)
        g.bolt(heel+d*1.98,d,.61,'steel',.29)
        # Tangent to the side shell, the outer eccentric overlaps the rail.
        axis=unit(v(.165,s,.084));p=v(69.,s*97.,27.)
        g.lathe(p,axis,[(-13.,19.7),(-1.6,19.),(2.38,17.8),(3.35,16.),
                        (4.19,15.7),(4.33,14.5),(5.7,13.9),(6.59,12.9),
                        (6.59,11.75),(6.85,11.3),(6.85,9.26),(5.72,8.7)],
                 ['silicone','seal','black chrome','titanium','oxide',
                  'charcoal','oxide','oxide','brushed','steel','black chrome'],64)
        g.lathe(p,axis,[(5.58,8.56),(6.92,8.4),(7.79,7.63),(8.21,5.04),(8.12,4.61)],
                 ['silicone','oxide','steel','black chrome'],52)
        g.bolt(p+axis*8.1,axis,1.48,'brushed',.32*s)
        a,b,_=frame(axis)
        for ang in (.6,2.71,4.77):
            g.bolt(p+axis*6.5+13.14*(cos(ang)*a+sin(ang)*b),axis,.558,'steel',ang)
        g.arc(p+axis*7.1,axis,10.2,.42,1.01,.42,'marker',11)
        g.arc(p+axis*7.11,axis,10.16,1.23,2.82,.197,'oxide',22)
    return g

def headset():
    g=Mesh('Isolated ear defenders and aft harness')
    for s in (-1,1):
        # Clear the 119 mm lateral shell radius around the full circumference,
        # including the deepest retainer groove at 45.38 mm from the axis.
        p=v(8.,s*93.42,-13.);n=Y*s
        g.lathe(p,n,[(-3,54),(7.6,63.1),(12.8,62.9),(18.2,59.5),(22.8,55.7),
                     (23.7,53.4),(24.1,49.2),(25.06,47.75),(24.86,45.38),
                     (27.59,44.18),(28.15,43.25),(30.34,40.71),(31.33,38.98),
                     (31.34,37.02),(32.72,36.28),(32.72,32.52),(31.4,31.39),
                     (31.1,30.38),(32.02,29.8),(34.89,26.03),(35.78,21.4),
                     (35.78,20.3),(35.03,19.9)],
                ['felt','silicone','soft edge','seal','oxide','charcoal','charcoal',
                 'void','oxide','black chrome','charcoal','oxide','brushed','titanium',
                 'black chrome','oxide','void','charcoal','slate','charcoal','oxide','void'],88)
        g.lathe(p,n,[(34.83,19.83),(35.9,19.39),(36.33,18.81),(36.33,17.74),
                    (36.05,17.19),(36.12,13.73),(36.5,12.31),(36.89,11.69)],
                    ['silicone','oxide','titanium','black chrome','charcoal','seal','oxide'],64)
        a,b,_=frame(n)
        for k in range(8):
            ang=TAU*k/8+.22
            g.bolt(p+n*32.61+34.30*(cos(ang)*a+sin(ang)*b),n,.89,'steel',k*.675)
        for j in range(5):
            g.arc(p+n*36.89,n,14.72,j*TAU/5+.05,(j+1)*TAU/5-.076,.47,'black chrome',16)
        for j in (-2,-1,0,1,2):
            span=sqrt(8.86**2-(j*3.2)**2)
            g.plate(p+n*36.81+Z*(j*3.2),n,X,2*span,1.72,.37,.71,'void',.076)
        g.arc(p+n*28.6,n,43.2,.71,1.63,.44,'marker',24)
        # A soft loom meets the back of the regulator latch in a strain boot.
        path=curve([(-39,s*91,-32),(-51,s*98,-51),(-33,s*100,-73),(-6,s*100,-82),
                    (16,s*96,-81),(39,s*93,-68),(51,s*92,-64)],6)
        g.tube(path,4.4,'welt',12)
        for t in (11,23,30):
            g.lathe(path[t],path[t+1]-path[t-1],[(-1.6,4.28),(-.97,4.96),(.91,4.96),(1.6,4.27)],
                    ['oxide','black chrome','oxide'],18)
    return g

# Forward surface at the bridge and zygoma, sampled from 09's original head at
# 23 evenly spaced stations on either side of the median plane. Rear-most lip
# seats inside the face by a fraction of a millimetre through his brow motion.
CONTACT=(
(113.47,113.20,111.78,108.75,107.40,106.35,105.44,104.73,104.32,104.00,
 103.41,102.72,101.91,100.89,99.38,97.57,95.18,92.17,88.50,85.03,80.74,74.04,60.47),
(113.47,112.90,111.13,107.66,106.38,105.77,105.01,104.66,104.56,104.32,
 103.83,103.15,102.29,101.26,100.00,98.13,95.54,92.52,88.77,85.06,80.79,73.83,58.87))
def footprint(u):
    a=abs(u)
    z=-4.1-24.9*smooth(0.,.49,a)-7.7*smooth(.51,.84,a)+9.3*smooth(.79,1.,a)
    p=22*a;i=min(21,int(p));t=p-i
    data=CONTACT[int(u>=0)]
    x=data[i]+(data[i+1]-data[i])*t
    return v(x,69.*u,z)
# t, front offset, expansion, drop. Layer the face seal separately from the
# moulding so light can read the undercut without turning it into a metal band.
SECTIONS=[(0.,-.97,-.67,.32),(.009,.44,-.41,-.12),(.017,1.21,-.27,-.23),
 (.027,2.61,-.09,-.13),(.034,3.04,.24,.35),(.043,3.23,.91,.89),
 (.048,3.8,1.42,1.04),(.058,4.73,1.92,1.58),(.076,5.92,2.69,2.74),
 (.09,6.82,3.71,3.87),(.11,7.05,5.67,5.38),(.125,7.03,7.38,7.42),
 (.139,6.78,8.28,9.51),(.153,6.31,8.69,10.89),(.164,6.92,9.12,11.99),
 (.182,7.19,10.74,13.71),(.211,7.39,11.1,16.42),(.225,7.63,11.56,17.9),
 (.239,7.48,11.94,18.94),(.29,6.03,12.86,24.47),(.361,4.6,13.7,33.),
 (.474,2.11,13.67,44.54),(.551,0.,13.5,51.9),(.713,-2.,11.6,77.),
 (.914,-19.,9.2,96.8),(.97,-33.,2.5,107.),(1.,-59.,-15.,109.)]
def mask_point(u,i):
    x,y,z=footprint(u)
    t,f,b,h=SECTIONS[i]
    q=abs(u)
    nose=147.6-66.*q*q-26.*q**8
    x+=(nose-x)*smooth(0,.414,t)+f
    y=y*(1-.31*smooth(.38,1.,t))+u*b*.51
    z+=(-4.1-z)*smooth(.09,.61,t)-h
    return v(x,y,z)

def facepiece():
    g=Mesh('Silicone nose saddle and breathing cup')
    U=steps(-1.,1.,176)
    colors=['silicone','soft edge','seal','silicone','black chrome','seal',
            'soft edge','seal','silicone','seal','silicone','seal','void',
            'oxide','oxide','titanium','titanium','black chrome','charcoal',
            'slate','slate','charcoal','seal','silicone','silicone','silicone']
    g.grid([[mask_point(u,i)for u in U]for i in range(len(SECTIONS))],colors,True)
    # A rolled inner skirt spans the two different radii at the nose. The
    # face seal and lower visor rail meet tangentially even at a low angle.
    contact=steps(-57.,57.,154)
    skirt=[]
    for t in (0.,.12,.31,.58,.80,1.):
        row=[]
        for y in contact:
            a=visor(asin(y/115.6),.996)-.33*X
            b=mask_point(y/73.56,14)-.74*X
            # Turn this flange into the moulded cup just behind the latch.
            q=a+(b-a)*t-X*(.85*sin(pi*t)+2.75*smooth(50.,57.,abs(y)))
            row.append(q)
        skirt.append(row)
    g.grid(skirt,['silicone','silicone','seal','seal','silicone'],True)
    # Tool parting lines, compressed lip and retaining lands.
    for i,d,r,c in ((3,.2,.281,'soft edge'),(6,.04,.23,'silicone'),
                    (9,.17,.946,'silicone'),(12,.18,.41,'black chrome'),
                    (15,.10,.239,'oxide'),(17,.152,.48,'oxide')):
        g.tube([mask_point(u,i)+v(.13,0.,d) for u in U],r,c,10)
    for s in (-1,1):
        for u,r,d,c in ((.595,1.31,.51,'seal'),(.642,.51,.41,'oxide'),(.791,.72,.45,'seal')):
            g.tube(curve([mask_point(s*u,i)+d*X for i in range(16,26)],4),r,c,10)
        # A small pair of clamped compression ribs emerges below each cheek.
        q=mask_point(s*.514,17)
        n=unit(v(.84,.47*s,.48))
        g.bolt(q+n*.17,n,.572,'titanium',.44*s)
    return g

def straps():
    g=Mesh('Twin webbing harness • keepers and bar tacks')
    for s in (-1,1):
        p=v(58.,s*91.8,-53.)
        d=unit(v(.441,s*.898,0.))
        along=unit(v(.898,-s*.441,0.))
        # The same fitted hardware is mirrored, with no one-sided back faces.
        g.plate(p-d*6.,d,along,35.4,49.4,10.2,6.1,'seal',1.47)
        g.plate(p+d*3.73,d,along,33.7,47.44,2.67,5.75,'oxide',.81)
        g.plate(p+d*6.03,d,along,28.36,43.41,1.27,4.68,'titanium',.473)
        g.plate(p+d*7.11,d,along,25.32,40.09,1.67,4.2,'black chrome',.71)
        g.plate(p+d*8.5,d,along,18.56,26.4,2.86,3.72,'charcoal',.85)
        for j in range(-3,4):
            g.plate(p+d*11.07+Z*(j*2.81),d,along,14.11,1.63,.967,.68,
                    'oxide' if j in (-3,3) else 'slate',.36)
        for z in (-16.81,16.81):
            g.bolt(p+Z*z+d*8.81,d,.941,'steel',z)
        g.plate(p+d*8.97-along*10.3,d,Z,11.11,2.71,1.61,.76,'marker',.42)
        g.plate(p+d*10.49-along*10.3,d,Z,5.12,1.2,.28,.31,'bronze',.11)
        for side in (-1,1):
            z=-53.+10.57*side
            a=v(60.,s*87.33,z)
            b=v(79.3,s*79.27,z+.64+side*1.21)
            c=v(91.4,s*71.34,z+2.72+side*.29)
            e=v(111.,s*58.57,z-.28)
            def path(t):
                w=1.-t
                return a*w**3+3*b*t*w*w+3*c*t*t*w+e*t**3
            def point(t,height=0.,width=0.):
                direction=unit(path(t+.001)-path(t-.001))
                n=unit(np.cross(Z,direction))*s
                up=unit(np.cross(direction,n))*s
                # The dry selvedge is raised above the body of the web.
                return path(t)+up*width+n*(height+.26*(width/6.5)**2)
            rows=[]
            for h,r in ((-2.11,-5.73),(-1.71,-6.35),(1.34,-6.39),(1.87,-5.91),
                        (2.06,-4.97),(2.16,0.),(2.06,4.97),(1.87,5.91),
                        (1.34,6.39),(-1.71,6.35),(-2.11,5.73),(-2.11,-5.73)):
                rows.append([point(t,h,r) for t in steps(.0,1.,24)])
            g.grid(rows,['welt','welt','welt','filament','web','web','filament',
                         'welt','welt','welt','welt'],s>0)
            # Fold both cut ends under the metal clevis, including the
            # tucked portion seen from across the opposite cheek.
            for j in (0,-1):
                lid=g.verts([r[j]for r in rows[:-1]])
                g.face(lid if (s>0)==(j==-1)else lid[::-1],'welt')
            if side>0:
                # Crimp enclosing the intersection of the visor and tensioner.
                pos=visor(.717*s,.996)
                tangent=unit(visor(.734*s,.996)-visor(.698*s,.996))
                g.lathe(pos,tangent,[(-6.1,2.07),(-5.61,2.97),(-4.57,3.65),(-2.51,3.86),
                                     (-1.51,3.47),(-.69,3.26),(.43,3.59),
                                     (1.28,3.62),(2.22,3.08),(2.66,2.26)],
                        ['silicone','charcoal','oxide','steel','black chrome','seal','oxide','charcoal','silicone'],28)
                t=.466
                ax=unit(path(t+.001)-path(t-.001))
                nor=unit(np.cross(Z,ax))*s
                q=point(t,2.27,2.91)
                g.plate(q-nor*.53,nor,ax,10.8,10.29,3.13,2.27,'black chrome',.81)
                g.plate(q+nor*2.29,nor,ax,8.52,8.93,.98,1.75,'oxide',.39)
                g.bolt(q+nor*3.32,nor,.74,'titanium',.619)
                g.tube(curve([pos,pos-tangent*2.34-Z*.97,q],4),2.65,'charcoal',12)
            # Two stitched returns and restrained diagonal interlacing.
            for z1 in (-1,1):
                g.tube([point(t,2.02,5.33*z1)for t in steps(.02,.99,17)],.307,'welt',7)
                for j in range(23):
                    t=.045+.04*j
                    g.tube([point(t,2.06,4.97*z1),point(t+.012,2.32,4.94*z1),
                            point(t+.026,2.06,4.97*z1)],.137,'filament',5)
            for j in range(51):
                t=.075+.0172*j
                g.tube([point(t+.029*h,2.198,4.42*h)for h in (-1.,0.,1.)],
                       .112,'warp' if j%2 else 'welt',5)
            for j in range(-4,5):
                g.tube([point(t,2.261+.044*sin(36.*t+j*.92),j*.926)
                        for t in steps(.065,.951,19)],.081,'warp',5)
            for t,w in ((.243,5.21),(.774,4.28)):
                d0=unit(path(t+.001)-path(t-.001))
                n=unit(np.cross(Z,d0))*s
                q=path(t)
                g.plate(q+n*1.93,n,Z,16.5,w,2.21,1.18,'oxide',.55)
                g.plate(q+n*3.9,n,Z,14.13,w*.64,.58,.67,'titanium',.23)
                for z1 in (-7.2,7.2):
                    g.plate(q+n*(-3.3)+Z*z1,n,d0,w,2.1,6.94,.77,'black chrome',.4)
    return g

def suspension():
    g=Mesh('Bayonet sockets and tension releases')
    for s in (-1,1):
        p=v(114.,52.5*s,-58.)
        n=unit(v(.55,.86*s,-.06))
        x,y,_=frame(n,Z)
        # The side bellows overlaps the cup and covers the harness staples.
        g.lathe(p,n,[(-15.,20.),(-9.,22.1),(-4.,22.74),(-1.79,22.84),
                     (-.4,22.19),(.3,21.3),(.5,20.88),(1.23,20.71),
                     (2.98,20.04),(3.87,18.54),(4.09,17.91),(4.09,16.08),
                     (4.63,15.68),(5.47,15.21),(5.52,14.38),(5.13,13.89)],
                ['seal','seal','silicone','soft edge','seal','black chrome','oxide','charcoal',
                 'oxide','titanium','oxide','brushed','steel','oxide','void'],64)
        g.lathe(p,n,[(4.96,13.51),(5.53,13.31),(6.42,12.78),
                     (6.68,11.88),(6.67,11.23),(6.33,10.76),(6.19,10.15)],
                ['seal','charcoal','slate','black chrome','oxide','silicone'],48)
        for i in range(4):
            ang=TAU*i/4+.71
            g.bolt(p+n*4.18+(x*cos(ang)+y*sin(ang))*16.98,n,.638,'steel',ang*1.41)
        # Recessed twist-catch, friction pad and keyed witness on each seat.
        g.lathe(p,n,[(6.06,9.9),(6.81,9.41),(6.9,8.74)],['oxide','titanium'],48)
        g.plate(p+n*6.7,n,x,14.18,5.7,1.92,1.27,'oxide',.56)
        for z in (-4.36,-2.2,0.,2.2,4.36):
            g.plate(p+n*8.41+x*z,n,y,3.9,.81,.53,.32,'steel',.19)
        g.arc(p+n*6.8,n,11.6,1.11,1.39,.366,'marker',9,Z)
        for j in range(-2,3):
            g.arc(p+n*6.73,n,12.,3.12+j*.239,3.19+j*.239,.23,'void',5,Z)
    return g

def perforate(g,p,n,x,y):
    """Stamp a hex-pitch stainless screen. There are no painted dots or caps.
    Each mouth has a chamfer and a recessed cylindrical wall over acoustic felt.
    """
    pitch=2.047
    hole=.73
    cross=np.stack((x,y))
    outer=circle(6,pi/6)@(cross*pitch/sqrt(3.))
    boundary=np.empty((12,3))
    boundary[::2]=outer
    boundary[1::2]=(outer+np.roll(outer,-1,axis=0))*.5
    bore=circle(12,pi/6)@cross
    count=0
    for row in range(-8,9):
        for col in range(-8,9):
            a=(col+.5*(row%2))*pitch
            b=row*pitch*sqrt(3.)*.5
            if a*a+b*b>13.744**2:continue
            loc=p+a*x+b*y
            top=g.verts(loc+boundary)
            lip=g.verts(loc+bore*(hole+.124))
            inner=g.verts(loc+bore*hole-.158*n)
            wall=g.verts(loc+bore*(hole-.046)-.842*n)
            g.side(top,lip,'perforations',False)
            g.side(lip,inner,'cut edge',True)
            g.side(inner,wall,'black chrome',True)
            count+=1
    assert 120<count<185
    # Black acoustic tissue is set back behind the perforated metal.
    g.lathe(p,n,[(-2.06,14.51),(-1.17,14.7)],'void',64)
    for i in range(-19,20):
        off=.677*i
        reach=sqrt(13.73**2-off**2)
        a=p+x*off-n*1.048
        g.tube([a-y*reach,a+y*reach],.071,'felt',4)

def microphone():
    g=Mesh('Speech diaphragm • perforated guard and exhalation valve')
    p=v(149.,0.,-54.)
    x,y,n=frame(v(1.,0.,-.143),Y)
    # Shallow conical body with a bonded shadow seal and a sprung retaining
    # ring. The neck is open to the recessed fabric under the perforated guard.
    g.lathe(p,n,[(-12.1,27.35),(-6.4,28.21),(-3.7,28.29),(-1.1,27.96),
                 (-.11,27.33),(.56,26.59),(.72,25.91),(1.41,25.71),
                 (2.1,25.02),(2.17,24.32),(2.17,21.74),(2.55,21.0),
                 (3.1,20.83),(3.41,20.29),(4.68,20.13),(5.4,19.81),
                 (5.9,19.19),(5.9,18.81),(5.63,18.51),(5.95,18.31),
                 (6.2,17.81),(6.22,17.23),(6.02,16.78),(6.08,16.31),
                 (6.51,15.97),(6.51,14.62),(6.29,14.13),(5.64,13.89),(4.37,13.89)],
            ['seal','seal','soft edge','silicone','black chrome','oxide','charcoal',
             'oxide','titanium','oxide','black chrome','steel','black chrome','slate',
             'oxide','steel','brushed','black chrome','titanium','bronze','titanium',
             'black chrome','void','oxide','steel','black chrome','oxide','void'],96,False)
    # Axial slots are recessed into the sound baffle. Three paired index
    # stripes identify the replaceable membrane at a glance.
    for j in range(8):
        a=TAU*j/8+.121
        offs=x*cos(a)+y*sin(a)
        g.bolt(p+n*2.186+23.17*offs,n,.657,'brushed',.84*j+.3)
        if j%2==0:
            g.arc(p+n*2.19,n,23.13,a+.164,a+.621,.36,'black chrome',14,Y)
            g.arc(p+n*2.18,n,23.79,a+.158,a+.627,.137,'titanium',14,Y)
    for i in range(3):
        ang=TAU*i/3+.71
        for j in (-1,1):
            g.arc(p+n*6.53,n,15.37,ang+.051*j-.021,ang+.051*j+.021,
                  .221,'bronze',4,Y)
    perforate(g,p+n*5.06,n,x,y)
    return g

def demand():
    g=Mesh('Flow regulator • live hose coupling and ferrule')
    for s in (-1,1):
        p=v(136.9,28.*s,-79.)
        x,y,n=frame(v(.83,s*.346,-.515))
        g.lathe(p,n,[(-12.,18.44),(-5.7,20.02),(-2.36,20.16),(.6,19.77),
                     (1.59,19.02),(2.05,18.36),(3.35,18.03),(4.,17.69),
                     (4.37,17.28),(4.61,16.35),(5.19,16.02),(5.87,15.96),
                     (6.22,16.39),(7.51,16.47),(8.02,16.13),(8.39,15.71),
                     (10.04,15.51),(11.57,14.93),(12.19,13.51)],
                ['silicone','seal','soft edge','seal','black chrome','charcoal','oxide',
                 'titanium','brushed','titanium','steel','void','black chrome','oxide',
                 'steel','slate','oxide','silicone'],64)
        if s==1:
            g.lathe(p,n,[(11.8,14.98),(12.94,14.34),(15.94,13.9),
                         (17.28,13.05),(17.79,11.98),(17.79,11.04),(16.24,10.59)],
                    ['seal','charcoal','oxide','titanium','black chrome','void'],52)
            for i in range(-3,4):
                z=i*2.38
                g.plate(p+n*16.3+y*z,n,x,2*sqrt(10.01**2-z*z),1.29,.92,.48,'oxide',.21)
        else:
            # Tube motion starts 21 mm after the mask joint, so the boot
            # extends only across the first two corrugations.
            g.lathe(p,n,[(10.37,15.21),(11.01,16.77),(12.19,17.03),(12.19,17.51),
                         (13.36,17.84),(17.87,17.84),(18.63,17.36),(18.83,16.84),
                         (19.24,16.53),(19.74,17.02),(22.51,17.21),(22.92,16.71),
                         (23.98,16.31),(25.27,16.92),(28.77,16.81),(29.61,16.36),
                         (30.27,16.81),(31.55,16.56),(32.01,15.11)],
                    ['oxide','steel','bronze','titanium','oxide','brushed','steel',
                     'void','oxide','titanium','bronze','silicone','seal','charcoal',
                     'silicone','seal','soft edge','silicone'],64,False)
            for i in range(36):
                rad=TAU*i/36.
                d=x*cos(rad)+y*sin(rad)
                u=x*sin(rad)-y*cos(rad)
                g.tube([p+13.71*n+17.82*d-.48*u,p+17.45*n+17.82*d+.48*u],
                       .302,'titanium',6)
            for i in range(8):
                a=TAU*i/8
                d=x*cos(a)+y*sin(a)
                g.tube([p+25.86*n+d*16.79,p+28.15*n+d*16.83],.517,'seal',8)
            g.arc(p+n*21.18,n,17.29,1.19,2.54,.511,'marker',19)
    return g

def hardware():
    return [f() for f in (crown,visor_hardware,headset,facepiece,
                           straps,suspension,microphone,demand)]

def material(kind):
    import bpy
    tint,metal,rough,height=PALETTE[kind]
    m=bpy.data.materials.new('09 shop   /   '+kind)
    if m.node_tree is None:m.use_nodes=True
    m.diffuse_color=(*tint,1.)
    t=m.node_tree
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p.location=(530,370)
    next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(892,370)
    def node(typ,x,y,label=None):
        a=t.nodes.new('ShaderNode'+typ)
        a.location=(x,y)
        if label:a.label=label
        return a
    def plug(n,i,w):
        if hasattr(w,'node'):t.links.new(w,n.inputs[i])
        else:n.inputs[i].default_value=w
    def noise(uv,scale,detail,x,y,label):
        a=node('TexNoise',x,y,label)
        plug(a,'Vector',uv);plug(a,'Scale',scale);plug(a,'Detail',detail)
        plug(a,'Roughness',.632)
        return a.outputs['Fac']
    def scalar(op,a,b,x,y):
        n=node('Math',x,y)
        n.operation=op;plug(n,0,a);plug(n,1,b)
        return n.outputs[0]
    def remap(q,a,b,low,high,x,y):
        n=node('MapRange',x,y)
        n.clamp=True
        for j,w in enumerate((q,a,b,low,high)):plug(n,j,w)
        return n.outputs[0]
    uv=node('TexCoord',-1650,240).outputs['Object']
    broad=noise(uv,83.7,3.45,-1370,509,'Contact wear')
    grain=noise(uv,1624.,2.41,-1370,-222,'Surface grain')
    fine=noise(uv,512.,3.51,-1370,127,'Oxidation')
    brushed=metal>.5
    fabric=kind in ('web','warp','welt','filament','felt')
    worn=scalar('MULTIPLY',grain,.205,-1075,262)
    specks=scalar('ADD',fine,worn,-874,265)
    mapped=remap(specks,.799,.931,.0,1.,-644,271)
    aged=node('MixRGB',-329,401,'Hand contact')
    aged.blend_type='MIX'
    plug(aged,0,mapped)
    plug(aged,1,(*tint,1.))
    exposed=tuple(min(.75,ch*1.24+.043) for ch in tint) if brushed else tuple(min(.81,ch*1.25+.005) for ch in tint)
    plug(aged,2,(*exposed,1.))
    gain=remap(broad,.258,.735,.718,1.114,-606,674)
    patina=node('MixRGB',-37,506)
    patina.blend_type='MULTIPLY'
    plug(patina,0,1.);plug(patina,1,aged.outputs[0]);plug(patina,2,gain)
    plug(p,'Base Color',patina.outputs[0]);plug(p,'Metallic',metal)
    variance=.119 if brushed else .067
    val=remap(fine,.293,.691,rough-variance,rough+variance,-101,168)
    plug(p,'Roughness',val)
    plug(p,'Specular IOR Level',.413 if brushed else .284)
    if fabric:
        plug(p,'Sheen Weight',.264)
        plug(p,'Sheen Roughness',.68)
    if kind=='marker':
        plug(p,'Coat Weight',.153);plug(p,'Coat Roughness',.407)
    relief=grain
    if fabric or brushed:
        # Fibres and light tool scoring share an uninterrupted physical scale.
        stretch=node('VectorMath',-1340,-638)
        stretch.operation='MULTIPLY'
        plug(stretch,0,uv);plug(stretch,1,(.491,1.89,5.11)if fabric else (2.117,1.38,8.11))
        streak=noise(stretch.outputs[0],788. if fabric else 429.,2.,-1002,-598,'Warp'if fabric else 'Draw marks')
        relief=scalar('ADD',scalar('MULTIPLY',streak,.718,-681,-675),
                      scalar('MULTIPLY',grain,.282,-690,-375),-403,-356)
    bump=node('Bump',78,-124,'Tactile relief')
    plug(bump,'Strength',.439 if fabric else .276)
    plug(bump,'Distance',height*1.e-6)
    plug(bump,'Height',relief)
    plug(p,'Normal',bump.outputs['Normal'])
    return m

def gate(o,detail=True):
    """Hold the originals outside the three cockpit cut windows."""
    if o.animation_data and o.animation_data.action:
        raise RuntimeError('Unexpected animation on static hardware '+o.name)
    def key(f,active):
        o.hide_render=o.hide_viewport=(detail!=active)
        for prop in ('hide_render','hide_viewport'):o.keyframe_insert(data_path=prop,frame=f)
    key(1,False)
    for first,last in WINDOWS:
        key(first-.59,False)
        key(first-.432,True)
        key(last+.432,True)
        key(last+.59,False)
    action=o.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='CONSTANT'

def upgrade(s):
    """Add the pressure rig and gate it to 09's three existing cockpit shots."""
    import bpy
    col=bpy.data.collections.get(COL)
    if col:
        if col.get('Fitted'):return col
        raise RuntimeError('Unfinished pressure rig. Reload the assembly.')
    head=s.objects[HEAD]
    previous=[s.objects[name]for name in REPLACE]
    if any(o.parent!=head or (o.animation_data and o.animation_data.action) for o in previous):
        raise RuntimeError('The source helmet hierarchy changed')
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    mats={}
    facets=0
    for g in hardware():
        a=g.validate()*.001
        me=bpy.data.meshes.new(LABEL+g.name)
        me.from_pydata(a.tolist(),[],g.faces)
        kinds=list(dict.fromkeys(g.materials))
        index={k:i for i,k in enumerate(kinds)}
        for k in kinds:
            if k not in mats:mats[k]=material(k)
            me.materials.append(mats[k])
        me.polygons.foreach_set('material_index',np.asarray([index[k]for k in g.materials],dtype='i'))
        me.polygons.foreach_set('use_smooth',np.asarray(g.smooth,dtype=bool))
        me.update()
        ob=bpy.data.objects.new(LABEL+g.name,me)
        col.objects.link(ob)
        ob.parent=head
        ob['Insert windows']='77–96 • 349–366 • 861–900'
        gate(ob)
        facets+=len(g.faces)
    for ob in previous:gate(ob,False)
    col['Fitted']=True
    s.frame_set(s.frame_current,subframe=s.frame_subframe)
    print('Taro •',len(col.objects),'assemblies,',facets,'new faces,',len(mats),'finishes',flush=True)
    return col

if __name__=='__main__':
    for part in hardware():
        part.validate()
        print(part.name,len(part.points),'vertices and',len(part.faces),'faces')


