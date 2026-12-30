"""Fall Line | 31, Lost horizon. Native cockpit insert for frames 1141–1224.

The moving glass uses the same mathematical mould as the Kestrel windscreen.
All tracks, lighting and instruments are baked into the .blend at assembly time.
No handlers, external caches, images or render-time Python are required.
"""
import math
from math import sin, cos, exp, atan2, radians, pi
import numpy as np

FIRST, LAST, BREAK = 1141, 1224, 1349
RUN = ((FIRST, LAST),)
CAMERA = '31   /   Lost horizon'
TAG = 'Cloud deck | '

# Eye position, sight-line y/z slopes, roll, focus distance. The abrupt motion
# at the cloud boundary settles into a downward instrument check on the radio.
_LOOK = [
    (1138, 3.357, .028, 1.031, .149, -.139,  6.73, 2.12),
    (1144, 3.357, .021, 1.039, .102, -.153,  5.62, 1.64),
    (1151, 3.366, .018, 1.050, .077, -.122,  2.61, 1.16),
    (1160, 3.371, .008, 1.055, .042, -.104,  1.03,  .92),
    (1171, 3.365, .015, 1.049, .066, -.126,  2.15,  .86),
    (1177, 3.357, .024, 1.045, .094, -.145,  4.21,  .75),
    (1184, 3.355, .025, 1.048, .109, -.139,  4.85,  .66),
    (1192, 3.363, .018, 1.047, .055, -.154,  3.16,  .62),
    (1198, 3.369, .009, 1.042, .009, -.157,  1.26,  .63),
    (1205, 3.372, .005, 1.047, .010, -.153,   .83,  .71),
    (1214, 3.363, .014, 1.053, .066, -.128,  2.77, 1.04),
    (1220, 3.357, .021, 1.051, .083, -.119,  3.76, 1.23),
    (1227, 3.360, .016, 1.049, .064, -.097,  2.44, 1.58),
]


def _eye(f):
    from ship2 import curve
    x, y, z, sy, sz, roll, focus = curve(_LOOK, f)
    # Short engine vibration under longer vertical jolts. The little settling
    # movements on "Seven", "still" and "me" move the eye with the helmet.
    u = f-FIRST
    def pulse(t, w):
        return exp(-((f-t)/w)**2)
    effort = .73*pulse(1178.5, 2.7) + .57*pulse(1190, 2.0) + pulse(1201, 3.2)
    j = .00087 + .00216*pulse(1142, 6.7) + .00103*pulse(1158, 4.2) + .00046*effort
    x += j*(.76*sin(1.173*u+.812) + .32*cos(.623*u)) - .00079*effort
    y += j*(.67*cos(1.478*u-1.13) + .48*sin(.517*u)) + .00041*effort
    z += j*(.92*cos(1.251*u+.33) + .33*cos(.43*u)) - .00134*effort
    sy += j*(.69*sin(1.063*u) + .51*cos(1.87*u-.692))
    sz += j*(.65*cos(.912*u) + .54*sin(1.42*u-.67)) - .0024*effort
    roll += j*(56.*sin(1.46*u-.47) + 25.*cos(.957*u)) + .096*effort
    return (x, y, z), (1., sy, sz), roll, focus


def _camera(ship, coll):
    import bpy
    from mathutils import Vector as V, Quaternion as Q
    from flight import key, keyq
    lens = bpy.data.cameras.new(CAMERA)
    lens.lens = 13.72
    lens.sensor_width = 36.
    lens.sensor_fit = 'HORIZONTAL'
    lens.clip_start = .007
    lens.clip_end = 6500.
    lens.display_size = .48
    lens.passepartout_alpha = 1.
    dof = lens.dof
    dof.use_dof = True
    dof.aperture_fstop = 10.
    dof.aperture_blades = 9
    dof.aperture_ratio = 1.26
    cam = bpy.data.objects.new(CAMERA, lens)
    coll.objects.link(cam)
    cam.parent = ship
    cam['Rig'] = 'mount'
    cam['On board'] = 'cloud'
    cam['From'], cam['Through'] = FIRST, LAST
    prev = None
    for f in range(FIRST-1, LAST+2):
        p, d, bank, focus = _eye(f)
        q = V(d).to_track_quat('-Z', 'Y') @ Q((0, 0, 1), radians(bank))
        key(cam, 'location', p, f)
        prev = keyq(cam, q, f, prev)
        dof.focus_distance = focus
        lens.keyframe_insert(data_path='dof.focus_distance', frame=f)
    return cam


