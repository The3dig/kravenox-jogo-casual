# Clarão de luar em volta do corvo (rodar uma vez, na pasta godot, depois do skins3d_acabamento.py): sem ele, a ave preta some no fundo escuro da luta
import numpy as np
from PIL import Image
from scipy import ndimage
f='assets/mascotes/corvo.png'; a=np.asarray(Image.open(f).convert('RGBA')).astype(np.float32)/255
# encolhe um pouco para o clarão caber sem corte
n=a.shape[0]; m=int(n*.93); p=np.dstack([a[...,:3]*a[...,3:],a[...,3]]); q=np.dstack([np.asarray(Image.fromarray(p[...,k]).resize((m,m),Image.LANCZOS)) for k in range(4)]); z=np.zeros_like(p); o=(n-m)//2; z[o:o+m,o:o+m]=q; z=z.clip(0,1)
al=z[...,3]; fio=np.clip(ndimage.gaussian_filter(al,1.6)*2.2,0,1)*.80; lua=np.clip(ndimage.gaussian_filter(al,7)*1.5,0,1)*.50; h=np.maximum(fio,lua); cor=np.array((.66,.60,1.0),np.float32)
oa=al+h*(1-al); rgb=(z[...,:3]+cor*(h*(1-al))[...,None])/np.maximum(oa,1e-4)[...,None]; r=np.dstack([rgb,oa]).clip(0,1); r[r[...,3]<.012]=0
Image.fromarray((r*255+.5).astype(np.uint8),'RGBA').save(f,optimize=True); print('borda',r[0].max(),r[-1].max(),r[:,0].max(),r[:,-1].max())
