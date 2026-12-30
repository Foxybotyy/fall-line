"""Broken patches of rain and alternating sheets of skylight."""
import bpy as b
from cloud_world import interp,seq
def upgrade(s):
 m=next(m for m in b.data.materials if 'Runback | curved wetting' in m.name)
 tree=m.node_tree
 def node(kind,x,y,label=''):
  o=tree.nodes.new('ShaderNode'+kind)
  o.location=(x,y);o.label=label
  return o
 def plug(o,i,a):
  if hasattr(a,'node'):tree.links.new(a,o.inputs[i])
  else:o.inputs[i].default_value=a
 def op(k,a,c,x,y):
  n=node('Math',x,y);n.operation=k;plug(n,0,a);plug(n,1,c)
  return n.outputs[0]
 # Let bright beads cross a moving, irregularly wetted canopy. Break
 # the radial filaments into separate runs with a slow cross-wind.
 for n in list(tree.nodes):
  if n.type=='MATH' and n.operation=='MULTIPLY' and not n.inputs[1].is_linked:
   a=n.inputs[1].default_value
   if abs(a-8.36)<.01:n.inputs[1].default_value=17.71
   elif abs(a-21.83)<.01:n.inputs[1].default_value=36.12
  if n.type=='MAP_RANGE':
   if n.inputs[1].default_value>.5:
    n.inputs[1].default_value=.553;n.inputs[2].default_value=.684
   else:n.inputs[1].default_value=.413
  if n.label=='Streamwise ripples':
   n.inputs['Detail'].default_value=1.417;n.inputs['Distortion'].default_value=.124
 vec=next(n for n in tree.nodes if n.type=='SEPXYZ')
 t=next(n for n in tree.nodes if n.label=='Advection in metres').outputs[0]
 flow=node('CombineXYZ',-1136,-1055)
 plug(flow,0,op('MULTIPLY',vec.outputs[0],28.7,-1406,-865))
 drift=op('SUBTRACT',vec.outputs[1],op('MULTIPLY',t,.613,-1820,-1042),-1621,-1081)
 plug(flow,1,op('MULTIPLY',drift,3.457,-1371,-1080));plug(flow,2,173.42)
 iso=node('TexNoise',-919,-1107,'Patches of water')
 plug(iso,'Vector',flow.outputs[0]);plug(iso,'Scale',1.);plug(iso,'Roughness',.612);plug(iso,'Detail',3.16);plug(iso,'Distortion',.169)
 patch=node('MapRange',-670,-1032,'Broken streams')
 patch.interpolation_type='SMOOTHSTEP'
 for j,a in enumerate((iso.outputs[0],.352,.687,.164,1.14)):plug(patch,j,a)
 gain=next(n for n in tree.nodes if n.label=='Liquid water content').outputs[0]
 links=[l.to_socket for l in gain.links]
 new=op('MULTIPLY',gain,patch.outputs[0],-405,-791)
 for p in links:tree.links.new(new,p)
 # Lower the broad white component of the overcast. Preserve the beam
 # of direct light and open the smaller whorls inside the dark bank.
 g=s.world.node_tree
 bright=next(n for n in g.nodes if n.label=='Thin spot in the overcast')
 bright.inputs[2].default_value=(.247,.291,.331,1.)
 ramp=next(n for n in g.nodes if n.label=='Liquid sky').color_ramp
 for e in ramp.elements:
  c=e.color;amt=.407+.662*(e.position**2)
  e.color=(c[0]*amt,c[1]*amt,c[2]*amt,1.)
 level=next(n for n in g.nodes if n.label=='Patchy sky').outputs[0]
 seq(level,'default_value',[(1140,1.09),(1146,.775),(1155,.589),(1161,.92),(1173,1.12),(1184,.786),(1193,.457),(1200,.793),(1208,.94),(1219,1.356),(1225,1.39)])
 interp(g,1140)
 print('Wet glass | rain patches and scud',len(links),flush=True)
