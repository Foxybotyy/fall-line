"""Kestrel pressure garment, webbing and suit hardware.
The pilot is indexed to the airframe, not the camera. All dimensions in metres.
The head is controlled by the helmet rig. The port accepts the mask tube at PORT.
"""
import bpy
import math
from math import pi, sin, cos, exp, atan2, sqrt, radians
from mathutils import Vector as V, Matrix
from functools import lru_cache
from ship import (X,Y,Z,Shop,Swatch,clamp,curve,ease,form,lin,TAU,
                  O,R,B,W,D,A,STEEL,M,CH,T,COAL,K,FELT,VOID,BR,RED,
                  VINYL,ALERT,LIME,LED,LIGHT)

PORT=V((3.384,-.102,.801))
PORT_AXIS=V((1,-.121,.315)).normalized()

def cloth(rgb):return Swatch('Ripstop',rgb)
def woven(rgb):return Swatch('Restraint webbing',rgb)
def hide(rgb):return Swatch('Glove leather',rgb)
GOLD=cloth((.551,.172,.026))
GOLD2=cloth((.673,.234,.041))
MARIGOLD=cloth((.73,.38,.067))
UMBER=cloth((.206,.068,.016))
SLATE=cloth((.074,.083,.092))
CARBON=cloth((.023,.032,.041))
RIB=cloth((.021,.022,.028))
PATCH=cloth((.016,.036,.057))
CREAM=cloth((.59,.504,.367))
CORD=woven((.015,.019,.023))
WEB=woven((.064,.061,.052))
BIND=woven((.139,.112,.079))
THREAD=cloth((.205,.171,.122))
PALM=hide((.047,.039,.031))
PAD=hide((.025,.022,.021))
CUFF=hide((.089,.08,.069))

def _fabric(kind):
    """Yarn, ripstop checks, directional webbing and burnished suit hardware."""
    mat=bpy.data.materials.new('Flight suit | '+kind)
    mat.diffuse_color=(.454,.135,.018,1) if kind=='Ripstop' else (.043,.039,.032,1)
    if mat.node_tree is None:mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    def node(s,x,y,label=''):
        n=nt.nodes.new('ShaderNode'+s)
        n.location=(x,y);n.label=label;return n
    def wire(a,n,key=0):
        if isinstance(a,(int,float,tuple)):n.inputs[key].default_value=a
        else:nt.links.new(a,n.inputs[key])
    def noise(p,freq,det,x,y,dist=.082):
        n=node('TexNoise',x,y)
        wire(p,n,'Vector');wire(freq,n,'Scale');wire(det,n,'Detail')
        wire(.592,n,'Roughness');wire(dist,n,'Distortion')
        return n.outputs['Fac']
    def mix(a,b,t,x,y,mode='MIX'):
        r=node('MixRGB',x,y);r.blend_type=mode
        wire(t,r,0);wire(a,r,1);wire(b,r,2)
        return r.outputs[0]
    def mathop(kind,a,b,x,y):
        r=node('Math',x,y);r.operation=kind;wire(a,r,0);wire(b,r,1)
        return r.outputs[0]
    def span(x,lo,hi,a,b,u,v):
        r=node('MapRange',u,v)
        r.clamp=True
        for j,y in enumerate((x,lo,hi,a,b)):wire(y,r,j)
        return r.outputs[0]
    def wave(p,axis,scale,x,y,dist=.141):
        w=node('TexWave',x,y)
        w.wave_type='BANDS';w.bands_direction=axis
        wire(p,w,'Vector');wire(scale,w,'Scale')
        wire(dist,w,'Distortion');wire(1.76,w,'Detail')
        wire(2.613,w,'Detail Scale')
        return w.outputs['Fac']
    def stretch(p,axes,x,y):
        r=node('VectorMath',x,y);r.operation='MULTIPLY'
        wire(p,r,0);wire(axes,r,1)
        return r.outputs[0]
    tint=node('VertexColor',-1944,1299,'Pigment');tint.layer_name='Airframe'
    p=node('TexCoord',-2142,628).outputs['Object']
    bs=node('BsdfPrincipled',1215,437)
    out=node('OutputMaterial',1570,395)
    wire(bs.outputs[0],out,'Surface')
    coat=noise(p,12.83,3.2,-1850,986,.345)
    dust=noise(p,81.1,3.4,-1857,616,.49)
    fuzz=noise(p,589,1.76,-1899,201)
    aged=mix(coat,dust,.466,-1546,956)
    wear=span(aged,.337,.614,.593,1.098,-1258,1255)
    base=mix(tint.outputs[0],wear,1,-970,1230,'MULTIPLY')
    bump=node('Bump',888,-516)
    wire(bump.outputs[0],bs,'Normal')
    leather=kind=='Glove leather'
    web=kind=='Restraint webbing'
    if kind in ('Titanium','Chrome'):
        # Satin nickel with exposed lips, fine brushing and a handful of dings.
        base=mix(tint.outputs[0],base,.671,-698,1376)
        brush=noise(stretch(p,(13.61,.42,4.94),-1784,-320),47.78,1.92,-1485,-331)
        gouge=mathop('ADD',mathop('MULTIPLY',brush,.414,-1110,-412),
                           mathop('MULTIPLY',fuzz,.586,-1123,-113),-875,-141)
        score=mathop('ADD',gouge,mathop('MULTIPLY',tint.outputs[1],.11,-806,241),-583,-134)
        tap=span(score,.66,.747,0,.622,-211,656)
        metal=mix(base,(.61,.585,.531,1),tap,218,847)
        oxide=span(dust,.646,.751,0,.209,-262,342)
        finish=mix(metal,(.139,.067,.019,1),oxide,492,940)
        wire(finish,bs,'Base Color')
        wire(.938,bs,'Metallic')
        wire(span(gouge,.32,.68,.412,.183,428,401),bs,'Roughness')
        if 'Anisotropic IOR Level' in bs.inputs:wire(.176,bs,'Anisotropic IOR Level')
        wire(score,bump,'Height');wire(.155,bump,'Strength');wire(.000186,bump,'Distance')
        return mat
    if leather:
        hide=node('TexVoronoi',-1571,-518)
        hide.feature='DISTANCE_TO_EDGE'
        wire(p,hide,'Vector');wire(516,hide,'Scale')
        grain=span(hide.outputs['Distance'],.001,.098,.163,.82,-1257,-469)
        texture=mix(grain,fuzz,.607,-975,-389)
        key=mix(aged,texture,.32,-752,664)
        tired=span(key,.491,.64,0,.166,-318,650)
        base=mix(base,(.161,.119,.083,1),tired,81,947)
    else:
        # Thread coordinates run along the load path rather than through the
        # buckle, preventing a change of grain across the curved shoulders.
        attr=node('Attribute',-2133,-641,'Loom axis in metres')
        attr.attribute_name='ThreadSpace'
        loom=attr.outputs['Vector']
        warp=wave(loom,'X',139.8 if web else 256.11,-1808,-286,.57)
        weft=wave(loom,'Y',301.14 if web else 272.79,-1808,-685,.53)
        strand=mix(warp,weft,.36 if web else .539,-1459,-416)
        yarn=mix(strand,fuzz,.283 if web else .395,-1208,-316)
        if web:
            # Paired selvage cords along the edge of the woven nylon.
            rail=wave(loom,'Y',58.117,-1717,-1241,.231)
            twill=span(rail,.61,.962,.107,.813,-1329,-922)
            texture=mix(yarn,twill,.251,-928,-582)
        else:
            # Heavier ripstop threads form a 5 mm grid on the pressure shell.
            a=wave(loom,'X',57.12,-1806,-1136,.252)
            b=wave(loom,'Y',58.79,-1806,-1534,.259)
            cross=mathop('MAXIMUM',a,b,-1424,-1268)
            check=span(cross,.821,.986,0,.977,-1183,-1166)
            texture=mix(yarn,check,.136,-858,-591)
        dapple=noise(p,256.28,1.82,-1499,204,.36)
        gap=span(dapple,.203,.342,.658,1,-1193,258)
        cloth=mix(base,gap,1,-565,1021,'MULTIPLY')
        faded=span(dust,.632,.756,0,.36,-496,698)
        base=mix(cloth,(.187,.127,.081,1),faded,-127,1172)
    variation=span(texture,.172,.856,.705 if leather else .653,1.162 if web else 1.083,-311,-184)
    color=mix(base,variation,1,373,1155,'MULTIPLY')
    relief=mix(texture,dust,.213,-215,-703)
    wire(relief,bump,'Height')
    wire(.306 if leather else .305,bump,'Strength')
    wire(.00050 if web else (.00051 if leather else .000318),bump,'Distance')
    wire(color,bs,'Base Color')
    wire(span(aged,.308,.699,.651 if leather else .822,.394 if leather else .525,372,476),bs,'Roughness')
    wire(.28 if leather else .246,bs,'Specular IOR Level')
    wire(.053 if leather else .326,bs,'Sheen Weight')
    wire(.64,bs,'Sheen Roughness')
    wire(color,bs,'Sheen Tint')
    return mat

