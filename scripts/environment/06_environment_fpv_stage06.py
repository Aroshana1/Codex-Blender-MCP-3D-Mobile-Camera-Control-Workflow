"""Reference-inspired environment and editable 30 second FPV orbit study.
Geography is approximate, not GIS/survey data. Never deletes existing scenes.
"""
import bpy,math,random,json
from pathlib import Path
from mathutils import Vector,Quaternion
OUT=Path(__file__).resolve().parent;rng=random.Random(1967)
idx=9
while (OUT/f'nelum_fpv_v{idx:03d}.blend').exists() or bpy.data.scenes.get(f'Nelum_Environment_FPV_v{idx:03d}'):idx+=1
tag=f'v{idx:03d}'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_before_fpv_{tag}.blend'),copy=True)
source=bpy.data.scenes['Nelum_Daylight_v008'];bpy.context.window.scene=source
assert source.name.startswith('Nelum_Daylight'),'Use current daylight scene.'
bpy.ops.scene.new(type='FULL_COPY');scene=bpy.context.scene;scene.name='Nelum_Environment_FPV_'+tag
cols={}
for name in ['Environment_Terrain','Environment_Lake','Environment_Roads','Environment_Buildings','Environment_Trees','Environment_Site','FPV_Rig']:
    c=bpy.data.collections.new(name+'_'+tag);scene.collection.children.link(c);cols[name]=c
for o in scene.objects:
    if o.name.startswith('Neutral_presentation_ground'):o.hide_render=True;o.hide_set(True)
def mat(name,color,rough=.6,metal=.0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return m
soil=mat('Site muted grass',(.17,.25,.14));pave=mat('Site pale paving',(.49,.48,.41));roadmat=mat('Road asphalt',(.075,.085,.085));line=mat('Road markings',(.7,.7,.60))
water=mat('Beira-inspired lake water',(.025,.22,.18),.15,.25)
trunk=mat('Tree bark',(.12,.075,.035));foliage=[mat('Foliage_%d'%i,c) for i,c in enumerate([(.06,.20,.065),(.11,.27,.08),(.16,.29,.10)])]
walls=[mat('City plaster_%d'%i,c) for i,c in enumerate([(.62,.59,.49),(.43,.47,.46),(.70,.66,.56),(.38,.40,.39)])]
roofmat=mat('Reference red tiled roofs',(.36,.105,.055));glazing=mat('Distant city glass',(.12,.24,.28),.3,.35)
carM=[mat('Car_%d'%i,c) for i,c in enumerate([(.7,.72,.7),(.12,.17,.23),(.35,.065,.04)])]
cubeverts=[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.5,-.5,1),(.5,-.5,1),(.5,.5,1),(-.5,.5,1)]
cubefaces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
cache={};buildings=[]
def mesh(name,vs,fs,material,col):
    d=bpy.data.meshes.new(name+'_mesh');d.from_pydata(vs,[],fs);d.update();d.materials.append(material)
    o=bpy.data.objects.new(name,d);cols[col].objects.link(o);return o
def box(name,x,y,z,w,d,h,material,col):
    key=material.name
    if key not in cache:
        data=bpy.data.meshes.new('Reusable_box_'+key);data.from_pydata(cubeverts,[],cubefaces);data.materials.append(material);cache[key]=data
    o=bpy.data.objects.new(name,cache[key]);cols[col].objects.link(o);o.location=(x,y,z);o.scale=(w,d,h);return o
