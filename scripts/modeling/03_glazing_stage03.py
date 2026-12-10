"""Stage 03: additive, editable facade members sampled from existing petal meshes.
Run inside the saved stage-02 Blender file. Earlier scenes/geometry stay intact.
All grid spacing and section sizes are provisional reference interpretations.
"""
import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).resolve().parent
SOURCE='Nelum_Crown_v003'
CFG={'vertical_bays_per_petal':12,'horizontal_spacing_m':1.30,
     'mullion_radius_m':.045,'transom_radius_m':.028,'surface_offset_m':.065}
source=bpy.data.scenes.get(SOURCE)
assert source, 'Stage 02 v003 scene is required.'
idx=4
while (OUT/f'nelum_glazing_v{idx:03d}.blend').exists() or bpy.data.scenes.get(f'Nelum_Glazing_v{idx:03d}'):idx+=1
tag=f'v{idx:03d}'
def mesh_digest(m):
    return hashlib.sha256(str([(tuple(v.co)) for v in m.vertices]).encode()).hexdigest()
before={m.name:mesh_digest(m) for m in bpy.data.meshes}
scene=source.copy();scene.name='Nelum_Glazing_'+tag;bpy.context.window.scene=scene
col=bpy.data.collections.new('Structural_Lattice_Stage03_'+tag);scene.collection.children.link(col)
ctrl=bpy.data.objects.new('GLAZING_PARAMETERS_'+tag,None);col.objects.link(ctrl)
for key,val in CFG.items():
    ctrl[key]=val
    ctrl.id_properties_ui(key).update(min=1 if isinstance(val,int) else .001,soft_max=20,description='PHOTO ESTIMATE. Radii update live; spacing/bay count require running a new script version.')
ctrl['status']='Provisional facade layout. No surveyed sections or panel schedule available.'
ctrl['source']='Supplied crown close-ups 4, 5, 7 and 11; underside 1.'
ctrl['edit_help']='Curve splines editable. Radius controls live. Grid is sampled from stage-02 MASTER meshes; resample after changing their shape.'
crownctrl=bpy.data.objects['CROWN_CONTROLS_v003']
root=bpy.data.objects['Crown_profile_frame_v003']
bpy.context.view_layer.update()
scale=root.matrix_world.to_scale();R=scale.x;Z=scale.z

def drive(owner,path,index,expr,variables):
    f=owner.driver_add(path) if index is None else owner.driver_add(path,index);d=f.driver
    for name,target,key in variables:
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=target;v.targets[0].data_path='["'+key+'"]'
    d.expression=expr
def material(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);return m
verticalmat=material('Facade mullions - dark rose',(.20,.026,.052))
horizontalmat=material('Facade transoms - dark bronze',(.075,.027,.035))
seammat=material('Green calyx panel seams',(.018,.105,.068))

def curve(name,paths,parent,material,radius_key,repeat=None):
    data=bpy.data.curves.new(name+'_splines','CURVE');data.dimensions='3D';data.resolution_u=1
    data.bevel_resolution=1;data.bevel_depth=CFG[radius_key]
    drive(data,'bevel_depth',None,'r',[('r',ctrl,radius_key)])
    for points in paths:
        if len(points)<2:continue
        sp=data.splines.new('POLY');sp.points.add(len(points)-1)
        for p,co in zip(sp.points,points):p.co=(*co,1)
    o=bpy.data.objects.new(name,data);col.objects.link(o);o.parent=parent;data.materials.append(material)
    o['status']='Editable curve member. Estimated dimensions; repeated with unapplied Array.'
    if repeat:
        arr=o.modifiers.new('Linked radial glazing repeat','ARRAY');arr.use_relative_offset=False;arr.use_constant_offset=False;arr.use_object_offset=True;arr.offset_object=repeat
        drive(arr,'count',None,'n',[('n',crownctrl,'petals_per_tier')])
    return o

