'use strict';
// Kravenox Plataforma · os bichos das fases de fora do Abismo. Entram na mesma tabela BICHOS (mundo.js): faz(b, dt) decide, b.q e b.k escolhem o quadro.
const anda_ = (b, dt, v, passo = 9, n = 8, beira = .8) => { b.vx = b.dir * v; const bat = cai(b, dt); if (b.chao && (bat || !chaoEm(b, b.x + b.dir * beira))) { b.dir *= -1; b.virou = b.te; } b.q = 'anda'; b.k = b.te * passo % n; };
const solto_ = (b, dt) => { b.vx *= Math.pow(.01, dt); cai(b, dt); };
// golpe de bicho: caixa na frente que fere
const fere_ = (b, dx, dy, w, h) => { const p = J.p; if (noRet(p, b.x + b.dir * dx, b.y + dy, w, h)) ferirKx(b.d.dano, Math.sign(p.x - b.x) || b.dir); };
const tiro_ = (b, o) => J.tiros.push(Object.assign({ x: b.x + b.dir * b.hw, y: b.y + b.h * .6, vx: b.dir * 6, vy: 0, g: 0, t: 0, r: 0, tipo: 'bola', raio: .32, dano: b.d.dano, cor: 0x9a50ff }, o));
Object.assign(BICHOS, {
  // a Sentinela do Vazio: marcha, levanta a espada e corta; de frente e parada, o escudo do elmo segura o golpe fraco? não: apanha normal, mas é dura
  sentinela: {
    f: 'sentinela', hw: .42, h: 1.62, vida: 5, da: 5, dano: 18, firme: 1, ini(b) { b.e = 'anda'; b.esp = 0; }, faz(b, dt) {
      if (b.tonto > 0 && b.e !== 'corta') { solto_(b, dt); b.q = 'dano'; b.k = 0; if (b.e !== 'arma') b.e = 'anda'; return; } b.esp -= dt; const p = J.p, ve = perto(b, 7, 2.2);
      if (b.e === 'anda') { if (ve && Math.abs(p.x - b.x) > .5) { const d = Math.sign(p.x - b.x); if (b.te - (b.virou || -9) > .5) b.dir = d; } anda_(b, dt, ve ? 1.9 : 1.0, ve ? 10 : 7); if (ve && b.esp <= 0 && Math.abs(p.x - b.x) < 2.3) { b.e = 'arma'; b.tq = 0; b.dir = Math.sign(p.x - b.x) || 1; } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(2, b.tq * 6); b.aviso = b.tq / .55; if (b.tq > .55) { b.e = 'corta'; b.tq = 0; b.aviso = 0; Som.toca('corte3', .6, .9); fx({ tx: 'rasgo', x: b.x, y: b.y, preso: b, dx: b.dir * 1.1, dy: .8, d: .18, e0: 1.9, e1: 2.4, vira: b.dir, cor: 0xb070ff, soma: .9, a: .9 }); } }
      else { b.tq += dt; b.q = 'golpe'; b.k = Math.min(3, b.tq * 16); b.vx = b.tq < .12 ? b.dir * 6 : 0; cai(b, dt); if (b.tq < .22) fere_(b, 1.1, .8, 1.9, 1.5); if (b.tq > .75) { b.e = 'anda'; b.esp = sorte(.6, 1.1); } }
    }
  },
  // a Sentinela Esférica: anda de quatro patas, para, mira com o olho e solta uma bola de luz
  esfera: {
    f: 'esfera', hw: .5, h: .95, vida: 3, da: 4, dano: 13, ini(b) { b.e = 'anda'; b.esp = sorte(.4, 1.6); }, faz(b, dt) {
      if (b.tonto > 0) { solto_(b, dt); b.q = 'dano'; b.k = 0; b.e = 'anda'; b.esp = .6; return; } b.esp -= dt; const p = J.p; if (b.e === 'anda') { anda_(b, dt, 1.2); if (b.esp <= 0 && perto(b, 7.5, 3.4)) { b.e = 'arma'; b.tq = 0; b.dir = Math.sign(p.x - b.x) || 1; Som.toca('raio1', .3, 1.4); } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(1, b.tq * 4); b.aviso = b.tq / .7; if (b.tq > .7) { const a = Math.atan2(p.y + .6 - b.y - .6, p.x - b.x); tiro_(b, { vx: Math.cos(a) * 6.6, vy: Math.sin(a) * 6.6, y: b.y + .65 }); Som.toca('raio2', .5, 1.2); b.e = 'solta'; b.tq = 0; b.aviso = 0; } } else { b.tq += dt; b.q = 'bote'; b.k = 0; cai(b, dt); if (b.tq > .4) { b.e = 'anda'; b.esp = sorte(1.4, 2.4); } }
    }
  },
  // a raiz que rasteja: devagar, mas estica o topo e chicoteia; some no chão e volta perto dele
  raiz: {
    f: 'raiz', hw: .6, h: 1.0, vida: 4, da: 4, dano: 15, firme: 1, ini(b) { b.e = 'anda'; b.esp = 1; b.fundo = 0; }, faz(b, dt) {
      if (b.tonto > 0) { solto_(b, dt); b.q = 'dano'; b.k = 0; b.e = 'anda'; return; } b.esp -= dt; const p = J.p; if (b.e === 'anda') { if (perto(b, 6, 2.5) && b.te - (b.virou || -9) > .7) b.dir = Math.sign(p.x - b.x) || 1; anda_(b, dt, .9, 7); if (b.esp <= 0 && perto(b, 2.0, 1.8)) { b.e = 'arma'; b.tq = 0; b.dir = Math.sign(p.x - b.x) || 1; } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(1, b.tq * 4); b.aviso = b.tq / .5; if (b.tq > .5) { b.e = 'bote'; b.tq = 0; b.aviso = 0; Som.toca('corte2', .6, .7); } } else { b.tq += dt; b.vx = b.tq < .16 ? b.dir * 5 : 0; cai(b, dt); b.q = 'bote'; b.k = b.tq > .1 ? 1 : 0; if (b.tq < .25) fere_(b, .9, .5, 1.5, 1.1); if (b.tq > .6) { b.e = 'anda'; b.esp = sorte(.7, 1.3); } }
    }
  },
  // o verme de dentes: fica escondido no chão e salta de boca aberta quando ele passa
  verme: {
    f: 'verme', hw: .5, h: 1.3, vida: 3, da: 4, dano: 17, pesado: 1, ini(b) { b.e = 'toca'; b.fundo = 1; b.esp = 0; b.alvo = 0; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; b.vx = 0; if (b.e === 'toca') { b.fundo = Math.min(1, b.fundo + dt * 3); b.alvo = 0; b.q = 'anda'; b.k = 0; if (Math.random() < dt * 4 && perto(b, 9, 4)) poeira(b.x + sorte(-.4, .4), b.y, 1); if (b.esp <= 0 && perto(b, 2.4, 2.2)) { b.e = 'sobe'; b.tq = 0; b.dir = Math.sign(p.x - b.x) || 1; poeira(b.x, b.y, 8); lascas(b.x, b.y, 8, TEMA.lasca); Som.toca('esmagamento', .45, 1.5); } }
      else if (b.e === 'sobe') { b.tq += dt; b.fundo = Math.max(0, 1 - b.tq * 5); b.alvo = undefined; b.q = 'arma'; b.k = Math.min(1, b.tq * 5); b.aviso = b.tq / .45; if (b.tq > .45) { b.e = 'morde'; b.tq = 0; b.aviso = 0; b.dir = Math.sign(p.x - b.x) || 1; Som.toca('corte3', .6, .7); } }
      else if (b.e === 'morde') { b.tq += dt; b.q = 'bote'; b.k = b.tq > .09 ? 1 : 0; if (b.tq < .22) fere_(b, .8, .6, 1.5, 1.2); if (b.tq > .3) { b.q = 'anda'; b.k = b.te * 8 % 8; } if (b.tq > 1.5) { b.e = 'toca'; b.esp = 1.1; } }
    }
  },
  // o fragmento errante: gira no ar e vem quicando
  fragmento: {
    f: 'fragmento', hw: .42, h: .9, vida: 2, da: 3, dano: 13, voa: 1, ini(b) { b.bx = b.x; b.by = b.y; b.e = 'ronda'; b.esp = 1; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; b.q = 'anda'; b.k = b.te * (b.e === 'bote' ? 18 : 6) % 8; if (b.tonto > 0) { b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= Math.pow(.03, dt); b.vy *= Math.pow(.03, dt); return; }
      if (b.e === 'ronda') { b.vx += (b.bx + Math.sin(b.te * .9) * 1.6 - b.x) * 4 * dt; b.vy += (b.by + Math.sin(b.te * 1.7) * .5 - b.y) * 5 * dt; b.vx *= Math.pow(.2, dt); b.vy *= Math.pow(.2, dt); if (b.esp <= 0 && perto(b, 6.5, 4)) { b.e = 'arma'; b.tq = 0; } } else if (b.e === 'arma') { b.tq += dt; b.vx *= Math.pow(.001, dt); b.vy *= Math.pow(.001, dt); b.aviso = b.tq / .5; if (b.tq > .5) { b.aviso = 0; const a = Math.atan2(p.y + .5 - b.y - .4, p.x - b.x); b.e = 'bote'; b.tq = 0; b.vx = Math.cos(a) * 8.5; b.vy = Math.sin(a) * 8.5; b.dir = Math.sign(b.vx) || 1; Som.toca('raio1', .3, 1.8); } }
      else { b.tq += dt; const X = Math.floor(b.x + Math.sign(b.vx) * .5), Y = Math.floor(b.y + .45 + Math.sign(b.vy) * .5); if (solido(X, Math.floor(b.y + .45))) { b.vx *= -.95; faiscas(b.x, b.y + .4, 5, 0, 0x60ffe0, .5); } if (solido(Math.floor(b.x), Y)) { b.vy *= -.95; faiscas(b.x, b.y + .4, 5, 0, 0x60ffe0, .5); } if (b.tq > 1.8) { b.e = 'ronda'; b.esp = sorte(1.2, 2.2); b.bx = b.x; b.by = lim(b.y, b.by - 2, b.by + 2); } } b.x += b.vx * dt; b.y += b.vy * dt;
    }
  },
  // o Soldado de Pedra: quatro braços; bate com todos e, de longe, atira o machado
  soldado: {
    f: 'soldado', hw: .62, h: 1.75, vida: 8, da: 7, dano: 20, firme: 2, ini(b) { b.e = 'anda'; b.esp = 0; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; if (b.tonto > 0 && b.e === 'anda') { solto_(b, dt); b.q = 'dano'; b.k = 0; return; } const ve = perto(b, 8, 2.6); if (b.e === 'anda') { if (ve && b.te - (b.virou || -9) > .7) b.dir = Math.sign(p.x - b.x) || 1; anda_(b, dt, ve ? 1.5 : .8, 7); const d = Math.abs(p.x - b.x); if (ve && b.esp <= 0 && (d < 2.2 || d > 4)) { b.e = 'arma'; b.tq = 0; b.longe = d > 4; b.dir = Math.sign(p.x - b.x) || 1; } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(2, b.tq * 5); b.aviso = b.tq / .65; if (b.tq > .65) { b.e = 'golpe'; b.tq = 0; b.aviso = 0; if (b.longe) { const t = .95; tiro_(b, { tipo: 'machado', x: b.x + b.dir * .7, y: b.y + 1.8, vx: (p.x - b.x) / t, vy: 9, g: 20, raio: .4 }); Som.toca('corte2', .7, .6); } else { Som.toca('esmagamento', .6, 1.2); treme(.25); } } } else { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'golpe'; b.k = Math.min(3, b.tq * 14); if (!b.longe && b.tq < .22) fere_(b, 1.1, .8, 1.9, 1.8); if (b.tq > .8) { b.e = 'anda'; b.esp = sorte(1, 1.8); } }
    }
  },
  // o Arauto: quatro braços e placas de cristal; bate, solta três luzes e avança. É um chefe pequeno
  arauto: {
    f: 'arauto', hw: .8, h: 2.5, vida: 22, da: 9, dano: 20, firme: 2, pesado: 1, ini(b) { b.e = 'anda'; b.esp = .8; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; b.tonto = 0; if (b.e === 'anda') { b.dir = Math.sign(p.x - b.x) || 1; const d = Math.abs(p.x - b.x); b.vx = d > 1.8 ? b.dir * 2.3 : 0; cai(b, dt); b.q = 'parado'; b.k = b.te * 8 % 6; if (b.esp <= 0) { b.lance = d < 2.8 ? 'golpe' : Math.random() < .5 ? 'conjura' : 'corre'; b.e = 'arma'; b.tq = 0; } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = b.lance === 'conjura' ? 'conjura' : 'arma'; b.k = Math.min(2, b.tq * 5); b.aviso = b.tq / .6; if (b.tq > .6) { b.e = b.lance; b.tq = 0; b.aviso = 0; b.fez = 0; b.dir = Math.sign(p.x - b.x) || 1; } }
      else if (b.e === 'golpe') { b.tq += dt; b.q = 'golpe'; b.k = Math.min(2, b.tq * 12); b.vx = b.tq < .15 ? b.dir * 7 : 0; cai(b, dt); if (!b.fez) { b.fez = 1; Som.toca('corte3', .8, .7); fx({ tx: 'rasgo', x: b.x, y: b.y, preso: b, dx: b.dir * 1.5, dy: 1.2, d: .2, e0: 2.8, e1: 3.4, vira: b.dir, cor: 0xff7050, soma: .9 }); } if (b.tq < .24) fere_(b, 1.4, 1.1, 2.6, 2.2); if (b.tq > .8) { b.e = 'anda'; b.esp = sorte(.6, 1.1); } }
      else if (b.e === 'conjura') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'conjura'; b.k = 2; if (!b.fez) { b.fez = 1; for (const v of [-1, 0, 1]) { const a = Math.atan2(p.y + .6 - b.y - 1.6, p.x - b.x) + v * .3; tiro_(b, { vx: Math.cos(a) * 7.4, vy: Math.sin(a) * 7.4, y: b.y + 1.6, cor: 0xff6040, dano: 14 }); } Som.toca('raio2', .7, .8); } if (b.tq > .7) { b.e = 'anda'; b.esp = sorte(.8, 1.3); } }
      else { b.tq += dt; b.q = 'golpe'; b.k = 1; b.vx = b.dir * 11; const bat = cai(b, dt); if (Math.random() < .5) poeira(b.x, b.y, 1, b.dir); fere_(b, .8, 1.1, 1.8, 2.2); if (bat || b.tq > .75) { b.e = 'cansa'; b.tq = 0; b.vx = 0; } } if (b.e === 'cansa') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'tonta'; b.k = b.te * 6 % 4; if (b.tq > 1.1) { b.e = 'anda'; b.esp = .5; } }
    }
  },
  // o Servo do Primeiro: voa em onda e mergulha
  servo: {
    f: 'servo', hw: .7, h: .8, vida: 3, da: 4, dano: 16, voa: 1, ini(b) { b.bx = b.x; b.by = b.y; b.e = 'ronda'; b.esp = sorte(.5, 1.5); b.dir = -1; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; if (b.tonto > 0) { b.q = 'dano'; b.k = 0; b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= Math.pow(.04, dt); b.vy *= Math.pow(.04, dt); return; } b.q = 'anda'; b.k = b.te * 10 % 8;
      if (b.e === 'ronda') { const v = perto(b, 9, 6), ax = v ? p.x + (b.x > p.x ? 3.6 : -3.6) : b.bx + Math.sin(b.te * .6) * 3, ay = (v ? p.y + 2.9 : b.by) + Math.sin(b.te * 2) * .4; b.vx += lim(ax - b.x, -2, 2) * 7 * dt; b.vy += lim(ay - b.y, -2, 2) * 8 * dt; b.vx *= Math.pow(.18, dt); b.vy *= Math.pow(.15, dt); b.dir = v ? Math.sign(p.x - b.x) || 1 : Math.sign(b.vx) || b.dir; if (v && b.esp <= 0) { b.e = 'arma'; b.tq = 0; Som.toca('raio2', .25, 1.6); } }
      else if (b.e === 'arma') { b.tq += dt; b.q = 'arma'; b.k = 0; b.vx *= Math.pow(.002, dt); b.vy = .9; b.aviso = b.tq / .45; if (b.tq > .45) { b.aviso = 0; b.e = 'bote'; b.tq = 0; const a = Math.atan2(p.y + .4 - b.y, p.x - b.x); b.vx = Math.cos(a) * 11; b.vy = Math.sin(a) * 11; b.dir = Math.sign(b.vx) || 1; } } else { b.tq += dt; b.q = 'bote'; b.k = b.tq > .2 ? 1 : 0; if (b.tq > .55) b.vy += 24 * dt; if (b.tq > .9) { b.e = 'ronda'; b.esp = sorte(1, 1.9); } } b.x += b.vx * dt; b.y += b.vy * dt;
    }
  },
  // o punho do gigante: cai onde ele estava, fica preso no chão e apanha pelo dono
  punho: {
    f: 'punho', hw: .85, h: 2.6, vida: 1e6, da: 0, dano: 0, pesado: 1, voa: 1, ini(b) { b.e = 'mira'; b.tq = 0; b.alvo = 0; b.av0 = b.av0 || .75; b.ant = b.vida; }, dor(b) { const q = b.dono; if (!q || q.morto) return; q.vida -= b.ant - b.vida; b.ant = b.vida; q.claro = .7; dorChefe(q); if (q.vida <= 0) mataBicho(q, 1); },
    faz(b, dt) { const p = J.p, A = J.arena; b.tq += dt; b.q = 'cai'; b.k = 0; b.tonto = 0; b.vx = 0; if (!A || (b.dono && b.dono.morto)) { b.morto = 1; return; }
      if (b.e === 'mira') { b.alvo = 0; if (b.tq < b.av0 - .28) b.x = mist(b.x, lim(p.x + (b.des || 0), A.x0 + 1, A.x1 - 1), 1 - Math.pow(.002, dt)); b.y = A.y0 + 11; if (!b.zo && b.tq > .08) { b.zo = 1; zona({ x: b.x, y: A.y0, w: 2.2, h: .1, av: b.av0, du: 0, dano: 0, tipo: 'sombra', segue: { get x() { return b.x; }, y: A.y0 + .2 } }); } if (b.tq > b.av0) { b.e = 'cai'; b.tq = 0; } }
      else if (b.e === 'cai') { b.y -= 34 * dt; if (Math.abs(p.x - b.x) < 1.15 && p.y + p.h > b.y && p.y < b.y + 2.6) ferirKx(20, Math.sign(p.x - b.x) || 1); if (b.y <= A.y0) { b.y = A.y0; b.e = 'preso'; b.tq = 0; b.alvo = undefined; treme(.7); vibra(80); Som.toca('esmagamento', 1, .7); poeira(b.x - 1, b.y, 10, -1); poeira(b.x + 1, b.y, 10, 1); lascas(b.x, b.y + .2, 12, TEMA.lasca); if (b.onda) for (const l of [-1, 1]) J.tiros.push({ x: b.x + l * 1.2, y: b.y, vx: l * 7.4, vy: 0, g: 0, t: 0, tipo: 'onda', l }); } }
      else if (b.e === 'preso') { if (b.tq > (b.fica || 1.7)) { b.e = 'sobe'; b.tq = 0; } } else { b.alvo = 0; b.y += 16 * dt; if (b.y > A.y0 + 12) b.morto = 1; } }
  },
  // o Carcereiro: guarda as correntes. Pesado, lento, e a corrente alcança longe
  carcereiro: {
    f: 'carcereiro', hw: .95, h: 2.9, vida: 30, da: 12, dano: 20, firme: 2, pesado: 1, ini(b) { b.e = 'anda'; b.esp = 1; }, faz(b, dt) {
      const p = J.p; b.esp -= dt; b.tonto = 0; if (b.e === 'anda') { b.dir = Math.sign(p.x - b.x) || 1; const d = Math.abs(p.x - b.x); b.vx = d > 2.4 ? b.dir * 1.7 : 0; cai(b, dt); b.q = b.vx ? 'anda' : 'parado'; b.k = b.te * 7 % 6; if (b.esp <= 0) { b.lance = d < 3.4 ? 'golpe' : 'corrente'; b.e = 'arma'; b.tq = 0; } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(2, b.tq * 4); b.aviso = b.tq / .7; if (b.tq > .7) { b.e = b.lance; b.tq = 0; b.aviso = 0; b.fez = 0; b.dir = Math.sign(p.x - b.x) || 1; } }
      else if (b.e === 'golpe') { b.tq += dt; b.q = 'golpe'; b.k = Math.min(2, b.tq * 11); b.vx = b.tq < .15 ? b.dir * 6 : 0; cai(b, dt); if (!b.fez) { b.fez = 1; Som.toca('esmagamento', .7, .9); treme(.35); fx({ tx: 'rasgo', x: b.x, y: b.y, preso: b, dx: b.dir * 1.8, dy: 1.3, d: .24, e0: 3.2, e1: 4, vira: b.dir, cor: 0xff5060, soma: .9 }); for (const l of [-1, 1]) tiro_(b, { tipo: 'onda', x: b.x + l * 1.4, y: b.y, vx: l * 7, vy: 0, l }); } if (b.tq < .26) fere_(b, 1.7, 1.2, 3.0, 2.4); if (b.tq > 1.2) { b.e = 'anda'; b.esp = sorte(.7, 1.2); } }
      else { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'golpe'; b.k = 1; const e = Math.min(1, b.tq / .28) * (b.tq > .7 ? Math.max(0, 1.1 - b.tq) / .4 : 1) * 8; if (!b.fez) { b.fez = 1; Som.toca('corte2', .9, .5); } for (let i = 0; i < 4; i++) fx({ tx: 'brilho', x: b.x + b.dir * (1 + e * i / 4), y: b.y + 1.0, d: .07, e0: .5, e1: .3, cor: 0xff4060, soma: 1 }); if (e > .5 && Math.abs(p.y + .6 - b.y - 1.0) < 1.0 && (p.x - b.x) * b.dir > 0 && Math.abs(p.x - b.x) < 1 + e) { ferirKx(16, -b.dir); } if (b.tq > 1.15) { b.e = 'anda'; b.esp = sorte(.6, 1.1); } }
    }
  },
  // a mão pálida que sai da terra e agarra (Vale dos Mortos)
  mao: {
    f: 'mao', hw: .3, h: .9, vida: 1, da: 2, dano: 12, pesado: 1, ini(b) { b.e = 'toca'; b.fundo = 1; b.esp = 0; b.alvo = 0; }, faz(b, dt) { const p = J.p; b.esp -= dt; b.vx = 0; b.q = 'anda'; b.k = b.te * 6 % 4; if (b.e === 'toca') { b.alvo = 0; b.fundo = Math.min(1, b.fundo + dt * 4); if (b.esp <= 0 && perto(b, 1.7, 2)) { b.e = 'sobe'; b.tq = 0; b.x = lim(p.x + p.vx * .3, b.bx0 - 1.6, b.bx0 + 1.6); poeira(b.x, b.y, 5); } } else { b.tq += dt; b.fundo = b.tq < .3 ? 1 - b.tq * 1.2 : Math.max(0, b.fundo - dt * 7); b.alvo = b.tq > .3 ? undefined : 0; b.aviso = b.tq < .3 ? b.tq / .3 : 0; if (b.tq > 1.5) { b.e = 'toca'; b.esp = 1; } } }
  }
});
BICHOS.mao.ini = b => { b.e = 'toca'; b.fundo = 1; b.esp = 0; b.alvo = 0; b.bx0 = b.x; };