class Tailor(Shop):
    def __init__(self,ship):
        super().__init__(ship)
        for k in ('Ripstop','Restraint webbing','Glove leather','Titanium','Chrome'):
            self.materials[k]=_fabric(k)
    def geo(self):
        super().geo()
        self.loom={}
    def weft(self,p,txt):
        i=self.v(p)
        self.loom[i]=txt
        return i
    def commit(self,*args,**opts):
        uv=self.loom
        pts=self.vel
        o=super().commit(*args,**opts)
        if not o or not any(m in (self.materials['Ripstop'],self.materials['Restraint webbing']) for m in o.data.materials):return o
        from array import array
        a=o.data.attributes.new('ThreadSpace','FLOAT_VECTOR','POINT')
        packed=array('f')
        for i,(x,y,z) in enumerate(pts):
            packed.extend(uv.get(i,(z+.137*y+.112*x,.68*x-.728*y+.063*z,y*.1)))
        a.data.foreach_set('vector',packed)
        return o
    def wovenface(self,band,off,path,col,reverse):
        rows=[]
        for t in path:
            row=[]
            for q in lin(-1,1,8):
                row.append(self.weft(band(t,q,off),(t*.958,q*.03,.073)))
            rows.append(row)
        self.grid(rows,col,reverse)
    def cord(self,fn,aa,r,c,n=6,closed=False):
        self.cable([fn(a)for a in aa],r,c,n,closed)
    def stripe(self,fn,start,end,width,c,count=35):
        # Flat textile trim follows local curvature.
        self.skin(fn,lin(start,end,count),[-width,0,width],c,True)
    def stitches(self,fn,start,end,d,count,c=THREAD):
        # Thread visible in a tight camera. Avoids painting a line on top of folds.
        for i in range(count):
            a=form(start,end,(i+.121)/count);b=form(start,end,(i+.797)/count)
            self.tube(fn(a),fn(b),d,c,n=4)
    def ring(self,fn,height,r,c,count=36):
        self.cord(lambda phi:fn(height,phi),lin(0,TAU,count)[:-1],r,c,6,True)

class Cut:
    """Oriented tailoring loft. Each station stores coordinate, center, transverse radii."""
    def __init__(self,sections,hint=X,creases=(),wrinkle=.0017,phase=0,power=1):
        self.c=sections;self.hint=hint;self.folds=creases
        self.amount=wrinkle;self.phase=phase;self.power=power
    @lru_cache(3048)
    def frame(self,t):
        a=curve(self.c,t)
        if self.hint==X:return V(a[:3]),X,Y,a[3],a[4]
        head=V(curve(self.c,t+.00032)[:3])-V(curve(self.c,t-.00032)[:3])
        if head.length<.0000001:head=V((0,0,1))
        head.normalize()
        u=(self.hint-self.hint.dot(head)*head).normalized()
        v=head.cross(u)
        return V(a[:3]),u,v,a[3],a[4]
    def __call__(self,t,q,d=0):
        p,u,v,a,b=self.frame(t)
        ph=self.phase;amt=self.amount
        bulge=amt*(.77*sin(7*q+ph+7.6*t)+.58*sin(11*q-13*t)+.57*sin(15*q+17*t+ph)+.34*cos(6*q+111*t))
        for loc,slope,delta,height,theta,bias in self.folds:
            angle=q-theta
            w=(t-loc-slope*cos(angle)-.31*slope*sin(3*q+ph))/delta
            if abs(w)>4:continue
            bulge+=height*(exp(-w*w)-.671*exp(-(w-1.58)**2))*max(0,1-bias+bias*cos(angle))
        if self.hint==X:
            bulge*=.938-.612*ease((t-.712)/.143)
        elif self.amount>.0018:
            bulge*=.454+.379*ease((t-.217)/.161)
            # Lamination beneath the embroidered patch stiffens the sleeve.
            da=math.atan2(sin(q-.543*self.hint.y),cos(q-.543*self.hint.y))
            badge=((t-.211)/.086)**2+(da/.606)**2
            bulge*=.236+.764*ease((badge-.763)/.69)
        r=d+bulge
        co,si=cos(q),sin(q)
        if self.power!=1:
            co=math.copysign(abs(co)**self.power,co);si=math.copysign(abs(si)**self.power,si)
        return p+u*((a+r)*co)+v*((b+r)*si)
    def sew(self,g,c,n=36,m=32,t0=None,t1=None,d=0,cut=True):
        rows=[]
        for t in lin(self.c[0][0] if t0 is None else t0,self.c[-1][0] if t1 is None else t1,n):
            row=[g.v(self(t,a,d)) for a in lin(0,TAU,m)[:-1]]
            if rows:g.bridge(rows[-1],row,c(t) if callable(c) else c,True)
            rows.append(row)
        if cut:
            g.face(rows[0][::-1],c(0) if callable(c) else c)
            g.face(rows[-1],c(1) if callable(c) else c)
    def layer(self,g,t0,t1,start,end,c,off=.002,n=9,m=12):
        g.skin(lambda t,q:self(t,q,off),lin(t0,t1,n),lin(start,end,m),c,True)
    def cord(self,g,t0,t1,a,r,col,off=.002,n=38):
        g.cord(lambda t:self(t,a,off),lin(t0,t1,n),r,col)
    def seam(self,g,t0,t1,a,r,col,off=.001,n=34):
        self.cord(g,t0,t1,a,r,col,off,n)
        g.stitches(lambda t:self(t,a+.031,off+.0003),t0,t1,.00041,n,THREAD)
    def welt(self,g,t,r,c,off=.001,n=42):
        g.ring(lambda h,a:self(h,a,off),t,r,c,n)

