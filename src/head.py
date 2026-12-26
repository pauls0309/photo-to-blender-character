"""Fitted GNM face -> seated head, its skin pictures and lid lines.  GNM venv python head.py  -> work/head/head.npz, tex/face_col.png, tex/face_hgt.png, tex/face_rgh.png, tex/iris.png
Colour: a painted base, with the front reference laid over it where no hair hides the face (its light divided out, the unseen half mirrored). Eyeliner, blush, lips and pores are painted here."""
import sys,os,numpy as np,cv2,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from rast import raster,tris,vnorm
from gnm.shape import gnm_numpy as g
from scipy.spatial import cKDTree
P=HERE+'/..'; SC=.92; EYE=np.array([0,-.110,1.517])
h=g.GNM.from_remote(version=g.GNMMajorVersion.V4,variant=g.GNMVariant.HEAD); names=h.vertex_group_names; M={n:np.asarray(h.vertex_group_mask(n)) for n in names}; Q=np.asarray(h.quads); q=np.load(P+'/work/head/fit3.npz')
ex=q['expression'][0,0,0].copy(); ex[350:]=0; v=np.asarray(h(identity=q['identity'][0,0,0],expression=ex)).astype(float); nv=len(v)
for eye_,o_,dl in(('left_eye',0,.0021),('right_eye',100,.0021)):                 # upper lids down, through GNM's own lid shapes, so they cover the top of the iris as in the reference
    c=(v[M[eye_]].min(0)+v[M[eye_]].max(0))/2; rad=np.linalg.norm(v[M[eye_]]-c,axis=1).max(); s_=M['skin_exterior']; dd=np.linalg.norm(v-c,axis=1); near=s_&(v[:,2]>c[2])&(np.abs(v[:,0]-c[0])<.012); up=near&(dd<rad+.0022)&(v[:,1]>c[1]+.0005); dn=near&(dd<rad+.0022)&(v[:,1]<c[1]-.0005); far=s_&(dd>rad+.012)&(dd<rad+.03); f_=lambda e_:np.asarray(h(identity=q['identity'][0,0,0],expression=e_)).astype(float); b0=f_(ex); Bm=[]
    for i_ in range(100): e_=ex.copy(); e_[o_+i_]+=1; Bm.append(f_(e_)-b0)
    Bm=np.array(Bm); ix=np.r_[np.where(up)[0],np.where(dn)[0],np.where(far)[0][::4]]; T_=np.zeros((len(ix),3)); k_=up[ix]; T_[k_,1]=-dl*np.clip(1-((v[ix,0]-c[0])/.0145)**2,0,1)[k_]; A_=Bm[:,ix].reshape(100,-1).T; w_=np.linalg.solve(A_.T@A_+3e-7*np.eye(100),A_.T@T_.ravel()); v=v+np.einsum('i,ijk->jk',w_,Bm)
a=np.radians(4.909); v=v@np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]).T; e=(v[M['left_eye']].mean(0)+v[M['right_eye']].mean(0))/2; b=(v-e)[:,[0,2,1]]*[1,-1,1]*SC+EYE; b[:,0]-=np.median(b[M['nose_region'],0])*.5
E=np.concatenate([Q[:,[k,(k+1)%4]] for k in range(4)]); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(nv,)*2).tocsr(); A=((A+A.T)>0).astype(float); A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def soft(x,n):
    x=x.astype(float)
    for _ in range(n): x=.5*x+.5*(A@x)
    return x
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); lap=lambda a,b,t:a*(1-t)+b*t
sk=M['skin_exterior']; chin=b[M['chin_region'],2].min()
# the fit leaves dents on the neck and behind the jaw, which no photo saw: relax them
w=sk&~M['ears']&~M['hockey_mask']; w=soft(w.astype(float),3)*np.maximum(ss(chin+.012,chin-.006,b[:,2]),ss(EYE[1]+.075,EYE[1]+.10,b[:,1])*ss(EYE[2]+.03,EYE[2]-.02,b[:,2])); w*=.06+.94*ss(-.050,-.015,b[:,1])                     # not under the chin: relaxing there fills the corner between jaw and throat
for _ in range(120): b+=.6*w[:,None]*(A@b-b)
w=soft((sk&~M['ears']&(np.abs(b[:,0])>.028)&(b[:,1]>-.055)&(b[:,1]<.03)&(b[:,2]>chin-.02)&(b[:,2]<EYE[2]-.045)).astype(float),4)
for _ in range(45): b+=.6*w[:,None]*(A@b-b)                     # and the ragged corner of the jaw
# ears lie closer to the head than the fit left them (hair hid them in the front view)
for s in(1,-1):
    m=M['ears']&(b[:,0]*s>0); k=soft(m.astype(float),4); base=np.percentile(b[m,0]*s,8); ex_=np.maximum(b[:,0]*s-base,0); b[:,0]-=s*ex_*k*.45*(b[:,0]*s>0)
