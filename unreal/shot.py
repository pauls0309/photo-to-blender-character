# pictures of the open level -> work/ue/<name>.png.  Change SHOTS as needed: name, from, at, field of view
import json,os
OUT='@ROOT@/work/ue/'; os.makedirs(OUT,exist_ok=True)
SHOTS=[('front',(0,480,95),(0,0,84),14,1400,2200),('quarter',(275,393,95),(0,0,84),14,1400,2200),('back',(0,-480,95),(0,0,84),14,1400,2200),('face',(0,190,150),(0,0,149),13,1800,1800),('face34',(110,155,152),(0,0,149),14,1800,1800)]
# a capture does not make Unreal load full-size textures: ask for them
for t_ in unreal.EditorAssetLibrary.list_assets('/Game/Mars/Textures'): unreal.EditorAssetLibrary.load_asset(t_).set_force_mip_levels_to_be_resident(60.0)
await asyncio.sleep(3)
A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); r=[]
c=A.spawn_actor_from_class(unreal.SceneCapture2D,unreal.Vector(0,0,0)); k=c.capture_component2d; k.set_editor_properties(dict(capture_source=unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR if False else unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR,capture_every_frame=False,capture_on_movement=False,always_persist_rendering_state=True))
for n,f,t,fov,w,h in SHOTS:
    rt=unreal.RenderingLibrary.create_render_target2d(W,w,h,unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB); k.set_editor_property('texture_target',rt); k.set_editor_property('fov_angle',fov); f,t=unreal.Vector(*f),unreal.Vector(*t); c.set_actor_location_and_rotation(f,unreal.MathLibrary.find_look_at_rotation(f,t),False,False)
    for _ in range(12): k.capture_scene(); await asyncio.sleep(.03)
    unreal.RenderingLibrary.export_render_target(W,rt,OUT,n+'.png'); r.append(n)
A.destroy_actor(c); json.dumps(r)
