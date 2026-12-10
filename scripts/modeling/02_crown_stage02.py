"""Crown study: editable petal shells, linked radial arrays and coarse edge curves.
No deletion. Existing scenes and meshes are preserved; each run creates a new study.
Count and radial offset are live controls. Shape settings below regenerate a NEW study.
All crown measurements/counts remain provisional photographic interpretations.
"""
import bpy, math, json
from mathutils import Vector
from pathlib import Path
OUT=Path(__file__).resolve().parent
CFG={
 'petals_per_tier':8, 'angular_width_factor':1.10, 'petal_bulge':.045,
 'edge_radius_relative_to_crown':.007, 'sepal_tip_z':.33,
 'tiers':[
   {'name':'Inner_tips','bottom':.80,'top':1.025,'phase':.5,'bulge':.008,'width':.80},
   {'name':'Upper_petals','bottom':.38,'top':.96,'phase':0,'bulge':.025,'width':1.0},
   {'name':'Middle_petals','bottom':.24,'top':.76,'phase':.5,'bulge':.065,'width':1.0},
   {'name':'Lower_petals','bottom':.13,'top':.53,'phase':0,'bulge':.095,'width':1.0},
 ]}
idx=2
while (OUT/f'nelum_crown_v{idx:03d}.blend').exists(): idx+=1
tag=f'v{idx:03d}'
base_scene=bpy.data.scenes.get('Nelum_Blockout_v001')
assert base_scene, 'Open the existing blockout first.'
base_ctrl=bpy.data.objects['NELUM_PARAMETERS_PHOTO_ESTIMATES']
assembly=bpy.data.objects['Tower_Assembly']
original_meshes={m.name:(len(m.vertices),len(m.polygons)) for m in bpy.data.meshes}
scene=bpy.data.scenes.new('Nelum_Crown_'+tag)
bpy.context.window.scene=scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1
for c in base_scene.collection.children: scene.collection.children.link(c)
# Exclude only the prior envelope in this NEW view layer. It remains in the blockout.
def find_layer(layer,name):
    if layer.name==name:return layer
    for child in layer.children:
        found=find_layer(child,name)
        if found:return found
old_crown=find_layer(scene.view_layers[0].layer_collection,'Crown')
assert old_crown
old_crown.exclude=True
stage=bpy.data.collections.new('CROWN_STUDY_'+tag); scene.collection.children.link(stage)
cols={}
for label in ['Crown','Structural_Lattice','Controls','Cameras']:
    c=bpy.data.collections.new(label+'_Stage02');stage.children.link(c);cols[label]=c
ctrl=bpy.data.objects.new('CROWN_CONTROLS_'+tag,None);cols['Controls'].objects.link(ctrl)
ctrl['petals_per_tier']=CFG['petals_per_tier']
ctrl.id_properties_ui('petals_per_tier').update(min=5,max=16,description='PROVISIONAL count. Live radial array count; regenerate width from script after large count changes.')
ctrl['rotation_degrees']=0.0
ctrl.id_properties_ui('rotation_degrees').update(min=-180,max=180,description='Live rotation of the entire petal arrangement.')
ctrl['measurement_status']='PHOTO INTERPRETATION - count, overlap, thickness and profiles unconfirmed'
ctrl['shape_config_json']=json.dumps(CFG)
ctrl['edit_help']='Count and rotation are live. Edit master meshes/curves directly. Shape CFG in script generates a new study; no existing geometry removed.'

def driver(owner,path,index,expr,variables):
    f=owner.driver_add(path) if index is None else owner.driver_add(path,index)
    d=f.driver
    for name,obj,prop in variables:
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=obj;v.targets[0].data_path='["'+prop+'"]'
    d.expression=expr
root=bpy.data.objects.new('Crown_profile_frame_'+tag,None);cols['Controls'].objects.link(root);root.parent=assembly
for axis in [0,1]:driver(root,'scale',axis,'r',[('r',base_ctrl,'crown_radius_ratio')])
driver(root,'scale',2,'top-base',[('top',base_ctrl,'crown_top_z_ratio'),('base',base_ctrl,'neck_top_z_ratio')])
driver(root,'location',2,'base',[('base',base_ctrl,'neck_top_z_ratio')])
driver(root,'rotation_euler',2,'deg*pi/180',[('deg',ctrl,'rotation_degrees')])

