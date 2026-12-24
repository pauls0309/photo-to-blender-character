"""Rig check: bends her, looks for torn cloth, renders.  run.sh Bone.blend pose out.png"""
import bpy,sys,math
from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index('--')+1:]; rig=bpy.data.objects['Bone rig']; bpy.context.view_layer.update()
def turn(n,ax,deg):
    p=rig.pose.bones[n]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,ax)@Matrix.Translation(-h)@p.matrix; bpy.context.view_layer.update()
turn('neck01','Z',10); turn('head','Z',14); turn('head','Y',-9); turn('spine03','Z',-6)
turn('upperarm01.L','Y',-28); turn('lowerarm01.L','X',-55); turn('upperarm01.R','Y',14); turn('lowerarm01.R','X',-25)
turn('upperleg01.L','X',-16); turn('lowerleg01.L','X',28); turn('upperleg01.R','Y',4)
s=bpy.context.scene; s.render.filepath=a[0]; s.cycles.samples=32; bpy.ops.render.render(write_still=True)
