# a small lit studio with her in it -> /Game/Mars/L_Mars
import json
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EAL=unreal.EditorAssetLibrary; V=unreal.Vector; R=unreal.Rotator; p='/Game/Mars/L_Mars'
(L.load_level if EAL.does_asset_exist(p) else L.new_level)(p)
for a in A.get_all_level_actors():
    if a.actor_has_tag('MarsStage'): A.destroy_actor(a)
def put(c,name,loc,rot=(0,0,0)):
    a=A.spawn_actor_from_class(c,V(*loc),R(roll=rot[2],pitch=rot[0],yaw=rot[1])); a.set_actor_label(name); a.set_editor_property('tags',['MarsStage']); return a
def look(f,t): return unreal.MathLibrary.find_look_at_rotation(V(*f),V(*t))
m=put(unreal.SkeletalMeshActor,'Mars',(0,0,0)); m.skeletal_mesh_component.set_skinned_asset_and_update(EAL.load_asset('/Game/Mars/SK_Mars'))
f=put(unreal.StaticMeshActor,'Floor',(0,0,0)); f.static_mesh_component.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Plane')); f.set_actor_scale3d(V(40,40,1))
mp='/Game/Mars/Materials/M_Stage'
if not EAL.does_asset_exist(mp):
    s=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Stage','/Game/Mars/Materials',unreal.Material,unreal.MaterialFactoryNew()); M=unreal.MaterialEditingLibrary; e=M.create_material_expression(s,unreal.MaterialExpressionConstant3Vector); e.set_editor_property('constant',unreal.LinearColor(.42,.43,.46,1)); M.connect_material_property(e,'',unreal.MaterialProperty.MP_BASE_COLOR); e=M.create_material_expression(s,unreal.MaterialExpressionConstant); e.set_editor_property('r',.85); M.connect_material_property(e,'',unreal.MaterialProperty.MP_ROUGHNESS); M.recompile_material(s); EAL.save_loaded_asset(s)
f.static_mesh_component.set_material(0,EAL.load_asset(mp))
W_=EAL.load_asset(mp); W_.set_editor_property('two_sided',True); unreal.MaterialEditingLibrary.recompile_material(W_); EAL.save_loaded_asset(W_)
for i,(x,y,yaw) in enumerate(((0,-750,0),(0,750,180),(-750,0,90),(750,0,-90))):
    b=put(unreal.StaticMeshActor,'Wall %d'%i,(x,y,300),(0,yaw,90)); b.static_mesh_component.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Plane')); b.set_actor_scale3d(V(15.2,12,1)); b.static_mesh_component.set_material(0,W_)
def light(n,loc,power,size,col=(1,1,1)):
    a=put(unreal.RectLight,n,loc); a.set_actor_rotation(look(loc,(0,0,110)),False); c=a.rect_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_properties(dict(intensity_units=unreal.LightUnits.CANDELAS,attenuation_radius=1500,source_width=size,source_height=size,light_color=unreal.LinearColor(*col,1).to_rgbe() if False else unreal.Color(int(255*col[2]),int(255*col[1]),int(255*col[0]),255))); c.set_intensity(power)
# she faces +Y in Unreal after the axis change; the lights stand on that side
bone=m.skeletal_mesh_component.get_socket_location('head'); FY=1
light('Key',(-180*FY,260*FY,260),70,120,(1,.97,.93)); light('Fill',(240*FY,200*FY,150),22,200,(.93,.96,1)); light('Rim left',(190,-200*FY,230),30,90); light('Rim right',(-200,-190*FY,200),24,90)
s=put(unreal.SkyLight,'Sky',(0,0,300)); c=s.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_properties(dict(source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=EAL.load_asset('/Engine/EngineResources/GrayLightTextureCube') or EAL.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'),intensity=.38,lower_hemisphere_is_black=False))
w=put(unreal.PostProcessVolume,'Look',(0,0,0)); w.set_editor_property('unbound',True); q=w.get_editor_property('settings'); q.set_editor_properties(dict(override_auto_exposure_method=True,auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=-2.75,override_vignette_intensity=True,vignette_intensity=0.0,override_bloom_intensity=True,bloom_intensity=.2)); w.set_editor_property('settings',q)
L.save_current_level(); json.dumps(dict(head=str(bone),sky=str(c.get_editor_property('cubemap'))))