def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
mats=[mat('Study inner rose',(.48,.09,.24)),mat('Study upper rose',(.50,.055,.23)),mat('Study middle ruby',(.40,.025,.14)),mat('Study lower ruby',(.33,.02,.09))]
ribmat=mat('Study petal edge ribs',(.67,.15,.25))
green=mat('Study green sepals',(.025,.25,.13))
backmat=mat('Study recessed crown backing',(.18,.025,.065))
# Smooth profile from neck to equipment drum. Values are ratios, not measured dimensions.
profile=[(0,.38),(.10,.45),(.22,.65),(.38,.89),(.55,1.0),(.69,.99),(.83,.86),(.96,.60),(1.03,.45)]
def radius(z):
    for i,((a,ra),(b,rb)) in enumerate(zip(profile,profile[1:])):
        if z<=b:
            t=max(0,min(1,(z-a)/(b-a)))
            prev=profile[max(0,i-1)];nxt=profile[min(len(profile)-1,i+2)]
            da=(rb-prev[1])/(b-prev[0]);db=(nxt[1]-ra)/(nxt[0]-a)
            return (2*t**3-3*t*t+1)*ra+(t**3-2*t*t+t)*(b-a)*da+(-2*t**3+3*t*t)*rb+(t**3-t*t)*(b-a)*db
    return profile[-1][1]
def mesh_object(name,verts,faces,material,col='Crown',parent=root):
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);cols[col].objects.link(o);o.parent=parent;mesh.materials.append(material)
    for p in mesh.polygons:p.use_smooth=True
    o['status']='Provisional reference study; editable mesh; modifiers unapplied'
    return o
def radial_array(obj,pivot):
    arr=obj.modifiers.new('Radial repetition - live count','ARRAY')
    arr.use_relative_offset=False;arr.use_constant_offset=False;arr.use_object_offset=True;arr.offset_object=pivot
    driver(arr,'count',None,'n',[('n',ctrl,'petals_per_tier')])
def curve_object(name,paths,material,parent):
    data=bpy.data.curves.new(name+'_curve','CURVE');data.dimensions='3D';data.resolution_u=1
    data.bevel_depth=CFG['edge_radius_relative_to_crown'];data.bevel_resolution=1
    for points in paths:
        sp=data.splines.new('POLY');sp.points.add(len(points)-1)
        for p,co in zip(sp.points,points):p.co=(*co,1)
    o=bpy.data.objects.new(name,data);cols['Structural_Lattice'].objects.link(o);o.parent=parent;data.materials.append(material)
    return o

masters=[]
for tier,material in zip(CFG['tiers'],mats):
    group=bpy.data.objects.new(tier['name']+'_frame',None);cols['Controls'].objects.link(group);group.parent=root
    driver(group,'rotation_euler',2,f'2*pi*{tier["phase"]}/n',[('n',ctrl,'petals_per_tier')])
    pivot=bpy.data.objects.new(tier['name']+'_radial_step',None);cols['Controls'].objects.link(pivot);pivot.parent=group
    driver(pivot,'rotation_euler',2,'2*pi/n',[('n',ctrl,'petals_per_tier')])
    def point(t,u,extra=0):
        z=tier['bottom']+(tier['top']-tier['bottom'])*t
        half=math.pi/CFG['petals_per_tier']*CFG['angular_width_factor']*tier['width']
        width=math.sin(math.pi*t)**.83
        angle=u*half*width
        r=radius(z)+tier['bulge']+CFG['petal_bulge']*(1-u*u)*math.sin(math.pi*t)+extra
        return (r*math.cos(angle),r*math.sin(angle),z)
    # Single tip vertex at either end, quad strips in the body; no collapsed quads.
    rows=24;across=12
    verts=[point(0,0)]
    for j in range(1,rows):
        for k in range(across+1):verts.append(point(j/rows,-1+2*k/across))
    tip=len(verts);verts.append(point(1,0))
    faces=[]
    for k in range(across):faces.append((0,1+k+1,1+k))
    for j in range(rows-2):
        start=1+j*(across+1)
        for k in range(across):
            a=start+k;faces.append((a,a+1,a+1+across+1,a+across+1))
    last=1+(rows-2)*(across+1)
    for k in range(across):faces.append((last+k,last+k+1,tip))
    shell=mesh_object(tier['name']+'_MASTER',verts,faces,material,parent=group)
    solid=shell.modifiers.new('Thin editable shell','SOLIDIFY');solid.thickness=.006;solid.offset=-1
    radial_array(shell,pivot);masters.append(shell.name)
    # Edge rails and only one center rib: facade grid deliberately deferred.
    paths=[[point(j/48,u,.004) for j in range(49)] for u in [-1,0,1]]
    ribs=curve_object(tier['name']+'_edge_and_center_ribs',paths,ribmat,group);radial_array(ribs,pivot)

