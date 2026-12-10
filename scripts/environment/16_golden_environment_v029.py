import bpy,math,random,json,ast
from pathlib import Path
from mathutils import Vector,Quaternion
O=Path(__file__).parent;rng=random.Random(29116);s=bpy.context.scene
assert s.name=='Nelum_Environment_v028'
s.name='Nelum_Golden_FPV_v029';s.use_fake_user=True
c=bpy.data.collections.new('Golden_Ground_Landscape_v029');s.collection.children.link(c)
# Reuse editable mesh-building routines without executing previous stages.
src=(O/'environment_detail_v028.py').read_text();tree=ast.parse(src)
for node in tree.body:
 if isinstance(node,ast.FunctionDef) and node.name in ['material','mesh','obj','noise','tube','box','leaf']:
  exec(compile(ast.Module(body=[node],type_ignores=[]),'<shared geometry helpers>','exec'))
buildings=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('Infill_building_','City_context_','Red_roof_neighbor_proxy','Red_roof_wing_proxy','Low_service_block_proxy')) and not any(t in o.name for t in ['_roof','_band'])]
shore=[(-210,160),(-65,110),(55,75),(125,-35),(175,-220),(330,-420),(600,-600),(1080,-570),(1280,-260),(1180,180),(880,440),(500,620),(150,650),(-170,420)]
def inlake(x,y):
 inside=False;j=len(shore)-1
 for i,(xi,yi) in enumerate(shore):
  xj,yj=shore[j]
  if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:inside=not inside
  j=i
 return inside
def shore_distance(x,y):
 p=Vector((x,y));best=1e6
 for a,b in zip(shore,shore[1:]+shore[:1]):
  a=Vector(a);b=Vector(b);d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared));best=min(best,(p-a-t*d).length)
 return best
lowflight=[]
for f in range(1,1105,6):
 s.frame_set(f)
 if s.camera.location.z<35:lowflight.append(s.camera.location.copy())
def blocked(x,y,margin=4):
 if math.hypot(x,y)<74 or inlake(x,y) or shore_distance(x,y)<margin+4:return True
 if abs(x)<20+margin and -122-margin<y<0:return True
 if 62-margin<x<118+margin and -134-margin<y<-30+margin:return True
 if any(abs(x-a)<8+margin for a in [-130,-295,-470,-700,1450]) or any(abs(y-a)<8+margin for a in [-160,-330,-510,-730,830]):return True
 return any(abs(x-o.location.x)<abs(o.scale.x)/2+margin and abs(y-o.location.y)<abs(o.scale.y)/2+margin for o in buildings)
def flight_clear(x,y,r=7,h=18):return all(p.z>h+3 or math.hypot(p.x-x,p.y-y)>r+4 for p in lowflight)
# Continuous fine ground cover, avoiding roads, water and structures.
grassmat=bpy.data.materials.get('v028 Mixed tropical turf')
if grassmat:
 n=grassmat.node_tree.nodes
 for node in n:
  if node.bl_idname=='ShaderNodeValToRGB':
   node.color_ramp.elements[0].color=(.045,.075,.018,1);node.color_ramp.elements[1].color=(.14,.18,.045,1)
  if node.bl_idname=='ShaderNodeTexNoise' and node.inputs['Scale'].default_value<1:node.inputs['Scale'].default_value=.055
gd=bpy.data.meshes.get('Reusable_grass_patch_4m');ng=0
for x0 in range(-285,220,4):
 for y0 in range(-285,240,4):
  x=x0+rng.uniform(-.6,.6);y=y0+rng.uniform(-.6,.6)
  if math.hypot(x,y)>320 or blocked(x,y,2):continue
  q=obj('Continuous_turf_%04d'%ng,gd,(x,y,0));q.rotation_euler.z=rng.random()*math.tau;q.scale=(1.18,1.18,rng.uniform(.65,1.05));ng+=1
