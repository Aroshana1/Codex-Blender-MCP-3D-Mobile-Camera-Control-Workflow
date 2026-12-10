import bpy,math
from pathlib import Path
OUT=Path(__file__).parent;s=bpy.context.scene;s.name='Nelum_Realism_v016'
for o in s.objects:
    if o.name.startswith('Environment_ground_APPROX'):o.scale.x=30;o.scale.y=30
c=bpy.data.collections.new('Upper_Service_Shell_v016');s.collection.children.link(c)
m=bpy.data.materials['Upper crown satin service panels']
vs=[];fs=[];N=128
for z,r in [(245.5,12.6),(251,10.7),(257.25,8.3895)]:
    for i in range(N):
        a=i*math.tau/N;vs.append((r*math.cos(a),r*math.sin(a),z))
for j in range(2):
    for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
d=bpy.data.meshes.new('Upper tapered equipment cladding');d.from_pydata(vs,[],fs);d.materials.append(m)
o=bpy.data.objects.new('Upper_service_shell_ESTIMATED',d);c.objects.link(o)
o['profile_estimate']='245.5m/r12.6; 251m/r10.7;257.25m/r8.3895. Photo-inspired, unverified.'
for poly in d.polygons:poly.use_smooth=True
s.frame_set(409)
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for device in p.devices:device.use=device.type=='OPTIX'
s.cycles.device='GPU'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'nelum_realism_v016.blend'))
s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=64
if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=False
for f in [409,481,720]:
    s.frame_set(f);s.render.filepath=str(OUT/f'nelum_realism_v016_frame_{f:04d}.png');bpy.ops.render.render(write_still=True)




