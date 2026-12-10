import bpy, math, random, json
from pathlib import Path
from mathutils import Vector
O=Path(__file__).parent; rng=random.Random(27015)
s=bpy.context.scene; assert s.name=='Nelum_Atmosphere_v026'
s.name='Nelum_Environment_v028'; s.use_fake_user=True
c=bpy.data.collections.new('Environment_Detail_v028');s.collection.children.link(c)
def material(name,color,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
 return m
def mesh(name,v,f,mats,indices=None):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 for m in mats:d.materials.append(m)
 if indices:
  for p,i in zip(d.polygons,indices):p.material_index=i
 return d
def obj(name,d,loc=(0,0,0)):
 o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=loc;return o
def noise(m,colors,scale,bump=.03):
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=5;l.new(g.outputs['Position'],t.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*colors[0],1);r.color_ramp.elements[1].color=(*colors[1],1);l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=65;l.new(g.outputs['Position'],fine.inputs[0]);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=bump;l.new(fine.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 return m
# World-space textures keep appropriate scale on large ground surfaces.
grass=noise(material('v028 Mixed tropical turf',(.1,.16,.035)),[(.035,.065,.012),(.20,.23,.065)],.18,.035)
soil=noise(material('v028 Exposed earth',(.12,.08,.035)),[(.065,.041,.018),(.23,.15,.065)],1.2,.045)
paving=noise(material('v028 Weathered stone paving',(.4,.38,.32)),[(.26,.27,.24),(.52,.5,.43)],2,.012)
asphalt=noise(material('v028 Fine asphalt aggregate',(.07,.075,.07)),[(.035,.04,.04),(.11,.12,.115)],9,.008)
for o in s.objects:
 if o.type!='MESH' or not o.material_slots:continue
 if o.name.startswith(('Environment_ground','Parking_green_island')):m=grass
 elif o.name.startswith(('Tower_forecourt','Entrance_approach','Urban_building_plot')):m=paving
 elif o.name.startswith(('Road_NS','Road_EW','Parking_surface')):m=asphalt
 else:continue
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
# Reusable botanical meshes: tapered trunks and branches, pointed bent leaves.
bark=noise(material('v028 Bark',(.12,.08,.035)),[(.045,.03,.016),(.20,.14,.065)],4,.04)
leaves=[]
for i,col in enumerate([(.035,.095,.012),(.07,.16,.022),(.14,.23,.04),(.035,.12,.045),(.22,.28,.065)]):
 m=material('v028 Leaf tone '+str(i),col,.48);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Subsurface Weight'].default_value=.08
 leaves.append(m)
def tube(v,f,ids,a,b,r1,r2,mi=0,N=7):
 a=Vector(a);b=Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)))
 if u.length<.01:u=axis.cross(Vector((0,1,0)))
 u.normalize();w=axis.cross(u);base=len(v)
 for pt,r in [(a,r1),(b,r2)]:
  for j in range(N):v.append(tuple(pt+r*(math.cos(j*math.tau/N)*u+math.sin(j*math.tau/N)*w)))
 for j in range(N):f.append((base+j,base+(j+1)%N,base+(j+1)%N+N,base+j+N));ids.append(mi)
 f.append(tuple(base+N+j for j in range(N)));ids.append(mi)
def leaf(v,f,ids,center,length,width,mi):
 a=rng.uniform(0,math.tau);tilt=rng.uniform(-.65,.65);u=Vector((math.cos(a),math.sin(a),tilt)).normalized();w=Vector((-math.sin(a),math.cos(a),0));p=Vector(center);base=len(v)
 for pt in [p-u*length*.5,p-w*width*.5,p+Vector((0,0,length*.09)),p+w*width*.5,p+u*length*.5]:v.append(tuple(pt))
 f.extend([(base,base+1,base+2),(base,base+2,base+3),(base+1,base+4,base+2),(base+2,base+4,base+3)]);ids.extend([mi]*4)
