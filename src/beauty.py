"""Cycles still.  run.sh file.blend beauty out.png  tx ty tz  az el dist lens  w h samples"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; tx,ty,tz,az,el,dist,lens=map(float,a[1:8]); w,h,n=map(int,a[8:11]); sc=bpy.context.scene; r=sc.render
r.engine='CYCLES'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); __import__('device').use(sc); sc.cycles.samples=n; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=32; r.threads_mode='FIXED'; r.threads=max(1,(os.cpu_count() or 4)-2); r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.filepath=out; r.image_settings.file_format='PNG'
if 'Studio' not in bpy.data.collections:
    c=bpy.data.collections.new('Studio'); sc.collection.children.link(c); W=bpy.data.worlds.new('Studio grey'); W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.80,.81,.84,1); W.node_tree.nodes['Background'].inputs[1].default_value=.55; sc.world=W
    def area(nm,loc,size,e,col=(1,1,1)):
        l=bpy.data.lights.new(nm,'AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new(nm,l); c.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,1.1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area('Key',(-1.8,-2.6,2.6),1.2,88,(1,.97,.93)); area('Fill',(2.4,-2.0,1.5),2.,28,(.93,.96,1)); area('Rim left',(1.9,2.0,2.3),.9,30); area('Rim right',(-2.0,1.9,2.0),.9,24)
    v=[(-14,-9,0),(14,-9,0),(14,3,0),(-14,3,0),(14,4,.35),(-14,4,.35),(14,4.4,1.4),(-14,4.4,1.4),(14,4.4,9),(-14,4.4,9)]; m=bpy.data.meshes.new('Backdrop'); m.from_pydata(v,[],[(0,1,2,3),(3,2,4,5),(5,4,6,7),(7,6,8,9)]); mt=bpy.data.materials.new('Backdrop'); mt.use_nodes=True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.63,.66,1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; m.materials.append(mt); m.polygons.foreach_set('use_smooth',[True]*4); o=bpy.data.objects.new('Backdrop',m); c.objects.link(o)
sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.view_settings.exposure=-.1
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera=c; c.data.lens=lens; t,e=math.radians(az),math.radians(el); T=Vector((tx,ty,tz)); d=Vector((math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); c.location=T+d*dist; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.data.clip_start=.01
back=lambda az:setattr(bpy.data.objects['Backdrop'],'hide_render',abs((az+180)%360-180)>90)      # from behind, the wall would stand between her and the camera
back(az); bpy.ops.render.render(write_still=True)
for i in range(11,len(a),8):                      # more views in the same run: out tx ty tz az el dist lens
    r.filepath=a[i]; tx,ty,tz,az,el,dist,lens=map(float,a[i+1:i+8]); c.data.lens=lens; t,e=math.radians(az),math.radians(el); T=Vector((tx,ty,tz)); d=Vector((math.sin(t)*math.cos(e),-math.cos(t)*math.cos(e),math.sin(e))); c.location=T+d*dist; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); back(az); bpy.ops.render.render(write_still=True)
if os.environ.get('SAVE'):                        # the finished file: studio, camera on the last view, pictures packed inside
    c.name=c.data.name='Camera'; r.filepath='//render.png'; bpy.data.collections['Collection'].name='Body and rig'; bpy.ops.file.pack_all(); print('PACKED',[i.name for i in bpy.data.images if i.filepath and not i.packed_file]); bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'],compress=True)
