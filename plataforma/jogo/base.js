'use strict';
// Kravenox Plataforma · base: desenho em WebGL (tudo em lote), imagens, som, toques. Unidade do mundo: 1 casa; y para cima.
const $ = s => document.querySelector(s), lim = (v, a, b) => v < a ? a : v > b ? b : v, mist = (a, b, t) => a + (b - a) * t, sorte = (a, b) => a + Math.random() * (b - a), um = l => l[Math.random() * l.length | 0], suave = t => t * t * (3 - 2 * t);

class Tela {
  constructor(cv) {
    this.cv = cv; this.tx = {}; const o = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' }; const g = this.g = cv.getContext('webgl2', o) || cv.getContext('webgl', o); if (!g) throw new Error('sem WebGL');
    this.v2 = typeof WebGL2RenderingContext !== 'undefined' && g instanceof WebGL2RenderingContext; this.N = 2400; this.buf = new ArrayBuffer(this.N * 4 * 24); this.f = new Float32Array(this.buf); this.u = new Uint32Array(this.buf); this.n = 0; this.t = null; this.lotes = 0; this.monta();
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.perdeu = true; }); cv.addEventListener('webglcontextrestored', () => { this.perdeu = false; this.monta(); for (const k in this.tx) { const t = this.tx[k]; t.id = null; t.ok = false; if (t.cv) this.sobe(t, t.cv); else this.busca(t); } });
  }
  monta() {
    const g = this.g, sh = (tipo, s) => { const x = g.createShader(tipo); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(x)); return x; };
    const p = this.p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;attribute vec2 b;attribute vec4 c;attribute vec4 d;uniform vec4 v;varying vec2 uv;varying vec4 co;varying vec4 ex;void main(){uv=b;co=c;ex=d;gl_Position=vec4((a-v.xy)*v.zw,0.,1.);}'));
    // co = cor e força; ex.x = o quanto soma luz (em vez de cobrir); ex.y = o quanto clareia (golpe)
    g.attachShader(p, sh(g.FRAGMENT_SHADER, 'precision mediump float;varying vec2 uv;varying vec4 co;varying vec4 ex;uniform sampler2D t;uniform float m;void main(){vec4 x=texture2D(t,uv);vec3 r=mix(x.rgb*co.rgb,vec3(1.,.9,.86)*x.a,ex.y);gl_FragColor=vec4(r*co.a*m,x.a*co.a*(1.-ex.x));}'));
    ['a', 'b', 'c', 'd'].forEach((n, i) => g.bindAttribLocation(p, i, n)); g.linkProgram(p); g.useProgram(p); this.uv = g.getUniformLocation(p, 'v'); this.um = g.getUniformLocation(p, 'm'); this.luz(this.br || 1);
    this.vb = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, this.vb); g.bufferData(g.ARRAY_BUFFER, this.buf.byteLength, g.DYNAMIC_DRAW); const ix = new Uint16Array(this.N * 6); for (let i = 0; i < this.N; i++) ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, ix, g.STATIC_DRAW); [[0, 2, g.FLOAT, false, 0], [1, 2, g.FLOAT, false, 8], [2, 4, g.UNSIGNED_BYTE, true, 16], [3, 4, g.UNSIGNED_BYTE, true, 20]].forEach(([l, n, t, z, o]) => { g.enableVertexAttribArray(l); g.vertexAttribPointer(l, n, t, z, 24, o); });
    g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); g.disable(g.DEPTH_TEST); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  }
  luz(b) { this.br = b; this.g.uniform1f(this.um, b); }
  tamanho(w, h) { if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; } this.g.viewport(0, 0, w, h); }
  sobe(t, im) { const g = this.g; this.solta_lote(); t.id = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t.id); this.t = null; g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); t.w = im.width; t.h = im.height; for (const [k, v] of [[g.TEXTURE_WRAP_S, t.repete && this.v2 ? g.REPEAT : g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_MIN_FILTER, this.v2 && t.mip ? g.LINEAR_MIPMAP_LINEAR : g.LINEAR]]) g.texParameteri(g.TEXTURE_2D, k, v); if (this.v2 && t.mip) g.generateMipmap(g.TEXTURE_2D); t.ok = true; }
  busca(t) { t.vindo = true; const im = new Image(); im.decoding = 'async'; im.onload = () => { t.vindo = false; if (!t.fora) { if (this.perdeu) return; this.sobe(t, im); } (t.quando || []).forEach(f => f()); t.quando = null; }; im.onerror = () => { t.vindo = false; t.erro = (t.erro || 0) + 1; if (t.erro < 4) setTimeout(() => this.busca(t), 900 * t.erro); }; im.src = t.url; }
  img(url, o) { let t = this.tx[url]; if (!t) { t = this.tx[url] = Object.assign({ url, ok: false, w: 1, h: 1, id: null }, o); this.busca(t); } return t; }
  larga(url) { const t = this.tx[url]; if (!t) return; this.solta_lote(); if (t.id) this.g.deleteTexture(t.id); t.fora = true; if (this.t === t) this.t = null; delete this.tx[url]; }
  pinta(nome, w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = this.tx[nome] = { cv: c, w, h, mip: true }; this.sobe(t, c); return t; }
  olha(cx, cy, larg, alt) { this.solta_lote(); this.g.uniform4f(this.uv, cx, cy, 2 / larg, 2 / alt); }
  solta_lote() { if (!this.n) return; const g = this.g; g.bindTexture(g.TEXTURE_2D, this.t.id); g.bufferSubData(g.ARRAY_BUFFER, 0, this.n === this.N ? this.f : this.f.subarray(0, this.n * 24)); g.drawElements(g.TRIANGLES, this.n * 6, g.UNSIGNED_SHORT, 0); this.n = 0; this.lotes++; }
  // pedaço (sx,sy,sw,sh) da imagem t no ponto (x,y), com o tamanho (w,h) em casas; ox, oy = onde fica o eixo (0 a 1)
  q(t, sx, sy, sw, sh, x, y, w, h, r = 0, vira = 1, cor = 0xffffff, a = 1, soma = 0, claro = 0, ox = .5, oy = .5) {
    if (!t || !t.ok || a <= .004) return; if (t !== this.t || this.n >= this.N) { this.solta_lote(); this.t = t; }
    const x0 = -w * ox * vira, x1 = w * (1 - ox) * vira, y0 = -h * oy, y1 = h * (1 - oy), c = r ? Math.cos(r) : 1, s = r ? Math.sin(r) : 0, u0 = sx / t.w, u1 = (sx + sw) / t.w, v0 = sy / t.h, v1 = (sy + sh) / t.h, f = this.f, u = this.u; let k = this.n * 24;
    const co = (cor >> 16 & 255) | (cor & 0xff00) | (cor & 255) << 16 | (lim(a, 0, 1) * 255) << 24, ex = (soma * 255 | 0) | (lim(claro, 0, 1) * 255 | 0) << 8;
    f[k] = x + x0 * c - y1 * s; f[k + 1] = y + x0 * s + y1 * c; f[k + 2] = u0; f[k + 3] = v0; u[k + 4] = co; u[k + 5] = ex; f[k + 6] = x + x1 * c - y1 * s; f[k + 7] = y + x1 * s + y1 * c; f[k + 8] = u1; f[k + 9] = v0; u[k + 10] = co; u[k + 11] = ex;
    f[k + 12] = x + x1 * c - y0 * s; f[k + 13] = y + x1 * s + y0 * c; f[k + 14] = u1; f[k + 15] = v1; u[k + 16] = co; u[k + 17] = ex; f[k + 18] = x + x0 * c - y0 * s; f[k + 19] = y + x0 * s + y0 * c; f[k + 20] = u0; f[k + 21] = v1; u[k + 22] = co; u[k + 23] = ex; this.n++;
  }
  tudo(t, x, y, w, h, r, vira, cor, a, soma, claro) { if (t && t.ok) this.q(t, 0, 0, t.w, t.h, x, y, w, h, r, vira, cor, a, soma, claro); }
  limpa(r, g_, b) { this.lotes = 0; this.g.clearColor(r, g_, b, 1); this.g.clear(this.g.COLOR_BUFFER_BIT); }
}