# ---- the face is pulled onto the front reference, landmark by landmark, in that picture's own view
from warp import win,unwin,shade,fit_face,close_mouth,calm,CX,LID_U,LID_L,MOUTH
if '--raw' in sys.argv: shade(b,Q,sk,M,EYE,P+'/work/raw.png'); np.savez(P+'/work/raw.npz',b=b); sys.exit()
b,ring,ball_=fit_face(b,Q,sk,M,EYE,A,soft,np.asarray(h.template_vertex_positions).astype(float))
b[:,1]+=.0022*soft(M['nose_region'].astype(float),6)*ss(EYE[2]-.004,EYE[2]-.022,b[:,2])                     # the nose, a little shorter, by the side picture
if '--shape' in sys.argv: shade(b,Q,sk,M,EYE,P+'/work/shape.png'); np.savez(P+'/work/shape.npz',b=b); sys.exit()
# ---- lid lines: what shows of each eyeball from straight ahead
R=.0001; F=tris(Q[(sk|M['eye_exteriors']|M['eye_sockets'])[Q].all(1)]); lid={}
for i,n in enumerate(('left_eye','right_eye')):
    c=b[M[n]].mean(0); o=c[[0,2]]+[-.022,.018]; xy=(b[:,[0,2]]-o)*[1,-1]/R; T,B,Zb=raster(xy,b[:,1],F,440,360); ball=(T>=0)&M['eye_exteriors'][F[np.maximum(T,0)]].all(-1); ball=cv2.morphologyEx(ball.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))); nl,lb,st,_=cv2.connectedComponentsWithStats(ball); ball=lb==1+np.argmax(st[1:,4]); cols=np.where(ball.sum(0)>2)[0]; up=np.array([np.where(ball[:,c_])[0][0] for c_ in cols]); dn=np.array([np.where(ball[:,c_])[0][-1] for c_ in cols])
    up,dn=[np.convolve(np.pad(z,4,'edge'),np.ones(9)/9,'valid') for z in(up.astype(float),dn.astype(float))]; X=o[0]+cols*R; lid[n]=np.stack([X,o[1]-up*R,o[1]-dn*R],1); print('LID',n,'width mm %.1f open mm %.1f'%(np.ptp(X)*1000,(lid[n][:,1]-lid[n][:,2]).max()*1000))
# ---- the skin's flat layout
qs=np.where(M['skin'][Q].all(1))[0]; uv=h.quad_uvs_udim[qs]; uv=uv-np.floor(uv.reshape(-1,2).min(0)); FF=tris(np.arange(len(qs)*4).reshape(-1,4)); vid=Q[qs].reshape(-1)[FF]; N=2048
def texels(N): T,B,_=raster(uv.reshape(-1,2)*[N,-N]+[0,N],np.zeros(len(qs)*4),FF,N,N); return T,B.astype(np.float32),T>=0
W_=texels(N); cov=W_[2]
def interp(a,TB): T,B,c=TB; a=np.asarray(a,np.float32); return np.einsum('...k,...kc->...c',B,a[vid[T]]) if a.ndim>1 else (B*a[vid[T]]).sum(-1)
vg=lambda n,*k:np.clip(interp(soft(np.max([M[x].astype(float) for x in k],0),n),W_),0,1); flip=lambda a:a[:,::-1]
def gb(a,s,m=None):
    k=lambda x:cv2.GaussianBlur(np.asarray(x,np.float32),(0,0),s,borderType=cv2.BORDER_REPLICATE)
    if m is None: return k(a)
    d=np.maximum(k(m),1e-4); return k(a*(m[...,None] if a.ndim>2 else m))/(d[...,None] if a.ndim>2 else d)
