"""Procedural sky and distance/height-controlled mist, preserving the v022 file."""
import bpy,math,json
from pathlib import Path
O=Path(__file__).parent;s=bpy.context.scene
assert s.name=='Nelum_FPV_Extended_v022'
s.name='Nelum_Atmosphere_v024';s.use_fake_user=True
col=bpy.data.collections.new('Sky_Clouds_Mist_v024');s.collection.children.link(col)
ctrl=bpy.data.objects.new('ATMOSPHERE_ART_DIRECTION',None);col.objects.link(ctrl)
cfg={'clear_radius_m':110.0,'mist_full_radius_m':430.0,'mist_bottom_m':15.0,'mist_top_m':190.0,'ground_mist_density':.010,'distance_haze_density':.00006,'cloud_scale':3.2,'cloud_coverage_low':.50,'cloud_coverage_high':.67,'sky_strength':3.0,'sun_strength':4.2}
for k,v in cfg.items():ctrl[k]=v
ctrl['notes']='Art-directed weather, not measured local conditions. Radius/height/density controls update live. Distant procedural city intentionally softened.'
def drive(socket,key):
    d=socket.driver_add('default_value').driver;d.type='SCRIPTED';v=d.variables.new();v.name='p';v.type='SINGLE_PROP';v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]';d.expression='p'
def mathnode(n,l,op,a,b=None):
    x=n.new('ShaderNodeMath');x.operation=op
    for idx,val in enumerate([a,b]):
        if val is None:continue
        if isinstance(val,(int,float)):x.inputs[idx].default_value=val
        else:l.new(val,x.inputs[idx])
    return x.outputs[0]
def mapping(n,l,value,lo,hi,outlo=0,outhi=1):
    x=n.new('ShaderNodeMapRange');x.clamp=True;x.interpolation_type='SMOOTHERSTEP'
    l.new(value,x.inputs['Value']);x.inputs['From Min'].default_value=lo;x.inputs['From Max'].default_value=hi;x.inputs['To Min'].default_value=outlo;x.inputs['To Max'].default_value=outhi
    return x
# A single cloudy environment supplies a blue camera sky and coherent reflections.
w=bpy.data.worlds.new('Morning_blue_clouded_sky_v024');w.use_nodes=True;s.world=w
nt=w.node_tree;n=nt.nodes;l=nt.links;n.clear()
out=n.new('ShaderNodeOutputWorld');bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=cfg['sky_strength'];drive(bg.inputs['Strength'],'sky_strength');l.new(bg.outputs[0],out.inputs['Surface'])
coord=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(coord.outputs['Normal'],sep.inputs[0])
skyZ=mathnode(n,l,'MULTIPLY',sep.outputs['Z'],-1)
height=mapping(n,l,skyZ,0,.8)
sky=n.new('ShaderNodeMixRGB');sky.name='Horizon_to_zenith_blue';l.new(height.outputs[0],sky.inputs[0]);sky.inputs[1].default_value=(.48,.68,.92,1);sky.inputs[2].default_value=(.025,.15,.58,1)
stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1,1,1.7);l.new(coord.outputs['Normal'],stretch.inputs[0])
noise=n.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=cfg['cloud_scale'];drive(noise.inputs['Scale'],'cloud_scale');noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.68;l.new(stretch.outputs[0],noise.inputs['Vector'])
noise.inputs['W'].default_value=0;noise.inputs['W'].keyframe_insert(data_path='default_value',frame=1);noise.inputs['W'].default_value=.035;noise.inputs['W'].keyframe_insert(data_path='default_value',frame=1104)
cloud=mapping(n,l,noise.outputs['Fac'],cfg['cloud_coverage_low'],cfg['cloud_coverage_high']);drive(cloud.inputs['From Min'],'cloud_coverage_low');drive(cloud.inputs['From Max'],'cloud_coverage_high')
horizon=mapping(n,l,skyZ,.025,.20)
mask=mathnode(n,l,'MULTIPLY',cloud.outputs[0],horizon.outputs[0])
cloudshade=n.new('ShaderNodeMixRGB');l.new(noise.outputs['Fac'],cloudshade.inputs[0]);cloudshade.inputs[1].default_value=(.58,.67,.78,1);cloudshade.inputs[2].default_value=(1.0,.99,.95,1)
mix=n.new('ShaderNodeMixRGB');mix.name='Broken_clouds';l.new(mask,mix.inputs[0]);l.new(sky.outputs[0],mix.inputs[1]);l.new(cloudshade.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bg.inputs['Color'])
# Preserve earlier atmosphere objects, disabling them only in this new saved edition.
for o in s.objects:
    if o.name.startswith('Atmosphere_adjustable_density'):o.hide_render=True;o.hide_set(True)
    if o.type=='LIGHT' and o.name.startswith('Animation_daylight_sun'):
        o.data=o.data.copy();o.data.energy=cfg['sun_strength'];o.data.color=(1,.90,.77);o.data.angle=math.radians(1.2)
        o.rotation_euler=(math.radians(60),0,math.radians(125))
        d=o.data.driver_add('energy').driver;v=d.variables.new();v.name='p';v.targets[0].id=ctrl;v.targets[0].data_path='["sun_strength"]';d.expression='p'
