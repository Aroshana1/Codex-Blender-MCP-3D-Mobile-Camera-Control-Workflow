import bpy,json
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene;assert s.name=='Nelum_Atmosphere_v024';s.name='Nelum_Atmosphere_v025';s.use_fake_user=True
ctrl=next(o for o in s.objects if o.name.startswith('ATMOSPHERE_ART_DIRECTION'));ctrl['sun_strength']=5.8;ctrl['sky_strength']=2.2;s.view_settings.exposure=-1.0
s.frame_set(409);s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.eevee.taa_render_samples=32
s.render.filepath=str(O/'nelum_atmosphere_v025_frames/');bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_atmosphere_v025.blend'))
s.render.resolution_x=960;s.render.resolution_y=540;s.render.use_motion_blur=False
for f in [1,409,1104]:
 s.frame_set(f);s.render.filepath=str(O/f'atmosphere_v025_test_{f:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
