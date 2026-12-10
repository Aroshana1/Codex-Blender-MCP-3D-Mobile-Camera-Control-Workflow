import bpy,math,json
from pathlib import Path
from mathutils import Vector
O=Path(__file__).parent;s=bpy.context.scene;assert s.name=='Nelum_Blue_Horizon_v031'
s.name='Nelum_Morning_Magic_v032';s.use_fake_user=True
ctrl=bpy.data.objects['ATMOSPHERE_ART_DIRECTION'];ctrl['sky_strength']=1.35;ctrl['sun_strength']=6.0
ctrl['notes']='Soft morning art direction: blue upper sky, pale peach horizon, warm sunlight and distant mist. Clear near tower; same camera and geometry.'
s.world=s.world.copy();n=s.world.node_tree.nodes;l=s.world.node_tree.links
sky=n.get('Horizon_to_zenith_blue');sky.inputs[1].default_value=(.67,.56,.48,1);sky.inputs[2].default_value=(.075,.22,.47,1)
height=sky.inputs[0].links[0].from_node
if height.bl_idname=='ShaderNodeMapRange':height.inputs['From Max'].default_value=.55
cloud=n.get('Broken_clouds');shade=cloud.inputs[2].links[0].from_node
if shade.bl_idname=='ShaderNodeMixRGB':
 shade.inputs[1].default_value=(.57,.61,.69,1);shade.inputs[2].default_value=(1.0,.89,.75,1)
sun=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith('Animation_daylight_sun'))
sun.data=sun.data.copy();sun.data.color=(1,.78,.53);sun.data.angle=math.radians(.65);sun.rotation_euler=(math.radians(78),0,math.radians(135))
direction=sun.rotation_euler.to_quaternion()@Vector((0,0,1))
for node in n:
 if node.bl_idname=='ShaderNodeVectorMath' and node.operation=='DOT_PRODUCT':node.inputs[1].default_value=tuple(-direction)
 if node.bl_idname=='ShaderNodeMixRGB' and node.blend_type=='ADD':node.inputs[2].default_value=(42,29,17,1)
changed=[]
for m in bpy.data.materials:
 if not m.use_nodes:continue
 p=m.node_tree.nodes.get('Principled BSDF')
 if not p:continue
 if any(t in m.name.lower() for t in ['inner rose','upper rose','middle ruby','lower ruby','lotus magenta']):
  p.inputs['Metallic'].default_value=.58;p.inputs['Coat Weight'].default_value=.95;p.inputs['Coat Roughness'].default_value=.045
  p.inputs['Roughness'].default_value=.14
  for link in p.inputs['Roughness'].links:
   node=link.from_node
   if node.bl_idname=='ShaderNodeMapRange':node.inputs['To Min'].default_value=.09;node.inputs['To Max'].default_value=.17
  changed.append(m.name)
 if 'lake water' in m.name.lower():
  p.inputs['Coat Weight'].default_value=.85;p.inputs['Coat Roughness'].default_value=.08
for o in s.objects:
 if o.name.startswith('Far_terrain_ring') and o.type=='MESH':
  for m in o.data.materials:
   if m and m.use_nodes:
    for node in m.node_tree.nodes:
     if node.bl_idname=='ShaderNodeEmission':node.inputs['Color'].default_value=(.9045,.756,.648,1)
 if o.name.startswith('Layered_mist_VOLUME'):
  o.hide_set(False)
  for m in o.data.materials:
   for node in m.node_tree.nodes:
    if node.bl_idname=='ShaderNodeVolumeScatter':node.inputs['Color'].default_value=(.91,.92,.95,1)
s.view_settings.exposure=-.65;s.eevee.taa_render_samples=64;s.render.resolution_percentage=100;s.frame_set(1)
report={'sun_elevation_degrees':12,'sky':'pale peach horizon transitioning into morning blue, softly warm clouds','petal_materials_refined':changed,'mist_clear_radius_m':ctrl['clear_radius_m'],'mist_full_radius_m':ctrl['mist_full_radius_m'],'geometry_and_camera_unchanged':True}
assert changed,'Petal materials not found'
t=bpy.data.texts.new('MORNING_MAGIC_v032_NOTES');t.write(json.dumps(report,indent=2)+'\nUse Z > R in the viewport for scene light, sky and distant mist. Earlier files preserved.')
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_morning_magic_v032.blend'));(O/'morning_magic_v032_report.json').write_text(json.dumps(report,indent=2))
s.render.resolution_percentage=50;s.eevee.taa_render_samples=32
for frame in [1,145,409,1104]:
 s.frame_set(frame);s.render.filepath=str(O/f'morning_magic_v032_preview_{frame:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
print('MORNING_MAGIC_V032_COMPLETE',flush=True)




