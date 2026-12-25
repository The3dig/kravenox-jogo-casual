#!/bin/bash
# monta-historia.sh QUADROS LETREIROS SAIDA.mp4 : o vídeo das conversas do livro (25/12).
# QUADROS/capN/0001.jpg... vêm de conversas_video.gd; LETREIROS, de legendas.js ... historia
# Música: a da Memória; quando o Rei dos Espinhos aparece, a do Primeiro.
set -e
C=$1; L=$2; O=$3; M=$(cd "$(dirname "$0")/../../musica" && pwd); W=$(mktemp -d); T=0; V=0; : > "$W/lista.txt"
junta() { echo "file '$W/$1.mp4'" >> "$W/lista.txt"; T=$(python3 -c "print(round($T+$2,3))"); }
X="-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30 -video_track_timescale 30000"
clipe() { local q d f; q=$(ls "$C/cap$1" | wc -l); d=$(python3 -c "print(round($q/30,3))"); f=$(python3 -c "print(round($d-.13,3))")
  ffmpeg -v error -y -framerate 30 -i "$C/cap$1/%04d.jpg" -vf "scale=1080:1920,setsar=1,fade=t=in:d=0.13,fade=t=out:st=$f:d=0.13" $X "$W/cap$1.mp4"; }
for c in 20 2 28 33 46; do clipe $c & done
ffmpeg -v error -y -loop 1 -framerate 30 -t 2.6 -i "$C/cap2/0040.jpg" -loop 1 -framerate 30 -t 2.6 -i "$L/abre.png" -filter_complex "[0:v]scale=1080:1920,boxblur=20:3[b];[1:v]format=rgba,fade=t=in:st=0.05:d=0.3:alpha=1[l];[b][l]overlay=0:0,fade=t=in:d=0.13,fade=t=out:st=2.45:d=0.15" $X "$W/abre.mp4" &
ffmpeg -v error -y -loop 1 -framerate 30 -t 3.4 -i "$L/fim.png" -vf "scale=1080:1920,setsar=1,fade=t=in:d=0.35" $X "$W/fim.mp4" &
wait; dura() { python3 -c "print(round($(ls "$C/cap$1" | wc -l)/30,3))"; }
junta cap20 $(dura 20); junta abre 2.6; junta cap2 $(dura 2); junta cap28 $(dura 28); V=$T; junta cap33 $(dura 33); junta cap46 $(dura 46); junta fim 3.4
R=$(python3 -c "print(round($T-$V,3))"); S=$(python3 -c "print(round($R-1.2,3))"); A=$(python3 -c "print(int($V*1000))")
ffmpeg -v error -y -f concat -safe 0 -i "$W/lista.txt" -i "$M/memoria.ogg" -i "$M/primeiro.ogg" -filter_complex "[1:a]aresample=48000,atrim=${MA:-20}:$(python3 -c "print(${MA:-20}+$V+.6)"),asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=$V:d=0.6[a];[2:a]aresample=48000,atrim=${MB:-24}:$(python3 -c "print(${MB:-24}+$R)"),asetpts=PTS-STARTPTS,afade=t=in:d=0.25,afade=t=out:st=$S:d=1.2,adelay=$A:all=1[b];[a][b]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5[m]" -map 0:v -map "[m]" -c:v libx264 -preset medium -crf 23 -maxrate 2600k -bufsize 5200k -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart -t $T "$O"
rm -rf "$W"; echo "$O · $T s"
