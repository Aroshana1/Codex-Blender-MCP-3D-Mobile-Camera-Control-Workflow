import bpy,time,json,sys
from pathlib import Path
O=Path(__file__).parent;s=bpy.data.scenes['Nelum_Morning_Magic_v032'];bpy.context.window.scene=s
assert s.frame_end==1104 and s.camera.name.startswith('FPV_EXTENDED_CAMERA')
s.frame_set(828);assert s.camera.location.z<250
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=64;s.eevee.use_raytracing=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
out=O/'nelum_morning_magic_v032_frames';out.mkdir(exist_ok=True)
frames=[828,1008,1104] if '--check' in sys.argv else range(1,1105)
start=time.time()
for f in frames:
 p=out/f'{f:04d}.png'
 if p.exists():continue
 s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True,scene=s.name)
 (O/'nelum_morning_magic_v032_progress.json').write_text(json.dumps({'frame':f,'elapsed_seconds':round(time.time()-start,1)}))
 if f%24==0:print('PROGRESS',f,flush=True)
print('MORNING_RENDER_COMPLETE',flush=True)






