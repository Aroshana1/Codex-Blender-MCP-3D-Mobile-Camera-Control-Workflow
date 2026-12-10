"""Append a 16-second dive/petal pass/stem drop/flip to the preserved 30s flight."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
O=Path(__file__).parent
source=bpy.context.scene;source.frame_set(720)
bpy.ops.scene.new(type='FULL_COPY');s=bpy.context.scene;s.name='Nelum_FPV_Extended_v021';s.use_fake_user=True
c=bpy.data.collections.new('FPV_Dive_Extension_v021');s.collection.children.link(c)
s.frame_set(720)
cam=s.camera.copy();cam.name='FPV_EXTENDED_CAMERA';cam.data=source.camera.data.copy();cam.animation_data.action=source.camera.animation_data.action.copy();c.objects.link(cam);s.camera=cam
startloc=cam.location.copy();startq=cam.rotation_quaternion.copy()
# time, radius, azimuth degrees, altitude, aim elevation, lens mm, bank degrees
poses=[(0,75,610,425,215,22,0),
 (1.5,46,615,350,252,24,-5),
 (3.2,24,625,267,246,30,-10),
 (4.5,22,655,244,239,34,-12),
 (5.5,24,675,225,218,24,-6),
 (5.95,24,675,210,175,20,-2),
 (6.4,18,675,197,154,18,0),
 (9.2,18,675,83,37,18,0),
 (10.5,29,675,41,9,18,0),
 (11.5,47,675,25,6,18,0),
 (13.1,65,670,12,105,18,0),
 (14.4,72,665,4.5,80,15,0),
 (16,75,660,3,65,12,0)]
# Monotone cubic interpolation avoids geometric overshoot at the crown and ground.
def sample(t,k):
    xs=[p[0] for p in poses];ys=[p[k] for p in poses]
    ds=[(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(len(xs)-1)]
    ms=[0.0]
    for i in range(1,len(xs)-1):
        a,b=ds[i-1],ds[i]
        if a*b<=0:ms.append(0.0)
        else:
            h0=xs[i]-xs[i-1];h1=xs[i+1]-xs[i];w0=2*h1+h0;w1=h1+2*h0;ms.append((w0+w1)/(w0/a+w1/b))
    ms.append(0.0)
    for i in range(len(xs)-1):
        if t<=xs[i+1]:
            h=xs[i+1]-xs[i];u=(t-xs[i])/h
            return (2*u**3-3*u*u+1)*ys[i]+(u**3-2*u*u+u)*h*ms[i]+(-2*u**3+3*u*u)*ys[i+1]+(u**3-u*u)*h*ms[i+1]
    return ys[-1]
def smooth(u):u=max(0,min(1,u));return u*u*u*(u*(u*6-15)+10)
cam.data.lens=22;cam.data.keyframe_insert(data_path='lens',frame=720)
cam.data.clip_start=2;cam.data.keyframe_insert(data_path='clip_start',frame=720)
cam.data.clip_start=.5;cam.data.keyframe_insert(data_path='clip_start',frame=744)
positions=[];minclear=1e9;maxstep=0;last=startq.copy()
for f in range(721,1105):
    t=(f-720)/24;r=sample(t,1);a=math.radians(sample(t,2));z=sample(t,3)
    pos=Vector((r*math.cos(a),r*math.sin(a),z));target=Vector((0,0,sample(t,4)))
    flip=math.tau*smooth((t-11.5)/1.6)
    base=(target-pos).to_track_quat('-Z','Y')
    q=base@Quaternion((0,0,1),math.radians(sample(t,6)))@Quaternion((1,0,0),flip)
    if last.dot(q)<0:q.negate()
    maxstep=max(maxstep,2*math.acos(min(1,abs(last.dot(q)))));last=q.copy()
    cam.location=pos;cam.rotation_quaternion=q
    cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
    cam.data.lens=sample(t,5);cam.data.keyframe_insert(data_path='lens',frame=f)
    positions.append(tuple(pos))
    envelope=40 if z<12 else (19.5 if 210<z<260 else (11 if z<210 else 9))
    minclear=min(minclear,r-envelope)
assert minclear>2,('Tower envelope clearance',minclear)
# Expanded context bounding boxes; preserve all geometry and prior camera keys.
bounds=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if not any(o.name.startswith(p) for p in ['Infill_building','City_context','Detailed_tree','Red_roof_neighbor','Red_roof_wing','Low_service_block','Streetlight','Forecourt_bollard']):continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    bounds.append((o.name,tuple(min(v[k] for v in pts)-1 for k in range(3)),tuple(max(v[k] for v in pts)+1 for k in range(3))))
hits=[]
for f,p in enumerate(positions,721):
    for name,lo,hi in bounds:
        if all(lo[k]<p[k]<hi[k] for k in range(3)):hits.append((f,name))
assert not hits,hits[:5]
ctrl=bpy.data.objects.new('DIVE_EXTENSION_PARAMETERS',None);c.objects.link(ctrl)
ctrl['pose_table_json']=json.dumps(poses);ctrl['start_frame']=720;ctrl['end_frame']=1104;ctrl['flip_start_seconds']=11.5;ctrl['flip_duration_seconds']=1.6
ctrl['edit_help']='Source pose table documents inputs; edit script to regenerate or edit camera keys directly. All path distances are creative choices, not architectural measurements.'
d=bpy.data.curves.new('Dive_extension_guide','CURVE');d.dimensions='3D';sp=d.splines.new('POLY');sp.points.add(len(positions)-1)
for p,co in zip(sp.points,positions):p.co=(*co,1)
o=bpy.data.objects.new('Dive_extension_path_GUIDE',d);c.objects.link(o);o.hide_render=True;o.hide_set(True)
for f,name in [(720,'06 DIVE TOWARD CROWN'),(797,'07 PETAL CLOSE PASS'),(874,'08 VERTICAL STEM DROP'),(996,'09 PITCH FLIP'),(1035,'10 GROUND LOOK-UP')]:s.timeline_markers.new(name,frame=f)
s.frame_end=1104;s.frame_set(720)
assert (cam.location-startloc).length<.0001
assert abs(cam.rotation_quaternion.dot(startq))>.99999
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24
s.render.filepath=str(O/'nelum_extended_v021_frames/')
report={'source':source.name,'scene':s.name,'extension_frames':384,'extension_seconds':16,'total_frames':1104,'total_seconds':46,'min_conservative_tower_clearance_m':minclear,'minimum_altitude_m':min(p[2] for p in positions),'max_orientation_step_degrees':math.degrees(maxstep),'context_collision_count':len(hits),'context_bounds_checked':len(bounds),'original_join_matched':True,'poses':poses}
(O/'nelum_extended_v021_report.json').write_text(json.dumps(report,indent=2))
t=bpy.data.texts.new('DIVE_EXTENSION_README');t.write(json.dumps(report,indent=2)+'\nCamera-position clearance only; not real-flight planning. Previous scene and animation preserved. Full 360 degree pitch flip during pull-out, wide ground finish.')
t=bpy.data.texts.new('extend_fpv_v021.py');t.write(Path(__file__).read_text())
bpy.context.window.scene=s
print('SAVE_CONTEXT',bpy.context.scene.name,'SCENES',[(x.name,x.users) for x in bpy.data.scenes],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_extended_v021.blend'))
print('EXTENSION_READY',json.dumps(report),flush=True)