# The loaded head contains a moving upper bust. The pressure yoke is fixed
# to the body and sweeps aft at the sides so a turned shoulder can move freely.
# Entries are (elevation, sternum centre, fore/aft and transverse radii, sweep).
BLOCK=[
 (.226,3.240,.138,.164,.000),(.302,3.226,.161,.196,.000),
 (.393,3.208,.137,.164,.000),(.505,3.194,.132,.157,.000),
 (.606,3.180,.144,.184,.000),(.708,3.170,.156,.206,.000),
 (.766,3.160,.153,.225,.000),(.803,3.163,.149,.229,.000),
 (.828,3.161,.148,.229,.000),(.848,3.157,.144,.228,.000),
 (.868,3.154,.131,.228,-.002),(.880,3.153,.121,.225,-.008),
 (.893,3.151,.112,.221,-.021),(.903,3.150,.102,.216,-.034),
 (.914,3.148,.093,.203,-.043),(.924,3.151,.087,.174,-.044),
 (.934,3.156,.084,.146,-.042),(.944,3.163,.082,.125,-.035),
 (.954,3.165,.089,.113,-.016),(.966,3.167,.091,.104,-.005),
 (.982,3.168,.092,.102,-.001),(.995,3.169,.079,.09,.0)]

class Yoke(Cut):
    def __init__(self,folds):
        super().__init__([(z,cx,0,z,rx,ry) for z,cx,rx,ry,h in BLOCK],
                         X,folds,.00161,.63,.92)
    @lru_cache(2048)
    def spec(self,z):return curve(BLOCK,z)
    def __call__(self,t,q,d=0):
        cx,rx,ry,sweep=self.spec(t)
        pw=.92-.15*clamp((t-.729)/.078)
        sn=math.copysign(abs(sin(q))**pw,sin(q))
        cs=math.copysign(abs(cos(q))**pw,cos(q))
        amount=.00144*(.84*sin(7*q+.63+7.6*t)+.58*sin(11*q-13*t)+.42*sin(15*q+17*t+.63)+.311*cos(6*q+111*t))
        for loc,slope,delta,height,theta,bias in self.folds:
            angle=q-theta
            w=(t-loc-slope*cos(angle)-.31*slope*sin(3*q+.63))/delta
            if abs(w)>4:continue
            amount+=height*(exp(-w*w)-.68*exp(-(w-1.41)**2))*max(0,1-bias+bias*cos(angle))
        # Two pairs of shallow radiating creases under each tensioned strap.
        if .677<t<.888:
            for side in (-1,1):
                a=q-.788*side
                for centre,k,h in [(.754,.039,.0044),(.775,.039,.00235),(.819,-.028,.0033),(.858,-.019,.0025)]:
                    u=(t-centre-k*sin(2*a*side))/.0061
                    amount+=h*(exp(-u*u)-.44*exp(-(u-1.62)**2))*max(0,cos(a))**5
        amount*=1-.62*ease((t-.761)/.124)
        amount+=.0012*max(0,cos(2*q))*.86*exp(-((t-.832)/.078)**2)*sin(q*41+t*35)
        return V((cx+sweep*sn*sn+(rx+amount+d)*cs,(ry+amount+d)*sn,t))

def _throat(g,core):
    # A contoured gasket is sewn into the suit surface. Following the same
    # yoke eliminates the former lower ring that cut through the storm flap.
    def seal(p,a,d=0):
        rise=.866+.076*sin(a)**2/(.23+.77*sin(a)**2)+.012*(1-cos(a))
        z=rise+(.985-rise)*p
        return core(z,a,d+.0014)
    def wel(p,r,c,d):
        g.cord(lambda a:seal(p,a,d),lin(0,TAU,128)[:-1],r,c,8,True)
    def field(lo,hi,d,c,n):
        g.skin(lambda p,a:seal(p,a,d),lin(lo,hi,n),lin(0,TAU,128),c,False)
    field(-.137,.99,.001,PAD,45)
    field(-.143,-.065,.0021,RIB,4)
    field(-.072,.022,.0034,SLATE,5)
    wel(-.143,.0017,CARBON,.002)
    wel(-.036,.001,W*.63,.0035)
    wel(.012,.0041,K,.0044)
    wel(.055,.00167,T,.0051)
    wel(.081,.0021,PAD,.0036)
    g.stitches(lambda a:seal(-.109,a,.00334),0,TAU,.00049,236,BIND)
    # Flexible folded bellows. Their profile contracts as it rounds the
    # shoulder and spreads gradually across the sternum.
    def corrugation(p,a):
        recess=.001+(.0053-.0011*sin(a)**2)*(.5+.5*cos(18*pi*p))**.58
        return seal(p,a,.0025+recess)
    g.skin(corrugation,lin(.083,.997,86),lin(0,TAU,110),PAD,False)
    wel(.941,.00267,COAL,.0043)
    wel(.992,.00291,PAD,.0033)
    g.commit('Suit | Pressure collar and flexible annular seal')

def _torso(g):
    folds=[(.381,.014,.011,.008,-.48,.31),(.424,.025,.012,.008,.62,.548),
           (.489,.048,.021,.009,3.3,.31),(.535,-.035,.014,.011,-1.441,.591),
           (.592,.037,.014,.009,-1.161,.667),(.609,.071,.011,.012,1.292,.663),
           (.682,-.062,.016,.006,.218,.31),(.742,.024,.013,.007,-.441,.534),
           (.805,.018,.008,.006,-.76,.49),(.834,-.021,.008,.005,.327,.34)]
    core=Yoke(folds)
    core.sew(g,lambda t:PAD if t>.961 else GOLD,152,94)
    for s in (-1,1):
        core.layer(g,.405,.763,s*.872,s*1.47,SLATE,.0021,43,14)
        core.seam(g,.43,.74,s*.873,.0022,CARBON)
        core.layer(g,.665,.733,.24*s,.528*s,GOLD2,.0022,15,13)
        core.cord(g,.451,.844,s*.091,.0026,UMBER,.0015,80)
        g.stitches(lambda z:core(z,s*.127,.0013),.451,.844,.00043,98,MARIGOLD)
    core.layer(g,.383,.842,-.059,.059,RIB,.0026,113,7)
    for a in (-.036,.036):core.cord(g,.389,.843,a,.00123,CORD,.004,124)
    for j,z in enumerate(lin(.412,.836,65)):
        pt=core(z,.0,.0076)
        g.box(pt,(.0043,.016,.0036),BR if j%3==0 else T,corner=.0007)
    g.commit('Suit | Ripstop chest, storm flap and toothed closure')
    _throat(g,core)
    return core

