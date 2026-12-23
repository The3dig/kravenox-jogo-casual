#!/bin/bash
# Imprime as fotos no registro da montagem, pequenas e em texto (base64), para dar para ver de fora.
for f in fotos/*.png; do n=$(basename "$f" .png)
  if command -v sips > /dev/null; then sips -Z 1000 "$f" -s format jpeg -s formatOptions 55 --out "fotos/$n.jpg" > /dev/null; else convert "$f" -resize x1000 -quality 60 "fotos/$n.jpg"; fi
  echo "FOTO-INICIO $n"; base64 < "fotos/$n.jpg" | tr -d '\n' | fold -w 1500; echo; echo "FOTO-FIM $n"; done
