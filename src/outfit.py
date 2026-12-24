"""Blouse, sleeves, jabot, skirt, shorts, socks, boots -> work/outfit.blend.   run.sh work/body.blend outfit"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
b,rig,names,V,W,ok,T=body_data(); rng=np.random.default_rng(4)
armw=W[:,[i for i,n in enumerate(names) if any(k in n for k in('upperarm','lowerarm','wrist','finger','metacarpal'))]].sum(1); legL=W[:,[i for i,n in enumerate(names) if any(k in n for k in('upperleg','lowerleg','foot','toe')) and n.endswith('.L')]].sum(1)
tors=T[(armw[T]<.5).all(1)]; at=slicer(V,tors); NTH=192; th=np.arange(NTH)/NTH*2*np.pi-np.pi/2      # column 0 is the front centre
# ---- blouse body. Below the armpit its outline is the reference's; above, the body's own shoulders
yb=np.array([240,250,260,270,280,290,300,310,320,330,340,350,358]); wa=np.array([107,100,99,93,89,88.5,89.5,96,107,115,126,140,150])/2*S; fr=Y(np.array([594,598,600.5,601,601,600.5,600.5,600,600,599,598,592,589])); bk=Y(np.array([694,690,688,686,685,685,685,685,688,694,700,707,711]))
zr=np.r_[np.linspace(Z(358),Z(240),44),np.linspace(Z(240),1.392,40)[1:]]; G=[]
for z in zr:
    h=hull(at(z)); lo,hi=h.min(0),h.max(0); c=np.array([0,(lo[1]+hi[1])/2]); r=radii(h,c,th)+.005; q=c+r[:,None]*np.stack([np.cos(th),np.sin(th)],1); k=ss(1.225,1.29,z); py=854-z/S
    A,f,bb=[np.interp(py,yb,a) for a in(wa,fr,bk)]; e=np.stack([np.where(1,A,0)*np.sign(np.cos(th))*np.abs(np.cos(th))**.92,(f+bb)/2+(bb-f)/2*np.sin(th)],1)
    s=q.copy(); s[:,0]*=A/np.abs(q[:,0]).max(); y0,y1=q[:,1].min(),q[:,1].max(); s[:,1]=f+(q[:,1]-y0)/(y1-y0)*(bb-f); s=.45*s+.55*e; G.append(np.c_[s*(1-k)+q*k,np.full(NTH,z)])
G=np.array(G); 
for _ in range(5): G[1:-1,:,:2]=.25*G[:-2,:,:2]+.5*G[1:-1,:,:2]+.25*G[2:,:,:2]; G[:,:,:2]=.25*np.roll(G,1,1)[:,:,:2]+.5*G[:,:,:2]+.25*np.roll(G,-1,1)[:,:,:2]
d=np.minimum(np.abs(np.arange(NTH)),NTH-np.arange(NTH))/NTH; dip=.012*np.exp(-(d/.03)**2)                      # hem comes to a point in front
G[:,:,2]-=dip*np.linspace(1,0,len(G))[:,None]**3
wr=(noise1(NTH,26,3)[None]*np.exp(-((zr-Z(300))/.035)**2)[:,None]+noise1(NTH,18,9)[None]*np.exp(-((zr-Z(335))/.03)**2)[:,None])*.0011; cen=G[:,:,:2].mean(1,keepdims=True); nr=unit(G[:,:,:2]-cen); G[:,:,:2]+=nr*(wr*ss(.02,.05,d))[...,None]
ztop=1.374+.012*np.sin(th); G2=np.empty_like(G)                                   # neckline: lower in front
for j in range(NTH):
    zj=G[:,j,2]; zn=zj[0]+(ztop[j]-zj[0])*np.linspace(0,1,len(G)); G2[:,j]=np.stack([np.interp(zn,zj,G[:,j,i]) for i in range(3)],1)
G=G2; tp=1-.36*ss(1.312,1.374,G[:,:,2])**1.3; cc=np.array([0,G[-1,:,1].mean()-.004]); G[:,:,:2]=cc+(G[:,:,:2]-cc)*tp[...,None]; nk=resample(G[-1],480,True)[0]; Nk=unit((nk-nk.mean(0))*[1,1,0])
grid('Collar band',[nk+[0,0,-.003]+Nk*.0004,nk+[0,0,-.002]+Nk*.0026,nk+[0,0,.004]+Nk*.0022,nk+[0,0,.010]-Nk*.0006,nk+[0,0,.0105]-Nk*.002,nk+[0,0,.004]-Nk*.001],cotton(),True,(16,16),flip=True)
ruffle('Collar lace',nk+[0,0,.007]-Nk*.0002,Nk,[0,0,1],.021,blace(),26,.0014,.05,True,8,.075,5,full=1.); ruffle('Collar frill',nk+[0,0,.001]+Nk*.003,Nk,[0,0,-1],.017,blace(),34,.0022,.75,True,8,.075,6,full=1.2)
blouse=grid('Blouse',G[::-1],cotton(),True,(16,16),thick=.0015,sub=1)
BT=BVHTree.FromPolygons([tuple(x) for x in G.reshape(-1,3)],[(r*NTH+c,r*NTH+(c+1)%NTH,(r+1)*NTH+(c+1)%NTH,(r+1)*NTH+c) for r in range(len(G)-1) for c in range(NTH)])
def onfront(x,z,lift=.0,back=False):
    h=BT.ray_cast(Vector((x,.6 if back else -.6,z)),Vector((0,-1 if back else 1,0))); 
    if h[0] is None: h=BT.find_nearest(Vector((x,.1 if back else -.1,z)))
    n=np.array(h[1]); n=n*(np.sign(n[1])*(1 if back else -1) or 1); return np.array(h[0])+n*lift,n
def seam(n,pts,back=False,r=.00055):
    q=resample(pts,60)[0]; tube(n,np.array([onfront(x,z,.0012,back)[0] for x,z in q]),r,cord(),6)
for sg,s in((1,'L'),(-1,'R')):
    seam('Seam front '+s,[(sg*.074,1.225),(sg*.058,1.17),(sg*.050,1.12),(sg*.056,1.06),(sg*.072,1.00)]); seam('Seam front inner '+s,[(sg*.040,1.215),(sg*.032,1.16),(sg*.028,1.115),(sg*.032,1.06),(sg*.040,1.0)])
    seam('Seam back '+s,[(sg*.085,1.26),(sg*.060,1.20),(sg*.042,1.12),(sg*.046,1.06),(sg*.060,1.0)],True)
seam('Seam back centre',[(0,1.33),(0,1.2),(0,1.1),(0,1.0)],True)
# placket and buttons
zp=np.linspace(1.355,Z(362)+.004,70); PL=[]
for z in zp: PL.append([onfront(x,z,.0030 if abs(x)<.0085 else .0010)[0] for x in np.array([-.0098,-.0088,-.008,0,.008,.0088,.0098])])
grid('Placket',PL,cotton(),uv=(16,16),sub=1,flip=True)
for x in(-.0066,.0066): tube('Placket stitching',[onfront(x,z,.0034)[0] for z in zp],.0004,cord(),5)
for i,py in enumerate((181,200,221,242,264,286,309,332)):
    p,n=onfront(0,Z(py),.0055); ball('Button %d'%(i+1),p,.0048,button(),16,sq=(1,.72,1))
# hem trim: a short scalloped frill
k=np.arange(384)/384*NTH; lo=np.stack([np.interp(k,np.arange(NTH+1),np.r_[G[0,:,i],G[0,0,i]]) for i in range(3)],1); cn=lo.mean(0); N=unit((lo-cn)*[1,1,0]); ruffle('Blouse hem lace',lo+[0,0,.004]+N*.0012,N,[0,0,-1],.014,blace(),46,.0014,.35,True,5,.085,3,col='Outfit')
ruffle('Blouse hem band',lo+[0,0,.006]+N*.0014,N,[0,0,-1],.0065,cotton(),0,0,.3,True,3,seed=2)
# ---- jabot: rows of black lace, each a deep U either side of the placket
def frill(nm,pts,h,waves,seed,amp=.0042,lift=.004,m=lambda:blace()):
    q=resample(pts,260)[0]; C=[];N=[]
    for x,z in q: a,n=onfront(x,z,lift); C.append(a); N.append(n)
    C,N=np.array(C),np.array(N); 
    for _ in range(6): N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=unit(N); t=unit(np.gradient(C,axis=0)); D=np.cross(t,N); D=D*np.sign((D@np.array([0,0,-1.])).sum()); D=unit(D+np.array([0,0,-.55])); return ruffle(nm,C,N,D,h,m(),waves,amp,.42,False,8,.09,seed,full=1.5)
for sg,s in((1,'L'),(-1,'R')):
    for i,(x0,z0,x1,z1,h) in enumerate(((.070,1.335,.058,1.232,.024),(.054,1.345,.044,1.218,.023),(.038,1.350,.030,1.204,.021),(.023,1.352,.016,1.192,.018))):
        frill('Jabot frill %s%d'%(s,i+1),[(sg*x0,z0),(sg*(x0+.003),z0*.6+z1*.4),(sg*x1,z1+.022),(sg*(x1*.55+.004),z1),(sg*.0105,z1-.010)],h,15-2*i,10*i+(sg>0),.0042,.0025+.0022*i)
    frill('Placket frill '+s,[(sg*.0105,1.35),(sg*.0105,1.195)],.013,14,60+sg,.003,.006)
# ---- sleeves: puff on the upper arm
J=lambda n:np.array(rig.data.bones[n].head_local)
for sg,s in((1,'L'),(-1,'R')):
    a,e=J('upperarm01.'+s),J('lowerarm01.'+s); ax=unit(e-a); u=unit(np.cross(ax,[0,1.,0]))*1.; u=u if u[0]*sg>0 else -u; w=np.cross(ax,u); nt=160; t=np.arange(nt)/nt*2*np.pi; prof=[(-.052,.030,.0),(-.046,.046,.2),(-.032,.0585,.45),(-.012,.0655,.8),(.012,.0700,1),(.040,.0715,1),(.066,.0700,1),(.088,.0640,.9),(.102,.0540,.75),(.110,.0460,.5),(.113,.0425,.25)]
    tt=np.linspace(0,1,34); pr=np.array(prof); q=np.stack([np.interp(tt,np.linspace(0,1,len(pr)),pr[:,i]) for i in range(3)],1)
    for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    f1=np.sin(2*np.pi*22*np.arange(nt)/nt+1.0*noise1(nt,15,7+sg)); f1=f1*(1+.4*noise1(nt,11,8+sg)); f2=np.sin(2*np.pi*30*np.arange(nt)/nt+1.1*noise1(nt,19,17+sg)); big=noise1(nt,9,27+sg); R=[]
    for k,(d_,r,_) in enumerate(q):
        x=k/(len(q)-1); top=ss(.62,.05,x); bot=ss(.40,.97,x); rr=r+.0030*f1*top*ss(0,.12,x)+.0026*f2*bot*ss(1.,.93,x)+.0020*big*np.sin(np.pi*x); up=np.cos(t); rr=rr*(1+.05*up*np.sin(np.pi*x)); c=a+ax*d_+np.array([-sg*.008*ss(.02,-.04,d_),-.002,0]); shear=.012*ss(.35,.1,x); R.append(c+(u[None]*np.cos(t)[:,None]+w[None]*np.sin(t)[:,None])*rr[:,None]-ax*(shear*np.clip(up,-1,1))[:,None])
    grid('Sleeve '+s,R,cotton(),True,(16,16),thick=.0012,sub=1,flip=sg<0)
    cu=[a+ax*d_+(u[None]*np.cos(t)[:,None]+w[None]*np.sin(t)[:,None])*r-np.array([0,.002,0]) for d_,r in((.1105,.0420),(.1115,.0442),(.120,.0446),(.130,.0442),(.1375,.0436),(.1385,.0420),(.134,.0412))]; grid('Cuff '+s,cu,cotton(),True,(16,16),sub=1,flip=sg<0)
    for d_ in(.1135,.1355): tube('Cuff stitching '+s,a+ax*d_+(u[None]*np.cos(t)[:,None]+w[None]*np.sin(t)[:,None])*.0451-np.array([0,.002,0]),.0004,cord(),5,True)
# ---- skirt: two black tiers, each with a white frill under its edge
n=1080; ang=np.arange(n)/n*2*np.pi-np.pi/2; sk=[]
def ell(a,f,bb): x=a*np.sign(np.cos(ang))*np.abs(np.cos(ang))**.95; return np.stack([x,(f+bb)/2+(bb-f)/2*np.sin(ang)],1)
def tier(nm,rows,m,waves,amp,seed,thick=.0012,pw=.8,fold=.35):
    """rows: (pixel height, half width px, side front px, side back px) from the reference"""
    r=np.array(rows,float); v=np.linspace(0,1,18); q=np.stack([np.interp(v,np.linspace(0,1,len(r)),r[:,i]) for i in range(4)],1); ph=waves*(ang+np.pi/2)+.9*noise1(n,int(waves*.7),seed); am=1+.45*noise1(n,int(waves*.6),seed+1); wv=(np.sin(ph)+.25*np.sin(2*ph+.8))*am; O=[]
    for i,(py,a,f,bb) in enumerate(q):
        e=ell(a*S,Y(f),Y(bb)); N=unit(np.stack([np.cos(ang),np.sin(ang)],1)); tn=np.stack([-N[:,1],N[:,0]],1); A=amp*(.18+.82*v[i]**pw); O.append(np.c_[e+N*(A*wv)[:,None]+tn*(fold*A*np.sin(2*ph)*am)[:,None],np.full(n,Z(py))-.0035*v[i]*noise1(n,int(waves*.6),seed+1)])
    o=grid(nm,O,m,True,(12,12),thick=thick); sk.append(o); return np.array(O)
tier('Skirt lining',[(334,57,602,694),(352,62,600,704),(400,78,592,722),(440,95,584,734)],skirtm(),40,.003,5)
B2=tier('Skirt tier 2, black',[(384,74,597,722),(400,86,588,731),(425,99,580,737),(454,110,572,743)],skirtm(),44,.0062,41)
B1=tier('Skirt tier 1, black',[(338,56.5,602,696),(350,68,593,708),(370,82,587,722),(393,91,581,731)],skirtm(),44,.0058,51)
def under(nm,O,drop,seed):                       # the frill keeps the black tier's folds, a little inside them, then ripples more finely below its edge
    N_=np.c_[np.cos(ang),np.sin(ang),0*ang]; dn=unit(O[-1]-O[-5]); a_=1+.35*noise1(n,60,seed); fine=np.sin(88*(ang+np.pi/2)+.8*noise1(n,70,seed+1))*a_; rows=[O[16]-N_*.0062,O[17]-N_*.0050-[0,0,.0005]]+[O[-1]-N_*(.0048-.0055*t)+dn*drop*t+N_*(.0024*t*fine)[:,None] for t in np.linspace(.12,1,9)]; rows=np.array(rows); rows[-1,:,2]+=.0012*a_; sk.append(grid(nm,rows,whitec(),True,(12,12),thick=.0008,offset=-1)); return rows
W1=under('Skirt frill 1, white',B1,.034,21); W2=under('Skirt frill 2, white',B2,.036,31)
for nm,w_ in(('1',W1),('2',W2)): e=w_[-1]-[0,0,.0004]; tube('Skirt frill edge '+nm,e,.0009,whitec(),5,True)
# ---- shorts under the skirt, cut from the body
q=np.array([p.vertices[:] for p in b.data.polygons if len(p.vertices)==4]); q=q[ok[q].all(1)]; zc=V[q][:,:,2]; q=q[(zc.min(1)>.775)&(zc.max(1)<1.04)&(armw[q].max(1)<.1)]; nm=np.array([v.normal for v in b.data.vertices]); ids,inv=np.unique(q,return_inverse=True); sh=mesh('Shorts',V[ids]*[1,1,1]+nm[ids]*.0035,inv.reshape(-1,4),skirtm(),V[ids][:,[0,2]]*12); sh.modifiers.new('Subdivision','SUBSURF').render_levels=1
sp=np.array([x.co for x in sh.data.vertices]); 
for x,p in zip(sh.data.vertices,sp):
    k=1-.22*ss(.93,1.03,p[2]); x.co=(p[0]*k,-.062+(p[1]+.062)*(1-.1*ss(.93,1.03,p[2])),p[2])
# ---- legs: socks, three lace frills, boots
for sg,s in((1,'L'),(-1,'R')):
    Lg=T[(V[T][:,:,0]*sg>0).all(1)]; al=slicer(V,Lg); nt=96; t=np.arange(nt)/nt*2*np.pi-np.pi/2
    def leg(z,ease):
        h=hull(al(z)); c=(h.min(0)+h.max(0))/2; return c,radii(h,c,t)+ease
    R=[]
    for z in np.r_[np.linspace(.497,.485,3),np.linspace(.475,.20,36)]: c,r=leg(z,.0022+.0010*(z>.484)); R.append(np.c_[c+r[:,None]*np.stack([np.cos(t),np.sin(t)],1),np.full(nt,z)])
    R=np.array(R); 
    for _ in range(2): R[1:-1,:,:2]=(R[:-2,:,:2]+2*R[1:-1,:,:2]+R[2:,:,:2])/4
    grid('Sock '+s,R,knit(),True,(16,16),thick=.001,sub=1); cx,cy=leg(.49,0)[0]
    for i,(py,h) in enumerate(((608,.056),(633,.056),(658,.058))):
        z=Z(py); c,r=leg(z,.0048); m=720; tt=np.arange(m)/m*2*np.pi-np.pi/2; r=np.interp(np.arange(m)/m*nt,np.arange(nt+1),np.r_[r,r[0]]); N=np.stack([np.cos(tt),np.sin(tt),0*tt],1); C=np.c_[c+r[:,None]*N[:,:2],np.full(m,z)]
        ruffle('Sock frill %s%d'%(s,i+1),C,N,[0,0,-1],h,wlace2(),17,.0055,.24,True,14,.15,70+i*3+(sg>0),.55,full=1.5,lift=.004,power=.65,hvar=.03); ruffle('Sock frill lining %s%d'%(s,i+1),C-N*.0008,N,[0,0,-1],h*.80,mat('White voile',(.80,.75,.755),.85,.2,'weave',.3,.0003),17,.0050,.23,True,12,None,70+i*3+(sg>0),.55,lift=.0035,power=.65)
        tube('Sock frill cord %s%d'%(s,i+1),C+N*.001+[0,0,.0005],.0016,whitec(),6,True)
    # boots. Outline by height: front, back (side panel) and half width (front panel) read off the reference
    cx=.078*sg; H=np.array([(236,642,692,20.5),(735,641.5,692,20.5),(745,641,691,20.5),(760,640,690,20),(775,638.5,690,19.5),(785,636,692,19.5),(793,630.5,695,19.8),(800,624,697.5,20.5),(806,617,699.5,21.5),(810,608,700,22.5),(813,599,700.5,23.5),(816,591.5,701,24.2),(819,586.5,701.5,24.8),(823,583,701.8,25.2),(828,581.2,702,25.5),(834,580.5,702,25.5)],float)[1:]
    pyr=np.r_[735,np.linspace(737,806,30),np.linspace(807,822,24),np.linspace(823,834,8)]; q=np.stack([np.interp(pyr,H[:,0],H[:,i]) for i in range(4)],1)
    for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    nb=128; t=np.arange(nb)/nb*2*np.pi-np.pi/2; plan=lambda y:np.interp(y,[-.186,-.165,-.125,-.09,-.045,0,.035,.058],[.80,.93,1.,.95,.78,.74,.76,.70])
    def ring(py,f,bb,hw,grow=0.):
        f,bb,hw=Y(f)-grow,Y(bb)+grow,hw*S+grow; k=ss(790,812,py); mid=(f+bb)/2; sn=np.sin(t); y=mid+(bb-f)/2*np.sign(sn)*np.abs(sn)**(1-.12*k); x=np.cos(t); x=np.sign(x)*np.abs(x)**(1-.38*k); inn=.0035*k*np.exp(-((y+.10)/.05)**2)*(-sg); return np.c_[cx+x*hw*((1-k)+k*plan(y))+inn*0,y,np.full(nb,Z(py))]
    U=np.array([ring(*r) for r in q]); cr=sum(np.exp(-((q[:,0]-p0)/2.2)**2)*a0 for p0,a0 in((781,.0016),(788,.0020),(795,.0014))); U[:,:,:2]+=(unit(U[:,:,:2]-U[:,:,:2].mean(1,keepdims=True))*(cr[:,None]*(.6+.6*noise1(nb,14,90)))[...,None])
    top=[ring(735,641.5+3,692-3,20.5-3),ring(739,641.5+3.5,692-3.5,20.5-3.5)]; coz=U.copy(); inside=np.array([ring(790,634,690,17),ring(760,645,687,16.5)]); grid('Boot upper '+s,np.concatenate([inside,[ring(737,644.5,689,17.5)],[ring(734.4,643,690.6,19.3)],U]),leather(),True,(14,14),sub=1)
    BB=BVHTree.FromPolygons([tuple(x) for x in U.reshape(-1,3)],[(r*nb+c,r*nb+(c+1)%nb,(r+1)*nb+(c+1)%nb,(r+1)*nb+c) for r in range(len(U)-1) for c in range(nb)])
    def onboot(p,d,l=0.):
        h=BB.ray_cast(Vector(p),Vector(d)); h=h if h[0] is not None else BB.find_nearest(Vector(p)); n=np.array(h[1]); n=n if n@np.array(d)<0 else -n; return np.array(h[0])+n*l,n
    fdir=(0,.94,-.34); front=lambda dx,z,l=0:onboot((cx+dx,-.40,z+.40*.0+.0+(.34/.94)*(.34)),fdir,l) 
    # padded collar, seams
    c0=U[1]; tube('Boot collar '+s,np.c_[c0[:,:2],c0[:,2]-.001],.0032,leather(),8,True); tube('Boot collar stitching '+s,U[7]+unit((U[7]-U[7].mean(0))*[1,1,0])*.0008,.00055,cord(),5,True); tube('Boot collar stitching b '+s,U[8]+unit((U[8]-U[8].mean(0))*[1,1,0])*.0008,.00055,cord(),5,True)
    def side_seam(nm,pts,sd,r=.0007):
        q_=resample(pts,60)[0]; tube(nm,[onboot((cx+sd*.3,y,z),(-sd,0,0),.0008)[0] for y,z in q_],r,cord(),6)
    for sd in(1,-1):
        side_seam('Boot quarter seam %s%d'%(s,sd),[(-.030,.225),(-.026,.17),(-.030,.125),(-.055,.092),(-.075,.062),(-.078,.044)],sd); side_seam('Boot quarter seam b %s%d'%(s,sd),[(-.027,.225),(-.023,.17),(-.027,.127),(-.052,.094),(-.072,.063),(-.075,.044)],sd); side_seam('Boot heel seam %s%d'%(s,sd),[(.030,.19),(.018,.14),(.012,.10),(.004,.044)],sd)
    tc=[]                                                                # toe cap seam, over the top of the foot
    for a in np.linspace(-1,1,60): x=.052*a; p,_=onboot((cx+x*.999,-.118+.018*a*a,.30),(0,0,-1),.0008) if abs(a)<.86 else onboot((cx+np.sign(a)*.3,-.118+.018*a*a,.094-.05*(abs(a)-.66)/.34),(-np.sign(a),0,0),.0008); tc.append(p)
    tube('Boot toe seam '+s,tc,.0007,cord(),6)
    # lacing: tongue, eyelet strips, eyelets, laces, bow
    zz=np.linspace(.236,.088,40); grid('Boot tongue '+s,[[front(dx,z,.0022*(1-(dx/.013)**4))[0] for dx in np.linspace(-.0125,.0125,9)] for z in np.linspace(.246,.094,36)],leather(),uv=(14,14),flip=True)
    for sd in(1,-1): grid('Boot lace stay %s%d'%(s,sd),[[front(sd*(.0115+.0125*k),z,l)[0] for k,l in((0,.0004),(.06,.0026),(.5,.0029),(.94,.0024),(1,.0002))] for z in zz],leather(),uv=(14,14),flip=sd>0,sub=1); tube('Boot stay stitching %s%d'%(s,sd),[front(sd*.0222,z,.0034)[0] for z in zz],.0005,cord(),5)
    ez=np.linspace(.226,.098,8); eye=[]
    for i,z in enumerate(ez):
        pr=[]
        for sd in(1,-1):
            p,n_=front(sd*.0165,z,.0032); pr.append((p,n_)); a_=unit(np.cross(n_,[0,0,1.])); b_=np.cross(n_,a_); tt=np.arange(16)/16*2*np.pi; tube('Boot eyelet %s%d%d'%(s,i,sd),[p+.0030*(np.cos(x)*a_+np.sin(x)*b_) for x in tt],.0011,metal(),8,True)
        eye.append(pr)
    for i in range(7):
        for sd in(0,1):
            a,na=eye[i][sd]; c,nc=eye[i+1][1-sd]; k=np.linspace(0,1,16)[:,None]; tube('Boot lace %s%d%d'%(s,i,sd),a*(1-k)+c*k+unit(na+nc)*(np.sin(np.pi*k)**.6*(.0042+.0022*sd)-.001),.0017,cord(),7)
    a,na=eye[-1][0]; c,_=eye[-1][1]; k=np.linspace(0,1,12)[:,None]; tube('Boot lace low '+s,a*(1-k)+c*k+na*np.sin(np.pi*k)**.6*.004,.0017,cord(),7)
    kp,kn=front(0,.226,.0085); a,na=eye[0][0]; c,_=eye[0][1]; k=np.linspace(0,1,14)[:,None]; tube('Boot lace top '+s,a*(1-k)+c*k+kn*np.sin(np.pi*k)**.5*.006,.0017,cord(),7); ball('Boot lace knot '+s,kp,.0042,cord(),12)
    for sd in(1,-1):
        lp=[(0,0,0),(.012,-.006,.010),(.028,-.012,.012),(.040,-.012,.002),(.042,-.008,-.012),(.034,-.005,-.018),(.020,-.004,-.012),(.008,-.003,-.004),(0,0,0)]; q_=resample(np.array(lp),9)[0]
        def spl(p,m=48):
            p=np.array(p,float); 
            for _ in range(3): p=np.concatenate([p[:1],np.stack([.75*p[:-1]+.25*p[1:],.25*p[:-1]+.75*p[1:]],1).reshape(-1,3),p[-1:]])
            return resample(p,m)[0]
        tube('Boot bow loop %s%d'%(s,sd),kp+spl(lp)*[sd,1,1],.0017,cord(),7)
        def drape(p):                                                    # keep the loose ends off the leather
            for i,x in enumerate(p):
                h=BB.find_nearest(Vector(x)); 
                n_=np.array(h[1]); n_=n_ if n_[1]<0 else -n_; g=(x-np.array(h[0]))@n_
                if g<.0035: p[i]=x+n_*(.0035-g)
            return p
        tube('Boot lace end %s%d'%(s,sd),drape(kp+spl([(0,0,0),(.008,-.007,-.004),(.017,-.009,-.022),(.022,-.010,-.045),(.021,-.012,-.064)])*[sd,1,1]),.0017,cord(),7)
    # sole: welt, midsole, lugs
    base=H[-1]; out=lambda g,z:np.c_[ring(834,base[1],base[2],base[3],g)[:,:2],np.full(nb,z)]
    grid('Boot sole '+s,[out(-.03,.0445),out(.0015,.0445),out(.0042,.0425),out(.0045,.037),out(.0030,.0355),out(.0045,.034),out(.0042,.0205),out(.002,.019),out(-.03,.019)],rubber(),True,(14,14)); tube('Boot welt stitching '+s,out(.0028,.0452),.0008,cord(),5,True)
    o=resample(out(.0040,0)[:,:2],400,True)[0]; c_=np.array([cx,-.06]); vs=[];fs=[]
    def block(p):                                                        # p: 4 plan corners
        i=len(vs); p=np.array(p); m_=p.mean(0); vs.extend([(*x,.0215) for x in p]+[(*x,.0015) for x in p]+[(*(m_+(x-m_)*.93),0) for x in p]); 
        for l in(0,4): fs.extend([(i+l+j,i+l+(j+1)%4,i+l+4+(j+1)%4,i+l+4+j) for j in range(4)])
        fs.append((i+8,i+9,i+10,i+11))
    m=30; tn=unit(np.roll(o,-3,0)-np.roll(o,3,0)); inn=np.stack([-tn[:,1],tn[:,0]],1); inn*=np.sign(((c_-o)*inn).sum(1).mean()); 
    for j in range(m):
        a_,b_=int((j+.10)*400/m),int((j+.90)*400/m); yy=o[(a_+b_)//2%400][1]
        if -.028<yy<.002: continue
        d_=.018 if yy<0 else .024; block([o[a_%400],o[b_%400],o[b_%400]+inn[b_%400]*d_,o[a_%400]+inn[a_%400]*d_])
    for yy in np.arange(-.150,-.035,.021): block([(cx-.016,yy),(cx,yy-.006),(cx+.016,yy),(cx,yy+.009)])
    mesh('Boot lugs '+s,vs,[f[::-1] for f in fs],rubber(),np.array(vs)[:,:2]*14,smooth=False)
    heel=resample(out(.0036,0)[:,:2],400,True)[0]; hp=heel[heel[:,1]>.004]; hp=hp[np.argsort(np.arctan2(hp[:,1]-.03,hp[:,0]-cx))]; k=len(hp); hc=hp.mean(0); vh=[(*(hc+(x-hc)*.86),z) for z in(.021,.004) for x in hp]; mesh('Boot heel core '+s,vh,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[tuple(range(k,2*k))],rubber(),np.array(vh)[:,:2]*14,smooth=False)
# ---- skinning
pel=names.index('spine05'); legs=[i for i,n_ in enumerate(names) if 'leg' in n_]
def skirtw(p,R):
    z=p[:,2]; k=(.12+.38*ss(.98,.78,z))[:,None]; Q=np.zeros_like(R); L=np.zeros_like(R); s=ss(-.06,.06,p[:,0]); L[:,names.index('upperleg01.L')]=s; L[:,names.index('upperleg01.R')]=1-s; Q[:,pel]=1; return Q*(1-k)+L*k
BVw=W*ok[:,None]; ib=np.where(ok)[0]
for o in list(coll('Outfit').objects):
    n_=o.name; s=n_.rstrip('0123456789-. ')[-1:]
    if n_.startswith('Boot'):
        sd='.L' if o.data.vertices[0].co.x>0 else '.R'; hi='lowerleg02'+sd; lo='foot'+sd
        if hi not in names: hi='lowerleg01'+sd
        if any(k in n_ for k in('sole','lugs','heel core','welt','toe')): skin(o,rig,V[ib],W[ib],names,lo)
        else:
            def bw(p,R,hi=hi,lo=lo): Q=np.zeros_like(R); k=ss(.105,.155,p[:,2]); Q[:,names.index(hi)]=k; Q[:,names.index(lo)]=1-k; return Q
            skin(o,rig,V[ib],W[ib],names,bw)
    elif n_.startswith('Skirt'): skin(o,rig,V[ib],W[ib],names,skirtw)
    else: skin(o,rig,V[ib],W[ib],names)
# ---- what the clothes hide of the body is taken away: only arms below the cuffs and legs between skirt and socks stay
import bmesh
keep=np.zeros(len(V),bool)
for sg,s in((1,'L'),(-1,'R')): a,e=J('upperarm01.'+s),J('lowerarm01.'+s); keep|=(armw>.6)&(V[:,0]*sg>0)&((V-a)@unit(e-a)>.098)
keep|=(armw<.1)&(V[:,2]<.90)&(V[:,2]>.30); keep&=ok
for m_ in[m_ for m_ in b.modifiers if m_.type!='ARMATURE']: b.modifiers.remove(m_)
bm=bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS'); bm.to_mesh(b.data); bm.free(); b.name='Skin, arms and legs'
for g in list(b.vertex_groups):
    if g.name not in names: b.vertex_groups.remove(g)
s_=b.modifiers.new('Subdivision','SUBSURF'); s_.levels=0; s_.render_levels=1; b.data.polygons.foreach_set('use_smooth',np.ones(len(b.data.polygons),bool)); print('OUTFIT body kept',len(b.data.vertices))
print('OUTFIT pieces',len(coll('Outfit').objects),'faces',sum(len(o.data.polygons) for o in coll('Outfit').objects)); bpy.ops.wm.save_as_mainfile(filepath=P+'/work/outfit.blend')
