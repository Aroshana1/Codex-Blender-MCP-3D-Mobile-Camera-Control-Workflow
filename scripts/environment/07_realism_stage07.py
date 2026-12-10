"""Non-destructive procedural realism pass. All site geometry is photo-inspired."""
import bpy, math, random, json
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).parent
rng=random.Random(73012)
idx=13
while (OUT/f'nelum_realism_v{idx:03d}.blend').exists():idx+=1
tag=f'v{idx:03d}'
source=bpy.context.scene
bpy.ops.scene.new(type='FULL_COPY');s=bpy.context.scene;s.name='Nelum_Realism_'+tag
cols={}
for name in ['Realism_Trees','Realism_City','Realism_Site','Realism_Lighting']:
    c=bpy.data.collections.new(name+'_'+tag);s.collection.children.link(c);cols[name]=c
def mesh(name,vs,fs,mat,col):
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();d.materials.append(mat)
    o=bpy.data.objects.new(name,d);cols[col].objects.link(o);return o
cubevs=[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.5,-.5,1),(.5,-.5,1),(.5,.5,1),(-.5,.5,1)]
cubefs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
boxes={}
def box(name,loc,size,mat,col='Realism_City'):
    if mat.name not in boxes:
        d=bpy.data.meshes.new('Shared_unit_box_'+mat.name);d.from_pydata(cubevs,[],cubefs);d.materials.append(mat);boxes[mat.name]=d
    o=bpy.data.objects.new(name,boxes[mat.name]);cols[col].objects.link(o);o.location=loc;o.scale=size;return o
def material(name,color,rough=.5,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    return m
def noise_finish(m,scale,bump,roughlo,roughhi):
    nt=m.node_tree;n=nt.nodes;l=nt.links;p=n.get('Principled BSDF')
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3
    co=n.new('ShaderNodeTexCoord');l.new(co.outputs['Object'],tex.inputs['Vector'])
    r=n.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=roughlo;r.inputs['To Max'].default_value=roughhi;l.new(tex.outputs['Fac'],r.inputs['Value']);l.new(r.outputs['Result'],p.inputs['Roughness'])
    if bump:
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=bump;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
    return tex
# Material copies ensure previous scenes retain their original shading.
copies={};data_copies={}
for o in list(s.objects):
    if o.type not in {'MESH','CURVE'}:continue
    olddata=o.data
    if olddata not in data_copies:data_copies[olddata]=olddata.copy()
    o.data=data_copies[olddata]
    for i,old in enumerate(o.data.materials):
        if old is None:continue
        if old.name.startswith('Realism '):continue
        if old not in copies:
            m=old.copy();m.name='Realism '+old.name;copies[old]=m
            m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');low=old.name.lower()
            if any(t in low for t in ['inner rose','upper rose','middle ruby','lower ruby','lotus magenta']):
                c=(.26,.026,.095) if 'lower' in low or 'middle' in low else (.38,.065,.18)
                p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=.48;p.inputs['Roughness'].default_value=.16;p.inputs['Coat Weight'].default_value=.65;p.inputs['Coat Roughness'].default_value=.08
                noise_finish(m,1.8,0,.12,.22)
            elif 'glaz' in low or 'glass' in low or 'backing' in low:
                p.inputs['Base Color'].default_value=(.025,.065,.075,1);p.inputs['Metallic'].default_value=.5;p.inputs['Roughness'].default_value=.15;p.inputs['Coat Weight'].default_value=.65
            elif any(t in low for t in ['stem green','calyx green','green sepals']):
                p.inputs['Base Color'].default_value=(.018,.20,.09,1);p.inputs['Metallic'].default_value=.18;noise_finish(m,3,.006,.27,.38)
            elif 'lake water' in low:
                p.inputs['Base Color'].default_value=(.018,.095,.075,1);p.inputs['Metallic'].default_value=.1;p.inputs['IOR'].default_value=1.333;p.inputs['Roughness'].default_value=.16;p.inputs['Coat Weight'].default_value=.7
                noise_finish(m,.6,.16,.1,.23)
            elif 'asphalt' in low:noise_finish(m,18,.018,.65,.9)
            elif 'pav' in low:noise_finish(m,4,.012,.55,.8)
            elif 'muted grass' in low:
                tex=noise_finish(m,.035,.1,.8,1)
                ramp=m.node_tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.065,.10,.035,1);ramp.color_ramp.elements[1].color=(.24,.29,.10,1)
                m.node_tree.links.new(tex.outputs['Fac'],ramp.inputs['Fac']);m.node_tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
            elif 'metal' in low or 'rib' in low or 'railing' in low:
                p.inputs['Metallic'].default_value=.7;p.inputs['Roughness'].default_value=.3
            elif 'red tiled' in low:noise_finish(m,7,.03,.55,.8)
        o.data.materials[i]=copies[old]
