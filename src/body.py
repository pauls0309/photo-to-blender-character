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
for n,w in [('torso/measure-waist-circ-decr',.55),('torso/measure-shoulder-dist-decr',1.0),('neck/measure-neck-circ-decr',.25),('legs/upperlegs-height-incr',.12)]: t(n,w)
T.bake_targets(b); z=min((b.matrix_world@v.co).z for v in b.data.vertices if any(b.vertex_groups[g.group].name=='body' for g in v.groups)); 
for v in b.data.vertices: v.co.z-=z
b.name='Bone body'; r=H.add_builtin_rig(b,'default_no_toes'); r.name='Bone rig'

# the reference's stance: legs together, arms straighter and lower; made the rest pose so clothes are cut on it
from mathutils import Vector,Matrix
import math
bpy.context.view_layer.objects.active=r; SOLE=.035; TWIST=float(os.environ.get('TWIST','25'))
def aim(n,d,child):
    bpy.context.view_layer.update(); p=r.pose.bones[n]; h=r.matrix_world@p.head; e=r.matrix_world@r.pose.bones[child].head
    q=(e-h).normalized().rotation_difference(Vector(d).normalized()); m=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h); p.matrix=r.matrix_world.inverted()@m@r.matrix_world@p.matrix
def level(n):                                    # keep the feet as they were
    bpy.context.view_layer.update(); p=r.pose.bones[n]; h=p.head.copy(); rest=r.data.bones[n].matrix_local; m=rest.copy(); m.translation=h; p.matrix=m
for sd,g in(('L',1),('R',-1)):
    aim('upperleg01.'+sd,(-.006*g,-.02,-.80),'foot.'+sd); level('foot.'+sd)
    r.pose.bones['clavicle.'+sd].scale=(1,.86,1)
    r.pose.bones['upperarm01.'+sd].scale=(.99,.945,.99); r.pose.bones['wrist.'+sd].scale=(1.03,1.05,1.03)                     # the turnaround's arms are shorter and finer
    aim('upperarm01.'+sd,(math.sin(math.radians(32))*g,.02,-math.cos(math.radians(32))),'lowerarm01.'+sd); aim('lowerarm01.'+sd,(math.sin(math.radians(39))*g,-.13,-math.cos(math.radians(39))),'wrist.'+sd)
    bpy.context.view_layer.update(); p=r.pose.bones['wrist.'+sd]; ax=(r.pose.bones['finger3-1.'+sd].head-p.head).normalized(); h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(TWIST)*g,4,ax)@Matrix.Translation(-h)@p.matrix; aim('wrist.'+sd,ax+Vector((.10*g,0,0)),'finger3-1.'+sd)          # the back of the hand turned a little to the front, as in the turnaround
    bpy.context.view_layer.update(); hd=lambda n:r.matrix_world@r.pose.bones[n].head; mid=(hd('finger3-2.'+sd)-hd('finger3-1.'+sd)).normalized(); wr=(hd('finger3-1.'+sd)-hd('wrist.'+sd)).normalized(); across=(hd('finger2-1.'+sd)-hd('finger5-1.'+sd)).normalized(); palm=wr.cross(across)*g; palm=palm if palm.x*g<0 else -palm
    for i,(keep,c1,c2) in {2:(.30,.10,.20),3:(1.,.14,.26),4:(.30,.18,.32),5:(.30,.22,.38)}.items():        # fingers together and a little curled, as in the turnaround
        for a_,b_,cu in((1,2,c1),(2,3,c2)): d=(hd(f'finger{i}-{b_}.'+sd)-hd(f'finger{i}-{a_}.'+sd)).normalized(); aim(f'finger{i}-{a_}.'+sd,(d*keep+mid*(1-keep)+palm*cu if a_==1 else d+palm*cu),f'finger{i}-{b_}.'+sd)
    d=(hd('finger1-2.'+sd)-hd('finger1-1.'+sd)).normalized(); aim('finger1-1.'+sd,d*.85+wr*.30+palm*.05,'finger1-2.'+sd)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mk=[m for m in b.modifiers if m.type=='MASK']
