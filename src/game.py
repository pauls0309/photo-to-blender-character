"""Mars as one light, rigged mesh for Unreal -> work/game/SK_Mars.fbx, work/game/mats.json, work/game/game.blend.   run.sh work/full.blend game
The rig is MPFB's game_engine rig, whose bones have the names of Unreal's mannequin; it lands on the same joints. Clothes are thinned, hair becomes cards (flat strips), and every point is weighted anew."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *; import importlib,json,re
from mathutils.kdtree import KDTree
O=P+'/work/game/'; os.makedirs(O,exist_ok=True); rng=np.random.default_rng(3)
# ---- the rig, put on the untouched body, and that body's weights
with bpy.data.libraries.load(P+'/work/body.blend',link=False) as(a,b): b.objects=['Bone body']
body=b.objects[0]; bpy.context.scene.collection.objects.link(body); bpy.context.view_layer.update()
MOD=next(k for k in bpy.context.preferences.addons.keys() if k.endswith('.mpfb')); H=importlib.import_module(MOD+'.services.humanservice').HumanService; rig=H.add_builtin_rig(body,'game_engine'); names=[x.name for x in rig.data.bones]; ix={g.index:names.index(g.name) for g in body.vertex_groups if g.name in names}; bg=body.vertex_groups['body'].index
V=np.array([v.co for v in body.data.vertices]); W=np.zeros((len(V),len(names))); ok=np.zeros(len(V),bool)
for i,v in enumerate(body.data.vertices):
    for g in v.groups:
        if g.group in ix: W[i,ix[g.group]]=g.weight
        if g.group==bg: ok[i]=True
ok&=W.sum(1)>.01; ib=np.where(ok)[0]; tree=KDTree(len(ib)); [tree.insert(V[i],int(i)) for i in ib]; tree.balance(); I=names.index; print('GAME bones',len(names),'body points',len(ib))
def near(p,k=6):
    R=np.zeros((len(p),len(names)))
    for i,x in enumerate(p):
        for _,j,d in tree.find_n(x,k): R[i]+=W[j]/(d+.004)
    return R
def one(p,n): R=np.zeros((len(p),len(names))); R[:,I(n)]=1; return R
def two(a,b,k): return a*(1-k[:,None])+b*k[:,None]
def weights(nm,col,p):
    if col=='Head' and nm!='Face' or col=='Hair' or nm.startswith(('Headdress','Bow ')): return one(p,'head')
    if nm=='Face': return two(one(p,'neck_01'),one(p,'head'),ss(1.385,1.435,p[:,2]))
    if nm.startswith('Boot'): s='_l' if p[:,0].mean()>0 else '_r'; return one(p,'foot'+s) if any(k in nm for k in('sole','lugs','heel core','welt','toe')) else two(one(p,'foot'+s),one(p,'calf'+s),ss(.105,.155,p[:,2]))
    if nm.startswith('Skirt'): return two(one(p,'pelvis'),two(one(p,'thigh_r'),one(p,'thigh_l'),ss(-.06,.06,p[:,0])),.10+.42*ss(.98,.78,p[:,2]))
    return near(p)
KEEP=[('Skirt lining',.06),('Skirt tier',.22),('Skirt frill edge',.12),('Skirt frill',.24),('Sock frill lining',.10),('Sock frill cord',.12),('Sock frill',.17),('Sock',.45),('Headdress ribbon stitching',.10),('Headdress ribbon',.18),('Headdress lace',.24),('Bow tail lace cord',.3),('Bow',.55),('Brow',.20),('Lower lashes',.45),('Upper lashes',.55),('Teeth',.4),('Gums',.35),('Tongue',.35),('Scalp',.6),('Blouse hem',.4),('Blouse',.40),('Sleeve',.55),('Collar',.45),('Jabot',.42),('Placket stitching',.15),('Placket',.45),('Seam',.25),('Cuff stitching',.15),('Button',.6),('Boot upper',.50),('Boot eyelet',.30),('Boot',.40)]
def clean(n): return 'MI_'+re.sub('[^A-Za-z0-9]+','_',n).strip('_')
def material(m):                                                       # what Unreal needs to know, read off the Blender material
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; g=lambda k:b.inputs[k].default_value; d=dict(blender=m.name,base=list(g('Base Color'))[:3],rough=g('Roughness'),spec=g('Specular IOR Level'),metal=g('Metallic'),coat=g('Coat Weight'),tex=None,scale=[1,1],low=1.,high=1.)
    im=[n for n in nt.nodes if n.type=='TEX_IMAGE']; d['tex']=im[0].image.name.split('.')[0] if im else None; mp=[n for n in nt.nodes if n.type=='MAPPING']; d['scale']=list(mp[0].inputs['Scale'].default_value)[:2] if mp else [1,1]; mx=[n for n in nt.nodes if n.type=='MIX']
    if mx and mx[0].blend_type=='MIX': lo,hi=[np.array(mx[0].inputs[k].default_value)[:3] for k in(6,7)]; base=np.maximum(np.array(d['base']),1e-4); d['low'],d['high']=float((lo/base).mean()),float((hi/base).mean())
    if mx and mx[0].blend_type=='MULTIPLY': d['base']=list(mx[0].inputs[7].default_value)[:3]
    d['lace']=bool(b.inputs['Alpha'].is_linked); return d
# ---- every piece: modifiers off, thinned, weighted
mats={}; parts=[]; src=[(o,c.name) for c in bpy.data.collections if c.name in('Outfit','Head','Hair') for o in c.objects if o.type=='MESH']+[(bpy.data.objects['Skin, arms and legs'],'Body')]; tot={}
for o,col in src:
    o.vertex_groups.clear(); mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw; o.modifiers.clear()
    if o.data.users>1: o.data=o.data.copy()
    r=next((k for n,k in KEEP if o.name.startswith(n)),1.) if col!='Body' else 1.; n0=sum(len(p.vertices)-2 for p in o.data.polygons)
    if r<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=r
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(mw); me.name=o.name
    while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers[0].name='UVMap'
    for a in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[a])
    bm=me.materials[0]; k=clean(bm.name.split('.')[0]); mats.setdefault(k,material(bm)); gm=bpy.data.materials.get(k) or bpy.data.materials.new(k); me.materials.clear(); me.materials.append(gm); q=bpy.data.objects.new('G '+o.name,me); bpy.context.scene.collection.objects.link(q); p=np.array([v.co for v in me.vertices]); parts.append((q,weights(o.name,col,p))); n1=sum(len(f.vertices)-2 for f in me.polygons); t=tot.setdefault(k,[0,0]); t[0]+=n0; t[1]+=n1
for k,(a,b_) in sorted(tot.items(),key=lambda x:-x[1][1]): print('GAME',k,a,'->',b_)
# ---- hair cards from the same guides the strands were grown on
d=np.load(P+'/work/hairguides.npz'); EYE=np.load(P+'/work/head/head.npz')['eye']; G=d['g']; M=G.shape[1]; u=np.linspace(0,1,M); K=12; su=np.linspace(0,1,K)**.9; DARK=np.array([.0150,.0098,.0098]); WARM=np.array([.062,.020,.019]); RED=np.array([.150,.0040,.0085]); vs=[];fs=[];uv=[];cs=[];ns=[]
for i,g in enumerate(G):
    T=unit(np.gradient(g,axis=0)); ax=np.stack([0*u,np.full(M,-.02),np.minimum(g[:,2],EYE[2]+.03)],1); out=unit(g-ax); N=unit(out-T*(out*T).sum(1,keepdims=True)); B=np.cross(T,N); w=d['w'][i]*(.55+.75*np.sin(np.pi*np.clip(u*1.05+.12,0,1))**.8)*(1-np.clip((u-.42)/.58,0,1)**1.4*.62); big=d['w'][i]>.0095
    for lay in range(2 if big else 1):
        var=rng.integers(0,6) if big else rng.integers(5,8); tw=np.radians(rng.uniform(-14,14) if lay==0 else rng.choice([-1,1])*rng.uniform(24,42)); sd=B*np.cos(tw)+N*np.sin(tw); up=N*np.cos(tw)-B*np.sin(tw); wd=w*(1.22 if lay==0 else 1.0); c=g-N*(.0030 if lay else 0.); fl=rng.random()<.5; b0=len(vs)
        for r_ in range(K):
            at=lambda A:np.array([np.interp(su[r_],u,A[:,k]) for k in range(3)]); cc,ss_,uu,nn=at(c),at(sd),at(up),unit(at(N)); hw=np.interp(su[r_],u,wd)*.5; o_=unit(cc-np.array([0,-.02,min(cc[2],EYE[2])]))
            for j,x in enumerate((-1,0,1)): vs.append(cc+ss_*hw*x+uu*hw*(.30 if x==0 else -.18)); ns.append(unit(.65*unit(nn*.6+o_*.4)+.35*ss_*x)); t_=(x+1)/2; t_=1-t_ if fl else t_; uv.append(((var+.02+.96*t_)/8,1-su[r_]*.995)); z=vs[-1][2]; kz=float(ss(1.455,1.362,z)); tp=float(ss(.62,1,su[r_]))*.34*(1-kz)*.7; cl=(DARK*(1-tp)+WARM*tp)*(1-kz)+RED*kz*(.62+.38*float(ss(1.44,1.35,z))); cs.append(np.clip(cl,0,1)**.5)
        fs+=[(b0+r_*3+j,b0+r_*3+3+j,b0+r_*3+4+j,b0+r_*3+1+j) for r_ in range(K-1) for j in range(2)]
hm=bpy.data.materials.new('MI_Hair'); mats['MI_Hair']=dict(blender='Hair cards'); hair=mesh('G Hair cards',vs,fs,hm,np.array(uv),'Game'); parts.append((hair,one(np.array(vs),'head'))); nh=len(vs); print('GAME hair cards',len(fs)//(2*(K-1)),'triangles',len(fs)*2)
# ---- one mesh
for q,R in parts:
    if 'Col' not in q.data.color_attributes: q.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    n=len(q.data.vertices); q.data.color_attributes['Col'].data.foreach_set('color',(np.c_[np.array(cs),np.ones(n)] if q is hair else np.ones((n,4))).astype(np.float32).ravel()); R=np.asarray(R,float); R/=R.sum(1,keepdims=True); sm=np.sort(R,1)[:,-4][:,None]; R=np.where(R>=np.maximum(sm,.01),R,0); R/=R.sum(1,keepdims=True)
    for j in np.where(R.max(0)>0)[0]:
        g=q.vertex_groups.new(name=names[j]); w=R[:,j]; idx=np.where(w>0)[0]
        if w[idx].min()>.9999: g.add(idx.tolist(),1.,'REPLACE')
        else: [g.add([int(i)],float(w[i]),'REPLACE') for i in idx]
nor=[]; 
for q,_ in parts:
    n=len(q.data.vertices); a=np.empty(len(q.data.loops)*3,np.float32); q.data.corner_normals.foreach_get('vector',a); a=a.reshape(-1,3)
    if q is hair: l=np.empty(len(q.data.loops),np.int32); q.data.loops.foreach_get('vertex_index',l); a=np.array(ns)[l]
    nor.append(a)
for o in bpy.context.selected_objects: o.select_set(False)
for q,_ in parts: q.select_set(True)
first=parts[0][0]; bpy.context.view_layer.objects.active=first; L0=[len(q.data.loops) for q,_ in parts]; nameorder=[q.name for q,_ in parts]; bpy.ops.object.join()
# join keeps the active piece first and appends the rest in scene order: match normals by place, not by order
me=first.data; bpy.context.view_layer.update(); hs=[i for i,s in enumerate(me.materials) if s.name=='MI_Hair'][0]; cn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); lt=KDTree(nh); [lt.insert(x,i) for i,x in enumerate(vs)]; lt.balance(); NS=np.array(ns)
for f in me.polygons:
    if f.material_index==hs:
        for l in f.loop_indices: cn[l]=NS[lt.find(me.vertices[me.loops[l].vertex_index].co)[1]]
me.normals_split_custom_set(cn.tolist()); first.name=me.name='SK_Mars'; rig.name=rig.data.name='Armature'
for o in list(bpy.data.objects):
    if o not in(first,rig): bpy.data.objects.remove(o)
first.parent=rig; m=first.modifiers.new('Armature','ARMATURE'); m.object=rig; json.dump(mats,open(O+'mats.json','w'),indent=1); zz=np.array([v.co.z for v in me.vertices]); un=sum(1 for v in me.vertices if not v.groups); print('GAME mesh points',len(me.vertices),'triangles',sum(len(p.vertices)-2 for p in me.polygons),'materials',len(me.materials),'without weights',un,'height',round(float(np.ptp(zz)),3))
for o in bpy.context.selected_objects: o.select_set(False)
first.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig; bpy.ops.wm.save_as_mainfile(filepath=O+'game.blend')
# Unreal counts in centimetres. Left in metres, the root bone gets a scale of 100, which any animation throws away: she shrinks to a dot
from mathutils import Matrix
bpy.context.scene.unit_settings.scale_length=.01; first.data.transform(Matrix.Scale(100,4)); rig.data.transform(Matrix.Scale(100,4)); bpy.ops.object.mode_set(mode='EDIT'); e=rig.data.edit_bones['Root']; ln=e.tail-e.head; e.head=(0,0,0); e.tail=ln; e.name='root'; bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=O+'SK_Mars.fbx',use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',colors_type='LINEAR',add_leaf_bones=False,bake_anim=False,use_armature_deform_only=False,axis_forward='-Z',axis_up='Y'); print('GAME fbx MB',round(os.path.getsize(O+'SK_Mars.fbx')/1e6,1))