// ---- figuras: uma folha com todos os quadros, e um .json dizendo onde está cada um
class Folha {
  constructor(tela, url) { this.t = tela.img(url + '.webp', { mip: true }); this.m = null; this.url = url; const le = k => fetch(url + '.json').then(r => r.json()).then(j => { this.m = j; }).catch(() => { if (k < 6) setTimeout(() => le(k + 1), 900 * k); }); le(1); }
  get ok() { return this.t.ok && !!this.m; }
  // quadro k do movimento n, com o pé em (x,y); esc = casas por ponto da folha
  faz(tela, n, k, x, y, esc, vira = 1, cor, a, claro, r = 0, soma = 0) { if (!this.ok) return; const l = this.m.q[n] || this.m.q[Object.keys(this.m.q)[0]], z = l[lim(k | 0, 0, l.length - 1)]; const [sx, sy, sw, sh, ox, oy] = z; tela.q(this.t, sx, sy, sw, sh, x, y, sw * esc, sh * esc, r, vira, cor, a, soma, claro, ox, oy); }
  n(m) { return this.m && this.m.q[m] ? this.m.q[m].length : 1; }
}

// ---- som
const Som = {
  ac: null, bufs: {}, mudo: false, vol: { m: .55, e: .9 }, ult: {}, faixa: null,
  liga() { if (this.ac) { if (this.ac.state !== 'running') this.ac.resume().catch(() => { }); return; } try { this.ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; } const a = this.ac; this.geral = a.createGain(); this.geral.connect(a.destination); this.gm = a.createGain(); this.ge = a.createGain(); this.gm.connect(this.geral); this.ge.connect(this.geral); this.ajusta(); if (this.quer) this.musica(this.quer, true); for (const n in EFEITOS) this.pega('som/' + n + '.m4a'); },
  ajusta() { if (!this.ac) return; this.geral.gain.value = this.mudo ? 0 : 1; this.gm.gain.value = this.vol.m; this.ge.gain.value = this.vol.e; },
  pega(u) { return this.bufs[u] || (this.bufs[u] = fetch(u).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(b => new Promise((s, n) => this.ac.decodeAudioData(b, s, n))).catch(() => { delete this.bufs[u]; return null; })); },
  // o mesmo som não se repete em cima dele mesmo, e muda um pouco a cada vez
  toca(n, vol = 1, tom = 1, folga = .05) { if (!this.ac || this.mudo) return; const e = EFEITOS[n], t = this.ac.currentTime; if (!e || t - (this.ult[n] || -9) < folga) return; this.ult[n] = t; this.pega('som/' + n + '.m4a').then(b => { if (!b) return; const s = this.ac.createBufferSource(), g = this.ac.createGain(); s.buffer = b; s.playbackRate.value = tom * sorte(.94, 1.06); g.gain.value = e * vol; s.connect(g); g.connect(this.ge); s.start(); }); },
  musica(n, ja) { if (this.quer === n && !ja) return; this.quer = n; if (!this.ac) return; const a = this.ac, velha = this.faixa, ficha = this.faixa = { n }; if (velha && velha.s) { velha.g.gain.setTargetAtTime(0, a.currentTime, .35); velha.s.stop(a.currentTime + 1.6); } if (!n) return; this.pega('som/mus-' + n + '.m4a').then(b => { if (!b || this.faixa !== ficha) return; ficha.s = a.createBufferSource(); ficha.g = a.createGain(); ficha.s.buffer = b; ficha.s.loop = true; ficha.g.gain.value = 0; ficha.g.gain.setTargetAtTime(1, a.currentTime, .6); ficha.s.connect(ficha.g); ficha.g.connect(this.gm); ficha.s.start(); }); }
};
const EFEITOS = { corte1: .55, corte2: .55, corte3: .6, acerto1: .6, acerto2: .6, acerto3: .65, dano: .8, esmagamento: .9, estouro: .8, gema: .35, cura: .6, nivel: .8, chefe: .9, batida: .6, colocar: .5, escudo: .6, onda: .6, raio1: .5, raio2: .5 };

