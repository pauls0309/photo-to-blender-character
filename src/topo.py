"""What a rigger looks at first: face types, stray geometry, weights, bones a point.   run.sh work/full.blend topo"""
import bpy,bmesh,collections
rig=bpy.data.objects['Bone rig']; B={b.name for b in rig.data.bones}; tot=collections.Counter(); bad=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name in('Backdrop','floor'): continue
    bm=bmesh.new(); bm.from_mesh(o.data); c=collections.Counter('quad' if len(f.verts)==4 else 'tri' if len(f.verts)==3 else 'ngon' for f in bm.faces); loose=sum(not v.link_faces for v in bm.verts); nm=sum(len(e.link_faces)>2 for e in bm.edges); zero=sum(f.calc_area()<1e-12 for f in bm.faces); bm.free()
    ix={g.index for g in o.vertex_groups if g.name in B}; W=[[g.weight for g in v.groups if g.group in ix and g.weight>0] for v in o.data.vertices]; un=0 if o.parent_type=='BONE' else sum(not w for w in W); mx=max(map(len,W),default=0)
    tot.update(c); tot.update(loose=loose,nonmanifold=nm,zero_area=zero,unweighted=un); tot['max_bones']=max(tot['max_bones'],mx)
    if loose or nm or un or mx>4: bad.append((o.name,dict(loose=loose,nonmanifold=nm,unweighted=un,max_bones=mx)))
print('TOPO',dict(tot)); [print('TOPO look at',*b) for b in bad[:25]]
