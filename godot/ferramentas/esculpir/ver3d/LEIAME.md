# Ver e filmar os modelos 3D fora do Blender

Abre os `.glb` no three.js r149, a versão que o Reino Quebrado Online usa, num navegador sem tela.

```
npm install three@0.149 && cp ../../../fontes/cinzel.ttf .        # nesta pasta, uma vez (não vai para o repositório)
node ver.js MODELO.glb SAIDA '[["andando",0.25,60],[null,0,180]]'  # clipe, segundo, ângulo, altura, distância
node todos.js PASTA SAIDA                                           # PASTA/0..9/modelo.glb: mede e fotografa as dez formas
node criaturas.js PASTA SAIDA coisa,reivazio                        # PASTA/nome.glb: mede e fotografa três lados
node desfile.js SAIDA 130 coisa=PASTA/coisa.glb@-20                 # recortes sem fundo, na mesma escala (nome=arquivo@ângulo)
```

**O vídeo das evoluções** (16,4 s, no ritmo da trilha da abertura): copie os dez modelos para
`m0.glb` a `m9.glb` nesta pasta, gere os quadros em três partes ao mesmo tempo e junte com o som:

```
for k in 0 1 2; do node filme.js QUADROS $k 3 & done; wait
ffmpeg -framerate 30 -i QUADROS/%04d.jpg -ss 5.625 -i ../../../../site-musicas/abertura.m4a -t 16.367 \
  -af "afade=t=in:d=0.04,afade=t=out:st=15.5:d=0.85" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k video.mp4
```

As trocas de forma estão em `T0`, no `filme.js`, nos golpes de `ferramentas/musica/abertura.py`.