// ---- comandos: teclado, controle e dedos (quantos forem)
const Mando = {
  x: 0, y: 0, pulo: false, tec: {}, novo: {}, bot: {},
  aperta(n) { if (!this.bot[n]) this.novo[n] = 1; this.bot[n] = true; }, solta(n) { this.bot[n] = false; },
  pega(n) { if (this.novo[n]) { this.novo[n] = 0; return true; } return false; },
  inicia() {
    const T = { ArrowLeft: 'esq', KeyA: 'esq', ArrowRight: 'dir', KeyD: 'dir', ArrowUp: 'cima', KeyW: 'cima', ArrowDown: 'baixo', KeyS: 'baixo', Space: 'pulo', KeyZ: 'pulo', KeyX: 'golpe', KeyJ: 'golpe', KeyC: 'avanco', KeyK: 'avanco', KeyV: 'poder', KeyL: 'poder', Escape: 'pausa', KeyP: 'pausa', Enter: 'ok' };
    addEventListener('keydown', e => { const n = T[e.code]; if (!n) return; if (e.target.tagName !== 'BUTTON' || n !== 'ok') e.preventDefault(); if (!e.repeat) { Som.liga(); this.tec[n] = true; this.aperta(n); } }); addEventListener('keyup', e => { const n = T[e.code]; if (n) { this.tec[n] = false; this.solta(n); } });
    // o polegar esquerdo: encosta em qualquer lugar do lado esquerdo e arrasta; o meio vem junto quando o dedo passa do raio
    const z = $('#zona'), a = $('#anel'), b = $('#bola'), R = 46; this.dedo = null; const poe = () => { const d = this.dedo; a.style.transform = `translate(${d.x0}px,${d.y0}px)`; b.style.transform = `translate(${d.x0 + lim(d.x - d.x0, -R, R)}px,${d.y0 + lim(d.y - d.y0, -R, R) * .6}px)`; };
    z.addEventListener('pointerdown', e => { e.preventDefault(); Som.liga(); if (this.dedo) return; try { z.setPointerCapture(e.pointerId); } catch (x) { } this.dedo = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY }; $('#manche').classList.add('vivo'); poe(); });
    z.addEventListener('pointermove', e => { const d = this.dedo; if (!d || d.id !== e.pointerId) return; d.x = e.clientX; d.y = e.clientY; const dx = d.x - d.x0; if (Math.abs(dx) > R) d.x0 = d.x - Math.sign(dx) * R; const dy = d.y - d.y0; if (Math.abs(dy) > R) d.y0 = d.y - Math.sign(dy) * R; poe(); });
    const sai = e => { if (this.dedo && this.dedo.id === e.pointerId) { this.dedo = null; $('#manche').classList.remove('vivo'); } }; ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(n => z.addEventListener(n, sai));
    document.querySelectorAll('[data-b]').forEach(el => { const n = el.dataset.b; el.addEventListener('pointerdown', e => { e.preventDefault(); Som.liga(); try { el.setPointerCapture(e.pointerId); } catch (x) { } el.classList.add('ap'); this.aperta(n); }); const f = () => { el.classList.remove('ap'); this.solta(n); };['pointerup', 'pointercancel', 'lostpointercapture'].forEach(k => el.addEventListener(k, f)); });
    addEventListener('contextmenu', e => e.preventDefault()); addEventListener('blur', () => this.zera()); document.addEventListener('visibilitychange', () => { if (document.hidden) this.zera(); });
  },
  zera() { this.dedo = null; this.tec = {}; this.bot = {}; this.novo = {}; $('#manche').classList.remove('vivo'); document.querySelectorAll('[data-b]').forEach(e => e.classList.remove('ap')); },
  le() {
    let x = (this.tec.dir ? 1 : 0) - (this.tec.esq ? 1 : 0), y = (this.tec.cima ? 1 : 0) - (this.tec.baixo ? 1 : 0); const d = this.dedo; if (d) { const k = (d.x - d.x0) / 46; x = Math.abs(k) < .22 ? 0 : Math.sign(k) * lim((Math.abs(k) - .1) / .55, 0, 1); y = Math.abs(d.y - d.y0) > 30 ? -Math.sign(d.y - d.y0) : 0; }
    const gp = navigator.getGamepads ? [...navigator.getGamepads()].find(g => g && g.connected) : null; if (gp) { const ex = gp.axes[0] || 0, ey = gp.axes[1] || 0, B = i => gp.buttons[i] && gp.buttons[i].pressed; if (Math.abs(ex) > .25) x = lim(ex * 1.15, -1, 1); if (Math.abs(ey) > .5) y = -Math.sign(ey); if (B(14)) x = -1; if (B(15)) x = 1; if (B(13)) y = -1; if (B(12)) y = 1; this.gp = this.gp || {}; for (const [i, n] of [[0, 'pulo'], [2, 'golpe'], [1, 'avanco'], [5, 'avanco'], [3, 'poder'], [9, 'pausa'], [0, 'ok']]) { const a = B(i), k = i + n; if (a && !this.gp[k]) this.aperta(n); if (!a && this.gp[k]) this.solta(n); this.gp[k] = a; } }
    this.x = x; this.y = y; this.pulo = !!this.bot.pulo;
  }
};
