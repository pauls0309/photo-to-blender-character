"""The fixed review set: same cameras, light and size every round -> work/shots/<name>/*.png.   run by shots.sh:  shots.py <name> <which> [samples]
Body views are framed exactly as bone2.png's panels (2 mm a pixel there, 1 mm a pixel here), so the two can be laid over each other."""
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mathutils import Vector,Matrix; import device
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); a=sys.argv[sys.argv.index('--')+1:]; O=f'{P}/work/shots/{a[0]}/'; os.makedirs(O,exist_ok=True); which=a[1].split(','); sc=bpy.context.scene; r=sc.render
r.engine='CYCLES'; device.use(sc); sc.cycles.samples=int(a[2]) if len(a)>2 else 64; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=32; r.resolution_percentage=100; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.view_settings.exposure=0
for c in[c for c in bpy.data.collections if c.name=='Studio']: [bpy.data.objects.remove(o) for o in list(c.objects)]
W=bpy.data.worlds.new('Review'); W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.90,.90,.93,1); W.node_tree.nodes['Background'].inputs[1].default_value=.62; sc.world=W; rig=bpy.data.objects['Bone rig']
def area(loc,size,e,col=(1,1,1),at=(0,0,1.0)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); o.parent=turn; sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
turn=bpy.data.objects.new('turn',None); sc.collection.objects.link(turn)                      # the light turns with the camera: every view is lit alike, as in the turnaround
area((-1.9,-3.0,2.7),1.6,95,(1,.98,.95)); area((2.3,-2.6,1.7),2.2,42,(.95,.97,1)); area((1.7,2.2,2.5),1.2,48); area((-1.8,2.1,2.3),1.2,40)
f=bpy.data.meshes.new('floor'); f.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]); fo=bpy.data.objects.new('floor',f); sc.collection.objects.link(fo); fo.is_shadow_catcher=True; r.film_transparent=True
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera=c; c.data.sensor_width=36; c.data.sensor_fit='HORIZONTAL'
def shot(n,az,t,wide,w,h,dist=12.,el=0.):
    z,e=math.radians(az),math.radians(el); d=Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e))); T=Vector(t); c.location=T+d*dist; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.data.lens=36*dist/wide; r.resolution_x=w; r.resolution_y=h; turn.rotation_euler=(0,0,z); r.filepath=O+n+'.png'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
def pose():
    def rot(n,ax,deg):
        p=rig.pose.bones[n]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,ax)@Matrix.Translation(-h)@p.matrix; bpy.context.view_layer.update()
    # a light running step: left knee up, right leg behind, arms swinging against the legs, chest turned, head to the camera
    rot('spine05','X',4); rot('spine03','Z',-9); rot('spine02','Z',-5); rot('neck01','Z',8); rot('head','Z',9); rot('head','Y',-5)
    rot('upperleg01.L','X',-48); rot('lowerleg01.L','X',62); rot('foot.L','X',10); rot('upperleg01.R','X',16); rot('lowerleg01.R','X',26); rot('foot.R','X',14)
    rot('upperarm01.L','X',32); rot('lowerarm01.L','X',-62); rot('upperarm01.R','X',-38); rot('upperarm01.R','Y',-8); rot('lowerarm01.R','X',-72)
Z=.821
for k in which:
    if k=='front': shot(k,0,(0,0,Z),.98,980,1774)
    if k=='side': shot(k,90,(0,0,Z),.732,732,1774)
    if k=='back': shot(k,180,(0,0,Z),.98,980,1774)
    if k=='quarter': shot(k,35,(0,0,Z),.98,980,1774)
    if k=='face': shot(k,0,(0,-.098,1.487),.30,1200,1200,2.6)
    if k=='face34': shot(k,35,(0,-.04,1.487),.34,1200,1200,2.6)
    if k=='pose': __import__('drape').run(rig,pose); shot(k,32,(0,0,.86),1.10,1100,1774)
