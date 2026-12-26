"""Counts faces of one garment layer that cross another, at rest and in the review pose.   run.sh work/full.blend clip"""
import bpy,sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mathutils.bvhtree import BVHTree
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src=open(P+'/src/shots.py',encoding='utf-8').read(); rig=bpy.data.objects['Bone rig']
import math; from mathutils import Matrix,Vector
ns=dict(bpy=bpy,rig=rig,math=math,Matrix=Matrix,Vector=Vector); exec(src[src.index('def pose():'):src.index('\nZ=.821')],ns)          # the very pose of the review shot
PAIRS=[('Skirt tier 2, black','Skirt frill 1, white'),('Skirt tier 2, black','Skirt tier 1, black'),('Skirt tier 1, black','Skirt frill 1, white'),('Skirt tier 2, black','Skirt frill 2, white'),('Skirt tier 1, black','Blouse'),('Skirt tier 1, black','Blouse hem lace'),('Skirt lining','Skirt tier 2, black'),('Skirt lining','Skirt frill 2, white')]
B='Skin, arms and legs'; PAIRS+=[(B,n) for n in('Skirt lining','Skirt tier 2, black','Skirt frill 2, white','Skirt frill 1, white','Cuff L','Cuff R','Sock L','Sock R','Sleeve L','Sleeve R')]+[('Blouse','Sleeve L'),('Blouse','Sleeve R'),('Sock L','Boot upper L'),('Sock R','Boot upper R'),('Collar lace','Face'),('Collar band','Face')]
def count(tag):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T={}
    for n in {x for p in PAIRS for x in p}:
        o=bpy.data.objects.get(n)
        if o: T[n]=BVHTree.FromObject(o,dg)
    for a,b in PAIRS:
        if a in T and b in T: k=T[a].overlap(T[b]); print('CLIP',tag,a,'x',b,len({i for i,_ in k}))
count('rest'); __import__('drape').run(rig,ns['pose']); count('pose')
