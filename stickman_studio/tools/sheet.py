import sys,glob
from PIL import Image,ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 3
fs=sorted(glob.glob(d+'/f_*.jpg'),key=lambda f:float(f.split('_')[-1][:-4]))
w=int(1920/cols);h=int(w*9/16);rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(w*cols,h*rows))
for i,f in enumerate(fs):
    a=Image.open(f).resize((w,h)); ImageDraw.Draw(a).text((8,6),f.split('_')[-1][:-4],fill=(255,255,0)); im.paste(a,((i%cols)*w,(i//cols)*h))
im.save(out,quality=82)
