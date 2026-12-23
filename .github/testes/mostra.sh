#!/bin/bash
# Imprime as fotos no registro da montagem, pequenas e em texto (base64), para dar para ver de fora.
command -v sips > /dev/null || python3 -c "import PIL" 2> /dev/null || pip install -q pillow --break-system-packages
for f in fotos/*.png; do n=$(basename "$f" .png)
  if command -v sips > /dev/null; then sips -Z 1000 "$f" -s format jpeg -s formatOptions 55 --out "fotos/$n.jpg" > /dev/null; else python3 -c "import sys; from PIL import Image; m = Image.open(sys.argv[1]).convert('RGB'); m.thumbnail((1000, 1000)); m.save(sys.argv[2], quality=62)" "$f" "fotos/$n.jpg"; fi
  echo "FOTO-INICIO $n"; base64 < "fotos/$n.jpg" | tr -d '\n' | fold -w 1500; echo; echo "FOTO-FIM $n"; done
