"""Each review shot beside its reference, and how far the outlines differ -> work/shots/<name>/pair_*.png, sheet.png, outline.png.   GNM venv: python src/shots_sheet.py <name>"""
import os,sys,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/'; n=sys.argv[1]; D=f'{P}work/shots/{n}/'; b2=Image.open(P+'refs/bone2.png').convert('RGB'); b4=Image.open(P+'refs/bone4.png').convert('RGB'); b1=Image.open(P+'refs/bone1.png').convert('RGB'); BG=(229,229,233)
def cut(im,c,w,scale=2):
    x0=c-w//2; o=Image.new('RGB',(w,im.height),BG); o.paste(im.crop((max(x0,0),0,min(x0+w,im.width),im.height)),(max(-x0,0),0)); return o.resize((w*scale,im.height*scale),Image.LANCZOS)
R=dict(front=cut(b2,267,490),side=cut(b2,673,366),back=cut(b2,1080,490),quarter=b4.crop((60,0,560,1024)),face=b1.crop((-2,37,416,455)),face34=b4.crop((740,0,1440,700)),pose=b4.crop((60,0,560,1024)))
def flat(k): i=Image.open(D+k+'.png').convert('RGBA'); o=Image.new('RGBA',i.size,BG+(255,)); o.alpha_composite(i); return o.convert('RGB'),np.asarray(i)[...,3]
try: F=ImageFont.truetype('arial.ttf',34)
except OSError: F=None
cols=[]; out=[]
for k in('front','quarter','side','back','face','face34','pose'):
    if not os.path.exists(D+k+'.png'): continue
    im,al=flat(k); H=1200; ref=R[k]; s=lambda i:i.resize((round(i.width*H/i.height),H),Image.LANCZOS); a,b=s(ref),s(im); o=Image.new('RGB',(a.width+b.width+6,H+50),(40,40,44)); o.paste(a,(0,50)); o.paste(b,(a.width+6,50)); d=ImageDraw.Draw(o); d.text((12,8),f'{k}: reference',fill='white',font=F); d.text((a.width+18,8),f'{k}: model',fill='white',font=F); o.save(D+f'pair_{k}.png'); cols.append(o)
    if k in('front','side','back'):                                       # outline against outline, on the panel's own pixels
        r=np.asarray(ref).astype(int); bg=np.median(r[60:200,5:60].reshape(-1,3),0); m=(np.abs(r-bg).max(2)>26).astype(np.uint8); m[1700:]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); g=(al>110).astype(np.uint8); g=g[:m.shape[0],:m.shape[1]]; g[1700:]=0; u=(m|g).sum(); print('OUTLINE',k,'overlap %.3f'%((m&g).sum()/u)); v=np.full(m.shape+(3,),255,np.uint8); v[(m&g)>0]=(205,205,210); v[(m>0)&(g==0)]=(60,90,230); v[(g>0)&(m==0)]=(235,110,60); w=Image.fromarray(v); d=ImageDraw.Draw(w); d.text((10,10),f'{k}: blue = missing, orange = too much',fill='black',font=F); out.append(w)
        bands=[(z,(z+100)) for z in range(0,1700,100)]; print('  width ref/model by height mm:',' '.join(f"{1708-a_-50}:{int(np.ptp(np.where(m[a_:b_].any(0))[0])) if m[a_:b_].any() else 0}/{int(np.ptp(np.where(g[a_:b_].any(0))[0])) if g[a_:b_].any() else 0}" for a_,b_ in bands))
def grid(I,W):
    rows=[[]]; x=0
    for i in I:
        if x+i.width>W and rows[-1]: rows.append([]); x=0
        rows[-1].append(i); x+=i.width+10
    o=Image.new('RGB',(W,sum(max(i.height for i in r)+10 for r in rows)),(40,40,44)); y=0
    for r in rows:
        x=0
        for i in r: o.paste(i,(x,y)); x+=i.width+10
        y+=max(i.height for i in r)+10
    return o
grid(cols,5200).save(D+'sheet.png'); grid(out,2720).save(D+'outline.png')

# details beside the reference: skirt, chest, head from the back
f,b=flat('front')[0],flat('back')[0]; Z=[(R['front'],f,(240,690,740,1030)),(R['front'],f,(270,280,710,620)),(R['back'],b,(300,30,680,440)),(R['front'],f,(280,1160,700,1720))]; T=[]
for r,m,c in Z:
    w=900; h=round(w*(c[3]-c[1])/(c[2]-c[0])); o=Image.new('RGB',(2*w+6,h),(40,40,44)); o.paste(r.crop(c).resize((w,h),Image.LANCZOS),(0,0)); o.paste(m.crop(c).resize((w,h),Image.LANCZOS),(w+6,0)); T.append(o)
grid(T,3640).save(D+'zoom.png')