# Physical daylight; old presentation lights hidden only in this copied scene.
for o in s.objects:
    if o.type=='LIGHT':o.hide_render=True;o.hide_set(True)
w=bpy.data.worlds.new('Tropical_daylight_'+tag);w.use_nodes=True;s.world=w
n=w.node_tree.nodes;l=w.node_tree.links;bg=n.get('Background')
sky=n.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(32);sky.sun_rotation=math.radians(125);sky.altitude=.02;sky.air_density=1.1;sky.aerosol_density=1.5;sky.ozone_density=1
sky.sun_size=math.radians(.6);sky.sun_intensity=1;bg.inputs['Strength'].default_value=.35;l.new(sky.outputs['Color'],bg.inputs['Color'])
s.view_settings.view_transform='AgX';s.view_settings.exposure=-2.0
# Very light atmospheric volume. Above ground to avoid water overlap artifacts.
air=bpy.data.materials.new('Subtle_distance_haze');air.use_nodes=True
nt=air.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');vol=nt.nodes.new('ShaderNodeVolumeScatter');vol.inputs['Color'].default_value=(.68,.78,.86,1);vol.inputs['Density'].default_value=.000035;vol.inputs['Anisotropy'].default_value=.25;nt.links.new(vol.outputs[0],out.inputs['Volume'])
haze=box('Atmosphere_adjustable_density',(0,0,0),(4800,4800,900),air,'Realism_Lighting');haze.display_type='WIRE';haze.hide_set(True)
# Tree assets: shared compound crowns with curved branch silhouettes, smooth shading.
leafm=[material('Leaves_'+str(i),c,.78) for i,c in enumerate([(.035,.12,.018),(.075,.19,.028),(.12,.24,.045),(.045,.14,.05)])]
for m in leafm:
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Subsurface Weight'].default_value=.045
bark=material('Bark textured',(.09,.052,.024),.9);noise_finish(bark,12,.04,.7,1)
def ellipsoid(vs,fs,center,scale,segments=7,rings=4):
    base=len(vs)
    for j in range(rings+1):
        a=math.pi*j/rings
        for i in range(segments):
            t=math.tau*i/segments;vs.append(tuple(center[k]+scale[k]*q for k,q in enumerate((math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a)))))
    for j in range(rings):
        for i in range(segments):
            a=base+j*segments+i;b=base+j*segments+(i+1)%segments;fs.append((a,b,b+segments,a+segments))
treeassets=[]
for variant in range(6):
    vs=[];fs=[]
    for j in range(65):
        angle=rng.random()*math.tau;rad=math.sqrt(rng.random())*.82;z=rng.uniform(-.40,.55)
        center=(math.cos(angle)*rad,math.sin(angle)*rad,z)
        size=rng.uniform(.16,.34);ellipsoid(vs,fs,center,(size,size,size*.85))
    d=bpy.data.meshes.new('Shared_compound_canopy_%02d'%variant);d.from_pydata(vs,[],fs)
    for m in leafm:d.materials.append(m)
    for p in d.polygons:p.use_smooth=True;p.material_index=rng.randrange(len(leafm))
    treeassets.append(d)
treecount=0
def tree(x,y,z,size):
    global treecount
    ob=bpy.data.objects.new('Detailed_tree_%04d'%treecount,rng.choice(treeassets));cols['Realism_Trees'].objects.link(ob);ob.location=(x,y,z);ob.scale=(size,size,size*1.1);ob.rotation_euler.z=rng.random()*math.tau
    box('Detailed_tree_trunk',(x,y,0),(.36,.36,z),bark,'Realism_Trees');treecount+=1
for o in list(s.objects):
    if o.name.startswith('Tree_crown_'):
        tree(o.location.x,o.location.y,o.location.z,o.scale.x);o.hide_render=True;o.hide_set(True)
    elif o.name.startswith('Tree_trunk'):o.hide_render=True;o.hide_set(True)
