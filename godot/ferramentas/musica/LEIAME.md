# Músicas e efeitos (22/12/2026)

As composições são as do RPG do Kravenox (`kravenox-jogar/tools/musica/tracks.js`,
originais do projeto): os mesmos acordes, melodias e ritmos. O que mudou foi quem
toca: antes era um sintetizador do navegador, agora é uma orquestra de verdade
(cordas, metais, coro, harpa, tambores) e guitarras com amplificador.

1. `node exporta.js`: lê as partituras e grava `partituras.json`.
2. `./todas.sh wav 4`: toca cada faixa com o FluidSynth e o banco de instrumentos
   MuseScore General (licença MIT, partes CC0; no Ubuntu:
   `apt install fluidsynth musescore-general-soundfont-lossless`) e mistura.
3. `python3 finaliza.py wav ogg m4a`: acerta o timbre e o volume e grava
   `godot/musica/*.ogg` (apps) e `site-musicas/*.m4a` (navegador).
4. `python3 efeitos.py pasta`: os efeitos sonoros de `godot/sons`.

## Versão sombria (23/12/2026)

O Rone pediu "ar mais sombrio pras músicas e efeitos". `sombrio.py` muda a harmonia
(temas alegres para o tom menor, acordes escuros, três semitons abaixo, mais lento) e,
rodado sozinho, mostra os acordes de cada faixa e onde a melodia raspa num acorde.
`orquestra.py` já toca essa versão; a mesa (`MESA`) guarda o volume de cada naipe.
`efeitos.py` faz os efeitos: nada de sino agudo; o volume é medido como o alto-falante
do celular toca (acima de 300 Hz). `mede.py` acusa apito agudo, e `confere_musica.py`
compara duas gravações (brilho, tom, emenda do laço). `espectro.py` desenha os sons.

## Mapas da família (24/12/2026)

`memoria` (a Árvore Branca da Lyra), `seraphyne` (o Eclipse) e `auren` (a Primeira Cidade do Thornox) já
estavam nas partituras do RPG e nunca tinham tocado neste jogo. Mesmo método e mesmas medidas das outras.

Na 24b vieram mais três, também das partituras do RPG: `escolha` (As Mil Portas da Erya), `despedida` (O Entre da
Mãe) e `caos` (a luta contra o Caos). A `escolha` era alegre e foi para o tom menor (`MAIOR`, em `sombrio.py`).

## Trilha da abertura animada

`abertura.py` compõe os 22 segundos da abertura do jogo, com cada golpe num corte de cena.
Os tempos são os mesmos das constantes `CINE_*` do `jogo.gd`: mudou num, mude no outro.

```
python3 abertura.py wav && python3 finaliza.py wav ogg m4a abertura
```

No navegador a música não vai dentro do pacote do jogo: `versionar.py` põe os
arquivos ao lado da página e `musica-web.js` toca um por vez. As versões antigas
estão em `versoes-antigas/musicas-2026-11` e `sons-2026-11`, `musicas-2026-12-22` e
`sons-2026-12-22`.
