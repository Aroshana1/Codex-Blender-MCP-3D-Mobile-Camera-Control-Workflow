import bpy
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene;s.name='Nelum_Atmosphere_v026'
m=bpy.data.materials.new('Distant_horizon_atmospheric_blend');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();out=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=(1.056,1.496,2.024,1);l.new(e.outputs[0],out.inputs['Surface'])
for o in s.objects:
 if o.name.startswith('Far_terrain_ring'):
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(m)
s.frame_set(409);bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_atmosphere_v026.blend'))
s.render.resolution_x=960;s.render.resolution_y=540;s.render.use_motion_blur=False;s.render.filepath=str(O/'atmosphere_v026_horizon_test.png');bpy.ops.render.render(write_still=True,scene=s.name)