def _restore(coll):
    """Use the flight instruments and stays from the bend shot in local space.

    Keep the original masters' controllers and all material graphs intact.
    Only the four mutually exclusive stock parts need another pair of off/on
    switches. These are discrete boolean keys, after their existing last keys.
    """
    import bpy
    from cockpitQ import _gate
    parts = (
        'Action | Flight | visor-polarized canopy',
        'Action | Flight | deployed optical combiner',
        'Action | Flight | telescoping optical stays',
        'Action | Twin primary instruments | cases and anti-glare hoods',
        'Action | Instrument silica',
        'Action | Permanent instrument scales',
        'Action | Mechanical airspeed needle',
        'Action | Airspeed spindle',
        'Crew 09 | Inner canopy hoop, locks and heater terminals',
        'Crew 09 | Lapped gauge guards and signal leads',
    )
    seen = {}
    for name in parts:
        obj = bpy.data.objects[name].copy()
        obj.animation_data_clear()
        short = name.rsplit('| ', 1)[1]
        obj.name = TAG + short
        coll.objects.link(obj)
        _gate(obj, RUN)
        seen[short] = obj
    for name in ('Canopy | laminated silica',
                 'Deck | HUD anti-reflective combiner',
                 'Deck | Flight-path reference',
                 'Deck | Combiner edge and adjustable stays'):
        _gate(bpy.data.objects[name], RUN, reverse=True)
    # Keep the instrument cover glass clear. Only the optical combiner has
    # the tinted coating needed in instrument meteorological conditions.
    pane = seen['deployed optical combiner'].material_slots[0]
    coat = pane.material.copy()
    coat.name = TAG+'Combiner | overcast coating'
    for n in coat.node_tree.nodes:
        if n.type == 'BSDF_TRANSPARENT':
            n.inputs[0].default_value = (.682, .762, .787, 1.)
    pane.link = 'OBJECT'
    pane.material = coat
    return seen['Mechanical airspeed needle']


def _instruments(coll, ship, needle, flight_pose):
    """Bake the actual speed, MSL, climb, attitude and clearance to cloud top."""
    from mathutils import Vector as V, Quaternion as Q
    from ship2 import Shop, Z, TAU
    from flight import keyq
    from cockpitQ import (_scope, _dial, _gate, _emitter, _word, _line, _rect,
                          _arc, MINT, GLYPH, AMBER, BISQUE)
    g = Shop(ship)
    g.coll = coll
    g.materials['LCD'] = _emitter('Climb | primary displays')
    reticle = _emitter('Climb | optical projection', True)
    # The damp overcast is several stops brighter than the canyon.
    for node in reticle.node_tree.nodes:
        if node.type == 'EMISSION':
            node.inputs[1].default_value = 5.84
        elif node.type == 'BSDF_TRANSPARENT':
            node.inputs[0].default_value = (.69, .87, .85, 1.)
    g.materials['Phosphor'] = reticle
    rim = _scope(1)[1].to_quaternion()
    a = _dial(1, .0065)
    b = _dial(-1, .004)
    destination = flight_pose(BREAK)[0]
    last_q = None
    for f in range(FIRST-1, LAST+2):
        p, q = flight_pose(f)
        # Central difference in metres per second. The callback is independent
        # of the floating camera origin and the actor's local head motion.
        dv = (flight_pose(f+.5)[0] - flight_pose(f-.5)[0])*24.
        inv = q.inverted()
        velocity, up = inv @ dv, inv @ Z
        speed, alt, rate = dv.length, p.z, dv.z
        bank = atan2(up.y, up.z)
        pitch = math.asin(max(-1., min(1., up.x)))
        if f == FIRST-1:
            indicated = speed
        indicated += .37*(speed-indicated)
        angle = 4.372*min(1., max(0., indicated/120.)) - 2.186 + .0042*sin(1.246*f)
        # The stock needle vertices are already on the canted plane.
        last_q = keyq(needle, rim @ Q(Z, -angle) @ rim.inverted(), f, last_q)
        if not FIRST <= f <= LAST:
            continue
        eye = V(_eye(f)[0])
        def plane(x, z):
            return eye + V((5.65, -x*5.65, z*5.65))
        def line(x, z, X, Z, width=.00192, ink=MINT):
            _line(g, plane, x, z, X, Z, width*1.203, ink)
        def level(u, v):
            return u*cos(bank)-v*sin(bank), u*sin(bank)+v*cos(bank)
        # Actual velocity vector in body axes, below the nose under lift.
        vx, vz = -velocity.y/velocity.x, velocity.z/velocity.x
        _arc(g, plane, vx, vz, 0., TAU, .0118, .00268, MINT, 28)
        line(vx, vz+.0118, vx, vz+.0218, .0022)
        for sign in (-1, 1):
            line(vx+sign*.0118, vz, vx+sign*.032, vz, .0022)
            line(.011*sign, -.006, .003*sign, .001, .00186, MINT*.76)
            line(.011*sign, -.006, .017*sign, 0., .00186, MINT*.76)
        # Climb ladder. The outer ticks fade through the optical aperture.
        for k in range(1, 16):
            h = math.tan(radians(k*5)-pitch)
            if not -.092 < h < .137:
                continue
            ink = MINT*(.47*min(1., (.137-h)/.019, (.092+h)/.016))
            for sign in (-1, 1):
                y = sign*(.093 if k % 2 else .099)
                line(*level(.041*sign, h), *level(y, h), .00178, ink)
                line(*level(y, h), *level(y, h-.008), .00172, ink)
        for sign, value, step in ((-1, speed, 2.), (1, alt, 5.)):
            x = sign*.213
            for j in range(-4, 5):
                val = int(value/step)+j
                z = (val - value/step)*.020
                if .077 < abs(z) or abs(z) < .004:
                    continue
                width = .011 if val % 5 == 0 else (.0076 if val % 2 == 0 else .0053)
                line(x, z, x+width*sign, z, .00176, MINT*.53)
            line(x, 0, x+.014*sign, 0., .00184, MINT*.86)
            line(x-.004*sign, 0., x-.009*sign,  .004, .00184, MINT*.92)
            line(x-.004*sign, 0., x-.009*sign, -.004, .00184, MINT*.92)
        _word(g, plane, '%03d'%round(speed), -.172, 0., .0174, MINT, .154)
        _word(g, plane, '%05.1f'%alt, .161, 0., .0165, MINT, .154)
        # A fixed corner of the sight is reserved for the next fix, with
        # distance to the cloud break. The caret shows course error in ticks.
        fix = inv @ (destination-p) - eye
        steer = -fix.y/fix.x
        x, z = .154+steer*.39, -.138+.24*(fix.z/fix.x+.065)
        r = .0215
        for side in (-1, 1):
            for top in (-1, 1):
                line(x+r*side, z, x, z+r*top, .00218, AMBER)
            line(x+1.54*r*side, z, x+2.27*r*side, z, .00195, MINT*.83)
        _word(g, plane, '%03dM'%round(fix.length), x, z-r-.016, .0149, MINT*.97, .154)
        for j in range(-4, 5):
            line(.021*j, -.100, .021*j, -.100+(.011 if not j % 2 else .006),
                 .00196, AMBER*.75)
        offset = max(-.08, min(.08, 1.18*steer))
        line(offset, -.109, offset, -.118, .00546, AMBER)
        # Physical instruments. The little bar responds to the measured V/S.
        _word(g, a, '%03d'%round(speed), 0., -.018, .012, GLYPH, .157)
        _word(g, b, '%03d'%round(alt), -.005, .006, .017, GLYPH, .152)
        _word(g, b, '%+d'%round(rate), .008, -.026, .0119, GLYPH, .148)
        z = -.004+.031*max(-1., min(1., rate/75.))
        _rect(g, b, .031, z, .006, .002, BISQUE)
        _rect(g, b, .03, (z-.004)/2, .0017, abs(z+.004)+.0006, BISQUE*.61)
        for j in range(8):
            _rect(g, b, -.038+j*.0078, -.04, .0054, .0025, GLYPH*(.32 if 9*j>rate else .72))
        obj = g.commit(TAG+'Climb instruments | %04d'%f)
        obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False
        obj.visible_transmission = obj.visible_volume_scatter = False
        _gate(obj, ((f, f),))


