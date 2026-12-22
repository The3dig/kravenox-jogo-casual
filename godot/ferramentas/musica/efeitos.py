#!/usr/bin/env python3
"""Efeitos sonoros do jogo: camadas de instrumentos (FluidSynth) e ruído moldado.
Uso: python3 efeitos.py SAIDA   (mono, 44,1 kHz, 16 bits)"""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile
import orquestra as o
from orquestra import SR, Secao, render, sos, filtra, sala, convolui
S = sys.argv[1]
r = np.random.default_rng(21)
n = lambda s: int(SR * s)


def toca(notas, dur):
    """notas: (instrumento, segundo, duração, nota, força)"""
    s = Secao('x', -20)
    for ins, t, d, nt, v in notas: s.nota(ins, t, d, nt, v, 64, 110)
    return render(s, 60, dur).mean(axis=1).astype(np.float64)


def norma(x, p=1.0): return x / (np.max(np.abs(x)) + 1e-9) * p
def ruido(d): return r.standard_normal(n(d))
def env(d, a, k): t = np.arange(n(d)) / SR; return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-t * k)
def passa(x, tipo, f, q=2): return signal.sosfilt(signal.butter(q, f, tipo, fs=SR, output='sos'), x)
def tom(f, d, k, a=0.002, f1=None):
    t = np.arange(n(d)) / SR; ff = np.full_like(t, f) if f1 is None else f1 + (f - f1) * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(d, a, k)
def varre(d, f0, f1, larg=0.5):
    """vento que muda de altura (golpe no ar)"""
    x = ruido(d); m = n(0.01); y = np.zeros(len(x) + m); w = np.hanning(2 * m)
    for i in range(0, len(x) - 2 * m, m):
        f = f0 * (f1 / f0) ** (i / len(x)); b = signal.butter(1, [f * (1 - larg / 2), min(f * (1 + larg / 2), 20000)], 'bandpass', fs=SR, output='sos')
        y[i:i + 2 * m] += signal.sosfilt(b, x[i:i + 2 * m]) * w
    return y[:len(x)]
def soma(d, *ps):
    y = np.zeros(n(d))
    for t0, x in ps:
        a = n(t0); m = min(len(x), len(y) - a); y[a:a + m] += x[:m]
    return y
def grava(nome, x, eco=0.0, seg=1.0, pico=0.85):
    if eco: x = np.pad(x, (0, n(seg * 0.8))); ir = sala(seg, 1.2, 2, pre=0.006)[:, :1]; x = x + eco * signal.fftconvolve(x, ir[:, 0])[:len(x)] * 1.6
    x = filtra(x, sos('highpass', 35)); x = np.tanh(norma(x) * 1.25); x = norma(x, pico)
    f = n(0.02); x[-f:] *= np.linspace(1, 0, f)
    lim = np.max(np.abs(x)) * 0.004; k = np.nonzero(np.abs(x) > lim)[0]; x = x[:min(len(x), k[-1] + n(0.03))]; x[-n(.01):] *= np.linspace(1, 0, n(.01))
    wavfile.write(f'{S}/{nome}.wav', SR, (x * 32767).astype(np.int16)); print(nome, '%.2f s' % (len(x) / SR), flush=True)


