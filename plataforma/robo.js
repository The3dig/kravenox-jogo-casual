// O jogo sem tela, para os robôs: as mesmas regras (base.js, mundo.js, jogo.js) rodando no Node, com relógio de mentira.
const fs = require('fs'), vm = require('vm'), dir = __dirname + '/jogo/', nada = () => { };
const el = new Proxy({}, { get: (t, k) => k === 'classList' ? { add: nada, remove: nada, toggle: nada, contains: () => false } : k === 'style' ? { setProperty: nada } : nada, set: () => true });
const rb = { agora: 0 }, rel = []; const ctx = { console, Math, performance, setTimeout: (f, ms) => rel.push([rb.agora + ms / 1000, f]), navigator: { language: 'pt' }, document: { querySelector: () => el, querySelectorAll: () => [], addEventListener: nada, body: el, documentElement: el, createElement: () => el }, addEventListener: nada, localStorage: { getItem: () => null, setItem: nada }, requestAnimationFrame: nada, innerWidth: 844, innerHeight: 390, fetch: () => new Promise(nada), matchMedia: () => ({ matches: true }) }; ctx.window = ctx; vm.createContext(ctx);
vm.runInContext(['base.js', 'mundo.js', 'jogo.js'].map(f => fs.readFileSync(dir + f, 'utf8').replace("'use strict';", '')).join('\n') + '\nthis.J=J;this.Mando=Mando;this.novoKx=novoKx;this.atualizaKx=atualizaKx;this.solido=solido;this.S=S;this.Som=Som;this.passo=passo;this.povoa=povoa;this.abre=(n,d,g)=>{J.fase={n,d,...FASES[n]};J.G=g;J.G0=g;J.W=d.W;J.H=d.H;J.pegas=new Set();povoa();};this.nasce=nasce;', ctx); const { J, Mando, novoKx, atualizaKx, solido } = ctx;


ctx.Som.toca = nada; ctx.Som.musica = nada; J.cam.larg = 18; J.cam.alt = 9;
function abre(n) { const t = fs.readFileSync(`${__dirname}/fases/${n}.txt`, 'utf8').split('MAPA\n')[1].split('\n').filter(Boolean).reverse(), d = JSON.parse(fs.readFileSync(`${__dirname}/fases/${n}.json`)); rb.agora = 0; rel.length = 0; J.venceu = false; J.portao = null; J.lugarChefe = null; J.arena = null; J.congela = J.lento = 0; J.ponto = null; J.mortes = J.quedas = 0; J.tempo = 0; ctx.abre(n, d, t.slice()); J.casulo.e = 1; J.escondido = false; ctx.nasce(J.inicio); J.est = 'joga'; return d; }
function tique() { ctx.passo(1 / 120); rb.agora += 1 / 120; for (let i = rel.length - 1; i >= 0; i--) if (rel[i][0] <= rb.agora) { const f = rel[i][1]; rel.splice(i, 1); f(); } }
const bot = require('./bot.js')(J, Mando, solido), lutaChefe = bot.lutaChefe;
module.exports = { ctx, J, Mando, abre, tique, rb, lutaChefe, solido, bot };