def _gasport(g):
    # Connector mouth terminates at PORT, hose constructed independently with the mask.
    axis=PORT_AXIS
    normalY=(Y-axis.dot(Y)*axis).normalized()
    basis=Matrix((axis,normalY,axis.cross(normalY))).transposed()
    g.lathe(PORT,axis,[(-.129,.061),(-.077,.056),(-.074,.055),(-.063,.055),(-.062,.048),
                     (-.051,.047),(-.046,.042),(-.042,.041),(-.039,.041),(-.033,.04),
                     (-.029,.036),(-.026,.035),(-.014,.034),(-.012,.032),(-.004,.032),(0,.03),(0,.025),(-.023,.023)],
            [FELT,K,COAL,BR,K,COAL,STEEL,D,R,COAL,BR,M,STEEL,CH,M,K,K],80,flat=(2,3,7,11,15,16))
    # The collar is an elastomer-backed split ring. The hose mating face
    # and the original PORT location are unchanged.
    g.lathe(PORT,axis,[(-.080,.057),(-.071,.058),(-.0638,.057),(-.0619,.055),
        (-.0619,.049),(-.0615,.048)], [PAD,COAL,STEEL,M,COAL],76)
    for k in range(8):
        a=TAU*(k+.31)/8
        d=basis@V((0,sin(a),cos(a)))
        _stud(g,PORT-axis*.0619+d*.0521,axis,.0031)
    g.lathe(PORT,axis,[(-.047,.042),(-.0458,.043),(-.043,.043),(-.041,.042)],
        [T,COAL,T],64)
    for k in range(20):
        t=TAU*(k+.5)/20
        d=basis@V((0,sin(t),cos(t)))
        g.box(PORT-axis*.0207+d*.0345,(.0121,.0032,.0029),M,basis@Matrix.Rotation(-t,3,'X'),.00067)
    for k in range(4):
        t=TAU*(k+.157)/4
        d=basis@V((0,sin(t),cos(t)))
        g.box(PORT-axis*.039+d*.0408,(.011,.0032,.0014),W,basis@Matrix.Rotation(-t,3,'X'),.00051)
    for off,r,h,c in [(-.054,.0478,.00113,CORD),(-.058,.048,.00109,FELT),(-.016,.035,.00086,STEEL),(-.011,.032,.00072,COAL)]:
        g.cord(lambda a:PORT+axis*off+(basis@V((0,sin(a),cos(a))))*r,lin(0,TAU,70)[:-1],h,c,7,True)
    g.commit('Suit | Locking oxygen inlet',bevel=.00033,segments=1)



class Band:
    """A flat web belt cross section with a gentle crown and rounded stitched edges."""
    def __init__(self,points,ref=Y):
        self.ctrl=points
        self.axis=ref
    @lru_cache(2048)
    def frame(self,t):
        p=curve(self.ctrl,t)
        c=V(p[:3])
        x=(V(curve(self.ctrl,t+.00025)[:3])-V(curve(self.ctrl,t-.00025)[:3])).normalized()
        y=(self.axis-self.axis.dot(x)*x).normalized()
        z=x.cross(y)
        return c,Matrix((x,y,z)).transposed(),p[3]
    def __call__(self,t,q,off=0):
        c,m,w=self.frame(t)
        return c+m@V((0,q*w,off+.0014*(1-q*q)))
    def sew(self,g,col,offset=.0,lo=0,hi=1,stitch=True,N=41,depth=.0046):
        path=lin(lo,hi,N)
        for off,reverse in [(offset,False),(offset-depth,True)]:
            g.wovenface(self,off,path,col,reverse)
        for side in (-1,1):
            g.skin(lambda t,h:self(t,side,h),path,[offset-depth,offset],col,side>0)
            g.cord(lambda t:self(t,side,offset-.0011),path,.00159,CORD,6)
            if stitch:
                g.cord(lambda t:self(t,side*.807,offset+.00027),path,.000622,BIND,5)
                g.stitches(lambda t:self(t,side*.742,offset+.00053),lo,hi,.00042,max(8,int((hi-lo)*221)),THREAD)
    def buckle(self,g,t,w=.036,bright=False):
        center,r,_=self.frame(t)
        def local(x,y,z):
            return center+r@V((x,y,z))
        # Drop-forged frame, radiused corners and hammered bright chamfers.
        def outline(rx,ry,rad,z,wear):
            points=[]
            for j in range(4):
                signx=(1,-1,-1,1)[j]
                signy=(1,1,-1,-1)[j]
                for a in lin(pi*.5*j,pi*.5*(j+1),6):
                    points.append(g.v(local((rx-rad)*signx+rad*cos(a),
                                            (ry-rad)*signy+rad*sin(a),z),wear))
            return points
        rings=[(.027,w+.006,.007,-.007,.44),(.029,w+.008,.008,-.005,.83),
              (.0291,w+.008,.008,.010,.21),(.0287,w+.0077,.0077,.0118,.77),
              (.0272,w+.0062,.0061,.0131,.88),(.0214,w-.0002,.0035,.0131,.08),
              (.0198,w-.0015,.0029,.0117,.73),(.0194,w-.0017,.0025,.0097,.28),
              (.0194,w-.0017,.0025,-.0046,.08),(.0204,w-.0004,.0032,-.007,.69)]
        rows=[outline(*p) for p in rings]
        for j,a in enumerate(rows):
            material=[T,M,STEEL,STEEL,M if bright else BR,STEEL,M,T,T,COAL][j]
            g.bridge(a,rows[(j+1)%len(rows)],material,j not in (1,4,7,9))
        # Fabric goes over the central spring bar and folds back into the slot.
        g.lathe(local(0,0,.0061),r@Y,[(-w-.007,.004),(-w+.002,.0057),
                 (w-.002,.0057),(w+.007,.004)],T,16)
        def wrap(u,q,off=0):
            return local(.0146*sin(u),q*(w-.0017),.0051+.0095*cos(u)+off)
        g.skin(lambda u,q:wrap(u,q),lin(-1.32,1.32,20),lin(-1,1,8),WEB*.93)
        for side in (-1,1):
            g.cord(lambda u:wrap(u,side,.0002),lin(-1.32,1.32,20),.00084,CORD,6)
            g.stitches(lambda q:wrap(side*.496,q,.00034),-.91,.91,.00047,15,BIND)
            p=local(0,side*(w+.0032),.0129)
            _stud(g,p,r@Z,.0034)
            g.lathe(local(0,side*(w+.0079),.006),r@Y*side,
                    [(-.0011,.004),(.0006,.004),(.0015,.0036),(.0015,.00176)],
                    [T,STEEL,M],20)
        if bright:
            for k in range(6):
                g.box(local(-.0242,(k-2.5)*.0052,.01321),(.00172,.00106,.00024),T,r)
            for k in (-1,1):
                g.box(local(.0241,k*.0195,.01327),(.00251,.006,.00034),R,r,.00031)