# Dense but irregular landscape planting; asset meshes remain linked.
assets=[bpy.data.meshes.get('Shared_leafy_tree_'+str(i)) for i in range(5)]
existing=[(o.location.x,o.location.y,max(o.scale.x,o.scale.y)) for o in s.objects if o.name.startswith('Leafy_tree_')]
newtrees=0
for attempt in range(8500):
 x=rng.uniform(-380,300);y=rng.uniform(-370,310);size=rng.uniform(3.7,7.0)
 if math.hypot(x,y)>410 or blocked(x,y,size*.6) or not flight_clear(x,y,size+1):continue
 if any(math.hypot(x-a,y-b)<(size+r)*.70 for a,b,r in existing):continue
 q=obj('Landscape_tree_%04d'%newtrees,assets[newtrees%5],(x,y,0));q.scale=(size,size,rng.uniform(6.8,10.5));q.rotation_euler.z=rng.random()*math.tau
 existing.append((x,y,size));newtrees+=1
 if newtrees>=260:break
# A second tropical silhouette: reusable curved palms, with leaflets on fronds.
bark=bpy.data.materials.get('v028 Bark');lm=[bpy.data.materials.get('v028 Leaf tone '+str(i)) for i in range(5)]
v=[];f=[];ids=[]
for j in range(12):
 z=j*.85;tube(v,f,ids,(.012*z*z,0,z),(.012*(z+.85)**2,0,z+.85),.21-j*.006,.205-j*.006,0,9)
top=Vector((1.25,0,10.3))
for j in range(13):
 a=j*math.tau/13;u=Vector((math.cos(a),math.sin(a),0));w=Vector((-math.sin(a),math.cos(a),0));prev=top
 for k in range(1,19):
  t=k/18;p=top+u*(4.5*t)+Vector((0,0,2*math.sin(t*math.pi)-2.4*t*t));tube(v,f,ids,prev,p,.035*(1-t)+.006,.025*(1-t)+.004,1,4);prev=p
  for sign in [-1,1]:
   ln=.9*math.sin(math.pi*t)**.5+.08;end=p+w*sign*ln+u*.35+Vector((0,0,-.2));base=len(v)
   v.extend([tuple(p-u*.07),tuple(p+u*.07),tuple(end+u*.035),tuple(end-u*.035)]);f.append((base,base+1,base+2,base+3));ids.append(1+j%5)
pd=mesh('Reusable_coconut_palm_v029',v,f,[bark]+lm,ids);np=0
for a in range(0,360,19):
 x=86*math.cos(math.radians(a));y=86*math.sin(math.radians(a))
 if blocked(x,y,3) or not flight_clear(x,y,6,15):continue
 q=obj('Garden_palm_%02d'%np,pd,(x,y,0));q.scale=(1,1,rng.uniform(.9,1.2));q.rotation_euler.z=rng.random()*math.tau;np+=1
