import bpy,math,json
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).parent;s=bpy.context.scene
bpy.ops.scene.new(type='FULL_COPY');s=bpy.context.scene;s.name='Nelum_Realism_v015'
c=bpy.data.collections.new('Crown_Service_Cladding_v015');s.collection.children.link(c)
m=bpy.data.materials.new('Upper crown satin service panels');m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.23,.25,.25,1);p.inputs['Metallic'].default_value=.6;p.inputs['Roughness'].default_value=.38
# Existing reference-derived backing: assign its upper panels a metal finish.
for o in s.objects:
    if o.name.startswith('Recessed_crown_backing'):
        o.data=o.data.copy();o.data.materials.append(m);index=len(o.data.materials)-1
        for poly in o.data.polygons:
            if sum(o.data.vertices[i].co.z for i in poly.vertices)/len(poly.vertices)>.80:poly.material_index=index
    if o.name.startswith('Urban_building_plot'):
        o.scale.x+=10;o.scale.y+=10
# Close upper backing gap with an annular equipment roof; estimate explicitly stored.
cfg={'roof_z_m':258.9,'outer_radius_m':7.75,'inner_radius_m':4.1}
vs=[];fs=[];N=96
for r in [cfg['inner_radius_m'],cfg['outer_radius_m']]:
    for i in range(N):
        a=i*math.tau/N;vs.append((r*math.cos(a),r*math.sin(a),cfg['roof_z_m']))
for i in range(N):fs.append((i,(i+1)%N,N+(i+1)%N,N+i))
d=bpy.data.meshes.new('Service_roof_annulus');d.from_pydata(vs,[],fs);d.materials.append(m)
o=bpy.data.objects.new('Service_roof_PROVISIONAL',d);c.objects.link(o)
for k,v in cfg.items():o[k]=v
o['status']='Estimated closure based on upper crown photos. Editable mesh; values document build inputs.'
# Bank reduction preserves positions and aims; derive orientation from source poses.
control=next(o for o in s.objects if o.name.startswith('FPV_FLIGHT_PARAMETERS'))
poses=json.loads(control['pose_table_json'])
def sample(t,k):
    for j in range(len(poses)-1):
        a,b=poses[j:j+2]
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]);prev=poses[max(0,j-1)];nxt=poses[min(len(poses)-1,j+2)]
            m0=(b[k]-prev[k])/(b[0]-prev[0]) if j else 0
            m1=(nxt[k]-a[k])/(nxt[0]-a[0]) if j<len(poses)-2 else 0
            return (2*u**3-3*u*u+1)*a[k]+(u**3-2*u*u+u)*(b[0]-a[0])*m0+(-2*u**3+3*u*u)*b[k]+(u**3-u*u)*(b[0]-a[0])*m1
    return poses[-1][k]
from mathutils import Quaternion
cam=s.camera;cam.animation_data.action=cam.animation_data.action.copy();last=None
for f in range(1,721):
    s.frame_set(f);t=(f-1)*30/719
    q=(Vector((0,0,sample(t,4)))-cam.location).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(sample(t,5)*.65))
    if last and last.dot(q)<0:q.negate()
    cam.rotation_quaternion=q;cam.keyframe_insert(data_path='rotation_quaternion',frame=f);last=q.copy()
control['bank_multiplier']=.65
s.frame_set(409)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=96
if hasattr(s.render,'motion_blur_shutter'):s.render.motion_blur_shutter=.18
t=bpy.data.texts.new('REALISM_v015_NOTES');t.write('Refined exposure, procedural context, reference-based upper backing material, estimated roof closure, reduced bank to 65% of source. Original geometry and scenes preserved. Context remains an approximation; final crown measurements unverified.')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'nelum_realism_v015.blend'))
s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=64
if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=False
for f in [409,481,720]:
    s.frame_set(f);s.render.filepath=str(OUT/f'nelum_realism_v015_frame_{f:04d}.png');bpy.ops.render.render(write_still=True)