def _stud(g,p,axis,r):
    # Internal hex drive, rolled head and oxidized counterbore.
    g.lathe(p,axis,[(-r*.345,r),(.00024,r),(.00095,r*.81),(.00104,r*.69),
                    (.00104,r*.48),(.0009,r*.389)],[COAL,M,STEEL,STEEL,T],20,flat=(3,))
    g.lathe(p,axis,[(.0009,r*.409),(.00116,r*.339)],VOID,6)

class Loaded(Band):
    """Rolled-edge keeper follows shoulder abduction and twists down the chest."""
    def __init__(self,points,s):
        super().__init__(points)
        self.side=s
    @lru_cache(1600)
    def frame(self,t):
        c,m,w=super().frame(t)
        x=m@X
        side=self.side
        ease_in=ease((t-.012)/.124)
        across=(.42+.172*ease((t-.299)/.099))*(1-ease((t-.465)/.264))
        y=V((-side*across*ease_in,1,-side*(.34+.09*ease((t-.195)/.076))*ease_in*(1-ease((t-.35)/.19))))
        y=(y-y.dot(x)*x).normalized()
        z=x.cross(y)
        return c,Matrix((x,y,z)).transposed(),w
    def __call__(self,t,q,off=0):
        c,m,w=self.frame(t)
        strain=(.00061*sin(t*76+self.side*1.8+q)+.00019*sin(t*146+q*2.36))*q*q
        return c+m@V((0,q*w,off+.00172*(1-q*q)+strain))

def _backer(g,belt,side):
    # Thin rounded load spreader behind the webbing, with closed bound edges.
    points=[(t,x,y,z,w+.0104)for t,x,y,z,w in belt.ctrl]
    pad=Loaded(points,side)
    path=lin(.052,.68,68)
    sections=[(-.88,-.027),(-.964,-.0259),(-1.,-.0231),(-1.,-.013),(-.968,-.009),
              (-.91,-.0075),(-.78,-.0066),(-.5,-.0061),(0,-.0059),(.5,-.0061),(.78,-.0066),
              (.91,-.0075),(.968,-.009),(1.,-.013),(1.,-.0231),(.964,-.0259),(.88,-.027)]
    rows=[[g.v(pad(t,q,h)) for q,h in sections] for t in path]
    for a,b in zip(rows,rows[1:]):g.bridge(a,b,PAD,True,True)
    g.face(rows[0],PAD);g.face(rows[-1][::-1],PAD)
    for k in (-1,1):
        g.cord(lambda t:pad(t,.945*k,-.0079),path,.00152,CORD,7)
        g.cord(lambda t:pad(t,.998*k,-.0181),path,.0015,CARBON,7)
        g.stitches(lambda t:pad(t,.86*k,-.0065),.058,.67,.00042,128,BIND)
        g.stitches(lambda t:pad(t,.998*k,-.0135),.058,.67,.00041,144,THREAD)

def _webpoints(s):
    return [(0,2.984,.211*s,.925,.03),(.029,3.011,.203*s,.921,.03),
           (.072,3.045,.188*s,.931,.03),(.128,3.081,.176*s,.942,.03),
           (.213,3.127,.173*s,.941,.03),(.269,3.186,.174*s,.932,.03),
           (.327,3.237,.18*s,.908,.03),(.384,3.273,.186*s,.866,.03),
           (.441,3.291,.187*s,.809,.03),(.499,3.307,.174*s,.755,.03),
           (.574,3.331,.148*s,.686,.03),(.639,3.347,.13*s,.625,.03),
           (.706,3.352,.113*s,.564,.03),(.824,3.366,.082*s,.479,.029),
           (.936,3.388,.047*s,.424,.029),(1,3.389,.01*s,.396,.027)]

def _keeper(g,belt,t,reinforced):
    # Folded loop with a captive edge, twin needle lines, and a short return.
    start,end=t-.011,t+.011
    off=.0101 if reinforced else .006
    width=1.13
    def loop(u,q,h=0):
        return belt(u,q,off+.002*max(0,1-q*q)-.0016*q*q+h)
    g.skin(lambda u,q:loop(u,q),lin(start,end,8),lin(-width,width,18),BIND)
    for k in (-1,1):
        a=t+.011*k
        g.skin(lambda q,d:loop(a,q,d),lin(-width,width,18),[-.0104,0],CORD,k<0)
        g.skin(lambda u,d:loop(u,width*k,d),lin(start,end,8),[-.0104,0],CORD,k<0)
        g.cord(lambda q:loop(a,q),lin(-width,width,18),.00083,CORD,6)
        g.stitches(lambda q:loop(t+k*.0081,q,.00044),-1.03,1.03,.00048,21,THREAD)
        g.cord(lambda u:loop(u,width*k),lin(start,end,8),.00104,PAD,7)
    g.skin(lambda u,q:loop(u,q,.00052),lin(t-.005,t+.005,4),lin(-.9,.9,10),WEB)
    for k in (-1,1):
        g.stitches(lambda q:loop(t+.0032*k,q,.001),-.86,.86,.000424,18,BIND)
    g.box(loop(t,.0,.0013),(.0044,.019,.00129),D,belt.frame(t)[1],.00087)

def _bartack(g,belt,lo,hi):
    # Double box-X stitch over the return transmits the load to the backer.
    for sign in (-1,1):
        for a in (.742,.821):
            g.stitches(lambda k:belt(k,sign*a,.00757),lo-.001,hi+.001,.00046,26,THREAD)
        for t in (lo,hi):
            g.stitches(lambda q:belt(t,q,.00772),0,sign*.819,.00057,9,THREAD)
        g.stitches(lambda k:belt(k,sign*form(-.742,.742,(k-lo)/(hi-lo)),.00785),lo,hi,.00058,30,BIND*1.49)
    for t in [lo-.0033,hi+.0033]:
        g.stitches(lambda q:belt(t,q,.00767),-.814,.814,.00047,19,THREAD)

