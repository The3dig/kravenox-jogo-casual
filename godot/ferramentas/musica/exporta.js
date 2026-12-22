// Lê as partituras do RPG (tools/musica/tracks.js) e grava em JSON para o Python.
const fs = require('fs'); global.window = {};
eval(fs.readFileSync('/home/user/kravenox-jogar/tools/musica/tracks.js', 'utf8'));
fs.writeFileSync('partituras.json', JSON.stringify(window.KTRACKS));
const usadas = "abismo floresta antigo valdora primeiro origem alem guerra reiVazio guerraMundos primeiroMundo entre cidade biblioteca fortaleza estrelas semNome aster vale reino batalha chefe espinhos vitoria gameover".split(' ');
const inst = {}, drums = {}, tipos = {};
for (const n of usadas) for (const l of window.KTRACKS[n].layers) { tipos[l.type] = (tipos[l.type]||0)+1; if (l.inst) inst[l.type+'/'+l.inst] = (inst[l.type+'/'+l.inst]||0)+1; if (l.type==='drums') for (const k in l.pat) drums[k]=(drums[k]||0)+1; if (l.type==='hits') for (const h of l.list) inst['hit/'+h[2]] = (inst['hit/'+h[2]]||0)+1; }
console.log(tipos, inst, drums);
for (const n of usadas) { const t = window.KTRACKS[n]; console.log(n, 'bpm', t.bpm, 'bb', t.beats||4, 'compassos', t.chords.length, 'rev', t.reverb, 'loop', t.loop !== false, t.layers.map(l => l.type+':'+(l.inst||(l.pat&&typeof l.pat==='object'?Object.keys(l.pat).join(''):''))).join(' ')); }
