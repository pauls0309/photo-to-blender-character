# her in moments of the walk and the jog -> work/ue/anim_*.png
import json
OUT='@ROOT@/work/ue/'; # a capture does not make Unreal load full-size textures: ask for them
for t_ in unreal.EditorAssetLibrary.list_assets('/Game/Mars/Textures'): unreal.EditorAssetLibrary.load_asset(t_).set_force_mip_levels_to_be_resident(60.0)
await asyncio.sleep(3)
U=unreal; A=U.get_editor_subsystem(U.EditorActorSubsystem); W=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); m=next(x for x in A.get_all_level_actors() if x.get_actor_label()=='Mars'); m.set_is_temporarily_hidden_in_editor(True); r={}
q=A.spawn_actor_from_class(U.SceneCapture2D,U.Vector(0,0,0)); k=q.capture_component2d; k.set_editor_properties(dict(capture_source=U.SceneCaptureSource.SCS_FINAL_COLOR_LDR,capture_every_frame=False,capture_on_movement=False,always_persist_rendering_state=True,fov_angle=14)); f,t=U.Vector(330,470,100),U.Vector(0,0,86); q.set_actor_location_and_rotation(f,U.MathLibrary.find_look_at_rotation(f,t),False,False)
LE=U.get_editor_subsystem(U.LevelEditorSubsystem); live=LE.editor_get_viewport_realtime() if hasattr(LE,'editor_get_viewport_realtime') else False; LE.editor_set_viewport_realtime(True)          # the editor moves nothing while its view is paused
for n,u in(('MM_Idle',.3),('MF_Unarmed_Walk_Fwd',.0),('MF_Unarmed_Walk_Fwd',.25),('MF_Unarmed_Jog_Fwd',.0),('MF_Unarmed_Jog_Fwd',.3)):
    s=U.EditorAssetLibrary.load_asset('/Game/Mars/Anims/Mars_'+n); x=A.spawn_actor_from_class(U.SkeletalMeshActor,U.Vector(0,0,0)); c=x.skeletal_mesh_component; c.set_skinned_asset_and_update(U.EditorAssetLibrary.load_asset('/Game/Mars/SK_Mars')); c.set_update_animation_in_editor(True); c.override_animation_data(s,False,False,u*s.get_play_length(),0.0); await asyncio.sleep(.5)
    rt=U.RenderingLibrary.create_render_target2d(W,900,1300,U.TextureRenderTargetFormat.RTF_RGBA8_SRGB); k.set_editor_property('texture_target',rt)
    for _ in range(10): k.capture_scene(); await asyncio.sleep(.03)
    e='anim_%s_%02d'%(n.split('_')[-2 if 'Fwd' in n else -1],u*100); U.RenderingLibrary.export_render_target(W,rt,OUT,e+'.png'); p=lambda b:[round(x,1) for x in c.get_socket_location(b).to_tuple()]; r[e]=dict(head=p('head'),foot_l=p('foot_l'),foot_r=p('foot_r'),hand_l=p('hand_l')); A.destroy_actor(x)
A.destroy_actor(q); m.set_is_temporarily_hidden_in_editor(False); LE.editor_set_viewport_realtime(live); assert len({str(v) for v in r.values()})==len(r),'some moments are the same pose: the animation did not advance'
json.dumps(r)
