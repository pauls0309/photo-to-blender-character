"""Mesh and material tools shared by outfit.py, headwear.py, head_build.py and hair.py. Metres, z up, she faces -y, +x is her left."""
import os
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); S=.002
F=lambda px:(px-267)*S; Z=lambda py:(854-py)*S; Y=lambda px:(px-673)*S          # bone2.png pixels -> metres: front panel x, height, side panel depth
def noise1(n,k,seed,amp=1.):                       # smooth closed noise round a loop of n points, k bumps
    r=np.random.default_rng(seed).normal(0,1,k); x=np.arange(n)/n*k; i=x.astype(int); t=x-i; t=t*t*(3-2*t); return amp*(r[i%k]*(1-t)+r[(i+1)%k]*t)
def coll(name):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def mesh(name,v,f,mat,uv=None,col='Outfit',smooth=True,weights=None):
    m=bpy.data.meshes.new(name); m.from_pydata(np.asarray(v,float).reshape(-1,3).tolist(),[],[tuple(int(i) for i in q) for q in f])
    if uv is not None:
        l=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',l); u=m.uv_layers.new(name='UVMap')
        u.data.foreach_set('uv',(np.asarray(uv)[l] if len(uv)==len(m.vertices) else np.asarray(uv)).astype(np.float32).ravel())
    m.materials.append(mat); m.polygons.foreach_set('use_smooth',np.full(len(m.polygons),smooth)); m.update(); o=bpy.data.objects.new(name,m); coll(col).objects.link(o); return o
