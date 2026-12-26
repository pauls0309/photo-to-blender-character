# idle, walk and jog of Unreal's mannequin, moved onto her -> /Game/Mars/Anims.  Needs the Third Person template's /Game/Characters/Mannequins
import json
U=unreal; EAL=U.EditorAssetLibrary; AT=U.AssetToolsHelpers.get_asset_tools(); D='/Game/Mars/Anims'; M='/Game/Characters/Mannequins/'; reg=U.AssetRegistryHelpers.get_asset_registry(); reg.scan_paths_synchronous(['/Game/Characters'],False)
def asset(n,cls,fac):
    p=D+'/'+n; return EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D,cls,fac)
new=not EAL.does_asset_exist(D+'/RTG_Mannequin_Mars')          # set up once, used again after that
src,tgt=EAL.load_asset(M+'Meshes/SKM_Quinn_Simple'),EAL.load_asset('/Game/Mars/SK_Mars'); a,b,r=asset('IK_Mannequin',U.IKRigDefinition,U.IKRigDefinitionFactory()),asset('IK_Mars',U.IKRigDefinition,U.IKRigDefinitionFactory()),asset('RTG_Mannequin_Mars',U.IKRetargeter,U.IKRetargetFactory())
g=U.IKRetargetBatchOperation.auto_generate_retarget_assets(src,tgt,a,b,r) if new else 'kept'; [EAL.save_loaded_asset(x) for x in(a,b,r)]
i=U.IKRetargetBatchOperationInputs(); i.set_editor_properties(dict(assets_to_retarget=[EAL.find_asset_data(M+'Anims/Unarmed/'+n) for n in('MM_Idle','Walk/MF_Unarmed_Walk_Fwd','Jog/MF_Unarmed_Jog_Fwd')],source_mesh=src,target_mesh=tgt,ik_retarget_asset=r,prefix='Mars_',target_path=D,include_referenced_assets=False,overwrite_existing_files=True))
o=U.IKRetargetBatchOperation.run_batch_retarget(i); out=[]
for x in o:
    s=x.get_asset(); EAL.save_loaded_asset(s); out.append((str(x.asset_name),round(s.get_play_length(),2),s.get_editor_property('skeleton').get_name()))
json.dumps(dict(setup=str(g)[:300],made=out))
