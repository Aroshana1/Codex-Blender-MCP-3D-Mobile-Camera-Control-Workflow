import bpy,time,json
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.use_raytracing=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
folder=O/'nelum_animation_v019_frames';folder.mkdir(exist_ok=True)
start=time.time()
for f in range(1,721):
 path=folder/f'{f:04d}.png'
 if path.exists():continue
 s.frame_set(f);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 (O/'nelum_animation_v019_progress.json').write_text(json.dumps({'frame':f,'total_frames':720,'elapsed_seconds':round(time.time()-start,1)}))
 if f%24==0:print('PROGRESS',f,'of 720',round(time.time()-start,1),'seconds',flush=True)
print('ANIMATION_FRAMES_COMPLETE',flush=True)

