"""Fall Line  /  Rift Valley environment. Blender 5.2.
Run upgrade(scene) once on the existing P04 static gorge. Only the contents
and properties of collection 04 are affected. No animations are installed.
"""
import bpy as B
import numpy as np
from pathlib import Path
DATA=Path(__file__).resolve().parent/'terrain'/'v5'
VERSION='v5'
CACHES=('runoff','canopy','grass','tongues','fans')
SCANS=tuple(root+'_'+kind for root in ('aerial_rocks_02','aerial_grass_rock')
    for kind in ('disp_2k.png','diff_2k.jpg'))
def category(label):
    if label in ('scarp_eastern','scarp_fans') or label.startswith('mesa_') or label.startswith('pediment_'):return 'plateau'
    if label.startswith(('headland','horizon')):return 'rim'
    if label.startswith(('deposit_','delta_'))or label in ('talus','wash_rocks','scree'):return 'scree'
    if label.startswith('scrub_'):return 'brush'
    if label.startswith(('leaf_','tree_','grove_','bush_')):return 'foliage'
    if label.startswith('stem_'):return 'stem'
    if label.startswith('tuft_'):return 'straw'
    if label.startswith('rill_'):return 'water'
    if label=='apron':return 'soil'
    if label=='wash'or label.startswith('silt_'):return 'gravel'
    return 'bluff'
