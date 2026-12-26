"""The face through the hair sheet's own camera, beside the picture: with hair, without, and half and half.  run.sh work/full.blend facecmp <name> [samples] ; then facecmp_sheet.py <name>"""
import os
import bpy,sys,math,numpy as np
from mathutils import Vector
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); a=sys.argv[sys.argv.index('--')+1:]; n=a[0]; sm=int(a[1]) if len(a)>1 else 48; d=np.load(P+'/work/head/head.npz'); E=d['eye']; sc=bpy.context.scene; r=sc.render
r.engine='CYCLES'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); __import__('device').use(sc); sc.cycles.samples=sm; sc.cycles.use_denoising=True; r.threads_mode='FIXED'; r.threads=max(1,(os.cpu_count() or 4)-2); r.resolution_x=900; r.resolution_y=900; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0
w=bpy.data.worlds.new('flat'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.99,.99,1); w.node_tree.nodes['Background'].inputs[1].default_value=.62; sc.world=w
def area(loc,size,e):
    l=bpy.data.lights.new('k','AREA'); l.energy=e; l.size=size; o=bpy.data.objects.new('k',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,-.1,1.48))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-.5,-2.2,2.3),1.6,26); area((.9,-2.2,1.5),1.6,10)
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera=c; D=2.92*.92; tz=E[2]-.030; W=.200                          # the window: 0.2 m wide, eyes a little above the middle
c.data.sensor_width=36; c.data.lens=36*D/W; c.location=(0,E[1]-D,tz); c.rotation_euler=(math.pi/2,0,0); c.data.clip_start=.1
hid=[o for o in bpy.data.objects if o.name in('Hair','Scalp') or o.name.startswith(('Headdress','Bow '))]
for k in('hair','bare'):
    for o in hid: o.hide_render=(k=='bare')
    r.filepath=f'{P}/work/{n}_{k}.png'; bpy.ops.render.render(write_still=True)
