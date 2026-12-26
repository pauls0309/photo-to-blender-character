"""The skirt in a pose, settled as cloth. One plain cone is simulated against the legs; the lower tier, its frill and the lining ride on it, so they keep their distance. The upper tier hardly moves in a step and keeps its bones.
run(rig,pose): from standing to pose() in 24 frames, then time to settle.  Used by shots.py and clip.py"""
import bpy,os,numpy as np
BEND,GRAV,SOFT=[float(x) for x in os.environ.get('DRAPE','40,.3,8').split(',')]          # how stiff the petticoat is, how much it hangs, how far small buckles are smoothed
END=48; ROWS=22
def cone(name,up,low,out,rig):
    a_,b_=[np.array([p.co for p in o.data.vertices]) for o in(up,low)]; v=np.concatenate([a_[a_[:,2]>b_[:,2].max()+.004],b_]); z=v[:,2];          # the lining's outline down to where the lower tier starts, then that tier's: no step for the upper frill to catch on
    n=72; rows=[]; a=np.arctan2(v[:,1]-v[:,1].mean(),v[:,0]); c=v[:,:2].mean(0); R=np.hypot(v[:,0]-c[0],v[:,1]-c[1]); a=np.arctan2(v[:,1]-c[1],v[:,0]-c[0]); zs=np.linspace(z.max()-.001,z.min()-out,ROWS)
    for h in zs:
        k=np.abs(z-max(h,z.min()+.004))<.012; r=[]
        for t in np.arange(n)/n*2*np.pi: d=np.abs((a[k]-t+np.pi)%(2*np.pi)-np.pi)<.10; r.append(R[k][d].mean() if d.any() else np.nan)
        r=np.array(r); m=~np.isnan(r); r=np.interp(np.arange(n),np.where(m)[0],r[m],period=n); r=np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(7)/7,'valid'); t=np.arange(n)/n*2*np.pi; rows.append(np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t),np.full(n,h)])
    R_=np.array(rows)
    for _ in range(3): R_[1:-1,:,:2]=(R_[:-2,:,:2]+2*R_[1:-1,:,:2]+R_[2:,:,:2])/4
    V=R_.reshape(-1,3); F=[((i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n,i*n+j) for i in range(ROWS-1) for j in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.hide_render=True
    g=o.vertex_groups.new(name='pelvis hold'); b=o.vertex_groups.new(name='spine05'); b.add(range(len(V)),1.,'REPLACE')
    for i in range(ROWS): g.add(range(i*n,i*n+n),float(np.interp(i/(ROWS-1),[0,.22,.45],[1.,.9,0.])),'REPLACE')
    m=o.modifiers.new('Armature','ARMATURE'); m.object=rig; s=o.modifiers.new('Cloth','CLOTH'); q=s.settings; q.quality=8; q.mass=.25; q.tension_stiffness=q.compression_stiffness=18; q.shear_stiffness=8; q.bending_stiffness=BEND; q.effector_weights.gravity=GRAV; q.air_damping=2.; q.vertex_group_mass=g.name; q.pin_stiffness=1.; k=s.collision_settings; k.distance_min=.006; k.collision_quality=4; k.use_self_collision=False; s.point_cache.frame_start=1; s.point_cache.frame_end=END; w=o.modifiers.new('No buckles','SMOOTH'); w.factor=.5; w.iterations=int(SOFT); return o
def run(rig,pose):
    sc=bpy.context.scene; O=bpy.data.objects; sc.frame_start=1; sc.frame_end=END; sc.frame_set(1); skin=O['Skin, arms and legs']
    pairs=[(cone('Cone',O['Skirt lining'],O['Skirt tier 2, black'],.034,rig),('tier 2','frill 2','edge 2','lining'))]
    for c in(skin,O.get('Shorts')):
        if c: m=c.modifiers.new('Collision','COLLISION'); c.collision.thickness_outer=float(os.environ.get('GAP','.009')); c.collision.cloth_friction=4.
    done=0
    for c,keys in pairs:
        for o in [o for o in O if o.name.startswith('Skirt') and any(k in o.name for k in keys)]:
            keep=[m for m in o.modifiers if m.type in('SOLIDIFY','SUBSURF')]; [o.modifiers.remove(m) for m in list(o.modifiers) if m not in keep]
            m=o.modifiers.new('Ride','SURFACE_DEFORM'); m.target=c; m.falloff=4.
            with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier=m.name,index=0); bpy.ops.object.surfacedeform_bind(modifier=m.name)
            done+=m.is_bound; 
            if not m.is_bound: print('DRAPE not bound',o.name)
    for o in [o for o in O if o.name.startswith('Skirt') and '1' in o.name]:             # where the thigh pushes the lower tier out, the upper one gives way
        z=np.array([v.co.z for v in o.data.vertices]); g=o.vertex_groups.new(name='gives way'); w=np.clip((1.0-z)/.05,0,1); [g.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>0)[0]]
        m=o.modifiers.new('Gives way','SHRINKWRAP'); m.target=pairs[0][0]; m.wrap_method='NEAREST_SURFACEPOINT'; m.wrap_mode='OUTSIDE'; m.vertex_group=g.name; m.offset=float(os.environ.get('LIFT','.010'))+(.004 if 'tier' in o.name else 0)
        with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier=m.name,index=[x.type for x in o.modifiers].index('CORRECTIVE_SMOOTH'))
    B=rig.pose.bones; key=lambda f:[(b.keyframe_insert('location',frame=f),b.keyframe_insert('rotation_quaternion' if b.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)) for b in B]
    key(1); pose(); key(24); 
    for f in range(1,END+1): sc.frame_set(f)
    bpy.context.view_layer.update(); print('DRAPE layers riding',done)
