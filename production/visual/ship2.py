"""Fall Line / rescue tiltjet. All distances in metres. +X forward, +Z up.
Second finish. All six paint and wear charts are generated and packed at build. No external files required.
Model and materials generated at build time. Named hinge and motor origins live
in aircraft space so camera blocking and the hydraulic capture rig stay independent.
"""
import bpy
import math
from array import array
from random import Random
from math import sin,cos,pi,exp,sqrt,radians,atan2
from mathutils import Vector as V, Matrix, Euler

X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
TAU=pi*2
def clamp(t):return max(0,min(1,t))
def form(a,b,t):return a+(b-a)*t
def ease(t):
    f=clamp(t)
    return f*f*(3-2*f)

class Swatch:
    def __init__(self,kind,rgb):
        self.kind=kind
        self.rgb=tuple(rgb)
    def __mul__(self,x):return Swatch(self.kind,[min(1,q*x)for q in self.rgb])
O=Swatch('Enamel',(.92,.143,.014))
B=Swatch('Enamel',(.98,.219,.023))
R=Swatch('Enamel',(.64,.069,.009))
W=Swatch('Enamel',(.87,.76,.56))
D=Swatch('Enamel',(.028,.042,.058))
A=Swatch('Enamel',(.157,.174,.176))
RED=Swatch('Enamel',(.73,.024,.004))
M=Swatch('Titanium',(.235,.261,.285))
T=Swatch('Titanium',(.127,.138,.158))
STEEL=Swatch('Titanium',(.412,.443,.459))
BR=Swatch('Titanium',(.319,.243,.181))
CH=Swatch('Chrome',(.54,.603,.646))
COAL=Swatch('Titanium',(.041,.053,.072))
K=Swatch('Elastomer',(.009,.013,.021))
FELT=Swatch('Elastomer',(.023,.031,.043))
VINYL=Swatch('Elastomer',(.049,.058,.073))
VOID=Swatch('Elastomer',(.0021,.0032,.0047))
G=Swatch('Canopy',(.099,.174,.235))
LED=Swatch('Flight lights',(.014,.607,.97))
REDLED=Swatch('Flight lights',(.96,.023,.009))
LIME=Swatch('Flight lights',(.049,.808,.46))
ALERT=Swatch('Flight lights',(.981,.324,.022))
LIGHT=Swatch('Flight lights',(.96,.888,.674))
ICE=Swatch('Burner',(.245,.573,1.0))
CORE=Swatch('Burner',(.647,.845,1.0))
VIOLET=Swatch('Burner',(.087,.206,.88))

def _shader(m):
    """Local-space PBR with proximity to machined lips in tint alpha."""
    material=bpy.data.materials.new('Kestrel | '+m.kind)
    material.diffuse_color=(*m.rgb,1)
    if hasattr(material,'use_nodes') and material.node_tree is None:material.use_nodes=True
    nt=material.node_tree
    n=nt.nodes
    n.clear()
    def node(kind,x,y,label=''):
        r=n.new('ShaderNode'+kind);r.location=(x,y);r.label=label
        return r
    def src(a,b,k=0):
        s=b.inputs[k]
        if isinstance(a,(int,float,tuple,list)):s.default_value=a
        else:nt.links.new(a,s)
    def mathop(op,a,b,x,y,cl=False):
        r=node('Math',x,y);r.operation=op;r.use_clamp=cl
        src(a,r,0);src(b,r,1)
        return r.outputs[0]
    def mix(a,b,t,x,y,op='MIX'):
        r=node('MixRGB',x,y);r.blend_type=op
        src(t,r,0);src(a,r,1);src(b,r,2)
        return r.outputs[0]
    def stretch(v,factors,x,y):
        r=node('VectorMath',x,y);r.operation='MULTIPLY'
        src(v,r,0);src(factors,r,1)
        return r.outputs[0]
    def noise(v,scale,octaves,x,y,rough=.57):
        r=node('TexNoise',x,y)
        src(v,r,0);src(scale,r,'Scale');src(octaves,r,'Detail');src(rough,r,'Roughness')
        return r.outputs['Fac']
    def span(a,low,high,outlo,outhi,x,y):
        r=node('MapRange',x,y);r.clamp=True
        for j,f in enumerate((a,low,high,outlo,outhi)):src(f,r,j)
        return r.outputs[0]
    tint=node('VertexColor',-1550,320,'Shop finish and edge wear')
    tint.layer_name='Airframe'
    uv=node('TexCoord',-1550,-200)
    finish=node('OutputMaterial',1040,60)
    p=uv.outputs['Object']
    kind=m.kind
    if kind in ('Burner','Flight lights'):
        e=node('Emission',610,70)
        src(tint.outputs[0],e,0)
        src(10.5 if kind=='Burner' else 2.35,e,1)
        src(e.outputs[0],finish,0)
        if hasattr(material,'cycles') and hasattr(material.cycles,'emission_sampling'):
            material.cycles.emission_sampling='NONE'
        return material
    if kind=='Canopy':
        transmit=node('BsdfTransparent',-65,60)
        src((.879,.917,.933,1),transmit,'Color')
        gloss=node('BsdfAnisotropic',-65,-90)
        src((.89,.95,.99,1),gloss,'Color')
        sc=stretch(p,(1.12,15.8,18),-1295,-95)
        scuff=noise(sc,17.85,1.72,-1056,-103)
        streak=span(scuff,.694,.729,0,.37,-683,-125)
        fine=noise(p,145,1.83,-1100,-425)
        dust=span(fine,.29,.817,.011,.056,-656,-374)
        src(mathop('ADD',dust,streak,-398,-267),gloss,'Roughness')
        fr=node('Fresnel',-478,368)
        src(1.44,fr,'IOR')
        wt=mathop('MULTIPLY',fr.outputs[0],.71,-212,340)
        blend=node('MixShader',346,24)
        src(wt,blend,0);src(transmit.outputs[0],blend,1);src(gloss.outputs[0],blend,2)
        src(blend.outputs[0],finish,0)
        return material
    bs=node('BsdfPrincipled',672,154)
    src(bs.outputs[0],finish,0)
    detail=noise(p,229,1.6,-1196,-623)
    bump=node('Bump',371,-426)
    src(.215,bump,'Strength')
    src(.00031 if kind=='Enamel' else .0002,bump,'Distance')
    src(detail,bump,'Height')
    src(bump.outputs[0],bs,'Normal')
    if kind=='Elastomer':
        src(tint.outputs[0],bs,'Base Color')
        src(.66,bs,'Roughness')
        src(.265,bs,'Specular IOR Level')
        return material
    grime=noise(p,2.72,3.8,-1190,42,.58)
    sanding=noise(p,17.9,3.3,-1190,-264,.66)
    grain=mathop('MULTIPLY',grime,.58,-946,153)
    grime_mix=mathop('ADD',grain,mathop('MULTIPLY',sanding,.42,-946,-88),-742,23)
    var=span(grime_mix,.295,.711,.662,1.042,-517,443)
    color=mix(tint.outputs[0],var,1,-271,481,'MULTIPLY')
    if kind=='Enamel':
        micro=mathop('MULTIPLY',detail,.279,-930,-548)
        dents=mathop('ADD',sanding,micro,-703,-450)
        edge=mathop('MULTIPLY',tint.outputs['Alpha'],.248,-904,758)
        linear=noise(stretch(p,(.64,14,12),-1480,-1038),13.24,1.95,-1213,-1003,.552)
        abrasion=span(linear,.648,.768,0,.135,-978,-975)
        chips=mathop('ADD',mathop('ADD',dents,edge,-488,-252),abrasion,-352,-522)
        bare=span(chips,.857,.872,0,1,-173,-210)
        primer=span(chips,.84,.853,0,1,-181,52)
        grunge=span(chips,.674,.83,0,.32,-362,681)
        color=mix(color,(.057,.043,.034,1),grunge,-91,696)
        color=mix(color,(.053,.041,.028,1),primer,35,479)
        color=mix(color,(.247,.24,.207,1),bare,228,491)
        metal=span(bare,0,1,.086,.887,37,114)
        rough=span(grime_mix,.29,.71,.521,.223,192,-138)
        src(.123,bs,'Coat Weight');src(.289,bs,'Coat Roughness')
        src(chips,bump,'Height');src(.00094,bump,'Distance')
    else:
        metal=.918 if kind=='Titanium' else .977
        brushed=noise(stretch(p,(174,3.49,3.89),-1464,-1045),2.34,1.67,-1110,-999)
        raw=mathop('ADD',mathop('MULTIPLY',grime_mix,.706,-484,-84),mathop('MULTIPLY',brushed,.294,-715,-856),-169,-281)
        src(raw,bump,'Height')
        rough=span(raw,.275,.742,.527 if kind=='Titanium' else .243,.154 if kind=='Titanium' else .085,142,-141)
    src(rough,bs,'Roughness');src(color,bs,'Base Color');src(metal,bs,'Metallic')
    return material