lin=lambda s:np.where(s<=.04045,s/12.92,((np.maximum(s,0)+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); lum=lambda x:x@np.array([.2126,.7152,.0722],np.float32)
P3=interp(b,W_); x,z=P3[...,0],P3[...,2]
# ---- the front reference on the face
q3=win(P3,EYE); im=cv2.imread(P+'/refs/bone1.png')[106:385,68:347,::-1]; im=cv2.resize(im,(1800,1800),interpolation=cv2.INTER_CUBIC); im=close_mouth(im,2); G=tris(Q[(sk|M['eye_exteriors'])[Q].all(1)]); Zb=raster(win(b,EYE)*2,b[:,1],G,1800,1800)[2]; nr=vnorm(b,G); nr*=1 if nr[M['nose_region'],1].mean()<0 else -1
p=(q3*2).astype(np.float32); n=interp(nr,W_); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); cosv=-n[...,1]; mp=lambda a,i:cv2.remap(a.astype(np.float32),p[...,0]-.5,p[...,1]-.5,i); near_=mp(cv2.erode(np.where(np.isfinite(Zb),Zb,9).astype(np.float32),np.ones((3,3))),cv2.INTER_NEAREST)
vis=(cov&(P3[...,1]<near_+.004)&(cosv>.25)).astype(np.uint8); pic=lin(np.clip(mp(im,cv2.INTER_CUBIC)/255.,0,1)); big=lin(im/255.); L=lum(big).astype(np.float32); qx,qy=np.abs(q3[...,0]-CX),q3[...,1]
yy,xx=np.mgrid[0:1800,0:1800]/2.; eyel=((np.abs(xx-CX)-148)/80)**2+((yy-325)/40)**2<1; dark=((L<np.where(np.abs(xx-CX)>150,.27,.17))&~eyel).astype(np.uint8); strand=((L<.33)&(np.abs(xx-CX)<70)&(yy<400)).astype(np.uint8); hairpx=cv2.dilate(dark|strand,np.ones((13,13))); hairpx[1000:,660:1144]=0; hairpx[1460:]=1
eyes=vg(8,'eyes','eye_sockets') if 'eyes' in M else 0*x; ed=np.min([np.hypot(x-lid[k][:,0].mean(),(z-lid[k][:,1:].mean())*1.5) for k in lid],0)
hm=mp(cv2.dilate(hairpx,np.ones((9,9))),cv2.INTER_LINEAR); face=vg(2,'hockey_mask','chin_region')
w=vis*ss(.35,.65,cosv)*(1-np.clip(gb(hm,3)*2,0,1))*ss(300,325,qy)*face*(1-vg(1,'mouth_sock')); w=np.minimum(w,gb(w,7)).astype(np.float32)
sh=lambda n:(lambda x,y,z:np.stack([np.ones_like(x),x,y,z,x*y,x*z,y*z,x*x-y*y,3*z*z-1],-1))(n[...,0],n[...,1],n[...,2]); m=(w>.6)&(ed>.022)&(vg(3,'upper_lip','lower_lip')<.05); y=lum(pic)[m]; H=sh(n[m]); c=np.linalg.lstsq(H,y,rcond=None)[0]
for _ in range(10): r=y-H@c; s=np.median(abs(r))*1.5; k=1/np.sqrt(1+(r/s)**2); c=np.linalg.lstsq(H*k[:,None],y*k,rcond=None)[0]
light=np.clip((sh(n)@c)/np.median(y),.6,1.5); flat=pic/light[...,None]**.75; ref=np.median(flat[m],0); print('HEAD reference skin, linear',ref.round(3),'texels from the picture',int((w>.5).sum()))
BASE=np.array([.79,.485,.392],np.float32); ratio=np.clip(flat/ref,.02,1.7).astype(np.float32)
# ---- paint
def noise(P_,fr,seed):
    g_=np.random.default_rng(seed).normal(0,1,(32,32,32)).astype(np.float32); q_=P_*fr+100; i=np.floor(q_).astype(int); t=q_-i; t=t*t*(3-2*t); r=0
    for a in(0,1):
        for b_ in(0,1):
            for c in(0,1): r=r+g_[(i[...,0]+a)%32,(i[...,1]+b_)%32,(i[...,2]+c)%32]*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b_ else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return r
n8,n3=noise(P3,55,1),noise(P3,180,2); col=np.tile(BASE,(N,N,1)); mul=lambda col,k,c_:col*(1+np.clip(k,0,1)[...,None]*(np.array(c_,np.float32)-1))
cheek=np.exp(-((np.abs(x)-.036)/.017)**2-((z-(EYE[2]-.030))/.015)**2)*(P3[...,1]<EYE[1]+.05); under=np.exp(-((np.abs(x)-.032)/.018)**2-((z-(EYE[2]-.017))/.007)**2); nose=vg(6,'nose_region'); lips=vg(1,'upper_lip','lower_lip')
col=mul(col,(.85*cheek+0.22*under)*(1+.2*n8),[1.02,.66,.66]); col=mul(col,.35*nose*ss(EYE[2]-.022,EYE[2]-.036,z),[1.02,.76,.74]); col=mul(col,.45*vg(4,'ears'),[1.03,.72,.72]); col=mul(col,.2*vg(8,'chin_region'),[1.02,.84,.82]); col=mul(col,ss(chin+.01,chin-.03,z)*.12,[.95,.95,.97])
front=P3[...,1]<EYE[1]+.03; lipc=np.array([.60,.185,.175],np.float32); col=lap(col,lipc*(1+.08*n3)[...,None],(ss(.25,.8,lips)*.92)[...,None])
D=(w+flip(w)*(1-w)); rr=(gb(ratio*w[...,None]+flip(ratio)*(flip(w)*(1-w))[...,None],1.2)+.05)/(gb(D,1.2)+.05)[...,None]; D=np.clip(gb(np.minimum(np.clip(D,0,1),cv2.erode(np.clip(D,0,1).astype(np.float32),np.ones((15,15)))),9),0,1); near=np.clip(ss(.022,.016,ed),0,1); D=D*(1-gb(((qx>70)&(qx<232)&(qy>336)&(qy<378)).astype(np.float32),5));                     # the painted lower lashes stay in the picture
D=D*(1-.25*ss(.3,.8,lips))*(1-.85*gb(((qx<78)&(qy<400)).astype(np.float32),14)); col=lap(col,BASE*rr**1.2,(.86*D)[...,None])
# eyes: shade, crease, liner with its wing, lower line and brow, drawn in the reference's pixels (from the middle line, and down) and laid on both sides
KS=6
def draw(fn,blur=0): c_=np.zeros((400*KS,320*KS),np.uint8); fn(c_); c_=c_.astype(np.float32)/255; return cv2.GaussianBlur(c_,(0,0),blur*KS) if blur else c_
at=lambda c_:cv2.remap(c_,(qx*KS-.5).astype(np.float32),((qy-200)*KS-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)*front*(cosv>.05)
def curve(pts,n=200): t_=np.linspace(0,1,len(pts)); from_=np.array(pts,float); from scipy.interpolate import PchipInterpolator as I_; return I_(t_,from_)(np.linspace(0,1,n))
pt_=lambda c:np.round((np.asarray(c)-[0,200])*KS*16).astype(np.int32)
poly=lambda c:(lambda im_:cv2.fillPoly(im_,[pt_(c)],255,cv2.LINE_AA,4))
def stroke(c,w): c=np.asarray(c); w=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(w)),w)/2; t_=np.gradient(c,axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]; m_=np.stack([-t_[:,1],t_[:,0]],1); return poly(np.r_[c+m_*w[:,None],(c-m_*w[:,None])[::-1]])
col=mul(col,at(draw(poly([(8,300),(26,300),(66,352),(60,375),(30,400),(10,420)]),10))*.35,[.90,.70,.64])
CREASE=curve(calm([(84,330),(96,307),(111,290),(127,281),(146,276),(166,277),(186,283),(204,292),(216,301)],8.0))
lidz=curve(LID_U); over=np.r_[curve([(74,350),(92,310),(112,283),(140,265),(170,262),(205,272),(236,296)]),lidz[::-1]]
col=mul(col,at(draw(poly(over),5))*.80,[.80,.44,.37]); col=mul(col,at(draw(poly(np.r_[CREASE,lidz[::-1]]),2))*.25,[1.1,.80,.74]); col=mul(col,at(draw(stroke(CREASE,[1.5,3.4,3.6,3.4,2]),.8))*.92,[.34,.15,.135])
low=curve(LID_L)+[0,3]; col=mul(col,at(draw(stroke(curve([(110,357),(145,361),(180,357),(207,343),(222,332)]),[2,12,17,14,5]),4))*.38,[.90,.44,.41]); col=lap(col,np.array([.62,.30,.27],np.float32),(at(draw(stroke(curve(LID_L)+[0,1.2],[5,4,4,4,3]),.6))*.55)[...,None])
col=lap(col,np.array([.115,.030,.028],np.float32),(at(draw(stroke(low[55:],[.6,1.8,3.4,5.,5.5]),.8))*.90)[...,None])
LINE=curve(calm([(76,353),(83,338),(93,319.5),(104,304),(115,292.5),(128,284.5),(144,280.5),(160,280.5),(176,284),(192,291),(207,299.5),(220,306),(233,310.5),(247,313)],10.5)); WING=curve([(247,313.4),(234,320.5),(222,325.5),(213,328)],60)
lash=((qx>75.5)|(qy<350))*np.maximum(at(draw(poly(np.r_[LINE,WING,(lidz+[0,2.5])[::-1]]),.45)),at(draw(poly(np.r_[lidz-[0,3],(lidz+[0,8])[::-1]]),.3))*(qy<np.interp(qx,*np.array(LID_U).T)+9)*(qx>80)*(qx<211))
BROW=curve([(93,255),(111,248),(130,241.5),(151,237),(174,234),(195,234),(215,237),(237,244)]); col=lap(col,np.array([.125,.066,.058],np.float32),(at(draw(stroke(BROW,[6,11,12,12,11,8.5,6,2]),2.2))*.52)[...,None])
col=mul(col,at(draw(poly(curve([(13,499),(20,494),(29,491.5),(37,493.5),(43,500),(34,503),(22,503.5),(13,499)])),1.1))*.93,[.20,.075,.065]); col=mul(col,at(draw(poly([(0,506),(14,503),(30,507),(48,506),(40,514),(14,519),(0,520)]),4))*.35,[.85,.52,.48]); lash=np.clip(lash,0,1); col=lap(col,np.array([.004,.003,.0035],np.float32),(.985*lash)[...,None])
col=mul(col,at(draw(stroke(curve(MOUTH+[(93,587)]),[2.2,2.4,2.2,2.2,2.6,2.2]),.7))*.8,[.34,.20,.20])*1; sock=vg(1,'mouth_sock'); col=lap(col,np.array([.17,.045,.045],np.float32),ss(.5,.95,sock)[...,None]); col=col*(1+.022*n8+.022*n3)[...,None]
nup=interp(vnorm(b,tris(Q)),W_)[...,2]; nz=b[M['nose_region']]; nost=gb((ss(.5,.8,-nup)*(nose>.3)*(z<nz[:,2].min()+.010)*ss(.0015,.0035,np.abs(x))*ss(.010,.008,np.abs(x))).astype(np.float32),3); col=lap(col,col*np.array([.35,.2,.2]),nost[...,None]*.35)
def bleed(a,c):
    a=a.astype(np.float32).copy(); c=c.copy()
    for s in(2,4,8,16,32): q_=gb(a,s,c.astype(np.float32)); r=gb(c.astype(np.float32),s)>.02; f_=r&~c; a[f_]=q_[f_]; c|=r
    a[~c]=np.median(a[cov],0); return a
