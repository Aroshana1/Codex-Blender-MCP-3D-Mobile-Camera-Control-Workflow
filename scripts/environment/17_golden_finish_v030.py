import bpy,math,json
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene;assert s.name=='Nelum_Golden_FPV_v029'
s.name='Nelum_Golden_FPV_v030';s.use_fake_user=True
# Keep a warmer horizon but retain a cooler upper sky.
sky=s.world.node_tree.nodes.get('Horizon_to_zenith_blue');sky.inputs[1].default_value=(.62,.49,.33,1);sky.inputs[2].default_value=(.035,.14,.36,1)
for o in s.objects:
 if o.name.startswith('Far_terrain_ring') and o.type=='MESH':
  for m in o.data.materials:
   if m and m.use_nodes:
    for n in m.node_tree.nodes:
     if n.bl_idname=='ShaderNodeEmission':n.inputs['Color'].default_value=(.651,.5145,.3465,1)
# Widen the palm leaflets, retaining the reusable editable mesh and placements.
d=bpy.data.meshes.get('Reusable_coconut_palm_v029')
if d:
 for p in d.polygons:
  if len(p.vertices)==4 and p.material_index>0:
   a,b,c,e=[d.vertices[i] for i in p.vertices];mid=(a.co+b.co)*.5;tip=(c.co+e.co)*.5
   a.co=mid+(a.co-mid)*1.8;b.co=mid+(b.co-mid)*1.8;c.co=tip+(c.co-tip)*2;e.co=tip+(e.co-tip)*2
s.frame_set(1);s.eevee.taa_render_samples=64;s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_golden_v030.blend'))
for frame in [1,409]:
 s.frame_set(frame);s.render.filepath=str(O/f'golden_v030_still_{frame:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
s.render.resolution_percentage=50;s.eevee.taa_render_samples=24
out=O/'golden_v030_motion_frames';out.mkdir(exist_ok=True)
frames=list(range(1,49))+list(range(385,433))+list(range(1057,1105))
for i,frame in enumerate(frames,1):
 s.frame_set(frame);s.render.filepath=str(out/f'{i:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
 if i%24==0:print('MOTION_PREVIEW_PROGRESS',i,144,flush=True)
print('GOLDEN_V030_COMPLETE',flush=True)