class Shop:
    def __init__(self,ship):
        self.ship=ship
        self.coll=ship.users_collection[0] if ship.users_collection else bpy.context.collection
        self.materials={}
        self.r=Random(381492)
        self.geo()
    def geo(self):
        self.vel=[];self.faces=[];self.fin=[];self.masks=[];self.smooth=[]
    def obj(self,name,data,parent,pos):
        obj=bpy.data.objects.new(name,data)
        self.coll.objects.link(obj)
        obj.parent=parent if parent is not None else self.ship
        obj.location=pos
        if data is None:obj.empty_display_size=.131
        return obj
    def pivot(self,name,p,parent=None):return self.obj(name,None,parent,p)
    def commit(self,name,parent=None,bevel=0,segments=2,angle=42):
        if not self.faces:return
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.vel,[],self.faces)
        slots={}
        for c in self.fin:
            if c.kind not in slots:
                if c.kind not in self.materials:self.materials[c.kind]=_shader(c)
                slots[c.kind]=len(slots)
                me.materials.append(self.materials[c.kind])
        me.polygons.foreach_set('material_index',array('i',(slots[m.kind] for m in self.fin)))
        me.polygons.foreach_set('use_smooth',array('b',self.smooth))
        attrs=me.color_attributes.new(name='Airframe',type='FLOAT_COLOR',domain='CORNER')
        cs=array('f')
        for p,c in zip(self.faces,self.fin):
            for i in p:cs.extend((*c.rgb,self.masks[i]))
        attrs.data.foreach_set('color',cs)
        me.update()
        obj=self.obj(name,me,parent,(0,0,0))
        self.geo()
        if bevel>0:
            beve=obj.modifiers.new('Machined fillets','BEVEL')
            beve.width=bevel;beve.segments=segments;beve.limit_method='ANGLE'
            beve.angle_limit=radians(angle);beve.use_clamp_overlap=True;beve.harden_normals=True
            try:
                norm=obj.modifiers.new('Area normals','WEIGHTED_NORMAL');norm.keep_sharp=True
            except Exception:pass
        return obj
    def v(self,pos,wear=0.):
        self.vel.append(tuple(pos));self.masks.append(wear)
        return len(self.vel)-1
    def face(self,ids,c,smooth=False):
        self.faces.append(tuple(ids));self.fin.append(c);self.smooth.append(smooth)
    def poly(self,coords,c,wear=0):
        self.face([self.v(x,wear) for x in coords],c)
    def bridge(self,a,b,c,smooth=True,flip=False,loop=True):
        for j in range(len(a) if loop else len(a)-1):
            k=(j+1)%len(a)
            self.face((a[j],a[k],b[k],b[j])[::(-1 if flip else 1)],c,smooth)
    def lathe(self,pos,axis,profile,cols,n=24,caps=True,smooth=True,wear=None,first=0,basis=None,flat=()):
        pos,axis=V(pos),V(axis).normalized()
        u=V(basis).normalized() if basis is not None else axis.orthogonal().normalized()
        w=axis.cross(u)
        outer=[u*cos(i*TAU/n+first)+w*sin(i*TAU/n+first) for i in range(n)]
        if isinstance(cols,Swatch):cols=[cols]*(len(profile)-1)
        for i,(x,r) in enumerate(profile):
            ids=[self.v(pos+axis*x+v*r,wear[i] if wear else 0) for v in outer]
            if i==0:
                if caps:self.face(ids[::-1],cols[0])
            else:self.bridge(last,ids,cols[i-1],smooth and i-1 not in flat)
            last=ids
        if caps:self.face(last,cols[-1])
    def tube(self,a,b,r,c,end=None,n=12,smooth=True):
        b,a=V(b),V(a)
        self.lathe(a,b-a,[(0,r),((b-a).length,r if end is None else end)],c,n,smooth=smooth)
    def cable(self,pts,r,c,n=8,closed=False):
        pts=list(map(V,pts))
        if len(pts)<2:return
        for i,p in enumerate(pts):
            t=(pts[(i+1)%len(pts)] if closed or i+1<len(pts) else p)-(pts[i-1] if i or closed else p)
            t.normalize()
            if i==0:u=t.orthogonal().normalized()
            else:u=(u-u.dot(t)*t).normalized()
            w=t.cross(u)
            ids=[self.v(p+r*(u*cos(j*TAU/n)+w*sin(j*TAU/n))) for j in range(n)]
            if i==0:
                start=ids
                if not closed:self.face(ids[::-1],c)
            else:self.bridge(last,ids,c)
            last=ids
        if closed:self.bridge(last,start,c)
        else:self.face(last,c)
    def prism(self,pts,axis,c,wear=.033):
        pts=list(map(V,pts))
        if (pts[1]-pts[0]).cross(pts[2]-pts[1]).dot(axis)<0:pts.reverse()
        d=V(axis)*.5
        ids=[self.v(p-d,wear) for p in pts]
        ends=[self.v(p+d,wear) for p in pts]
        self.bridge(ids,ends,c,False)
        self.face(ids[::-1],c);self.face(ends,c)
    def box(self,p,dims,c,rot=None,corner=0,wear=.08):
        if rot is None:rot=Matrix.Identity(3)
        elif not isinstance(rot,Matrix):rot=Euler(rot).to_matrix()
        p=V(p);a,b,d=[u*.5 for u in dims]
        if corner:
            k=min(a*.83,b*.83,corner)
            coord=[(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]
        else:coord=[(-a,-b),(a,-b),(a,b),(-a,b)]
        self.prism([p+rot@V((x,y,0)) for x,y in coord],rot@Z*(2*d),c,wear)
    def button(self,p,normal,r=.013,c=M,deep=False):
        if deep:self.lathe(p,normal,[(-.002,r),(.004,r),(.006,r*.81),(.006,r*.53),(.0025,r*.47)],[COAL,c,c,VOID],8,flat=(2,3))
        else:self.lathe(p,normal,[(-r*.27,r),(.0018,r*.84),(.002,r*.57)],[COAL,c],7,flat=(1,))
    def grid(self,rows,c,reverse=False):
        for a,b in zip(rows,rows[1:]):self.bridge(a,b,c,True,not reverse,False)
    def skin(self,fn,us,vs,c,reverse=False):
        rows=[[self.v(fn(u,v)) for v in vs] for u in us]
        self.grid(rows,c,reverse)
    def sheet(self,fn,x0,x1,y0,y1,col,nx=3,ny=3,reverse=False,bevel=.006,t=.008,gap=.003,age=1):
        xm,ym=(x1+x0)/2,(y1+y0)/2
        def length(a,b,c):return (a-b).length+(b-c).length
        dx=length(fn(x0,ym),fn(xm,ym),fn(x1,ym))
        dy=length(fn(xm,y0),fn(xm,ym),fn(xm,y1))
        def axis(lo,hi,dist,n):
            g=min(.08,.5*gap/max(dist,.001))
            b=min(.12,bevel/max(dist,.001))
            d=min(.192,max(.035,.019/max(dist,.001)))
            d=min(.32,max(d,b+g+.016))
            ring=[(g,.04,.83),(g+b,1,.9)]
            mid=[(d+(1-2*d)*j/n,1,0) for j in range(n+1)]
            return [(form(lo,hi,z),a,h) for z,a,h in ring+mid+[(1-z,a,h) for z,a,h in ring[::-1]]]
        u=axis(x0,x1,dx,nx);v=axis(y0,y1,dy,ny)
        rows=[]
        for x,hx,age_x in u:
            ids=[]
            for y,hy,age_y in v:ids.append(self.v(fn(x,y,t*min(hx,hy)),age*max(age_x,age_y)))
            rows.append(ids)
        self.grid(rows,col,reverse)
    def mount(self,fn,u,v,d=.01,reverse=False):
        p=fn(u,v,d)
        x=(fn(u+.00015,v,d)-fn(u-.00015,v,d)).normalized()
        y=(fn(u,v+.00015,d)-fn(u,v-.00015,d)).normalized()
        z=x.cross(y).normalized()*(-1 if reverse else 1)
        return p,Matrix((x,z.cross(x),z)).transposed()
def lin(a,b,n):
    return [a+(b-a)*j/n for j in range(n+1)]
def curve(ctrl,x):
    if x<=ctrl[0][0]:return ctrl[0][1:]
    if x>=ctrl[-1][0]:return ctrl[-1][1:]
    i=next(j for j in range(len(ctrl)-1) if ctrl[j+1][0]>=x)
    a,b,c,d=ctrl[max(i-1,0)],ctrl[i],ctrl[i+1],ctrl[min(i+2,len(ctrl)-1)]
    h=c[0]-b[0]
    t=(x-b[0])/h;k=t*t*(3-2*t)
    q=h*t*(1-t)**2/(c[0]-a[0]);g=h*t*t*(1-t)/(d[0]-b[0])
    return tuple(form(b[j],c[j],k)+q*(c[j]-a[j])-g*(d[j]-b[j]) for j in range(1,len(b)))



# x, beam, crown, keel, cockpit angle. Build two half-hulls around the opening.
from functools import lru_cache
KESTREL=[
(-4.525,.122,.423,.084,0),(-4.23,.292,.53,-.093,0),
(-3.56,.473,.616,-.296,0),(-2.54,.692,.706,-.537,0),
(-1.54,.922,.818,-.727,0),(-1.08,1.011,.841,-.791,0),
(-.65,1.037,.842,-.828,0),(.55,1.05,.842,-.838,0),
(1.18,1.023,.842,-.815,0),(1.96,.94,.83,-.757,0),
(2.06,.931,.827,-.752,.126),(2.38,.895,.822,-.719,.407),
(2.94,.822,.78,-.669,.609),(3.36,.758,.695,-.619,.666),
(3.89,.651,.534,-.544,.701),(4.29,.546,.355,-.467,.651),
(4.68,.405,.151,-.396,.499),(4.93,.309,.027,-.347,.133),
(4.99,.284,-.001,-.343,0),(5.32,.148,-.134,-.286,0),(5.51,.046,-.191,-.24,0)]
@lru_cache(2048)
def section(x):
    w,t,b,a=curve(KESTREL,x)
    return w,t,b,(max(.0005,a) if 1.96<x<4.99 else 0.)
def _shell(x,v,d,s):
    w,t,b,a=section(x)
    q=a+(pi-a)*v
    y=sin(q);z=cos(q)
    return V((x,s*(w+d)*y*(1+.161*z*z),(b+t)*.5+((t-b)*.5+d)*z*(1+.217*y*y)))
def side(s):
    return lambda x,v,d=0:_shell(x,v,d,s)
def bubble(x,t,d=0):
    x=min(4.99,max(1.96,x))
    q=pi*(x-1.96)/3.03
    edge=_shell(x,0,0,1)
    h=(max(0,sin(q))**.923)*(.864+.049*cos(q))*(1-.46*ease((x-4.09)/.9))
    return V((x,(edge.y+d)*sin(t),edge.z+(h+d)*cos(t)))
def _mark_number(g,fn,x,v,sgn,scale=1.):
    outlines=[
        [(0,.21),(.16,.21),(.21,.16),(.21,-.16),(.16,-.21),(0,-.21),(-.049,-.16),(-.049,.16),(0,.21)],
        [(0,.21),(.153,.21),(.209,.16),(.209,-.16),(.154,-.21),(-.023,-.21)]]
    def letter(offset,pts):
        def at(u,w):return fn(x-sgn*scale*(u+offset),v-w*.382*scale,.0129)
        for (u,w),(y,z) in zip(pts,pts[1:]):
            angle=atan2(z-w,y-u)
            dx=-.026*sin(angle);dz=.026*cos(angle)
            ex=.009*cos(angle);ez=.009*sin(angle)
            def mark(k,h):return at(form(u-ex,y+ex,k)+dx*h,form(w-ez,z+ez,k)+dz*h)
            g.skin(mark,lin(0,1,max(2,math.ceil(max(abs(u-y),abs(w-z))/.028))),[-1,1],W*.794)
    letter(-.258,outlines[0]);letter(.114,outlines[1]);letter(.114,[(0,.21),(-.045,.16),(-.045,.028),(.008,-.019),(.209,-.019)])

def _fuselage(g):
    splits=[
        [-4.525,-3.62,-2.35,-1.36,-.34,.88,1.96,2.38,3.42,4.29,4.77,4.99,5.51],
        [-4.525,-3.63,-2.12,-1.13,.47,1.96,2.46,3.66,4.29,4.99,5.51],
        [-4.525,-3.38,-2.53,-1.12,.56,1.96,2.69,3.59,4.52,4.99,5.51],
        [-4.525,-4.09,-2.53,-1.26,-.29,.87,1.96,2.46,3.86,4.77,4.99,5.51],
        [-4.525,-3.37,-2.12,-1.26,-.11,.88,1.96,3.29,4.48,4.99,5.51]]
    cols=[0,.070,.275,.56,.773,1.]
    for s in [-1,1]:
        fn=side(s)
        g.skin(fn,sorted(set(lin(-4.525,5.51,108)+[row[0] for row in KESTREL])),lin(0,1,34),T,s<0)
        for i,xs in enumerate(splits):
            for x0,x1 in zip(xs,xs[1:]):
                col=O*g.r.uniform(.815,1.08)
                if i==0:col=W if x1<=1.96 else (D if x0<2.38 or 4.29<=x0<4.99 else O)
                if i==1 and x1<=-3.63:col=R
                if i==4:col=R if x0<-2.1 or x0>4.4 else T
                gap=.0038 if x1-x0>.56 else .003
                g.sheet(fn,x0,x1,cols[i],cols[i+1],col,nx=max(2,round((x1-x0)*7)),ny=max(2,round((cols[i+1]-cols[i])*29)),reverse=s<0,bevel=.0048,t=.0097,gap=gap,age=.945)
                if x1-x0>.488 and x0>-4.48 and x1<5.23:
                    count=2 if i==0 else 4
                    for j in range(count):
                        v=form(cols[i],cols[i+1],.11+.78*j/(count-1))
                        p,rot=g.mount(fn,x0+.025,v,.0095,s<0)
                        g.button(p,rot@Z,.0113,T)
        for x,u,l in [(-2.04,.481,.345),(.86,.446,.284),(1.38,.407,.562),(2.223,.368,.248),
                      (3.305,.257,.412),(4.069,.387,.295),(-.23,.617,.434),(1.532,.635,.542)]:
            p,rot=g.mount(fn,x,u,.016,s<0)
            g.box(p,(l,.137,.025),COAL,rot,.033)
            g.box(p+rot@Z*.0125,(l-.036,.113,.019),VOID,rot,.027)
            for j in range(max(3,round(l/.042))-1):
                a=-l*.5+.045+j*.042
                if a>l*.5-.028:break
                g.box(p+rot@V((a,0,.024)),(.017,.096,.014),T if j%2 else A,rot@Matrix.Rotation(-.48,3,'Y'))
        for x,u,w,h,C in [(-3.05,.433,.633,.149,R),(-1.589,.194,.431,.095,O),(.99,.343,.38,.078,R),
                          (2.92,.409,.38,.135,O),(3.96,.234,.385,.126,R),(4.603,.635,.311,.082,COAL),
                          (-2.8,.672,.43,.103,R),(.27,.703,.84,.082,T),(.31,.202,.59,.094,B)]:
            g.sheet(fn,x-w*.5,x+w*.5,u-h*.5,u+h*.5,COAL,3,4,s<0,.003,.014,0,.62)
            g.sheet(fn,x-w*.5+.012,x+w*.5-.012,u-h*.47,u+h*.47,C,4,4,s<0,.005,.021,0,.815)
            for k in (-1,1):
                for j in (-1,1):
                    p,r=g.mount(fn,x+k*(w*.5-.032),u+j*h*.376,.021,s<0)
                    g.button(p,r@Z,.0099,STEEL)
        for x in (.751,1.109,1.752,2.64,3.912,4.598,-2.738,-3.89):
            for u in [.247,.539,.736]:
                if x>1.95 and u==.247:continue
                p,r=g.mount(fn,x,u,.012,s<0)
                g.box(p,(.082,.029,.009),T,r,.008)
                g.box(p+r@V((0,0,.005)),(.046,.013,.009),M,r)
        for j in range(4):
            p,r=g.mount(fn,2.041+j*.108,.482,.011,s<0)
            g.box(p,(.045,.155,.003),W*.817,r@Matrix.Rotation(.405*s,3,'Z'))
        _mark_number(g,fn,1.448,.168,s,.692)
        rr=[(-2.963,.203*s,.65),(-2.97,.203*s,.795),(-2.96,.203*s,.829),(-2.914,.203*s,.856),
            (-2.135,.203*s,.904),(-2.083,.203*s,.89),(-2.067,.203*s,.85),(-2.061,.203*s,.709)]
        g.cable(rr,.034,COAL,10)
        for x,z in ((-2.96,.657),(-2.06,.736)):
            g.box((x,.203*s,z),(.169,.126,.054),T,(0,-.079,0),.026)
            g.tube((x,.203*s,z),(x,.203*s,z+.063),.048,M)
    g.lathe((5.492,0,-.217),X,[(0,.051),(.033,.036),(.046,.008)],[R,COAL],18)
    g.lathe((-4.506,0,.253),-X,[(0,.141),(.041,.145),(.065,.11),(.078,.089)],[T,M,K],18)
    g.commit('Airframe | Seam-welded fuselage + belly')

def _canopy(g):
    g.skin(bubble,lin(1.962,4.988,72),lin(-pi/2,pi/2,52),G)
    clear=g.commit('Canopy | laminated silica')
    clear.visible_shadow=False
    for x0,x1,C in [(1.967,2.378,D),(2.378,2.46,O),(2.46,2.483,K),(4.613,4.627,K),(4.627,4.697,D),(4.697,4.99,D)]:
        g.sheet(bubble,x0,x1,-pi/2,pi/2,C,7,29,False,.003,.011,0,.51)
    for x0 in (2.45,4.61):
        g.cable([bubble(x0,q,.009) for q in lin(-pi*.5,pi*.5,31)],.0125,T,8)
    for s in (-1,1):
        p=pi*.5*s
        g.cable([bubble(x,p,.006) for x in lin(1.964,4.985,52)],.0265,K,10)
        g.cable([bubble(x,p,.022) for x in lin(1.99,4.95,52)],.014,COAL,10)
        g.cable([bubble(x,p,.036) for x in lin(2.31,4.65,52)],.006,BR,8)
        for x in lin(2.27,4.78,15):
            g.button(bubble(x,p,.036),V((0,.87*s,.6)),.012,M)
    g.commit('Canopy | Pressure seal and cowl')

def _cockpit(g):
    g.box((3.222,0,.011),(1.794,.73,.148),VOID,corner=.12)
    g.box((2.578,0,.603),(.235,.67,.637),D,corner=.06)
    g.box((2.808,0,.835),(.096,.56,.81),COAL,(0,-.104,0),.02)
    g.box((2.89,0,1.02),(.131,.448,.427),K,(0,-.061,0),.034)
    g.box((2.981,0,.628),(.128,.473,.576),VINYL,(0,-.19,0),.044)
    g.box((3.267,0,.132),(.53,.517,.137),FELT,corner=.065)
    g.box((3.842,0,.528),(.341,.684,.386),D,(0,.087,0),.109)
    g.box((3.823,0,.749),(.347,.646,.083),K,(0,.079,0),.052)
    for s in (-1,1):
        g.box((2.861,.229*s,.791),(.139,.063,.679),T,(0,-.095,0),.021)
        g.box((3.032,s*.313,.401),(.338,.082,.318),FELT,(0,-.32,0),.037)
        g.box((3.423,s*.364,.409),(.798,.123,.143),K,(0,.052,0),.033)
        g.box((3.45,s*.367,.486),(.448,.102,.036),T,corner=.02)
        g.box((3.605,s*.225,.61),(.132,.059,.069),D,corner=.027)
    g.commit('Cockpit | Bucket seat and coaming',bevel=.0145,segments=3)
    for s in (-1,1):
        g.cable([bubble(x,s*pi/2,-.044)-Z*.033 for x in lin(2.19,4.78,32)],.041,FELT)
        g.cable([bubble(x,s*pi/2,-.018)-Z*.113 for x in lin(2.28,4.645,32)],.079,K)
        g.tube((2.71,s*.269,.563),(2.651,s*.296,1.111),.047,T)
        g.tube((2.738,s*.278,.789),(2.699,s*.295,1.106),.018,STEEL)
        for j in range(6):
            g.box((2.848,s*.263,.878+j*.051),(.074,.053,.021),COAL)
            g.box((2.994,s*.229,.615+j*.054),(.068,.052,.027),T)
        g.box((2.945,s*.255,1.043),(.032,.072,.093),D,(0,-.123,0),.009)
        g.box((2.965,s*.251,1.051),(.024,.034,.019),ALERT)
        g.tube((2.993,.178*s,.964),(2.993,.267*s,.964),.042,COAL,n=24)
        g.tube((2.993,.253*s,.964),(2.993,.272*s,.964),.028,M,n=18)
        g.tube((2.993,.27*s,.964),(2.993,.278*s,.964),.013,D,n=6)
        for k in range(3):
            cable=[]
            for j in range(16):
                q=j/15
                cable.append((2.777+.045*sin(q*pi)-.055*q,.311*s,.541+.529*q+.0032*k))
            g.cable(cable,.0149 if k==0 else .012,COAL if k==0 else T)
        g.tube((3.665,.227*s,.492),(3.58,.227*s,.608),.024,T)
        g.lathe((3.58,.227*s,.589),Z,[(0,.025),(.018,.035),(.038,.029),(.109,.028),(.143,.032),(.156,.018)],[D,FELT,K,FELT,T])
        g.tube((3.575,.227*s,.741),(3.573,.227*s,.753),.014,RED if s<0 else B,n=14)
        for j in range(7):
            x=3.292+.047*j
            g.box((x,.366*s,.513),(.026,.049,.018),COAL)
            g.box((x,.366*s,.524),(.021,.036,.006),[STEEL,ALERT,T,T,D,W,LIME][j])
        g.box((3.694,s*.137,.657),(.033,.218,.145),VOID,(0,.118,0),.009)
        g.box((3.674,s*.137,.658),(.012,.186,.118),D,(0,.118,0))
        for j in range(7):
            z=.615+.012*j
            g.box((3.661+(z-.658)*.115,s*.124,z),(.003,.141*g.r.uniform(.4,1),.0045),LED if j%5 else ALERT)
        for j in range(2):
            g.tube((3.67,s*(.242+j*.041),.627),(3.631,s*(.242+j*.041),.627),.014,COAL)
        g.box((3.728,s*.266,.724),(.061,.073,.031),M)
    for j in range(5):
        g.box((2.961-j*.002,0,.91+j*.056),(.039,.339,.053),FELT,corner=.014)
        g.box((3.706,0,.742+j*.007),(.022,.361-j*.015,.007),D)
    g.commit('Cockpit | Twin grips, instrument bus, cushion and harness reels',bevel=.0024)



def _scour(g,fn,x,v,d,run,width,travel,reverse=False):
    """Irregular front-to-rear scars expose primer and dull aluminium."""
    n=max(4,round(run/.023))
    path=[g.r.uniform(-.35,.3) for j in range(n+1)]
    left=[g.r.uniform(.41,1.08) for j in range(n+1)]
    right=[g.r.uniform(.34,1.11) for j in range(n+1)]
    def strip(level,k,color):
        rows=[]
        for i in range(n+1):
            t=i/n
            u=x+run*(t-.5)*k
            mid=v+travel*(t-.5)*k+path[i]*width
            taper=(.11+.89*(max(0,sin(t*pi))**.625))*width*k
            rows.append([g.v(fn(u,mid-left[i]*taper,level)),g.v(fn(u,mid+right[i]*taper,level))])
        g.grid(rows,color,reverse)
    strip(d,1,Swatch('Titanium',(.095,.057,.035)))
    strip(d+.00056,.771,M*g.r.uniform(.72,1.23))

def _belly(g):
    # Recessed doors, lock wells and downward-facing optical tracker.
    for sign in (-1,1):
        fn=side(sign)
        for x0,x1,v0,v1 in [(-1.456,-.079,.791,.909),(.01,1.327,.793,.905),(2.024,2.885,.831,.943),
                           (-1.83,-1.604,.676,.884),(1.421,1.565,.691,.893)]:
            g.sheet(fn,x0,x1,v0,v1,VOID,5,4,sign<0,.004,.017,0,.49)
            g.sheet(fn,x0+.021,x1-.021,v0+.007,v1-.007,T*1.319,6,6,sign<0,.004,.021,0,.449)
            for x in (x0+.036,x1-.036):
                for v in (v0+.018,v1-.018):
                    pt,o=g.mount(fn,x,v,.021,sign<0)
                    g.button(pt,o@Z,.014,M,True)
            if x1-x0>.844:
                for j in range(3):
                    pt,o=g.mount(fn,x0+(x1-x0)*(.166+j*.333),v0,.023,sign<0)
                    g.box(pt,(.122,.086,.041),COAL,o,.014)
                    g.tube(pt-o@X*.077,pt+o@X*.077,.019,M,n=10)
                    g.tube(pt-o@X*.037,pt+o@X*.037,.021,R,n=10)
        for x,v in ((.655,.88),(-.752,.886),(2.701,.89)):
            pt,o=g.mount(fn,x,v,.012,sign<0)
            g.lathe(pt,o@Z,[(0,.077),(.018,.078),(.021,.065),(.021,.04),(.011,.038)],[T,M,COAL,K],24)
            g.box(pt+o@Z*.018,(.063,.021,.012),B,o,.004)
        for xx in lin(-1.44,1.29,13):
            pt,o=g.mount(fn,xx,.985,.010,sign<0)
            g.button(pt,o@Z,.012,T)
        # Twin running strips cover the lower seam. Ends taper into the belly.
        g.cable([fn(u,.762,.008) for u in lin(-1.746,1.438,16)],.022,T,10)
        for x in (-1.711,-1.332,-.608,.081,.636,1.132,1.421):
            pt,o=g.mount(fn,x,.761,.024,sign<0)
            g.box(pt,(.071,.078,.038),COAL,o,.007)
            g.button(pt+o@Z*.019,o@Z,.014,STEEL)
        # Marker lights in separate bezels, forward facing.
        p,r=g.mount(fn,3.941,.634,.01,sign<0)
        g.lathe(p,r@Z,[(-.012,.089),(.021,.089),(.031,.073),(.031,.055),(.027,.053)], [COAL,M,T,K],32)
        g.tube(p+r@Z*.026,p+r@Z*.032,.046,LIGHT*.481,n=23)
        g.box(p+r@Z*.035,(.009,.106,.005),T,r)
    for x,z,r in [(3.351,-.547,.164),(-2.431,-.416,.114)]:
        g.lathe((x,0,z),-Z,[(0,r*1.43),(.095,r*1.377),(.114,r*1.208),(.119,r*.971),(.134,r*.978),(.148,r*.879),(.156,r*.624)],[COAL,T,M,VOID,CH,D],40)
        g.lathe((x+.021,0,z-.142),-Z,[(0,r*.61),(.014,r*.568),(.041,r*.417),(.059,r*.114)],[K,VINYL,COAL],28)
        g.tube((x+.038,0,z-.181),(x+.038,0,z-.189),.018,LED*.307)
    g.commit('Airframe | Gear doors, captive locks and belly optics')

def _finish(g):
    # Sparse engraved service blisters around the outer cabin and tail.
    for s in (-1,1):
        fn=side(s)
        for x,v,h in ((2.922,.389,.026),(-3.151,.421,.024),(.208,.69,.024),(3.93,.226,.022)):
            pt,r=g.mount(fn,x,v,h,s<0)
            g.box(pt,(.113,.078,.014),COAL,r,.017)
            g.box(pt+r@Z*.007,(.085,.035,.008),K,r,.006)
            g.tube(pt+r@V((-.035,0,.012)),pt+r@V((.035,0,.012)),.008,M,n=9)
            for j in (-1,1):
                g.button(pt+r@V((j*.047,.023,.0075)),r@Z,.0051,STEEL)
        # Ground crew access legend and small safety symbols.
        for x,v,scale in ((2.864,.201,1),(1.795,.483,.68),(-2.183,.174,.72)):
            pt,r=g.mount(fn,x,v,.013,s<0)
            def coords(a,b,off=0):
                return pt+r@V((a*scale,b*scale,off))
            tri=[(-.077,.044),(.0,-.073),(.077,.044)]
            for k,c,l in [(1,K,0),(.837,W,.0006),(.62,R,.0012)]:
                g.poly([coords(a*k,b*k,l) for a,b in tri],c)
            for i in range(4):
                line=.124 if i==0 else g.r.uniform(.046,.111)
                g.box(coords(.076+line*.5,.024-i*.017,.001),(.97*line*scale,.005*scale,.0019),D if i else W,r)
        # Rib inspection dots, stencils and flush paired bolts.
        for x0,x1,v in [(2.54,3.56,.284),(-2.31,-1.383,.061),(-3.376,-2.994,.558),(.915,1.884,.767),(2.6,3.303,.581)]:
            for xx in lin(x0,x1,round((x1-x0)/.115)):
                p,r=g.mount(fn,xx,v,.01,s<0)
                g.button(p,r@Z,.009,T)
        for xx in [-3.997,-3.945,-3.894,-3.843]:
            g.box((xx,.086*s,1.07),(.024,.003,.054),W*.726,(0,.251,0))
        for x,z,c in [(-3.811,1.121,.11),(-3.761,1.144,.126),(-3.744,1.166,.102)]:
            g.box((x,s*.086,z),(c,.003,.007),D)
        # Leading-edge impacts on service access panels and collar.
        rng=g.r
        for x,v,sz in [(4.207,.111,.133),(2.398,.148,.19),(3.552,.348,.141),(1.836,.276,.207),
                       (1.064,.132,.151),(-1.435,.092,.107),(-3.152,.238,.08),(-2.31,.63,.153),
                       (1.861,.578,.12),(3.787,.766,.101),(4.432,.51,.094)]:
            drift=rng.uniform(-.018,.027)
            _scour(g,fn,x,v,.0138,sz,.0097,drift,s<0)
            for q in range(4):
                _scour(g,fn,x+rng.uniform(-.072,.065),v+rng.uniform(-.02,.021),.0145+q*.0004,sz*rng.uniform(.14,.62),rng.uniform(.0006,.0023),drift*rng.uniform(.172,.566),s<0)
    g.commit('Airframe | Airflow abrasion, access latches and rescue stencils')
    # Flight recorder, ejection fittings and defog nozzles.
    for s in (-1,1):
        for x in lin(2.57,4.29,15):
            p=bubble(x,pi*.5*s,-.027)-Z*.018
            g.button(p,Z,.01,STEEL)
        for j in range(6):
            x=3.69+.044*j
            g.box((x,.101*s,.796-(x-3.72)*.08),(.022,.129,.009),COAL,(0,.08,0),.005)
            g.box((x,.101*s,.801-(x-3.72)*.08),(.01,.119,.006),K,(0,.08,0),.003)
        for j in range(4):
            x=3.785+j*.043
            g.box((x,s*.244,.791-(x-3.72)*.08),(.026,.045,.016),T,(0,.08,0),.004)
            g.button((x,s*.244,.799-(x-3.72)*.08),Z,.006,M)
        for z in (.864,1.14):
            g.box((2.96,s*.236,z),(.037,.052,.063),T,corner=.009)
            g.button((2.983,s*.236,z),X,.015,STEEL,True)
        # Oxygen hoses stay inside the seat returns.
        g.cable([(2.748,.237*s,.551),(2.73,.258*s,.742),(2.79,.273*s,.918),(2.909,.269*s,.954),(2.989,.249*s,.955)],.014,COAL)
        for i in range(9):
            x=2.724+i*.007
            z=.763+i*.018
            g.tube((x,.266*s,z),(x+.003,.266*s,z+.011),.018,BR,n=8)
        for i in range(7):
            z=.601+i*.014
            g.tube((3.58,s*.227,z),(3.58,s*.227,z+.004),.031,K,n=13)
    g.commit('Cockpit | Safety fittings and demister',bevel=.001)



def _jet_details(g,s,hub,cyl):
    """Injector rings, flame-holders and heat-tinted linkage sockets."""
    axis=-X
    HOT=Swatch('Titanium',(.229,.163,.127))
    BLUED=Swatch('Titanium',(.112,.131,.195))
    g.lathe((0,0,0),axis,[(1.201,.396),(1.219,.384),(1.22,.345),(1.225,.312),
            (1.219,.281),(1.226,.239),(1.231,.201),(1.239,.169),(1.241,.141),(1.246,.078)],
        [BLUED,VIOLET*.16,ICE*.29,T,VIOLET*.314,ICE*.629,BR,ICE*.871,CORE],64,True)
    for j in range(15):
        a=j*TAU/15
        def p(x,r,b=0):return (-x,r*sin(a+b),r*cos(a+b))
        # Curved radial flameholders, each with a skewed outer tip.
        g.poly([p(1.23,.321,-.038),p(1.23,.376,-.117),p(1.231,.377,-.044),p(1.231,.322,.014)],HOT)
        g.poly([p(1.241,.168,-.014),p(1.233,.281,.019),p(1.233,.282,.084),p(1.241,.168,.035)],BLUED)
        g.button(p(1.226,.298),-X,.012,BR)
    for j in range(18):
        a=TAU*j/18
        p=lambda x,r:V((-x,r*sin(a),r*cos(a)))
        radial=V((0,sin(a),cos(a)))
        along=V((0,cos(a),-sin(a)))
        g.tube(p(1.183,.678)-along*.044,p(1.183,.678)+along*.044,.027,HOT,n=9)
        g.button(p(1.184,.702),radial,.016,STEEL,True)
        # Panel edges around the stainless lip.
        g.cable([-p(1.133,.785),-p(1.25,.764),-p(1.289,.752),-p(1.33,.727)],.0027,COAL,5)
        for x,r in ((1.155,.782),(1.228,.768)):
            g.button(-p(x,r),-radial,.0084,T)
    for x,r in ((1.108,.781),(1.131,.784),(1.281,.756)):
        g.lathe((0,0,0),X,[(x-.003,r-.004),(x,r+.0001),(x+.006,r),(x+.008,r-.007)],[BLUED,T,BLUED],72,False)
    for x,a in ((.879,.326),(-.741,.577),(.837,2.342),(.694,1.617),(-.798,1.224),(.631,.82)):
        _scour(g,cyl,x,a*s,.0177,.104,.0251,.042*s)
        for k in range(5):
            _scour(g,cyl,x+g.r.uniform(-.087,.021),a*s+g.r.uniform(-.077,.084),.0181+k*.00034,
                   g.r.uniform(.016,.129),g.r.uniform(.002,.007),g.r.uniform(.004,.022)*s)
    # Index lines and hazard hatch on the leading cowling.
    for j in range(4):
        v=(.69+.036*j)*s
        g.skin(lambda x,a:cyl(x,a,.0165),[.471,.619-.026*j],lin(v,v+.011*s,2),D,s<0)
    for j in range(3):
        v=1.751*s
        g.skin(lambda x,a:cyl(x,a+.588*(x-.56)*s,.0162),[.561+j*.058,.589+j*.058],lin(v,v+.201*s,6),D,s<0)
    # Duct access bridge and electrical sockets.
    wall=V((0,.93*s,.367)).normalized()
    a=math.atan2(wall.y,wall.z)
    rr=Matrix.Rotation(-a,3,'X')
    base=V((-.089,0,0))
    g.box(base+wall*.758,(.293,.171,.023),K,rr,corner=.024)
    g.box(base+wall*.771,(.264,.146,.018),M,rr,corner=.02)
    for k in (-1,1):
        q=base+wall*.773+X*.076*k
        g.lathe(q,wall,[(-.013,.062),(.023,.062),(.028,.053),(.028,.039),(.019,.034)],[T,STEEL,BR,COAL],18)
        g.tube(q+wall*.024,q+wall*.039,.019,K,n=6)
    g.commit(hub.name+' | Cobalt heat seams, injector annulus and wear',hub)



def _motor(g,s):
    ident=('Port' if s>0 else 'Star')+'Motor'
    hub=g.pivot(ident,(-.65,2.75*s,.09))
    def eng(axis,profile,cols,n=72,caps=False,flat=()):
        g.lathe((0,0,0),axis,profile,cols,n,caps=caps,flat=flat)
    profile=[(-1.16,.704),(-1.085,.747),(-.618,.781),(-.553,.762),(-.51,.694),(-.463,.679),
             (.264,.713),(.29,.777),(.34,.788),(.49,.793),(.968,.783),(1.076,.773),
             (1.134,.782),(1.289,.752),(1.331,.729),(1.346,.681),(1.331,.647),(1.291,.626),
             (1.211,.622),(1.123,.609),(.88,.589),(.817,.584),(.782,.551),(.731,.534)]
    eng(X,profile,[COAL,T,T,T,K,T,K,T,T,T,T,T,M,STEEL,M,T,COAL,COAL,T,COAL,K,T,K],88)
    eng(X,[(.671,.575),(.69,.58),(.691,.552),(.696,.551),(.697,.432),(.701,.402),(.707,.189),(.73,.182)],
        [K,K,ICE,VIOLET*.45,K,COAL,T],72,True)
    eng(X,[(.701,.199),(.737,.211),(.783,.217),(.816,.212),(.859,.207),(.916,.181),(.982,.149),(1.05,.098),(1.082,.05),(1.088,.012)],
        [T,M,COAL,K,M,M,T,M,STEEL],56,True)
    eng(X,[(.814,.212),(.825,.213),(.833,.212)],ICE,52)
    eng(X,[(.894,.587),(.923,.593),(.958,.595)],T,72)
    for deg in lin(0,TAU,38)[:-1]:
        g.box((1.02,.594*sin(deg),.594*cos(deg)),(.128,.026,.011),T,rot=(-deg,0,0))
    eng(-X,[(1.035,.615),(1.13,.649),(1.205,.648),(1.258,.639),(1.29,.56),(1.429,.514),(1.447,.477),
            (1.448,.451),(1.391,.431),(1.323,.418),(1.268,.393),(1.082,.384)],
        [COAL,T,BR,COAL,COAL,M,T,COAL,BR,T,COAL],72)
    eng(-X,[(1.037,.393),(1.154,.403),(1.157,.369),(1.198,.343),(1.204,.298),(1.187,.228),(1.156,.201),(1.148,.055)],
        [K,VIOLET,ICE,CORE,ICE,VIOLET,ICE],72,True)
    def petal(x,a,d=0):
        r=.663-(x-1.235)*.545+d
        return V((-x,r*sin(a),r*cos(a)))
    for j in range(18):
        a=j*TAU/18
        g.sheet(petal,1.225,1.494,a,a+TAU/18,BR if j%3==1 else M*.69,2,3,True,.003,.009,.009,.59)
        g.box((-1.231,.668*sin(a),.668*cos(a)),(.12,.045,.057),T,(-a,0,0))
        g.tube((-1.136,.713*sin(a),.713*cos(a)),(-1.322,.619*sin(a),.619*cos(a)),.0133,STEEL,n=7)
        g.box((-1.309,.416*sin(a),.416*cos(a)),(.137,.028,.015),VIOLET,(-a,0,0))
    g.commit(ident+' | Bell, shroud, inlet lip and diffuser',hub)
    for j in range(23):
        a=j*TAU/23
        def blade_at(r,t):
            b=a-.39*(r-.193)+.245*t+.083*sin((r-.2)*9.44)
            x=.776+.103*(t-.5)+.044*(r-.2)**2+.053*sin(pi*t)
            return V((x,r*sin(b),r*cos(b)))
        g.skin(blade_at,lin(.191,.571,6),lin(0,1,4),M if j%4 else BR,True)
        g.skin(blade_at,lin(.192,.569,5),[.949,1.],STEEL,True)
    rotor=g.commit(ident+' | Compressor rotor',hub)
    rotor.rotation_euler.x=0.
    rotor.keyframe_insert(data_path='rotation_euler',index=0,frame=1)
    rotor.rotation_euler.x=s*TAU*932.521
    rotor.keyframe_insert(data_path='rotation_euler',index=0,frame=1081)
    _linear(rotor)
    def cyl(x,a,d=0):
        r=curve(profile[:12],x)[0]+d
        return V((x,r*sin(a),r*cos(a)))
    for x0,x1,steps,base,phase in [(-1.103,-.649,9,O,.172),(.326,.992,10,O,.315)]:
        for j in range(steps):
            a=phase+j*TAU/steps
            b=a+TAU/steps
            col=base*g.r.uniform(.788,1.063)
            if j==steps-1 and x0>0:col=O
            if j in (4,5) and x0<0:col=R
            g.sheet(cyl,x0,x1,a,b,col,4,7,False,.006,.014,.006)
            for x in [x0+.041,x1-.041]:
                for y in [a+.056,b-.056]:
                    g.button(cyl(x,y,.0145),V((0,sin(y),cos(y))),.013,M)
            if j%3!=0:
                H=(a+b)/2
                g.box(cyl(x0+.084,H,.013),(.141,.08,.026),R,(-H,0,0),.014)
                g.box(cyl(x0+.081,H,.027),(.101,.026,.012),COAL,(-H,0,0),.006)
    for x0,x1,rad,C in [(-1.132,-1.097,.759,M),(-.647,-.616,.797,T),(-.616,-.572,.798,COAL),
                        (.291,.33,.8,T),(.991,1.037,.802,R),(1.037,1.064,.797,STEEL)]:
        eng(X,[(x0-.002,rad-.026),(x0,rad),(x1,rad),(x1+.003,rad-.026)],[T,C,T],72)
    for j in range(9):
        a=.172+j*TAU/9;b=a+TAU/9
        g.skin(lambda x,y:cyl(x,y,.0148),[-.984,-.851],lin(a+.015,b-.015,8),W*.849)
    for j in range(1,6):
        a=s*(1.152+j*.048)
        g.box(cyl(.797,a,.017),(.207,.029,.021),K,(-a,0,0))
        g.box(cyl(.789,a,.029),(.213,.013,.008),T,(-a,.011,0))
    for j in range(2):
        x=.354+.047*j
        g.skin(lambda u,v:cyl(u,v,.0149),[x,x+.029],lin(s*1.803,s*2.141,8),W*.876,s<0)
    g.commit(ident+' | Segmented heat shields and cowling',hub)
    for i in range(36):
        a=i*TAU/36;g.box((-.157,.7*sin(a),.7*cos(a)),(.739,.041,.049),T,(-a,0,0))
    for x,r in [(-.549,.732),(-.482,.747),(-.348,.755),(.163,.746),(.206,.757)]:
        eng(X,[(x-.026,r-.053),(x-.024,r),(x+.011,r),(x+.012,r-.056)],[COAL,M,T],60)
    def belt(x,a,d=0):
        r=.745+d
        return V((x,r*sin(a),r*cos(a)))
    for j in range(7):
        a=.472+j*TAU/7;b=a+TAU/7
        g.sheet(belt,-.336,.157,a,b,BR if j%3 else M,3,6,False,.004,.013,.012,.589)
        for k in [-.308,.125]:
            g.button(belt(k,a+.12,.0139),V((0,sin(a+.12),cos(a+.12))),.015,T)
    for index,t in enumerate((-.258,.117,.218,2.248,2.397)):
        a=t*s;r=.03 if index==0 else .015
        p=lambda x,f:V((x,f*sin(a),f*cos(a)))
        g.cable([p(-.814,.78),p(-.764,.842),p(-.69,.855),p(.216,.855),p(.364,.832),p(.463,.787)],r,STEEL if index%2 else COAL,10)
        for x in (-.584,.237):
            g.tube(p(x,.855),p(x+.065,.855),r+.011,M if index%2 else BR,n=8)
            g.tube(p(x+.011,.855),p(x+.039,.855),r+.015,COAL,n=8)
        for x in (-.74,.36):g.box(p(x,.818),(.1,.112,.088),T,(-a,0,0),.012)
    g.lathe((0,0,0),-Y*s,[(.551,.357),(.758,.384),(.786,.377),(.827,.334),(.846,.276),(.884,.262)],
            [T,COAL,M,T,STEEL],40,True)
    for j in range(10):
        a=j*TAU/10;g.button((.322*sin(a),-.821*s,.322*cos(a)),-Y*s,.023,STEEL,True)
    for a in [s*1.659,s*1.781]:
        g.box(cyl(-.783,a,.017),(.172,.039,.027),T,(-a,0,0),.012)
        g.box(cyl(-.783,a,.032),(.126,.024,.019),LIME if s<0 else REDLED,(-a,0,0),.01)
    g.commit(ident+' | Oil galleries, bypass belts and gimbals',hub)
    _jet_details(g,s,hub,cyl)
def _linear(o):
    try:
        a=o.animation_data.action
        for lay in a.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
    except Exception:pass



def _aero(g):
    def fin(pts,h,c):g.prism([(x,0,z)for x,z in pts],Y*h,c,.17)
    fin([(-4.055,.392),(-4.085,1.758),(-3.741,1.758),(-2.62,.549)],.164,O)
    fin([(-4.107,1.756),(-4.116,1.845),(-3.825,1.845),(-3.74,1.756)],.182,COAL)
    fin([(-4.103,.477),(-3.911,.718),(-2.575,.718),(-2.445,.566)],.284,R)
    fin([(-3.975,.19),(-4.253,-.482),(-3.644,-.467),(-2.822,-.033)],.151,R)
    g.box((-4.06,0,1.869),(.111,.085,.048),REDLED,corner=.014)
    for s in (-1,1):
        g.prism([(x,s*.083,z) for x,z in [(-4.05,1.275),(-4.06,1.429),(-3.455,1.429),(-3.306,1.275)]],Y*.003,W)
        g.prism([(x,s*.084,z) for x,z in [(-3.994,1.676),(-3.825,1.674),(-3.921,1.562)]],Y*.004,T)
        g.prism([(x,s*.084,z) for x,z in [(-3.778,1.717),(-3.745,1.717),(-2.79,.682),(-2.843,.692)]],Y*.007,M)
        g.box((-3.776,s*.081,.92),(.377,.012,.187),R,corner=.012)
        for j in range(6):g.box((-3.943+j*.057,s*.092,.928),(.026,.014,.134),COAL,rot=(0,-.237,0))
        for x,z in [(-3.92,1.46),(-3.839,1.452),(-3.68,1.451),(-3.506,1.45),(-3.953,1.23),(-3.973,.797)]:
            g.button((x,.085*s,z),Y*s,.009,T)
    g.tube((-4.091,0,.536),(-4.091,0,1.766),.053,T,n=14)
    for z in [.641,1.218,1.638]:g.tube((-4.091,0,z),(-4.091,0,z+.108),.066,BR,n=14)
    g.commit('Tail | Fixed fin and ventral keel',bevel=.006)
    servo=g.pivot('Tail | Yaw hinge',(-4.093,0,.47))
    fin([(-.033,-.032),(-.356,-.056),(-.421,1.286),(-.035,1.287)],.122,O)
    fin([(-.04,1.286),(-.422,1.286),(-.423,1.37),(-.046,1.37)],.125,COAL)
    fin([(-.038,.806),(-.399,.806),(-.41,.956),(-.038,.956)],.129,W)
    for s in (-1,1):
        for z in (.829,.927,.205,.284,1.15):g.button((-.08,.066*s,z),Y*s,.012,T)
        g.box((-.236,.062*s,.465),(.169,.014,.274),R)
    g.commit('Tail | Rudder',servo,bevel=.008)
    def drive(obj,axis,keys):
        for f,a in keys:
            obj.rotation_euler[axis]=radians(a)
            obj.keyframe_insert(data_path='rotation_euler',index=axis,frame=f)
    drive(servo,2,[(1,2),(36,0),(66,-5),(90,-3),(98,11),(128,-8),(179,-3),(241,5),
                    (266,-12),(295,8),(321,4),(336,-7),(347,2),(421,9),(472,-2),(495,4),(523,-13),
                    (559,8),(590,2),(659,-6),(728,9),(785,-8),(856,14),(899,-11),(944,7),(984,-6),(1047,0),(1080,3)])
    for s in (-1,1):
        name='Port' if s>0 else 'Starboard'
        def deck(points,z,h,c):g.prism([(x,s*y,z) for x,y in points],Z*h,c,.176)
        deck([(-4.127,.148),(-4.131,1.664),(-3.902,1.627),(-3.017,.24)],.39,.124,O)
        deck([(-4.152,1.534),(-4.178,1.688),(-3.932,1.668),(-3.829,1.538)],.394,.133,COAL)
        deck([(-4.131,1.351),(-4.134,1.50),(-3.838,1.498),(-3.736,1.35)],.39,.127,W)
        g.box((-4.054,1.685*s,.398),(.144,.021,.053),REDLED if s>0 else LIME,corner=.006)
        g.tube((-4.14,.225*s,.39),(-4.14,1.574*s,.39),.036,T)
        deck([(-1.61,.658),(.764,.708),(.13,1.824),(-1.312,1.902)],.027,.235,COAL)
        deck([(-1.523,.654),(.619,.729),(.051,1.761),(-1.277,1.807)],.142,.078,O)
        deck([(-1.546,.69),(.627,.738),(.044,1.769),(-1.285,1.819)],-.097,.058,R)
        deck([(-1.255,.703),(-.341,.731),(-.357,1.67),(-1.181,1.69)],.184,.022,O*.877)
        deck([(-.029,.771),(.202,.731),(-.107,1.765),(-.313,1.754)],.177,.016,W)
        deck([(-1.606,.694),(-1.462,.749),(-1.183,1.72),(-1.302,1.839)],.06,.203,STEEL)
        g.box((-.64,1.663*s,.139),(.86,.319,.285),T,corner=.063)
        g.box((-.65,1.739*s,.238),(.698,.209,.205),O,corner=.059)
        g.box((-.65,1.739*s,.34),(.421,.166,.031),R,corner=.034)
        for i in range(4):
            g.box((-.687,(1.054+.113*i)*s,.204),(.646,.086,.032),COAL,corner=.026)
            for j in range(5):g.box((-.919+.115*j,(1.054+.113*i)*s,.216),(.027,.065,.019),M,rot=(0,.369,0))
        for j in range(8):
            g.button((-1.145+j*.154,1.072*s,.198),Z,.014,M)
            g.button((-1.156+j*.154,1.502*s,.198),Z,.014,T)
        g.commit(name+' | Stabilizer, spar and wing shroud',bevel=.009)
        tab=g.pivot(name+' | Elevator hinge',(-4.133,0,.39))
        deck([(-.027,.293),(-.035,1.581),(-.277,1.606),(-.325,.305)],0,.087,O)
        deck([(-.04,1.346),(-.039,1.504),(-.273,1.502),(-.275,1.348)],0,.092,W)
        for j in range(3):g.tube((0,(.393+.462*j)*s,0),(0,(.515+.462*j)*s,0),.046,BR)
        g.commit(name+' | Elevator',tab,bevel=.014)
        drive(tab,1,[(f,b+s*a) for f,b,a in [
           (1,1,2),(41,-4,0),(70,3,6),(94,12,1),(126,-6,-4),(172,3,7),(206,-3,0),
           (242,-16,4),(272,-7,8),(294,2,-6),(311,12,3),(363,-7,-2),(421,4,4),(457,-1,-2),
           (493,-4,1),(542,5,6),(579,-20,0),(623,-10,3),(680,5,-5),(733,-4,7),(804,-7,-3),
           (850,11,5),(879,-9,3),(920,7,-2),(964,-13,-1),(1002,2,6),(1038,5,-3),(1080,0,1)]])
        g.lathe((-.65,0,.09),Y*s,[(1.317,.286),(1.593,.3),(1.616,.313),(1.748,.314),(1.797,.245),(1.911,.239),(1.951,.221)],
                [COAL,T,T,BR,CH,COAL],48)
        for j in (1.477,1.754):g.lathe((-.65,0,.09),Y*s,[(j,.324),(j+.013,.34),(j+.065,.337),(j+.068,.324)],[T,M,T],40)
        for a in lin(0,TAU,12)[:-1]:
            g.tube((-.65+.244*sin(a),1.539*s,.09+.244*cos(a)),(-.65+.244*sin(a),1.796*s,.09+.244*cos(a)),.026,STEEL,n=10)
        for j,(x1,x2,z) in enumerate(((1.115,.052,.058),(-1.929,-1.169,-.042))):
            g.lathe((x1,0,z),Y*s,[(.739,.212),(.972,.239),(1.009,.237),(1.097,.204),(1.116,.147),(1.187,.127)],[T,R,COAL,M,T],32)
            a,b=V((x1,1.12*s,z)),V((x2,1.73*s,.086))
            direction=b-a;size=direction.length
            g.lathe(a,direction,[(0,.091),(.116,.102),(.133,.12),(size*.51,.116),(size*.54,.098),(size*.56,.079),(size-.075,.074),(size-.063,.093),(size,.102)],
                    [T,BR,T,M,COAL,CH,T,STEEL],24)
            for q in [.153,.191,.431,.491]:g.tube(a+direction*q,a+direction*(q+.026),.126,STEEL,n=16)
            g.tube(b-Z*.153,b+Z*.156,.114,COAL)
            g.tube(b+Z*.152,b+Z*.172,.082,M,n=10)
            g.cable([a+Z*.117,a+direction*.104+Z*.144,a+direction*.438+Z*.179,a+direction*.814+Z*.162,b+Z*.088],.027,K)
            for k in range(3):g.button((x1+.182*cos((k+1)*pi*.25),s*1.096,z+.174*sin((k+1)*pi*.25)),Y*s,.016,STEEL)
        g.commit(name+' | Articulated tilt collars and oleos')
    # Load spreaders under the recovery carriage.
    for s in (-1,1):
        g.box((0,s*.639,.746),(2.068,.407,.105),T,corner=.065)
        g.box((0,s*.668,.686),(1.995,.291,.097),COAL,corner=.061)
        for x in (-.874,-.569,.569,.874):
            g.prism([(x,s*y,z)for y,z in [(.476,.756),(.835,.755),(.828,.521),(.731,.43),(.543,.477)]],X*.142,R)
            g.button((x,s*.838,.622),Y*s,.038,STEEL,True)
        g.cable([(x,s*.828,.694)for x in lin(-.856,.856,9)],.024,CH)
    g.commit('Airframe | Load spreaders',bevel=.008)

def build_ship(ship):
    """Attach complete tiltjet to an existing Empty. Pilot and catch deck are independent."""
    g=_FieldShop(ship)
    _fuselage(g)
    _canopy(g)
    _cockpit(g)
    _aero(g)
    _belly(g)
    _finish(g)
    for s in [-1,1]:_motor(g,s)
    return ship



# --- Second livery -------------------------------------------------------
# The maintenance charts below are generated once, then packed into the file.
# R: accumulated grime, G: coating loss, B: negative/positive stencil ink.
# Coordinates are measured in metres and registered to the original panel cuts.
# Capturing a chart per-corner keeps all 32 source objects and pivots intact.
import numpy as np

class _Maintenance:
    def __init__(self,width,height,x0,x1,y1,seed):
        self.w=width; self.h=height; self.x0=x0
        self.sx=width/(x1-x0); self.sy=height/y1
        self.rng=Random(seed); self.ns=np.random.default_rng(seed+83)
        self.r=self.rng.uniform
        self.buf=np.zeros((height,width,4),np.float32)
        self.buf[:,:,2]=.5; self.buf[:,:,3]=1.
        self.rand=self.ns.random
        self.fracture=False
    def pack(self,name):
        im=bpy.data.images.new('Kestrel | '+name,width=self.w,height=self.h,alpha=True,float_buffer=False)
        im.colorspace_settings.name='Non-Color'
        im.alpha_mode='CHANNEL_PACKED'
        im.pixels.foreach_set(self.buf.ravel())
        im.update()
        im.pack()
        return im
    def pen(self,layer,xa,ya,xb,yb,width,tone,soft=.85,taper=0,drift=.1,chop=.15,fade=0):
        """Deposit a short worn stroke. Limit work to the footprint on the chart."""
        if abs(yb-ya)*self.sy>abs(xb-xa)*self.sx:
            vert=True; n,m=self.h,self.w
            x1=ya*self.sy; x2=yb*self.sy
            y1=(xa-self.x0)*self.sx; y2=(xb-self.x0)*self.sx
            rad=width*self.sx
        else:
            vert=False; n,m=self.w,self.h
            x1=(xa-self.x0)*self.sx; x2=(xb-self.x0)*self.sx
            y1=ya*self.sy; y2=yb*self.sy
            rad=width*self.sy
        rad=max(.59,rad)
        start=max(0,int(min(x1,x2)));stop=min(n,int(max(x1,x2))+1)
        bottom=max(0,int(min(y1,y2)-rad*1.9-1));top=min(m,int(max(y1,y2)+rad*1.9+2))
        if start>=stop or top<=bottom:return
        N=stop-start
        t=np.clip((np.arange(start,stop,dtype='f')+.5-x1)/(x2-x1 if abs(x2-x1)>.001 else 1),0,1)
        cent=y1+t*(y2-y1)
        if drift and N>3:
            period=self.r(3.31,10.5)
            cent+=drift*rad*(.72*np.sin(t*period+self.r(0,6.27))+.41*np.sin(t*23.9)+.18*(self.rand(N,dtype='f')-.5))
        r=rad*(1-taper*t)
        if chop:
            d=self.rand(N,dtype='f')-.5
            if N>19:
                count=max(4,N//8)
                rough=np.interp(t,np.linspace(0,1,count),self.rand(count,dtype='f')-.5)
                d=.358*d+.783*rough
            r*=1+chop*(1.46*d+.55*np.sin(t*18.1))
        if self.fracture and N>8:
            # Break and narrow the tracks where the rock first catches or loses contact.
            tip=np.minimum(t*9.1,(1-t)*12.8)
            r*=np.minimum(1,.048+.917*tip)
        yy=np.arange(bottom,top,dtype='f')+.5
        msk=np.clip((r-np.abs(yy[:,None]-cent))/(rad*soft+.51)+.018,0,1)
        if chop:msk*=1+(self.rand(msk.shape,dtype='f')-.5)*min(1.5,chop*2.05)
        if fade:msk*=1-fade*t
        if self.fracture and N>8:msk*=np.minimum(1,.309+tip)
        if vert:area=self.buf[start:stop,bottom:top,layer].T
        else:area=self.buf[bottom:top,start:stop,layer]
        np.maximum(area,msk*tone,out=area)
    def stain(self,x,y,length,rad,strength=.59,drop=0):
        """Burnt lubricant carried back by airflow. Short gravity trails beside the source."""
        r=self.r
        self.pen(0,x+rad*.41,y,x-length,y+drop,rad*1.8,strength*.7,.978,.22,.107,.274,.891)
        self.pen(0,x,y,x-length*r(.33,1.018),y+drop,rad*.59,strength,.681,.82,.43,.313,.749)
        if strength>.45:
            for i in (1,2):
                yy=y+rad*r(-.53,.53)
                self.pen(0,x,yy,x-length*r(.203,.95),yy+drop*.72,rad*r(.085,.217),strength*r(.47,1.19),.32,.61,.226,.331,.773)
            if r(.0,1)<.41:
                self.pen(0,x,y,x-r(.001,.021),y-r(.03,.122),rad*.21,strength*.711,.52,.507,.22,.371,.894)
    def spall(self,x,y,length,width,slope=.06,k=1):
        """Clusters of irregular primer fragments with an abraded wake."""
        r=self.r
        self.pen(0,x+.5*length,y,x-.71*length,y-slope*length,width*1.63,.53*k,.916,.48,.311,.38,.536)
        self.pen(1,x+.44*length,y,x-.46*length,y-slope*length,width*.666,.919*k,.323,.27,.543,.59,.068)
        for j in range(self.rng.randrange(2,6)):
            px=x+r(-.58,.508)*length
            py=y+r(-.83,.886)*width+slope*(px-x)
            l=length*r(.087,.87)
            self.pen(1,px,py,px-l,py-slope*l,width*r(.081,.331),k*r(.617,1),.15,.479,.451,.38)
    def seam(self,xa,ya,xb,yb,d=.024,scale=.478):
        r=self.r
        self.pen(0,xa,ya,xb,yb,d*1.48,scale*.649,.961,.059,.1,.307)
        self.pen(0,xa,ya,xb,yb,d*.473,scale,.716,.073,.073,.287)
        if r(.0,1)<.29:
            p=r(.06,.95)
            self.spall(form(xa,xb,p),form(ya,yb,p),r(.028,.098),r(.004,.018),r(-.36,.312))
    def halo(self,x,y,size=.016):
        self.pen(0,x-size*1.261,y,x+size*1.342,y,size*1.49,.61,.824,.125,.126,.163)
        if self.r(.0,1)<.35:self.stain(x,y,self.r(.062,.227),size*.868,.54,-self.r(.0,.031))
    def ink(self,p,x,y,w,h,sgn=1):
        i=max(0,round((x-w/2-self.x0)*self.sx));j=min(self.w,round((x+w/2-self.x0)*self.sx))
        a=max(0,round((y-h/2)*self.sy));b=min(self.h,round((y+h/2)*self.sy))
        if j<=i or b<=a:return
        z=self.buf[a:b,i:j,2]
        z[:]=.5+.5*p
    def label(self,msg,x,y,h,sgn=1,p=-.87):
        """Original 5x7 flight-line stencil. sgn keeps lettering upright on both flanks."""
        patterns={
            'A':(14,17,17,31,17,17,17),'B':(30,17,17,30,17,17,30),
            'C':(15,16,16,16,16,16,15),'D':(30,17,17,17,17,17,30),
            'E':(31,16,16,30,16,16,31),'F':(31,16,16,30,16,16,16),
            'G':(14,17,16,23,17,17,14),'H':(17,17,17,31,17,17,17),
            'I':(14,4,4,4,4,4,14),'J':(7,2,2,2,2,18,12),
            'K':(17,18,20,24,20,18,17),'L':(16,16,16,16,16,16,31),
            'M':(17,27,21,21,17,17,17),'N':(17,25,25,21,19,19,17),
            'O':(14,17,17,17,17,17,14),'P':(30,17,17,30,16,16,16),
            'Q':(14,17,17,17,21,18,13),'R':(30,17,17,30,20,18,17),
            'S':(15,16,16,14,1,1,30),'T':(31,4,4,4,4,4,4),
            'U':(17,17,17,17,17,17,14),'V':(17,17,17,17,17,10,4),
            'W':(17,17,17,17,21,21,10),'X':(17,17,10,4,10,17,17),
            'Y':(17,17,10,4,4,4,4),'Z':(31,1,2,4,8,16,31),
            '0':(14,17,19,21,25,17,14),'9':(14,17,17,15,1,2,12),
            '-':(0,0,0,31,0,0,0),' ':(0,)*7}
        ypix=max(1,round(h*self.sy/7))
        xpix=max(1,round(h*self.sx/7.9))
        characters=np.array([patterns[c] for c in msg],dtype=np.int32)
        mask=((characters[:,:,None]>>np.arange(4,-2,-1).clip(0))&1).transpose(1,0,2)
        mask[:,:,5]=0
        mask=np.repeat(np.repeat(mask[::-1,:,:].reshape(7,-1)[:,::sgn],ypix,0),xpix,1)
        H,W=mask.shape
        j=round((x-self.x0)*self.sx-W*.5);i=round(y*self.sy-H*.5)
        if i<0 or j<0 or i+H>=self.h or j+W>=self.w:return
        dst=self.buf[i:i+H,j:j+W,2]
        dst[mask>0]=.5+.5*p
        return W/self.sx,H/self.sy
    def code(self,x,y,size,sgn=1,p=-.75):
        r=self.r
        for j,l in enumerate((1,.667,.816,.51)):
            self.ink(p,x-.5*sgn*(1-l)*size,y-j*.083*size,l*size,size*(.066 if not j else .031))
        for k in range(8):
            self.ink(p,x+size*(.623+k*.047)*sgn,y-.121*size,size*r(.01,.034),size*r(.18,.279))
    def tag(self,msg,x,y,h,sgn=1,p=-.85):
        w,height=self.label(msg,x,y,h,sgn,p)
        self.ink(p,x,y-.817*height,w,height*.121)
        self.ink(-p,x-.411*w*sgn,y-.817*height,.178*w,height*.121)
    def flecks(self,n,rect):
        xa,xb,ya,yb=rect
        ns=self.ns
        ii=ns.integers(int((xa-self.x0)*self.sx),int((xb-self.x0)*self.sx),n)
        jj=ns.integers(int(ya*self.sy),int(yb*self.sy),n)
        q=self.rand(n,dtype='f')**2
        self.buf[jj,ii,0]=np.maximum(self.buf[jj,ii,0],q*.86)
        self.buf[jj[:n//9],ii[:n//9],1]=self.rand(n//9,dtype='f')
    def bake(self,name):
        # Mineral dust and oxidized joints remain under the bare metal chips.
        np.clip(self.buf,0,1,out=self.buf)
        return self.pack(name)



_SKIN=2.72
_BAND=.772*TAU

def _body_ordinates(s,v):
    return .08+(2.88 if s>0 else 0)+(1-v)*_SKIN

def _body_chart(panels):
    t=_Maintenance(3072,1728,-4.64,5.6,5.76,452)
    r=t.r
    def y(v):return _body_ordinates(s,v)
    for s,x0,x1,v0,v1 in panels:
        strength=r(.428,.692) if v0 else r(.31,.515)
        t.seam(x0,y(v0),x1,y(v0),r(.019,.042),strength)
        t.seam(x0,y(v0),x0,y(v1),r(.023,.057),strength)
        if x1-x0<.486:continue
        # Dust caught behind each forward screw and thin black seepage at the split.
        for v in lin(v0+(v1-v0)*.11,v0+(v1-v0)*.89,1 if v0==0 else 3):
            t.halo(x0+.026,y(v),r(.011,.024))
        if v0>=.057:
            for k in range(t.rng.randrange(1,5)):
                v=r(v0,v1)
                if r(0,1)<.33:t.spall(x0+r(.001,.024),y(v),r(.018,.144),r(.006,.029),r(-.267,.345))
                else:t.stain(x0,y(v),r(.072,.48),r(.007,.024),r(.223,.606),r(-.035,.01))
        if x0>1.9 or x0<-2.51:
            x=r(x0+.041,x1-.036)
            t.spall(x,y(v0),r(.033,.147),r(.004,.018),r(-.169,.153))
    for s in (-1,1):
        # The first two vents sit aft of the cockpit door. Dirt leaves their aft lip.
        for x,v,w in [(-2.04,.481,.345),(.86,.446,.284),(1.38,.407,.562),
                    (2.223,.368,.248),(3.305,.257,.412),(4.069,.387,.295),
                    (-.23,.617,.434),(1.532,.635,.542)]:
            t.stain(x+w*.334,y(v),w*2.286,.126,.601,-.024)
            for i in range(6):
                py=y(v)+r(-.059,.052)
                t.stain(x-.431*w,py,r(.139,.605),r(.008,.039),r(.522,.887),r(-.046,.01))
            t.spall(x-.41*w,y(v)+.061,.082,.013,.24)
        # Oil film around the main actuator and pylons. Deposits thicken in the lee.
        for x,v in ((-1.917,.406),(1.106,.419),(-2.076,.123),(-2.946,.121),(.984,.205),(-1.029,.204)):
            t.stain(x,y(v),.788,.113,.558,-.056)
            for i in range(7):
                xx=x+r(-.104,.039);yy=y(v)+r(-.075,.083)
                t.stain(xx,yy,r(.126,.627),r(.008,.037),r(.361,.726),r(-.039,.017))
        for v in (.158,.242,.312,.617,.871):
            for j in range(4):
                x=r(-2.442,4.78)
                t.stain(x,y(v)+r(-.173,.173),r(.162,.684),r(.017,.058),r(.127,.297),r(-.033,.066))
        # Fasteners on the underside and chipped seams along the service rail.
        for x0,x1,v in [(2.54,3.56,.284),(-2.31,-1.383,.061),(-3.376,-2.994,.558),(.915,1.884,.767),(2.6,3.303,.581)]:
            for x in lin(x0,x1,round((x1-x0)/.115)):t.halo(x,y(v),.0138)
        for k in range(24):
            v=r(.08,.677);x=r(-4.114,5.131)
            t.spall(x,y(v),r(.039,.155),r(.007,.024),r(-.306,.314),r(.611,.932))
        # Deeper impact nicks where leading edges meet access doors.
        for x,v,w in ((4.523,.093,.126),(3.781,.07,.117),(4.279,.286,.131),(1.877,.088,.125),
                     (1.106,.115,.106),(-1.423,.061,.139),(-2.31,.271,.118),(-3.322,.499,.178),
                     (-2.613,.224,.14),(-.546,.029,.227),(.793,.207,.187),(3.066,.54,.149)):
            t.spall(x,y(v),w,r(.016,.047),r(-.223,.147))
        # Crew marks and caution placards are painted onto the underlying doors.
        t.tag('RESCUE',-1.726,y(.325),.061,-s,-.914)
        t.tag('NO STEP',-2.562,y(.044),.042,-s,-.879)
        t.tag('NO STEP',1.392,y(.04),.043,-s,-.833)
        t.tag('LIFT',3.222,y(.428),.039,-s,-.924)
        t.tag('PULL',3.99,y(.268),.028,-s,.775)
        t.label('SAR',1.814,y(.171),.043,-s,-.879)
        for x,v,m,p in ((2.83,.437,.058,.669),(3.441,.148,.127,-.673),(1.789,.196,.073,-.736),
                        (-3.047,.468,.105,-.788),(4.164,.53,.107,-.746),(-.121,.707,.119,.659),
                        (-2.882,.157,.136,-.842),(-1.591,.191,.098,-.782),(.981,.346,.093,.778),
                        (1.173,.526,.137,-.807),(1.904,.639,.123,-.821),(-.278,.082,.093,-.831)):
            t.code(x,y(v),m,-s,p)
        # A broken set of datum ticks on the rescue carriage.
        for u in (-.882,.664):
            for j in range(6):
                x=u+.038*j
                t.ink(-.69,x,y(.041),.009,.023 if j in (0,5) else .013)
        for x,v in ((4.207,.111),(2.398,.148),(3.552,.348),(1.836,.276),
                       (1.064,.132),(-1.435,.092),(-3.152,.238),(-2.31,.63),
                       (1.861,.578),(3.787,.766),(4.432,.51)):
            t.spall(x,y(v),.131,.029,r(-.157,.135))
            t.stain(x,y(v),.237,.04,.429,-.026)
        t.flecks(18379,(-4.471,5.483,y(.928),y(.002)))
    return t.bake('Airframe seams, stencil ink and fuel deposits')

def _motor_chart(s):
    name='Port' if s>0 else 'Starboard'
    t=_Maintenance(1152,1920,-1.54,1.46,_BAND,1644+s*231)
    r=t.r
    def y(a):return (_BAND*.75-.772*a)%_BAND
    # Raised lips, hatches, screws and the bronze center band's pressure joints.
    for x1,x2,n,phase in ((.326,.992,10,.315),(-1.103,-.649,9,.172),(-.336,.157,7,.472)):
        for j in range(n):
            a=phase+TAU*j/n
            v=y(s*a)
            t.seam(x1,v,x2,v,.046,.678)
            if x1<-.5:t.seam(x1,v-.003,x2,v-.003,.015,.78)
            for u in (a+.056,a+TAU/n-.056):
                b=y(s*u)
                for x in (x1+.041,x2-.041):
                    t.halo(x,b,r(.017,.028))
            for i in range(4):
                x=r(x1,x2)
                t.spall(x,v+r(-.012,.014),r(.027,.116),r(.005,.021),r(-.292,.381),r(.79,1))
            if j%3:
                v=y(s*(a+pi/n))
                t.stain(x1+.157,v,.27,.052,.575,-.018)
                t.stain(x1+.093,v-.011,.413,.019,.823,-.014)
                t.spall(x1+.129,v+.031,.054,.014,.236)
            t.stain(x2,y(s*(a+pi/n)),.288,.045,.308,-.036)
            for i in range(6):
                u=y(s*(a+r(.013,TAU/n-.02)))
                t.stain(x2,u,r(.069,.429),r(.004,.025),r(.296,.662),r(-.027,.018))
    # The fairing is hotter at the rear. Oil and scorch follow the small bleed ports.
    for x in (-1.118,-.648,-.574,-.337,.156,.293,.329,.998,1.046,1.122,1.273):
        t.seam(x,0,x,_BAND,.03,.567)
        for j in range(12):
            v=r(.025,_BAND-.016)
            t.spall(x,v,r(.022,.109),r(.006,.029),r(-.48,.354),r(.56,.938))
    # Access bridge, lower balance pipe junctions and the bleed-air slits.
    for x,a,w in ((-.13,1.196,.096),(.782,1.296,.081),(.367,2.225,.071),(-.742,2.271,.086),
                  (.357,.163,.104),(-.764,.207,.109),(-.764,-.258,.085),(.367,-.258,.091)):
        v=y(a)
        t.stain(x+.117,v,.663,w,.548,-.024)
        for i in range(9):
            t.stain(x+r(-.11,.054),v+r(-w,w),r(.139,.491),r(.004,.032),r(.324,.838),r(-.038,.011))
    for i in range(5):
        a=1.2+i*.048
        t.stain(.75,y(a),r(.312,.425),.013,.681,r(-.018,.009))
    # Heat-tinted petals are stained individually, with blackened seams and streaked welds.
    for j in range(18):
        v=y(j*TAU/18)
        t.seam(-1.49,v,-1.217,v,.038,.919)
        t.seam(1.098,v,1.337,v,.021,.691)
        for theta in (j*TAU/18+.117,j*TAU/18+.249):
            v=y(theta)
            t.stain(-1.224,v,.298,.094,r(.491,.864),r(-.018,.021))
            t.stain(1.31,v,.212,.043,r(.287,.592),r(-.012,.012))
        for i in range(10):
            u=y((j+r(.023,.977))*TAU/18)
            t.stain(-1.472+r(0,.014),u,-r(.095,.338),r(.004,.021),r(.342,.811),r(-.023,.026))
        t.halo(1.167,v,.019)
    t.seam(-1.459,.0,-1.459,_BAND,.129,.894)
    for j in range(39):
        x=r(.339,.991) if j%2 else r(-1.067,-.651)
        t.spall(x,y(r(-.527,2.991)),r(.016,.114),r(.006,.028),r(-.394,.413),r(.621,1.063))
    # Extra abrasion at pipe roots, raised locks and the leading lip.
    for x,a,length in ((.973,.519,.123),(.792,.181,.131),(.982,1.563,.123),(.621,2.173,.108),
                  (.362,1.018,.139),(-.678,.228,.132),(-.893,.582,.139),(-1.076,.986,.108),
                  (-.849,2.531,.122),(-.704,1.412,.097),(.577,-.152,.131),(-.871,-.276,.144)):
        t.spall(x,y(a),length,r(.025,.052),r(-.329,.268))
    t.tag('INLET',.72,y(.929),.043,-s,-.897)
    t.tag('HOT',-.918,y(1.053),.035,-s,-.89)
    t.label('SAR',-.764,y(.393),.036,-s,-.84)
    t.tag('LIFT',.745,y(2.558),.039,-s,.711)
    for x,a,m,p in ((.585,1.43,.065,-.842),(.784,.437,.082,-.886),(.836,1.938,.091,-.885),
                    (-.763,1.248,.093,-.882),(-.784,.54,.061,-.779),(-.813,2.031,.08,.763),
                    (-.039,.305,.112,.623),(.014,1.854,.121,.73),(-.238,1.456,.067,.828)):
        t.code(x,y(a),m,-s,p)
    # Alignment marks crossing the case, offset from the stamped exhaust warning.
    for a in (.026,1.023,2.822,4.194):
        t.ink(.792,.234,y(a),.144,.011)
        t.ink(.868,-.568,y(a),.122,.011)
    for x,a in ((.879,.326),(-.741,.577),(.837,2.342),(.694,1.617),(-.798,1.224),(.631,.82)):
        t.spall(x,y(a),.115,.027,-.291)
        t.stain(x+.028,y(a),.142,.041,.58,.027)
    # Turbocharger casing: fretting around the bypass belt, runoff from bleed connections.
    for j in range(7):
        a=.472+TAU*j/7
        for i in range(14):
            v=y(s*(a+r(.14,.886)))
            t.stain(-.31,v,-r(.046,.197),r(.004,.018),r(.234,.752),r(-.028,.019))
            t.stain(.143,v,r(.039,.142),r(.005,.027),r(.262,.737),r(-.019,.017))
    for x in (-.166,-.013):
        t.stain(x,y(1.259),.238,.051,.744,-.018)
        t.pen(0,x,y(1.205),x-.051,y(1.407),.014,.801,.57,.67,.21,.281,.794)
    for j in range(18):
        v=y(j*TAU/18)
        for k in range(9):
            q=v+r(-.114,.138)
            t.pen(0,-1.494,q,-1.268+r(-.067,.049),q+r(-.008,.012),r(.003,.019),r(.541,.957),.378,.62,.142,.239,.596)
    t.flecks(18091,(-1.484,1.314,.0,_BAND-.01))
    return t.bake(name+' | Heat staining, access marks and foil wear')

def _impact_chart():
    """A surface-space scrape. Brightest cuts follow the rotor axis, interrupted at the recessed belt."""
    h=_BAND/6
    t=_Maintenance(1792,480,-1.54,1.46,h,379)
    t.buf[:,:,2]=0;t.fracture=True
    r=t.r
    def path(off,x):
        return h*.5+off+.011-.048*x+.012*(x-.193)**2+.003*sin(7.41*x)
    def groove(x1,x2,offset,w,opacity,polish):
        a=path(offset,x1);b=path(offset,x2)
        t.pen(0,x1,a,x2,b,w*1.839+.009,.915,.68,.33,.294,.446,.17)
        t.pen(1,x1-.006,a,x2+.014,b,w,opacity,.441,.276,.266,.423,.267)
        for k in range(11):
            dx=r(.0,.413)*(x1-x2)
            u=x1-dx;v=x2+r(.0,.455)*(x1-x2)
            dz=r(-.817,.841)*w
            q=form(a,b,dx/(x1-x2))+dz
            z=form(a,b,(x1-v)/(x1-x2))+dz
            t.pen(2,u,q,v,z,r(.001,.0045),polish*r(.162,1.02),.025,.473,.11,.326)
    # Metal is ripped away at the highest spot of the forward cowling.
    groove(1.249,.298,.021,.029,1.,.938)
    groove(1.189,.471,.071,.015,.931,.721)
    groove(1.168,.356,-.041,.023,.917,.893)
    groove(1.069,.43,-.104,.009,.866,.801)
    groove(.99,.549,.095,.004,.764,.554)
    groove(.892,.529,-.151,.005,.921,.627)
    # Second brush with the narrower aft shroud after clearing the belt.
    groove(-.606,-1.007,-.01,.019,.89,.776)
    groove(-.595,-.891,-.049,.008,.913,.751)
    groove(-.623,-1.083,.024,.004,.887,.783)
    for x0,x1,n,f in ((.315,1.239,88,1.),(-1.076,-.599,42,.719),(-.271,.226,17,.207)):
        for j in range(n):
            off=r(-.174,.127)*f
            x=r(x0+.047,x1)
            xend=max(x0-.022,x-r(.036,.714))
            v=path(off,x);u=path(off,xend)+r(-.009,.009)
            w=r(.00065,.0047)
            t.pen(0,x,v,xend,u,w*2.76+.0044,r(.511,.986)*f,.417,.511,.183,.416,.297)
            t.pen(1,x,v,xend,u,w,r(.69,1)*f,.157,.48,.147,.236,.118)
            if j%4==1:t.pen(2,x,v,xend,u,w*.581,r(.388,1)*f,.06,.26,.163,.135)
            if j%6==0:
                t.spall(x,v,r(.021,.122),r(.006,.028),r(-.07,.269),f)
    # The exposed primer breaks away along jagged edges, not crisp decal boundaries.
    for x0,x1,n,f in ((.366,1.152,116,1),(-.926,-.636,44,.86)):
        for i in range(n):
            x=r(x0,x1)
            y=path(r(-.156,.116)*f,x)
            d=r(.004,.033)
            t.pen(0,x+d*.6,y,x-d,y+.31*d,d*.772,.88,.58,.228,.41,.412,.225)
            t.pen(1,x+d*.42,y,x-.703*d,y+.29*d,d*.367,.897,.37,.31,.44,.35,.141)
    # Fast chips spray off the long cut. Broken mineral streaks only touch the crown of each ring.
    for x0,x1,n,height in ((.213,1.295,685,.184),(-1.142,-.552,221,.104)):
        for j in range(n):
            x=r(x0,x1)
            v=path(r(-height,.811*height),x)
            ar=r(.0011,.0047)
            d=ar*r(.948,5.142)
            t.pen(0,x+d,v,x-d,v+ar*.5,ar*1.23,r(.632,.914),.274,.341,.286,.376)
            t.pen(1,x+d*.386,v,x-d*.34,v+.52*ar,ar,r(.55,1),.113,.613,.256,.22)
    # Project the scratch onto the deep recesses of the lips. The transfer decreases
    # as the shroud rolls away from the wall, retained only in the exposed strips.
    xs=np.arange(t.w,dtype='f')/t.sx+t.x0
    load=np.interp(xs,[-1.54,-1.13,-.993,-.907,-.684,-.586,-.413,-.372,
                    .171,.231,.286,.382,.806,.978,1.051,1.084,1.162,1.248,1.319,1.451],
                  [0,.01,.622,.777,.931,.68,.02,.51,
                    .53,.06,.53,.99,1,.98,.88,.636,.537,.23,.012,0]).astype('f')
    contour=np.sin(xs*12.817)+.47*np.sin(xs*20.13)+.26*np.sin(xs*34)
    # Fracture paths deflect slightly where the shroud flexes.
    offsets=np.rint(contour*1.28).astype(int)
    rows=(np.arange(t.h)[:,None]-offsets[None,:])%t.h
    t.buf[:,:,:3]=t.buf[rows,np.arange(t.w)[None,:],:3]
    t.buf[:,:,0]*=load*.879
    t.buf[:,:,1]*=np.minimum(1,load*1.027)
    t.buf[:,:,2]*=np.minimum(1,load*1.36)
    return t.bake('Starboard | Canyon contact 330')



def _empennage_chart():
    """Two sides of the fixed fin, moving rudder and both horizontal stabilizers.
    Project hinge bearings onto the same drawing as the controls for an unbroken wear pattern.
    """
    t=_Maintenance(1248,1296,-4.62,-.18,4.54,2072)
    r=t.r
    for s in (-1,1):
        def x(v):return v+(2.22 if s>0 else 0)
        def z(v):return v+2.58
        def w(v):return 1.921-v
        t.flecks(15817,(x(-4.546),x(-2.484),.108,4.416))
        # Chafe along the leading edge, pressure plate and hinge line.
        for u,a,v,b in [(-4.085,.458,-4.085,1.776),(-4.123,.463,-4.129,1.78),
                 (-4.478,.43,-4.515,1.75),(-4.5,1.752,-3.741,1.753),(-3.74,1.752,-2.63,.548),
                 (-4.073,.72,-2.59,.719),(-4.256,-.48,-3.645,-.466),
                 (-3.655,-.471,-2.83,-.039),(-4.241,-.452,-3.946,.231)]:
            t.seam(x(u),z(a),x(v),z(b),.046,.693)
            for k in range(8):
                d=r(.03,.97)
                t.spall(x(form(u,v,d)),z(form(a,b,d)),r(.035,.106),r(.008,.023),r(-.58,.322),r(.71,.97))
        for h in (.64,.728,.958,1.224,1.61,1.693):
            t.stain(x(-4.06),z(h),.445,.042,.64,-.025)
            t.stain(x(-4.103),z(h+.024),.331,.012,.791,-.048)
        # Louver soot and hinge grease, hand marks around the rudder inspection door.
        for i in range(16):
            t.stain(x(r(-3.882,-3.641)),z(r(.858,.981)),r(.22,.523),r(.007,.052),r(.391,.803),r(-.079,.027))
        for u,h in ((-3.92,1.46),(-3.839,1.452),(-3.68,1.451),(-3.506,1.45),(-3.953,1.23),(-3.973,.797),
                    (-4.173,1.297),(-4.173,1.397),(-4.173,.675),(-4.173,.754),(-4.173,1.62)):
            t.halo(x(u),z(h),.021)
        for u,h,dx,dh in ((-4.33,.936,.085,.137),(-3.779,.921,.191,.089)):
            for k in (-1,1):
                t.seam(x(u-dx),z(h+k*dh),x(u+dx),z(h+k*dh),.019,.637)
                t.seam(x(u+k*dx),z(h-dh),x(u+k*dx),z(h+dh),.023,.598)
        t.label('PUSH',x(-4.334),z(.984),.042,-s)
        t.code(x(-4.334),z(.921),.087,-s,-.723)
        t.code(x(-3.87),z(1.618),.089,-s,-.631)
        for h in (1.52,1.18,.76):
            t.pen(0,x(-4.467),z(h),x(-3.895),z(h),.004,.692,.137,0,0,.094)
        # Elevator split and leading edge, plus thin access hatches with paired rivet stains.
        for u,a,v,b in ((-4.41,.329,-4.412,1.568),(-4.13,.206,-4.129,1.661),
                   (-4.158,.206,-4.161,1.651),(-3.906,1.609,-3.048,.267),
                   (-4.406,1.517,-3.911,1.52),(-4.133,.58,-3.256,.592)):
            t.seam(x(u),w(a),x(v),w(b),.043,.681)
            for i in range(8):
                d=r(.012,.959)
                t.spall(x(form(u,v,d)),w(form(a,b,d)),r(.022,.079),r(.005,.017),r(-.3,.117))
        for v in (.415,.883,1.347):
            t.stain(x(-4.109),w(v),.272,.063,.72,.009)
        for d in (0,.094,.188,.282,.376,.47,.564):
            t.halo(x(-4.051+d),w(.626),.011)
        t.label('NO STEP',x(-3.815),w(.985),.049,-s)
        t.code(x(-4.269),w(.713),.071,-s,-.899)
        t.seam(x(-4.08),w(1.161),x(-3.687),w(1.161),.013,.529)
    return t.bake('Fin and elevator | Bearing marks and chafe')

def _tail_uv(me,name):
    layer=me.uv_layers.new(name='Weather')
    data=array('f')
    if name.startswith('Tail |'):
        shift=V((-4.093,0,.47)) if 'Rudder' in name else V((0,0,0))
        for f in me.polygons:
            du=2.22 if f.center.y>0 else 0.
            for j in f.vertices:
                x,y,z=me.vertices[j].co+shift
                data.extend(((x+4.62+du)/4.44,(z+2.58)/4.54))
    else:
        dx=-4.133 if 'Elevator' in name else 0
        for i in me.loops:
            x,y,z=me.vertices[i.vertex_index].co
            if x+dx<-2.74:data.extend(((x+dx+4.62+(2.22 if y>0 else 0))/4.44,(1.921-abs(y))/4.54))
            else:data.extend((.0008,.0012))
    layer.data.foreach_set('uv',data)
    me.update()



def _actuator_chart():
    """Each oleo has an individual pressure seal, retaining rings and a clean chrome piston."""
    t=_Maintenance(848,480,-.72,1.22,2.0,442)
    r=t.r
    for i in (0,1):
        for k in (-.24,-.187,-.116,-.011,.102,.151,.183,.419,.506,.561,.91,.956):
            t.seam(k,i+.006,k,i+.999,r(.015,.033),r(.498,.739))
            n=14 if k in (.102,.506,.91) else 6
            for j in range(n):
                v=i+r(.003,.992)
                t.stain(k,v,r(.036,.18),r(.004,.018),r(.35,.73),r(-.01,.024))
                if j%5==3:t.spall(k,v,r(.011,.039),r(.003,.018),r(-.246,.137),.764)
        for v in (.042,.137,.323,.391,.867):
            t.stain(.567,i+v,.322,.032,.721,-.014)
        for j in range(4):
            t.ink(.723,.273,i+.54+j*.024,.072-j*.007,.0071)
    return t.bake('Tilt bearings | Gasket seepage and witness bands')

def _actuator_uv(me):
    dat=array('f')
    layer=me.uv_layers.new(name='Weather')
    axes=[]
    for x0,x1,z in ((-1.929,-1.169,-.042),(1.115,.052,.058)):
        base=V((x0,1.12,z))
        direction=V((x1,1.73,.086))-base
        across=Z.cross(direction).normalized()
        normal=direction.cross(across).normalized()
        axes.append((base,direction/direction.length_squared,across,normal))
    for f in me.polygons:
        if -1.034<f.center.x<-.093:
            dat.extend((.0,.0)*len(f.vertices));continue
        i=int(f.center.x>-.092)
        base,axis,across,normal=axes[i]
        pivot=abs(f.center.y)<1.105 and abs(f.center.x-base.x)<.236
        p=[]
        for k in f.vertices:
            x,y,z=me.vertices[k].co
            a=V((x,abs(y),z))-base
            if pivot:
                u=a.y/.61
                v=.5+atan2(a.x,a.z)/TAU
            else:
                u=a.dot(axis)
                v=.5+atan2(a.dot(across),a.dot(normal))/TAU
            p.append(((u+.72)/1.94,v))
        wrap=max(t for u,t in p)-min(t for u,t in p)>.5
        for u,t in p:dat.extend((u,(i+t+(1 if wrap and t<.5 else 0))*.5))
    layer.data.foreach_set('uv',dat)
    me.update()



def _service_shader(m,label,chart=None,graze=None,nozzle=False):
    """Paint, primer and metal are continuous across the UV seams.
    Oxide and sediment are in the local airframe frame of reference.
    """
    kind=m.kind
    enamel=kind=='Enamel'
    material=bpy.data.materials.new('Kestrel | '+label+' / '+kind)
    material.diffuse_color=(*m.rgb,1)
    if material.node_tree is None:material.use_nodes=True
    nt=material.node_tree
    nt.nodes.clear()
    def node(kind,x,y,label=''):
        r=nt.nodes.new('ShaderNode'+kind);r.location=(x,y);r.label=label
        return r
    def src(s,r,key=0):
        if isinstance(s,(tuple,float,int)):r.inputs[key].default_value=s
        else:nt.links.new(s,r.inputs[key])
    def op(name,a,b,x,y,limit=False):
        n=node('Math',x,y);n.operation=name;n.use_clamp=limit
        src(a,n);src(b,n,1)
        return n.outputs[0]
    def mul(a,b,x,y):return op('MULTIPLY',a,b,x,y)
    def add(a,b,x,y,limit=False):return op('ADD',a,b,x,y,limit)
    def stretch(p,k,x,y):
        n=node('VectorMath',x,y);n.operation='MULTIPLY'
        src(p,n);src(k,n,1)
        return n.outputs[0]
    def span(a,lo,hi,left,right,x,y):
        r=node('MapRange',x,y);r.clamp=True
        for i,v in enumerate((a,lo,hi,left,right)):src(v,r,i)
        return r.outputs[0]
    def mix(a,b,t,x,y,mode='MIX'):
        n=node('MixRGB',x,y);n.blend_type=mode
        src(t,n);src(a,n,1);src(b,n,2)
        return n.outputs[0]
    def noise(p,k,octaves,x,y,rough=.59):
        n=node('TexNoise',x,y)
        src(p,n);src(k,n,'Scale');src(octaves,n,'Detail');src(rough,n,'Roughness')
        return n.outputs[0]
    def sample(img,uv,x,y,extend='REPEAT'):
        t=node('TexImage',x,y,img.name)
        t.image=img;t.extension=extend; t.interpolation='Linear'
        src(uv,t,0)
        f=node('SeparateColor',x+307,y);src(t.outputs[0],f)
        return f.outputs[0],f.outputs[1],f.outputs[2]
    attr=node('VertexColor',-2950,688,'Tint and proximity to a machined edge')
    attr.layer_name='Airframe'
    tex=node('TexCoord',-2950,-48)
    obj=tex.outputs['Object']
    finish=node('OutputMaterial',2521,312)
    bs=node('BsdfPrincipled',2158,436,'Worn baked enamel' if enamel else 'Oxidized Ti and Inconel')
    src(bs.outputs[0],finish)
    if chart:
        uv=node('UVMap',-2938,1571,'Measured panel coordinates')
        uv.uv_map='Weather'
        st=uv.outputs[0]
        residue,loss,ink=sample(chart,st,-2707,1578)
    else:residue,loss,ink=.0,.0,.5
    # Low frequency exposure and dirt, directional scuffing and the pebbled paint grain.
    macro=noise(obj,2.69,3.6,-2534,-97,.611)
    grit=noise(obj,16.71,3.29,-2552,-493,.661)
    grain=noise(obj,174.37,1.54,-2550,-903,.631)
    drag=noise(stretch(obj,(.814,17.5,15.2),-2878,-1324),10.329,1.97,-2522,-1324,.58)
    stain_field=add(mul(macro,.623,-2299,-61),mul(grit,.377,-2249,-432),-2002,-171)
    mottled=span(stain_field,.303,.707,.532,1.111,-1843,533)
    color=mix(attr.outputs[0],mottled,1,-1601,604,'MULTIPLY')
    chip_seed=add(grit,mul(grain,.283,-2217,-709),-1967,-563)
    edge=mul(attr.outputs['Alpha'],.254,-2163,482)
    base=add(chip_seed,edge,-1703,-328)
    scrape=span(drag,.631,.739,0,.144,-2158,-1059)
    bits=add(base,scrape,-1505,-373)
    # Broken chipped outlines rather than uniform black trim around every door.
    if chart:
        coverage=mul(loss,span(grain,.191,.773,.093,.49,-2075,1134),-1762,1229)
        bits=add(bits,coverage,-1342,-283)
    bare=span(bits,.861,.881,0,1,-1102,-361)
    primer=span(bits,.819,.851,0,1,-1101,-58)
    deposits=span(bits,.641,.852,.0,.436 if enamel else .272,-1091,238)
    if chart:
        weather=mul(residue,span(grit,.266,.735,.611,1.293,-1904,1611),-1604,1516)
        deposits=add(deposits,weather,-835,425,True)
        black=span(ink,.051,.487,1,0,-1659,2054)
        cream=span(ink,.522,.925,0,1,-1628,1766)
        color=mix(color,(.019,.021,.023,1),black,-1190,865)
        color=mix(color,(.758,.68,.497,1),cream,-983,847)
    # Directional oil darkens the base while leaving raised chips bright.
    color=mix(color,(.026,.014,.008,1),mul(deposits,.894,-598,463),-342,750)
    if enamel:
        steel=mix((.112,.114,.118,1),(.39,.377,.334,1),stain_field,-277,107)
        color=mix(color,(.073,.045,.027,1),primer,-29,736)
        color=mix(color,steel,bare,198,719)
        metal=span(bare,0,1,.069,.862,-216,-327)
        rough=span(stain_field,.279,.727,.547,.25,-327,-638)
        rough=add(rough,mul(deposits,.172,-292,-926),-66,-664)
        coat=span(deposits,0,.82,.128,.011,-402,1491)
        src(coat,bs,'Coat Weight');src(.31,bs,'Coat Roughness')
        relief=op('SUBTRACT',mul(grain,.363,-72,-1054),mul(primer,.541,129,-1170),351,-987)
    else:
        # Circumferential brushed anisotropy and polish on exposed fastening edges.
        turn=noise(stretch(obj,(142.,2.18,2.3),-2517,-1729),2.14,1.9,-2201,-1758)
        scuff=add(mul(stain_field,.678,-977,-937),mul(turn,.322,-976,-1266),-665,-1094)
        metal=span(deposits,.143,1,.925,.536,-91,239)
        rough=span(scuff,.271,.751,.579,.138,-532,-772)
        rough=add(rough,mul(deposits,.199,-488,-1189),-202,-796)
        relief=add(mul(grain,.213,-159,-1396),mul(turn,.652,-176,-1647),114,-1444)
        abrasion=span(bits,.828,.89,0,.641,-272,-77)
        color=mix(color,(.417,.426,.417,1),abrasion,141,731)
        if nozzle:
            xyz=node('SeparateXYZ',-2047,-2053);src(obj,xyz)
            x=xyz.outputs['X']
            edgeheat=span(x,-1.274,-1.168,1,0,-1772,-2022)
            oxide=add(span(x,-1.529,-1.226,0,1,-1746,-2372),mul(grit,.278,-1502,-2532),-1314,-2196)
            tint=mix((.034,.032,.029,1),(.087,.112,.163,1),span(oxide,.179,.64,0,1,-1101,-2077),-823,-1923)
            tint=mix(tint,(.174,.083,.043,1),span(oxide,.711,1.013,0,1,-1098,-2412),-555,-2009)
            color=mix(color,tint,mul(edgeheat,.446,34,-1911),384,742)
            color=mix(color,(.012,.008,.006,1),mul(mul(deposits,edgeheat,82,-2279),.864,291,-2171),543,1086)
    if graze:
        # Animate a contact front through UV space, rather than swapping models at the cut.
        compressed=node('VectorMath',-2645,2977,'Bound impact to the outer flank')
        compressed.operation='MULTIPLY_ADD'
        src(st,compressed,0);src((1,6,1),compressed,1);src((0,-2.5,0),compressed,2)
        char,torn,flash=sample(graze,compressed.outputs[0],-2326,3076,'CLIP')
        sweep=node('Value',-2169,3812,'Starboard wall graze | frames 330 to 336').outputs[0]
        for key,pos in ((329.39,.981),(330.15,.852),(332.78,.505),(335.42,.109),(336.0,.041)):
            sweep.default_value=pos
            sweep.keyframe_insert(data_path='default_value',frame=key)
        uvcomp=node('SeparateXYZ',-2083,3532);src(st,uvcomp)
        travel=op('SUBTRACT',uvcomp.outputs['X'],sweep,-1849,3619)
        active=span(travel,-.016,.011,0,1,-1553,3573)
        dust=mul(mul(char,span(grain,.224,.754,.712,1.341,-1918,2753),-1638,3028),active,-1329,3174)
        burnish=mul(flash,active,-1327,2727)
        gash=mul(torn,active,-1321,2954)
        scratch=span(add(gash,mul(burnish,.61,-1053,2731),-873,3014),.182,.799,0,1,-662,3002)
        whiteout=span(dust,.211,.714,0,.895,-939,3434)
        color=mix(color,(.038,.028,.023,1),whiteout,706,725)
        etched=mix((.065,.075,.088,1),(.568,.584,.596,1),drag,712,1554)
        etched=mix(etched,(.831,.795,.713,1),burnish,911,1499)
        color=mix(color,etched,scratch,1093,754)
        metal=mix(metal,(.84,.84,.84,1.),scratch,975,339)
        rough=mix(rough,span(burnish,0,1,.349,.121,927,-303),scratch,1151,-337)
        relief=op('SUBTRACT',relief,add(mul(gash,.87,581,-1075),mul(burnish,.751,566,-1342),791,-1093),1035,-964)
    bump=node('Bump',1575,-729,'Film thickness, primer lip and torn metal')
    src(.321 if graze else .301,bump,'Strength')
    src(.00184 if graze else (.00121 if enamel else .00049),bump,'Distance')
    src(relief,bump,'Height')
    src(bump.outputs[0],bs,'Normal')
    src(rough,bs,'Roughness');src(color,bs,'Base Color');src(metal,bs,'Metallic')
    return material



class _FieldShop(Shop):
    """Keep the original geometry and material utility API independent of the new finish."""
    def __init__(self,ship):
        self.sheet_samples={}
        self.chart_specs=[]
        self.chart_point=None
        self.fuselage=True
        self.maps={};self.finishes={}
        super().__init__(ship)
    def v(self,pos,wear=0.):
        i=super().v(pos,wear)
        if self.chart_point is not None:self.sheet_samples[i]=self.chart_point
        return i
    def sheet(self,fn,x0,x1,y0,y1,col,*a,**kw):
        if not self.fuselage:return super().sheet(fn,x0,x1,y0,y1,col,*a,**kw)
        s=-1 if fn((x1+x0)/2,(y1+y0)/2,0).y<0 else 1
        self.chart_specs.append((s,x0,x1,y0,y1))
        def measured(x,v,d=0):
            self.chart_point=((x+4.64)/10.24,_body_ordinates(s,v)/5.76)
            return fn(x,v,d)
        super().sheet(measured,x0,x1,y0,y1,col,*a,**kw)
        self.chart_point=None
    def _coordinates(self,me,s):
        layer=me.uv_layers.new(name='Weather')
        data=array('f')
        if not s:
            for loop in me.loops:
                data.extend(self.sheet_samples.get(loop.vertex_index,(.0008,.0012)))
        else:
            coords=[]
            for v in me.vertices:
                x,y,z=v.co
                coords.append(((x+1.54)/3.,(.75-atan2(s*y,z)/TAU)%1.,y*y+z*z))
            # Unwrap chart segments that span the hidden, inboard seam.
            for f in me.polygons:
                a=[coords[i] for i in f.vertices]
                lim=.47 if 'Bell, shroud' in me.name and f.center.x<-1.17 else .65
                if max(p[2] for p in a)<lim**2:
                    data.extend([.0004,.025]*len(a))
                    continue
                wrap=max(p[1] for p in a)-min(p[1] for p in a)>.5
                for x,t,_ in a:data.extend((x,t+(1 if wrap and t<.5 else 0)))
        layer.data.foreach_set('uv',data)
        me.update()
    def commit(self,name,parent=None,bevel=0,segments=2,angle=42):
        obj=super().commit(name,parent,bevel,segments,angle)
        if obj is None or name.startswith(('Cockpit |','Canopy |')):return obj
        chart=None; graze=None; nozzle=False; label='External fittings'
        if name.startswith('Airframe | Seam-welded'):
            self._coordinates(obj.data,0)
            self.fuselage=False
            chart=_body_chart(self.chart_specs)
            self.sheet_samples.clear()
            label='Hull'
        elif name.startswith('Tail |') or 'Stabilizer, spar' in name or ' | Elevator' in name:
            if 'tail' not in self.maps:self.maps['tail']=_empennage_chart()
            chart=self.maps['tail']
            _tail_uv(obj.data,name)
            label='Control surfaces'
        elif ' | Articulated tilt' in name:
            if 'oleo' not in self.maps:self.maps['oleo']=_actuator_chart()
            chart=self.maps['oleo']
            _actuator_uv(obj.data)
            label='Actuators'
        elif name.startswith(('StarMotor |','PortMotor |')) and 'rotor' not in name:
            s=1 if name.startswith('PortMotor |') else -1
            self._coordinates(obj.data,s)
            if s not in self.maps:self.maps[s]=_motor_chart(s)
            chart=self.maps[s]
            if s<0:
                if 'impact' not in self.maps:self.maps['impact']=_impact_chart()
                graze=self.maps['impact']
            nozzle='Bell, shroud' in name
            label=('Port' if s>0 else 'Starboard')+(' nozzle' if nozzle else ' case')
        for c in (O,M):
            key=(label,c.kind)
            for n,m in enumerate(obj.data.materials):
                if m!=self.materials.get(c.kind):continue
                if key not in self.finishes:self.finishes[key]=_service_shader(c,label,chart,graze,nozzle)
                obj.data.materials[n]=self.finishes[key]
        return obj