def _index(g,belt,t):
    p,r,_=belt.frame(t)
    def local(x,y,h):return p+r@V((x,y,h))
    g.box(local(0,0,.003),(.014,.066,.012),PAD,r,.00273)
    g.box(local(0,0,.0095),(.011,.063,.0038),COAL,r,.00241)
    g.box(local(0,0,.0116),(.0085,.047,.0013),BR,r,.0015)
    for j in (-1,1):
        _stud(g,local(0,j*.0268,.0113),r@Z,.0026)
    for k in range(7):
        g.box(local(.00014,(k-3)*.00445,.01237),(.0055,.00152,.00039),T,r,.00038)


def _harness(g,core):
    # Shoulder wrap, yoke, adjustable straps and lap belt run to a rotary latch.
    for s in (-1,1):
        belt=Loaded(_webpoints(s),s)
        _backer(g,belt,s)
        belt.sew(g,WEB,N=86)
        belt.sew(g,WEB*.854,.0071,.306,.575,True,38)
        for t in (.307,.62):_keeper(g,belt,t,abs(t-.307)<.01)
        _bartack(g,belt,.331,.406)
        _bartack(g,belt,.488,.54)
        belt.buckle(g,.448,.031,True)
        belt.buckle(g,.803,.031,False)
        for t in (.188,.716):_index(g,belt,t)
        lower=Band([(0,3.035,s*.191,.363,.029),(.246,3.143,s*.207,.352,.033),
                    (.513,3.302,s*.187,.36,.036),(.74,3.373,s*.124,.386,.031),
                    (1,3.389,0,.401,.03)],Z*(-s))
        lower.sew(g,CORD,N=31)
        lower.buckle(g,.622,.035,True)
        p,r,w=belt.frame(.912)
        g.box(p+r@Z*.006,(.084,.052,.015),COAL,r,.003)
        g.box(p+r@Z*.014,(.051,.022,.003),T,r,.004)
        # High sternum buckle replaces a loose strap end.
        p,r,w=belt.frame(.56)
        g.box(p+r@Z*.01,(.02,.056,.008),D,r,.004)
        g.box(p+r@Z*.014,(.009,.049,.003),R,r,.004)
    # The cast bevels are modelled above. A mesh-wide modifier here would
    # round every thread end and add half a million subpixel triangles.
    g.commit('Harness | Textile yoke, shoulder webbing and steel adjusters')
    p=V((3.39,0,.399))
    g.lathe(p,X,[(-.033,.064),(-.018,.071),(.002,.071),(.01,.067),(.014,.049),(.019,.045),(.029,.041),(.031,.035)],
            [PAD,COAL,M,BR,D,R,RED],42)
    for q in lin(0,TAU,6)[:-1]:
        g.button(p+V((.014,.055*sin(q),.055*cos(q))),X,.0043,STEEL)
    g.box(p+X*.032,(.008,.052,.014),W,(.49,0,0),.002)
    # Brushed zipper slider at chest center and textile pull.
    c=core(.799,0,.012)
    g.box(c,(.009,.023,.029),M,corner=.003)
    # The slider locks over the upper teeth. Tapes run through a metal loop.
    for side in (-1,1):
        p=c+V((.0058,side*.0072,.0))
        g.tube(p,p+V((.0044,0,0)),.00231,T,n=14)
        _stud(g,p+V((.00462,0,0)),X,.00218)
    g.tube(c+V((.0097,-.009,.001)),c+V((.0097,.009,.001)),.00211,STEEL,n=16)
    g.box(c+V((.0094,0,-.021)),(.0045,.0143,.042),CORD,(.0,.062,0),.00151)
    g.box(c+V((.0103,0,-.0315)),(.0053,.0159,.015),BIND,(.021,.036,0),.00113)
    for j in (-1,1):
        g.stitches(lambda z:c+V((.0131,j*.005,z)),-.037,-.027,.00037,4,THREAD)
    g.box(c+V((.01315,0,-.0333)),(.0012,.01,.0049),UMBER,corner=.0004)
    g.commit('Harness | Rotary release and pressure zip',bevel=.001,segments=1)

def _badge(g,arm,s):
    # A machine-embroidered canyon peak and beacon on the shoulder patch.
    def badge(u,v,d):
        return arm(.211-v*.071,.543*s+.481*u*s+.032*v,d)
    def medal(r,c,ht):
        def f(a,k):return badge(k*r*cos(a),k*r*sin(a),ht)
        g.skin(f,lin(0,TAU,54),lin(.002,1,11),c)
    medal(1.05,CORD,.0038);medal(.977,BIND,.0043);medal(.934,PATCH,.0048)
    g.cord(lambda a:badge(1.041*cos(a),1.041*sin(a),.0045),lin(0,TAU,40)[:-1],.0013,SLATE,6,True)
    g.stitches(lambda a:badge(.973*cos(a),.973*sin(a),.0055),0,TAU,.00057,61,MARIGOLD)
    for k in range(3):
        a=-.23+.23*k
        g.skin(lambda x,y:badge(a+x,.65+y,.0057),[-.056,.056],[-.051,.051],CREAM)
    g.skin(lambda a,k:badge(-.257+.315*k*cos(a),.121+.315*k*sin(a),.006),
           lin(0,TAU,32),lin(.002,1,6),GOLD2)
    def slope(a,b,c):
        for i in range(len(a)-1):
            x0,z0=a[i];x1,z1=a[i+1]
            def f(u,v):
                return badge(form(x0,x1,u),form(form(z0,z1,u),-.374,v),b)
            g.skin(f,lin(0,1,7),lin(0,1,7),c)
    slope([(-.743,-.364),(-.375,.108),(-.086,-.161),(.179,.381),(.749,-.372)],.007,CREAM)
    slope([(-.641,-.368),(-.372,-.006),(-.079,-.337),(.171,.223),(.606,-.364)],.0074,SLATE)
    g.skin(lambda x,y:badge(x,y,.0078),[-.298,.298],[-.567,-.512],MARIGOLD)
    g.commit('Suit | '+('Port' if s>0 else 'Starboard')+' shoulder badge')