def _unit(a):
    return a/np.maximum(1.e-10, np.linalg.norm(a, axis=-1, keepdims=True))


def _smooth(a):
    x = np.clip(a, 0., 1.)
    return x*x*(3.-2.*x)


class _Mould:
    """Laminated silica. Reuse the exact hull spline, not a projection plane."""
    def __init__(self, bubble):
        xs = np.linspace(3.27, 4.58, 1049)
        edge = np.array([tuple(bubble(float(x), pi/2)) for x in xs])
        crown = np.array([bubble(float(x), 0.).z for x in xs])
        data = np.column_stack((edge[:, 1], edge[:, 2], crown-edge[:, 2]))
        d = np.gradient(data, xs, axis=0)
        self.start = xs[0]
        self.mult = 1./(xs[1]-xs[0])
        self.profile = np.column_stack((data, d))

    def at(self, x, theta):
        k = np.clip((x-self.start)*self.mult, 0., len(self.profile)-1.000001)
        i = k.astype(np.int32)
        p = self.profile[i]
        p = p + (self.profile[i+1]-p)*(k-i)[..., None]
        w, h, r, dw, dh, dr = np.moveaxis(p, -1, 0)
        s, c = np.sin(theta), np.cos(theta)
        pos = np.stack((x, w*s, h+r*c), -1)
        px = np.stack((np.ones_like(x), dw*s, dh+dr*c), -1)
        pt = np.stack((np.zeros_like(x), w*c, -r*s), -1)
        return pos, px, pt, _unit(np.cross(px, pt))

    def flow(self, x, theta, slip):
        # Project the relative wind onto the glass tangent plane. Travel is
        # indexed by distance aft along the ship's longitudinal axis.
        _, px, pt, n = self.at(x, theta)
        wind = np.stack((-np.ones_like(x), slip, .043*np.ones_like(x)), -1)
        v = wind - (n*wind).sum(-1)[..., None]*n
        dx = np.minimum(-.055, v[..., 0])
        dt = ((v-dx[..., None]*px)*pt).sum(-1)/(pt*pt).sum(-1)
        return dt/dx


