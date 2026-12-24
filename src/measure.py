"""Silhouettes off the reference sheets, in metres -> work/sil.npz. bone2: 0.002 m a pixel, floor at y=854. bone1: scaled by eye to chin."""
import os
import numpy as np
from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
a=np.asarray(Image.open(P+'/refs/bone2.png').convert('RGB')).astype(float)
bg=np.median(a[:,:40],1)[:,None]; fg=np.abs(a-bg).sum(-1)>45
def runs(r):
    d=np.diff(np.r_[0,r.astype(int),0]); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
f=fg[:,20:500]; s=fg[:,560:760]
for y in list(range(18,170,8)): print('F',y,[(x+20,z+20) for x,z in runs(f[y]) if z-x>3],'S',[(x+560,z+560) for x,z in runs(s[y]) if z-x>3])
print('---')
for y in list(range(170,860,10)): print('F',y,[(x+20,z+20) for x,z in runs(f[y]) if z-x>3],'S',[(x+560,z+560) for x,z in runs(s[y]) if z-x>3])
b=np.asarray(Image.open(P+'/refs/bone1.png').convert('RGB')).astype(float); bg=np.median(b[:500,:8].reshape(-1,3),0); 
lum=b.sum(-1)/3; red=b[...,0]-b[...,2]
hair=((lum<125)|((b[...,0]-b[...,1]>70)&(b[...,1]<110)))
print('--- bone1 hair')
for y in range(15,508,12): 
    g=lambda x0,x1:[(p+x0,q+x0) for p,q in runs(hair[y,x0:x1]) if q-p>5]
    u=lambda l:(l[0][0],l[-1][1]) if l else None
    print(y,'front',u(g(0,412)),'side',u(g(405,748)))
