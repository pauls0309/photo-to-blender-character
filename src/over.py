"""GNM venv: python src/over.py head  -> work/over_head.png : photo | shaded fit | blend | outline"""
import sys,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from rast import *; from PIL import Image
from gnm.shape import gnm_numpy as g
h=g.GNM.from_remote(version=g.GNMMajorVersion.V4,variant=g.GNMVariant.HEAD); Q=np.asarray(h.quads); vis=h.vertex_group_mask('skin_exterior')|h.vertex_group_mask('eye_exteriors'); F=tris(Q[vis[Q].all(1)])
for n in sys.argv[1:]:
    d=np.load(f'{H}/../work/{n}/fit3.npz'); rows=[]
    for k,im in enumerate(d['ims']):
        v=d['verts'][0,k,0].astype(float); f=np.broadcast_to(d['focal'],(1,len(d['ims']),1,2))[0,k,0]; pp=np.broadcast_to(d['pp'],(1,len(d['ims']),1,2))[0,k,0]
        xy=v[:,:2]/v[:,2:]*f+pp; T,B,Z=raster(xy,v[:,2],F,im.shape[1],im.shape[0]); N=vnorm(v,F); nn=(N[F[T]]*B[...,None]).sum(2); 
        if nn[T>=0][:,2].mean()>0: nn=-nn
        sh=np.clip(.25+.75*np.clip(nn@np.array([-.35,-.45,-.82]),0,1),0,1); m=T>=0; r=im.copy(); r[m]=(sh[m]*235)[:,None]; e=m^(np.roll(m,1,0)&np.roll(m,1,1)&np.roll(m,-1,0)&np.roll(m,-1,1)&m); o=im.copy(); o[e&m]=(255,60,60)
        pts=d['lm2'][0,k,0]; q=d['fit2'][0,k,0]
        for p,c in((pts,(60,255,60)),(q,(255,60,60))):
            i=np.round(p).astype(int); ok=(i[:,0]>1)&(i[:,1]>1)&(i[:,0]<im.shape[1]-2)&(i[:,1]<im.shape[0]-2)&(d['lw'].reshape(1,-1,1,len(p))[0,min(k,d['lw'].reshape(1,-1,1,len(p)).shape[1]-1),0]>0); i=i[ok]; o[i[:,1],i[:,0]]=c
        rows.append(np.concatenate([im,r,(im*.5+r*.5).astype(np.uint8),o],1))
    a=np.concatenate(rows,0); im=Image.fromarray(a); im.thumbnail((2000,2000)); im.save(f'{H}/../work/over_{n}.png')