class Material:
    def __init__(self,mode):
        title=dict(bluff='Welded tuff and lava',rim='High escarpment',plateau='Rift valley',scree='Volcanic scree',
                   brush='Dry brush',foliage='Evergreen crown',stem='Twisted bark',straw='Savanna grass',
                   soil='Talus and herbs',gravel='Water-washed channel',water='Runoff')
        self.m=m=B.data.materials.new('Rift / '+title[mode])
        self.mode=mode
        m.use_nodes=True
        m.diffuse_color=(.18,.134,.098,1.)
        m.roughness=.81
        self.g=m.node_tree;self.g.nodes.clear()
        self.slots={}
        self.uv=self.node('TexCoord',0,'Shared metric coordinates').outputs['Object']
        if mode in ('brush','foliage','stem','straw'):self.vegetation()
        elif mode in ('water','gravel'):self.hydrology()
        else:self.cliff()
    def node(self,kind,step,title=''):
        q=self.g.nodes.new('ShaderNode'+kind)
        r=self.slots.get(step,0)
        self.slots[step]=r+1
        q.location=(step*260-2580,540-410*r)
        if title:q.label=title
        return q
    def plug(self,q,key,x):
        if isinstance(x,B.types.NodeSocket):self.g.links.new(x,q.inputs[key])
        else:q.inputs[key].default_value=x
    def v(self,op,x,y,step):
        q=self.node('VectorMath',step);q.operation=op
        self.plug(q,0,x);self.plug(q,1,y)
        return q.outputs[0]
    def f(self,op,x,y,step,clamp=False):
        q=self.node('Math',step);q.operation=op;q.use_clamp=clamp
        self.plug(q,0,x);self.plug(q,1,y)
        return q.outputs[0]
    def mix(self,x,y,a,step,op='MIX',title=''):
        q=self.node('MixRGB',step,title);q.blend_type=op
        self.plug(q,0,a);self.plug(q,1,x);self.plug(q,2,y)
        return q.outputs[0]
    def mul(self,x,y,amount,step,title=''):
        return self.mix(x,y,amount,step,'MULTIPLY',title)
    def ramp(self,x,keys,step,title='',smooth=False):
        q=self.node('ValToRGB',step,title)
        R=q.color_ramp;R.interpolation='EASE' if smooth else 'LINEAR'
        for k,(p,v)in enumerate(keys):
            e=R.elements[k] if k<2 else R.elements.new(p)
            e.position=p
            if isinstance(v,(int,float)):v=(v,v,v)
            e.color=(*v,1.)
        self.plug(q,0,x)
        return q.outputs[0]
    def noise(self,coords,scale,detail,step,title='',roughness=.56):
        q=self.node('TexNoise',step,title)
        self.plug(q,'Vector',coords);self.plug(q,'Scale',scale)
        self.plug(q,'Detail',detail);self.plug(q,'Roughness',roughness)
        return q
    def xyz(self,V,axis,step):
        q=self.node('SeparateXYZ',step);self.plug(q,0,V)
        return q.outputs[axis]
    def attr(self,name,step):
        q=self.node('Attribute',step,name);q.attribute_type='GEOMETRY'
        q.attribute_name=name
        return q.outputs['Fac']
    def image(self,file,coords,step):
        # Reuse the existing scans and their original color-space assignments.
        im=B.data.images.get(file)
        if im is None:
            im=next((j for j in B.data.images if Path(j.filepath).name==file),None)
        if im is None and (DATA/file).is_file():
            im=B.data.images.load(str(DATA/file),check_existing=True)
            if '_disp_' in file:im.colorspace_settings.name='Non-Color'
        if im is None:raise ValueError('Missing rock scan '+file)
        q=self.node('TexImage',step,file);q.image=im
        q.interpolation='Linear'
        if self.mode!='wash':q.projection='BOX';q.projection_blend=.30
        self.plug(q,0,coords)
        return q.outputs['Color']
    def intensity(self,x,gain,step):
        y=self.node('RGBToBW',step,'Reflectance detail');self.plug(y,0,x)
        return self.f('MINIMUM',self.f('MULTIPLY',y.outputs[0],gain,step+1),2.17,step+2)
    def output(self,color,rough,relief=None,depth=1.,power=.72,specular=.29,through=.0):
        if relief is not None:
            Bump=self.node('Bump',18,'Pitted relief')
            self.plug(Bump,'Strength',power);self.plug(Bump,'Distance',depth)
            self.plug(Bump,'Height',relief)
        bs=self.node('BsdfPrincipled',20,'Physical surface')
        self.plug(bs,'Roughness',rough)
        self.plug(bs,'Base Color',color)
        self.plug(bs,'Specular IOR Level',specular)
        self.plug(bs,'IOR',1.333 if self.mode=='water' else 1.478)
        if relief is not None:self.plug(bs,'Normal',Bump.outputs[0])
        surface=bs.outputs[0]
        if through:
            leaf=self.node('BsdfTranslucent',20,'Light through leaves')
            self.plug(leaf,'Color',color)
            mix=self.node('MixShader',21)
            self.plug(mix,0,through);self.plug(mix,1,surface);self.plug(mix,2,leaf.outputs[0])
            surface=mix.outputs[0]
        if self.mode in ('plateau','rim','foliage','stem','straw','scree'):
            # A low-altitude, cool extinction band beyond the near gorge.
            # Camera only. No light samples are allocated to these nodes.
            dist=self.node('CameraData',15)
            km=self.f('MULTIPLY',dist.outputs['View Distance'],.000139,16)
            light=self.node('LightPath',16)
            air=self.ramp(km,[(.015,0.),(.073,.006),(.14,.025),(.24,.103),
                  (.36,.196),(.49,.349),(.65,.56),(.88,.833),(1.,.93)],17,'Distance falloff',True)
            w=self.f('MULTIPLY',air,light.outputs['Is Camera Ray'],18)
            tint=self.node('Emission',20,'Blue mountain air')
            self.m.cycles.emission_sampling='NONE'
            self.plug(tint,'Color',(.441,.547,.622,1.))
            mix=self.node('MixShader',22)
            self.plug(mix,0,w);self.plug(mix,1,surface);self.plug(mix,2,tint.outputs[0])
            surface=mix.outputs[0]
        out=self.node('OutputMaterial',23);self.plug(out,'Surface',surface)
    def vegetation(self):
        mode=self.mode
        keys={
          'brush':[(.06,(.051,.032,.024)),(.25,(.097,.079,.038)),(.49,(.115,.148,.056)),(.73,(.224,.212,.122)),(.99,(.38,.321,.146))],
          'stem':[(.0,(.018,.014,.013)),(.42,(.063,.051,.041)),(.76,(.126,.104,.082)),(1.,(.159,.141,.117))],
          'foliage':[(0.,(.015,.023,.014)),(.22,(.026,.053,.022)),(.46,(.049,.092,.036)),(.62,(.082,.127,.049)),
                      (.77,(.109,.154,.069)),(.89,(.173,.196,.072)),(1.,(.263,.239,.102))],
          'straw':[(.02,(.044,.042,.023)),(.21,(.073,.083,.029)),(.48,(.137,.167,.063)),
                   (.66,(.218,.241,.094)),(.81,(.282,.26,.118)),(1.,(.426,.38,.201))]}
        shade=self.ramp(self.attr('Deposits',1),keys[mode],5,'Sunlight and leaf age')
        if mode in ('brush','foliage'):
            branch=self.noise(self.uv,2.136,2.67,2,'Leaf clusters').outputs[0]
            tips=self.ramp(branch,[(.18,.154),(.361,.411),(.472,.78),(.541,1.11),(.614,1.347),(.721,1.863)],3,'Layered leaves')
            shade=self.mul(shade,tips,.764,7)
        self.output(shade,.78,specular=.198,through=.0 if mode=='stem' else .22)
    def hydrology(self):
        N=self.noise;R=self.ramp;V=self.v;f=self.f;U=self.uv
        ripple=N(V('MULTIPLY',U,(2.34,.59,1.),1),2.81,3.28,2,'Wind and current').outputs[0]
        if self.mode=='water':
            bed=self.image('sandy_gravel_02_diff_2k.jpg',V('MULTIPLY',U,(.4,.4,1.),1),5)
            wet=self.mul(bed,(.114,.161,.173,1.),1.,7,'Dark gravel under shallow water')
            depth=self.attr('Deposits',1)
            wet=self.mul(wet,self.ramp(depth,[(.0,1.34),(.412,.823),(.76,.607),(1.,.364)],5,'Silty shallows'),.81,8)
            rough=self.ramp(depth,[(.0,.317),(.281,.226),(.747,.159),(1.,.142)],6,'Wind and sand bars')
            self.output(wet,rough,ripple,.024,.878,.467)
            return
        shift=N(U,.114,3.1,1,'Flood debris')
        local=V('ADD',U,V('MULTIPLY',shift.outputs['Color'],(2.8,2.8,.28),3),4)
        wet=self.attr('Moisture',1)
        Y=self.xyz(U,'Y',1)
        edge=f('MULTIPLY',f('ABSOLUTE',Y,0.,2),.041,3)
        edge=f('ADD',edge,f('MULTIPLY',shift.outputs[0],.32,2),4)
        drift=N(V('MULTIPLY',local,(.28,1.,.8),5),.475,4.4,6,'Bronze oxide streaks').outputs[0]
        sand=V('MULTIPLY',local,(.093,.138,.1),5)
        chips=V('MULTIPLY',U,(.562,.471,.31),5)
        coarse=self.image('sandy_gravel_02_diff_2k.jpg',sand,7)
        finer=self.image('sandy_gravel_02_diff_2k.jpg',chips,7)
        height=self.image('sandy_gravel_02_disp_2k.png',sand,7)
        fine=self.image('sandy_gravel_02_disp_2k.png',chips,7)
        albedo=R(edge,[(.037,(.279,.206,.129)),(.23,(.278,.237,.181)),(.396,(.391,.338,.238)),(.619,(.196,.163,.107)),
                     (.743,(.273,.225,.147)),(.942,(.129,.107,.074)),(1.,(.081,.074,.061))],8,'Leached sand')
        streak=R(drift,[(.21,.34),(.355,.51),(.49,.91),(.604,1.39),(.74,1.19)],9)
        tone=self.mul(albedo,streak,.74,10)
        scan=self.mix(self.intensity(coarse,4.9,8),self.intensity(finer,4.6,8),.49,12)
        tone=self.mul(tone,scan,.88,13)
        wash=R(wet,[(.02,(1.,1.,1.)),(.24,(.73,.68,.71)),(.56,(.44,.44,.49)),(.82,(.221,.236,.278)),(1.,(.135,.155,.159))],8,'Darker flood line')
        tone=self.mul(tone,wash,1.,14)
        rough=R(wet,[(.0,.87),(.38,.72),(.746,.56),(1.,.32)],10,'Silica and damp silt')
        h=self.mix(self.mix(height,fine,.53,10),drift,.26,12)
        h=self.mix(h,ripple,.176,13)
        self.output(tone,rough,h,.155,.83,.258)
    def cliff(self):
        N=self.noise;R=self.ramp;v=self.v;f=self.f;pos=self.uv
        mesa=self.mode=='plateau';coast=self.mode=='rim'
        stone=self.mode=='scree';soil=self.mode=='soil'
        scale=.292 if mesa else .47 if coast else 3.38 if stone else 2.06 if soil else 1.
        U=v('MULTIPLY',pos,(scale,scale,scale),1)if scale!=1. else pos
        geo=self.node('NewGeometry',1)
        slope=self.xyz(geo.outputs['Normal'],'Z',2)
        recess=self.attr('Recess',2)
        grass=self.attr('Cover',1)
        worn=self.attr('Deposits',1)
        height=self.xyz(pos,'Z',1)
        # Bedding and fracture axes are independent. A near-vertical set of
        # resistant joint faces rises over paler, relatively horizontal tuff.
        giant=N(U,.0146,3.52,2,'Volcanic flows',.54)
        mottled=N(U,.234,4.4,2,'Weathered stains',.52)
        marbling=v('MULTIPLY',giant.outputs['Color'],(8.5,9.,3.24),3)
        crag=v('ADD',U,marbling,4)
        q=self.node('VectorRotate',4,'Gently dipping beds')
        q.rotation_type='AXIS_ANGLE'
        self.plug(q,'Vector',crag);self.plug(q,'Axis',(.781,-.624,0.));self.plug(q,'Angle',.0461)
        tilted=q.outputs[0]
        layers=N(v('MULTIPLY',tilted,(.067,.061,1.),5),.036,3.34,6,'Ash fall and flow fronts',.426).outputs[0]
        ash=N(v('MULTIPLY',tilted,(.111,.122,1.),5),.527,3.04,6,'Fine accretion layers',.43).outputs[0]
        oxid=N(v('MULTIPLY',crag,(1.,1.,.157),5),.0493,3.42,6,'Vertical fields of iron and silica',.51).outputs[0]
        veil=v('ADD',U,v('MULTIPLY',mottled.outputs['Color'],(.38,.41,.51),3),4)
        runnel=N(v('MULTIPLY',veil,(1.,.94,.093),5),.253,3.59,6,'Veins between columns',.54).outputs[0]
        grain=N(v('MULTIPLY',veil,(.77,1.08,.254),5),1.11,3.64,6,'Pumice and lichen',.56).outputs[0]
        # Horizontal and vertical joints are resolved simultaneously on the
        # exposed rim rather than painted into a flat cylindrical projection.
        broad=v('MULTIPLY',crag,(.023,.022,.014),5)
        smaller=v('MULTIPLY',U,(.084,.087,.096),5)
        rock=self.image('aerial_rocks_02_diff_2k.jpg',broad,6)
        rockH=self.image('aerial_rocks_02_disp_2k.png',broad,6)
        fine=self.image('cliff_side_diff_4k.jpg',smaller,6)
        fineH=self.image('cliff_side_disp_4k.png',smaller,6)
        roughMap=self.image('cliff_side_rough_4k.jpg',smaller,6)
        large=self.intensity(rock,8.39,7)
        small=self.intensity(fine,8.88,7)
        physical=self.mix(large,small,.32,10)
        steep=R(oxid,[(.18,(.109,.101,.091)),(.324,(.231,.173,.122)),
               (.394,(.258,.166,.088)),(.442,(.249,.127,.064)),(.493,(.265,.188,.126)),
               (.541,(.131,.101,.079)),(.586,(.052,.049,.048)),(.61,(.156,.125,.094)),
               (.663,(.343,.201,.104)),(.749,(.319,.252,.192)),(.88,(.461,.393,.295))],9,'Ochre and basalt')
        tuff=R(layers,[(.23,(.197,.184,.154)),(.336,(.244,.227,.186)),(.42,(.417,.387,.30)),
                (.487,(.293,.247,.177)),(.538,(.356,.31,.259)),(.594,(.197,.19,.167)),
                (.652,(.32,.305,.256)),(.774,(.457,.422,.35))],9,'Pale gravel and ash')
        low=f('MULTIPLY',height,.017,4)
        low=f('ADD',low,f('MULTIPLY',giant.outputs[0],.328,4),5)
        lo=R(low,[(.13,.97),(.355,.864),(.49,.727),(.795,.19),(1.,.02)],7,'Water-carved foot',True)
        variation=R(giant.outputs[0],[(.225,.055),(.418,.15),(.513,.052),(.591,.19),(.72,.58)],9,'Pale erosion patches')
        lith=f('MAXIMUM',lo,variation,10)if not mesa else variation
        tint=self.mix(steep,tuff,lith,11)
        depth=R(layers,[(.221,.54),(.337,.657),(.408,1.17),(.467,1.024),(.551,.91),
                   (.572,.57),(.608,.71),(.687,1.63),(.807,.939)],8,'Thin resistant horizons')
        tint=self.mul(tint,depth,.64,12)
        channel=R(runnel,[(.16,.27),(.311,.316),(.406,.736),(.454,1.09),(.483,.847),
                    (.498,.196),(.512,.634),(.535,1.29),(.593,.922),(.67,1.437),(.786,1.18)],9,'Shadowed rifts')
        varnish=R(grain,[(.242,.37),(.399,.727),(.486,1.07),(.552,1.28),(.668,.83),(.76,1.51)],9,'Oxide detail')
        seams=R(ash,[(.246,.67),(.371,.935),(.428,1.179),(.507,.927),(.523,.43),(.556,.978),(.681,1.296)],9,'Fine rounded striations')
        joints=self.mix(channel,seams,lith,10)
        tint=self.mul(tint,joints,.819,13)
        tint=self.mul(tint,varnish,.672,13)
        mineral=self.mul(tint,physical,.895,14,'Scanned rock albedo')
        if not stone:
            # Hairline cooling joints in steep welded deposits, with the
            # occasional darker water-worn bedding plane crossing them.
            cut=self.node('TexVoronoi',7,'Natural column joints')
            cut.voronoi_dimensions='3D';cut.feature='DISTANCE_TO_EDGE'
            u=v('MULTIPLY',veil,(1.,1.,.161),5)
            self.plug(cut,'Vector',u);self.plug(cut,'Scale',.1257);self.plug(cut,'Randomness',.87)
            seam=R(cut.outputs['Distance'],[(.0,.041),(.009,.099),(.018,.323),(.031,.809),
                 (.043,1.146),(.058,1.082),(.112,1.),(.277,.948)],8,'Water along open fissures')
            retained=R(mottled.outputs[0],[(.223,.107),(.371,.294),(.461,.938),(.552,1.),(.626,.48),(.722,.849)],8)
            seam=self.mix((1.,1.,1.,1.),seam,retained,9)
            cross=R(ash,[(.296,.916),(.353,1.),(.394,.181),(.412,.61),(.448,1.119),(.615,1.)],9,'Horizontal seams')
            stain=self.ramp(giant.outputs[0],[(.291,.736),(.411,.25),(.493,.679),(.578,.304),(.636,.81),(.721,.72)],8,'Broken cross bedding')
            recesses=self.mul(seam,cross,stain,10)
            mineral=self.mul(mineral,recesses,.872,14)
            mineral=self.mul(mineral,(.936,.852,.782,1.),.732,15)
        grit=self.mix(rockH,fineH,.32,9)
        if not stone:grit=self.mix(grit,recesses,.142,10)
        h=self.mix(grit,joints,.108,11)
        h=self.mix(h,ash,.068,12)
        h=self.mix(h,grain,.117,13)
        rough=f('ADD',f('MULTIPLY',roughMap,.55,9),.299,10)
        if stone:
            drift=R(worn,[(.0,(.047,.044,.049)),(.27,(.097,.084,.074)),(.44,(.192,.131,.082)),
                   (.587,(.199,.182,.151)),(.73,(.25,.194,.137)),(.911,(.393,.361,.291)),(1.,(.462,.43,.358))],9,'Lithic clasts')
            tint=self.mix(mineral,self.mul(drift,physical,.67,13),.676,14)
            self.output(tint,rough,h,1.062/scale,.785,.25)
            return
        # Soil only survives in supported locations. Anchoring depends on
        # filtered local slope and survey elevation rather than facing camera.
        C=v('MULTIPLY',crag,(.041,.038,.052),5)
        herb=self.image('aerial_grass_rock_diff_2k.jpg',C,6)
        herbH=self.image('aerial_grass_rock_disp_2k.png',C,6)
        coverNoise=N(U,.107,4.9,6,'Scrub colonies',.599).outputs[0]
        brush=R(giant.outputs[0],[(.141,(.051,.067,.04)),(.351,(.071,.092,.045)),
             (.416,(.097,.127,.048)),(.478,(.142,.155,.063)),(.524,(.193,.189,.096)),
             (.579,(.224,.177,.085)),(.666,(.11,.119,.057)),(.766,(.159,.163,.08))],9,'Olive scrub and straw')
        moss=R(coverNoise,[(.18,(.19,.265,.228)),(.362,(.337,.42,.338)),(.45,(.62,.73,.628)),
             (.509,(.952,1.03,.851)),(.583,(1.221,1.17,1.05)),(.688,(1.427,1.34,1.13)),(.789,(.681,.797,.756))],9,'Sun-worn grazing')
        brush=self.mul(brush,moss,.916,11)
        plant=self.intensity(herb,8.37,8)
        brush=self.mul(brush,plant,.955,12)
        brush=self.mul(brush,(.56,.542,.567,1.),1.,14)
        soilfield=f('ADD',f('MULTIPLY',grass,.683,8),f('MULTIPLY',coverNoise,.659,8),9)
        soilfield=f('ADD',soilfield,f('MULTIPLY',slope,.128,9),10)
        if soil:soilfield=f('SUBTRACT',soilfield,.247,11)
        ink=R(soilfield,[(.197,0.),(.468,.0),(.558,.046),(.674,.319),(.749,.781),(.891,.953),(.99,.986)],12,'Lichen and grass banks')
        result=self.mix(mineral,brush,ink,15)
        h=self.mix(h,self.mix(herbH,grain,.24,12),ink,14)
        rough=self.mix(rough,(.889,.889,.889,1.),ink,14)
        dark=R(f('ADD',recess,.54,8),[(.05,1.34),(.418,1.178),(.54,1.),(.639,.68),(.734,.381),(.925,.198)],10,'Fine contact shadows')
        result=self.mul(result,dark,.91,16)
        if mesa:
            shade=R(self.attr('Shelter',2),[(0.,(1.,1.,1.)),(.379,(.823,.868,.889)),(.768,(.467,.539,.597)),(1.,(.317,.354,.433))],9,'Protected foot slopes')
            result=self.mul(result,shade,.786,17)
        result=v('MINIMUM',result,(.83,.804,.758),18)
        self.output(result,rough,h,1.79/scale,.873,.248)
