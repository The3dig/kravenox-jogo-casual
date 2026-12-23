// Toca as músicas no navegador (Web Audio), uma por vez. Por que não pelo motor do
// jogo: a cada troca de música o Godot guardava uma cópia inteira dela na memória e
// nunca soltava (de 20 a 40 MB por troca), e o Safari do iPhone reiniciava a página.
// window.KX_MUSICAS = { nome: [arquivo, segundos do laço ou 0] } vem do versionar.py.
window.kxMus = (function () {
	var C = null, atual = null, nome = '', vol = 0.5, fila = [], ocupado = false, pronta = { n: '', b: null };
	var RESERVA = ['abismo', 'batalha', 'reino'];
	function ctx() {
		if (C) return C;
		var A = window.AudioContext || window.webkitAudioContext;
		try { C = new A({ latencyHint: 'playback' }); } catch (e) { C = new A(); }
		var acorda = function () { if (!document.hidden && C.state !== 'running') C.resume(); };
		['touchend', 'pointerup', 'click', 'keydown'].forEach(function (e) { window.addEventListener(e, acorda, { capture: true, passive: true }); });
		document.addEventListener('visibilitychange', function () { if (document.hidden) C.suspend(); else C.resume(); });
		return C;
	}
	function decodifica(b) {
		// em 32 kHz: ocupa um terço a menos de memória e não faz diferença no celular
		var O = window.OfflineAudioContext || window.webkitOfflineAudioContext;
		var tenta = function (c) { return new Promise(function (ok, nao) { var p = c.decodeAudioData(b.slice(0), ok, nao); if (p && p.catch) p.catch(nao); }); };
		var o; try { o = new O(2, 32, 32000); } catch (e) { return tenta(ctx()); }
		return tenta(o).catch(function () { return tenta(ctx()); });
	}
	function busca(n) {
		var m = (window.KX_MUSICAS || {})[n];
		if (!m) return Promise.reject(new Error('sem ' + n));
		return fetch(m[0]).then(function (r) { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); });
	}
	function solta(x, t) {
		if (!x) return;
		var g = x.g.gain, a = C.currentTime;
		g.cancelScheduledValues(a); g.setValueAtTime(g.value, a); g.linearRampToValueAtTime(0, a + t);
		setTimeout(function () { try { x.s.stop(); } catch (e) {} x.s.disconnect(); x.g.disconnect(); try { x.s.buffer = null; } catch (e) {} }, t * 1000 + 100);
	}
	// de: em que segundo começa; sobe: em quanto tempo chega ao volume
	function comeca(n, buf, laco, dur, de, sobe) {
		var c = ctx(), s = c.createBufferSource(), g = c.createGain();
		s.buffer = buf; g.gain.value = 0; s.connect(g); g.connect(c.destination);
		if (laco && dur) { s.loop = true; s.loopStart = 0.5; s.loopEnd = 0.5 + dur; }
		solta(atual, 0.6); atual = { s: s, g: g, em: c.currentTime, de: de };
		s.start(0, de !== undefined ? de : laco && dur ? 0.5 : 0);
		g.gain.linearRampToValueAtTime(vol, c.currentTime + (sobe || 0.9));
	}
	function toca(n, laco, usa) {
		var m = (window.KX_MUSICAS || {})[usa] || [];
		return busca(usa).then(decodifica).then(function (buf) { if (nome === n && vol > 0) comeca(n, buf, laco, m[1]); });
	}
	function proxima() {
		if (ocupado || !fila.length) return;
		ocupado = true;
		busca(fila.shift()).catch(function () {}).then(function () { ocupado = false; setTimeout(proxima, 1500); });
	}
	return {
		tocar: function (n, laco) {
			n = String(n); if (n === nome) return; nome = n;
			toca(n, laco, n).catch(function () {
				// sem internet e sem essa música guardada: usa uma que já esteja no aparelho
				var l = RESERVA.slice(), tenta = function () { if (nome !== n || !l.length) return; toca(n, true, l.shift()).catch(tenta); }; tenta();
			});
		},
		volume: function (v) {
			vol = Math.max(0, Math.min(1, +v || 0));
			if (vol <= 0) { solta(atual, 0.15); atual = null; nome = ''; return; }
			if (atual) { var g = atual.g.gain, a = C.currentTime; g.cancelScheduledValues(a); g.setTargetAtTime(vol, a, 0.05); }
		},
		// abertura animada: a trilha é baixada e aberta antes, e começa no segundo exato da
		// cena (somando o atraso do aparelho), para os golpes caírem nos cortes
		preparar: function (n) {
			n = String(n); if (pronta.n === n) return; pronta = { n: n, b: null };
			busca(n).then(decodifica).then(function (b) { if (pronta.n === n) pronta.b = b; }).catch(function () { if (pronta.n === n) pronta = { n: '', b: null }; });
		},
		tocarDe: function (n, seg) {
			n = String(n); if (pronta.n !== n || !pronta.b || vol <= 0) return false;
			var b = pronta.b, c = ctx(), de = +seg + (c.outputLatency || c.baseLatency || 0); pronta = { n: '', b: null }; nome = n;
			if (de < b.duration) comeca(n, b, false, 0, de, 0.15);
			return true;
		},
		// em que segundo a trilha da abertura está sendo ouvida (-1 = não está tocando)
		posicao: function () { return atual && atual.de !== undefined && C.state === 'running' ? C.currentTime - atual.em + atual.de - (C.outputLatency || C.baseLatency || 0) : -1; },
		calar: function (t) { nome = ''; if (atual) { solta(atual, +t || 0.5); atual = null; } },
		// baixa com calma as próximas músicas, para tocarem sem internet depois
		guardar: function (lista) { String(lista).split(',').forEach(function (n) { if (n && fila.indexOf(n) < 0) fila.push(n); }); setTimeout(proxima, 4000); },
		estado: function () { return { nome: nome, vol: vol, tocando: !!atual, contexto: C ? C.state : '' }; }
	};
})();