def flat(name,xy,z,material,col):return mesh(name,[(x,y,z) for x,y in xy],[tuple(range(len(xy)))],material,col)
def curve(name,paths,r,material,col):
    d=bpy.data.curves.new(name+'_curve','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0
    for path in paths:
        sp=d.splines.new('POLY');sp.points.add(len(path)-1)
        for p,co in zip(sp.points,path):p.co=(*co,1)
    d.materials.append(material);o=bpy.data.objects.new(name,d);cols[col].objects.link(o);return o
flat('Environment_ground_APPROX',[(-2500,-2500),(2500,-2500),(2500,2500),(-2500,2500)],-.25,soil,'Environment_Terrain')
shore=[(-210,160),(-65,110),(55,75),(125,-35),(175,-220),(330,-420),(600,-600),(1080,-570),(1280,-260),(1180,180),(880,440),(500,620),(150,650),(-170,420)]
flat('Lake_APPROX_NOT_SURVEYED',shore,-.08,water,'Environment_Lake')
def in_lake(x,y):
    inside=False;j=len(shore)-1
    for i,(xi,yi) in enumerate(shore):
        xj,yj=shore[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:inside=not inside
        j=i
    return inside
curve('Lakeside_promenade_APPROX',[[(x,y,.03) for x,y in shore+[shore[0]]]],3,pave,'Environment_Roads')
# Forecourt and parking read from overhead photo; orientation is a local artistic convention.
flat('Tower_forecourt',[(70*math.cos(i*math.tau/96),70*math.sin(i*math.tau/96)) for i in range(96)],.01,pave,'Environment_Site')
box('Entrance_approach',0,-90,.02,28,55,.04,pave,'Environment_Site')
box('Parking_surface',90,-82,.01,48,94,.06,roadmat,'Environment_Site')
for row in range(3):
    box('Parking_green_island',90,-112+row*30,.10,34,5,.2,soil,'Environment_Site')
    for j in range(7):
        x=73+j*5
        box('Parking_bay_line',x,-100+row*30,.1,.12,7,.02,line,'Environment_Site')
        if rng.random()>.35:box('Parked_car',x+2,-100+row*30,.15,1.9,4.2,1.35,rng.choice(carM),'Environment_Site')
def land_road(name,cross,start,end,vertical):
    for t in range(start,end,10):
        x,y=(cross,t+5) if vertical else (t+5,cross)
        w,d=(13,10) if vertical else (10,12)
        if not any(in_lake(x+dx,y+dy) for dx in [-w/2,0,w/2] for dy in [-d/2,0,d/2]):
            box(name,x,y,.01,w,d,.03,roadmat,'Environment_Roads')
for x in [-130,-295,-470,-700,1450]:land_road('Road_NS',x,-1100,400,True)
for y in [-160,-330,-510,-730,830]:
    center=-400 if y<0 else 100
    land_road('Road_EW',y,center-700,center+700,False)
for y in range(-650,401,24):
    if not in_lake(-130,y) and not in_lake(-130,y+5):
        box('Road_center_dash',-130,y,.055,.18,10,.02,line,'Environment_Roads')
# Curving western rail corridor, a visual proxy only.
rail=[]
for offset in [-5,-3,3,5]:rail.append([(-380+45*math.sin(t*.16)+offset,-750+t*25,.15) for t in range(56)])
curve('Western_rail_corridor_APPROX',rail,.2,dark if 'dark' in globals() else roadmat,'Environment_Roads')

def building(name,x,y,w,d,h,pitched=False):
    box(name,x,y,0,w,d,h,rng.choice(walls),'Environment_Buildings');buildings.append((x,y,w,d,h+(5 if pitched else 0)))
    if pitched:
        v=[(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h),(-w/2,0,h+5),(w/2,0,h+5)]
        ob=mesh(name+'_red_roof',v,[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)],roofmat,'Environment_Buildings');ob.location=(x,y,0)
    else:
        box(name+'_roof_lip',x,y,h,w+1,d+1,.6,pave,'Environment_Buildings')
        if h>30:
            for z in range(5,int(h)-1,5):
                box(name+'_window_band',x,y-d/2-.04,z,w*.86,.08,1.5,glazing,'Environment_Buildings')
                box(name+'_side_band',x+w/2+.04,y,z,.08,d*.86,1.5,glazing,'Environment_Buildings')
building('Red_roof_neighbor_proxy',-210,5,80,22,13,True)
building('Red_roof_wing_proxy',-242,-25,20,65,13,True)
building('Low_service_block_proxy',85,-182,50,24,9,True)
for i in range(260):
    x=rng.uniform(-1150,1500);y=rng.uniform(-1100,1100)
    if math.hypot(x,y)<200 or in_lake(x,y):continue
    if any(abs(x-r)<25 for r in [-130,-295,-470,-700,1450]) or any(abs(y-r)<25 for r in [-160,-330,-510,-730,830]):continue
    w=rng.uniform(14,40);d=rng.uniform(14,42);h=rng.uniform(10,48)
    if math.hypot(x,y)>600 and rng.random()<.18:h=rng.uniform(70,155)
    building('City_context_%03d'%i,x,y,w,d,h,h<22 and rng.random()<.35)

# Shared low-poly tree crowns, no external assets needed.
tree_meshes=[]
for mi,m in enumerate(foliage):
    vs=[(0,0,1.3),(0,0,-.8)]+[(math.cos(i*math.tau/10),math.sin(i*math.tau/10),0) for i in range(10)]
    fs=[]
    for i in range(10):fs.extend([(0,2+i,2+(i+1)%10),(1,2+(i+1)%10,2+i)])
    data=bpy.data.meshes.new('Reusable_tree_crown_%d'%mi);data.from_pydata(vs,[],fs);data.materials.append(m);tree_meshes.append(data)
trees=[]
for i in range(280):
    x=rng.uniform(-550,550);y=rng.uniform(-500,500)
    if math.hypot(x,y)<72 or in_lake(x,y) or (-16<x<16 and y>-135) or (65<x<115 and -135<y<0):continue
    if any(abs(x-a)<w/2+5 and abs(y-b)<d/2+5 for a,b,w,d,h in buildings):continue
    s=rng.uniform(3,6);h=rng.uniform(6,11)
    ob=bpy.data.objects.new('Tree_crown_%03d'%i,rng.choice(tree_meshes));cols['Environment_Trees'].objects.link(ob);ob.location=(x,y,h);ob.scale=(s,s,s)
    box('Tree_trunk',x,y,0,.5,.5,h,trunk,'Environment_Trees');trees.append((x,y,h+s*1.3,s))

# Flight controls: polar key poses; cubic interpolation yields continuous movement.
# time, radial distance, azimuth degrees, altitude, look-at elevation, bank degrees.
poses=[(0,160,-110,26,40,0),(3,100,-110,32,160,-5),(6,70,-65,82,215,-12),
       (12,70,95,205,245,-14),(17,66,250,277,245,-10),(20,92,330,355,275,-7),
       (27,95,540,398,255,-8),(30,75,610,425,215,0)]
ctrl=bpy.data.objects.new('FPV_FLIGHT_PARAMETERS',None);cols['FPV_Rig'].objects.link(ctrl)
ctrl['duration_seconds']=30;ctrl['fps']=24;ctrl['lens_mm']=20.0;ctrl['pose_table_json']=json.dumps(poses)
ctrl['environment_status']='Approximate photo-inspired geography. No real-world coordinates or survey accuracy.'
ctrl['edit_help']='Edit camera keys in Graph Editor. Poses in script regenerate a new flight. Flight path curve is a visual guide.'
data=bpy.data.cameras.new('FPV_20mm_camera');cam=bpy.data.objects.new('FPV_DRONE_CAMERA',data);cols['FPV_Rig'].objects.link(cam)
data.lens=20;data.sensor_width=36;data.clip_start=.15;data.clip_end=6500;cam.rotation_mode='QUATERNION'
def sample(time,index):
    for j in range(len(poses)-1):
        a,b=poses[j],poses[j+1]
        if time<=b[0]:
            t=(time-a[0])/(b[0]-a[0]);prev=poses[max(0,j-1)];nxt=poses[min(len(poses)-1,j+2)]
            m0=(b[index]-prev[index])/(b[0]-prev[0]);m1=(nxt[index]-a[index])/(nxt[0]-a[0])
            if j==0:m0=0
            if j==len(poses)-2:m1=0
            return (2*t**3-3*t*t+1)*a[index]+(t**3-2*t*t+t)*(b[0]-a[0])*m0+(-2*t**3+3*t*t)*b[index]+(t**3-t*t)*(b[0]-a[0])*m1
    return poses[-1][index]
scene.frame_start=1;scene.frame_end=720;scene.render.fps=24
positions=[];min_clear=1e9;collisions=[];lastq=None
for f in range(1,721):
    t=(f-1)*30/719;r=sample(t,1);angle=math.radians(sample(t,2));z=sample(t,3)
    pos=Vector((r*math.cos(angle),r*math.sin(angle),z));target=Vector((0,0,sample(t,4)))
    q=(target-pos).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(sample(t,5)))
    if lastq and lastq.dot(q)<0:q.negate()
    lastq=q.copy();cam.location=pos;cam.rotation_quaternion=q
    cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
    positions.append(tuple(pos))
    tower_r=40 if z<12 else (22 if 190<z<265 else (11 if z<190 else 9))
    min_clear=min(min_clear,r-tower_r)
    for x,y,w,d,h in buildings:
        if abs(pos.x-x)<w/2+2 and abs(pos.y-y)<d/2+2 and z<h+2:collisions.append((f,'building'))
    for x,y,h,s in trees:
        if math.hypot(pos.x-x,pos.y-y)<s+2 and z<h+2:collisions.append((f,'tree'))
