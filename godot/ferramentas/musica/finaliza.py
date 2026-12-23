#!/usr/bin/env python3
"""Acabamento das músicas: aproxima o timbre de uma curva de referência (para soar
bem também no alto-falante do celular), acerta o volume e grava em OGG (apps) e
M4A (navegador, com meio segundo antes e depois do laço, para a emenda ser exata).
Uso: python3 finaliza.py WAVS SAIDA_OGG SAIDA_M4A [faixa...]"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
from scipy.io import wavfile
import orquestra as o
from orquestra import SR
W, OG, M4 = sys.argv[1:4]; nomes = sys.argv[4:]
FAIXAS = [(40, 120), (120, 300), (300, 800), (800, 2000), (2000, 5000), (5000, 12000)]
ALVO = np.array([1.0, -1.0, -4.2, -13.4, -27.0, -43.0])   # 23/12: era [0, -2.5, -5.5, -11, -20.5, -33]; menos agudo, mais fundo
CENTRO = [75, 190, 490, 1265, 3160, 7700]
os.makedirs(OG, exist_ok=True); os.makedirs(M4, exist_ok=True)


def bandas(x):
    f, _, s = signal.spectrogram(x.mean(axis=1), SR, nperseg=8192, noverlap=4096); p = s.mean(axis=1)
    b = np.array([10 * np.log10(p[(f >= a) & (f < c)].mean() + 1e-14) for a, c in FAIXAS]); return b


for n in nomes:
    _, x = wavfile.read(f'{W}/{n}.wav'); x = x.astype(np.float64) / 32768; laco = o.P.get(n, {'loop': False}).get('loop') is not False      # 'abertura' vem do abertura.py: não repete
    L = len(x); y = np.concatenate([x, x]) if laco else x
    b0 = bandas(x)
    for _ in range(3):
        b = bandas(y[-L:] if laco else y); dif = ALVO - (b - b[1:4].mean()) + (ALVO[1:4].mean()) * 0 ; dif = (ALVO - ALVO[1:4].mean()) - (b - b[1:4].mean())
        dif = np.clip(dif * 0.6, -4.0, 4.0)
        ss = [o.prateleira(105, dif[0], alta=False)] + [o.pico(CENTRO[i], dif[i], 0.9) for i in (1, 2, 3, 4)] + [o.prateleira(6500, dif[5])]
        y = o.filtra(y, *ss)
    alvo = o.ALVO.get(n, -18.0)
    for _ in range(2): y = o.limitador(y * 10 ** ((alvo - o.lufs(y)) / 20), 0.87)
    y = y[-L:] if laco else y
    b1 = bandas(y); t = f'{OG}/_{n}.wav'
    wavfile.write(t, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', t, '-c:a', 'libvorbis', '-q:a', '3', f'{OG}/{n}.ogg'], check=True)
    if laco:
        h = SR // 2; z = np.concatenate([y[-h:], y, y[:h]]); wavfile.write(t, SR, (np.clip(z, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', t, '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', f'{M4}/{n}.m4a'], check=True); os.remove(t)
    json.dump({'laco': laco, 'dur': L / SR}, open(f'{M4}/{n}.json', 'w'))
    print('%-14s %5.1fs %5.1f LUFS pico %.2f  %s -> %s  ogg %d KB m4a %d KB' % (n, L / SR, o.lufs(y), np.abs(y).max(), np.round(b0 - b0[1:4].mean()).astype(int), np.round(b1 - b1[1:4].mean()).astype(int), os.path.getsize(f'{OG}/{n}.ogg') // 1024, os.path.getsize(f'{M4}/{n}.m4a') // 1024), flush=True)
