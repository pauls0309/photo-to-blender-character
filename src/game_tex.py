"""Pictures for the Unreal version -> work/game/T_*.png.  GNM venv: python src/game_tex.py
Normal maps are made from the height pictures Blender bumps with (green down, as Unreal wants); the hair card sheet is drawn here."""
import os,shutil,numpy as np,cv2
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); O=P+'/work/game/'; os.makedirs(O,exist_ok=True); rd=lambda n:cv2.imread(f'{P}/tex/{n}.png',cv2.IMREAD_UNCHANGED)
def normal(h,px,py,depth,wrap=True):
    r=lambda a,k,x:np.roll(a,k,x) if wrap else np.concatenate([a[:, :1],a[:,:-1]],1) if (k,x)==(1,1) else np.concatenate([a[:,1:],a[:,-1:]],1) if x==1 else np.concatenate([a[:1],a[:-1]]) if k==1 else np.concatenate([a[1:],a[-1:]])
    gx=(r(h,-1,1)-r(h,1,1))/2*depth/px; gy=(r(h,-1,0)-r(h,1,0))/2*depth/py; n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return ((n*.5+.5)*255+.5).astype(np.uint8)[...,::-1]
# picture: width and height in metres on her, depth of the relief in metres
for n,w,h,d in(('weave',.0625,.0625,.00020),('linen',.104,.104,.00025),('leather',.0714,.0714,.00012),('satin',.0125,.0125,.00003),('knit',.0625,.0625,.0008),('lace',.12,.06,.0007),('lace_small',.15,.056,.0006),('lace_head',.14,.046,.0007),('lace_trim',.05,.025,.0008),('lace_dense',.085,.02,.0006),('face_hgt',.34,.34,.00008)):
    a=rd(n); g=(a if a.ndim==2 else a[...,0]).astype(np.float32)/255; H,W=g.shape; k=1.0 if n!='face_hgt' else .6; g=cv2.GaussianBlur(g,(0,0),k); cv2.imwrite(O+f'T_{n}_N.png',normal(g,w/W,h/H,d,n!='face_hgt'))
    if a.ndim==3 and a.shape[2]==4: cv2.imwrite(O+f'T_{n}_M.png',np.dstack([np.zeros((H,W),np.uint8),a[...,3],a[...,0]]))          # red height, green cover
    elif n!='face_hgt': cv2.imwrite(O+f'T_{n}_M.png',np.dstack([np.zeros((H,W),np.uint8),np.full((H,W),255,np.uint8),(g*255).astype(np.uint8)]))
for a,b in(('face_col','T_face_BC'),('face_rgh','T_face_R'),('iris','T_iris_BC'),('body_col','T_body_BC')): shutil.copyfile(f'{P}/tex/{a}.png',O+b+'.png')
# hair sheet: 8 clumps side by side, root at the top. red = how light the strand is, green = cover, blue = depth
rng=np.random.default_rng(7); S=2; CW,CH=256,2048; sheet=np.zeros((CH,CW*8,3),np.uint8)
for c in range(8):
    n=(95,95,80,80,70,60,34,20)[c]; val=np.zeros((CH*S,CW*S),np.uint8); cov=val.copy(); dep=val.copy(); y=np.linspace(0,1,90); order=np.argsort(rng.random(n))
    for i in range(n):
        a=rng.uniform(-1,1)*.86; end=np.clip(1.0-.42*abs(a)**.9*rng.uniform(.3,1.25)-.10*rng.random()**2,.45,.995); yy=y*end; ph=rng.uniform(0,6.3); x=.5+.5*a*(1-.10*yy)+.012*np.sin(yy*rng.uniform(5,10)+ph)+.03*rng.normal()*yy**2; x=np.clip(x,.03,.97); z=i/n; L=int(255*np.clip(.42+.45*z+rng.normal(0,.12),.15,1)); p=np.stack([x*CW*S,yy*CH*S],1); p16=np.round(p*16).astype(np.int32)
        for k in range(len(p)-1):
            t=max(1,int(round((3.4 if c<6 else 2.6)*S*(1-.75*max(0,(y[k]-.6)/.4))*.62))); q=[p16[k:k+2]]; cv2.polylines(val,q,False,L,t,cv2.LINE_AA,4); cv2.polylines(cov,q,False,255,t,cv2.LINE_AA,4); cv2.polylines(dep,q,False,int(255*z),t,cv2.LINE_AA,4)
    f=lambda a:cv2.resize(a,(CW,CH),interpolation=cv2.INTER_AREA); cv_=f(cov); v=f(val).astype(np.float32); v=np.where(cv_>8,np.clip(v*255/np.maximum(cv_,1),0,255),110); sheet[:,c*CW:(c+1)*CW]=np.dstack([f(dep),cv_,v.astype(np.uint8)]); print('HAIRTEX clump',c,'cover',round(float((cv_>85).mean()),2))
cv2.imwrite(O+'T_hair_M.png',sheet)