# A recessed continuous backing closes gaps without imposing facade detailing.
N=96;R=40;verts=[]
for j in range(R+1):
    z=.05+.87*j/R
    for i in range(N):
        a=2*math.pi*i/N;r=radius(z)-.022;verts.append((r*math.cos(a),r*math.sin(a),z))
faces=[]
for j in range(R):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
mesh_object('Recessed_crown_backing',verts,faces,backmat)
# Broad green sepals: continuous lower shell and scalloped upper edge.
verts=[];R=12;N=128
for j in range(R+1):
    t=j/R
    for i in range(N):
        a=2*math.pi*i/N
        peak=(.5+.5*math.cos(CFG['petals_per_tier']*a+math.pi))**.72
        z=t*(.19+(CFG['sepal_tip_z']-.19)*peak)
        r=radius(z)+.018*t;verts.append((r*math.cos(a),r*math.sin(a),z))
faces=[]
for j in range(R):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
sepals=mesh_object('Green_sepal_collar_EDITABLE',verts,faces,green)
sepals['count_note']='Scallop count is baked from CFG; regenerate new study after changing array count.'
solid=sepals.modifiers.new('Sepal shell thickness','SOLIDIFY');solid.thickness=.005;solid.offset=-1

scene.world=base_scene.world
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=900;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
shade.background_type='WORLD';scene.render.image_settings.file_format='PNG'
data=bpy.data.cameras.new('Crown_study_camera');cam=bpy.data.objects.new('Crown_study_camera',data);cols['Cameras'].objects.link(cam)
H=base_ctrl['height_m'];z0=H*base_ctrl['neck_top_z_ratio'];z1=H*base_ctrl['crown_top_z_ratio'];center=(z0+z1)/2
cam.location=(75,-125,center+24);cam.rotation_euler=(Vector((0,0,center))-cam.location).to_track_quat('-Z','Y').to_euler()
data.type='ORTHO';data.ortho_scale=80;data.clip_end=3000;scene.camera=cam
scene.render.filepath=str(OUT/f'nelum_crown_{tag}_close.png')
notes='''STAGE 02 - CROWN FORM STUDY, not construction-accurate geometry.
References: supplied close-ups 4, 5, 7, 11; underside 1; overhead 6.
8 petals per tier is PROVISIONAL, not a confirmed architectural count.
4 staggered tiers approximate the visible shell hierarchy. All profiles, tier
elevations, overlap and rib sizes are adjustable artistic estimates.
Petal MASTER meshes repeat with unapplied radial Array modifiers. Edit a master
to change a tier. Edge/center ribs are reusable editable curves.
Live controls: count and overall rotation. For a different count, also regenerate
with updated CFG so petal width and green scallops remain consistent.
No glazing grid, small lighting or final materials yet.
Original blockout scene and geometry retained. Its crown envelope is excluded
only in this new scene. Original Untitled scene also remains available.
'''
txt=bpy.data.texts.new('NELUM_STAGE02_NOTES');txt.write(notes)
txt=bpy.data.texts.new('nelum_crown_stage02.py');txt.write((OUT/'nelum_crown_stage02.py').read_text(encoding='utf-8'))
assert all((len(bpy.data.meshes[n].vertices),len(bpy.data.meshes[n].polygons))==counts for n,counts in original_meshes.items())
bpy.context.view_layer.update()
for o in bpy.context.selected_objects:o.select_set(False)
ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
area=bpy.context.area
if area and area.type=='CONSOLE':area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.region_3d.view_camera_zoom=12
            a.spaces.active.clip_end=4000;a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_crown_{tag}.blend'))
bpy.ops.render.render(write_still=True)
scene.camera=base_scene.camera;scene.render.resolution_x=720;scene.render.resolution_y=1000
scene.render.filepath=str(OUT/f'nelum_crown_{tag}_overview.png');bpy.ops.render.render(write_still=True)
scene.camera=cam;scene.render.resolution_x=900
scene.render.filepath=str(OUT/f'nelum_crown_{tag}_close.png')
report={'stage':2,'scene':scene.name,'file':str(OUT/f'nelum_crown_{tag}.blend'),'config':CFG,'masters':masters,'original_meshes_preserved':list(original_meshes),'notes':notes}
(OUT/f'nelum_crown_{tag}_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('CROWN_STAGE_02_COMPLETE',tag)




