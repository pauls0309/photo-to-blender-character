"""Lace headdress and two satin bows on the hair -> work/full.blend.   run.sh work/hair.blend headwear"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
rig=bpy.data.objects['Bone rig']; M=np.load(P+'/work/hairvol.npz')['mer']; NA,NS=M.shape[:2]; VB=BVHTree.FromPolygons([tuple(x) for x in M.reshape(-1,3)],[(i*NS+j,((i+1)%NA)*NS+j,((i+1)%NA)*NS+j+1,i*NS+j+1) for i in range(NA) for j in range(NS-1)]); C=np.array([0,-.012,1.530])
def on(b,y0,y1,l=0):                                                       # b from straight up, + to her left; the band leans from y0 at the top to y1 at the ears
    yy=y0+(y1-y0)*(abs(b)/math.radians(80))**2; dr=Vector((math.sin(b),0,math.cos(b))); o=Vector((0,yy,C[2])); h=VB.ray_cast(o+dr*.4,-dr); p=np.array(h[0]) if h[0] is not None else np.array(o+dr*.1); n=np.array(dr); return p+n*(l-.005),n
n=900; bb=np.radians(np.linspace(-72,72,n)); A=np.array([on(b,-.032,.004)[0] for b in bb]); 
for _ in range(60): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
T=unit(np.gradient(A,axis=0)); N=np.array([on(b,0,0)[1] for b in bb]); N=unit(N-T*(N*T).sum(1,keepdims=True)); Bk=np.cross(T,N); Bk*=np.sign(Bk[n//2,1]); end=(ss(0,.10,np.linspace(0,1,n))*ss(1,.90,np.linspace(0,1,n)))
def row(nm,at,h,D,waves,amp,seed,tile,lift=0):
    o=ruffle(nm,A+at[0]*N+at[1]*Bk,Bk*(1 if D[1]>0 else -1),D[0]*N+D[1]*Bk,h,hlace(),waves,amp,.10,False,12,tile,seed,.16,full=1.35,power=.85,lift=lift); v=np.array([x.co for x in o.data.vertices]).reshape(12,n,3); k_=max(round(np.linalg.norm(np.diff(A,axis=0),axis=1).sum()*1.35/tile),1)*4; sc_=.80+.20*np.abs(np.sin(np.pi*k_*np.linspace(0,1,n))); v=v[0]+(v-v[0])*((.62+.38*end)*(1-(1-sc_)[None,:]*np.linspace(0,1,12)[:,None]**3))[...,None]; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
# the back row: nine scalloped petals, each its own cupped piece of lace, overlapping like tiles
s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; NP=8; lim=math.radians(63); on_=np.where(np.abs(bb)<lim)[0]; l0,l1=s_[on_[0]],s_[on_[-1]]; pit=(l1-l0)/NP; ip=lambda F_,x:np.stack([np.interp(x,s_,F_[:,k]) for k in range(3)],-1)
for i in range(NP):
    c=l0+(i+.5)*pit; e=abs(i-(NP-1)/2)/((NP-1)/2); hgt=.0480*(1-.24*e**2); hw=pit*.60; su=np.linspace(-1,1,25); sv=np.linspace(0,1,17); g_=[]; uv_=[]
    for v_ in sv:
        x=c+su*hw*(.72+.30*np.sin(np.pi*min(1,v_*.62+.06))); a_,n_,b_=ip(A,x),unit(ip(N,x)),unit(ip(Bk,x)); top=hgt*(1-.30*np.abs(su)**2.6); cup=.0075*v_*(1-1.7*su**2)+.0022*v_*np.sin(su*3*np.pi)*(1-su**2); lean=.44+.20*v_; g_.append(a_+n_*(.004+top*v_*.88)[:,None]+b_*(.0045+.0016*(i%2)+top*v_*lean-cup)[:,None]); uv_.append(np.stack([(i+(su+1)/2)/4,np.full(25,1-v_)],1))
    grid('Headdress petal %d'%(i+1),g_,hlace(),uvs=np.array(uv_),sub=1)
    ue=np.linspace(-1,1,140); ve=1-(46+110*(1-np.sin(np.pi*(ue+1)/2)**.75))/1024; gg=np.array(g_); vi=ve*16; vj=np.minimum(vi.astype(int),15); ui=(ue+1)*12; uj=np.minimum(ui.astype(int),23); fv,fu=(vi-vj)[:,None],(ui-uj)[:,None]; ed_=(gg[vj,uj]*(1-fu)+gg[vj,uj+1]*fu)*(1-fv)+(gg[vj+1,uj]*(1-fu)+gg[vj+1,uj+1]*fu)*fv; out_=unit(ed_-a_.mean(0)); lin_=np.array([[(gg[min(int(vv*q_),15),j_]*(1-(vv*q_-min(int(vv*q_),15)))+gg[min(int(vv*q_),15)+1,j_]*(vv*q_-min(int(vv*q_),15)))-ip(Bk,np.array([c]))[0]*(-.0016) for j_,vv in enumerate(np.interp(np.linspace(-1,1,25),ue,ve*15.2))] for q_ in np.linspace(0,1,9)]); grid('Headdress petal lining %d'%(i+1),lin_,mat('White petal voile',(.97,.92,.92),.85,.2,'weave',.3,.0003,sss=.4),uv=(16,16),sub=1); pic_=np.abs(np.sin(np.pi*13*(ue+1)/2)); tube('Headdress petal cord %d'%(i+1),ed_+out_*(.0013*pic_)[:,None],.0008+.0004*pic_,cordw(),6)
keep_=(A,N,Bk,n,end); m_=np.abs(bb)<math.radians(56); A,N,Bk=A[m_],N[m_],Bk[m_]; n=len(A); end=(ss(0,.10,np.linspace(0,1,n))*ss(1,.90,np.linspace(0,1,n))); row('Headdress lace, front',(.004,-.004),.041,(.66,-.75),11,.0110,5,.105,.004); A,N,Bk,n,end=keep_          # stops short of the bows
# the black ribbon the lace is sewn to
w=np.linspace(-1,1,9); grid('Headdress ribbon',np.array([A+N*(.0062+.0010*(1-x**2))+Bk*(.0068*x-.001) for x in w]),satin(),uv=(20,20),thick=.0008); 
for s_ in(-1,1): tube('Headdress ribbon stitching',A+N*.0072+Bk*(.0052*s_-.001),.0004,cord(),5)
def fr(sd):
    p,n_=on(sd*math.radians(73),-.034,.003,.018); e3=unit(n_*[1,1,.15]+np.array([0,-.55,0])); e2=unit(np.array([0,0,1.])-e3*e3[2]); e1=np.cross(e2,e3); return p,e1,e2,e3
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
        def loop(nm,L,w0,w1,up,back,puff,pt):                          # out in front, round the end, back behind; the end is a soft round, the upper corner drawn to a point
            t=np.linspace(0,1,44); c=np.linspace(-1,1,21); g_=np.sin(np.pi*t); ca,sa=math.cos(up),math.sin(up); G=[]
            for x in c:
                X=L*g_**.80*(1-.13*abs(x)**2.4+pt*.10*max(x,0)**3); W_=(w0+(w1-w0)*g_**.90)*x; D_=(.0105*np.cos(np.pi*t)*g_**.5+puff*(1-x*x)*g_*np.where(t<.5,1,-.45)+.0012*np.cos(x*4*np.pi)*(1-g_)**1.5+.0009*np.cos(x*5*np.pi+1)*g_*(1-g_)*3)-back; G.append(p+(q*(X*ca-W_*sa))[:,None]*e1+(X*sa+W_*ca)[:,None]*e2+(D_+.0095)[:,None]*e3)
            grid(nm,np.array(G),satin(),uv=(20,20),thick=.0010,sub=1)
        loop(f'Bow loop {s}{q}',.053,.0055,.0215,math.radians(15),0.,.0075,1.); loop(f'Bow lower loop {s}{q}',.045,.0050,.0150,math.radians(-36),.0060,.0045,-.4)
        tl=np.linspace(0,1,34); x=q*(.0035+.0165*tl**.9); y=-.004-.098*tl; ln=.0062-.0030*tl+.0030*np.sin(tl*4.4+q); wd=.0050+.0128*ss(0,.62,tl); tail=np.stack([x,y,ln-.0010*q],1); ribbon(f'Bow tail {s}{q}',tail,wd,e1,e2,e3,p,folds=.0015*(1-tl)**1.6+.0002,wdir=np.array([1.,q*.10,0]))
        cx=np.linspace(-1.03,1.03,40); tv=np.linspace(-.42,.58,9); H_=.025; G=[]; U_=[]
        for v_ in tv: o_=tail[-1]+cx[:,None]*wd[-1]*np.array([1.,q*.10,0])+np.array([0,-H_*v_,.0021]); G.append(p+o_[:,:1]*e1+o_[:,1:2]*e2+o_[:,2:3]*e3); U_.append(np.stack([(cx+1.03)/2.06*.6667,np.full(40,1-(v_+.42))],1))
        grid(f'Bow tail lace {s}{q}',G,trim(),uvs=np.array(U_))
    a=np.linspace(0,2*np.pi,28,endpoint=False); xs_=np.linspace(-1,1,13); K=[]
    for x in xs_: rr=.0088*(1+.10*np.cos(x*3*np.pi)+.16*x**2); K.append([p+e3*(.0085+np.cos(b)*rr*.78)+e1*(np.sin(b)*rr)*.88+e2*(x*.0125) for b in a])
    grid('Bow knot '+s,K,satin(),True,(20,20),sub=1)
    sl=[(0,.010,.002),(-.010*sd,.022,.006),(-.016*sd,.036,.004),(-.006*sd,.043,.001),(.006*sd,.034,-.001),(.004*sd,.020,.0),(0,.010,.002)]; q_=np.array(sl,float)
    for _ in range(3): q_=np.concatenate([q_[:1],np.stack([.75*q_[:-1]+.25*q_[1:],.25*q_[:-1]+.75*q_[1:]],1).reshape(-1,3),q_[-1:]])
    q_=resample(q_,50)[0]; grid('Bow small loop '+s,np.array([p+q_[:,:1]*e1+q_[:,1:2]*e2+q_[:,2:3]*e3+e3*z for z in(-.004,-.002,0,.002,.004)]),satin(),uv=(20,20),thick=.0007)
# the hair goes behind the bows, not through them: nothing may stand further out than the back of the satin
def behind(q):
    for sd in(1,-1):
        p,e1,e2,e3=fr(sd); r=q-p; x,y,z=r@e1,r@e2,r@e3; away=np.hypot(np.maximum(np.abs(x)-(.034+.022*ss(-.045,-.025,y)),0),np.maximum(np.abs(y+.040)-.085,0)); lim=.0035+1.3*away; k=(z>lim)&(z<.09)&(away<.05); q=q+(np.where(k,lim-z,0)[...,None])*e3
    return q
hc=bpy.data.objects['Hair'].data; q=np.empty(len(hc.points)*3,np.float32); hc.position_data.foreach_get('vector',q); q=q.reshape(-1,3); q1=behind(q); print('HEADWEAR hair points tucked behind bows',int((np.abs(q1-q).max(1)>1e-5).sum())); hc.position_data.foreach_set('vector',q1.astype(np.float32).ravel()); d=dict(np.load(P+'/work/hairguides.npz')); d['g']=behind(d['g']); np.savez(P+'/work/hairguides.npz',**d)
names=[x.name for x in rig.data.bones]
for o in coll('Outfit').objects:
    if o.name.startswith(('Headdress','Bow')) and o.parent is None: skin(o,rig,np.zeros((1,3)),None,names,'head')
print('HEADWEAR done'); bpy.ops.wm.save_as_mainfile(filepath=P+'/work/full.blend')
