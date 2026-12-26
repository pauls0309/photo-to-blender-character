"""The shag as real strands -> work/hair.blend.   run.sh work/head.blend hair [seed]
Its outline comes from the hair sheet (bone1.png): half width from the front panel, front and back from the side panel. Locks start on the scalp, ride out to that outline and run down it, each ending at its own height."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
rng=np.random.default_rng(11); rig=bpy.data.objects['Bone rig']; d=np.load(P+'/work/head/head.npz'); EYE=d['eye']; zf=lambda py:EYE[2]-(np.asarray(py,float)-203.8)*.000718; xs=lambda px:EYE[1]+(np.asarray(px,float)-473.7)*.000731
face=bpy.data.objects['Face']; me=face.data; me.calc_loop_triangles(); FV=np.array([v.co for v in me.vertices]); FB=BVHTree.FromPolygons([tuple(p) for p in FV],[tuple(p.vertices) for p in me.polygons])
# ---- outline by height: pixel row, half width px, front px, back px (side panel). Spikes stand outside it
H=np.array([(16,0,585,600),(19,22,556,628),(27,44,528,640),(39,66,500,650),(51,75,484,662),(63,88,465,676),(75,97,451,684),(87,105,441,692),(99,113,433,698),(111,119,427,705),(123,123,423,711),(135,126,421,715),(147,128,420,717),(165,130,421,720),(183,131,424,722),(205,130,429,722),(230,128,438,718),(255,124,452,712),(280,118,474,706),(305,111,498,702),(330,106,515,700),(355,103,520,699),(380,101,515,699),(405,99,502,700),(435,97,492,701),(470,92,488,700),(510,84,488,697)],float)
zt=zf(H[:,0]); W=H[:,1]*.000718*np.interp(H[:,0],[60,150,330],[1.,.94,.92]); Fr=xs(H[:,2]); Bk=xs(H[:,3])+.012; o=np.argsort(zt); zt,W,Fr,Bk=zt[o],W[o],Fr[o],Bk[o]
NA,NS=144,260; phi=np.arange(NA)/NA*2*np.pi; top,bot=zt[-1],zt[0]; zz=top-(top-bot)*np.linspace(0,1,1200)**2.2; w_,f_,b_=[np.interp(zz,zt,a) for a in(W,Fr,Bk)]; from numpy import convolve
MER=np.zeros((NA,NS,3)); LEN=np.zeros(NA)                              # meridians: from the whorl down, by arc length; phi 0 = face, 90 degrees = her left
for i,p in enumerate(phi):
    c,s=np.cos(p),np.sin(p); cy=np.where(w_>0,.5*(f_+b_),0); mid=np.interp(zz,[EYE[2]-.05,EYE[2]+.06],[1,0]); cy=np.clip(cy,-.045,.02); hf,hb=cy-f_,b_-cy; dy=np.where(c>0,hf,hb); q=2.25; r=1/np.maximum((np.abs(s)/np.maximum(w_,1e-4))**q+(np.abs(c)/np.maximum(dy,1e-4))**q,1e-9)**(1/q); P_=np.stack([r*s,cy-r*c,zz],1); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; LEN[i]=a[-1]; t=np.linspace(0,a[-1],NS); MER[i]=np.stack([np.interp(t,a,P_[:,k]) for k in range(3)],1)
def surf(p,s):                                                          # p radians, s metres down the meridian
    a=(p%(2*np.pi))/(2*np.pi)*NA; i=a.astype(int)%NA; f=(a-np.floor(a))[...,None]; j=(i+1)%NA
    def at(i): u=np.clip(s/LEN[i],0,1)*(NS-1); k=np.minimum(u.astype(int),NS-2); g=(u-k)[...,None]; return MER[i,k]*(1-g)+MER[i,k+1]*g
    return at(i)*(1-f)+at(j)*f
ZM=np.array([np.interp(np.linspace(0,1,NS),np.linspace(0,1,NS),MER[i,:,2]) for i in range(NA)])
def s_at(p,z): i=int(round((p%(2*np.pi))/(2*np.pi)*NA))%NA; return float(np.interp(-z,-ZM[i],np.linspace(0,LEN[i],NS)))
C0=np.array([0,-.015,EYE[2]+.012])
def scalp(p,el):                                                       # a root: direction from inside the skull
    dr=Vector((math.sin(p)*math.cos(el),-math.cos(p)*math.cos(el),math.sin(el))); h=FB.ray_cast(Vector(C0),dr); return np.array(h[0]) if h[0] is not None else C0+np.array(dr)*.09
deg=np.radians; wrap=lambda p:(p+np.pi)%(2*np.pi)-np.pi; HL=np.array([(0,.062),(30,.060),(50,.045),(62,.020),(75,.012),(95,.030),(115,-.02),(140,-.045),(180,-.055)])   # hairline above the eyes, by angle
locks=[]
def lock(p,el,zend,lam,width,n,flick=0.,drift=0.,red=0.,thick=.45,part=0.,v=1.,tip=.34): locks.append(dict(v=v,tip=tip,p=p,el=el,z=zend,lam=lam,w=width,n=n,fl=flick,dr=drift,red=red,th=thick))
def end_band(a,layer):                                                 # where a lock may stop, by angle from the face and layer 0 (outer, short) .. 1 (inner, long)
    e=EYE[2]
    if a<28: return e+np.interp(layer,[0,1],[.034,.020])-.014*np.exp(-(a/5)**2)
    if a<46: return e+np.interp(a,[28,46],[.018,.000])+np.interp(layer,[0,1],[.018,-.008])
    if a<57: return e+np.interp(a,[46,57],[.000,-.020])+np.interp(layer,[0,1],[.012,-.012])
    if a<68: return np.interp(layer,[0,.5,1],[e-.012,e-.055,e-.105])
    if a<100: return np.interp(layer,[0,.35,.7,1],[e-.012,e-.060,e-.115,e-.165])
    return np.interp(layer,[0,.25,.5,.75,1],[e+.005,e-.050,e-.092,e-.130,e-.165])
ring_=[(5,85,26,0.,.15,1.),(13,76,40,.02,.35,1.),(22,64,54,.1,.55,.99),(32,53,62,.25,.75,.96),(43,41,68,.4,.95,.90),(55,29,70,.6,1.,.83),(67,17,66,.75,1.,.74),(80,4,58,.85,1.,.64),(92,-9,44,.9,1.,.56),(104,-21,34,.95,1.,.50)]
for _,el,m,l0,l1,lam in ring_:
    for i in range(m):
        p=wrap((i+rng.uniform(-.45,.45))/m*2*np.pi); a=abs(np.degrees(p)); e=deg(el+rng.uniform(-6,6)); r=scalp(p,e); hl=EYE[2]+np.interp(a,HL[:,0],HL[:,1])
        if r[2]<hl: 
            if a<70 or el<10: 
                if r[2]<hl-.02: continue
        ly=rng.uniform(l0,l1); z=end_band(a,ly)+rng.normal(0,.013); lock(p,e,z,lam*rng.uniform(.93,1.03),rng.uniform(.0105,.0175)*(1.1 if a>100 else 1),int(rng.integers(84,122)),flick=np.clip(rng.normal(.013,.007),0,.026)*(0 if a<30 else 1)*(1.5-ly*.5),drift=np.clip(rng.normal(0,.15),-.28,.28)+(0 if a>150 else .05*np.sign(p)*(a>35)))
for a0,z in((-27,.014),(-22,.020),(-17,.013),(-12,.022),(-7,.009),(-4,.005),(-1,-.004),(1,-.012),(4,-.002),(8,.014),(13,.010),(18,.022),(23,.015),(27,.006),(-32,-.002),(31,-.004)):   # the fringe, lock by lock: a point falls between the eyes
    for k in range(3): lock(deg(a0*1.12+rng.uniform(-2,2)),deg(rng.uniform(50,66)),EYE[2]+z-.007+k*.007+rng.normal(0,.0025),.985-.035*k,rng.uniform(.0150,.0205)*(1-.12*k),118,drift=deg(-a0*.30+rng.uniform(2,11)*(1 if a0<2 else -1)),thick=.30,v=1.22-.22*k,tip=.55)
for sg in(1,-1):
    for a0,z in((29,.010),(33,.002),(37,-.004),(41,-.010),(45,-.016),(50,-.024)):                                                       # the corner of the fringe, over the temple
        for k in range(2): lock(sg*deg(a0+rng.uniform(-2,2)),deg(rng.uniform(44,60)),EYE[2]+z+.006*k+rng.normal(0,.003),.975-.03*k,rng.uniform(.0140,.0185),110,drift=sg*deg(rng.uniform(-2,5)),thick=.3,v=1.15-.2*k,tip=.55)
for sg in(1,-1):                                                       # face framing and the long red locks in front of the shoulder
    for a0,z in((55,-.030),(58,-.052),(61,-.076),(64,-.098),(67,-.118),(71,-.134)): lock(sg*deg(a0+rng.uniform(-2,2)),deg(rng.uniform(34,50)),EYE[2]+z+rng.normal(0,.004),.95,rng.uniform(.0125,.0170),100,flick=-.006,drift=-sg*deg(rng.uniform(6,13)),thick=.32,v=1.1,tip=.6)
    for k in range(11): lock(sg*deg(rng.uniform(56,84)),deg(rng.uniform(6,34)),EYE[2]-rng.uniform(.140,.186),rng.uniform(.70,.90),rng.uniform(.0125,.0180),104,tip=.6,flick=rng.uniform(.002,.012),drift=sg*deg(rng.uniform(-6,3)))
for k in range(26): lock(deg(180+rng.uniform(-78,78)),deg(rng.uniform(-14,30)),EYE[2]-rng.uniform(.140,.205),rng.uniform(.70,1.),rng.uniform(.0120,.0180),104,flick=rng.uniform(.004,.036),drift=deg(rng.uniform(-20,20)))
for k in range(70): p=rng.uniform(-np.pi,np.pi); a=abs(np.degrees(p)); lock(p,deg(rng.uniform(30,80)),end_band(a,rng.uniform(0,.8))+rng.normal(0,.01),1.03,rng.uniform(.0045,.0080),30,flick=(.018 if a>32 else 0)*rng.uniform(.6,1.8),drift=rng.normal(0,.16),thick=.6)        # slim loose locks on top
for k in range(0): p=rng.uniform(-np.pi,np.pi); lock(p,deg(rng.uniform(80,89)),top-rng.uniform(.020,.045),1.045,.005,26,flick=.002,drift=rng.normal(0,.5))    # the little tuft at the whorl
for z0,m,sp in((.040,20,.012),(.012,24,.012),(-.020,26,.013),(-.052,27,.013),(-.084,27,.013),(-.116,26,.013),(-.148,26,.012),(-.172,26,.011),(-.194,28,.010),(-.214,30,.008)):      # the shag: tiers of flat spikes that stand off the shape
    for i in range(m):
        p=wrap(deg(60+240*(i+rng.uniform(-.4,.4))/m)); a=abs(np.degrees(p)); z=EYE[2]+z0+rng.normal(0,sp*.7)
        if a<(158 if z0<-.20 else 146 if z0<-.18 else 134 if z0<-.16 else 122) and z0<-.13: continue          # the back comes to a point in the middle
        lock(p,deg(rng.uniform(22,62) if z0>-.09 else rng.uniform(4,34)),z,rng.uniform(1.0,1.055),rng.uniform(.0165,.0245)*(1.22 if z0<-.10 else 1),124,flick=rng.uniform(.014,.034)*(.55 if z0<-.13 else 1),drift=deg(rng.uniform(-24,24)),thick=.26,v=rng.uniform(1.05,1.5),tip=.85)
# ---- clothes the hair must lie on
CB=[]
for nme in('Blouse','Sleeve L','Sleeve R','Collar band'):
    c=bpy.data.objects[nme].data; CB.append((BVHTree.FromPolygons([tuple(v.co) for v in c.vertices],[tuple(p.vertices) for p in c.polygons]),np.array([v.co for v in c.vertices]).mean(0)))
def rest_on(p,gap):                                                    # push a guide's points out of the clothes and the face
    for i,x in enumerate(p):
        if x[2]<1.40:
            for t,c in CB[:3]:
                h=t.find_nearest(Vector(x)); q=np.array(h[0]); n=np.array(h[1]); o_=q-c; o_[2]*=.3; n=n if n@o_>0 else -n; g=(x-q)@n
                if g<gap and np.linalg.norm(x-q)<.06: p[i]=x=x+n*(gap-g)
        else:
            h=FB.find_nearest(Vector(x)); n=np.array(h[1]); g=(x-np.array(h[0]))@n
            if g<.0035 and h[3]<.03: p[i]=x=x+n*(.0035-g)
    return p
M=22; u=np.linspace(0,1,M); PTS=[];COL=[];RAD=[]; g1=np.array([0,0,0.]); mid=.5*(np.interp(1.45,zt,Fr)+np.interp(1.45,zt,Bk))
DARK=np.array([.0118,.0092,.0096]); WARM=np.array([.040,.0185,.0165]); RED=np.array([.135,.0085,.0100]); guides=[];GW=[]
for L in locks:
    p0=L['p']; r=scalp(p0,L['el'])
    if r[2]-L['z']<(.090 if abs(p0)<.9 and L['w']<.0145 else .050): continue                                          # too short to lie down: it would curl into a hook
    az=np.arctan2(r[0],-(r[1]+.01)); az=wrap(p0+.3*wrap(az-p0)); s0=s_at(az,min(r[2]+.012,top-.0005)); s0=min(s0,.02+np.hypot(r[0],r[1]+.012)*1.02); s1=max(s_at(az,L['z']),s0+.035); s=s0+(s1-s0)*u; ph=az+L['dr']*ss(.1,1,u)+.05*np.sin(u*3+rng.uniform(0,6))*rng.normal(0,.6); S_=surf(ph,s); ax=np.stack([0*u,np.full(M,-.02),np.minimum(S_[:,2],EYE[2]+.03)],1); lam=L['lam']+0*u; core=ax+(S_-ax)*lam[:,None]
    r=r+(core[0]-r)*.80*ss(.55,1.15,L['el'])
    rise=1-np.exp(-(s-s0)/.022); G_=r+(core-core[0])*1.; k=(rise**1.0)[:,None]; G_=(r+(S_-S_[0]))*(1-k)+core*k; out=unit((S_-ax)*[1,1,0]); G_+=out*(L['fl']*ss(.50,1,u)**1.7)[:,None]
    G_=G_+unit(np.cross(out,[0,0,1.]))*(rng.choice([-1,1])*rng.uniform(.006,.032)*(0 if abs(p0)<.6 else 1)*ss(.45,1,u)**1.8)[:,None]          # razored ends turn aside, some left, some right
    G_=rest_on(G_,.006+.010*rng.random()*(L['lam']>.9)); 
    for _ in range(3): G_[1:-1]=(G_[:-2]+2*G_[1:-1]+G_[2:])/4
    guides.append(G_); GW.append(L['w']); T=unit(np.gradient(G_,axis=0)); N=unit(out+0*T); N=unit(N-T*(N*T).sum(1,keepdims=True)); B=np.cross(T,N); n=int(L['n']*1.15); prof=1.12*L['w']*(.55+.75*np.sin(np.pi*np.clip(u*1.05+.12,0,1))**.8)*(1-np.clip((u-.42)/.58,0,1)**1.25*(.975 if L['lam']>.93 else .94))
    a=rng.uniform(-1,1,n)*.5*(1+.0); b=rng.normal(0,.30,n).clip(-.6,.6); a+=.0; dome=(.25-a**2)*.9; end=np.clip(1.01-(.34 if L['lam']>.93 else .62)*np.abs(a)**.9*rng.uniform(.45,1.25,n)*(.24 if L['tip']>.5 else 1)-.10*rng.random(n)**2*(.5 if L['tip']>.5 else 1),.5,1.); lj=rng.normal(0,.017); jit=rng.normal(0,1,(n,2)); 
    for i in range(n):
        ui=u*min(end[i],1.); tt=ui*(M-1); j=np.minimum(tt.astype(int),M-2); f=(tt-j)[:,None]; it=lambda A:A[j]*(1-f)+A[j+1]*f; pw=np.interp(ui,u,prof); fr=.00055*np.sin(ui*(7+3*jit[i,0])+6*jit[i,1])*ss(.1,.7,ui)
        PTS.append(it(G_)+it(B)*(a[i]*2*pw*.5+fr+.0004*jit[i,0]*ss(.6,1,ui))[:,None]+it(N)*((b[i]*L['th']*.55+dome[i]*.42)*pw+.0003*jit[i,1]*ss(.6,1,ui))[:,None]); z=PTS[-1][:,2]; v=rng.uniform(.80,1.25); kz=ss(1.455,1.362,z+rng.normal(0,.007)+lj); tp=ss(.50,1,ui)*L['tip']*(1-kz)*(1 if L['z']<EYE[2]+.03 else .5)*rng.uniform(.4,1.2); c=DARK*(1-tp)[:,None]+WARM*tp[:,None]; c=c*(1-kz[:,None])+RED*kz[:,None]*(.62+.38*ss(1.44,1.35,z))[:,None]; COL.append(c*v*L['v']*((.55+.60*ss(.20,.95,ui))[:,None] if L['tip']>.5 else .80)); RAD.append(.000082*(1-.70*ss(.70,1,u))*np.where(i%9==0,.8,1.))
# stray hairs
for k in range(420):
    G_=guides[rng.integers(len(guides))]; o_=rng.normal(0,.0045,3); w=rng.normal(0,.010,3); q=G_+o_*ss(0,.3,u)[:,None]+w*(u**2)[:,None]
    if ((q[:,1]<-.085)&(q[:,2]<EYE[2]+.035)).any(): continue              # none across the face
    PTS.append(q); kz=ss(1.455,1.362,q[:,2]); COL.append((DARK*1.2*(1-kz[:,None])+RED*kz[:,None])); RAD.append(np.full(M,.00004))
np.savez(P+'/work/hairguides.npz',g=np.array(guides),w=np.array(GW))
PTS=np.array(PTS,np.float32); COL=np.array(COL,np.float32); RAD=np.array(RAD,np.float32); K=len(PTS); print('HAIR locks',len(locks),'strands',K,'points',K*M)
hc=bpy.data.hair_curves.new('Hair'); hc.add_curves([M]*K); hc.position_data.foreach_set('vector',PTS.ravel()); hc.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',RAD.ravel()) if 'radius' not in hc.attributes else hc.attributes['radius'].data.foreach_set('value',RAD.ravel()); hc.attributes.new('strand_colour','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([COL,np.ones((K,M,1),np.float32)],-1).ravel())
hair=bpy.data.objects.new('Hair',hc); coll('Hair').objects.link(hair)
m=bpy.data.materials.new('Hair strands'); m.diffuse_color=(.06,.03,.035,1); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='strand_colour'; nt.links.new(at.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.5; oe=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); oe.target='EEVEE'
hb=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.model='CHIANG'; hb.parametrization='COLOR'; hb.location=(0,-400); nt.links.new(at.outputs[0],hb.inputs['Color']); hb.inputs['Roughness'].default_value=.40; hb.inputs['Radial Roughness'].default_value=.55; oc=nt.nodes.new('ShaderNodeOutputMaterial'); oc.target='CYCLES'; oc.location=(400,-400); nt.links.new(hb.outputs[0],oc.inputs[0]); hc.materials.append(m)
# a dark scalp under the strands
sq=[tuple(p.vertices) for p in me.polygons if all(FV[i][2]>EYE[2]+np.interp(abs(np.degrees(np.arctan2(FV[i][0],-(FV[i][1]+.015)))),HL[:,0],HL[:,1])+.004 for i in p.vertices)]; ids,inv=np.unique(np.array(sq),return_inverse=True); nn=np.array([v.normal for v in me.vertices]); cap=mesh('Scalp',FV[ids]+nn[ids]*.0012,inv.reshape(-1,4),mat('Scalp',(.014,.010,.011),.8,.1),None,'Hair')
Mi=rig.matrix_world.inverted()
for o_ in(hair,cap):
    o_.parent=rig; o_.parent_type='BONE'; o_.parent_bone='head'; bpy.context.view_layer.update(); o_.matrix_parent_inverse=(rig.matrix_world@rig.pose.bones['head'].matrix@__import__('mathutils').Matrix.Translation((0,rig.pose.bones['head'].length,0))).inverted()
np.savez(P+'/work/hairvol.npz',mer=MER,len=LEN); bpy.context.view_layer.update(); print('HAIR placed',[round(x,4) for x in hair.matrix_world.translation]); bpy.ops.wm.save_as_mainfile(filepath=P+'/work/hair.blend')
