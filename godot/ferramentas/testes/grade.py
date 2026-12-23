import sys,glob
from PIL import Image
pasta,saida,larg,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
fs=sorted(glob.glob(pasta+'/*.png'))
if len(sys.argv)>5: fs=[f for f in fs if any(k in f for k in sys.argv[5].split(','))]
ims=[Image.open(f).convert('RGB') for f in fs]
if not ims: sys.exit('sem fotos')
h=int(larg*ims[0].height/ims[0].width)
l=(len(ims)+cols-1)//cols
o=Image.new('RGB',(cols*larg,l*h),(0,0,0))
for i,im in enumerate(ims): o.paste(im.resize((larg,h),Image.LANCZOS),((i%cols)*larg,(i//cols)*h))
o.save(saida,quality=88); print(len(ims),o.size)
