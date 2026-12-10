import bpy
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene;s.name='Nelum_Realism_v017'
s.world=s.world.copy();n=s.world.node_tree.nodes;l=s.world.node_tree.links
out=n.get('World Output');original=n.get('Background');cam=n.new('ShaderNodeBackground');cam.name='Clear horizon camera background';cam.inputs['Color'].default_value=(.5,.65,.85,1);cam.inputs['Strength'].default_value=1.2
ray=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);l.new(original.outputs[0],mix.inputs[1]);l.new(cam.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.frame_set(409)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_realism_v017.blend'))
s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=64;s.render.use_motion_blur=False
s.render.filepath=str(O/'nelum_realism_v017_crown.png');bpy.ops.render.render(write_still=True)




