bl_info={'name':'Phone Camera Controller','author':'Blender Reference Workflow','version':(1,1,0),'blender':(4,2,0),'category':'3D View'}
import bpy,socket,json,time,math,subprocess,secrets
from pathlib import Path
from mathutils import Vector,Quaternion
ROOT=Path(bpy.path.abspath('//'))/'phone_camera'
# Adjust these generic defaults for your project's scale and typical camera height.
WALK_HEIGHT=1.7
MAX_FLIGHT_HEIGHT=650.0
sock=None;process=None;token='';last=0.;received=0.;base=None;command={};record_status='Stopped';log=None
def camera():
 c=bpy.context.scene.objects.get('PHONE_CAMERA')
 if not c:
  scene=bpy.context.scene
  data=bpy.data.cameras.new('PHONE_CAMERA_Lens');data.lens=28;data.clip_start=.1;data.clip_end=10000
  c=bpy.data.objects.new('PHONE_CAMERA',data);scene.collection.objects.link(c)
  c.location=(0,-12,2);c.rotation_mode='QUATERNION';c.rotation_quaternion=Vector((0,0,2))-c.location
  c.rotation_quaternion=c.rotation_quaternion.to_track_quat('-Z','Y');scene.camera=c
 return c
def clean(d):
 def number(x,limit):
  if isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x):raise ValueError()
  return max(-limit,min(limit,x))
 move=d.get('move',[0,0]);q=d.get('q')
 if not isinstance(move,list) or len(move)!=2:raise ValueError()
 if q is not None:
  if not isinstance(q,list) or len(q)!=4:raise ValueError()
  q=[number(x,1) for x in q]
  if sum(x*x for x in q)<.5:raise ValueError()
 return {'move':[number(x,1) for x in move],'lift':number(d.get('lift',0),1),'q':q,'speed':max(1,number(d.get('speed',4),30)),'mode':'fly' if d.get('mode')=='fly' else 'walk','action':d.get('action','')}
def tick():
 global last,received,command,base,record_status
 if sock is None:return None
 now=time.monotonic();dt=min(.06,max(0,now-last));last=now
 try:
  c=camera()
  for _ in range(32):
   try:raw,addr=sock.recvfrom(4096)
   except BlockingIOError:break
   try:
    data=json.loads(raw)
    if data.get('token')!=token:continue
    command=clean(data);received=now;a=command['action']
    if a=='recenter':base=c.rotation_quaternion.copy()
    if a=='stop':command['move']=[0,0];command['lift']=0;command['q']=None
    if a=='key':
     c.keyframe_insert(data_path='location');c.keyframe_insert(data_path='rotation_quaternion');record_status='Pose keyed at frame '+str(bpy.context.scene.frame_current)
    sock.sendto(json.dumps({'mode':command['mode'],'height':c.location.z,'status':record_status}).encode(),addr)
   except (ValueError,TypeError,KeyError):continue
  if now-received<.35 and command:
   q=command['q']
   if q is not None:
    target=base@Quaternion((q[3],q[0],q[1],q[2])).normalized();c.rotation_quaternion=c.rotation_quaternion.slerp(target,1-math.exp(-dt*18))
   rot=c.rotation_quaternion;f=rot@Vector((0,0,-1));r=rot@Vector((1,0,0))
   if command['mode']=='walk':
    f.z=0;r.z=0
    if f.length>1e-6:f.normalize()
    if r.length>1e-6:r.normalize()
   v=r*command['move'][0]+f*command['move'][1]
   if v.length>1:v.normalize()
   if command['mode']=='fly':v.z+=command['lift']
   c.location+=v*command['speed']*dt
   c.location.z=WALK_HEIGHT if command['mode']=='walk' else max(.5,min(MAX_FLIGHT_HEIGHT,c.location.z))
  for screen in bpy.data.screens:
   for a in screen.areas:
    if a.type=='VIEW_3D':a.tag_redraw()
 except Exception as e:record_status=str(e)
 return 1/30
def stop():
 global sock,process,log,record_status
 if bpy.app.timers.is_registered(tick):bpy.app.timers.unregister(tick)
 if sock:sock.close();sock=None
 if process:
  process.terminate()
  try:process.wait(timeout=3)
  except subprocess.TimeoutExpired:process.kill()
  process=None
 if log:log.close();log=None
 record_status='Stopped'
class PHONE_OT_start(bpy.types.Operator):
 bl_idname='phone.start';bl_label='Start Phone Camera'
 def execute(self,context):
  global sock,process,token,last,base,log,record_status
  try:
   stop();c=camera();context.scene.camera=c;base=c.rotation_quaternion.copy();token=str(secrets.randbelow(900000)+100000)
   sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
   if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
   sock.bind(('127.0.0.1',8766));sock.setblocking(False)
   py=next(Path(bpy.app.binary_path).parent.glob('*/python/bin/python.exe'))
   log=open(ROOT/'controller_server.log','w');process=subprocess.Popen([str(py),str(ROOT/'server.py'),token],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   time.sleep(.35)
   if process.poll() is not None:raise RuntimeError('Another controller owns port 8765. Stop its Phone Camera session first.')
   last=time.monotonic();bpy.app.timers.register(tick);record_status='Running'
   for screen in bpy.data.screens:
    for a in screen.areas:
     if a.type=='VIEW_3D':a.spaces.active.camera=c;a.spaces.active.region_3d.view_perspective='CAMERA'
   self.report({'INFO'},'Phone PIN: '+token+' — localhost:8765');return {'FINISHED'}
  except Exception as e:stop();self.report({'ERROR'},str(e));return {'CANCELLED'}
class PHONE_OT_stop(bpy.types.Operator):
 bl_idname='phone.stop';bl_label='Stop Phone Camera'
 def execute(self,context):stop();return {'FINISHED'}
class PHONE_PT_panel(bpy.types.Panel):
 bl_label='Phone Camera';bl_idname='PHONE_PT_panel';bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Phone Camera'
 def draw(self,context):
  l=self.layout;l.operator('phone.start');l.operator('phone.stop');l.label(text='PIN: '+(token if sock else 'Start to generate'));l.label(text='Phone: http://localhost:8765');l.label(text=record_status);l.label(text='Wi-Fi or USB forwarding');l.label(text='Solid view = faster controls')
classes=(PHONE_OT_start,PHONE_OT_stop,PHONE_PT_panel)
def register():
 old=bpy.app.driver_namespace.get('phone_camera_stop')
 if old:old()
 for cls in classes:
  existing=getattr(bpy.types,cls.__name__,None)
  if existing:bpy.utils.unregister_class(existing)
  bpy.utils.register_class(cls)
 bpy.app.driver_namespace['phone_camera_stop']=stop
def unregister():
 stop()
 for cls in reversed(classes):bpy.utils.unregister_class(cls)
if __name__=='__main__':register()