path=curve('FPV_flight_path_EDITABLE_GUIDE',[positions],.15,line,'FPV_Rig');path.hide_render=True;path.hide_set(True)
assert min_clear>10 and not collisions, f'Clearance check failed: {min_clear}, {collisions[:4]}'
speed=max((Vector(b)-Vector(a)).length*24 for a,b in zip(positions,positions[1:]))
for f,name in [(1,'01 LAKE-SIDE APPROACH'),(73,'02 SHAFT CLIMB'),(289,'03 CROWN WRAP'),(409,'04 HIGH 360 ORBIT'),(649,'05 TOP-DOWN FINISH')]:scene.timeline_markers.new(name,frame=f)
scene.camera=cam;scene.frame_set(1);scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.filepath=str(OUT/f'nelum_fpv_{tag}_final_')
notes='''STAGE 06 - ENVIRONMENT + FPV FLIGHT
30 seconds / 24 fps / 720 frames / landscape 1920x1080 / 20 mm lens.
One continuous climbing FPV-style orbit, high full circle and top-down finish.
Timeline markers indicate shot phases. Camera motion is keyed every frame.
FPV_FLIGHT_PARAMETERS stores editable source pose table. Flight guide curve is
hidden by default and never renders. Frame positions checked against conservative
tower radii and nearby context building/tree bounds; not a real drone flight plan.
Lake shoreline, roads, parking and city are APPROXIMATE PHOTO-INSPIRED context,
not GIS geometry. No specific neighboring building is claimed to be exact.
References: attached aerial photos 2, 6, 8; lake-level photo 3; podium 9/10.
Final materials remain a study. Preview video uses low-cost Workbench shading.
Earlier scenes and an unsaved-session checkpoint are preserved.
'''
txt=bpy.data.texts.new('NELUM_FPV_README');txt.write(notes)
txt=bpy.data.texts.new('nelum_environment_fpv_stage06.py');txt.write((OUT/'nelum_environment_fpv_stage06.py').read_text(encoding='utf-8'))
if bpy.context.area and bpy.context.area.type=='CONSOLE':bpy.context.area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active;s.use_local_camera=False;s.camera=cam;s.shading.type='SOLID';s.shading.color_type='MATERIAL'
            s.clip_end=6500;s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=0;s.region_3d.view_camera_offset=(0,0)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_fpv_{tag}.blend'))
(OUT/f'nelum_fpv_{tag}_report.json').write_text(json.dumps({'scene':scene.name,'frames':720,'fps':24,'duration_seconds':30,'min_tower_radial_clearance_m':min_clear,'context_collision_count':len(collisions),'peak_speed_m_s':speed,'building_count':len(buildings),'tree_count':len(trees),'poses':poses,'notes':notes},indent=2),encoding='utf-8')
print('FPV_READY',tag)





