# the character mesh -> /Game/Mars/SK_Mars, with its materials.  After 1_materials.py
import json
D='/Game/Mars'; EAL=unreal.EditorAssetLibrary
p=unreal.InterchangeGenericAssetsPipeline(); p.material_pipeline.set_editor_property('import_materials',False); p.material_pipeline.texture_pipeline.set_editor_property('import_textures',False)
o=unreal.InterchangePipelineStackOverride(); o.add_pipeline(p)
t=unreal.AssetImportTask(); t.set_editor_properties(dict(filename=r'@ROOT@/work/game/SK_Mars.fbx',destination_path=D,destination_name='SK_Mars',automated=True,replace_existing=True,save=True,options=o)); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
await asyncio.sleep(1)
m=EAL.load_asset(D+'/SK_Mars'); k_=unreal.SkeletonModifier(); k_.set_skeletal_mesh(m); rs=k_.get_bone_transform('root',False).scale3d.x; assert abs(rs-1)<.01,'root bone scale is %s, animations will break'%rs
ms=m.get_editor_property('materials'); miss=[]
new=[]
for s in ms:
    n=str(s.get_editor_property('material_slot_name')); q=D+'/Materials/'+n
    if EAL.does_asset_exist(q): s.set_editor_property('material_interface',EAL.load_asset(q))
    else: miss.append(n)
    new.append(s)
m.set_editor_property('materials',new); EAL.save_loaded_asset(m); b=m.get_bounds(); sub=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
json.dumps(dict(assets=[str(x) for x in EAL.list_assets(D,recursive=False)],slots=len(new),missing=miss,height_cm=round(b.box_extent.z*2,1),verts=sub.get_num_verts(m,0)))