class _Tracks:
    """Sampled surface streamlines, with weak crossflow and capillary slip."""
    def __init__(self, mould, x, t, travel, slip):
        self.mould = mould
        self.start, self.travel = x, travel
        self.count = len(x)
        self.theta = np.empty((self.count, 49))
        self.theta[:, 0] = t
        dx = -travel/(self.theta.shape[1]-1)
        for j in range(1, self.theta.shape[1]):
            k = mould.flow(x, t, slip)
            t = t + dx*mould.flow(x+.5*dx, t+.5*dx*k, slip)
            self.theta[:, j] = t
            x = x+dx

    def sample(self, u):
        first = (self.count,) + (1,)*(u.ndim-1)
        x = self.start.reshape(first)-u*self.travel.reshape(first)
        k = np.clip(u*(self.theta.shape[1]-1), 0., self.theta.shape[1]-1.000001)
        i = k.astype(np.int32)
        ids = np.arange(self.count).reshape(first)
        a = self.theta[ids, i]
        t = a+(k-i)*(self.theta[ids, i+1]-a)
        return x, t


class _Pins:
    """A mix of bonded condensation, growing impacts and short creeping beads."""
    def __init__(self, mould, rng, n):
        r = rng.random
        self.mould = mould
        self.phase = 2*pi*r(n)
        self.speed = .033+.088*r(n)
        self.born = FIRST-23.+58.*r(n)
        self.keep = r(n) < .44
        self.base = .00039+.00091*r(n)+.00151*r(n)**7
        self.base *= np.where(r(n) < .065, 1.42, 1.)
        self.aspect = 1.06+.96*r(n)**2
        self.heights = .30+.43*r(n)
        self.scale = .57+1.08*r(n)**2
        x = 3.54+.846*r(n)
        theta = (r(n)-.5)*2.67
        travel = (.0018+.134*r(n)**3)*np.where(self.keep, .34, 1.)
        self.tracks = _Tracks(mould, x, theta, travel, (r(n)-.5)*.049)
        self.profile = np.array([.029, .783, 1., .874, .574, .027])
        self.along = np.array([-1., -.654, -.043, .491, .822, 1.])
        self.rings = len(self.along)

    def __call__(self, f):
        # Impact and slow drainage have independent time scales.
        u = (f-FIRST+1.)/(LAST-FIRST+2.)
        phase = self.phase+self.speed*(f-FIRST)
        u = np.clip(u*(.60+.40*u)+.0089*np.sin(phase), 0., 1.)
        x, t = self.tracks.sample(u)
        p, _, _, n = self.mould.at(x, t)
        wind = np.array([-1., .002, .045])
        along = _unit(wind-(wind*n).sum(-1, keepdims=True)*n)
        across = np.cross(n, along)
        growth = np.where(self.keep, .94, _smooth((f-self.born)/11.))
        rad = self.base*growth*(1.+.126*np.sin(phase)+.065*np.sin(1.71*phase))
        rad *= _smooth((1.55-np.abs(t))/.12)
        rad = np.maximum(.000002, rad)
        a = rad[:, None]*self.along*self.aspect[:, None]
        w = rad[:, None]*self.profile
        h = w*self.heights[:, None]
        foot = (p+.00013*n)[:, None, :] + a[..., None]*along[:, None, :]
        return _cross_section(foot, across[:, None, :], n[:, None, :], w, h)

    def light(self):
        return self.scale[:, None]*np.array([0., .14, .42, 1., 1.53, .02])


class _Runs:
    """One staggered group of freshly deposited tracks. Each leading bead
    accelerates along the wind, pulling out a thinner, pearled wet wake.
    """
    def __init__(self, mould, rng, start, n):
        r = rng.random
        self.mould = mould
        self.born = start + 16.*r(n)
        self.life = 20.+18.*r(n)
        self.wave = 2*pi*r(n)
        self.wiggle = .00015+.00064*r(n)
        self.glint = .45+1.21*r(n)**2
        self.scale = .00065+.00115*r(n)+.00161*r(n)**4
        self.flat = .31+.38*r(n)
        self.length = .023+.158*r(n)**1.64
        self.head = self.scale*(1.9+3.55*r(n))
        # Some trajectories start on the shoulders, keeping the centre quiet.
        x = 3.886+.488*r(n)
        t = (r(n)-.5)*np.where(x>4.13, 1.49, 2.37)
        self.tracks = _Tracks(mould, x, t, x-3.429, (r(n)-.50)*.073)
        self.profile = np.array([.024,.104,.183,.134,.202,.179,.262,.328,.708,1.,.68,.029])
        self.along = np.array([1.,.87,.73,.564,.388,.229,.087,.0,.0,.0,.0,.0])
        self.tip = np.array([1.,1.,1.,1.,1.,1.,1.,1.,.73,.4,.127,.0])
        self.rings = len(self.profile)
        self.modulate = (.52+r((n,self.rings))*.94)
        self.modulate[:, -4:] = 1.

    def __call__(self, f):
        age = np.clip((f-self.born)/self.life, 0., 1.)
        u = .59*age+.41*age*age
        x, t = self.tracks.sample(u)
        shear = _smooth((4.161-x)/.519)
        amp = _smooth(age/.101)*_smooth((1.-age)/.084)
        amp *= _smooth((1.539-np.abs(t))/.176)
        amp *= .635+.365*_smooth((f-FIRST+6.)/25.)
        amp *= .75+.25*shear
        dist = np.maximum(.00003, u*self.tracks.travel)
        q = self.wave+.417*(f-FIRST)
        wake = self.length*(.074+1.09*shear)*(.94+.096*np.sin(q))
        head = self.head*(.37+.85*shear)
        wake = wake[:, None]*self.along + head[:, None]*self.tip
        wake *= np.minimum(1., .97*dist/wake[:, 0])[:, None]
        d = (dist[:, None]-wake)/self.tracks.travel[:, None]
        x, t = self.tracks.sample(d)
        # Tiny irregularities remain fixed to the glass as the water passes.
        t += self.wiggle[:, None]*(np.sin(136.*x+self.wave[:, None]) + .34*np.cos(317.*x))
        p, _, _, n = self.mould.at(x, t)
        along = _unit(np.gradient(p, axis=1))
        across = _unit(np.cross(n, along))
        twinkle = 1.+.167*np.sin(q[:, None]+134.*wake)+.072*np.sin(237.*x)
        w = (self.scale*amp)[:, None]*self.profile*self.modulate*twinkle
        w = np.maximum(.000001, w)
        h = w*self.flat[:, None]
        return _cross_section(p+.00013*n, across, n, w, h)

    def light(self):
        return self.glint[:, None]*np.array([.0,.41,.77,.32,.81,.65,.51,.37,.56,1.2,1.72,.08])


