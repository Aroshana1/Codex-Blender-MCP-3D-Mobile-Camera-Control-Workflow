"""Additive exterior detailing. All new dimensions/counts are provisional.
Run in existing Blender session. Old scenes and meshes remain unchanged.
"""
import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).resolve().parent
CFG={'podium_bays':96,'podium_trim_petals':64,'trim_height_m':2.8,'trim_width_m':3.3,
 'trim_bulge_m':.55,'rail_height_m':1.05,'rail_radius_m':.035,'rail_post_spacing_m':1.5,
 'facade_bar_radius_m':.055,'lower_glazing_height_m':1.8,'lower_glazing_flare_m':1.2,
 'drum_panel_count':48,'platform_rail_height_m':.8}
source=bpy.data.scenes['Nelum_Glazing_v005']
idx=6
while (OUT/f'nelum_exterior_v{idx:03d}.blend').exists() or bpy.data.scenes.get(f'Nelum_Exterior_v{idx:03d}'):idx+=1
tag=f'v{idx:03d}'
def digest(m):return hashlib.sha256(str([tuple(v.co) for v in m.vertices]).encode()).hexdigest()
before={m.name:digest(m) for m in bpy.data.meshes}
scene=source.copy();scene.name='Nelum_Exterior_'+tag;bpy.context.window.scene=scene
stage=bpy.data.collections.new('EXTERIOR_STAGE04_'+tag);scene.collection.children.link(stage)
cols={}
for label in ['Podium','Observation_Decks','Antenna','Controls','Cameras']:
    c=bpy.data.collections.new(label+'_Stage04');stage.children.link(c);cols[label]=c
ctrl=bpy.data.objects.new('EXTERIOR_PARAMETERS_'+tag,None);cols['Controls'].objects.link(ctrl)
for k,v in CFG.items():
    ctrl[k]=v;ctrl.id_properties_ui(k).update(min=1 if isinstance(v,int) else .001,description='PHOTO ESTIMATE. Edit CFG and rerun to create a revised study.')
ctrl['status']='Counts, spacing, heights and sections provisional; not surveyed architecture.'
ctrl['references']='User photos 1, 6, 9, 10, 11'
base=bpy.data.objects['NELUM_PARAMETERS_PHOTO_ESTIMATES'];H=float(base['height_m'])
R=H*base['podium_radius_ratio'];P=H*base['podium_height_ratio']
def material(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);return m
metal=material('Exterior light metal',(.60,.65,.65));dark=material('Exterior dark railing',(.08,.11,.12))
white=material('Podium white petal ceramic',(.83,.84,.77))
blue=material('Podium blue sloping glazing',(.035,.22,.38))
glass=material('Podium facade dark glazing',(.025,.095,.115))
root=bpy.data.objects.new('Exterior_detail_frame',None);cols['Controls'].objects.link(root)
for axis in range(3):
    d=root.driver_add('scale',axis).driver;v=d.variables.new();v.name='h';v.type='SINGLE_PROP';v.targets[0].id=base;v.targets[0].data_path='["height_m"]';d.expression=f'h/{H}'
def mesh(name,verts,faces,mat,col):
    data=bpy.data.meshes.new(name+'_mesh');data.from_pydata(verts,[],faces);data.update()
    o=bpy.data.objects.new(name,data);cols[col].objects.link(o);o.parent=root;data.materials.append(mat)
    return o
def curves(name,paths,radius,mat,col):
    data=bpy.data.curves.new(name+'_curves','CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=1
    for path in paths:
        sp=data.splines.new('POLY');sp.points.add(len(path)-1)
        for p,co in zip(sp.points,path):p.co=(*co,1)
    o=bpy.data.objects.new(name,data);cols[col].objects.link(o);o.parent=root;data.materials.append(mat);return o
def circle(r,z,n=128):return [(r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),z) for i in range(n+1)]
def repeat(o,count,name):
    pivot=bpy.data.objects.new(name+'_step',None);cols['Controls'].objects.link(pivot);pivot.parent=root;pivot.rotation_euler.z=2*math.pi/count
    mod=o.modifiers.new(name+'_radial_array','ARRAY');mod.count=count;mod.use_relative_offset=False;mod.use_constant_offset=False;mod.use_object_offset=True;mod.offset_object=pivot
    o['repeat_count_estimate']=count
