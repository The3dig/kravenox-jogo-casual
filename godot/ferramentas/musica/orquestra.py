#!/usr/bin/env python3
"""Regrava as trilhas do Kravenox com instrumentos de orquestra de verdade.

23/12/2026: versão sombria (o Rone pediu "ar mais sombrio pras músicas"). A harmonia
muda em sombrio.py; aqui a orquestra desce: clarineta grave, fagote, violoncelos, coro
baixo, trombones, sino de igreja distante, um zumbido que nunca para, gemidos de metal
e vento. Saem celesta, caixinha de música, flauta e sinos agudos.

Lê as mesmas partituras do RPG (kravenox-jogar/tools/musica/tracks.js, exportadas
por exporta.js para partituras.json): acordes, melodias e ritmos são os mesmos,
composição original do projeto. Aqui cada camada vira uma seção de orquestra,
tocada pelo FluidSynth com o banco MuseScore General (licença MIT, partes CC0),
e a mixagem (sala de concerto, guitarras com amplificador, compressor) é feita
em Python. Cada faixa toca duas vezes a partitura: a segunda com mais instrumentos.

Uso: python3 orquestra.py SAIDA [faixa faixa ...]
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
import mido
from scipy import signal
from scipy.io import wavfile

AQUI = os.path.dirname(os.path.abspath(__file__))
SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/MuseScore_General_Full.sf2")
SR = 44100
import sombrio
P = {k: sombrio.escurece(k, v) for k, v in json.load(open(os.path.join(AQUI, "partituras.json"))).items()}
DESCE = sombrio.DESCE
NOTA = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
QUAL = {'': [0, 4, 7], 'm': [0, 3, 7], 'dim': [0, 3, 6], 'sus': [0, 5, 7], '7': [0, 4, 7, 10], 'm7': [0, 3, 7, 10], '5': [0, 7]}
rng = np.random.default_rng(7)


def midi(n):
    m = re.match(r'^([A-G][#b]?)(-?\d)$', n)
    return 12 * (int(m[2]) + 1) + NOTA[m[1]]


def acorde(s):
    m = re.match(r'^([A-G][#b]?)(m7|m|dim|sus|7|5)?$', s)
    return NOTA[m[1]], QUAL[m[2] or '']


def melodia(txt):
    r = []
    for t in re.split(r'[\s|]+', txt.strip()):
        if t:
            n, l = t.split(':')
            r.append((n, float(l)))
    return r


# ------------------------------------------------------------ vozes
def conduz(acordes, faixas):
    """Distribui cada acorde pelas vozes com o menor movimento possível."""
    ant, saida = None, []
    for s in acordes:
        r, q = acorde(s)
        pcs = [(r + i) % 12 for i in q]
        ops = [[n for n in range(a, b + 1) if n % 12 in pcs] for a, b in faixas]
        melhor, custo = None, 1e9
        def busca(i, cur):
            nonlocal melhor, custo
            if i == len(ops):
                c = 0.0
                usados = {n % 12 for n in cur}
                c += 6 * (len(set(pcs[:3])) - len(usados & set(pcs[:3])))
                if len(pcs) > 1:
                    c += 2.5 * max(0, sum(1 for n in cur if n % 12 == pcs[1]) - 1)
                for a, b in zip(cur, cur[1:]):
                    if b - a > 12: c += 0.6 * (b - a - 12)
                    if b - a < 3: c += 3
                if ant: c += sum(abs(x - y) for x, y in zip(cur, ant))
                else: c += sum(abs(x - (a + b) / 2) for x, (a, b) in zip(cur, faixas)) * 0.5
                if c < custo: melhor, custo = list(cur), c
                return
            for n in ops[i]:
                if cur and n <= cur[-1]: continue
                if ant and abs(n - ant[i]) > 7: continue
                busca(i + 1, cur + [n])
        busca(0, [])
        if melhor is None:
            ant0, ant = ant, None
            busca(0, [])
            ant = ant0
        ant = melhor
        saida.append(melhor)
    return saida


# ------------------------------------------------------------ seção = várias vozes num mesmo MIDI
class Secao:
    def __init__(s, nome, alvo, envio=0.35, pan=0.0, hp=0, lp=0, amp=None, sala='hall'):
        s.nome, s.alvo, s.envio, s.pan, s.hp, s.lp, s.amp, s.sala = nome, alvo, envio, pan, hp, lp, amp, sala
        s.desce = DESCE if nome != 'x' else 0     # 'x' = efeitos sonoros, que já vêm na altura certa
        s.vozes = {}     # (banco, prog, pan, vol) -> eventos
        s.extra = None   # áudio pronto (vento etc.)

    def nota(s, inst, t, d, n, v=90, pan=64, vol=100, exp=None):
        if inst[0] != 128 and inst[1] not in (116, 117, 119):
            n = n + s.desce
            while n < 28: n += 12
        s.vozes.setdefault((inst, pan, vol), []).append((t, d, int(n), int(np.clip(v, 1, 127)), exp))


def render(sec, bpm, total_s):
    vozes = sec.vozes
    if not vozes:
        return np.zeros((int(total_s * SR), 2), np.float32)
    mf = mido.MidiFile(ticks_per_beat=960)
    tr0 = mido.MidiTrack(); mf.tracks.append(tr0)
    tr0.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))
    canais = [c for c in range(16) if c != 9]
    spb = 60 / bpm
    for i, ((inst, pan, vol), evs) in enumerate(vozes.items()):
        banco, prog = inst
        bateria = banco == 128
        ch = 9 if bateria and not any(getattr(m, 'channel', -1) == 9 for t in mf.tracks for m in t) else canais[i % 15]
        tr = mido.MidiTrack(); mf.tracks.append(tr)
        msgs = []
        msgs.append((0, 0, mido.Message('control_change', channel=ch, control=0, value=0 if ch == 9 else min(127, banco))))
        msgs.append((0, 1, mido.Message('program_change', channel=ch, program=prog)))
        msgs.append((0, 2, mido.Message('control_change', channel=ch, control=7, value=vol)))
        msgs.append((0, 2, mido.Message('control_change', channel=ch, control=10, value=pan)))
        msgs.append((0, 2, mido.Message('control_change', channel=ch, control=91, value=0)))
        msgs.append((0, 2, mido.Message('control_change', channel=ch, control=93, value=0)))
        for (t, d, n, v, exp) in evs:
            j = rng.normal(0, 0.006 if not bateria else 0.0035) / spb
            t0 = max(0.0, t + j)
            a = int(t0 * 960); b = int(max(t0 + 0.05, t0 + d) * 960)
            msgs.append((a, 5, mido.Message('note_on', channel=ch, note=max(0, min(127, n)), velocity=int(np.clip(v + rng.normal(0, 4), 1, 127)))))
            msgs.append((b, 4, mido.Message('note_off', channel=ch, note=max(0, min(127, n)), velocity=0)))
            if exp:
                # onda de volume da nota (respiração do arco/sopro)
                K = max(3, int(d * spb * 12))
                for k in range(K + 1):
                    f = k / K
                    x0, x1, x2 = exp
                    val = x0 + (x1 - x0) * np.sin(min(1, f * 2) * np.pi / 2) if f < 0.5 else x1 + (x2 - x1) * (f - 0.5) * 2
                    msgs.append((int((t0 + d * f) * 960), 3, mido.Message('control_change', channel=ch, control=11, value=int(np.clip(val, 1, 127)))))
        msgs.sort(key=lambda m: (m[0], m[1]))
        cur = 0
        for tk, _, m in msgs:
            m = m.copy(time=tk - cur); cur = tk
            tr.append(m)
    with tempfile.TemporaryDirectory() as td:
        mp, wp = td + '/a.mid', td + '/a.wav'
        mf.save(mp)
        subprocess.run(['fluidsynth', '-ni', '-q', '-r', str(SR), '-g', '0.5', '-R', '0', '-C', '0', '-O', 's24', '-o', 'synth.polyphony=512',
                        '-o', 'synth.dynamic-sample-loading=1', '-F', wp, SF2, mp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wp, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], check=True, stdout=subprocess.PIPE).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(total_s * SR)
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


# ------------------------------------------------------------ efeitos de estúdio
def sos(tipo, f, o=2):
    return signal.butter(o, f, tipo, fs=SR, output='sos')


def pico(f, ganho, q=1.0):
    A = 10 ** (ganho / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return np.concatenate([b / a[0], a / a[0]])[None, :]


def prateleira(f, ganho, alta=True):
    A = 10 ** (ganho / 40); w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt(2); s = 1 if alta else -1
    b = np.array([A * ((A + 1) + s * (A - 1) * c + 2 * np.sqrt(A) * al), -2 * s * A * ((A - 1) + s * (A + 1) * c), A * ((A + 1) + s * (A - 1) * c - 2 * np.sqrt(A) * al)])
    a = np.array([(A + 1) - s * (A - 1) * c + 2 * np.sqrt(A) * al, 2 * s * ((A - 1) - s * (A + 1) * c), (A + 1) - s * (A - 1) * c - 2 * np.sqrt(A) * al])
    return np.concatenate([b / a[0], a / a[0]])[None, :]


def filtra(x, *ss):
    for s in ss: x = signal.sosfilt(s, x, axis=0)
    return x


def amplificador(x, ganho=30.0, mudo=False):
    """Guitarra limpa -> amplificador de metal: aperta o grave, satura e passa pela caixa."""
    m = x.mean(axis=1)
    m = signal.sosfilt(sos('highpass', 130), m); m = signal.sosfilt(pico(850, 7, 0.7), m)
    m = m / (np.sqrt(np.mean(m[np.abs(m) > 1e-4] ** 2)) + 1e-9) * 0.12 if np.any(np.abs(m) > 1e-4) else m
    u = signal.resample_poly(m, 4, 1)
    u = np.tanh(u * ganho + 0.15) - np.tanh(0.15)
    u = np.tanh(u * 1.6)
    y = signal.resample_poly(u, 1, 4)[:len(m)]
    y = signal.sosfilt(sos('highpass', 85), y); y = signal.sosfilt(pico(420, -5, 1.0), y); y = signal.sosfilt(pico(2700, 5, 1.1), y)
    y = signal.sosfilt(sos('lowpass', 5200, 4), y); y = signal.sosfilt(pico(120, 3, 1.0), y)
    # porta de ruído: some quando a guitarra para
    env = signal.sosfiltfilt(sos('lowpass', 25, 1), np.abs(m))
    y *= np.clip(env / (np.max(env) * 0.03 + 1e-9), 0, 1)
    return np.stack([y, y], 1).astype(np.float32)


def sala(seg, brilho=1.0, semente=1, pre=0.022):
    """Resposta de sala de concerto: reflexões e cauda que perde o agudo primeiro."""
    r = np.random.default_rng(semente); n = int(SR * seg * 1.25); t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for lo, hi, rt, g in [(60, 250, seg * 1.05, 0.9), (250, 1200, seg, 1.0), (1200, 4000, seg * 0.72 * brilho, 0.85), (4000, 12000, seg * 0.4 * brilho, 0.5)]:
        nz = r.standard_normal((n, 2)); nz = signal.sosfilt(signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), nz, axis=0)
        nz /= np.sqrt(np.mean(nz ** 2)); ir += nz * (g * np.exp(-6.9 * t / rt))[:, None]
    ir *= np.clip(t / 0.03, 0, 1)[:, None]
    for k in range(14):
        d = int(SR * r.uniform(0.008, 0.075)); ir[d, k % 2] += r.uniform(3, 8) * (1 - d / (SR * 0.09))
    ir = np.pad(ir, ((int(pre * SR), 0), (0, 0)))
    return (ir / np.sqrt(np.sum(ir ** 2, axis=0))).astype(np.float32)


def convolui(x, ir):
    return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def nivel(x):
    """Volume médio só de quando a seção está tocando (dB)."""
    m = filtra(x, sos('highpass', 90), prateleira(2000, 3)).mean(axis=1)
    b = SR // 5; k = len(m) // b
    p = np.mean(m[:k * b].reshape(k, b) ** 2, axis=1); p = p[p > max(1e-9, p.max() * 0.02)]
    return 10 * np.log10(np.mean(p) + 1e-12) if len(p) else -120


def panorama(x, p):
    if p == 0: return x
    a = (p + 1) * np.pi / 4
    m = x.mean(axis=1)
    return 0.75 * np.stack([m * np.cos(a), m * np.sin(a)], 1) * np.sqrt(2) + 0.25 * x


def compressor(x, lim=-18, razao=2.0, atq=0.02, rel=0.25):
    m = np.max(np.abs(x), axis=1); H = 64; k = len(m) // H
    e = m[:k * H].reshape(k, H).max(axis=1); g = np.zeros(k); cur = 0.0
    ka, kr = np.exp(-H / SR / atq), np.exp(-H / SR / rel)
    for i in range(k):
        alvo = max(0.0, 20 * np.log10(e[i] + 1e-9) - lim) * (1 - 1 / razao)
        cur = alvo + (cur - alvo) * (ka if alvo > cur else kr); g[i] = cur
    ga = np.interp(np.arange(len(m)), np.arange(k) * H, g)
    return x * (10 ** (-ga / 20))[:, None]


def limitador(x, teto=0.89, vista=0.004, rel=0.12):
    n = int(vista * SR); p = np.max(np.abs(x), axis=1); g = np.minimum(1, teto / np.maximum(p, 1e-9))
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(g, 2 * n + 1); k = np.exp(-1 / SR / rel); y = np.empty_like(g); c = 1.0
    H = 16; gs = g[:len(g) // H * H].reshape(-1, H).min(axis=1); kk = k ** H; ys = np.empty_like(gs)
    for i, v in enumerate(gs):
        c = v if v < c else v + (c - v) * kk; ys[i] = c
    y = np.interp(np.arange(len(g)), np.arange(len(ys)) * H + H / 2, ys); y = np.minimum(uniform_filter1d(y, n), g)
    return x * y[:, None]


# ------------------------------------------------------------ instrumentos (banco, programa)
VLN, VLNF, VLNT, VLNP = (20, 49), (20, 48), (20, 44), (20, 45)
VL2, VL2F, VL2T = (25, 49), (25, 48), (25, 44)
VLA, VLAF, VLAT, VLAP = (30, 49), (30, 48), (30, 44), (30, 45)
CEL, CELF, CELT, CELP = (40, 49), (40, 48), (40, 44), (40, 45)
BXO, BXOF, BXOT, BXOP = (50, 49), (50, 48), (50, 44), (50, 45)
TROMPA, TROMBONE, TUBA, TROMPETE, METAIS = (0, 60), (0, 57), (0, 58), (0, 56), (0, 61)
FLAUTA, OBOE, CLARINETE, FAGOTE, CORNE = (0, 73), (0, 68), (0, 71), (0, 70), (0, 69)
HARPA, PIANO, CELESTA, CAIXINHA, SINO, SINO_IGREJA = (0, 46), (8, 0), (0, 8), (0, 10), (0, 14), (8, 14)
ORGAO, ORGAO2, CORO_A, CORO_O, QUENTE, HALO, VARRE = (0, 19), (8, 19), (0, 52), (0, 53), (0, 89), (0, 94), (0, 95)
TIMPANO, TAIKO, BUMBO_ORQ, PRATO_REV, TOM = (0, 47), (0, 116), (8, 116), (0, 119), (0, 117)
GUIT, GUIT_MUDA, BAIXO, SOLO = (0, 27), (0, 28), (0, 34), (0, 27)
KIT, KIT_ORQ, CAIXA_MARCHA = (128, 16), (128, 48), (128, 56)
CELLO_SOLO, VIOLINO_SOLO = (0, 42), (8, 40)

# volume de cada seção na mistura (dB médio): [faixas calmas, faixas pesadas]
MESA = {'cordas': (-21.5, -23.5), 'ostinato': (-26, -23), 'coro': (-22, -22.5), 'orgao': (-24.5, -24.5), 'pads': (-27, -29), 'drone': (-24.5, -26),
        'arpejo': (-27.5, -27), 'baixo': (-23.5, -20.5), 'guitE': (-30, -21.5), 'guitD': (-30, -21.5), 'metais': (-22, -21), 'melodia': (-19.5, -19), 'dobra': (-23.5, -22),
        'contra': (-25, -26), 'altos': (-31, -30), 'bateria': (-24, -18), 'tambores': (-22.5, -20.5), 'timpano': (-23, -23), 'sinos': (-28, -28), 'coracao': (-23, -23), 'vento': (-34, -34), 'pratos': (-34, -31),
        'zumbido': (-27.5, -30), 'gemido': (-33, -35)}
GRAVE = {}      # quanto cada melodia desce, em oitavas inteiras, para ficar na voz de um homem


def desce_melodia(l, alvo=60.5):
    ns = [(midi(a), float(b)) for a, b in (t.split(':') for t in re.split(r'[\s|]+', l['notes'].strip()) if t) if a != 'r']
    med = sum(a * b for a, b in ns) / sum(b for _, b in ns) + l.get('shift', 0); return l.get('shift', 0) + 12 * int(round((alvo - med) / 12))


def monta(nome, tr):
    bb, bpm, ac = tr.get('beats', 4), tr['bpm'], tr['chords']
    nb, spb = len(ac), 60 / bpm
    Lb = nb * bb
    laco = tr.get('loop') is not False
    metal = any(l['type'] == 'chug' for l in tr['layers'])
    voltas = 1 if (not laco or nb >= 32) else 2
    S = {}

    def sec(n, **k):
        if n not in S:
            S[n] = Secao(n, MESA[n][1 if metal else 0], **k)
        return S[n]

    fundos = [acorde(s) for s in ac]
    satb = conduz(ac, [(43, 55), (50, 62), (55, 67), (60, 74)])
    coro4 = conduz(ac, [(43, 55), (50, 61), (55, 66), (59, 71)])
    trompas3 = conduz(ac, [(45, 56), (50, 61), (54, 66)])

    def trechos(a, b):
        """Compassos vizinhos com o mesmo acorde viram uma nota só (até 2 compassos)."""
        i = a
        while i < b:
            n = 1
            while i + n < b and ac[i + n] == ac[i] and n < 2: n += 1
            yield i, n
            i += n

    def raiz(i, oit):
        return 12 * (oit + 1) + fundos[i][0]

    fa = 0.45 if metal else 0.0      # nas pesadas as cordas entram mais rápido
    for v in range(voltas):
        o = v * Lb
        for l in tr['layers']:
            de, ate = l.get('from', 0), l.get('to', nb)
            t, inst = l['type'], l.get('inst')
            if t == 'pad' and inst == 'strings':
                s = sec('cordas', envio=0.42, hp=40)
                trem = metal and bpm >= 140
                tim = [CELT, VLAT, VL2T, VLNT] if trem else [CEL, VLA, VL2, VLN]
                for i, n in trechos(de, ate):
                    d = n * bb
                    ex = (66, 104, 78) if not trem else (70, 112, 92)
                    for k, (ins, pn) in enumerate(zip(tim, [88, 76, 46, 34])):
                        s.nota(ins, o + i * bb - 0.06 / spb * (0 if trem else 1), d * 1.02, satb[i][k], 78 if v == 0 else 90, pn, 100, ex)
                    s.nota(BXO, o + i * bb, d * 1.0, raiz(i, 2) if fundos[i][0] < 5 else raiz(i, 1), 80, 92, 92, ex)
                    if v == 1 and not trem: s.nota(VLAT, o + i * bb, d, satb[i][2], 58, 50, 84, (30, 92, 36)); s.nota(CELT, o + i * bb, d, satb[i][1], 54, 82, 84, (30, 88, 36))
            elif t == 'pad' and inst == 'choir':
                s = sec('coro', envio=0.6, hp=120)
                ins = CORO_O
                for i, n in trechos(de, ate):
                    for k, pn in enumerate([84, 70, 54, 40]):
                        s.nota(ins, o + i * bb - 0.05 / spb, n * bb * 1.0, coro4[i][k], 88 if v == 0 else 98, pn, 100, (70, 112, 80))
                        if v == 1 and k < 3: s.nota(CORO_A, o + i * bb, n * bb * 1.0, coro4[i][k], 70, 128 - pn, 84, (54, 100, 60))
            elif t == 'pad' and inst == 'organ':
                s = sec('orgao', envio=0.6, hp=45)
                for i, n in trechos(de, ate):
                    for k in range(3): s.nota(ORGAO, o + i * bb, n * bb * 0.99, coro4[i][k + 1], 78, 64, 92)
                    s.nota(ORGAO2, o + i * bb, n * bb * 0.99, raiz(i, 2), 80, 64, 100)
            elif t == 'pad' and inst in ('pad', 'drone'):
                s = sec('pads' if inst == 'pad' else 'drone', envio=0.4, hp=35)
                for i, n in trechos(de, ate):
                    if inst == 'pad':
                        for k in (0, 1, 2): s.nota(QUENTE, o + i * bb, n * bb * 1.05, satb[i][k], 80, 50 + 14 * k, 100, (70, 108, 80))
                        if v == 1: sec('coro', envio=0.6, hp=110).nota(CORO_O, o + i * bb, n * bb, coro4[i][1], 66, 64, 84, (44, 96, 50))
                        # cordas em surdina por baixo do sintetizador: dá corpo de orquestra
                        c = sec('cordas', envio=0.5, hp=40)
                        for k, (ins, pn) in enumerate(zip([CEL, VLA, VL2], [88, 72, 46])): c.nota(ins, o + i * bb, n * bb * 1.02, satb[i][k], 62 if v == 0 else 76, pn, 90, (50, 98, 60))
                    else:
                        s.nota(BXOT, o + i * bb, n * bb * 1.02, raiz(i, 2) if fundos[i][0] < 5 else raiz(i, 1), 76, 80, 100, (64, 108, 74))
                        s.nota(VARRE, o + i * bb, n * bb * 1.02, raiz(i, 2), 62, 50, 70, (50, 96, 60))
            elif t == 'pad' and inst == 'horn':
                s = sec('metais', envio=0.5, hp=70)
                for i, n in trechos(de, ate):
                    for k, pn in enumerate([74, 60, 52]): s.nota(TROMPA, o + i * bb, n * bb * 0.98, trompas3[i][k], 78, pn, 100, (60, 104, 70))
            elif t == 'arp':
                s = sec('arpejo', envio=0.45, hp=70)
                div = l.get('div', 2); passo = 1 / div; pat = l.get('pat') or [0, 1, 2, 1]
                n = int(round(bb / passo))
                for i in range(de, ate):
                    r, q = fundos[i]; base = 12 * (min(3, l.get('oct', 4)) + 1) + r
                    for k in range(n):
                        p = pat[k % len(pat)]
                        if p is None or p < 0: continue
                        nt = base + q[p % len(q)] + 12 * (p // len(q)); ve = (92 if k % div == 0 else 74) + (6 if v else 0)
                        tt = o + i * bb + k * passo
                        if inst == 'harp': s.nota(HARPA, tt, 2.0, nt, ve, 50, 100)
                        elif inst == 'pluck':
                            s.nota(VLAP if nt >= 60 else CELP, tt, 0.8, nt, ve + 6, 48 if nt >= 60 else 82, 100)
                            if v: s.nota(HARPA, tt, 1.5, nt, ve - 22, 58, 84)
                        elif inst == 'musicbox':
                            s.nota(PIANO, tt, 2.2, nt, ve - 26, 70, 96)
                            if v: s.nota(HARPA, tt, 1.8, nt - 12, ve - 14, 48, 96)
                        else: s.nota(PIANO, tt, 1.4, nt, ve - 16, 60, 100)
            elif t == 'bass':
                s = sec('baixo', envio=0.12 if metal else 0.3, hp=32)
                pat = l.get('pat', 'x.......'); m = len(pat); st = bb / m
                for i in range(de, ate):
                    for k, ch in enumerate(pat):
                        if ch in '.-': continue
                        tam = 1
                        while k + tam < m and pat[k + tam] == '-': tam += 1
                        nt = 12 * (l.get('oct', 2) + 1) + fundos[i][0] + (7 if ch == '5' else 12 if ch == 'o' else 0)
                        while nt < 28: nt += 12
                        d = st * tam
                        if metal:
                            s.nota(BAIXO, o + i * bb + k * st, d * 0.92, nt, 100, 64, 100)
                        elif d >= 0.95: s.nota(BXO, o + i * bb + k * st, d * 0.98, nt, 84, 84, 100, (80, 108, 80))
                        else:
                            s.nota(BXOP, o + i * bb + k * st, d, nt, 100, 84, 110)
                            s.nota(CELF, o + i * bb + k * st, d * 0.7, nt + 12, 72, 86, 78)
            elif t == 'chug':
                lado = -1 if l.get('pan', 0) < 0 else 1
                s = sec('guitE' if lado < 0 else 'guitD', envio=0.06, pan=lado * 0.82, amp=26 if not l.get('open') else 20, sala='sala')
                pat = l.get('pat', 'x.x.x.x.x.x.x.x.'); m = len(pat); st = bb / m
                for i in range(de, ate):
                    base = 12 * (l.get('oct', 2) + 1) + fundos[i][0]
                    for k, ch in enumerate(pat):
                        if ch in '.-': continue
                        tam = 1
                        while k + tam < m and pat[k + tam] == '-': tam += 1
                        mudo = ch == 'x' and not l.get('open'); d = st * tam * (0.75 if mudo else 0.97)
                        ns = [base, base + 7] + ([base + 12] if (not mudo) else [])
                        for nt in ns: s.nota(GUIT_MUDA if mudo else GUIT, o + i * bb + k * st, d, nt, 104 if k % 4 == 0 else 92, 64, 110)
                        if lado < 0:
                            # violoncelos e baixos tocam o mesmo ritmo: peso de orquestra
                            c = sec('ostinato', envio=0.25, hp=45)
                            c.nota(CELF, o + i * bb + k * st, d * 0.8, base + (12 if base < 40 else 0), 96 if k % 4 == 0 else 78, 80, 100)
            elif t == 'drums':
                for i in range(de, ate):
                    ult = (i + 1) % l.get('fillEvery', 10 ** 9) == 0
                    for k in sorted(set(l['pat']) | set(l.get('fill') or {})):
                        p = l['fill'][k] if ult and l.get('fill') and l['fill'].get(k) is not None else l['pat'].get(k)
                        if not p: continue
                        st = bb / len(p)
                        for j, ch in enumerate(p):
                            if ch == '.': continue
                            ve = {'X': 118, 'x': 94}.get(ch, 60); tt = o + i * bb + j * st
                            if k == 'b':
                                s = sec('coracao', envio=0.25, lp=160)
                                s.nota(BUMBO_ORQ, tt, 0.5, 36, 104, 64, 110); s.nota(BUMBO_ORQ, tt + 0.21 / spb, 0.5, 36, 78, 64, 110)
                            elif k == 'w':
                                sec('vento', envio=0.5).vento = getattr(sec('vento'), 'vento', []) + [(tt * spb, 1.0 if v == 0 else 1.3)]
                            elif k in 'ksho':
                                orq = not metal
                                s = sec('bateria', envio=0.35 if orq else 0.16, hp=30, sala='hall' if orq else 'sala')
                                kit = KIT_ORQ if orq else KIT
                                nt = {'k': 36, 's': 40 if metal else 38, 'h': 42, 'o': 46}[k]
                                s.nota(kit, tt, 0.4, nt, ve if k != 'h' else ve - 48, 64, 110)
                                if k == 's' and metal: s.nota(kit, tt, 0.4, 38, ve - 8, 64, 110)
                                if k == 'k' and metal and ch == 'X': sec('tambores', envio=0.35, hp=35).nota(TAIKO, tt, 1, 40, 84, 64, 100)
                            elif k == 'c':
                                sec('pratos', envio=0.45, hp=250, lp=5000).nota(KIT, tt, 3, 49, ve - 14, 50, 110)
                            else:
                                s = sec('tambores', envio=0.4, hp=35)
                                s.nota(TAIKO, tt, 1.0, 36 if k == 'T' else 45, ve, 56 if k == 'T' else 74, 110)
                                s.nota(BUMBO_ORQ, tt, 1.0, 36, ve - 24, 64, 90)
            elif t == 'timp':
                s = sec('timpano', envio=0.4, hp=40)
                for i in range(de, ate, l.get('every', 1)):
                    nt = 12 * (l.get('oct', 2) + 1) + fundos[i][0]
                    while nt < 38: nt += 12
                    s.nota(TIMPANO, o + i * bb, 2, nt, 104, 70, 110)
                    if v == 1 and (i + l.get('every', 1)) % 8 == 0:
                        for q in range(8): s.nota(TIMPANO, o + (i + l.get('every', 1)) * bb - 2 + q / 4, 0.3, nt, 46 + 8 * q, 70, 110)
            elif t == 'melody':
                mel, tt, fim, j = melodia(l['notes']), de * bb, ate * bb, 0
                muda = desce_melodia(l, 64 if metal or inst in ('lead', 'choir') else 61.5 if inst == 'horn' else 60)
                gate = l.get('gate', 0.96)
                while tt < fim - 1e-6:
                    n, d = mel[j % len(mel)]
                    if n != 'r':
                        nt = midi(n) + muda; dd = min(d, fim - tt) * gate; ve = 100 if v == 0 else 108
                        ex = (84, 118, 88) if dd >= 1.5 else (104, 116, 100)
                        notas = [nt] + ([nt + l['harm']] if l.get('harm') else [])
                        T = o + tt
                        for q, nx in enumerate(notas):
                            m, w = sec('melodia', envio=0.46, hp=60), sec('dobra', envio=0.5, hp=60)
                            if inst == 'horn':
                                m.nota(TROMPA, T, dd, nx, ve, 58, 110, ex)
                                w.nota(CEL, T - 0.03, dd * 1.04, nx, 92, 78, 100, ex)
                                if v == 1: w.nota(TROMBONE, T, dd, nx, 88, 74, 92, ex); w.nota(FAGOTE, T, dd, nx - 12 if nx > 58 else nx, 78, 90, 84, ex)
                            elif inst == 'flute':
                                m.nota(CLARINETE, T, dd * 1.02, nx, ve, 58, 110, ex)
                                w.nota(FAGOTE, T, dd * 1.0, nx - 12 if nx > 57 else nx, 70, 76, 86, ex)
                                if v == 1: w.nota(CELLO_SOLO, T - 0.05, dd * 1.04, nx, 90, 42, 100, ex)
                            elif inst == 'strings':
                                m.nota(VLA if dd * spb > 0.5 else VLAF, T - 0.04, dd * 1.05, nx, ve, 46, 110, ex)
                                w.nota(CEL, T - 0.04, dd * 1.05, nx, 94, 80, 100, ex)
                                if v == 1: w.nota(TROMPA, T, dd, nx, 82, 60, 90, ex); w.nota(BXO, T - 0.04, dd, nx - 12, 80, 88, 84, ex)
                            elif inst == 'piano':
                                m.nota(PIANO, T, dd * 1.9, nx, ve - 16, 62, 112); m.nota(PIANO, T, dd * 1.9, nx - 12, ve - 34, 70, 100)
                                if v == 1: w.nota(CELLO_SOLO, T, dd, nx, 82, 76, 100, (56, 104, 66))
                            elif inst == 'choir':
                                m.nota(CORO_O, T - 0.05, dd * 1.03, nx, ve, 60, 110, ex)
                                w.nota(VLA if nx >= 60 else CEL, T - 0.05, dd * 1.03, nx, 84, 44, 90, ex)
                            else:   # solo das batalhas: violas e violoncelos, trompas e a guitarra grave
                                rapido = dd * spb < 0.4
                                m.nota(VLAF if rapido else VLA, T - (0 if rapido else 0.04), dd, nx, 114, 44, 112, ex)
                                m.nota(CELF if rapido else CEL, T - (0 if rapido else 0.04), dd, nx, 108, 84, 104, ex)
                                w.nota(TROMPA, T, dd, nx, 104, 58, 96, ex)
                                g = S.setdefault('soloG', Secao('soloG', MESA['melodia'][1] - 3.5, envio=0.3, amp=18, pan=0.12)); g.nota(SOLO, T, dd, nx, 108, 64, 112)
                                if v == 1 or not laco or nb >= 32: w.nota(TROMBONE, T, dd, nx, 100, 72, 96, ex); sec('altos', envio=0.5, hp=200).nota(VL2F if rapido else VL2, T, dd, nx + 12, 82, 40, 90, ex)
                    tt += d; j += 1
                    if not l.get('repeat') and j >= len(mel): break
            elif t == 'hits':
                for h in l['list']:
                    b, bt, oq, ns = h[0], h[1], h[2], h[3] if len(h) > 3 else None
                    ve = int(100 * min(1.2, h[4] if len(h) > 4 and h[4] else 1)); T = o + b * bb + bt
                    if oq == 'bell':
                        for n in ns:
                            nt = midi(n)
                            while nt > 55: nt -= 12
                            sec('sinos', envio=0.9, hp=90, lp=1500).nota(SINO_IGREJA, T, 6, nt, ve - 16, 70, 100)
                    elif oq == 'guitar':
                        for lado in ('guitE', 'guitD'):
                            for n in ns: sec(lado, envio=0.12, pan=-0.82 if lado == 'guitE' else 0.82, amp=22, sala='sala').nota(GUIT, T, l.get('dur', 2) / spb, midi(n), 108, 64, 110)
                        for n in ns: sec('metais', envio=0.5, hp=70).nota(TROMBONE, T, l.get('dur', 2) / spb, midi(n) + 12, 100, 70, 100, (110, 116, 70))
                    elif oq in ('c',): sec('pratos', envio=0.35, hp=300).nota(KIT, T, 4, 49, ve, 50, 110)
                    elif oq in ('k', 'T'): sec('tambores', envio=0.4, hp=35).nota(TAIKO, T, 2, 36, ve, 64, 110)
                    elif oq == 'piano':
                        for n in ns: sec('melodia', envio=0.4).nota(PIANO, T, 3, midi(n), 90, 62, 110)
                    else:
                        for n in ns: sec('dobra', envio=0.5).nota(CORO_A, T, l.get('dur', 2) / spb, midi(n), 90, 64, 100)
    extras(nome, tr, S, sec, voltas, Lb, bb, nb, ac, fundos, satb, trompas3, metal, spb, raiz)
    if laco:
        dur = voltas * Lb * spb; semente = sum(ord(c) for c in nome); ton = 24 + fundos[0][0] + DESCE; ton += 12 if ton < 31 else 0
        sec('zumbido', envio=0.25, hp=38).pronto = lambda total: zumbido(dur, total, ton, semente)
        g = np.random.default_rng(semente); passo = (8 if not metal else 16) * bb * spb
        sec('gemido', envio=0.8, hp=110).pronto = lambda total: gemido([(max(0, (k + 1) * passo - g.uniform(4.5, 7)), 38 + (fundos[0][0] + DESCE) % 12) for k in range(int(dur / passo))], total, semente + 1)
        if not metal and 'vento' not in S:
            sec('vento', envio=0.5).vento = [(k * 11.0 + g.uniform(0, 5), g.uniform(.7, 1.2)) for k in range(int(dur / 11))]
    return S, voltas * Lb * spb, laco


def extras(nome, tr, S, sec, voltas, Lb, bb, nb, ac, fundos, satb, trompas3, metal, spb, raiz):
    """O que a partitura antiga não tinha: ostinato de cordas, metais, contracanto e viradas."""
    if not (tr.get('loop') is not False):
        return
    for v in range(voltas):
        o = v * Lb
        for i in range(nb):
            r, q = fundos[i]
            segunda = v == 1 or (voltas == 1 and i >= nb // 2)
            if metal:
                # ostinato em semicolcheias (violinos e violas), mais alto na segunda volta
                if segunda or i >= nb // 2:
                    s = sec('ostinato', envio=0.25, hp=45)
                    base = 48 + r if r < 8 else 36 + r
                    des = [0, 7, 12, 7, 12 + q[1], 12, 7, 12] if i % 2 == 0 else [0, 7, 12, 7, 12 + q[1], 12 + 7, 12 + q[1], 12]
                    div = 4 if tr['bpm'] < 135 else 2
                    for k in range(bb * div):
                        nt = base + des[k % 8]
                        s.nota(VLAF if nt >= 57 else CELF, o + i * bb + k / div, 0.8 / div, nt, 98 if k % div == 0 else 74, 44 if nt >= 57 else 80, 96)
                # metais marcam a harmonia
                s = sec('metais', envio=0.45, hp=70)
                if segunda:
                    for k, pn in enumerate([76, 60, 50]): s.nota(TROMPA, o + i * bb, bb * 0.95, trompas3[i][k], 92, pn, 100, (108, 112, 78))
                    s.nota(TROMBONE, o + i * bb, bb * 0.9, raiz(i, 2) + (12 if r < 4 else 0), 96, 76, 100, (112, 112, 76)); s.nota(TUBA, o + i * bb, bb * 0.9, raiz(i, 1) + 12, 92, 80, 90, (112, 108, 70))
                elif i % 4 == 0:
                    for k in range(3): s.nota(METAIS, o + i * bb, 0.9, trompas3[i][k], 108, 60, 100)
                if i % 8 == 0: sec('pratos', envio=0.45, hp=250, lp=5000).nota(KIT, o + i * bb, 4, 49 if i % 16 else 57, 84, 46, 110)
            else:
                # contracanto do violoncelo na segunda volta: terça do acorde, depois a nota mais perto do próximo
                if v == 1 and nome not in ('primeiroMundo', 'entre'):
                    s = sec('contra', envio=0.45, hp=60)
                    a = satb[i][1] - (12 if satb[i][1] > 60 else 0); prox = satb[(i + 1) % nb][1] - (12 if satb[(i + 1) % nb][1] > 60 else 0)
                    tons = [n for n in range(43, 65) if (n - r) % 12 in q]
                    b = min(tons, key=lambda n: abs(n - (a + prox) / 2) + (3 if n == a else 0))
                    s.nota(CELLO_SOLO, o + i * bb, bb / 2 * 1.02, a, 84, 82, 104, (70, 108, 84)); s.nota(CELLO_SOLO, o + i * bb + bb / 2, bb / 2 * 1.02, b, 80, 82, 104, (84, 104, 70))
        # respiração no fim de cada 8 compassos: prato que cresce
        for i in range(7, nb, 8):
            if voltas == 2 or metal:
                sec('pratos', envio=0.5, hp=200, lp=3200).nota(PRATO_REV, o + (i + 1) * bb - 1.35 / spb, 1.35 / spb, 60, 84 if metal else 66, 64, 100)


ALVO = {'abertura': -14.5, 'batalha': -14.5, 'chefe': -14.0, 'reiVazio': -15.0, 'guerraMundos': -15.0, 'espinhos': -16.5, 'guerra': -16.5, 'reino': -15.5, 'valdora': -16.0, 'vitoria': -13.5, 'gameover': -16.0, 'fortaleza': -17.0}


def zumbido(dur, total, tonica, seed):
    """pedal grave que nunca para: dentes de serra desafinados num filtro que respira. Todas as
    frequências fecham um número inteiro de voltas no laço, então a emenda não aparece"""
    r = np.random.default_rng(seed); L = int(round(dur * SR)); t = np.arange(L) / SR; T = L / SR; q = lambda f: max(1, round(f * T)) / T
    f0 = 440 * 2 ** ((tonica - 69) / 12); x = np.zeros((L, 2)); lfo = lambda n, fase: 0.5 + 0.5 * np.sin(2 * np.pi * q(n) * t + fase)
    for k in range(1, 26):          # soma de harmônicos, cada um com um passeio próprio de volume
        f = f0 * k
        if f > 1500: break
        for c in (0, 1):
            corte = 260 + 420 * lfo(1 / 17, 1.3 * c) * lfo(1 / 41, 0.7); g = 1 / k * 1 / np.sqrt(1 + (f / corte) ** 4)
            x[:, c] += g * (0.55 + 0.45 * lfo(1 / r.uniform(7, 19), r.uniform(0, 6.28))) * (np.sin(2 * np.pi * q(f) * t + r.uniform(0, 6.28)) + 0.7 * np.sin(2 * np.pi * q(f * (1.004 + .001 * c)) * t + r.uniform(0, 6.28)))
    return np.pad(x, ((0, max(0, int(total * SR) - L)), (0, 0)))[:int(total * SR)].astype(np.float32)


def gemido(eventos, total, seed):
    """metal velho cedendo, ao longe: parciais tortos que incham, escorregam e somem"""
    r = np.random.default_rng(seed); n = int(total * SR); x = np.zeros((n, 2), np.float32)
    for t0, tom in eventos:
        d = r.uniform(3.8, 5.6); m = int(d * SR); t = np.arange(m) / SR; e = np.sin(np.linspace(0, np.pi, m)) ** 2 * np.exp(-np.linspace(0, 1.2, m)); y = np.zeros((m, 2))
        for p in r.uniform(1.0, 7.5, 9):
            f = 440 * 2 ** ((tom - 69) / 12) * p * 2 ** (-r.uniform(.02, .12) * t / d); s = np.sin(2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6.28)) * (1 + .5 * np.sin(2 * np.pi * r.uniform(3, 9) * t)); a = r.uniform(.2, .8)
            y += np.stack([s * a, s * (1 - a)], 1) / p ** .7
        a = int(t0 * SR); k = min(m, n - a)
        if k > 0: x[a:a + k] += (y * e[:, None])[:k].astype(np.float32)
    return filtra(x, sos('lowpass', 1300)).astype(np.float32)


def vento(sec, total_s):
    n = int(total_s * SR); x = np.zeros((n, 2), np.float32)
    for t0, g in getattr(sec, 'vento', []):
        d = 5.0; m = int(d * SR); a = int(t0 * SR); m = min(m, n - a)
        if m <= 0: continue
        r = rng.standard_normal((int(d * SR), 2)); f = rng.uniform(260, 620)
        r = signal.sosfilt(signal.butter(2, [f * 0.6, f * 1.7], 'bandpass', fs=SR, output='sos'), r, axis=0)
        e = np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
        x[a:a + m] += (r * e[:, None])[:m].astype(np.float32) * g
    return x


MED = {}


def mixa(nome):
    MED.clear()
    tr = P[nome]
    S, dur, laco = monta(nome, tr)
    cauda = 7.0 if laco else tr.get('tail', 4) + 1.5
    total = dur + cauda
    rev = min(4.8, (1.6 + tr.get('reverb', 3) * 0.42) * 1.12); brilho = 0.62
    hall, quarto = sala(rev, brilho, 3), sala(0.9, 1.2, 5, pre=0.008)
    n = int(total * SR); seco = np.zeros((n, 2)); ebs = {'hall': np.zeros((n, 2)), 'sala': np.zeros((n, 2))}
    info = []
    for s in S.values():
        x = s.pronto(total) if hasattr(s, 'pronto') else render(s, tr['bpm'], total) if s.nome != 'vento' else vento(s, total)
        if s.amp: x = amplificador(x, s.amp)
        if s.hp: x = filtra(x, sos('highpass', s.hp))
        if s.lp: x = filtra(x, sos('lowpass', s.lp))
        if s.nome == 'cordas': x = filtra(x, pico(300, -1.5, 0.8), prateleira(4500, -4.0))
        if s.nome == 'baixo' and s.alvo > -22: x = np.tanh(x / (np.max(np.abs(x)) + 1e-9) * 2.2)
        if s.nome == 'bateria': x = filtra(x, pico(65, 3, 1.0), pico(380, -3, 0.9), prateleira(6000, -7.0))
        if s.nome == 'melodia': x = filtra(x, pico(950, 2.0, 0.8), prateleira(4500, -3.0))
        nv = nivel(x)
        if nv < -90: continue
        g = 10 ** ((s.alvo - nv) / 20); x = x * g
        if s.nome == 'bateria': x = compressor(x, -20, 3, 0.012, 0.14) * 1.35
        x = panorama(x, s.pan); info.append('%s %.0f' % (s.nome, nv))
        seco += x; ebs[s.sala] += x * s.envio
        if os.environ.get('MEDE'): MED.setdefault('mel' if s.nome in ('melodia', 'dobra', 'soloG', 'altos') else 'fundo', np.zeros(n)); MED['mel' if s.nome in ('melodia', 'dobra', 'soloG', 'altos') else 'fundo'] += x.mean(1)
    if os.environ.get('MEDE') and 'mel' in MED:
        fb = lambda q: signal.sosfilt(signal.butter(2, [350, 2500], 'bandpass', fs=SR, output='sos'), q); a, b = fb(MED['mel']), fb(MED['fundo']); B = SR // 2; k = len(a) // B; pa = (a[:k * B].reshape(k, B) ** 2).mean(1); pb = (b[:k * B].reshape(k, B) ** 2).mean(1); tq = pa > pa.max() * .03
        print('   %s: melodia em relação ao fundo, no alto-falante: %+.1f dB (pior trecho %+.1f)' % (nome, 10 * np.log10(pa[tq].mean() / pb[tq].mean()), 10 * np.log10(np.percentile(pa[tq] / (pb[tq] + 1e-12), 15))), flush=True)
    m = seco + 0.9 * filtra(convolui(ebs['hall'], hall), sos('highpass', 150)) + 0.8 * filtra(convolui(ebs['sala'], quarto), sos('highpass', 160))
    if laco:
        L = int(round(dur * SR)); y = m[:L].copy(); r = m[L:L + int(cauda * SR)]; y[:len(r)] += r
        y = np.concatenate([y, y])
    else:
        y = m; L = len(y)
    y = filtra(y, sos('highpass', 28), pico(250, -1.0, 0.7), pico(3000, -2.0, 0.8), prateleira(6500, -5.0))
    y = compressor(y, -20 + 0, 1.8, 0.03, 0.3)
    alvo = ALVO.get(nome, -18.5)
    for _ in range(2):   # acerta o volume final com o limitador ligado
        l = lufs(y); y = limitador(y * 10 ** ((alvo - l) / 20))
    if laco: y = y[L:2 * L]
    else:
        y[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    return y.astype(np.float32), dur if laco else len(y) / SR, laco, info


def lufs(x):
    k = filtra(x, prateleira(1500, 4.0), sos('highpass', 38)); b = int(0.4 * SR); h = b // 4
    p = np.array([np.sum(np.mean(k[i:i + b] ** 2, axis=0)) for i in range(0, len(k) - b, h)]); l = -0.691 + 10 * np.log10(p + 1e-12)
    a = p[l > -70]; g = -0.691 + 10 * np.log10(a.mean()) - 10; a = p[l > max(-70, g)]
    return -0.691 + 10 * np.log10(a.mean())


def grava(nome, saida):
    y, dur, laco, info = mixa(nome)
    os.makedirs(saida, exist_ok=True); w = f'{saida}/{nome}.wav'
    wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    print('%-14s %5.1f s  %5.1f LUFS  pico %.2f  | %s' % (nome, len(y) / SR, lufs(y), np.max(np.abs(y)), ' '.join(info)), flush=True)


if __name__ == '__main__':
    for n in sys.argv[2:] or [k for k in P]:
        grava(n, sys.argv[1])