shore=[(-210,160),(-65,110),(55,75),(125,-35),(175,-220),(330,-420),(600,-600),(1080,-570),(1280,-260),(1180,180),(880,440),(500,620),(150,650),(-170,420)]
def inlake(x,y):
    inside=False;j=len(shore)-1
    for i,(xi,yi) in enumerate(shore):
        xj,yj=shore[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:inside=not inside
        j=i
    return inside
roadsx=[-130,-295,-470,-700,1450];roadsy=[-160,-330,-510,-730,830]
def road(x,y,margin=15):return any(abs(x-v)<margin for v in roadsx) or any(abs(y-v)<margin for v in roadsy)
occupied=[]
for o in s.objects:
    if o.type=='MESH' and any(o.name.startswith(p) for p in ['City_context_','Red_roof_neighbor','Red_roof_wing','Low_service_block']) and '_roof' not in o.name and '_band' not in o.name:
        occupied.append((o.location.x,o.location.y,abs(o.scale.x)/2,abs(o.scale.y)/2))
# Window shaders use world-position patterns in metres, so stories keep consistent scale.
facades=[]
for i,c in enumerate([(.52,.48,.39),(.64,.61,.52),(.39,.44,.44),(.68,.65,.58),(.30,.35,.36)]):
    m=material('City_facade_windows_'+str(i),c,.65)
    nt=m.node_tree;n=nt.nodes;l=nt.links;p=n.get('Principled BSDF');geom=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Position'],sep.inputs[0])
    def band(output,spacing,width):
        mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=1/spacing;l.new(output,mul.inputs[0])
        frac=n.new('ShaderNodeMath');frac.operation='FRACT';l.new(mul.outputs[0],frac.inputs[0])
        less=n.new('ShaderNodeMath');less.operation='LESS_THAN';less.inputs[1].default_value=width;l.new(frac.outputs[0],less.inputs[0]);return less.outputs[0]
    hz=band(sep.outputs['Z'],3.3,.54);x=band(sep.outputs['X'],3,.58);y=band(sep.outputs['Y'],3,.58)
    geomsep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Normal'],geomsep.inputs[0]);ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';l.new(geomsep.outputs['X'],ab.inputs[0])
    mix=n.new('ShaderNodeMixRGB');l.new(ab.outputs[0],mix.inputs[0]);l.new(x,mix.inputs[1]);l.new(y,mix.inputs[2])
    prod=n.new('ShaderNodeMath');prod.operation='MULTIPLY';l.new(hz,prod.inputs[0]);l.new(mix.outputs[0],prod.inputs[1])
    colors=n.new('ShaderNodeMixRGB');colors.inputs[1].default_value=(*c,1);colors.inputs[2].default_value=(.035,.065,.075,1);l.new(prod.outputs[0],colors.inputs[0]);l.new(colors.outputs[0],p.inputs['Base Color']);facades.append(m)
roof=material('Weathered_roof_concrete',(.28,.28,.25),.9);noise_finish(roof,3,.03,.65,.95)
terracotta=material('Terracotta roof tiles',(.28,.075,.035),.8);noise_finish(terracotta,9,.025,.65,.9)
plot=material('Urban plot paving',(.21,.20,.17),.9)
noise_finish(plot,2,.015,.7,.95)
metal=material('Roof_equipment',(.32,.36,.37),.4,.65)
for o in s.objects:
    if o.type=='MESH' and o.name.startswith('City_context_') and '_roof' not in o.name and '_band' not in o.name:
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=rng.choice(facades)
newbuildings=0
for attempt in range(10000):
    x=rng.uniform(-1400,1600);y=rng.uniform(-1400,1400);a=rng.uniform(8,19);b=rng.uniform(8,20)
    if math.hypot(x,y)<165 or road(x,y,max(a,b)+9):continue
    if any(inlake(x+dx,y+dy) for dx in [-a,0,a] for dy in [-b,0,b]):continue
    if any(abs(x-u)<a+c+3 and abs(y-v)<b+d+3 for u,v,c,d in occupied):continue
    h=rng.uniform(7,24)
    if math.hypot(x,y)>600 and rng.random()<.09:h=rng.uniform(35,100)
    box('Urban_building_plot',(x,y,-.03),(a*2+5,b*2+5,.04),plot)
    o=box('Infill_building_%04d'%newbuildings,(x,y,0),(a*2,b*2,h),rng.choice(facades))
    box('Infill_roof',(x,y,h),(a*2+.4,b*2+.4,.4),roof)
    if h<22 and rng.random()<.40:
        vs=[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,0,3),(a,0,3)]
        ob=mesh('Infill_pitched_roof',vs,[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)],terracotta,'Realism_City');ob.location=(x,y,h)
    else:
        box('Rooftop_service_room',(x+a*.25,y-b*.2,h+.4),(a*.55,b*.5,2.8),roof)
        box('Rooftop_HVAC',(x-a*.35,y+b*.25,h+.4),(2.4,3.5,1.4),metal)
    occupied.append((x,y,a,b));newbuildings+=1
    if newbuildings>=1800:break