def railing(name,r,z,height,col):
    curves(name+'_horizontal_rails',[circle(r,z+height*f) for f in [.25,.55,1]],CFG['rail_radius_m'],dark,col)
    post=curves(name+'_POST_MASTER',[[(r,0,z),(r,0,z+height)]],CFG['rail_radius_m']*1.2,metal,col)
    repeat(post,max(12,round(2*math.pi*r/CFG['rail_post_spacing_m'])),name)
def ring_shell(name,r0,r1,z0,z1,mat,col,n=192):
    verts=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in [(r0,z0),(r1,z1)] for i in range(n)]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,verts,faces,mat,col)

# Podium facades: wrap outside the retained blockout without removing it.
facR=R*1.012
ring_shell('Podium_glazed_facade',facR,facR,1.8,P-.05,glass,'Podium')
ring_shell('Podium_sloped_blue_base',facR+CFG['lower_glazing_flare_m'],facR,0,CFG['lower_glazing_height_m'],blue,'Podium')
post=curves('Podium_MULLION_MASTER',[[(facR+.035,0,1.8),(facR+.035,0,P)]],CFG['facade_bar_radius_m'],metal,'Podium')
repeat(post,CFG['podium_bays'],'Podium_mullions')
curves('Podium_horizontal_glazing_bands',[circle(facR+.04,z) for z in [1.8,4.1,6.4,P-.1]],.045,metal,'Podium')
slant=curves('Podium_sloping_base_bar_MASTER',[[(facR+CFG['lower_glazing_flare_m']+.04,0,.04),(facR+.04,0,1.8)]],.045,metal,'Podium')
repeat(slant,CFG['podium_bays'],'Podium_base_bars')
# Reusable small white roof petals: a curved shell with a central ridge.
roof=P+H*.0018
verts=[];rows=18;across=10
for j in range(rows+1):
    t=j/rows;width=CFG['trim_width_m']*.5*(math.sin(math.pi*t)**.62)
    for k in range(across+1):
        u=-1+2*k/across
        verts.append((R*1.027+CFG['trim_bulge_m']*math.sin(math.pi*t)*(1-u*u),width*u,roof+CFG['trim_height_m']*t))
faces=[]
for j in range(rows):
    for k in range(across):
        a=j*(across+1)+k;faces.append((a,a+1,a+across+2,a+across+1))
petal=mesh('Podium_WHITE_PETAL_MASTER',verts,faces,white,'Podium')
for p in petal.data.polygons:p.use_smooth=True
mod=petal.modifiers.new('Editable ceramic thickness','SOLIDIFY');mod.thickness=.07
repeat(petal,CFG['podium_trim_petals'],'Podium_white_petals')
curves('Podium_roof_edge',[circle(R*1.026,roof)],.10,white,'Podium')

# Two collars below the crown, with low-cost railing components.
neckR=H*base['shaft_top_radius_ratio']*1.18
for label,z in [('Lower_neck',H*(base['shaft_top_z_ratio']+.0025)),('Upper_neck',H*base['neck_top_z_ratio'])]:
    railing(label,neckR-.12,z,CFG['rail_height_m'],'Observation_Decks')

# Equipment drum panel seams and the visible upper terrace guardrail.
crownTop=H*base['crown_top_z_ratio'];antBase=H*base['antenna_base_z_ratio']
drumR=H*base['crown_radius_ratio']*.47;drumStep=crownTop+(antBase-crownTop)*.52
railing('Equipment_terrace',drumR-.12,drumStep,CFG['rail_height_m'],'Antenna')
seam=curves('Equipment_panel_seam_MASTER',[[(drumR+.025,0,crownTop),(drumR+.025,0,drumStep)]],.025,metal,'Antenna')
repeat(seam,CFG['drum_panel_count'],'Equipment_panels')
curves('Equipment_panel_horizontal',[circle(drumR+.03,crownTop+.18),circle(drumR+.03,drumStep-.12)],.025,metal,'Antenna')