masters=[];summary=[]
for label in ['Inner_tips','Upper_petals','Middle_petals','Lower_petals']:
    shell=next(o for o in source.objects if o.name.startswith(label+'_MASTER') and o.parent.parent==root)
    group=shell.parent
    frame=bpy.data.objects.new(label+'_metric_grid_frame',None);col.objects.link(frame);frame.parent=group
    frame.scale=(1/R,1/R,1/Z)
    pivot=bpy.data.objects.new(label+'_grid_radial_step',None);col.objects.link(pivot);pivot.parent=frame
    drive(pivot,'rotation_euler',2,'2*pi/n',[('n',crownctrl,'petals_per_tier')])
    coords=[v.co.copy() for v in shell.data.vertices]
    rows=24;bays=12
    assert len(coords)==301, 'Master topology changed; update the grid sampler.'
    def row_point(row,u):
        if row==0:return coords[0].copy()
        if row==rows:return coords[-1].copy()
        pos=(u+1)*.5*bays;k=min(bays-1,max(0,int(pos)));w=pos-k
        a=1+(row-1)*(bays+1)+k
        return coords[a].lerp(coords[a+1],w)
    def point(t,u):
        q=t*rows;j=min(rows-1,max(0,int(q)));co=row_point(j,u).lerp(row_point(j+1,u),q-j)
        radial=Vector((co.x,co.y,0)).normalized()
        return (co.x*R+radial.x*CFG['surface_offset_m'],co.y*R+radial.y*CFG['surface_offset_m'],co.z*Z)
    # Existing stage-02 edge and center ribs are retained; don't duplicate them.
    vertical=[]
    for k in range(1,CFG['vertical_bays_per_petal']):
        u=-1+2*k/CFG['vertical_bays_per_petal']
        if abs(u)<1e-6:continue
        vertical.append([point(.025+.95*j/48,u) for j in range(49)])
    low=coords[0].z*Z;high=coords[-1].z*Z
    horizontal=[]
    # Common height spacing maintains level horizontal rows across overlapping tiers.
    start=math.ceil(low/CFG['horizontal_spacing_m'])
    end=math.floor(high/CFG['horizontal_spacing_m'])
    for band in range(start,end+1):
        t=(band*CFG['horizontal_spacing_m']-low)/(high-low)
        if .045<t<.955:horizontal.append([point(t,-1+2*k/24) for k in range(25)])
    a=curve(label+'_MULLIONS_MASTER',vertical,frame,verticalmat,'mullion_radius_m',pivot)
    b=curve(label+'_TRANSOMS_MASTER',horizontal,frame,horizontalmat,'transom_radius_m',pivot)
    masters.extend([a.name,b.name]);summary.append({'tier':label,'vertical_internal':len(vertical),'horizontal_rows':len(horizontal)})

# Subtle calyx seams follow the existing scalloped mesh without changing it.
sepal=next(o for o in source.objects if o.name.startswith('Green_sepal_collar_EDITABLE') and o.parent==root)
frame=bpy.data.objects.new('Calyx_metric_seam_frame',None);col.objects.link(frame);frame.parent=root;frame.scale=(1/R,1/R,1/Z)
verts=[v.co for v in sepal.data.vertices];N=128;rows=12
def physical(v):
    radial=Vector((v.x,v.y,0)).normalized()
    return (v.x*R+radial.x*.045,v.y*R+radial.y*.045,v.z*Z)
paths=[]
for i in range(0,N,4):paths.append([physical(verts[j*N+i]) for j in range(rows+1)])
curve('Calyx_vertical_panel_seams',paths,frame,seammat,'transom_radius_m')

notes='''STAGE 03 - CROWN GLAZING GRID / LOW-COST WORKBENCH PREVIEW
Original scenes and mesh coordinates preserved. New curve members only.
Petal grid sampled from actual stage-02 master mesh surfaces, with reusable
radial Array modifiers. Existing thick perimeter and center ribs retained.
Grid bay count, spacing, member section and clearance are PHOTO ESTIMATES.
Select GLAZING_PARAMETERS > Custom Properties for live member radii.
Spacing and bay count are CFG settings in nelum_glazing_stage03.py.
Run revised script to create another non-destructive study after changes.
Curve sampling is a snapshot: resample after editing petal mesh topology/shape.
Glazing remains opaque preview shading. Final reflective glass materials,
lighting, podium detailing, railings and antenna fittings remain later stages.
'''
text=bpy.data.texts.new('NELUM_STAGE03_NOTES');text.write(notes)
text=bpy.data.texts.new('nelum_glazing_stage03.py');text.write((OUT/'nelum_glazing_stage03.py').read_text(encoding='utf-8'))
bpy.context.view_layer.update()
assert all(mesh_digest(bpy.data.meshes[name])==digest for name,digest in before.items())
for o in bpy.context.selected_objects:o.select_set(False)
ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=900;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(OUT/f'nelum_glazing_{tag}_close.png')
area=bpy.context.area
if area and area.type=='CONSOLE':area.type='VIEW_3D'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_glazing_{tag}.blend'))
bpy.ops.render.render(write_still=True)
close_camera=scene.camera;scene.camera=bpy.data.scenes['Nelum_Blockout_v001'].camera
scene.render.resolution_x=720;scene.render.filepath=str(OUT/f'nelum_glazing_{tag}_overview.png');bpy.ops.render.render(write_still=True)
scene.camera=close_camera;scene.render.resolution_x=900;scene.render.filepath=str(OUT/f'nelum_glazing_{tag}_close.png')
report={'stage':3,'scene':scene.name,'config':CFG,'tiers':summary,'curve_masters':masters,'preserved_mesh_count':len(before),'mesh_coordinate_hashes_unchanged':True,'notes':notes}
(OUT/f'nelum_glazing_{tag}_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('GLAZING_STAGE03_COMPLETE',tag)




