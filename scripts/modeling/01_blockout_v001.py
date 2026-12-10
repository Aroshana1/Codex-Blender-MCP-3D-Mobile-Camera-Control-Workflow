"""Stage 1 only: non-destructive Lotus Tower massing, run inside Blender.
Re-running creates another scene and numbered checkpoint; never deletes objects.
All component ratios are provisional photo estimates, NOT surveyed dimensions.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
version = 1
while (OUT / f'nelum_blockout_v{version:03d}.blend').exists():
    version += 1
tag = f'v{version:03d}'
before = {o.name: (o.type, tuple(o.location), tuple(o.rotation_euler), tuple(o.scale), o.data.name if o.data else None) for o in bpy.data.objects}
checkpoint = OUT / f'nelum_before_{tag}.blend'
if not checkpoint.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(checkpoint), copy=True)

scene = bpy.data.scenes.new(f'Nelum_Blockout_{tag}')
bpy.context.window.scene = scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
root_collection = bpy.data.collections.new(f'NELUM_{tag}')
scene.collection.children.link(root_collection)
collections = {}
for name in ['Shaft', 'Observation_Decks', 'Crown', 'Structural_Lattice', 'Antenna', 'Podium', 'Controls', 'Cameras']:
    col = bpy.data.collections.new(name)
    root_collection.children.link(col)
    collections[name] = col

ctrl = bpy.data.objects.new('NELUM_PARAMETERS_PHOTO_ESTIMATES', None)
collections['Controls'].objects.link(ctrl)
ctrl.empty_display_size = 3
params = {
    'height_m': (350.0, 'Published project height, TRCSL 2021. Provisional scale datum; published heights differ.'),
    'podium_radius_ratio': (.108, 'PHOTO ESTIMATE: radius / total height, photos 6 and 8.'),
    'podium_height_ratio': (.025, 'PHOTO ESTIMATE: podium top / total height.'),
    'shaft_base_radius_ratio': (.029, 'PHOTO ESTIMATE: shaft radius at podium.'),
    'shaft_top_radius_ratio': (.019, 'PHOTO ESTIMATE: shaft radius below neck.'),
    'shaft_top_z_ratio': (.545, 'PHOTO ESTIMATE: neck elevation / total height.'),
    'neck_top_z_ratio': (.570, 'PHOTO ESTIMATE: neck top elevation.'),
    'calyx_top_z_ratio': (.619, 'PHOTO ESTIMATE: plain green transition, scallops deferred.'),
    'crown_top_z_ratio': (.735, 'PHOTO ESTIMATE: top of plain crown envelope.'),
    'crown_radius_ratio': (.051, 'PHOTO ESTIMATE: maximum crown radius / total height.'),
    'antenna_base_z_ratio': (.766, 'PHOTO ESTIMATE: antenna mast starts above equipment drum.'),
}
for key, (value, description) in params.items():
    ctrl[key] = value
    ctrl.id_properties_ui(key).update(description=description, min=.0001, soft_max=500 if key=='height_m' else 1)
ctrl['stage'] = '01 MASSING ONLY - NO PETAL COUNT OR LATTICE ASSUMED'
ctrl['source'] = 'https://www.trc.gov.lk/content/files/reports/AR_2021_E.pdf'

def drive(obj, path, index, expression, keys):
    d = obj.driver_add(path, index).driver
    for key in keys:
        v = d.variables.new(); v.name = key; v.type = 'SINGLE_PROP'
        v.targets[0].id = ctrl; v.targets[0].data_path = '["' + key + '"]'
    d.expression = expression

assembly = bpy.data.objects.new('Tower_Assembly', None)
collections['Controls'].objects.link(assembly)
for axis in range(3): drive(assembly, 'scale', axis, 'height_m', ['height_m'])

def material(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb,1)
    return m
green = material('Blockout - stem green', (.025,.38,.16))
calyx_green = material('Blockout - calyx green', (.025,.22,.13))
pink = material('Blockout - lotus magenta', (.53,.055,.23))
glass = material('Blockout - podium blue grey', (.055,.16,.20))
white = material('Blockout - light metal', (.70,.73,.72))

def profile(name, collection, rings, mat, radius_expr, base_expr, height_expr, keys, segments=64):
    verts = [(r*math.cos(2*math.pi*j/segments), r*math.sin(2*math.pi*j/segments), z)
             for z,r in rings for j in range(segments)]
    faces = []
    for i in range(len(rings)-1):
        for j in range(segments):
            a=i*segments+j; b=i*segments+(j+1)%segments
            faces.append((a,b,b+segments,a+segments))
    faces += [tuple(reversed(range(segments))), tuple((len(rings)-1)*segments+j for j in range(segments))]
    mesh=bpy.data.meshes.new(name+'_editable_profile'); mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh); collections[collection].objects.link(obj)
    obj.parent=assembly; mesh.materials.append(mat)
    for p in mesh.polygons: p.use_smooth = len(p.vertices)==4
    for axis in (0,1): drive(obj,'scale',axis,radius_expr,keys)
    drive(obj,'scale',2,height_expr,keys); drive(obj,'location',2,base_expr,keys)
    obj['measurement_status']='PHOTO ESTIMATE - adjustable via NELUM_PARAMETERS_PHOTO_ESTIMATES'
    return obj

K=list(params)
profile('Podium_mass', 'Podium', [(0,1),(.12,1.01),(.92,1),(1,1.025)], glass,
        'podium_radius_ratio','0','podium_height_ratio',K)
profile('Podium_roof_slab','Podium',[(0,1),(1,1)],white,
        'podium_radius_ratio*1.025','podium_height_ratio','.0018',K)
# Shaft rings are stored with normalized radius. A shape key provides editable taper.
shaft=profile('Shaft_tapered_mass','Shaft',[(0,1),(.12,.91),(.50,.76),(1,.655)],green,
        'shaft_base_radius_ratio','podium_height_ratio','shaft_top_z_ratio-podium_height_ratio',K)
shaft.shape_key_add(name='Basis')
taper=shaft.shape_key_add(name='Top_radius_adjustment')
for vert in taper.data:
    z=vert.co.z
    vert.co.x *= 1+z/.655; vert.co.y *= 1+z/.655
d=shaft.data.shape_keys.driver_add('key_blocks["Top_radius_adjustment"].value').driver
for key in ['shaft_top_radius_ratio','shaft_base_radius_ratio']:
    v=d.variables.new(); v.name=key; v.type='SINGLE_PROP'; v.targets[0].id=ctrl; v.targets[0].data_path='["'+key+'"]'
d.expression='shaft_top_radius_ratio/shaft_base_radius_ratio-0.655'
taper.slider_min=-1; taper.slider_max=1
profile('Neck_mass','Observation_Decks',[(0,1),(1,1)],calyx_green,
        'shaft_top_radius_ratio','shaft_top_z_ratio','neck_top_z_ratio-shaft_top_z_ratio',K)
for name, base in [('Lower_neck_ring','shaft_top_z_ratio'),('Upper_neck_ring','neck_top_z_ratio-.0025')]:
    profile(name,'Observation_Decks',[(0,1),(1,1)],green,'shaft_top_radius_ratio*1.18',base,'.0025',K)
profile('Calyx_plain_envelope','Crown',[(0,.38),(.23,.44),(.55,.60),(1,.83)],calyx_green,
        'crown_radius_ratio','neck_top_z_ratio','calyx_top_z_ratio-neck_top_z_ratio',K)
profile('Lotus_plain_envelope_NO_PETALS','Crown',[(0,.83),(.16,.94),(.35,1),(.55,.98),(.76,.83),(1,.47)],pink,
        'crown_radius_ratio','calyx_top_z_ratio','crown_top_z_ratio-calyx_top_z_ratio',K)
profile('Upper_equipment_drum','Antenna',[(0,1),(.52,1),(.53,.78),(1,.78)],white,
        'crown_radius_ratio*.47','crown_top_z_ratio','antenna_base_z_ratio-crown_top_z_ratio',K)
profile('Antenna_stepped_mast','Antenna',[(0,1),(.36,1),(.36,.63),(.68,.63),(.68,.35),(.89,.35),(.89,.17),(1,.08)],white,
        '.0042','antenna_base_z_ratio','1-antenna_base_z_ratio',K,32)
for i, t in enumerate([.36,.68,.89]):
    profile(f'Antenna_platform_proxy_{i+1}','Antenna',[(0,1),(1,1)],white,
            str(.007*(1-t*.65)),f'antenna_base_z_ratio+(1-antenna_base_z_ratio)*{t}', '.0012',K,32)

camdata=bpy.data.cameras.new('Blockout_overview_camera'); cam=bpy.data.objects.new('Blockout_overview_camera',camdata)
collections['Cameras'].objects.link(cam); cam.location=(430,-760,240)
cam.rotation_euler=(Vector((0,0,175))-cam.location).to_track_quat('-Z','Y').to_euler()
camdata.type='ORTHO'; camdata.ortho_scale=400; camdata.clip_end=3000; scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=720; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
shade=scene.display.shading; shade.light='STUDIO'; shade.color_type='MATERIAL'
shade.show_shadows=True; shade.show_cavity=True; shade.cavity_type='BOTH'
shade.background_type='WORLD'; shade.background_color=(.055,.065,.08)
scene.world=bpy.data.worlds.new('Blockout_world'); scene.world.color=(.055,.065,.08)
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/f'nelum_blockout_{tag}.png')
notes='''NELUM KULUNA - STAGE 01 / MASSING ONLY
Original scene and its objects are retained unchanged in this file.
350 m scale reference: TRCSL Annual Report 2021, section 3.6.1.
Source: https://www.trc.gov.lk/content/files/reports/AR_2021_E.pdf
Published total heights differ; height_m is adjustable, not a surveyed datum.
Every other dimension is a provisional PHOTO ESTIMATE based on supplied images.
Select NELUM_PARAMETERS_PHOTO_ESTIMATES > Object Properties > Custom Properties.
Ratios are fractions of total height. Drivers update the blockout live.
Edit mesh profile rings for more local silhouette control.
Structural_Lattice intentionally empty. Petals, scallops, facade grids, railing,
podium trim and detailed platforms deferred pending reference review.
The crown is only an envelope, not the final lotus architecture.
Original scene available through the Scene selector.
'''
txt=bpy.data.texts.new('NELUM_README'); txt.write(notes)
source=bpy.data.texts.new('nelum_blockout_generator.py'); source.write((OUT/'nelum_blockout_v001.py').read_text(encoding='utf-8'))
bpy.context.view_layer.update()
after={o.name:(o.type,tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),o.data.name if o.data else None) for o in bpy.data.objects if o.name in before}
assert before==after, 'Original object state unexpectedly changed'
report={'stage':'blockout','version':tag,'original_objects_preserved':list(before),'new_scene':scene.name,'new_objects':len(scene.objects),'parameters':{k:v[0] for k,v in params.items()},'collections':list(collections),'height_reference':ctrl['source']}
(OUT/f'nelum_inspection_{tag}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for obj in bpy.context.selected_objects: obj.select_set(False)
ctrl.select_set(True); bpy.context.view_layer.objects.active=ctrl
area=bpy.context.area
if area and area.type=='CONSOLE': area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.clip_end=4000
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.overlay.show_overlays=False
            a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_blockout_{tag}.blend'))
bpy.ops.render.render(write_still=True)
print('NELUM_BLOCKOUT_COMPLETE',tag)