assets=[]
for variant in range(5):
 v=[];f=[];ids=[];tube(v,f,ids,(0,0,0),(.08,-.04,1.05),.075,.025)
 for j in range(20):
  a=j*2.399+variant;rad=rng.uniform(.35,.92);h=rng.uniform(.68,1.38);end=Vector((rad*math.cos(a),rad*math.sin(a),h));start=Vector((.04,0,rng.uniform(.38,.8)))
  elbow=start.lerp(end,.52)+Vector((0,0,.13));tube(v,f,ids,start,elbow,.025,.012);tube(v,f,ids,elbow,end,.012,.003)
  for k in range(350):
   az=rng.uniform(0,math.tau);rr=math.sqrt(rng.random())*.31;p=end+Vector((rr*math.cos(az),rr*math.sin(az),rng.uniform(-.17,.23)))
   leaf(v,f,ids,p,rng.uniform(.08,.16),rng.uniform(.035,.065),1+rng.randrange(len(leaves)))
 d=mesh('Shared_leafy_tree_'+str(variant),v,f,[bark]+leaves,ids);assets.append(d)
count=0
for o in list(s.objects):
 if o.name.startswith('Detailed_tree_') and not o.name.startswith('Detailed_tree_trunk') and o.type=='MESH' and not o.hide_render:
  # Preserve the prior tree objects; replacement is independently editable.
  size=max(o.scale.x,o.scale.y);h=o.location.z
  q=obj('Leafy_tree_%04d'%count,assets[count%len(assets)],(o.location.x,o.location.y,0));q.scale=(size,size,max(5,h+size*.6)/1.6);q.rotation_euler.z=o.rotation_euler.z
  q['asset_variant']=count%len(assets);o.hide_render=True;o.hide_set(True);count+=1
for o in s.objects:
 if o.name.startswith('Detailed_tree_trunk'):o.hide_render=True;o.hide_set(True)
# Ground-cover mesh tiles with actual grass blades, shared among near-site patches.
gmat=[material('v028 Grass blade '+str(i),col,.8) for i,col in enumerate([(.055,.10,.015),(.13,.19,.035),(.22,.24,.075)])]
v=[];f=[];ids=[]
for k in range(2800):
 a0=rng.random()*math.tau;rr=2.5*math.sqrt(rng.random());x=rr*math.cos(a0);y=rr*math.sin(a0);h=rng.uniform(.05,.16)*(1-0.7*(rr/2.5)**2);a=rng.random()*math.tau;w=.012;dx=math.cos(a)*w;dy=math.sin(a)*w;base=len(v)
 v.extend([(x-dx,y-dy,-.23),(x+dx,y+dy,-.23),(x+dx*.5+.04,y+dy*.5,-.23+h*.6),(x+.07,y,-.23+h)])
 f.extend([(base,base+1,base+2),(base,base+2,base+3)]);mi=rng.randrange(3);ids.extend([mi,mi])
gd=mesh('Reusable_grass_patch_4m',v,f,gmat,ids)
shore=[(-210,160),(-65,110),(55,75),(125,-35),(175,-220),(330,-420),(600,-600),(1080,-570),(1280,-260),(1180,180),(880,440),(500,620),(150,650),(-170,420)]
def inlake(x,y):
 inside=False;j=len(shore)-1
 for i,(xi,yi) in enumerate(shore):
  xj,yj=shore[j]
  if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:inside=not inside
  j=i
 return inside
buildings=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('Infill_building_','City_context_','Red_roof_neighbor_proxy','Red_roof_wing_proxy','Low_service_block_proxy')) and not any(t in o.name for t in ['_roof','_band'])]
def blocked(x,y):
 if math.hypot(x,y)<74 or inlake(x,y) or (abs(x)<19 and -121<y<0) or (63<x<117 and -133<y<-30):return True
 if any(abs(x-a)<10 for a in [-130,-295,-470,-700,1450]) or any(abs(y-a)<9 for a in [-160,-330,-510,-730,830]):return True
 return any(abs(x-o.location.x)<abs(o.scale.x)/2+5 and abs(y-o.location.y)<abs(o.scale.y)/2+5 for o in buildings)
