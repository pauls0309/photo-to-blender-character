"""blender -b file.blend --python shot.py -- out.png [views f,s,b,q] [zmid] [height] [px] [engine]   quick sheet, orthographic like the reference sheet"""
import bpy,sys,math,os
from mathutils import Vector,Euler
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; V=(a[1] if len(a)>1 else 'f,s,b').split(','); zm=float(a[2]) if len(a)>2 else .86; hh=float(a[3]) if len(a)>3 else 1.84; px=int(a[4]) if len(a)>4 else 900; eng=a[5] if len(a)>5 else 'WB'; asp=float(a[6]) if len(a)>6 else .62
sc=bpy.context.scene; r=sc.render; r.resolution_y=px; r.resolution_x=int(px*asp); r.film_transparent=False
if eng=='WB':
    r.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='MATERIAL'; s.show_cavity=True; s.show_shadows=False; sc.display.render_aa='8'; sc.view_settings.view_transform='Standard'
else:
    r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(a[7]) if len(a)>7 else 40; sc.cycles.use_denoising=True; r.threads_mode='FIXED'; r.threads=max(1,(os.cpu_count() or 4)-2)
if sc.world is None: sc.world=bpy.data.worlds.new('w')
c=bpy.data.objects.new('shotcam',bpy.data.cameras.new('shotcam')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=hh if px>=r.resolution_x else hh*asp; c.data.sensor_fit='VERTICAL'
A=dict(f=0,s=90,l=-90,b=180,q=-38,p=38,k=145)   # s: the view in the reference, facing left
import numpy as np
F=[]
for v in V:
    t=math.radians(A[v]); 
    if v=='t': pass
    d=Vector((math.sin(t),-math.cos(t),0)); 
    if v=='s': d=Vector((1,0,0))
    c.location=Vector((0,0,zm))+d*5; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); r.filepath=out+'.tmp_%s.png'%v; r.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(r.filepath); w,h=im.size; F.append(np.array(im.pixels[:]).reshape(h,w,4)); os.remove(r.filepath)
f=np.concatenate(F,1); i=bpy.data.images.new('o',f.shape[1],f.shape[0]); i.pixels=f.ravel(); i.filepath_raw=out; i.file_format='PNG'; i.save()