for attempt in range(1400):
    x=rng.uniform(-1200,1500);y=rng.uniform(-1100,1200)
    if math.hypot(x,y)<85 or inlake(x,y) or road(x,y,12):continue
    if any(abs(x-u)<a+4 and abs(y-v)<b+4 for u,v,a,b in occupied):continue
    tree(x,y,rng.uniform(5,9),rng.uniform(3,5.5))
# Forecourt paving joints and street furniture, kept separate and editable.
seam=material('Paving joints',(.12,.13,.12),.85)
def curve(name,paths,r,mat):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0
    for path in paths:
        sp=d.splines.new('POLY');sp.points.add(len(path)-1)
        for p,co in zip(sp.points,path):p.co=(*co,1)
    d.materials.append(mat);o=bpy.data.objects.new(name,d);cols['Realism_Site'].objects.link(o);return o
paths=[]
for r in range(42,70,3):paths.append([(r*math.cos(i*math.tau/128),r*math.sin(i*math.tau/128),.065) for i in range(129)])
for i in range(96):
    a=i*math.tau/96;paths.append([(r*math.cos(a),r*math.sin(a),.065) for r in [40,69]])
curve('Forecourt_paving_joints',paths,.012,seam)
for i in range(30):
    a=i*math.tau/30;x=64*math.cos(a);y=64*math.sin(a)
    if y<-50 and abs(x)<18:continue
    box('Forecourt_bollard',(x,y,.08),(.18,.18,.85),metal,'Realism_Site')
for x in [-137,-123]:
    for y in range(-650,320,45):
        if inlake(x,y):continue
        box('Streetlight_pole',(x,y,0),(.14,.14,8),metal,'Realism_Site');box('Streetlight_head',(x,y,8),(.6,1.5,.12),metal,'Realism_Site')
# Restrained camera banking (retains editable original path and frame positions).
cam=s.camera;cam.data=cam.data.copy();cam.data.lens=22
if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=True
if hasattr(s.render,'motion_blur_shutter'):s.render.motion_blur_shutter=.3
cam.data.dof.use_dof=False
s.render.engine='CYCLES';s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except Exception:s.cycles.device='CPU'
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=4;s.cycles.volume_bounces=1
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=str(OUT/f'nelum_realism_{tag}_frame_')
s.frame_set(481)
ctrl=bpy.data.objects.new('REALISM_SETTINGS_PHOTO_ESTIMATES',None);cols['Realism_Site'].objects.link(ctrl)
ctrl['site_status']='Approximate geography and procedural building/tree assets; not surveyed.'
ctrl['haze_density']=.000035;ctrl['tree_variants']=6;ctrl['render_samples']=96;ctrl['glass_status']='Opaque coated reflective facade approximation; interiors not modeled.'
notes='Realism study: procedural facade materials, physical sky, water ripples, subtle atmosphere, shared compound trees, dense city infill, roof equipment, paving joints and street lights. Existing scene fully copied, original objects hidden only in new scene where replaced. All dimensions of new context are estimates. Crown topology retained pending measured drawings. Camera path retained; lens 22mm and shutter .3. No downloaded assets.'
t=bpy.data.texts.new('REALISM_README_'+tag);t.write(notes)
t=bpy.data.texts.new('nelum_realism_stage07.py');t.write(Path(__file__).read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'nelum_realism_{tag}.blend'))
(OUT/f'nelum_realism_{tag}_report.json').write_text(json.dumps({'scene':s.name,'source_scene':source.name,'added_buildings':newbuildings,'detailed_trees':treecount,'notes':notes},indent=2))
# Low-cost test frame before a full animation render.
s.render.resolution_x=1280;s.render.resolution_y=720;s.cycles.samples=64
if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=False
s.render.filepath=str(OUT/f'nelum_realism_{tag}_test.png')
bpy.ops.render.render(write_still=True)
print('REALISM_COMPLETE',tag)






