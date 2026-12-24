"""Lace headdress and two satin bows on the hair -> work/full.blend.   run.sh work/hair.blend headwear"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
rig=bpy.data.objects['Bone rig']; M=np.load(P+'/work/hairvol.npz')['mer']; NA,NS=M.shape[:2]; VB=BVHTree.FromPolygons([tuple(x) for x in M.reshape(-1,3)],[(i*NS+j,((i+1)%NA)*NS+j,((i+1)%NA)*NS+j+1,i*NS+j+1) for i in range(NA) for j in range(NS-1)]); C=np.array([0,-.012,1.530])
def on(b,y0,y1,l=0):                                                       # b from straight up, + to her left; the band leans from y0 at the top to y1 at the ears
    yy=y0+(y1-y0)*(abs(b)/math.radians(80))**2; dr=Vector((math.sin(b),0,math.cos(b))); o=Vector((0,yy,C[2])); h=VB.ray_cast(o+dr*.4,-dr); p=np.array(h[0]) if h[0] is not None else np.array(o+dr*.1); n=np.array(dr); return p+n*(l-.005),n
n=900; bb=np.radians(np.linspace(-79,79,n)); A=np.array([on(b,-.036,-.008)[0] for b in bb]); 
for _ in range(60): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
T=unit(np.gradient(A,axis=0)); N=np.array([on(b,0,0)[1] for b in bb]); N=unit(N-T*(N*T).sum(1,keepdims=True)); Bk=np.cross(T,N); Bk*=np.sign(Bk[n//2,1]); end=(ss(0,.10,np.linspace(0,1,n))*ss(1,.90,np.linspace(0,1,n)))
def row(nm,at,h,D,waves,amp,seed,tile,lift=0):
    o=ruffle(nm,A+at[0]*N+at[1]*Bk,Bk*(1 if D[1]>0 else -1),D[0]*N+D[1]*Bk,h,hlace(),waves,amp,.10,False,12,tile,seed,.16,full=1.35,power=.85,lift=lift); v=np.array([x.co for x in o.data.vertices]).reshape(12,n,3); k_=max(round(np.linalg.norm(np.diff(A,axis=0),axis=1).sum()*1.35/tile),1)*4; sc_=.80+.20*np.abs(np.sin(np.pi*k_*np.linspace(0,1,n))); v=v[0]+(v-v[0])*((.62+.38*end)*(1-(1-sc_)[None,:]*np.linspace(0,1,12)[:,None]**3))[...,None]; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
row('Headdress lace, back',(.004,.006),.046,(.90,.46),12,.0058,3,.165); row('Headdress lace, middle',(.005,.001),.037,(.90,.05),16,.0050,8,.124); row('Headdress lace, front',(.004,-.006),.033,(.62,-.78),16,.0054,5,.124,.004)
# the black ribbon the lace is sewn to
w=np.linspace(-1,1,9); grid('Headdress ribbon',np.array([A+N*(.0062+.0010*(1-x**2))+Bk*(.0068*x-.001) for x in w]),satin(),uv=(20,20),thick=.0008); 
for s_ in(-1,1): tube('Headdress ribbon stitching',A+N*.0072+Bk*(.0052*s_-.001),.0004,cord(),5)
def fr(sd):
    p,n_=on(sd*math.radians(66),-.036,-.012,.011); e3=unit(n_*[1,1,.15]+np.array([0,-.22,0])); e2=unit(np.array([0,0,1.])-e3*e3[2]); e1=np.cross(e2,e3); return p,e1,e2,e3
def ribbon(nm,mid,wd,e1,e2,e3,p,m=None,folds=0,uv=(20,20),wdir=None):
    """mid[k,3] centre line and wd[k] half width in the bow's own axes; folds: gathers that die away"""
    k=len(mid); c=np.linspace(-1,1,17); G=[]
    for x in c:
        q=mid.copy(); q[:,1]+=x*wd if wdir is None else 0; 
        if wdir is not None: q+=x*wd[:,None]*wdir
        q[:,2]+=folds*np.cos(x*3*np.pi); G.append(p+q[:,:1]*e1+q[:,1:2]*e2+q[:,2:3]*e3)
    return grid(nm,np.array(G),m or satin(),uv=uv,thick=.0009,sub=1)
for sd,s in((1,'L'),(-1,'R')):
    p,e1,e2,e3=fr(sd); t=np.linspace(0,1,40)
    for q in(1,-1):
        g_=np.sin(np.pi*t); L=.056 if q*sd<0 else .052; x=q*L*g_**.85*(1-.12*(t-.5)); dep=.0165*np.cos(np.pi*t)*g_**.55+.007; y=-.0075*g_+.006*g_*(t-.5); wd=.0065+.0215*g_**1.0*(1-.22*np.clip(g_-.8,0,1)*5*0); ribbon(f'Bow loop {s}{q}',np.stack([x,y,dep],1),wd,e1,e2,e3,p,folds=.0010*(1-g_**2))
        tl=np.linspace(0,1,30); x=q*(.004+.020*tl**1.1); y=-.004-.096*tl; ln=.0045-.004*tl+.0035*np.sin(tl*5+q); wd=.0060+.0135*ss(0,.7,tl); tail=np.stack([x,y,ln-.0015*q],1); ribbon(f'Bow tail {s}{q}',tail,wd,e1,e2,e3,p,folds=.0012*(1-tl)+.0005,wdir=np.array([1.,q*.12,0]))
        cx=np.linspace(-1,1,120); base=np.array([tail[-1]+u*wd[-1]*1.05*np.array([1.,q*.12,0])+[0,.003,.0005*np.cos(u*3*np.pi)+.0008] for u in cx]); Cn=p+base[:,:1]*e1+base[:,1:2]*e2+base[:,2:3]*e3; ruffle(f'Bow tail lace {s}{q}',Cn,e3,-e2,.019,hlace(),5,.0014,.08,False,7,.042,20+q,.4,full=1.,vtop=.52)
        tube(f'Bow tail lace cord {s}{q}',Cn+e3*.0008,.0009,whitec(),6)
    a=np.linspace(0,2*np.pi,28,endpoint=False); xs_=np.linspace(-1,1,13); K=[]
    for x in xs_: rr=.0088*(1+.10*np.cos(x*3*np.pi)+.16*x**2); K.append([p+e3*(.0085+np.cos(b)*rr*.78)+e1*(np.sin(b)*rr)*.95+e2*(x*.0118) for b in a])
    grid('Bow knot '+s,K,satin(),True,(20,20),sub=1)
    sl=[(0,.010,.002),(-.010*sd,.022,.006),(-.016*sd,.036,.004),(-.006*sd,.043,.001),(.006*sd,.034,-.001),(.004*sd,.020,.0),(0,.010,.002)]; q_=np.array(sl,float)
    for _ in range(3): q_=np.concatenate([q_[:1],np.stack([.75*q_[:-1]+.25*q_[1:],.25*q_[:-1]+.75*q_[1:]],1).reshape(-1,3),q_[-1:]])
    q_=resample(q_,50)[0]; grid('Bow small loop '+s,np.array([p+q_[:,:1]*e1+q_[:,1:2]*e2+q_[:,2:3]*e3+e3*z for z in(-.004,-.002,0,.002,.004)]),satin(),uv=(20,20),thick=.0007)
names=[x.name for x in rig.data.bones]
for o in coll('Outfit').objects:
    if o.name.startswith(('Headdress','Bow')) and o.parent is None: skin(o,rig,np.zeros((1,3)),None,names,'head')
print('HEADWEAR done'); bpy.ops.wm.save_as_mainfile(filepath=P+'/work/full.blend')