os.makedirs(P+'/tex',exist_ok=True); cv2.imwrite(P+'/tex/face_col.png',(np.clip(srgb(bleed(col,cov)),0,1)*255+.5).astype(np.uint8)[...,::-1])
rg=.45-.07*nose-.04*cheek-.23*ss(.3,.8,lips)+.02*n3+0*lash; rg=np.where(lash>.35,.8,np.minimum(rg,.62)); cv2.imwrite(P+'/tex/face_rgh.png',(np.clip(rg,.2,.8)*255).astype(np.uint8))
N4=4096; W4=texels(N4); T0=interp(np.asarray(h.template_vertex_positions).astype(float),W4)[W4[2]]; k=(T0/.00095).astype(np.float64); J=np.random.default_rng(3).random((64,64,64,3)); i0=np.floor(k).astype(int); d1=np.full(len(k),9.)
for a_ in(-1,0,1):
    for b_ in(-1,0,1):
        for c_ in(-1,0,1): j=i0+[a_,b_,c_]; d1=np.minimum(d1,np.linalg.norm(j+J[j[:,0]%64,j[:,1]%64,j[:,2]%64]-k,axis=1))
up=lambda a:cv2.resize(np.asarray(a,np.float32),(N4,N4))[W4[2]]; lp=up(lips); ht=.6-.30*np.exp(-(d1/.22)**2)*(1-lp)*(.45+.55*up(np.clip(nose+cheek,0,1)))+.04*noise(T0,900,3)*(1-lp); lin_=noise(np.stack([T0[:,0],T0[:,1]*.10,T0[:,2]*.10],-1),950,6); ht+=lp*(-.22*np.exp(-np.abs(lin_)/.3)+.1); O=np.full((N4,N4),.6,np.float32); O[W4[2]]=ht; cv2.imwrite(P+'/tex/face_hgt.png',(np.clip(gb(O,.8),0,1)*255+.5).astype(np.uint8))
# ---- iris: grey green, gold round the pupil, dark rim
S=1024; yy,xx=(np.mgrid[0:S,0:S]+.5-S/2)/(S/2); r=np.hypot(xx,yy); th=np.arctan2(yy,xx); rng=np.random.default_rng(5)
def fib(k,seed,f=1.):
    z_=np.random.default_rng(seed).normal(0,1,(24,k)); z_=np.concatenate([z_,z_[:,:1]],1); return cv2.remap(cv2.resize(z_.astype(np.float32),(2048,512),interpolation=cv2.INTER_CUBIC),((th/(2*np.pi)%1)*2047).astype(np.float32),(np.clip(r*f,0,1)*511).astype(np.float32),cv2.INTER_LINEAR)