CEL, HARPA, SINO, MET, TROMB, TUBA, CORO, TAI, BUM, TIMP, VIB, GLOCK, PRATO = o.CELESTA, o.HARPA, o.SINO, o.METAIS, o.TROMBONE, o.TUBA, o.CORO_A, o.TAIKO, o.BUMBO_ORQ, o.TIMPANO, (0, 11), (0, 9), (0, 119)
# interface
grava('toque', soma(.16, (0, tom(1250, .05, 90)), (0, tom(620, .09, 55) * .8), (0, passa(ruido(.02), 'highpass', 3500) * env(.02, .0005, 260) * .5)), .12, .3, .5)
grava('gema', soma(.9, (0, norma(toca([(CEL, 0, .5, 88, 100), (GLOCK, .055, .6, 95, 86), (CEL, .11, .7, 100, 78)], .9)))), .35, 1.2, .62)
grava('estrela', soma(1.3, (0, norma(toca([(GLOCK, 0, .6, 84, 96), (GLOCK, .07, .6, 88, 96), (GLOCK, .14, .6, 91, 100), (CEL, .21, .9, 96, 110), (HARPA, 0, .9, 72, 70), (HARPA, .07, .9, 76, 70), (HARPA, .14, .9, 79, 74)], 1.3))), (.2, passa(ruido(.7), 'highpass', 7000) * env(.7, .05, 7) * .10)), .4, 1.5, .75)
grava('nivel', soma(1.6, (0, norma(toca([(HARPA, i * .035, .9, m, 84 + i * 2) for i, m in enumerate([62, 65, 69, 74, 77, 81, 86, 89])] + [(SINO, .27, 1.2, 74, 88), (CORO, .24, .9, 74, 88), (CORO, .24, .9, 81, 84), (o.TROMPA, .24, .8, 62, 92), (o.TROMPA, .24, .8, 69, 88)], 1.6)))), .4, 1.8, .82)
grava('fusao', soma(.95, (0, varre(.42, 500, 5200, .5) * np.linspace(.1, 1, n(.42)) ** 2 * .7), (.36, norma(toca([(VIB, 0, .5, 74, 110), (CEL, 0, .5, 86, 110), (HARPA, .02, .5, 81, 100)], .59))), (.36, tom(210, .3, 14, f1=70) * .7)), .3, 1.1, .8)
# luta
grava('acerto', soma(.34, (0, tom(230, .2, 26, f1=62)), (0, passa(ruido(.09), 'bandpass', [900, 5200]) * env(.09, .001, 48) * .8), (.015, passa(ruido(.14), 'lowpass', 900) * env(.14, .002, 30) * .5)), .16, .5, .72)
grava('corte', soma(.4, (0, varre(.2, 5200, 1500, .7) * np.hanning(n(.2)) * .9), (.07, passa(ruido(.16), 'highpass', 4200) * env(.16, .002, 30) * .55), (.075, tom(3130, .22, 24) * .22), (.075, tom(4210, .2, 28) * .14), (.075, tom(5680, .16, 36) * .09), (.085, tom(170, .12, 30, f1=70) * .5)), .18, .6, .7)
t = np.arange(n(.5)) / SR; q = ruido(.5) * (r.random(n(.5)) < .5); est = np.repeat(r.random(int(len(t) / 260) + 1) ** 2, 260)[:len(t)]
grava('raio', soma(.75, (0, passa(ruido(.05), 'highpass', 1500) * env(.05, .0005, 60) * 1.3), (0, passa(q * est * np.sign(np.sin(2 * np.pi * 118 * t)), 'bandpass', [700, 9000]) * np.exp(-t * 7)), (.01, tom(95, .5, 9, f1=48) * .8)), .3, 1.4, .8)
grava('esmagamento', soma(1.1, (0, tom(135, .8, 6.5, f1=34) * 1.25), (0, norma(toca([(TAI, 0, .9, 38, 120), (BUM, 0, .9, 36, 118)], .9)) * .8), (0, passa(ruido(.5), 'lowpass', 1300) * env(.5, .002, 11) * .7), *[(.06 + r.random() * .4, passa(ruido(.05), 'bandpass', [700, 3400]) * env(.05, .001, 70) * r.uniform(.15, .45)) for _ in range(16)]), .25, 1.2, .88)
g = np.arange(n(.42)) / SR; voz = signal.sawtooth(2 * np.pi * np.cumsum(118 - 62 * g / .42 + 9 * np.sin(2 * np.pi * 27 * g)) / SR)
grava('dano', soma(.55, (0, passa(ruido(.05), 'lowpass', 1600) * env(.05, .001, 55)), (0, tom(180, .16, 24, f1=60) * .9), (.012, passa(passa(voz + .5 * ruido(.42), 'bandpass', [220, 1300]), 'lowpass', 1700) * np.hanning(n(.42)) ** .7 * .9)), .18, .7, .74)
# chefes
grava('chefe', soma(2.5, (0, norma(toca([(BUM, 0, 1.5, 36, 124), (TIMP, 0, 1.5, 38, 118), (TUBA, 0, 1.5, 38, 124), (TROMB, 0, 1.5, 50, 122), (TROMB, 0, 1.5, 57, 116), (MET, .02, 1.3, 62, 112), (MET, .02, 1.3, 63, 90), (o.TROMPA, 0, 1.5, 50, 118)] + [(TIMP, .9 + i * .07, .2, 38, 60 + i * 7) for i in range(9)], 2.5))), (0, tom(70, 1.4, 2.6, f1=36) * .6), (0, passa(ruido(1.6), 'bandpass', [2500, 9000]) * env(1.6, .004, 2.6) * .09)), .35, 2.4, .9)
g = np.arange(n(1.5)) / SR; voz = signal.sawtooth(2 * np.pi * np.cumsum(76 + 34 * np.exp(-((g - .35) / .25) ** 2) + 5 * np.sin(2 * np.pi * 19 * g)) / SR) + .7 * ruido(1.5)
grava('thornox', soma(2.4, (0, passa(np.tanh(passa(voz, 'bandpass', [130, 1500]) * 2.4), 'lowpass', 2100) * np.hanning(n(1.5)) ** .6 * 1.0), (.0, norma(toca([(CORO, 0, 1.6, 50, 118), (CORO, 0, 1.6, 56, 110), (CORO, 0, 1.6, 62, 106), (TUBA, 0, 1.5, 38, 118), (BUM, 0, 1.4, 36, 120), (BUM, .42, 1.2, 36, 108)], 2.4)) * .75)), .4, 2.6, .9)
grava('estouro', soma(1.6, (0, tom(120, 1.2, 4, f1=30) * 1.2), (0, passa(ruido(1.1), 'lowpass', 2400) * env(1.1, .003, 5) * .9), (0, passa(ruido(.12), 'highpass', 2500) * env(.12, .001, 30) * .7), (0, norma(toca([(BUM, 0, 1.2, 36, 127), (PRATO, 0, .01, 60, 1), (MET, 0, .5, 50, 120)], 1.6)) * .5)), .35, 2.0, .92)
grava('onda', soma(1.7, (0, norma(toca([(o.TROMPA, 0, .95, 50, 112), (o.TROMPA, 0, .95, 57, 108), (TROMB, .02, .9, 45, 104), (TAI, 0, .6, 40, 112), (TAI, .24, .6, 40, 92), (TAI, .48, .7, 40, 118)], 1.7)))), .35, 2.0, .8)