def _cross_section(p, across, n, w, h):
    # The flat underside is closed in _topology. The arched side and
    # off-axis crest form two optical interfaces for rays leaving the cabin.
    span = np.array([-1., -.59, .036, .70, 1.])
    rise = np.array([0., .767, 1., .678, 0.])
    a = (w[..., None, None]*across[..., None, :])*span[:, None]
    b = (h[..., None, None]*n[..., None, :])*rise[:, None]
    return np.ascontiguousarray(p[..., None, :]+a+b, dtype=np.float32)


def _topology(n, rings):
    ids = np.arange(n*rings*5, dtype=np.int32).reshape(n, rings, 5)
    sides = np.stack((ids[:, :-1], ids[:, 1:], np.roll(ids[:, 1:], -1, axis=2),
                      np.roll(ids[:, :-1], -1, axis=2)), -1).reshape(-1, 4)
    smooth = np.zeros(len(sides)+2*n, dtype=np.int8)
    smooth[:len(sides)].reshape(-1, 5)[:, :4] = 1
    return (sides.tolist()+ids[:, 0, :].tolist()+ids[:, -1, ::-1].tolist(), smooth)


def _glints(sample, factor):
    # Only one edge of each ridge catches a slender reflected strip of bright
    # cloud. Its side depends on the physical orientation of that streamline.
    span = _unit((sample[:, :, -1]-sample[:, :, 0]).astype(float))
    # Brightest upper-right lobe of the storm sky in aircraft space.
    dot = (span*np.array([.887, -.422, .217])).sum(-1)
    a = _smooth(.5+dot*1.8)[..., None]
    rise = a*np.array([0., .035, .139, 1., 0.])+(1.-a)*np.array([0., 1., .139, .035, 0.])
    tone = np.empty(sample.shape[:-1]+(4,), dtype=np.float32)
    sky = np.clip(1.-.93*sample[:, :, 2, 1], .64, 1.36)
    tone[..., :3] = ((factor*sky)[..., None]*rise)[..., None]*np.array([.797, .914, 1.])
    tone[..., 3] = 1.
    return tone


def _water(name, glint, fraction):
    """Two-interface refraction plus a narrow softbox glint on the wet ridge.

    A small unscattered component preserves contrast when individual filaments
    are finer than a pixel and limits noisy paths through the translucent layer.
    """
    import bpy
    m = bpy.data.materials.new(TAG+name)
    if m.node_tree is None:
        m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = (x, y)
        return n
    connect = tree.links.new
    water = node('BsdfGlass', -680, 275)
    water.inputs['Color'].default_value = (.637, .703, .755, 1.)
    water.inputs['Roughness'].default_value = .021
    water.inputs['IOR'].default_value = 1.333
    gap = node('BsdfTransparent', -680, 54)
    gap.inputs['Color'].default_value = (.486, .544, .579, 1.)
    lens = node('MixShader', -367, 209)
    lens.inputs[0].default_value = fraction
    connect(water.outputs[0], lens.inputs[1])
    connect(gap.outputs[0], lens.inputs[2])
    cold = node('VertexColor', -678, -156)
    cold.layer_name = 'Highlight'
    skim = node('Emission', -366, -142)
    skim.inputs[1].default_value = glint
    connect(cold.outputs[0], skim.inputs[0])
    add = node('AddShader', -45, 135)
    connect(lens.outputs[0], add.inputs[0])
    connect(skim.outputs[0], add.inputs[1])
    surf = node('OutputMaterial', 197, 135)
    connect(add.outputs[0], surf.inputs['Surface'])
    if hasattr(m, 'cycles') and hasattr(m.cycles, 'emission_sampling'):
        m.cycles.emission_sampling = 'NONE'
    return m


def _linear(animation):
    action = animation.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = 'LINEAR'


