import bpy,math,json
from pathlib import Path
from mathutils import Vector
O=Path(__file__).parent;s=bpy.context.scene
assert s.name=='Nelum_Golden_FPV_v030'
s.name='Nelum_Blue_Horizon_v031';s.use_fake_user=True
ctrl=bpy.data.objects['ATMOSPHERE_ART_DIRECTION']
cfg={'clear_radius_m':300.0,'mist_full_radius_m':950.0,'mist_bottom_m':35.0,'mist_top_m':330.0,'ground_mist_density':.0045,'distance_haze_density':.000025,'sky_strength':1.6,'sun_strength':4.8}
for k,v in cfg.items():ctrl[k]=v
ctrl['notes']='Clear near tower and garden; mist builds beyond 300m to conceal distant provisional context. Blue daylight sky with gently warm low sun.'
s.world=s.world.copy();n=s.world.node_tree.nodes
sky=n.get('Horizon_to_zenith_blue');sky.inputs[1].default_value=(.48,.68,.92,1);sky.inputs[2].default_value=(.035,.16,.48,1)
sun=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith('Animation_daylight_sun'))
sun.data=sun.data.copy();sun.data.color=(1,.88,.70);sun.rotation_euler=(math.radians(72),0,math.radians(135))
direction=sun.rotation_euler.to_quaternion()@Vector((0,0,1))
for node in n:
 if node.bl_idname=='ShaderNodeVectorMath' and node.operation=='DOT_PRODUCT':node.inputs[1].default_value=tuple(-direction)
 if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='ADD':node.inputs[2].default_value=(22,19,14,1)
for o in s.objects:
 if o.name.startswith('Far_terrain_ring') and o.type=='MESH':
  for m in o.data.materials:
   if m and m.use_nodes:
    for node in m.node_tree.nodes:
     if node.bl_idname=='ShaderNodeEmission':node.inputs['Color'].default_value=(.768,1.088,1.472,1)
 if o.name.startswith('Layered_mist_VOLUME'):
  o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.display_type='TEXTURED'
  for m in o.data.materials:
   for node in m.node_tree.nodes:
    if node.bl_idname=='ShaderNodeVolumeScatter':node.inputs['Color'].default_value=(.80,.88,.98,1);node.inputs['Anisotropy'].default_value=.2
# Previous versions hid the volume only in the viewport. Match viewport and render.
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.shading.type='RENDERED';space.shading.use_scene_world=True;space.shading.use_scene_lights=True
   space.shading.use_scene_world_render=True;space.shading.use_scene_lights_render=True
   space.clip_end=10000;space.region_3d.view_perspective='CAMERA';space.camera=s.camera
s.eevee.taa_samples=16;s.eevee.taa_render_samples=64;s.view_settings.exposure=-.7
s.frame_set(1);s.render.resolution_percentage=100
t=bpy.data.texts.new('BLUE_HORIZON_v031_NOTES');t.write(json.dumps(cfg,indent=2)+'\nViewport volume enabled; saved Rendered shading uses scene world/lights. Solid mode cannot display atmospheric mist. Camera, geometry, motion blur unchanged.')
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_blue_horizon_v031.blend'))
(O/'blue_horizon_v031_settings.json').write_text(json.dumps(cfg,indent=2))
s.render.resolution_percentage=50;s.eevee.taa_render_samples=24
for frame in [1,145,409,1104]:
 s.frame_set(frame);s.render.filepath=str(O/f'blue_horizon_v031_preview_{frame:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
print('BLUE_HORIZON_V031_COMPLETE',flush=True)




