"""Lace, weave, knit and leather pictures, drawn here from nothing -> tex/. All tile left to right."""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/tex/'
def save(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(P+n+'.png')
def lace(name,W=2048,H=1024,nsc=4,depth=110,big=1.,net=22,netw=3,fill=0.):
    """sewn edge at the top of the picture, scallops at the bottom. RGBA: height in RGB, cover in A"""
    S=2; w,h=W*S,H*S; thread=Image.new('L',(w,h),0); d=ImageDraw.Draw(thread); body=Image.new('L',(w,h),0); b=ImageDraw.Draw(body); nt=Image.new('L',(w,h),0); n=ImageDraw.Draw(nt)
    x=np.arange(-40,w+41,4); per=w/nsc; ph=(x%per)/per; edge=h-46*S-depth*S*(1-np.sin(np.pi*ph)**.75)
    b.polygon([(-40,0)]+list(zip(x.tolist(),edge.tolist()))+[(w+40,0)],fill=255)
    p=w/round(w/(net*S)); q=p*.866*2                                       # hexagon net
    r=-1
    while r*q/2<h+q:
        off=(r%2)*p/2; y0=r*q/2; k=-1
        while k*p+off<w+p:
            X=k*p+off; c=[(X+p/1.732*np.sin(a),y0+p/1.732*np.cos(a)) for a in np.arange(7)*np.pi/3]; n.line(c,fill=255,width=netw*S); k+=1
        r+=1
    def L(pts,wd): 
        for o in(-w,0,w): d.line([(a+o,c) for a,c in pts],fill=255,width=int(wd*S),joint='curve')
    def ring(cx,cy,rx,ry,rot,wd,m=40):
        t=np.linspace(0,2*np.pi,m); a=rx*np.cos(t); c=ry*np.sin(t); L([(cx+u*np.cos(rot)-v*np.sin(rot),cy+u*np.sin(rot)+v*np.cos(rot)) for u,v in zip(a,c)],wd)
    def flower(cx,cy,R,rot=0,k=5,wd=9):
        for i in range(k):
            a=rot+i*2*np.pi/k; ring(cx+np.cos(a)*R*.62,cy+np.sin(a)*R*.62,R*.42,R*.30,a,wd)
        ring(cx,cy,R*.16,R*.16,0,wd); ring(cx,cy,R*.06,R*.06,0,wd)
    def leaf(cx,cy,l,rot): ring(cx+np.cos(rot)*l/2,cy+np.sin(rot)*l/2,l/2,l*.22,rot,7); L([(cx,cy),(cx+np.cos(rot)*l*.9,cy+np.sin(rot)*l*.9)],4)
    for o,wd in((0,19),(28*S,9)): L(list(zip(x.tolist(),(edge-o).tolist())),wd)          # corded border
    k=int(nsc*13); 
    for i in range(k):                                                                      # little loops along it
        u=(i+.5)/k*w; e=np.interp(u,x,edge); s=(np.interp(u+8,x,edge)-np.interp(u-8,x,edge))/16; m=np.hypot(1,s); ring(u-s/m*-15*S*-1,e+15*S/m,15*S,13*S,np.arctan(s),6)
    for i in range(nsc):
        cx=(i+.5)*per; flower(cx,h-46*S-150*S*big,120*S*big,np.pi/2,6 if big<1 else 5,14 if big==1 else 10); flower(i*per,h-46*S-depth*S-120*S*big,70*S*big,-np.pi/2,5,13 if big==1 else 9)
        for sg in(-1,1): leaf(cx+sg*125*S*big,h-46*S-190*S*big,75*S*big,np.pi/2-sg*2.2); leaf(cx+sg*120*S*big,h-46*S-110*S*big,60*S*big,np.pi/2-sg*1.0)
        for j,yy in enumerate(np.arange(h-46*S-(depth+330)*S*big,60*S,-190*S*big)):
            flower(cx+(j%2-.5)*per*.5,yy,62*S*big,j)
            flower(cx+(j%2+.5)*per*.5,yy-60*S*big,38*S*big,j,5,7)
    t=x/w*2*np.pi
    for j,yy in enumerate(np.arange(h-46*S-(depth+260)*S*big,40*S,-190*S*big)): L(list(zip(x.tolist(),(yy+34*S*big*np.sin(t*nsc+j*np.pi)).tolist())),7)
    L([(-40,10*S),(w+40,10*S)],16)
    f=lambda i:np.asarray(i.resize((W,H),Image.LANCZOS)).astype(float)/255
    T,B,N=f(thread),f(body),f(nt); a=np.maximum(np.maximum(T,N*B*.62),B*fill); solid=np.clip(G(T,3)*.0+T,0,1); hgt=np.clip(.25*N*B+.75*G(solid,1.3),0,1); tw=.5+.5*np.sin((np.arange(W)[None]+np.arange(H)[:,None])*2*np.pi/8); hgt=hgt*(1-.18*tw*(T>.5))
    save(name,np.dstack([hgt]*3+[a])); print('LACE',name,'cover',a.mean().round(2))
lace('lace',nsc=4); lace('lace_head',nsc=4,fill=.88); lace('lace_dense',H=512,nsc=8,depth=52,big=.55,net=20,fill=.86); lace('lace_small',H=512,nsc=8,depth=52,big=.55,net=20,fill=.95)
def trim(name,W=1024,H=512,S=3):
    """flowers along the top, crossed arches below: the ends of the bows"""
    i=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(i); k=3; p=W*S/k; t=np.linspace(0,np.pi,40)
    def L(q,w):
        for o in(-W*S,0,W*S): d.line([(a+o,b) for a,b in q],fill=255,width=int(w*S),joint='curve')
    for j in range(k):
        for sh,r,y0,w in((0,.60,200,24),(.5,.60,200,24),(0,.30,215,18),(.5,.30,215,18)): c=(j+sh+.5)*p; L([(c+r*p*np.cos(a),(y0+(255 if r>.5 else 150)*np.sin(a))*S) for a in t],w)
        for sh,y,R in((0,110,72),(.5,140,56)):
            cx,cy=(j+sh+.5)*p,y*S
            for m in range(5): a=m*2*np.pi/5-np.pi/2; x,z=cx+np.cos(a)*R*S*.72,cy+np.sin(a)*R*S*.72; e=R*S*.50; [d.ellipse((x+o-e,z-e,x+o+e,z+e),fill=235) for o in(-W*S,0,W*S)]
            d.ellipse((cx-R*S*.28,cy-R*S*.28,cx+R*S*.28,cy+R*S*.28),fill=150)
    L([(0,208*S),(W*S,208*S)],20); m=15
    for j in range(m): c=(j+.5)*W*S/m; u=((c/p)%.5)*2; y=(200+255*np.sqrt(max(0,1-((u-.5)/.60*.5)**2)))*S; d.ellipse((c-24*S,y-24*S,c+24*S,y+24*S),fill=245)
    a=np.asarray(i.resize((W,H),Image.LANCZOS)).astype(float)/255; save(name,np.dstack([np.clip(G(a,3.),0,1)]*3+[np.clip(a*1.3,0,1)]))
trim('lace_trim')
rng=np.random.default_rng(1); N=1024
def wrap(a,s): return G(a,s,mode='wrap')
y,x=np.mgrid[0:N,0:N]; k=64; u=x*k/N; v=y*k/N                                                # plain weave with slubs
nz=wrap(rng.normal(0,1,(N,N)),(1.5,14)); nz/=nz.std(); nw=wrap(rng.normal(0,1,(N,N)),(14,1.5)); nw/=nw.std()
wa=np.abs(np.sin(np.pi*v))**.7*(.5+.5*np.cos(np.pi*(np.floor(v)+u))); we=np.abs(np.sin(np.pi*u))**.7*(.5+.5*np.cos(np.pi*(np.floor(u)+v+1))); save('weave',.15+.6*np.maximum(wa*(1+.18*nz),we*(1+.18*nw)))
rib=16; u=x*rib/N; v=y*48/N; c=(u%1)-.5; col=np.exp(-(c/.30)**4); ch=np.abs(np.sin(np.pi*(v+np.abs(c)*1.6)))**.6; fz=wrap(rng.normal(0,1,(N,N)),1.); save('knit',np.clip(.12+col*(.55+.28*ch)+.05*fz/fz.std(),0,1))
pt=rng.random((2600,2))*N; from scipy.spatial import cKDTree
Q=np.concatenate([pt+[a,b] for a in(-N,0,N) for b in(-N,0,N)]); dd,_=cKDTree(Q).query(np.stack([x.ravel(),y.ravel()],1),2); e=(dd[:,1]-dd[:,0]).reshape(N,N); save('leather',.25+.6*np.clip(e/7,0,1)**.6+.06*wrap(rng.normal(0,1,(N,N)),2)*4)
s=wrap(rng.normal(0,1,(N,N)),(.6,30)); save('satin',.5+.12*s/s.std())

# black cloth: a scanned weave, Fabric036 from ambientCG (CC0). Without a connection the drawn weave stands in
import io,urllib.request,zipfile,shutil
if not os.path.exists(P+'linen.png') or os.environ.get('REFETCH'):
    try:
        q=urllib.request.Request('https://ambientcg.com/get?file=Fabric036_1K-JPG.zip',headers={'User-Agent':'Mozilla/5.0'}); z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(q,timeout=60).read())); a=np.asarray(Image.open(io.BytesIO(z.read('Fabric036_1K-JPG_Displacement.jpg'))).convert('L')).astype(float); lo,hi=np.percentile(a,[1,99]); save('linen',(a-lo)/(hi-lo)); print('LINEN scan')
    except Exception as e: shutil.copyfile(P+'weave.png',P+'linen.png'); print('LINEN drawn weave instead:',e)
