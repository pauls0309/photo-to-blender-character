"""head.npz -> head, eyes, teeth, lashes, brows, and skin materials -> work/head.blend.   run.sh work/outfit.blend head_build"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
rng=np.random.default_rng(8); rig=bpy.data.objects['Bone rig']; d=np.load(P+'/work/head/head.npz'); v=d['v'].copy(); Q=d['quads']; g=lambda n:d['g_'+n]; EYE=d['eye']; chin=float(d['chin'])
def pic(n,cs='sRGB'): i=bpy.data.images.load(f'{P}/tex/{n}.png',check_existing=True); i.colorspace_settings.name=cs; return i
def nodes(m): m.use_nodes=True; return m.node_tree,m.node_tree.nodes['Principled BSDF']
def skinmat(name,col,bump=None,rough=None,tint=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(.80,.58,.48,1); nt,b=nodes(m); I=b.inputs; t=nt.nodes.new('ShaderNodeTexImage'); t.image=pic(col); t.location=(-700,200); s=t.outputs[0]
    if tint is not None: x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); x.clamp_result=False; nt.links.new(s,x.inputs[6]); s=x.outputs[2]
    nt.links.new(s,I['Base Color']); I['Roughness'].default_value=.5; I['Specular IOR Level'].default_value=.42; I['Subsurface Weight'].default_value=.22; I['Subsurface Radius'].default_value=(1,.36,.2); I['Subsurface Scale'].default_value=.006
    if rough: t=nt.nodes.new('ShaderNodeTexImage'); t.image=pic(rough,'Non-Color'); nt.links.new(t.outputs[0],I['Roughness']); m_=nt.nodes.new('ShaderNodeMapRange'); m_.inputs[1].default_value=.60; m_.inputs[2].default_value=.75; m_.inputs[3].default_value=.42; m_.inputs[4].default_value=.05; nt.links.new(t.outputs[0],m_.inputs[0]); nt.links.new(m_.outputs[0],I['Specular IOR Level'])
    if bump: t=nt.nodes.new('ShaderNodeTexImage'); t.image=pic(bump,'Non-Color'); q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=.5; q.inputs['Distance'].default_value=.00016; nt.links.new(t.outputs[0],q.inputs['Height']); nt.links.new(q.outputs[0],I['Normal'])
    return m
# ---- the neck goes down inside the collar
mo=(g('teeth')|g('gums')|g('tongue'))&~g('skin'); v[mo,1]+=.0045                     # well behind closed lips
sk=g('skin'); nk=np.array([w.co for w in bpy.data.objects['Collar band'].data.vertices]); lo=nk[:,2].min(); c=nk[:,:2].mean(0); inner=nk[nk[:,2]>lo+.008]; h=hull(inner[:,:2]); a=np.arctan2(v[:,1]-c[1],v[:,0]-c[0]); r=np.hypot(v[:,0]-c[0],v[:,1]-c[1]); rt=radii(h,c,a)-.0045; k=ss(1.415,1.386,v[:,2])*sk; far=np.maximum(k,0); k=np.maximum(ss(1.405,1.378,v[:,2]),ss(1.436,1.410,v[:,2])*(1-ss(.006,.016,r-rt)*ss(.15,.55,(c[1]-v[:,1])/np.maximum(r,1e-6))))*sk; r2=r*(1-k)+np.minimum(r,rt)*k; print('HEAD neck radius moved mm',np.round(np.percentile(((r2-r)*1000)[(v[:,2]>1.386)&(v[:,2]<1.41)&sk],[0,50,100]),1)); v[:,0]=np.where(sk,c[0]+(v[:,0]-c[0])*r2/np.maximum(r,1e-6),v[:,0]); v[:,1]=np.where(sk,c[1]+(v[:,1]-c[1])*r2/np.maximum(r,1e-6),v[:,1])
def sub(name,fi,m,uv=None,lim=None):
    f=Q[fi]
    if lim is not None: ok=(v[f][:,:,2]>lim).all(1); f=f[ok]; uv=uv[ok] if uv is not None else None
    ids,inv=np.unique(f,return_inverse=True); o=mesh(name,v[ids],inv.reshape(-1,4),m,uv.reshape(-1,2) if uv is not None else None,'Head'); return o,ids
face,ids=sub('Face',d['qs'],skinmat('Skin, face','face_col','face_hgt','face_rgh'),d['uv'],1.362); s=face.modifiers.new('Subdivision','SUBSURF'); s.levels=0; s.render_levels=1
# ---- eyes
em=bpy.data.materials.new('Eye'); em.diffuse_color=(.6,.62,.58,1); nt,b=nodes(em); t=nt.nodes.new('ShaderNodeTexImage'); t.image=pic('iris'); t.extension='EXTEND'; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.22; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Specular IOR Level'].default_value=.4
for n,l in(('left_eye','L'),('right_eye','R')):
    ext=g(n)&g('eye_exteriors'); fi=np.where(ext[Q].all(1))[0]; ctr=(v[ext].min(0)+v[ext].max(0))/2; ax=unit(v[g(n)&g('pupils')].mean(0)-ctr); rot=np.array(Vector(ax).rotation_difference(Vector((0,-1,0))).to_matrix()); e_=np.where(g(n))[0]; v[e_]=ctr+(v[e_]-ctr)@rot.T; ax=np.array([0,-1.,0]); X=np.array([1.,0,0]); Yv=np.array([0,0,1.]); rad=np.percentile(np.linalg.norm(v[ext]-ctr,axis=1),50); fi=fi[(v[Q[fi]][:,:,1]<ctr[1]-.28*rad).all(1)]; q=v[Q[fi]].reshape(-1,3)-ctr; uv=np.stack([q@X*(1 if l=='L' else -1),q@Yv],1)/rad; bk=(q@ax)<0; uv[bk]=unit(uv[bk])*.98; print('HEAD eye',l,'gaze',ax.round(3),'radius mm',round(rad*1000,1)); o,_=sub('Eye '+l,fi,em,.5+.5*uv.reshape(-1,4,2)); o.modifiers.new('Subdivision','SUBSURF').render_levels=1
# ---- mouth
def plain(n,rgb,rough,sss=.1): m=mat(n,rgb,rough,.5,sss=sss); return m
sub('Teeth',np.where(g('teeth')[Q].all(1))[0],plain('Teeth',(.52,.45,.40),.22)); sub('Gums',np.where((g('gums')&~g('teeth'))[Q].all(1))[0],plain('Gums',(.42,.12,.11),.3)); sub('Tongue',np.where(g('tongue')[Q].all(1))[0],plain('Tongue',(.45,.14,.13),.4))
# ---- lashes and brows, hair by hair
qs=d['qs']; T=BVHTree.FromPolygons([tuple(x) for x in v],[tuple(int(i) for i in f) for f in Q[qs]])
def hairs(name,curves,rad,m,sides=4,tip=.12):
    V=[];Fc=[]
    for s_ in curves:
        s_=np.asarray(s_); n=len(s_); Tn=unit(np.gradient(s_,axis=0)); A=unit(np.cross(Tn,[0.13,.3,1.])); B=np.cross(Tn,A); b0=len(V)
        for k_ in range(n): r_=rad*(1-(1-tip)*(k_/(n-1))**1.4); V+=[s_[k_]+r_*(np.cos(x)*A[k_]+np.sin(x)*B[k_]) for x in np.arange(sides)/sides*2*np.pi]
        Fc+=[(b0+k_*sides+j,b0+k_*sides+(j+1)%sides,b0+(k_+1)*sides+(j+1)%sides,b0+(k_+1)*sides+j) for k_ in range(n-1) for j in range(sides)]
    return mesh(name,V,Fc,m,None,'Head')
black=mat('Lashes',(.008,.007,.008),.45,.4); brownl=mat('Lower lashes',(.05,.016,.015),.5,.3); BR=np.array([(93,255),(111,248),(130,241.5),(151,237),(174,234),(195,234),(215,237),(237,244)],float); BW=np.array([6,11,12,12,11,8,5,2])/2; bs=np.linspace(0,1,8); PX=.2/900
for l,sd,key in(('L',1,'lid_l'),('R',-1,'lid_r')):
    q=d[key]; x=q[:,0]*sd; o=np.argsort(x); x=x[o]; up=q[o,1]; dn=q[o,2]; w=np.ptp(x); C=[]; m_=130
    for i in range(m_):                                                    # upper: fine and short out of the liner, swept outward
        u=.10+.90*(i+.5)/m_+rng.normal(0,.004); u=np.clip(u,.05,1); cl=(np.floor(u*22)+.5)/22; X=x[0]+u*w; z=np.interp(X,x,up)+.0012; hit=T.ray_cast(Vector((X*sd,-.4,z)),Vector((0,1,0))); y=hit[0].y if hit[0] is not None else EYE[1]
        L=(.0052+.0048*ss(.1,.75,u))*rng.uniform(.6,1.); fan=-.45+1.5*u+(cl-u)*7; t_=np.linspace(0,1,8); C.append(np.stack([(X+np.sin(fan)*L*t_*.9)*sd,y-L*(.85*t_-.25*t_**2.2),z+L*np.cos(fan)*(.25*t_+.50*t_**2)],1))
    hairs('Upper lashes '+l,C,.000115,black); C=[]
    for i in range(70):
        u=.18+.82*(i+.5)/52+rng.normal(0,.006); u=min(u,1); cl=(np.floor(u*11)+.5)/11; X=x[0]+u*w; z=np.interp(X,x,dn); hit=T.ray_cast(Vector((X*sd,-.4,z-.0003)),Vector((0,1,0))); y=hit[0].y if hit[0] is not None else EYE[1]; L=.0050*rng.uniform(.6,1.1)*(.35+.95*u**2); fan=-.35+1.0*u+(cl-u)*6; t_=np.linspace(0,1,6); C.append(np.stack([(X+np.sin(fan)*L*t_)*sd,y-L*(.7*t_-.2*t_**2),z-L*np.cos(fan)*(.45*t_+.25*t_**2)],1))
    hairs('Lower lashes '+l,C,.000105,brownl); C=[]
    for i in range(520):                                                   # brow, along the reference's own line
        u=rng.random()**.9; c_=np.array([np.interp(u,bs,BR[:,k_]) for k_ in(0,1)]); hw=np.interp(u,bs,BW); o_=rng.uniform(-1,1); X=c_[0]*PX-.0010; z=EYE[2]-.030+(450-c_[1]-o_*hw)*PX; L=rng.uniform(.0040,.0062)*(1-.4*u); ang=np.interp(u,[0,.2,.6,1],[.85,.45,.10,-.38])+.3*o_+rng.normal(0,.10); s_=[]
        for t_ in np.linspace(0,1,6):
            hit=T.ray_cast(Vector(((X+L*t_*np.cos(ang*(1-.4*t_)))*sd,-.4,z+L*t_*np.sin(ang*(1-.4*t_)))),Vector((0,1,0)))
            if hit[0] is None: break
            s_.append(np.array(hit[0])+np.array(hit[1])*(.00012+.0004*np.sin(t_*2.4)))
        if len(s_)==6: C.append(s_)
    hairs('Brow '+l,C,.000055,mat('Brow hair',(.15,.088,.072),.6,.1))
# ---- arms and legs: the MakeHuman CC0 skin picture, brought to the face's colour
arm=bpy.data.objects['Skin, arms and legs']; im=pic('body_src'); W,H=im.size; px=np.empty(W*H*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(H,W,4)[...,:3]; U=arm.data.uv_layers[0].data; uv=np.empty(len(U)*2); U.foreach_get('uv',uv); uv=uv.reshape(-1,2); cs=px[(uv[:,1]*H).astype(int).clip(0,H-1),(uv[:,0]*W).astype(int).clip(0,W-1)]; ln=np.where(cs<=.04045,cs/12.92,((cs+.055)/1.055)**2.4); md=np.median(ln,0); BASE=np.array([.82,.555,.455]); print('HEAD body picture',md.round(3)); cv=np.empty(W*H*4,np.float32); im.pixels.foreach_get(cv); cv=cv.reshape(H,W,4); m8=np.median(cs,0); cv[...,:3]=np.clip(m8*(np.maximum(cv[...,:3],.02)/m8)**.40,0,1); calm=bpy.data.images.new('body_col',W,H); calm.pixels.foreach_set(cv.ravel()); calm.filepath_raw=P+'/tex/body_col.png'; calm.file_format='PNG'; calm.save(); bpy.data.images.remove(calm)      # its red knees and blotches calmed
arm.data.materials.clear(); arm.data.materials.append(skinmat('Skin, body','body_col',tint=(BASE/md).tolist()))
nt=arm.data.materials[0].node_tree; b=nt.nodes['Principled BSDF']; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900; q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=.12; q.inputs['Distance'].default_value=.0003; nt.links.new(nz.outputs[0],q.inputs['Height']); nt.links.new(q.outputs[0],b.inputs['Normal'])
def neck(p,R):                                                             # head bone above, neck bones inside the collar
    n=[x.name for x in rig.data.bones]; Q_=np.zeros((len(p),len(n))); k=ss(1.385,1.435,p[:,2]+.25*(p[:,1]-c[1])*0); Q_[:,n.index('head')]=k; Q_[:,n.index('neck01')]=1-k; return Q_
V0=np.array([x.co for x in arm.data.vertices]); names=[x.name for x in rig.data.bones]
for o in coll('Head').objects: skin(o,rig,V0,np.zeros((len(V0),len(names))),names,neck if o.name=='Face' else 'head')
if hasattr(skin,'t'): del skin.t
bpy.ops.wm.save_as_mainfile(filepath=P+'/work/head.blend')
