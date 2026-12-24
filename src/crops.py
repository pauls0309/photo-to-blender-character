"""Cuts the three heads GNM is fitted to (front, side, three-quarter) out of the reference sheets -> work/head/.   The boxes are pixels in THESE pictures: change them for yours."""
import os,json
from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
os.makedirs(P+'/work/head',exist_ok=True)
a=Image.open(P+'/refs/bone1.png').convert('RGB'); b=Image.open(P+'/refs/bone4.png').convert('RGB')
D={'head_front':a.crop((20,10,395,479)),'head_side':a.crop((400,10,775,479)),'head_34':b.crop((770,0,1430,825))}
for k,i in D.items(): i=i.resize((951,round(951*i.height/i.width)),Image.LANCZOS); i.save(f'{P}/work/head/{k}.png')
W=Image.new('RGB',(951*3,1189)); [W.paste(D[k].resize((951,1189)),(951*j,0)) for j,k in enumerate(D)]; W.resize((1902,793)).save(P+'/work/crops.png')
b.crop((100,0,480,1024)).resize((760,2048),Image.LANCZOS).save(P+'/work/body34.png')
json.dump({'photos':[k+'.png' for k in D]},open(P+'/work/head/man.json','w'))