for m in mk: m.show_viewport=False
dg=bpy.context.evaluated_depsgraph_get(); ev=b.evaluated_get(dg); co=[v.co.copy() for v in ev.data.vertices]
lo=min(co[i].z for i,v in enumerate(b.data.vertices) if any(b.vertex_groups[g.group].name=='body' for g in v.groups)); up=Vector((0,0,SOLE-lo))
for v,q in zip(b.data.vertices,co): v.co=q+up
# ---- the legs take the outline of the turnaround: row in bone2.png, inner and outer edge from the middle line (front panel), front and back edge (side panel)
LEG=np.array([(470,5,72,607,688),(486,6.5,70,608.5,686.5),(502,7.5,67,610.5,684.5),(518,9.5,63.5,614,681),(534,10.3,60,617.5,678),(550,11.3,57.8,622,676),(566,12.3,57,625,676.5),(582,15,57,629.5,678.5),(598,18,58.5,635,682.5),(615,18.5,60,638,687),(640,18.5,61.5,640.5,690.5),(665,19,61.5,643,690.5),(690,21,60,646.5,689),(710,23.5,57,648.5,686.5),(730,25.5,54,650.5,683.5),(760,27.5,51.5,654,683)],float)
hz=(854-LEG[:,0])*.002; hz,LEG=hz[::-1],LEG[::-1]; cxt,wxt=(LEG[:,1]+LEG[:,2])*.001,(LEG[:,2]-LEG[:,1])*.001+.0030; cyt,wyt=((LEG[:,3]+LEG[:,4])/2-673)*.002,(LEG[:,4]-LEG[:,3])*.001+.0020
C=np.array([v.co for v in b.data.vertices]); gn=[g.name for g in b.vertex_groups]; isb=np.array([any(gn[g.group]=='body' for g in v.groups) for v in b.data.vertices]); arm=np.array([sum(g.weight for g in v.groups if any(k in gn[g.group] for k in('arm','wrist','finger','metacarpal')))>.05 for v in b.data.vertices]); zs=np.linspace(.12,.80,60); own=[]
ed_=np.array([e.vertices[:] for e in b.data.edges]); okv=isb&~arm; ed_=ed_[okv[ed_].all(1)]
for z in zs: A_,B_=C[ed_[:,0]],C[ed_[:,1]]; m_=(A_[:,2]-z)*(B_[:,2]-z)<0; A_,B_=A_[m_],B_[m_]; q=A_+((z-A_[:,2])/(B_[:,2]-A_[:,2]))[:,None]*(B_-A_); q=q[q[:,0]>.002]; own.append((q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()))
own=np.array(own); own=np.array([np.convolve(np.pad(o,2,'edge'),np.ones(5)/5,'valid') for o in own.T]).T; sm=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def legfit(p):
    p=np.array(p,float); z=p[...,2]; s=np.where(p[...,0]>=0,1,-1); o=[np.interp(z,zs,own[:,i]) for i in range(4)]; cx,wx,cy,wy=(o[0]+o[1])/2,(o[1]-o[0])/2,(o[2]+o[3])/2,(o[3]-o[2])/2; k=sm(.90,.77,z); f=sm(.19,.13,z); q=p.copy(); tx,ty=np.interp(z,hz,cxt),np.interp(z,hz,cyt)
    X=np.abs(p[...,0]); sx,sy=np.interp(z,hz,wxt)/wx*(1-f)+f,np.interp(z,hz,wyt)/wy*(1-f)+f; tx=tx*(1-f)+(.0785-.0845+cx)*f; ty=ty*(1-f)+cy*f; q[...,0]=s*(X+k*(tx+(X-cx)*sx-X)); q[...,1]=p[...,1]+k*(ty+(p[...,1]-cy)*sy-p[...,1]); return q
low=~arm&(C[:,2]<.90)&(np.abs(C[:,0])<.24); C[low]=legfit(C[low])
for v,q in zip(b.data.vertices,C): v.co=q
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(); bpy.ops.object.mode_set(mode='EDIT')
for e in r.data.edit_bones:
    if not e.use_connect: e.head+=up
    e.tail+=up
for e in r.data.edit_bones:
    if any(k in e.name for k in('upperleg','lowerleg','foot','toe')) and e.head.z<.9:
        e.head=Vector(legfit(e.head))
        e.tail=Vector(legfit(e.tail))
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
