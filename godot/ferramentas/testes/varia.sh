#!/bin/bash
# varia.sh PASTA CONST=VALOR... : cópia leve do projeto (ligações para as pastas grandes) com constantes trocadas
D=$1; shift; O=/home/user/kravenox-jogo-casual/godot; rm -rf $D; mkdir -p $D; for x in $(ls -A $O); do case $x in build|ferramentas|scripts) ;; *) ln -s $O/$x $D/$x;; esac; done; cp -r $O/scripts $D/scripts
for kv in "$@"; do k=${kv%%=*}; v=${kv#*=}; sed -i "s/^const $k := .*/const $k := $v/" $D/scripts/jogo.gd; grep -n "^const $k" $D/scripts/jogo.gd | head -1; done
