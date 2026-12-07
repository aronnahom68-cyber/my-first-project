import sys
from PIL import Image,ImageDraw
d=sys.argv[1]; out=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4]); step=int(sys.argv[5]); cols=int(sys.argv[6])
idx=list(range(a,b,step)); w=1920//cols; h=w*9//16; rows=(len(idx)+cols-1)//cols
im=Image.new('RGB',(w*cols,h*rows))
for i,k in enumerate(idx):
    f=Image.open('%s/f%05d.jpg'%(d,k)).resize((w,h)); ImageDraw.Draw(f).text((6,4),'%.2f'%(k/30),fill=(255,255,0)); im.paste(f,((i%cols)*w,(i//cols)*h))
im.save(out,quality=82)