def attribute(me,name,array):
    a=me.attributes.get(name)
    if a is None:a=me.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.asarray(array,dtype='f').ravel())
def mesh(label,cache):
    v=cache[label+'_v'];f=cache[label+'_f']
    me=B.data.meshes.new('Rift / '+label)
    me.vertices.add(len(v));me.loops.add(f.size);me.polygons.add(len(f))
    me.vertices.foreach_set('co',v.ravel())
    me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    me.update(calc_edges=True)
    if label+'_d'in cache:attribute(me,('Moisture' if label.startswith('silt_') else 'Deposits'),cache[label+'_d']/255.)
    if label+'_c'in cache:attribute(me,'Recess',cache[label+'_c']/255.-.54)
    if label+'_g'in cache:attribute(me,'Cover',cache[label+'_g']/255.)
    if label.startswith(('stem_','rill_','tuff_','scarp_')):
        me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=np.bool_))
        me.set_sharp_from_angle(angle=.773)
    return me
def upgrade(s):
    """Apply independent v5 geometry and materials to P04 in memory."""
    c=next(g for g in s.collection.children if g.name.startswith('04 '))
    if c.get('terrain_edition','')==VERSION:
        # Keep the local-precision root on any in-progress preview as well.
        ground=c.objects.get('Canyon / wash')
        if ground and ground.parent:
            for o in c.objects:
                if not o.parent and o.name.startswith('Canyon / ') and o.data.name.startswith('Rift / '):
                    o.parent=ground.parent
        return c
    if c.get('terrain_edition','')!='v4':raise RuntimeError('Expected the G revision of the static gorge')
    missing=[p for p in tuple(name+'.npz'for name in ('relief',)+CACHES)+SCANS if not (DATA/p).is_file()]
    if missing:raise FileNotFoundError('Missing geological data under '+str(DATA)+' '+', '.join(missing))
    originals={o.name[9:]:o for o in c.objects if o.name.startswith('Canyon / ')}
    if 'mesa_islands'not in originals or 'wash' not in originals:raise ValueError('Missing P04 geography')
    mats={}
    def get(label):
        key=category(label)
        if key not in mats:mats[key]=Material(key).m
        return mats[key]
    with np.load(DATA/'relief.npz',allow_pickle=False)as field:
        for k in field.files:
            o=originals[k[:-2]]
            if len(o.data.vertices)!=len(field[k]):raise RuntimeError('Unexpected mesh '+k)
        for label,o in originals.items():
            me=o.data
            key=label+'_s'
            if key in field:
                p=np.empty(len(me.vertices)*3,'f')
                me.vertices.foreach_get('co',p)
                p+=field[key].astype('f').ravel()/240.
                me.vertices.foreach_set('co',p);me.update()
            if label+'_g'in field:
                attribute(me,'Cover',field[label+'_g'].astype('f')/255.)
            if category(label) in ('bluff','plateau','rim') and not label.startswith(('strata_','pediment_')):
                me.set_sharp_from_angle(angle=.796 if category(label)=='plateau'else .723)
            me.materials[0]=get(label)
    for name in CACHES:
        path=DATA/(name+'.npz')
        with np.load(path,allow_pickle=False)as a:
            if 'damp' in a:attribute(originals['wash'].data,'Moisture',a['damp'].astype('f')/255.)
            for k in a.files:
                if not k.endswith('_v'):continue
                label=k[:-2]
                me=mesh(label,a);me.materials.append(get(label))
                o=B.data.objects.new('Canyon / '+label,me)
                # Follow the precision shift shared by the terrain, rescue
                # aircraft and lens during close views of the cockpit.
                o.parent=originals['wash'].parent
                o.matrix_parent_inverse=originals['wash'].matrix_parent_inverse.copy()
                c.objects.link(o)
    c['terrain_edition']=VERSION
    c['terrain_design']='Volcanic escarpment, water-cut tuff, streamlets, grass and scrub inspired by the Kenyan Rift Valley.'
    c['terrain_scans']='Poly Haven CC0 sources. See production/terrain/v5/REFERENCES.md.'
    print('RIFT',len(c.objects),'meshes',sum(len(o.data.polygons)for o in c.objects),'triangles',flush=True)
    return c
