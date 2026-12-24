"""zoom.py out x0 y0 x1 y1 a.png [b.png..]: the same window of several 900 px face pictures, stacked, with a 20 px grid labelled"""
import sys; from PIL import Image,ImageDraw
o,*b=sys.argv[1:6]; b=[int(i) for i in b]; fs=sys.argv[6:]; k=min(1500//(b[2]-b[0]),1000//(b[3]-b[1])*1); H=(b[3]-b[1])*k; W=(b[2]-b[0])*k; I=Image.new('RGB',(W,H*len(fs)))
for i,f in enumerate(fs):
    t=Image.open(f).convert('RGB'); t=t.crop(b).resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(t,'RGBA')
    for x in range((b[0]//20+1)*20,b[2],20): d.line([((x-b[0])*k,0),((x-b[0])*k,H)],fill=(0,255,255,70)); d.text(((x-b[0])*k+2,2),str(x),fill=(0,60,255,255))
    for y in range((b[1]//20+1)*20,b[3],20): d.line([(0,(y-b[1])*k),(W,(y-b[1])*k)],fill=(0,255,255,70)); d.text((2,(y-b[1])*k+1),str(y),fill=(0,60,255,255))
    I.paste(t,(0,H*i))
I.save(o)