class Sleeve(Cut):
    # The padded cap spans the moving shoulder volume under the seat belt.
    # Below the yoke the arm follows the original stations and grip pose.
    @lru_cache(600)
    def frame(self,t):
        c,x,y,a,b=super().frame(t)
        if t>.139:return c,x,y,a,b
        s=self.hint.y
        k=ease((t-.053)/.086)
        p=curve([(0,3.119,.171,.919,.016,.055),(.024,3.124,.176,.912,.048,.076),
                 (.045,3.131,.187,.895,.072,.094),(.065,3.141,.194,.874,.086,.105),
                 (.085,3.151,.204,.850,.088,.103),(.102,3.157,.209,.828,.093,.101),
                 (.139,3.160,.216,.789,.092,.096)],t)
        k2=ease((t-.081)/.058)
        u=(s*Y).lerp(x,k).normalized()
        v=(s*X).lerp(y,k)
        v=(v-u*v.dot(u)).normalized()
        return V((p[0],p[1]*s,p[2])).lerp(c,k2),u,v,form(p[3],a,k2),form(p[4],b,k2)
    def __call__(self,t,q,d=0):
        if t<.32:
            a=q*self.hint.y
            for v,k,h in [(.071,.009,.0017),(.118,-.027,.0024),(.291,-.038,.0019)]:
                w=(t-v-k*sin(2*a+.88))/.0087
                d+=h*(exp(-w*w)-.68*exp(-(w-1.6)**2))*(.73+.27*cos(2*a))
        return super().__call__(t,q,d)

    def sew(self,g,c,n=36,m=32,t0=None,t1=None,d=0,cut=True):
        # Drape the grid along the arm. The only texture seam is concealed
        # inside the elbow. Equal lengths of cloth span the moving folds.
        rows=[]
        path=0.
        for t in lin(self.c[0][0] if t0 is None else t0,self.c[-1][0] if t1 is None else t1,n):
            centre=self.frame(t)[0]
            if rows:path+=(centre-previous).length
            previous=centre
            row=[g.weft(self(t,a,d),(path+.31,.0837*a,.143)) for a in lin(-pi,pi,m)]
            if rows:g.bridge(rows[-1],row,c(t) if callable(c) else c,True,False,False)
            rows.append(row)
        if cut:
            g.face(rows[0][-2::-1],c(0) if callable(c) else c)
            g.face(rows[-1][:-1],c(1) if callable(c) else c)

def _shoulder_loop(g,arm,s):
    # Sewn equipment retainer, bound edges and the small quarter-turn snap.
    def loc(u,v,h=0):
        t=.0575+.00845*v+.00192*u
        a=s*(.788+.341*u)
        slack=.00166*(1-u*u)**2
        return arm(t,a,h+.00261+slack)
    uu=lin(-1,1,22)
    vv=lin(-1,1,6)
    g.skin(lambda u,v:loc(u,v,-.00136),uu,vv,CORD)
    g.skin(lambda u,v:loc(u,v,.00016),uu,vv,WEB)
    for k in (-1,1):
        g.skin(lambda u,h:loc(u,k,h),uu,[-.00245,.00022],CORD)
        g.skin(lambda v,h:loc(k,v,h),vv,[-.00245,.00022],CORD)
        g.cord(lambda u:loc(u,k,.00026),uu,.00064,CORD,6)
        g.cord(lambda v:loc(k,v,.00024),vv,.00076,CARBON,7)
        g.stitches(lambda u:loc(u,k*.732,.00064),-.94,.94,.000393,18,THREAD)
    g.skin(lambda u,v:loc(u,v,.00044),lin(.24,.48,5),vv,UMBER)
    g.skin(lambda u,v:loc(u,v,.00081),lin(.28,.408,4),vv,GOLD2)
    p=loc(-.664,0,.00073)
    axis=(loc(-.664,0,.0028)-p).normalized()
    g.lathe(p,axis,[(-.00054,.005),(.00064,.005),(.00132,.004),(.00147,.0034)],
            [CORD,T,COAL],20)
    _stud(g,p+axis*.00126,axis,.00214)

def _arm(g,s):
    name='Right' if s<0 else 'Left'
    # The sleeve follows the elbow bend. Diagonal, paired peaks compress
    # on the inside of each joint and relax on the stretched outer edge.
    arm_data=[(0,3.156,.173*s,.847,.045,.057),(.063,3.156,.195*s,.832,.072,.081),
        (.139,3.16,.216*s,.789,.092,.096),(.214,3.167,.228*s,.742,.091,.092),
        (.303,3.178,.242*s,.691,.082,.084),(.418,3.195,.254*s,.622,.072,.083),
        (.503,3.216,.266*s,.552,.072,.079),(.552,3.239,.266*s,.519,.071,.071),
        (.58,3.267,.268*s,.502,.069,.068),(.617,3.304,.271*s,.5,.069,.065),
        (.695,3.357,.274*s,.517,.079,.072),(.776,3.402,.265*s,.544,.071,.068),
        (.895,3.478,.254*s,.597,.052,.054),(1,3.519,.249*s,.621,.046,.048)]
    creases=[(.161,.027,.019,.006,.471*s,.449),(.211,.045,.019,.009,.89*s,.726),
             (.26,-.037,.017,.006,-.54*s,.61),(.323,.056,.021,.008,2.22*s,.47),
             (.364,.061,.015,.008,-.18*s,.62),(.394,-.036,.014,.006,.241*s,.66),
             (.433,.051,.014,.008,1.744*s,.52),(.477,-.018,.013,.01,1.31*s,.45),
             (.507,.009,.016,.008,.68*s,.335),(.558,.004,.013,.005,1.14*s,.59),
             (.632,.003,.017,.007,1.363*s,.443),(.697,-.031,.022,.009,.817*s,.412),
             (.741,.019,.011,.006,.144*s,.687),(.794,-.036,.021,.009,-.372*s,.573),
             (.812,.038,.016,.007,1.426*s,.68),(.864,.022,.017,.008,.095*s,.31)]
    arm=Sleeve(arm_data,Y*s,creases,.0019,.552*s)
    def sleeve_dye(t):
        if t<.083:return SLATE
        if .321<=t<.348:return CREAM*.784
        if .348<=t<=.392:return CARBON
        return GOLD
    arm.sew(g,sleeve_dye,176,62)
    # Shoulder yoke piping, offset high-visibility strip and hook tape.
    arm.welt(g,.083,.00231,CARBON,.0031,75)
    arm.welt(g,.078,.00129,SLATE,.00165,73)
    for tt,col in [(.078,BIND),(.089,UMBER)]:
        g.stitches(lambda a:arm(tt,a,.00151),0,TAU,.000443,143,col)
    for a in [.374*s,1.211*s,-.535*s]:
        arm.cord(g,.002,.0818,a,.00124,CARBON,.00136,24)
        g.stitches(lambda t:arm(t,a+.048,.00137),.016,.079,.000467,28,THREAD)
        g.stitches(lambda t:arm(t,a-.048,.00137),.016,.079,.000423,28,BIND)
    _shoulder_loop(g,arm,s)
    arm.welt(g,.348,.00167,CORD,.002)
    for t in (.324,.344,.389):
        g.stitches(lambda a:arm(t,a,.00108),0,TAU,.000434,133,THREAD)
    arm.seam(g,.086,.505,1.681*s,.002,UMBER,.002,68)
    arm.seam(g,.076,.501,-.545*s,.0015,UMBER,.0021)
    arm.layer(g,.412,.662,-1.997*s,.592*s,SLATE,.00293,38,25)
    arm.cord(g,.411,.67,.59*s,.0021,PAD,.0031)
    arm.cord(g,.411,.666,-1.984*s,.0021,PAD,.0031)
    for u in [.497,.536,.578,.617]:
        arm.layer(g,u-.008,u+.007,-1.797*s,.432*s,CUFF,.0054,3,18)
    # Lower sleeve, narrow utility pocket facing the outside and shaped wrist.
    arm.layer(g,.687,.828,-.571*s,.41*s,UMBER,.0028,21,13)
    arm.layer(g,.696,.822,-.527*s,.376*s,GOLD2,.0055,21,13)
    arm.seam(g,.7,.82,-.482*s,.0016,BIND,.0059,14)
    arm.cord(g,.7,.82,.327*s,.0018,BIND,.0054,15)
    arm.seam(g,.666,.883,-1.55*s,.0022,UMBER,.0017,31)
    arm.layer(g,.857,.972,0,TAU,PAD,.0028,14,32)
    for h,col,r in [(.852,PALM,.0026),(.87,BR,.0021),(.92,CARBON,.0021),(.956,T,.0033),(.969,COAL,.0016)]:
        arm.welt(g,h,r,col,.0048,32)
    arm.layer(g,.893,.938,0,TAU,WEB,.0041,6,36)
    g.commit('Suit | '+name+' pressure sleeve and elbow guards')
    _badge(g,arm,s)
    return arm

