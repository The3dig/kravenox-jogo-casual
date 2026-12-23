#!/bin/bash
# fotografar.sh PASTA LARG ALT IDIOMA [telas] : fotos de todas as telas
G=${GODOT:-/home/user/ferr/Godot_v4.7.2-stable_linux.x86_64}; mkdir -p $1; rm -f $1/*.png
export XDG_DATA_HOME=/tmp/kxd/foto_$(basename $1); rm -rf $XDG_DATA_HOME; mkdir -p $XDG_DATA_HOME; cd ${PROJ:-/home/user/kravenox-jogo-casual/godot}
timeout 100 xvfb-run -a -s "-screen 0 1700x1300x24" $G --path . --resolution ${2}x${3} -s /home/user/ferr/testes/fotos.gd -- --saida=$1 --larg=$2 --alt=$3 --idioma=$4 ${5:+--telas=$5} 2>&1 | grep -E "SCRIPT ERROR|at: |Parse Error|ERROR" | sort | uniq -c | sort -rn | head -${6:-14}
ls $1 | wc -l
