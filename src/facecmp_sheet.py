import os
"""reference | with hair | bare | half and half -> work/<name>.png, and the big pair -> work/<name>_big.png"""
import sys; from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/'; n=sys.argv[1]; W=.200; s=.000718; cx,cy=207.5,203.8+.030/s; h=W/s/2
R=Image.open(P+'refs/bone1.png').convert('RGB').crop((round(cx-h),round(cy-h),round(cx+h),round(cy+h))).resize((900,900),Image.LANCZOS); H=Image.open(P+f'work/{n}_hair.png').convert('RGB'); B=Image.open(P+f'work/{n}_bare.png').convert('RGB'); o=Image.new('RGB',(3600,900)); [o.paste(i,(900*k,0)) for k,i in enumerate((R,H,B,Image.blend(R,B,.5)))]; o.resize((2000,500),Image.LANCZOS).save(P+f'work/{n}.png'); q=Image.new('RGB',(1800,900)); q.paste(R,(0,0)); q.paste(B,(900,0)); q.save(P+f'work/{n}_big.png')
