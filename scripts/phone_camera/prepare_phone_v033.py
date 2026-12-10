import bpy
from pathlib import Path
from mathutils import Vector
O=Path(__file__).resolve().parents[2];s=bpy.context.scene;assert s.name=='Nelum_Morning_Magic_v032'
s.name='Nelum_Phone_Control_v033';s.use_fake_user=True
c=bpy.data.collections.new('Phone_Control_Rig');s.collection.children.link(c)
d=bpy.data.cameras.new('Phone_28mm_camera');d.lens=28;d.clip_start=.1;d.clip_end=10000
cam=bpy.data.objects.new('PHONE_CAMERA',d);c.objects.link(cam);cam.location=(40,-95,1.7);cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector((0,0,3))-cam.location).to_track_quat('-Z','Y');s.camera=cam
cam['notes']='Independent phone camera. Original FPV camera and its animation remain preserved. No collision detection. Walking stays at 1.7m global elevation.'
text=bpy.data.texts.new('phone_camera_control.py');text.write((O/'phone_camera'/'phone_camera_control.py').read_text())
note=bpy.data.texts.new('PHONE_CAMERA_START_HERE');note.write('Close timeline playback before controlling. Start using Open_Phone_Camera.cmd beside this project. Or run phone_camera_control.py from the Text Editor, then N sidebar > Phone Camera > Start. See phone_camera/SETUP.md. Original FPV camera preserved; PHONE_CAMERA is active. Sensors aim only; joystick moves. Watch the computer viewport. Press Z R for rendered lighting, Z S for faster Solid. Use Key pose to key at current timeline frame. No automatic 6DoF position tracking or collisions.')
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   p=a.spaces.active;p.camera=cam;p.use_local_camera=False;p.shading.type='SOLID';p.shading.color_type='MATERIAL';p.region_3d.view_perspective='CAMERA';p.clip_end=10000;p.show_region_ui=True
  elif a.type=='TEXT_EDITOR':a.spaces.active.text=text
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_phone_control_v033.blend'))
assert not cam.animation_data
print('PHONE_PROJECT_READY',len(s.objects))




