#!/bin/bash
# leva.sh "mensagem": confere que ninguém mexeu, leva build/ para plataforma/ do jogo no ar, e só ela
set -e; cd /home/claude/kravenox-jogar; git fetch -q; [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || { echo "MUDOU no servidor: olhar antes"; exit 1; }
[ -z "$(git status --short)" ] || { echo "pasta suja"; git status --short | head; exit 1; }
(cd /home/claude/kravenox-jogo-casual/plataforma && python3 publica.py build /home/claude/kravenox-jogar/plataforma | tail -1)
git add -A plataforma; fora=$(git diff --cached --name-only | grep -v '^plataforma/' || true); [ -z "$fora" ] || { echo "FORA: $fora"; exit 1; }
git diff --cached --stat | tail -1; git commit -qm "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git push -q origin main; git log --oneline -1; cat plataforma/version.json
