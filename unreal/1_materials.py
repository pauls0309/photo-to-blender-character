# textures and materials -> /Game/Mars.  python -X utf8 unreal/ue_py.py unreal/1_materials.py
import json,glob,os
SRC=r'@ROOT@/work/game'; D='/Game/Mars'; EAL=unreal.EditorAssetLibrary; MEL=unreal.MaterialEditingLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools(); log=[]
ts=[]
for f in sorted(glob.glob(SRC+'/T_*.png')):
    t=unreal.AssetImportTask(); t.set_editor_properties(dict(filename=f,destination_path=D+'/Textures',destination_name=os.path.basename(f)[:-4],automated=True,replace_existing=True,save=False)); ts.append(t)
AT.import_asset_tasks(ts); TX={}
for t in ts:
    n=t.get_editor_property('destination_name'); a=EAL.load_asset(D+'/Textures/'+n); TX[n]=a
    if n.endswith('_N'): a.set_editor_properties(dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP))
    elif n.endswith(('_M','_R')): a.set_editor_properties(dict(srgb=False,compression_settings=unreal.TextureCompressionSettings.TC_MASKS))
    EAL.save_loaded_asset(a)
mats=json.load(open(SRC+'/mats.json')); MP=unreal.MaterialProperty; U=unreal
class G:
    def __init__(s,name,**k):
        p=D+'/Materials/'+name
        if EAL.does_asset_exist(p): s.m=EAL.load_asset(p); MEL.delete_all_material_expressions(s.m)
        else: s.m=AT.create_asset(name,D+'/Materials',U.Material,U.MaterialFactoryNew())
        s.m.set_editor_properties(k); s.y=0
    def n(s,c,**k):
        s.y+=120; e=MEL.create_material_expression(s.m,c,-900,s.y)
        for a,b in k.items(): e.set_editor_property(a,b)
        return e
    def c(s,a,b,pin,out=''): MEL.connect_material_expressions(a,out,b,pin); return b
    def two(s,cls,a,b,ao='',bo='',**k): e=s.n(cls,**k); s.c(a,e,'A',ao); s.c(b,e,'B',bo); return e
    def par(s,n,v): return s.n(U.MaterialExpressionScalarParameter,parameter_name=n,default_value=v)
    def vec(s,n,v): return s.n(U.MaterialExpressionVectorParameter,parameter_name=n,default_value=U.LinearColor(*v,1))
    def tex(s,n,t,uv=None,normal=False,mask=False):
        e=s.n(U.MaterialExpressionTextureSampleParameter2D,parameter_name=n,texture=TX[t],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else U.MaterialSamplerType.SAMPLERTYPE_MASKS if mask else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if uv: s.c(uv,e,'UVs')
        return e
    def out(s,e,p,o=''): 
        if not MEL.connect_material_property(e,o,p): log.append(('no link',s.m.get_name(),str(p)))
    def done(s): MEL.recompile_material(s.m); EAL.save_loaded_asset(s.m); return s.m
MU=U.MaterialExpressionMultiply; LE=U.MaterialExpressionLinearInterpolate
def cloth(name,lace):
    g=G(name,two_sided=True,used_with_skeletal_mesh=True,blend_mode=U.BlendMode.BLEND_MASKED if lace else U.BlendMode.BLEND_OPAQUE,opacity_mask_clip_value=.33)
    uv=g.n(U.MaterialExpressionTextureCoordinate); sc=g.n(U.MaterialExpressionAppendVector); g.c(g.par('ScaleU',1),sc,'A'); g.c(g.par('ScaleV',1),sc,'B'); uv=g.two(MU,uv,sc)
    k=g.tex('Mask','T_lace_M' if lace else 'T_weave_M',uv,mask=True); n=g.tex('Normal','T_lace_N' if lace else 'T_weave_N',uv,normal=True); l=g.n(LE); g.c(g.par('Low',1),l,'A'); g.c(g.par('High',1),l,'B'); g.c(k,l,'Alpha','R'); g.out(g.two(MU,g.vec('Base',(.5,.5,.5)),l),MP.MP_BASE_COLOR)
    f=g.n(LE,const_b=1.0); g.c(n,f,'A','RGB'); fl=g.n(U.MaterialExpressionConstant3Vector,constant=U.LinearColor(0,0,1,1)); g.c(fl,f,'B'); g.c(g.par('NormalFlatness',0),f,'Alpha'); g.out(f,MP.MP_NORMAL)
    g.out(g.par('Roughness',.7),MP.MP_ROUGHNESS); g.out(g.par('Specular',.4),MP.MP_SPECULAR); g.out(g.par('Metallic',0),MP.MP_METALLIC)
    if lace: g.out(k,MP.MP_OPACITY_MASK,'G')
    return g.done()
CL,LA=cloth('M_Mars_Cloth',False),cloth('M_Mars_Lace',True)
def skin(name,face):
    g=G(name,used_with_skeletal_mesh=True,shading_model=U.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
    t=g.tex('BaseColor','T_face_BC' if face else 'T_body_BC'); g.out(g.two(MU,t,g.vec('Tint',(1.0,.90,.84)),'RGB'),MP.MP_BASE_COLOR); g.out(g.par('Subsurface',.12),MP.MP_OPACITY)
    if face:
        r=g.tex('Rough','T_face_R',mask=True); g.out(r,MP.MP_ROUGHNESS,'R'); s=g.n(U.MaterialExpressionSmoothStep,const_min=.60,const_max=.75); g.c(r,s,'Value','R'); l=g.n(LE,const_a=.42,const_b=.05); g.c(s,l,'Alpha'); g.out(l,MP.MP_SPECULAR); g.out(g.tex('Normal','T_face_hgt_N',normal=True),MP.MP_NORMAL,'RGB')
    else: g.out(g.par('Roughness',.5),MP.MP_ROUGHNESS); g.out(g.par('Specular',.42),MP.MP_SPECULAR)
    return g.done()
SF,SB=skin('M_Mars_Face',True),skin('M_Mars_Body',False)
g=G('M_Mars_Eye',used_with_skeletal_mesh=True,shading_model=U.MaterialShadingModel.MSM_CLEAR_COAT); g.out(g.tex('Iris','T_iris_BC'),MP.MP_BASE_COLOR,'RGB'); g.out(g.par('Roughness',.25),MP.MP_ROUGHNESS); g.out(g.par('Coat',1),MP.MP_CUSTOM_DATA0); g.out(g.par('CoatRoughness',.03),MP.MP_CUSTOM_DATA1); EY=g.done()
g=G('M_Mars_Hair',two_sided=True,used_with_skeletal_mesh=True,blend_mode=U.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.33,shading_model=U.MaterialShadingModel.MSM_HAIR,dithered_lod_transition=True)
v=g.n(U.MaterialExpressionVertexColor); k=g.tex('Hair','T_hair_M',mask=True); sq=g.two(MU,v,v); br=g.two(MU,k,g.par('Brightness',1.0),'R'); g.out(g.two(MU,sq,br),MP.MP_BASE_COLOR); g.out(k,MP.MP_OPACITY_MASK,'G'); g.out(g.par('Roughness',.42),MP.MP_ROUGHNESS); g.out(g.par('Specular',.15),MP.MP_SPECULAR); g.out(g.par('Scatter',.35),MP.MP_METALLIC); g.out(g.n(U.MaterialExpressionConstant3Vector,constant=U.LinearColor(0,-1,0,1)),MP.MP_NORMAL); HA=g.done()
par=dict(MI_Skin_face=SF,MI_Skin_body=SB,MI_Eye=EY,MI_Hair=HA)
for n,d in mats.items():
    p=D+'/Materials/'+n; m=EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n,D+'/Materials',U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(m,par.get(n) or (LA if d['lace'] else CL)); S=lambda k,x:MEL.set_material_instance_scalar_parameter_value(m,k,x)
    if n=='MI_Skin_body': MEL.set_material_instance_vector_parameter_value(m,'Tint',U.LinearColor(d['base'][0],d['base'][1]*.90,d['base'][2]*.84,1))
    if n not in par:
        MEL.set_material_instance_vector_parameter_value(m,'Base',U.LinearColor(*[x*(.55 if max(d['base'])<.1 else 1) for x in d['base']],1)); S('Roughness',max(.12,d['rough'])); S('Specular',d['spec']); S('Metallic',d['metal']); S('Low',d['low']); S('High',d['high']); S('ScaleU',d['scale'][0]); S('ScaleV',d['scale'][1])
        if d['tex']: MEL.set_material_instance_texture_parameter_value(m,'Mask',TX['T_%s_M'%d['tex']]); MEL.set_material_instance_texture_parameter_value(m,'Normal',TX['T_%s_N'%d['tex']])
        else: S('NormalFlatness',1); S('Low',1); S('High',1)
    MEL.update_material_instance(m); EAL.save_loaded_asset(m)
json.dumps(dict(textures=len(TX),materials=len(mats),log=log))