def _wet_group(ship, coll, name, surface, material, first, last, step):
    """One contiguous set of topology-preserving samples, including shutter handles."""
    import bpy
    from cockpitQ import _gate
    # Sample beyond the cut for accurate deformation blur. Absolute shape keys
    # are evaluated in metres in the rig, never screen- or camera-relative.
    times = list(range(first-1, last+step+1, step))
    if times[-1] < last+1:
        times.append(times[-1]+step)
    initial = surface(times[0])
    count, rings = initial.shape[:2]
    faces, smooth = _topology(count, rings)
    me = bpy.data.meshes.new(TAG+name)
    me.from_pydata(initial.reshape(-1, 3).tolist(), [], faces)
    me.polygons.foreach_set('use_smooth', smooth)
    me.materials.append(material)
    # Sample a developed cross-section so a pulse starting at zero area
    # still has a defined highlight orientation.
    sample = surface((first+last)*.5)
    attr = me.color_attributes.new(name='Highlight', type='FLOAT_COLOR', domain='POINT')
    colors = _glints(sample, surface.light())
    attr.data.foreach_set('color', colors.ravel())
    me.update()
    o = bpy.data.objects.new(TAG+name, me)
    coll.objects.link(o)
    o.parent = ship
    o.visible_shadow = False
    o.visible_diffuse = False
    o.visible_volume_scatter = False
    o.visible_transmission = True
    if hasattr(o, 'cycles') and hasattr(o.cycles, 'use_deform_motion'):
        o.cycles.use_deform_motion = True
    _gate(o, ((first, last),))
    basis = o.shape_key_add(name='Wetted surface', from_mix=False)
    keys = me.shape_keys
    keys.use_relative = False
    blocks = [basis]
    for f in times[1:]:
        k = o.shape_key_add(name='Flow %04d'%f, from_mix=False)
        k.data.foreach_set('co', surface(f).ravel())
        blocks.append(k)
    if all(a.frame < b.frame for a, b in zip(blocks, blocks[1:])):
        for f, k in zip(times, blocks):
            k.interpolation = 'KEY_CATMULL_ROM'
            keys.eval_time = k.frame
            keys.keyframe_insert(data_path='eval_time', frame=f)
    else:
        # A few Blender builds assign identical absolute times on insertion.
        # The relative representation gives the same exact positions at keys.
        keys.use_relative = True
        for f, k in zip(times[1:], blocks[1:]):
            for frame, value in ((f-step, 0.), (f, 1.), (f+step, 0.)):
                k.value = value
                k.keyframe_insert(data_path='value', frame=frame)
    _linear(keys.animation_data)
    return o


def _veil(mould):
    """A continuous, rain-thin surface using airflow coordinates U and V.

    U names a streamline. V records time of flight down it, accounting for
    gradual acceleration away from the stagnation region. Interpolating these
    directly on the shell keeps the narrow wet paths attached through head
    motion, with no projections or camera-facing meshes.
    """
    n, k = 275, 89
    theta = np.linspace(-1.51, 1.51, n)
    start = np.full(n, 4.41)
    path = _Tracks(mould, start, theta, np.full(n, .989), -.003*np.cos(theta))
    a = np.broadcast_to(np.linspace(0., 1., k), (n, k))
    x, t = path.sample(a)
    p, _, _, normal = mould.at(x, t)
    fade = _smooth((1.514-np.abs(t))/.154)*_smooth(a/.108)
    fade *= _smooth((1.-a)/.065)
    shear = _smooth((4.115-x)/.408)
    width = (.082+.918*shear)*fade
    # A small, irregular capillary wander remains fixed on the mould.
    waver = .00052*np.sin(x*47.+31.*t)+.00021*np.sin(168.*x-113.*t)
    coord = np.stack((theta[:, None]+waver, a*(1.57-.61*a), width), -1)
    sky = (1.20-.70*np.sin(t))*(.74+.26*np.cos(t))
    # Keep the whole coating below the moving menisci.
    qty = (p+.000042*normal).reshape(-1, 3)
    colors = np.empty((n, k, 4), dtype=np.float32)
    colors[..., :3] = sky[..., None]*np.array([.769, .871, .941])
    colors[..., 3] = 1.
    ids = np.arange(n*k, dtype=np.int32).reshape(n, k)
    faces = np.stack((ids[:-1,:-1], ids[1:,:-1], ids[1:,1:], ids[:-1,1:]), -1)
    faces = faces[np.abs(t[:-1,:-1]) < 1.604]
    return qty, faces, np.ascontiguousarray(coord, dtype=np.float32), colors


