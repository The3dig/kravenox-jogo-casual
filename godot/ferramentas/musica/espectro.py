# espectro.py SAIDA.png "titulo=arquivo.wav" ... : desenha o espectro (0 a 8 kHz) de vários sons, sem matplotlib
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/home/user/kravenox-jogo-casual/godot/fontes/alegreya-sans-bold.ttf',20)
its=[a.split('=',1) for a in sys.argv[2:]]; W,H,C=400,230,4; q=Image.new('RGB',(C*(W+10),((len(its)+C-1)//C)*(H+40)),(18,14,24)); d=ImageDraw.Draw(q)
seg=float(__import__('os').environ.get('SEG','2.2')); topo=float(__import__('os').environ.get('TOPO','8000'))
for i,(t,f) in enumerate(its):
    sr,x=wavfile.read(f); x=x.astype(float)/32768; x=x if x.ndim==1 else x.mean(1); x=np.pad(x,(0,max(0,int(seg*sr)-len(x))))[:int(seg*sr)]
    n=1024 if seg<6 else 4096; fr,tt,S=signal.spectrogram(x,sr,nperseg=n,noverlap=n*3//4); S=10*np.log10(S+1e-10); S=S[fr<=topo][::-1]
    v=np.clip((S+85)/58,0,1); rgb=np.stack([np.clip(v*2.2,0,1),np.clip(v*2-0.8,0,1),np.clip(0.25+v*1.2-(v>.55)*(v-.55)*2.4,0,1)*np.clip(v*6,0,1)],2)
    im=Image.fromarray((rgb*255).astype(np.uint8)).resize((W,H),Image.BILINEAR); X,Y=(i%C)*(W+10),(i//C)*(H+40)+32; q.paste(im,(X,Y)); d.text((X+4,Y-28),t,font=F,fill=(255,224,160))
    for hz in (1000,2500,5000):
        if hz<topo: y=Y+H-int(hz/topo*H); d.line((X,y,X+12,y),fill=(255,255,255)); d.text((X+15,y-11),str(hz),font=F,fill=(200,200,210))
q.save(sys.argv[1]); print(q.size)