# Antenna platform shape studies based on overhead/underside views.
for index,t in enumerate([.36,.68,.89]):
    z=H*(base['antenna_base_z_ratio']+(1-base['antenna_base_z_ratio'])*t)+H*.0012+.015
    r=H*.007*(1-t*.65);n=4 if index==0 else 8
    circum=r/math.cos(math.pi/n)
    polygon=[(circum*math.cos(2*math.pi*i/n+math.pi/n),circum*math.sin(2*math.pi*i/n+math.pi/n),z) for i in range(n)]
    deck=mesh(f'Antenna_platform_{index+1}_rim_plate',polygon,[tuple(range(n))],metal,'Antenna')
    solid=deck.modifiers.new('Thin platform plate','SOLIDIFY');solid.thickness=.08
    paths=[];h=CFG['platform_rail_height_m']
    for dz in [.4*h,h]:paths.append([(x,y,pz+dz) for x,y,pz in polygon]+[(polygon[0][0],polygon[0][1],z+dz)])
    for x,y,pz in polygon:paths.append([(x,y,pz),(x,y,pz+h)])
    curves(f'Antenna_platform_{index+1}_guardrails',paths,.028,metal,'Antenna')

# Inspection cameras, each retained in the saved file.
def camera(name,pos,target,ortho):
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);cols['Cameras'].objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();data.type='ORTHO';data.ortho_scale=ortho;data.clip_end=3000;return o
podcam=camera('Podium_detail_camera',(85,-120,41),(0,0,7),104)
antcam=camera('Antenna_detail_camera',(85,-130,310),(0,0,(antBase+H)/2),101)
overview=bpy.data.scenes['Nelum_Blockout_v001'].camera
scene.camera=overview;scene.render.resolution_x=720;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.engine='BLENDER_WORKBENCH';scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/f'nelum_exterior_{tag}_overview.png')
notes='''STAGE 04 - PODIUM / DECKS / ANTENNA DETAIL STUDY
All new measurements and repeat counts are provisional photo interpretations.
Original scenes and mesh coordinates retained; only new objects added.
White roof trim, glazing mullions, railing posts and drum seams use editable
master components with unapplied radial Array modifiers. Rail paths are curves.
CFG in nelum_exterior_stage04.py controls sizes/counts; rerun for a new study.
Detail frame follows total height changes. Other blockout proportion changes
require regenerating this detail study to realign its components.
This is not a complete architectural survey. Entrance doors, access stairs,
site works, final glass materials and lighting remain to be developed.
Ground plane/site context and hidden mechanical components are not inferred.
'''
t=bpy.data.texts.new('NELUM_STAGE04_NOTES');t.write(notes)
t=bpy.data.texts.new('nelum_exterior_stage04.py');t.write((OUT/'nelum_exterior_stage04.py').read_text(encoding='utf-8'))
bpy.context.view_layer.update()
assert all(digest(bpy.data.meshes[name])==v for name,v in before.items())
for o in bpy.context.selected_objects:o.select_set(False)
ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
if bpy.context.area and bpy.context.area.type=='CONSOLE':bpy.context.area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_exterior_{tag}.blend'))
bpy.ops.render.render(write_still=True)
for label,cam in [('podium',podcam),('antenna',antcam)]:
    scene.camera=cam;scene.render.resolution_x=1100 if label=='podium' else 720;scene.render.resolution_y=800 if label=='podium' else 1000
    scene.render.filepath=str(OUT/f'nelum_exterior_{tag}_{label}.png');bpy.ops.render.render(write_still=True)
scene.camera=overview;scene.render.resolution_x=720;scene.render.resolution_y=1000
scene.render.filepath=str(OUT/f'nelum_exterior_{tag}_overview.png')
(OUT/f'nelum_exterior_{tag}_report.json').write_text(json.dumps({'stage':4,'scene':scene.name,'config':CFG,'preserved_mesh_count':len(before),'mesh_hashes_unchanged':True,'notes':notes},indent=2),encoding='utf-8')
print('EXTERIOR_STAGE04_COMPLETE',tag)