def _mist_film(ship, coll, mould):
    """Subpixel capillary traces left by earlier impacts. The glass bends
    the wider filaments into the upper corners. Bright and dim streaks are
    independent of the larger, optically refractive moving volumes above."""
    import bpy
    from cockpitQ import _gate
    name = TAG+'Runback | curved wetting layer'
    verts, faces, uv, colors = _veil(mould)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces.tolist())
    attr = me.attributes.new('Airflow', 'FLOAT_VECTOR', 'POINT')
    attr.data.foreach_set('vector', uv.ravel())
    rgb = me.color_attributes.new(name='Silver sky', type='FLOAT_COLOR', domain='POINT')
    rgb.data.foreach_set('color', colors.ravel())
    me.update()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.parent = ship
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    o.visible_volume_scatter = False
    _gate(o, RUN)
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    me.materials.append(m)
    if hasattr(m, 'cycles') and hasattr(m.cycles, 'emission_sampling'):
        m.cycles.emission_sampling = 'NONE'
    tree = m.node_tree
    tree.nodes.clear()
    def node(kind, x, y, label=''):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = (x, y)
        if label:
            n.label = label
        return n
    def connect(target, i, v):
        if hasattr(v, 'node'):
            tree.links.new(v, target.inputs[i])
        else:
            target.inputs[i].default_value = v
    def op(kind, a, b, x, y):
        n = node('Math', x, y)
        n.operation = kind
        connect(n, 0, a)
        connect(n, 1, b)
        return n.outputs[0]
    def val(text, keys, x, y):
        o = node('Value', x, y, text).outputs[0]
        for f, v in keys:
            o.default_value = float(v)
            o.keyframe_insert(data_path='default_value', frame=f)
        return o
    def ramp(src, left, right, x, y):
        n = node('MapRange', x, y)
        n.clamp = True
        for i,v in enumerate((src, left, right, 0., 1.)):
            connect(n, i, v)
        return n.outputs[0]
    flow = node('Attribute', -2220, 128, 'Surface streamlines')
    flow.attribute_name = 'Airflow'
    split = node('SeparateXYZ', -2020, 137)
    connect(split, 0, flow.outputs['Vector'])
    U, V, fade = split.outputs[0], split.outputs[1], split.outputs[2]
    clock = val('Advection in metres',
                ((1138, -.066), (1148, .160), (1161, .390), (1178, .718),
                 (1195, .993), (1212, 1.267), (1227, 1.539)), -2030, -191)
    opacity = val('Liquid water content',
                  ((1140, .713), (1148, .86), (1161, .979), (1176, .875),
                   (1189, 1.03), (1205, .90), (1226, .89)), -678, -610)
    def layer(y, cross, length, speed, seed):
        along = op('SUBTRACT', V, op('MULTIPLY', clock, speed, -1780, y-170), -1560, y-107)
        mapping = node('CombineXYZ', -1120, y)
        connect(mapping, 0, op('MULTIPLY', U, cross, -1360, y+104))
        connect(mapping, 1, op('MULTIPLY', along, length, -1360, y-79))
        connect(mapping, 2, seed)
        gr = node('TexNoise', -896, y+80, 'Streamwise ripples')
        connect(gr, 'Vector', mapping.outputs[0])
        connect(gr, 'Scale', 1.)
        connect(gr, 'Detail', .541)
        connect(gr, 'Roughness', .397)
        connect(gr, 'Distortion', .097)
        noise = gr.outputs['Fac']
        bright = ramp(noise, .548, .693, -616, y+114)
        sharp = op('MULTIPLY', bright, bright, -394, y+111)
        dark = ramp(noise, .453, .279, -616, y-103)
        return sharp, dark
    a, b = layer(444, 256., 8.36, .976, 73.116)
    c, d = layer(-127, 592., 21.83, 1.34, 379.86)
    gain = op('MULTIPLY', fade, opacity, -148, -486)
    high = op('ADD', op('MULTIPLY', a, .332, -105, 628),
              op('MULTIPLY', c, .368, -105, 429), 112, 522)
    low = op('ADD', op('MULTIPLY', b, .344, -105, 180),
             op('MULTIPLY', d, .271, -105, -71), 112, 106)
    sky = node('VertexColor', 250, 717)
    sky.layer_name = 'Silver sky'
    light = node('Emission', 534, 577, 'Narrow sky reflection')
    connect(light, 0, sky.outputs[0])
    connect(light, 1, op('MULTIPLY', high, gain, 279, 443))
    clear = node('BsdfTransparent', 728, 187, 'Reflected sill')
    connect(clear, 0, op('SUBTRACT', 1., op('MULTIPLY', low, gain, 289, 129), 516, 190))
    add = node('AddShader', 973, 296)
    connect(add, 0, light.outputs[0])
    connect(add, 1, clear.outputs[0])
    out = node('OutputMaterial', 1190, 302)
    connect(out, 0, add.outputs[0])
    _linear(tree.animation_data)


def _wet_glass(ship, coll):
    from ship2 import bubble
    mould = _Mould(bubble)
    rng = np.random.default_rng(710947)
    _mist_film(ship, coll, mould)
    drops = _water('Condensate | bonded beads', 2.53, .23)
    streams = _water('Condensate | running water', 2.96, .32)
    pins = _Pins(mould, rng, 2180)
    _wet_group(ship, coll, 'Condensate | pinpoints', pins, drops, FIRST, LAST, 7)
    # Non-looping, staggered births and exits avoid any simultaneous resets
    # or motion-blur vectors jumping from one edge of the canopy to the other.
    for j, base in enumerate(range(FIRST-48, LAST+1, 16)):
        runs = _Runs(mould, rng, base, 248)
        name = 'Condensate | slipstream %02d'%(j+1)
        _wet_group(ship, coll, name, runs, streams, max(FIRST, base), min(LAST, base+54), 2)