def grid(name,G,mat,close=False,uv=(1,1),thick=0,sub=0,col='Outfit',flip=False,uvs=None,offset=1):
    """G[rows,cols,3]; uv = repeats a metre (u along cols, v along rows), or uvs[rows,cols+close,2]"""
    G=np.asarray(G,float); R,C=G.shape[:2]; n=C if close else C-1; f=[];U=[]
    if uvs is None:
        H=np.concatenate([G,G[:,:1]],1) if close else G; mid=H[R//2]; du=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]; dv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=2).mean(1))]
        if close: du=du*max(round(du[-1]*uv[0]),1)/(du[-1]*uv[0])
        uvs=np.stack(np.broadcast_arrays(du[None]*uv[0],-dv[:,None]*uv[1]),-1)
    for r in range(R-1):
        for c in range(n):
            d=(c+1)%C; q=[(r,c,c),(r,d,c+1),(r+1,d,c+1),(r+1,c,c)]; q=q[::-1] if flip else q; f.append([a*C+b for a,b,_ in q]); U+=[uvs[a,b] for a,_,b in q]
    o=mesh(name,G,f,mat,np.array(U),col)
    if sub: s=o.modifiers.new('Subdivision','SUBSURF'); s.levels=s.render_levels=sub
    if thick: s=o.modifiers.new('Thickness','SOLIDIFY'); s.thickness=thick; s.offset=offset
    return o
def tube(name,pts,r,mat,sides=8,close=False,col='Outfit',uv=60):
    """a cord through pts; r one number or one a point"""
    p=np.asarray(pts,float); n=len(p); r=np.broadcast_to(r,n); T=unit(np.roll(p,-1,0)-np.roll(p,1,0)) if close else unit(np.gradient(p,axis=0)); a=np.cross(T[0],[0,0,1.]); a=a if np.linalg.norm(a)>.1 else np.cross(T[0],[1.,0,0]); A=[unit(a)]
    for i in range(1,n): q=A[-1]-T[i]*(A[-1]@T[i]); A.append(unit(q))
    A=np.array(A); B=np.cross(T,A); t=np.arange(sides)/sides*2*np.pi; G=p[:,None]+r[:,None,None]*(np.cos(t)[None,:,None]*A[:,None]+np.sin(t)[None,:,None]*B[:,None]); G=np.concatenate([G,G[:1]],0) if close else np.concatenate([np.repeat(p[:1,None],sides,1),G,np.repeat(p[-1:,None],sides,1)],0)
    return grid(name,G,mat,True,(uv,uv),col=col)
def ball(name,c,r,mat,n=16,col='Outfit',sq=(1,1,1)):
    t=np.linspace(0,np.pi,n//2+1); a=np.arange(n)/n*2*np.pi; G=np.stack([np.sin(t)[:,None]*np.cos(a),np.sin(t)[:,None]*np.sin(a),np.cos(t)[:,None]*np.ones(n)],-1)*r*np.array(sq)+np.array(c); return grid(name,G,mat,True,col=col)
def resample(p,n,close=False):
    p=np.asarray(p,float); q=np.concatenate([p,p[:1]]) if close else p; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,s[-1],n,endpoint=not close); return np.stack([np.interp(t,s,q[:,i]) for i in range(q.shape[1])],1),s[-1]
def ruffle(name,C,N,D,h,mat,waves=0,amp=.006,flare=.3,close=False,rows=9,tile=None,seed=0,fold=.45,thick=0,col='Outfit',full=1.,lift=0.,vtop=1.,vbot=0.,power=.8,length=None,hvar=.0,scal=None):
    """a gathered strip: C its sewn line, N outward, D the way it hangs, h its depth. waves = folds in all; tile = metres of lace to one picture; full = how much longer the cloth is than the line"""
    C=np.asarray(C,float); n=len(C); N=unit(np.broadcast_to(N,C.shape)); D=unit(np.broadcast_to(D,C.shape)); T=unit(np.roll(C,-1,0)-np.roll(C,1,0)) if close else unit(np.gradient(C,axis=0)); L=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); u=np.arange(n)/(n if close else n-1)
    k=max(int(waves*.8),3); nz=noise1(n,k,seed) if close else noise1(n,k,seed); a2=1+.35*noise1(n,k,seed+1); ph=2*np.pi*(waves*u)+.55*nz; a2=np.clip(a2,.55,1.6); w=np.sin(ph)+.10*np.sin(2*ph+1.3); fold=min(fold,.80*L/(4*np.pi*max(waves,1)*amp)); v=np.linspace(0,1,rows); g=v**power; hh=h*(1+hvar*noise1(n,k,seed+2)); sc=1-(scal[1]*(1-np.abs(np.sin(np.pi*scal[0]*u))**.7) if scal else 0*u)          # scal: how many scallops, how deep
    G=C[None]+(v[:,None]*hh[None]*(1-(1-sc[None])*v[:,None]**2))[...,None]*D[None]+(flare*h*v[:,None]+lift*np.sin(np.pi*v)[:,None]+amp*g[:,None]*(w*a2)[None])[...,None]*N[None]-(fold*amp*g[:,None]*(np.sin(2*ph)*a2)[None])[...,None]*T[None]          # minus: the crests open into round tubes, plus would pinch them
    m=n+(1 if close else 0); U=np.linspace(0,1,m); U=U*(max(round(L*full/tile),1) if close else L*full/tile) if tile else U*L*30; uvs=np.stack(np.broadcast_arrays(U[None],(vtop+(vbot-vtop)*v)[:,None]),-1)
    return grid(name,G,mat,close,thick=thick,uvs=uvs,col=col)
