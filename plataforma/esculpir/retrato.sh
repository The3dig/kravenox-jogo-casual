#!/bin/bash
# retrato.sh FIG x0 y0 lado : o rosto de um boneco em tamanho grande, para as falas (fração da foto: canto e lado do quadrado). Sai em /tmp/ret/FIG.png
export KIT=/home/user/kravenox-jogar/kit-kravenox/herois/fonte KITS=${KITS:-/home/claude/the3dig/kit/kit-kravenox} OMP_NUM_THREADS=2; cd "$(dirname "$0")"; mkdir -p /tmp/ret; [ -f /tmp/ret/$1-g/parado-00.png ] || /home/user/ferr/bl/bin/python boneco.py --fig=$1 --saida=/tmp/ret/$1-g --so=parado --n=1 --px=300 --am=8 > /tmp/ret/$1.log 2>&1
python3 -c "
import sys; from PIL import Image; n,x,y,l=sys.argv[1],*map(float,sys.argv[2:5]); im=Image.open(f'/tmp/ret/{n}-g/parado-00.png').convert('RGBA'); b=im.getbbox(); im=im.crop(b); w,h=im.size; q=l*h; im.crop((int(x*w),int(y*h),int(x*w+q),int(y*h+q))).resize((300,300),1).save(f'/tmp/ret/{n}.png'); im.thumbnail((400,400)); im.save(f'/tmp/ret/{n}-inteiro.png')" "$@"
