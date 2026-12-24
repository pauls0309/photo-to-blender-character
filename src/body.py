"""MakeHuman (CC0) body, rigged, to work/body.blend.   bash run.sh "" body"""
import bpy,sys,os,importlib,shutil,numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
MOD=next(k for k in bpy.context.preferences.addons.keys() if k.endswith('.mpfb')); M=MOD+'.services.'                # user_default or blender_org, however MPFB was installed
H=importlib.import_module(M+'humanservice').HumanService; T=importlib.import_module(M+'targetservice').TargetService
mac=T.get_default_macro_info_dict(); mac.update(gender=0.0,age=.52,muscle=.5,weight=.36,height=.46,proportions=.9,cupsize=.42,firmness=.6); mac['race']=dict(asian=.15,caucasian=.85,african=0.)
b=H.create_human(macro_detail_dict=mac,feet_on_ground=True)
D=os.path.dirname(sys.modules[M+'targetservice'].__file__)+'/../data/targets/'
def t(n,w): T.load_target(b,D+n+'.target.gz',weight=w)
for n,w in [('torso/measure-waist-circ-decr',.55),('torso/measure-shoulder-dist-decr',.25),('neck/measure-neck-circ-decr',.25),('legs/upperlegs-height-incr',.12)]: t(n,w)
T.bake_targets(b); z=min((b.matrix_world@v.co).z for v in b.data.vertices if any(b.vertex_groups[g.group].name=='body' for g in v.groups)); 
for v in b.data.vertices: v.co.z-=z
b.name='Bone body'; r=H.add_builtin_rig(b,'default_no_toes'); r.name='Bone rig'

# the reference's stance: legs together, arms straighter and lower; made the rest pose so clothes are cut on it
from mathutils import Vector,Matrix
import math
bpy.context.view_layer.objects.active=r; SOLE=.035
def aim(n,d,child):
    bpy.context.view_layer.update(); p=r.pose.bones[n]; h=r.matrix_world@p.head; e=r.matrix_world@r.pose.bones[child].head
    q=(e-h).normalized().rotation_difference(Vector(d).normalized()); m=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h); p.matrix=r.matrix_world.inverted()@m@r.matrix_world@p.matrix
def level(n):                                    # keep the feet as they were
    bpy.context.view_layer.update(); p=r.pose.bones[n]; h=p.head.copy(); rest=r.data.bones[n].matrix_local; m=rest.copy(); m.translation=h; p.matrix=m
for sd,g in(('L',1),('R',-1)):
    aim('upperleg01.'+sd,(-.006*g,-.02,-.80),'foot.'+sd); level('foot.'+sd)
    aim('upperarm01.'+sd,(math.sin(math.radians(35))*g,.02,-math.cos(math.radians(35))),'lowerarm01.'+sd); aim('lowerarm01.'+sd,(math.sin(math.radians(30))*g,-.16,-math.cos(math.radians(30))),'wrist.'+sd)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mk=[m for m in b.modifiers if m.type=='MASK']
for m in mk: m.show_viewport=False
dg=bpy.context.evaluated_depsgraph_get(); ev=b.evaluated_get(dg); co=[v.co.copy() for v in ev.data.vertices]
lo=min(co[i].z for i,v in enumerate(b.data.vertices) if any(b.vertex_groups[g.group].name=='body' for g in v.groups)); up=Vector((0,0,SOLE-lo))
for v,q in zip(b.data.vertices,co): v.co=q+up
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(); bpy.ops.object.mode_set(mode='EDIT')
for e in r.data.edit_bones:
    if not e.use_connect: e.head+=up
    e.tail+=up
bpy.ops.object.mode_set(mode='OBJECT')
for m in mk: m.show_viewport=True
c=np.array([v.co for v in b.data.vertices]); body=np.array([any(b.vertex_groups[g.group].name=='body' for g in v.groups) for v in b.data.vertices]); B=c[body]
print('BODY height',B[:,2].max().round(3),'verts',len(c),'groups',[g.name for g in b.vertex_groups if g.name.startswith('helper')])
core=B[np.abs(B[:,0])<.2]
for h in np.arange(.06,1.5,.06):
    s=B[np.abs(B[:,2]-h)<.03]; l=s[(s[:,0]>0)]; k=s[np.abs(s[:,0])<.21]; print('z %.2f x %.3f..%.3f torso-x %.3f y %.3f..%.3f'%(h,l[:,0].min(),l[:,0].max(),k[:,0].max(),k[:,1].min(),k[:,1].max()))
for n in('head','neck01','neck02','neck03','shoulder01.L','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L'):
    q=r.data.bones.get(n); print('BONE',n,q and tuple(round(x,3) for x in q.head_local))
bpy.ops.wm.save_as_mainfile(filepath=P+'/work/body.blend')
skin=bpy.utils.extension_path_user(MOD,path='data/skins/young_caucasian_female')+'/young_lightskinned_female_diffuse.png'      # arms and legs wear this CC0 picture; from the MakeHuman system assets pack
os.makedirs(P+'/tex',exist_ok=True); print('BODY skin picture',os.path.exists(skin)); shutil.copyfile(skin,P+'/tex/body_src.png')
