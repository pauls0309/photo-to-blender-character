"""Pulls the fitted head onto the front reference.  The window is the 900 px, 0.2 m picture facecmp.py renders: win() goes from metres to its pixels, unwin() back at a given depth."""
import numpy as np,cv2
from rast import raster,tris,vnorm
D=2.92*.92; K=900/.2
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def win(p,E): s=(p[...,1]-(E[1]-D))/D; return np.stack([450+p[...,0]/s*K,450-(p[...,2]-(E[2]-.030))/s*K],-1)
def unwin(q,y,E): s=(y-(E[1]-D))/D; return np.stack([(q[...,0]-450)/K*s,y,(450-q[...,1])/K*s+E[2]-.030],-1)
def shade(b,Q,sk,M,E,out,k=1):
    fi=Q[(sk|M['eye_exteriors']|M['teeth'])[Q].all(1)]; F=tris(fi); T,B,Z=raster(win(b,E)*k,b[:,1],F,900*k,900*k); n=vnorm(b,F); n*=-1 if n[M['nose_region'],1].mean()>0 else 1
    t=np.maximum(T,0); nn=(B[...,None]*n[F[t]]).sum(-2); nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-9); l=np.array([0,-.75,.66]); l/=np.linalg.norm(l); v=.25+.75*np.clip(nn@l,0,1); g=lambda a:M[a][F[t]].all(-1)
    c=np.stack([v*230]*3,-1); c[g('eye_exteriors')]*=[1.1,1.1,1.1]; c[g('upper_lip')]*=[.7,.7,1.1]; c[g('lower_lip')]*=[.8,.8,1.1]; c[T<0]=200; cv2.imwrite(out,np.clip(c,0,255).astype(np.uint8))
