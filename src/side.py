"""The shaped face through the fitted cameras of the side and three-quarter pictures -> work/side.png, work/q34.png (clay | half and half | outline).
GNM venv: python src/side.py [raw.npz], after shape.sh.  Needs work/raw.npz (python src/head.py --raw): it ties the seated head to the cameras of fit3.npz"""
import sys,os,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__)); W=H+'/../work/'; sys.path.insert(0,H); from rast import raster,tris,vnorm; from gnm.shape import gnm_numpy as g
h=g.GNM.from_remote(version=g.GNMMajorVersion.V4,variant=g.GNMVariant.HEAD); Q=np.asarray(h.quads); G=lambda n:np.asarray(h.vertex_group_mask(n)); F=tris(Q[(G('skin_exterior')|G('eye_exteriors'))[Q].all(1)])
raw=np.load(W+'raw.npz')['b']; b=np.load(W+(sys.argv[1] if len(sys.argv)>1 else 'shape.npz'))['b']; d=np.load(W+'head/fit3.npz'); i=np.where(G('nose_region')|G('hockey_mask')&~G('upper_lip')&~G('lower_lip'))[0]
for k,nm,(x0,y0,x1,y1) in((1,'side',(20,300,620,960)),(2,'q34',(120,250,720,910))):
    v=d['verts'][0,k,0].astype(float); a,c=raw[i],v[i]; ma,mc=a.mean(0),c.mean(0); U,S,Vt=np.linalg.svd((a-ma).T@(c-mc)); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@D@Vt; s=(S*np.diag(D)).sum()/((a-ma)**2).sum(); p=(b-ma)@R*s+mc; print('SIDE',nm,'camera tie, mm off',round(float(np.linalg.norm((a-ma)@R*s+mc-c,axis=1).mean()*1000),2))
    f=np.broadcast_to(d['focal'],(1,3,1,2))[0,k,0]; pp=np.broadcast_to(d['pp'],(1,3,1,2))[0,k,0]; K=1.6; xy=(p[:,:2]/p[:,2:]*f+pp-[x0,y0])*K; w_,h_=int((x1-x0)*K),int((y1-y0)*K); T,B,Z=raster(xy,p[:,2],F,w_,h_); N=vnorm(p,F); n=(N[F[np.maximum(T,0)]]*B[...,None]).sum(2); m=T>=0
    if n[m][:,2].mean()>0: n=-n
    sh=.25+.75*np.clip(n@np.array([-.35,-.45,-.82]),0,1); r=cv2.resize(d['ims'][k][y0:y1,x0:x1,::-1],(w_,h_),interpolation=cv2.INTER_CUBIC); c=r.copy(); c[m]=(sh[m]*235)[:,None]; o=r.copy(); e=m&~cv2.erode(m.astype(np.uint8),np.ones((3,3))).astype(bool); o[e]=(60,60,255); cv2.imwrite(W+nm+'.png',np.concatenate([c,(r*.5+c*.5).astype(np.uint8),o],1))