ng=0
for k in range(2500):
 x=rng.uniform(-260,180);y=rng.uniform(-260,180)
 if blocked(x,y):continue
 q=obj('Grass_patch_%04d'%ng,gd,(x,y,0));q.rotation_euler.z=rng.random()*math.tau;ng+=1
 if ng>=800:break
# Architectural components are combined per building, preserving original masses.
wall=noise(material('v028 Facade limestone',(.55,.53,.45)),[(.36,.35,.31),(.68,.65,.56)],.7,.008)
trim=material('v028 Painted concrete trims',(.63,.63,.57),.65)
dark=material('v028 Balcony metal',(.06,.075,.075),.35);dark.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.6
glass=material('v028 Recessed blue windows',(.035,.075,.085),.18);glass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.55
roof=material('v028 Roof parapet',(.32,.33,.30),.85)
def box(v,f,ids,center,size,mi):
 x,y,z=center;a,b,h=[q*.5 for q in size];base=len(v)
 v.extend([(x+dx*a,y+dy*b,z+dz*h) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
 f.extend([tuple(base+i for i in q) for q in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]);ids.extend([mi]*6)
nb=0
for o in buildings:
 if math.hypot(o.location.x,o.location.y)>650:continue
 w,d,h=map(abs,o.scale);v=[];f=[];ids=[]
 if min(w,d,h)<3:continue
 # Setback rooftop room, parapets and projecting floor slabs.
 for yy in [-d/2,d/2]:box(v,f,ids,(0,yy,h+.6),(w,.25,1.2),4)
 for xx in [-w/2,w/2]:box(v,f,ids,(xx,0,h+.6),(.25,d,1.2),4)
 for z in range(3,int(h),3):
  box(v,f,ids,(0,0,z),(w+.3,d+.3,.18),1)
  for side in [-1,1]:
   for xi in range(max(1,int(w/3.5))):
    x=-w/2+1.8+xi*3.5
    if x>w/2-1:continue
    y=side*(d/2+.08)
    box(v,f,ids,(x,y,z-1.35),(1.7,.12,1.7),3)
    box(v,f,ids,(x,y+side*.35,z-.38),(2.1,.85,.12),1)
    if nb%3==0:
     box(v,f,ids,(x,y+side*.6,z-2.3),(2.4,1.3,.18),1)
     box(v,f,ids,(x,y+side*1.15,z-1.8),(2.4,.07,.07),2)
     for xx in [-1.1,0,1.1]:box(v,f,ids,(x+xx,y+side*1.15,z-2.0),(.045,.045,.6),2)
  for side in [-1,1]:
   for yi in range(max(1,int(d/3.5))):
    y=-d/2+1.8+yi*3.5
    if y>d/2-1:continue
    box(v,f,ids,(side*(w/2+.08),y,z-1.35),(.12,1.7,1.7),3)
    box(v,f,ids,(side*(w/2+.35),y,z-.38),(.85,2.1,.12),1)
 q=obj('Architectural_facade_%04d'%nb,mesh('Facade_details_%04d'%nb,v,f,[wall,trim,dark,glass,roof],ids),o.location)
 q['status']='Procedural approximate context facade; not a measured neighboring building.';nb+=1
ctrl=obj('ENVIRONMENT_DETAIL_PARAMETERS',None);ctrl['tree_variants']=5;ctrl['tree_leaf_count_per_asset']=7000;ctrl['grass_patches']=ng;ctrl['detailed_buildings']=nb;ctrl['status']='Procedural art-directed context. Regenerate using environment_detail_v028.py; previous project retained.'
s.frame_set(1);s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_environment_v028.blend'))
(O/'environment_v028_report.json').write_text(json.dumps({'trees':count,'grass_patches':ng,'detailed_buildings':nb,'scene':s.name,'frames':s.frame_end},indent=2))
s.render.resolution_percentage=50;s.render.use_motion_blur=False;s.eevee.taa_render_samples=24
for frame in [1,145,481,1104]:
 s.frame_set(frame);s.render.filepath=str(O/f'environment_v028_preview_{frame:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
print('ENVIRONMENT_V028_COMPLETE',flush=True)