def _patina(ship, coll):
    """Small assembly marks, polished catches and worn enamel around the
    actual optical shoe. Geometry sits on the milled surface, in metres.
    """
    from cockpitQ import _gate
    from ship2 import Shop, M, T, BR, STEEL, K, Z
    from mathutils import Vector as V
    import bpy
    g = Shop(ship)
    g.coll = coll
    for ink in (M, T, BR, STEEL, K):
        mat = bpy.data.materials.get('Kestrel | '+ink.kind)
        if mat:
            g.materials[ink.kind] = mat
    rng = np.random.default_rng(3109)
    r = rng.random
    def nick(x, y, length, width, angle, h, metal):
        p = V((x, y, h))
        a = V((cos(angle),sin(angle),0.))*length
        b = V((-sin(angle),cos(angle),0.))*width
        g.poly([p-.54*a-.21*b,p-.094*a-.49*b,p+.54*a-.12*b,
                p+.27*a+.33*b,p-.11*a+.5*b], metal)
    # Chipped black enamel on the front edge and scratches from tool access.
    for j in range(308):
        u = r()
        x = 3.7359+.091*u**3
        y = (r()-.5)*.201
        if abs(y) > .073+x-3.736 or (x-3.856)**2+y*y < .099**2:
            continue
        mixed = r()
        metal = STEEL if mixed > .937 else (T if mixed > .68 else (K if mixed < .29 else M))
        nick(x, y, .00061+.0047*r()**3, .00031+.00095*r()**2,
             1.53+.58*r()-.24, .87657+.00006*r(), metal)
    # Short grouped machining scars around the two service screws.
    for side in (-1., 1.):
        for j in range(11):
            a = 2.*pi*r()
            radius = .0075+.0052*r()
            nick(3.764+radius*cos(a),side*.082+radius*sin(a), .001+.003*r(),
                 .00037+.00058*r(),a+1.57,.87668, T if j%3 else STEEL)
        for j in range(4):
            x = 3.766+.0097*j
            g.box((x,side*.0988,.87683), (.0019,.0044,.00048), M if j else BR)
    # A narrow rim and fine witness marks pick up changing light as the ship banks.
    center = V((3.856, 0., .8585))
    g.lathe(center, Z, [(.02014,.06271),(.02031,.06286),(.02017,.06318)], [M, T], 72, caps=False)
    for j in range(48):
        a = j*pi/24.+.026
        pos = center+V((.06831*cos(a),.06831*sin(a),.02225))
        g.box(pos, (.00304 if j%4 else .0048,.00069,.00057), T if j%4 else STEEL, (0.,0.,a))
    o = g.commit(TAG+'Optical shoe | tool marks and registration')
    o.visible_shadow = False
    _gate(o, RUN)


def _bounces(ship, coll):
    import bpy
    from mathutils import Vector as V
    from cockpitQ import _gate
    from flight import key
    for label, position, target, width, height, rgb, watts in (
            ('Instrument spill', (3.57,.248,.987), (3.793,.178,.751),
             .149, .024, (.386,.852,1.), .031),
            ('Applied skylight', (4.142,-.016,.981), (3.856,.0,.882),
             .071, .055, (.942,.97,1.), .326),
            ('Canopy return', (3.589,-.173,1.195), (3.818,.008,.816),
             .222, .041, (.719,.884,1.), .225)):
        lamp = bpy.data.lights.new(TAG+label, 'AREA')
        lamp.shape = 'RECTANGLE'
        lamp.color = rgb
        lamp.size, lamp.size_y = width, height
        lamp.specular_factor = 1. if label == 'Applied skylight' else .69
        lamp.use_shadow = True
        o = bpy.data.objects.new(TAG+label, lamp)
        coll.objects.link(o)
        o.parent = ship
        o.location = position
        o.rotation_euler = (V(target)-V(position)).to_track_quat('-Z', 'Y').to_euler()
        _gate(o, RUN)
        for f, scale in ((FIRST-1, 0.), (FIRST-.5, .76), (1146, .87),
                         (1155, 1.13), (1168, .82), (1176, .93), (1185, 1.06),
                         (1197, .84), (1212, .92), (LAST+.5, 1.), (LAST+1, 0.)):
            key(lamp, 'energy', watts*scale, f)


def upgrade(scene, flight_pose=None):
    """Build and return the native camera. The reel owns the ship and cuts."""
    import bpy
    if flight_pose is None:
        from cloud_route import pose as flight_pose
    if bpy.data.objects.get(CAMERA) is not None:
        raise RuntimeError('Lost horizon has already been installed in this scene.')
    ship = bpy.data.objects['09   /   Rescue']
    coll = bpy.data.collections.new('31   /   Lost horizon   /   cockpit and spray')
    scene.collection.children.link(coll)
    cam = _camera(ship, coll)
    needle = _restore(coll)
    _instruments(coll, ship, needle, flight_pose)
    _wet_glass(ship, coll)
    _patina(ship, coll)
    _bounces(ship, coll)
    print('Lost horizon |', len(coll.objects), 'objects | flight instruments, angular wet glass, camera', flush=True)
    return cam

