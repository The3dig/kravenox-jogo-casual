#!/bin/bash
# [IDIOMA=en] video.sh PASTA CENA SEGUNDOS : grava uma cena (imagens em 1080x1920 e som) e junta em CENA.mp4
G=${GODOT:-godot}; P=$1; C=$2; S=$3; cd "$(dirname "$0")/../.."; mkdir -p $P/$C; rm -f $P/$C/*.jpg
D=$(mktemp -d)
(XDG_DATA_HOME=$D/a xvfb-run -a -s "-screen 0 1100x1940x24" $G --path . --resolution 1080x1920 --fixed-fps 30 -s ferramentas/loja/video.gd -- --cena=$C --seg=$S --idioma=${IDIOMA:-pt} --quadros=$P/$C > $P/$C.log 2>&1) &
(XDG_DATA_HOME=$D/b xvfb-run -a -s "-screen 0 600x900x24" $G --path . --fixed-fps 30 --write-movie $P/$C.avi -s ferramentas/loja/video.gd -- --cena=$C --seg=$S --idioma=${IDIOMA:-pt} >> $P/$C.som.log 2>&1) &
wait
ffmpeg -v error -y -framerate 30 -i $P/$C/%04d.jpg -ss 0.1 -i $P/$C.avi -map 0:v -map 1:a -t $S -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -c:a aac -b:a 192k $P/$C.mp4
grep -hE "SCRIPT ERROR|Parse" $P/$C.log $P/$C.som.log | sort | uniq -c; echo "$C $(ls $P/$C | wc -l) quadros"