# ---- where things are in the reference, read off its picture: pixels from the middle line, and down
CX=451
LID_U=[(76,352),(82,344),(90,333),(98,321),(106,311),(115,303.5),(127,298.5),(141,296),(155,296),(169,299),(183,305),(196,313),(207,321),(213,326)]; LID_L=[(76,352),(87,351),(99,349),(114,349),(127,350),(141,352),(156,352),(171,350),(185,345),(197,338),(206,331),(213,326)]
calm=lambda c,up,dn=0:[(x,y+(up if up else -dn)*float(np.sin(np.pi*np.clip((x-76)/137,0,1)))) for x,y in c]          # the opening a little lower than measured: on a 3D face the full height stares
LID_U,LID_L=calm(LID_U,8.0),calm(LID_L,0,2.0); IRIS=(141,321.2)
# the mouth is closed: MOUTH is where the lips meet, its shape read off face_clean.png and set at bone1.png's height. GAP is the opening bone1.png shows, upper edge and lower edge; close_mouth() shuts it in the picture too
MOUTH=[(0,587),(15,585.7),(27,584.3),(45,585.6),(60,587.6),(75,588.6),(90,586.5)]; GAP=([(0,578),(30,578),(45,582),(60,585.5),(75,586.5),(90,585.5)],[(0,596.5),(20,596),(45,592),(70,590.5),(90,587.5)])
LIP=dict(UT=[(0,562),(12,558),(25,555),(38,557.5),(52,565),(66,574),(80,582),(90,586.5)],UB=[(x,y+.7) for x,y in MOUTH],LT=[(x,y-.1) for x,y in MOUTH],LB=[(0,637),(15,636),(30,632),(45,625),(60,614),(72,604),(82,595),(90,586.5)])
def close_mouth(im,k):
    """im: the 900 px window at k times the size. Each column's lips are stretched until they meet"""
    x=np.abs((np.arange(900*k)+.5)/k-CX); at=lambda c:np.interp(x,*np.array(c,float).T); T,B,m,u,l=at(LIP['UT'])+6,at(LIP['LB'])-6,at(MOUTH),at(GAP[0]),at(GAP[1]); y=np.repeat(((np.arange(900*k)+.5)/k)[:,None],900*k,1); T=np.minimum(T,u-1); B=np.maximum(B,l+1)
    s=np.where((y>T)&(y<=m),T+(y-T)*(u-T)/np.maximum(m-T,.1),np.where((y>m)&(y<B),B-(B-y)*(B-l)/np.maximum(B-m,.1),y)); s=np.where(x<90,s,y); X=np.repeat((np.arange(900*k)[None]).astype(np.float32),900*k,0); return cv2.remap(im,X,(s*k-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
JAW=[(0,741),(35,736),(70,720),(100,700),(127,680),(151,660),(172,640),(188,620),(213,580),(231,540),(238,500)]
PTS=[((0,452),(0,462)),((0,420),(0,424)),((52,480),(55,487)),((29,493),(29,498)),((0,508),(0,518)),((0,340),(0,340)),((18,400),(14,400)),((37,440),(33,446)),((0,632),(0,651)),((0,670),(0,692)),((50,670),(48,690)),((60,520),(60,530))]
def along(c,n): c=np.asarray(c,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.asarray(n)*s[-1]; return np.stack([np.interp(t,s,c[:,k]) for k in(0,1)],1)
def frac(c): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; return s/s[-1]
def tps(S,T,q,lam=2.):
    f=lambda r2:.5*r2*np.log(np.maximum(r2,1e-9)); k=100.; S,T,q=S/k,T/k,q/k; n=len(S); A=np.zeros((n+3,)*2); A[:n,:n]=f(((S[:,None]-S[None])**2).sum(-1))+lam*1e-4*np.eye(n); A[:n,n:]=np.c_[np.ones(n),S]; A[n:,:n]=A[:n,n:].T; w=np.linalg.solve(A,np.r_[T-S,np.zeros((3,2))]); o=np.zeros_like(q)
    for i in range(0,len(q),4000): u=q[i:i+4000]; o[i:i+4000]=f(((u[:,None]-S[None])**2).sum(-1))@w[:n]+np.c_[np.ones(len(u)),u]@w[n:]
    return o*k
def fit_face(b,Q,sk,M,E,A,soft,T0):
    from scipy.spatial import cKDTree
    b=b.copy(); i=np.where(M['skin'])[0]; m=i[cKDTree(T0[i]).query(T0[i]*[-1,1,1])[1]]; ok=m[np.searchsorted(i,m)]==i; x0=np.median(b[i[ok],0]+b[m[ok],0])/2; b[:,0]-=x0; h=(b[i]+b[m]*[-1,1,1])/2; b[i[ok]]=h[ok]; print('WARP mirrored',ok.mean().round(3),'middle moved mm',round(x0*1000,2))
    for n,o in(('left_eye','right_eye'),): c1,c2=[(b[M[k]].min(0)+b[M[k]].max(0))/2 for k in(n,o)]; c=(c1+c2*[-1,1,1])/2; b[M[n]]+=c-c1; b[M[o]]+=c*[-1,1,1]-c2
    w0=win(b,E); S=[];T=[]; add=lambda s,t:(S.append(np.atleast_2d(s)),T.append(np.atleast_2d(np.asarray(t,float))))
    fs,fk=sk[Q].all(1),M['eye_sockets'][Q].all(1); edge=np.intersect1d(Q[fk],Q[fs&~fk]); ring={}
    ed=np.concatenate([Q[:,[k,(k+1)%4]] for k in range(4)]); inr=np.zeros(len(b),bool); inr[edge]=1; ed=ed[inr[ed].all(1)]
    for n,s in(('left_eye',1),('right_eye',-1)):
        r=edge[b[edge,0]*s>0]; c=b[r].mean(0); nb={k:set() for k in r}; [ (nb[p].add(q),nb[q].add(p)) for p,q in ed if p in nb and q in nb]; st=r[np.argmin(b[r,0]*s)]; L=[st]; seen={st}
        while True:
            z=[k for k in nb[L[-1]] if k not in seen]
            if not z: break
            z=max(z,key=lambda k:b[k,2]) if len(L)==1 else z[0]; L.append(z); seen.add(z)
        L=np.array(L); ring[n]=L; o=np.argmax(b[L,0]*s); print('WARP lid ring',n,len(r),len(L),'outer at',o)
        for seg,tg in((L[:o+1],LID_U),(np.r_[L[o:],L[0]][::-1],LID_L)): t=along(tg,frac(w0[seg])); t[:,0]=CX+s*t[:,0]; add(w0[seg[1:]],t[1:])
    # lips, read off a picture of the mesh
    k=3; F=tris(Q[(sk|M['mouth_sock']|M['teeth']|M['gums'])[Q].all(1)]); Tr,_,Z=raster(w0*k,b[:,1],F,900*k,900*k); t=np.maximum(Tr,0); up=(Tr>=0)&M['upper_lip'][F[t]].all(-1); dn=(Tr>=0)&M['lower_lip'][F[t]].all(-1); cu=np.where((up|dn).any(0))[0]; a0,a1=cu[0],cu[-1]; mid=(a0+a1)/2; hw=(a1-a0)/2; first=lambda m,c:np.where(m[:,c])[0][0]; last=lambda m,c:np.where(m[:,c])[0][-1]; print('WARP mouth half width',hw/k)
    for nm,fn,ms in(('UT',first,up),('UB',last,up),('LT',first,dn),('LB',last,dn)):
        for u in np.linspace(-.93,.93,15):
            c=int(round(mid+u*hw))
            if ms[:,c].any(): add([[c/k,fn(ms,c)/k]],[[CX+u*90,np.interp(abs(u)*90,*np.array(LIP[nm]).T)]])
    for s,c in((-1,a0),(1,a1)): add([[c/k,np.where((up|dn)[:,c])[0].mean()/k]],[[CX+s*90,LIP['UT'][-1][1]]])
    ub=np.mean([T[j][0,1]-S[j][0,1] for j in range(len(S)) if len(S[j])==1 and abs(S[j][0,0]-450)<20 and abs(T[j][0,1]-LIP['UB'][0][1])<2.5])
    # jaw: where the picture falls away behind it, by angle round the mouth
    J=np.array(JAW,float); an=np.arctan2(J[:,1]-560,J[:,0]); rj=np.hypot(J[:,0],J[:,1]-560); o=np.argsort(an); ear=M['ears'][F[t]].any(-1); J0=[]
    for th in np.radians(np.arange(0,91,9)):
        r_=np.arange(60*k,330*k); x=(450*k+r_*np.cos(th)).astype(int); y=(560*k+r_*np.sin(th)).astype(int); z=Z[y,x]; bad=(~np.isfinite(z))|ear[y,x]; bad[2:]|=(z[2:]-z[:-2])>.0035; j=r_[np.argmax(bad)]/k; tr=np.interp(th,an[o],rj[o]); J0.append((round(np.degrees(th)),round(j),round(tr)))
        for s in(1,-1): add([[450+s*(j-2)*np.cos(th),560+(j-2)*np.sin(th)]],[[CX+s*(tr-2)*np.cos(th),560+(tr-2)*np.sin(th)]])
    print('WARP jaw angle, was, wanted',J0)
    for p,q in PTS:
        for s in((1,-1) if p[0] else(1,)): add([[450+s*p[0],p[1]]],[[CX+s*q[0],q[1]]])
    for x in(-300,-200,-100,0,100,200,300):
        for y in(60,150,225): add([[450+x,y]],[[CX+x,y]])
    for s in(1,-1):
        for y in(320,400): add([[450+s*285,y]],[[CX+s*285,y]])
    S,T=np.concatenate(S),np.concatenate(T); d=tps(S,T,w0); fade=1-ss(E[1]+.055,E[1]+.105,b[:,1]); fade=fade*(1-ss(745,860,w0[:,1])); w1=w0+d*fade[:,None]; y1=b[:,1].copy()
    # each eye: a larger, flatter ball with its front where it was, and the lids laid on it
    info={}; inner=np.zeros(len(b),bool)
    for n,s in(('left_eye',1),('right_eye',-1)):
        e=M[n]; c=(b[e].min(0)+b[e].max(0))/2; R=np.linalg.norm(b[e&M['eye_exteriors']]-c,axis=1); R=np.percentile(R,50); Rn=.0185; pole=b[e,1].min(); cn=unwin(np.array([CX+s*IRIS[0],IRIS[1]],float),pole,E); cn=np.array([cn[0],pole+Rn+.0004,cn[2]]); inner|=e
        sag=lambda r,R:R-np.sqrt(R*R-np.minimum(r,.93*R)**2); p=~M['eyes']&(b[:,1]<c[1]+.006); q=unwin(w1,b[:,1],E); r0=np.hypot(b[:,0]-c[0],b[:,2]-c[2]); r1=np.hypot(q[:,0]-cn[0],q[:,2]-cn[2]); kk=(1-ss(1.05*R,2.0*R,r0))*p; y1+=kk*(sag(r1,Rn)-sag(r0,R)+.0004); info[n]=(c,R,cn,Rn); print('WARP eye',n,'radius mm %.1f -> %.1f'%(R*1000,Rn*1000),'centre',(cn*1000).round(1))
    v=unwin(w1,y1,E); rest=~(sk|M['skin']|M['eye_sockets']|M['mouth_sock']); v[rest]=b[rest]; v[rest&~M['eyes'],2]-=ub/K; v[rest&~M['eyes'],0]+=(CX-450)/K
    for n,(c,R,cn,Rn) in info.items(): v[M[n]]=cn+(b[M[n]]-c)*Rn/R
    # the skin round the eyes and beside the bridge is one smooth piece in the reference: no bags, no hollows
    q=win(v,E); rr=np.concatenate(list(ring.values())); dl=cKDTree(v[rr]).query(v)[0]; k=np.zeros(len(b))
    for s in(1,-1): k=np.maximum(k,1-ss(.75,1.15,np.hypot((q[:,0]-CX-s*130)/125,(q[:,1]-338)/80)))
    k*=ss(.0012,.0055,dl)*sk*(v[:,1]<E[1]+.05); k=soft(k,2)
    for _ in range(60): v+=.55*k[:,None]*(A@v-v)
    for n,(c,R,cn,Rn) in info.items():                                     # no lid behind its eyeball
        r=np.hypot(v[:,0]-cn[0],v[:,2]-cn[2]); f_=cn[1]-np.sqrt(np.maximum((Rn*1.012)**2-r*r,0)); k=sk&(r<.99*Rn)&(v[:,1]<cn[1]+.004); lim=f_-np.where(M['eye_sockets'],.0002,.0008); o=k&(v[:,1]>lim)&(dl<.012); print('WARP lids lifted',n,int(o.sum()),'by mm',round(float((v[o,1]-lim[o]).max()*1000),1) if o.any() else 0); v[o,1]=lim[o]
    return v,ring,info
