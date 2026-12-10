"""Preserved full-copy material/daylight and provisional entrance study."""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).resolve().parent
idx=8
while (OUT/f'nelum_daylight_v{idx:03d}.blend').exists():idx+=1
tag=f'v{idx:03d}'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_session_before_{tag}.blend'),copy=True)
source=bpy.context.scene
assert source.name.startswith('Nelum_Exterior'), 'Select the latest exterior scene.'
bpy.ops.scene.new(type='FULL_COPY');scene=bpy.context.scene;scene.name='Nelum_Daylight_'+tag
col=bpy.data.collections.new('Entrance_Study_'+tag);scene.collection.children.link(col)
lighting=bpy.data.collections.new('Presentation_Lighting_'+tag);scene.collection.children.link(lighting)
def mat(name,color,metal=.0,rough=.4):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    return m
materials={}
for o in scene.objects:
    if o.type not in {'MESH','CURVE'} or not len(o.data.materials):continue
    # Ensure even shared datatypes receive independent slots in this new scene.
    o.data=o.data.copy()
    for i,old in enumerate(o.data.materials):
        if not old:continue
        key=old.name
        if key not in materials:
            color=tuple(old.diffuse_color[:3]);low=key.lower()
            metallic=.0;rough=.43
            if any(s in low for s in ['rose','ruby','glazing','glass']):metallic=.48;rough=.22
            if any(s in low for s in ['metal','mullion','transom','railing','rib']):metallic=.65;rough=.3
            if any(s in low for s in ['stem','green','calyx']):metallic=.1;rough=.35
            if any(s in low for s in ['ceramic','white petal']):metallic=.0;rough=.28
            materials[key]=mat('Daylight '+key,color,metallic,rough)
        o.data.materials[i]=materials[key]
stone=mat('Entrance pale paving',(.42,.43,.40),0,.75)
frame=mat('Entrance metal frames',(.25,.29,.30),.75,.25)
door=mat('Entrance reflective blue glass',(.025,.085,.12),.5,.18)
ground=mat('Presentation ground - not surveyed site',(.20,.23,.22),0,.9)
def box(name,loc,size,material,collection=col):
    x,y,z=[v/2 for v in size]
    vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    data=bpy.data.meshes.new(name+'_mesh');data.from_pydata(vs,[],fs);data.update()
    o=bpy.data.objects.new(name,data);collection.objects.link(o);o.location=loc;data.materials.append(material);return o
cfg={'entrance_width_m':7.5,'entrance_height_m':3.2,'landing_depth_m':4.0,'step_count':6,'step_rise_m':.30,'step_tread_m':.55,'front_azimuth_deg':-90}
ctrl=bpy.data.objects.new('ENTRANCE_PROVISIONAL_PARAMETERS',None);col.objects.link(ctrl)
for k,v in cfg.items():ctrl[k]=v
ctrl['status']='Unverified frontage study. Coordinates/sizes editable; CFG regenerates a new version.'
base=next(o for o in scene.objects if o.name.startswith('NELUM_PARAMETERS_PHOTO_ESTIMATES'))
H=base['height_m'];R=H*base['podium_radius_ratio']*1.012
w=cfg['entrance_width_m'];h=cfg['entrance_height_m'];rise=cfg['step_count']*cfg['step_rise_m']
# Surface-applied entrance study preserves the existing facade; no Boolean cuts.
box('Entrance_glazing_study',(0,-R-.17,rise+h/2),(w,.18,h),door)
for x in [-w/2,-w/4,0,w/4,w/2]:box('Entrance_vertical_frame',(x,-R-.30,rise+h/2),(.09,.12,h),frame)
for z in [rise,rise+h]:box('Entrance_header_sill',(0,-R-.30,z),(w,.12,.10),frame)
for x in [-.45,.45]:box('Door_pull_handle',(x,-R-.44,rise+1.25),(.035,.07,.65),frame)
box('Entrance_landing',(0,-R-2,rise/2),(w+1,4,rise),stone)
for i in range(cfg['step_count']):
    height=rise-i*cfg['step_rise_m']
    box('Entrance_step_%02d'%i,(0,-R-4-(i+.5)*cfg['step_tread_m'],height/2),(w+1,cfg['step_tread_m'],height),stone)
box('Neutral_presentation_ground',(0,0,-.18),(600,600,.3),ground,lighting)
world=bpy.data.worlds.new('Daylight_world_'+tag);world.use_nodes=True;scene.world=world
nt=world.node_tree;bg=nt.nodes.get('Background');bg.inputs['Color'].default_value=(.55,.68,.82,1);bg.inputs['Strength'].default_value=.5
def light(name,kind,loc,energy,color):
    d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color;o=bpy.data.objects.new(name,d);lighting.objects.link(o);o.location=loc;return o
sun=light('Daylight_sun','SUN',(100,-150,350),3,(1,.91,.79));sun.rotation_euler=(math.radians(25),math.radians(-25),math.radians(-35));sun.data.angle=math.radians(12)
area=light('Broad_sky_fill','AREA',(-100,-100,260),180000,(.64,.78,1));area.data.shape='DISK';area.data.size=180;area.rotation_euler=(Vector((0,0,170))-area.location).to_track_quat('-Z','Y').to_euler()
def camera(name,loc,target,scale):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);lighting.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;d.clip_end=4000;return o
overview=camera('Daylight_overview',(430,-760,245),(0,0,175),400)
entrance=camera('Entrance_review',(58,-115,27),(0,-8,6),102)
scene.camera=overview;scene.render.resolution_x=600;scene.render.resolution_y=840;scene.render.resolution_percentage=100
scene.render.engine='BLENDER_WORKBENCH';scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/f'nelum_daylight_{tag}_entrance_solid.png')
scene.camera=entrance;scene.render.resolution_x=1000;scene.render.resolution_y=650
bpy.ops.render.render(write_still=True)
scene.camera=overview;scene.render.resolution_x=600;scene.render.resolution_y=840
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.cycles.device='CPU'
# A small preview only. No high quality render in this stage.
scene.render.engine='CYCLES';scene.render.filepath=str(OUT/f'nelum_daylight_{tag}_preview.png')
scene.view_settings.view_transform='AgX'
note='''STAGE 05 - MATERIAL / DAYLIGHT PREVIEW AND PROVISIONAL ENTRANCE
Full-copy scene; original session checkpoint saved first, including unsaved work.
Tinted reflective opaque facade approximation; no claim of physical glass accuracy.
Entrance is a surface-applied study without cuts in prior geometry. Door/stair
configuration, dimensions and orientation are unverified CFG parameters.
Neutral ground is for presentation, not the actual site plan.
All prior scenes retained. Fine site works and final architectural validation remain.
'''
t=bpy.data.texts.new('NELUM_STAGE05_NOTES');t.write(note)
t=bpy.data.texts.new('nelum_materials_stage05.py');t.write((OUT/'nelum_materials_stage05.py').read_text(encoding='utf-8'))
if bpy.context.area and bpy.context.area.type=='CONSOLE':bpy.context.area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_daylight_{tag}.blend'))
(OUT/f'nelum_daylight_{tag}_report.json').write_text(json.dumps({'scene':scene.name,'source_scene':source.name,'entrance_estimates':cfg,'preview_samples':16,'notes':note},indent=2),encoding='utf-8')
print('DAYLIGHT_SCENE_SAVED',tag)