IR=.395; q_=r/IR; fb=.55*fib(170,1,.25)+.5*fib(60,2,.3)+.35*fib(320,3,.2); base=np.array([.150,.130,.098])[None,None]*(1+.26*fb)[...,None]; gold=np.array([.25,.185,.12]); base=lap(base,gold*(1+.35*fb)[...,None],(ss(.70,.34,q_+.10*fib(40,7,.3))*.6)[...,None]); base=base*lap(1.,.10,ss(.70,.90,q_))[...,None]; base=base*(1+.45*np.exp(-((q_-.62)/.16)**2))[...,None]
base=lap(base,np.array([.004,.004,.005]),ss(.27,.23,q_)[...,None]); white=np.array([.56,.495,.48])*(1-.10*ss(.55,1,r))[...,None]; vein=np.clip(fib(26,9,.6)-1.5,0,1)*ss(.6,.9,r); white=lap(white,np.array([.62,.32,.28]),(.35*vein)[...,None]); eye=lap(base,white,ss(.95,1.06,q_)[...,None]); tr=ss(-.50,-.62,xx+.10*yy); eye=lap(eye,np.array([.46,.17,.145]),(.85*tr)[...,None]); eye=eye*lap(1.,np.array([.62,.50,.48]),ss(.52,.80,xx)[...,None]); eye=eye*lap(1.,np.array([.16,.13,.13]),ss(.10,-.24,yy+.08*xx**2)[...,None]); cv2.imwrite(P+'/tex/iris.png',(np.clip(srgb(eye),0,1)*255+.5).astype(np.uint8)[...,::-1])
np.savez(P+'/work/head/head.npz',v=b,quads=Q,uv=uv,qs=qs,lid_l=lid['left_eye'],lid_r=lid['right_eye'],eye=EYE,sc=SC,chin=chin,**{'g_'+k:M[k] for k in names})
t=(np.clip(srgb(col),0,1)*255).astype(np.uint8); cv2.imwrite(P+'/work/face_uv.png',np.concatenate([t[...,::-1],np.repeat((D*255).astype(np.uint8)[...,None],3,2),(eye_:=cv2.resize((np.clip(srgb(eye),0,1)*255).astype(np.uint8)[...,::-1],(N,N)))],1)[::2,::2])
