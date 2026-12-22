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

No navegador a música não vai dentro do pacote do jogo: `versionar.py` põe os
arquivos ao lado da página e `musica-web.js` toca um por vez. As versões antigas
estão em `versoes-antigas/musicas-2026-11` e `sons-2026-11`.
