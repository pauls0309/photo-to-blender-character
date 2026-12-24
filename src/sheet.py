import sys; from PIL import Image
o,h,*f=sys.argv[1:]; I=[Image.open(x).convert('RGB') for x in f]; I=[i.resize((round(i.width*int(h)/i.height),int(h)),Image.LANCZOS) for i in I]; s=Image.new('RGB',(sum(i.width for i in I),int(h))); x=0
for i in I: s.paste(i,(x,0)); x+=i.width
s.save(o)
