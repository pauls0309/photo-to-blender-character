import numpy as np
from numba import njit
@njit(cache=True)
def _r(c,z,F,T,B,Z):
    H,W=T.shape
    for i in range(len(F)):
        x=c[i,:,0]; y=c[i,:,1]; a=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(a)<1e-9: continue
        x0=max(int(np.floor(x.min())),0); x1=min(int(np.ceil(x.max()))+1,W); y0=max(int(np.floor(y.min())),0); y1=min(int(np.ceil(y.max()))+1,H)
        for r in range(y0,y1):
            for q in range(x0,x1):
                X=q+.5; Y=r+.5; v=((X-x[0])*(y[2]-y[0])-(x[2]-x[0])*(Y-y[0]))/a; w=((x[1]-x[0])*(Y-y[0])-(X-x[0])*(y[1]-y[0]))/a; u=1-v-w
                if u<-1e-6 or v<-1e-6 or w<-1e-6: continue
                d=u*z[F[i,0]]+v*z[F[i,1]]+w*z[F[i,2]]
                if d<Z[r,q]: Z[r,q]=d; T[r,q]=i; B[r,q,0]=u; B[r,q,1]=v; B[r,q,2]=w
def raster(xy,z,F,W,H):
    """tri index and barycentrics per pixel, nearest z"""
    T=np.full((H,W),-1,np.int32); Z=np.full((H,W),np.inf); B=np.zeros((H,W,3)); _r(xy[F].astype(float),z.astype(float),F.astype(np.int64),T,B,Z); return T,B,Z
def tris(Q): return np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
def vnorm(v,F): n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); r=np.zeros_like(v); [np.add.at(r,F[:,k],n) for k in range(3)]; return r/np.maximum(np.linalg.norm(r,axis=1),1e-12)[:,None]