def _glove(g,s):
    name='Right' if s<0 else 'Left'
    center=V((3.58,s*.227,.664))
    # Palm sits between the cuff and grip cylinder. Outer bulge is the
    # metacarpal pad; the curled fingers meet on the inside of the grip.
    hand=Cut([(0,3.481,.257*s,.6,.044,.041),(.24,3.516,.262*s,.623,.041,.045),
              (.48,3.544,.266*s,.649,.033,.056),(.753,3.567,.273*s,.665,.024,.052),
              (1,3.592,.27*s,.672,.019,.039)],Y*s,(),.00085,.4,.802)
    hand.sew(g,PALM,18,24)
    hand.layer(g,.232,.912,-.955*s,.928*s,PAD,.00212,12,9)
    hand.seam(g,.231,.853,.956*s,.0014,CUFF,.002,12)
    hand.cord(g,.232,.858,-.941*s,.0014,CUFF,.0021,12)
    hand.layer(g,.335,.752,-.696*s,.731*s,SLATE,.004,12,8)
    # Grip axis is +Z, with all four fingers glued to the hardware through
    # the roll. Each finger has independently tapered segments and endpoint.
    for j,(z,r,reach) in enumerate([(.701,.0131,1.005),(.676,.01355,1.026),(.652,.01263,.992),(.631,.01116,.891)]):
        stations=[]
        for t,k,q,h in [(0,-.509,.999,.001),(.247,.087,1.059,.003),(.426,.693,1.088,.002),
                        (.608,1.557,1.044,-.002),(.792,2.407,.99,-.0032),(.925,2.951,.944,-.0019),
                        (.969,3.036,.76,-.002),(1,3.16,.3,-.003)]:
            a=q*r
            ang=reach*k
            rad=.03+a*.819
            stations.append((t,center.x+rad*sin(ang),center.y+s*rad*cos(ang),z+h,a,a*.963))
        finger=Cut(stations,Z,(),.00021,j*.443,.868)
        finger.sew(g,PALM,23,14)
        finger.layer(g,.175,.421,-1.9,1.9,CUFF,.001,8,9)
        for t in (.415,.63,.829):finger.welt(g,t,.0014,PAD,.0004,14)
        finger.cord(g,.146,.923,-.227,.00084,PAD,.0008,19)
        finger.cord(g,.148,.828,-2.927,.00076,PAD,.0003,17)
    # Opposing thumb crosses the inboard face to land above the red thumb switch.
    thumb=Cut([(0,3.517,.248*s,.65,.022,.027),(.201,3.529,.221*s,.687,.026,.026),
               (.405,3.537,.202*s,.712,.021,.022),(.617,3.547,.201*s,.737,.017,.018),
               (.839,3.562,.212*s,.751,.016,.017),(.939,3.572,.216*s,.754,.014,.015),
               (1,3.582,.221*s,.758,.005,.007)],Y*s,(),.00041,.8)
    thumb.sew(g,PALM,18,18)
    thumb.welt(g,.521,.0016,PAD,.00041,15)
    thumb.cord(g,.487,.94,1.522,.0011,CUFF,.0003,15)
    for j in range(4):
        x=3.546+.011*j
        g.box((x,.301*s,.659+.005*j),(.007,.004,.042),PAD,(.032*s,.081,0),.001)
    g.commit('Suit | '+name+' articulated leather gauntlet')

def _legs(g,s):
    name='Right' if s<0 else 'Left'
    leg=Cut([(0,3.179,s*.087,.294,.106,.116),(.159,3.332,.116*s,.315,.106,.104),
             (.303,3.452,.143*s,.348,.089,.083),(.456,3.554,.146*s,.361,.086,.082),
             (.517,3.599,.143*s,.351,.079,.081),(.596,3.653,.131*s,.307,.073,.072),
             (.742,3.721,.117*s,.238,.065,.067),(.873,3.799,.117*s,.178,.057,.062),
             (1,3.867,.117*s,.136,.046,.05)],Y*s,
             [(.198,.033,.024,.009,1.691,.592),(.283,-.021,.026,.008,2.121,.515),(.473,.015,.021,.007,.059,.623),
              (.611,.041,.027,.007,.049,.65),(.742,-.048,.028,.008,.446,.694),(.791,.009,.026,.01,.127,.51)],.0016,.061)
    leg.sew(g,SLATE,55,24)
    leg.layer(g,.084,.339,-.671*s,2.451*s,GOLD,.003,22,14)
    leg.seam(g,.124,.783,.031*s,.0026,CARBON,.002,34)
    leg.layer(g,.383,.601,-.625*s,2.591*s,PAD,.004,19,14)
    for t in (.415,.459,.501,.545):leg.layer(g,t,t+.015,.338*s,2.185*s,CUFF,.0067,4,14)
    leg.layer(g,.772,.982,0,TAU,PALM,.002,11,19)
    for t in (.763,.839,.886):leg.welt(g,t,.005,K,.004,25)
    g.box((3.926,.117*s,.107),(.298,.125,.034),PAD,(0,-.172,0),.042)
    g.box((3.928,.117*s,.142),(.254,.12,.071),PALM,(0,-.172,0),.042)
    g.box((4.036,.119*s,.192),(.056,.124,.028),K,(0,-.226,0),.013)
    g.commit('Suit | '+name+' flight trousers and boot')

def build(ship,head):
    """Build the seated flight suit around the moving head. Head rig is left intact."""
    g=Tailor(ship)
    core=_torso(g)
    _gasport(g)
    _harness(g,core)
    for side in (-1,1):
        _arm(g,side)
        _glove(g,side)
        _legs(g,side)