# One bounded volume, with analytic clear zone, height taper and coarse turbulent banks.
m=bpy.data.materials.new('Layered_distance_mist_v024');m.use_nodes=True;nt=m.node_tree;n=nt.nodes;l=nt.links;n.clear()
out=n.new('ShaderNodeOutputMaterial');vol=n.new('ShaderNodeVolumeScatter');vol.inputs['Color'].default_value=(.76,.85,.96,1);vol.inputs['Anisotropy'].default_value=.28;l.new(vol.outputs[0],out.inputs['Volume'])
geom=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Position'],sep.inputs[0])
xy=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs['X'],xy.inputs['X']);l.new(sep.outputs['Y'],xy.inputs['Y'])
length=n.new('ShaderNodeVectorMath');length.operation='LENGTH';l.new(xy.outputs[0],length.inputs[0])
rad=mapping(n,l,length.outputs['Value'],cfg['clear_radius_m'],cfg['mist_full_radius_m']);drive(rad.inputs['From Min'],'clear_radius_m');drive(rad.inputs['From Max'],'mist_full_radius_m')
alt=mapping(n,l,sep.outputs['Z'],cfg['mist_bottom_m'],cfg['mist_top_m'],1,0);drive(alt.inputs['From Min'],'mist_bottom_m');drive(alt.inputs['From Max'],'mist_top_m')
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.008;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.6;l.new(geom.outputs['Position'],noise.inputs['Vector'])
banks=mapping(n,l,noise.outputs['Fac'],.25,.75,.35,1.3)
g=n.new('ShaderNodeValue');g.name='Ground_mist_density';g.outputs[0].default_value=cfg['ground_mist_density'];drive(g.outputs[0],'ground_mist_density')
h=n.new('ShaderNodeValue');h.name='Aerial_haze_density';h.outputs[0].default_value=cfg['distance_haze_density'];drive(h.outputs[0],'distance_haze_density')
den=mathnode(n,l,'MULTIPLY',banks.outputs[0],alt.outputs[0]);den=mathnode(n,l,'MULTIPLY',den,g.outputs[0]);hazeheight=mapping(n,l,sep.outputs['Z'],150,600,1,0);hz=mathnode(n,l,'MULTIPLY',h.outputs[0],hazeheight.outputs[0]);den=mathnode(n,l,'ADD',den,hz);den=mathnode(n,l,'MULTIPLY',den,rad.outputs[0]);l.new(den,vol.inputs['Density'])
vs=[(x,y,z) for z in [-3,1200] for y in [-4000,4000] for x in [-4000,4000]]
fs=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
d=bpy.data.meshes.new('Mist_volume_bounds');d.from_pydata(vs,[],fs);d.materials.append(m)
o=bpy.data.objects.new('Layered_mist_VOLUME',d);col.objects.link(o);o.display_type='WIRE';o.hide_set(True)
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.use_raytracing=True
s.eevee.volumetric_samples=48;s.eevee.volumetric_tile_size='8';s.eevee.use_volumetric_shadows=True;s.eevee.volumetric_shadow_samples=16
s.eevee.use_volume_custom_range=True;s.eevee.volumetric_start=.5;s.eevee.volumetric_end=3500
s.view_settings.view_transform='AgX';s.view_settings.exposure=-1.35
s.frame_set(481);s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
t=bpy.data.texts.new('ATMOSPHERE_v024_README');t.write(json.dumps(cfg,indent=2)+'\nAll 1104 camera frames preserved. Procedural world clouds drift subtly. Distance mist intentionally conceals unfinished context. Previous files preserved.')
t=bpy.data.texts.new('atmosphere_v024.py');t.write(Path(__file__).read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(O/'nelum_atmosphere_v024.blend'))
(O/'nelum_atmosphere_v024_settings.json').write_text(json.dumps(cfg,indent=2))
# Cheap still tests only; saved scene retains full output resolution.
s.render.resolution_x=960;s.render.resolution_y=540;s.eevee.taa_render_samples=24;s.render.use_motion_blur=False
for f in [145,481,720,1104]:
    s.frame_set(f);s.render.filepath=str(O/f'atmosphere_v024_test_{f:04d}.png');bpy.ops.render.render(write_still=True,scene=s.name)
print('ATMOSPHERE_TESTS_COMPLETE',flush=True)