# ---- cross sections of the body
def slicer(v,tri):
    v=np.asarray(v,float); E=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),1),axis=0)
    def at(z):
        a,b=v[E[:,0]],v[E[:,1]]; m=(a[:,2]-z)*(b[:,2]-z)<0; a,b=a[m],b[m]; t=((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]; return (a+t*(b-a))[:,:2]
    return at
def hull(p):
    p=sorted(set(map(tuple,np.round(p,6)))); 
    def half(q):
        h=[]
        for x in q:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(x[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(x[0]-h[-2][0])<=0: h.pop()
            h.append(x)
        return h
    return np.array(half(p)[:-1]+half(p[::-1])[:-1])
def radii(poly,c,th):                               # distance from c to a convex outline along each angle; 0 = her left (+x), -90 = front
    a=poly-c; b=np.roll(a,-1,0); r=np.full(len(th),0.); d=np.stack([np.cos(th),np.sin(th)],1)
    for p,q in zip(a,b):
        e=q-p; den=d[:,0]*e[1]-d[:,1]*e[0]; den=np.where(np.abs(den)<1e-12,1e-12,den); t=(p[0]*e[1]-p[1]*e[0])/den; s=(p[0]*d[:,1]-p[1]*d[:,0])/den; k=(t>0)&(s>=-1e-6)&(s<=1+1e-6); r=np.where(k,np.maximum(r,t),r)
    return r
# ---- materials
def img(n,cs='Non-Color'):
    i=bpy.data.images.get(n) or bpy.data.images.load(f'{P}/tex/{n}.png'); i.name=n; i.colorspace_settings.name=cs; return i
def mat(name,rgb,rough=.6,spec=.4,tex=None,bump=.3,dist=.0006,scale=1.,sheen=0,metal=0,vary=.0,sss=0,coat=0,alpha=None,view=None,mix=0.):
    """tex: height picture; alpha: picture whose A is the cover; vary: how far the height darkens the colour"""
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*[min(1,c*1.6+.02) for c in rgb],1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs; I['Base Color'].default_value=(*rgb,1); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec; I['Metallic'].default_value=metal; I['Sheen Weight'].default_value=sheen; I['Coat Weight'].default_value=coat
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(1,.5,.35); I['Subsurface Scale'].default_value=.004
    t=tex or alpha
    if t:
        q=nt.nodes.new('ShaderNodeTexImage'); q.image=img(t); q.location=(-700,0); uv=nt.nodes.new('ShaderNodeUVMap'); uv.location=(-1100,0); mp=nt.nodes.new('ShaderNodeMapping'); mp.location=(-900,0); mp.inputs['Scale'].default_value=(scale,scale,1) if np.isscalar(scale) else (*scale,1); nt.links.new(uv.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],q.inputs[0])
        bp=nt.nodes.new('ShaderNodeBump'); bp.location=(-300,-200); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; nt.links.new(q.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],I['Normal'])
        if name in('Black cotton','Black skirt cloth'):                    # soft creases over the weave, and a sheen that wanders with them
            tc=nt.nodes.new('ShaderNodeTexCoord'); m2=nt.nodes.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(9,9,26) if name=='Black cotton' else (22,22,5); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.; ns.inputs['Detail'].default_value=2.; nt.links.new(tc.outputs['Object'],m2.inputs[0]); nt.links.new(m2.outputs[0],ns.inputs['Vector']); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.55; b2.inputs['Distance'].default_value=.007; nt.links.new(ns.outputs[0],b2.inputs['Height']); nt.links.new(b2.outputs[0],bp.inputs['Normal']); rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.3; rr.inputs[2].default_value=.7; rr.inputs[3].default_value=rough-.12; rr.inputs[4].default_value=rough+.06; nt.links.new(ns.outputs[0],rr.inputs[0]); nt.links.new(rr.outputs[0],I['Roughness'])
        if vary:
            r=nt.nodes.new('ShaderNodeMix'); r.data_type='RGBA'; r.location=(-300,200); nt.links.new(q.outputs[0],r.inputs[0]); r.inputs[6].default_value=(*[c*(1-vary) for c in rgb],1); r.inputs[7].default_value=(*[min(1,c*(1+vary*.6)) for c in rgb],1); nt.links.new(r.outputs[2],I['Base Color'])
        if alpha:
            nt.links.new(q.outputs[1],I['Alpha']); m.surface_render_method='DITHERED'
    return m
BLACK=(.046,.0410,.0425); WHITE=(.84,.785,.79)
cotton=lambda:mat('Black cotton',BLACK,.88,.20,'linen',.9,.0006,.6,.18,vary=.35)
skirtm=lambda:mat('Black skirt cloth',(.040,.0360,.0372),.86,.2,'linen',.75,.0005,.6,.18,vary=.25)
satin=lambda:mat('Black satin',(.0245,.0235,.0255),.47,.42,'satin',.10,.0004,(4,4),0)
whitec=lambda:mat('White cotton',WHITE,.8,.3,'weave',.3,.0003,1.,.1,vary=.06)
wlace=lambda:mat('White lace',(.84,.79,.79),.75,.3,bump=.8,dist=.0010,alpha='lace')
wlace2=lambda:mat('White lace, small',(.84,.79,.79),.75,.3,bump=.9,dist=.0009,vary=.10,alpha='lace_small')
hlace=lambda:mat('White lace, headdress',(.99,.95,.95),.8,.2,bump=.55,dist=.0010,alpha='lace_head',sss=.4)
cordw=lambda:mat('White lace cord',(.97,.92,.91),.75,.3)
trim=lambda:mat('White lace, trim',(.90,.85,.84),.75,.3,bump=.9,dist=.0012,alpha='lace_trim')
blace=lambda:mat('Black lace',(.056,.0520,.0560),.7,.35,bump=.8,dist=.0010,alpha='lace_dense')
knit=lambda:mat('White ribbed knit',(.85,.795,.795),.88,.25,'knit',.8,.0012,1.,.15,vary=.10)
leather=lambda:mat('Black leather',(.0270,.0255,.0260),.50,.42,'leather',.28,.0004,1.)
rubber=lambda:mat('Black rubber',(.016,.0155,.016),.62,.4,'leather',.2,.0002,2.)
metal=lambda:mat('Nickel',(.62,.60,.58),.22,.5,metal=1)
button=lambda:mat('Black pearl button',(.02,.019,.022),.12,.7,coat=.6)
cord=lambda:mat('Black cord',(.013,.0125,.0135),.7,.3,'weave',.6,.0004,.5)
# ---- skinning: each point takes the weights of the body skin nearest it
def skin(o,rig,V,W,names,only=None,k=6,floor=None):
    from mathutils.kdtree import KDTree
    if not hasattr(skin,'t'):
        skin.t=KDTree(len(V)); [skin.t.insert(p,i) for i,p in enumerate(V)]; skin.t.balance()
    o.parent=rig; m=o.modifiers.new('Armature','ARMATURE'); m.object=rig
    while o.modifiers[0]!=m: 
        with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_up(modifier=m.name)
    if isinstance(only,str): o.vertex_groups.new(name=only).add(range(len(o.data.vertices)),1.,'REPLACE'); return
    R=np.zeros((len(o.data.vertices),len(names)))
    for i,v in enumerate(o.data.vertices):
        for _,j,d in skin.t.find_n(v.co,k): R[i]+=W[j]/(d+.004)
    R/=R.sum(1)[:,None]
    if only is not None: R=only(np.array([v.co for v in o.data.vertices]),R)
    if o.name.startswith('Button'): R[:]=R.mean(0)                          # a button is hard: it moves as one
    R=np.where((R>=np.sort(R,1)[:,-4][:,None])&(R>.01),R,0); R/=R.sum(1)[:,None]          # four bones a point at most, as game engines want
    for j in np.where(R.max(0)>.01)[0]:
        g=o.vertex_groups.new(name=names[j]); [g.add([int(i)],float(R[i,j]),'REPLACE') for i in np.where(R[:,j]>.01)[0]]
def body_data():
    b=bpy.data.objects['Bone body']; rig=bpy.data.objects['Bone rig']; names=[x.name for x in rig.data.bones]; ix={g.index:names.index(g.name) for g in b.vertex_groups if g.name in names}; bg=b.vertex_groups['body'].index
    V=np.array([v.co for v in b.data.vertices]); W=np.zeros((len(V),len(names))); ok=np.zeros(len(V),bool)
    for i,v in enumerate(b.data.vertices):
        for g in v.groups:
            if g.group in ix: W[i,ix[g.group]]=g.weight
            if g.group==bg: ok[i]=True
    q=np.array([p.vertices[:] for p in b.data.polygons if len(p.vertices)==4]); q=q[ok[q].all(1)]; T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); return b,rig,names,V,W,ok,T