# Paving: metre-scaled stone blocks with fine grain and shallow recessed joints.
pave=noise(material('v029 Cut sandstone paving',(.44,.40,.31)),[(.26,.24,.19),(.57,.51,.40)],3,.006)
n=pave.node_tree.nodes;l=pave.node_tree.links;p=n.get('Principled BSDF');g=n.new('ShaderNodeNewGeometry');br=n.new('ShaderNodeTexBrick');l.new(g.outputs['Position'],br.inputs['Vector']);br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=1.2;br.inputs['Row Height'].default_value=.6;br.inputs['Mortar Size'].default_value=.012;br.inputs['Mortar Smooth'].default_value=.01;br.inputs['Color1'].default_value=(.42,.39,.32,1);br.inputs['Color2'].default_value=(.58,.54,.44,1);br.inputs['Mortar'].default_value=(.18,.17,.14,1);l.new(br.outputs['Color'],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.012;b.invert=True;l.new(br.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
for o in s.objects:
 if o.type=='MESH' and o.name.startswith(('Tower_forecourt','Entrance_approach')):o.material_slots[0].link='OBJECT';o.material_slots[0].material=pave
wood=noise(material('v029 Teak benches',(.18,.08,.025)),[(.08,.03,.009),(.35,.17,.055)],5,.003)
metal=material('v029 Powder coated metal',(.035,.045,.04),.4);stone=material('v029 Garden concrete',(.28,.26,.22),.85)
def built(name,v,f,ids,mats,loc=(0,0,0),angle=0):
 q=obj(name,mesh(name+'_mesh',v,f,mats,ids),loc);q.rotation_euler.z=angle;return q
# Repeated benches, planters, rubbish bins and low lamps appear during close passes.
v=[];f=[];ids=[]
for yy in [-.23,-.08,.07,.22]:box(v,f,ids,(0,yy,.48),(2,.12,.06),0)
for zz in [.74,.91,1.08]:box(v,f,ids,(0,.27,zz),(2,.06,.12),0)
for xx in [-.72,.72]:box(v,f,ids,(xx,0,.25),(.07,.45,.5),1);box(v,f,ids,(xx,.28,.75),(.06,.06,.65),1)
bench=mesh('Shared_park_bench',v,f,[wood,metal],ids)
props=0
for i in range(18):
 a=i*math.tau/18;x=62*math.cos(a);y=62*math.sin(a)
 if y<-50 and abs(x)<22:continue
 q=obj('Forecourt_bench_%02d'%i,bench,(x,y,.06));q.rotation_euler.z=a+math.pi/2
 v=[];f=[];ids=[];box(v,f,ids,(0,0,.36),(.55,.55,.72),1);box(v,f,ids,(0,0,.76),(.62,.62,.06),0)
 built('Litter_bin_%02d'%i,v,f,ids,[metal,stone],(x+1.8*math.sin(a),y-1.8*math.cos(a),.06));props+=2
 v=[];f=[];ids=[];box(v,f,ids,(0,0,.28),(2.1,1.1,.56),0)
 built('Raised_planter_%02d'%i,v,f,ids,[stone],(x*1.08,y*1.08,.03),a)
 q=obj('Planter_shrub_%02d'%i,assets[i%5],(x*1.08,y*1.08,.55));q.scale=(1.05,.6,.65);props+=2
# Better car silhouettes replace only the visible rectangular proxies.
carpaint=[material('v029 Car paint '+str(i),col,.22) for i,col in enumerate([(.32,.045,.018),(.54,.55,.48),(.035,.07,.09)])]
glass=material('v029 Vehicle glass',(.025,.05,.055),.15);rubber=material('v029 Tyre rubber',(.012,.014,.012),.8)
cars=[]
for mi in range(3):
 v=[];f=[];ids=[];box(v,f,ids,(0,0,.58),(1.8,4,.65),0);box(v,f,ids,(0,-.15,1.07),(1.5,2.1,.55),1)
 box(v,f,ids,(0,-.15,1.36),(1.52,2.15,.08),0)
 for x in [-.88,.88]:
  for y in [-1.25,1.25]:tube(v,f,ids,(x-.1,y,.35),(x+.1,y,.35),.34,.34,2,12)
 cars.append(mesh('Reusable_detailed_car_'+str(mi),v,f,[carpaint[mi],glass,rubber],ids))
nc=0
for o in list(s.objects):
 if o.name.startswith('Parked_car') and not o.hide_render:
  q=obj('Detailed_parked_car_%02d'%nc,cars[nc%3],o.location);q.rotation_euler=o.rotation_euler;o.hide_render=True;o.hide_set(True);nc+=1
# Building additions: entrance canopies, vertical facade fins, rooftop tanks.
facade=material('v029 Warm stucco',(.50,.43,.32),.8);roofmetal=material('v029 Rooftop steel',(.32,.34,.32),.45);nb=0
for o in buildings:
 if math.hypot(o.location.x,o.location.y)>430:continue
 w,d,h=map(abs,o.scale)
 if min(w,d,h)<3:continue
 v=[];f=[];ids=[]
 box(v,f,ids,(0,-d/2-1.1,3.1),(min(8,w*.65),2.4,.2),0)
 for xx in [-w*.32,w*.32]:box(v,f,ids,(xx,-d/2-.12,h*.5),(.25,.4,h),0)
 for z in [h+.5]:
  tube(v,f,ids,(w*.25,d*.15,z),(w*.25,d*.15,z+1.5),1,1,1,16)
  box(v,f,ids,(-w*.2,d*.2,z+.4),(2.6,1.5,.8),1)
 built('Building_street_roof_details_%03d'%nb,v,f,ids,[facade,roofmetal],o.location);nb+=1
# Low golden sunlight and coherent bright sky disc for petal reflections.
ctrl=bpy.data.objects['ATMOSPHERE_ART_DIRECTION'];ctrl['sun_strength']=5.8;ctrl['sky_strength']=1.05;ctrl['ground_mist_density']=.0065
sun=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith('Animation_daylight_sun'))
sun.data=sun.data.copy();sun.data.color=(1,.65,.34);sun.data.angle=math.radians(.75);sun.rotation_euler=(math.radians(77),0,math.radians(135))
s.world=s.world.copy();n=s.world.node_tree.nodes;l=s.world.node_tree.links
sky=n.get('Horizon_to_zenith_blue');sky.inputs[1].default_value=(.72,.43,.21,1);sky.inputs[2].default_value=(.035,.12,.31,1)
bg=next(q for q in n if q.bl_idname=='ShaderNodeBackground');old=bg.inputs['Color'].links[0].from_socket
tc=next(q for q in n if q.bl_idname=='ShaderNodeTexCoord');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(tc.outputs['Normal'],dot.inputs[0]);direction=sun.rotation_euler.to_quaternion()@Vector((0,0,1));dot.inputs[1].default_value=tuple(-direction)
disc=n.new('ShaderNodeMapRange');disc.clamp=True;disc.inputs['From Min'].default_value=math.cos(math.radians(.65));disc.inputs['From Max'].default_value=math.cos(math.radians(.24));l.new(dot.outputs['Value'],disc.inputs['Value'])
mix=n.new('ShaderNodeMixRGB');mix.blend_type='ADD';l.new(disc.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=(35,16,5,1);l.new(mix.outputs[0],bg.inputs['Color'])
for o in s.objects:
 if o.name.startswith('Far_terrain_ring') and o.type=='MESH':
  for m in o.data.materials:
   if m and m.use_nodes:
    for node in m.node_tree.nodes:
     if node.bl_idname=='ShaderNodeEmission':node.inputs['Color'].default_value=(.756,.4515,.2205,1)
for m in bpy.data.materials:
 if m.use_nodes and any(t in m.name.lower() for t in ['inner rose','upper rose','middle ruby','lower ruby','lotus magenta']):
  p=m.node_tree.nodes.get('Principled BSDF')
  if p:p.inputs['Coat Weight'].default_value=.85;p.inputs['Coat Roughness'].default_value=.075
# Copy the flight action, then add restrained low-frequency FPV attitude drift.
cam=s.camera;cam.animation_data.action=cam.animation_data.action.copy();cam.data=cam.data.copy();last=None
for frame in range(1,1105):
 s.frame_set(frame);t=(frame-1)/24
 q=cam.rotation_quaternion.copy()@Quaternion((0,0,1),math.radians(.18*math.sin(t*2.1)+.08*math.sin(t*5.7)))@Quaternion((1,0,0),math.radians(.09*math.sin(t*3.3)))
 if last and last.dot(q)<0:q.negate()
 cam.rotation_quaternion=q;cam.keyframe_insert(data_path='rotation_quaternion',frame=frame);last=q.copy()
cam['v029_attitude_drift_degrees']=.26;cam['flight_positions_preserved']=True;cam.data.dof.use_dof=False
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.40;s.eevee.taa_render_samples=64;s.eevee.use_raytracing=True;s.view_settings.exposure=-.7
s.frame_set(1);s.render.resolution_percentage=100
report={'added_trees':newtrees,'added_palms':np,'continuous_grass_patches':ng,'forecourt_props':props,'improved_cars':nc,'additional_building_details':nb,'sun_elevation_degrees':13,'motion_blur_shutter_frames':.4,'camera_position_change':False,'context_status':'Procedural approximate landscaping and architecture, not surveyed.'}
t=bpy.data.texts.new('GOLDEN_ENVIRONMENT_v029_NOTES');t.write(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_golden_v029.blend'));(O/'golden_v029_report.json').write_text(json.dumps(report,indent=2))
s.render.resolution_percentage=50;s.eevee.taa_render_samples=24
for frame in [1,145,409,1104]:
 s.frame_set(frame);s.render.filepath=str(O/f'golden_v029_preview_{frame:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
print('GOLDEN_V029_COMPLETE',flush=True)





