#!/usr/bin/env python3
"""Efeitos sonoros do jogo, em tom sombrio (23/12/2026).

O Rone reclamou do som de sino ("clain") que tocava ao encaixar um item e a cada
passada: agora nada aqui tem sino agudo. Tudo é pedra, osso, couro, metal grosso,
respiração, metais graves e coro baixo. Os sons que se repetem na luta têm variações
(corte1, corte2...), para não soar como máquina.

Uso: python3 efeitos.py SAIDA [nomes...]   (mono, 44,1 kHz, 16 bits)"""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile
import orquestra as o
from orquestra import SR, Secao, render, sos, filtra, sala, prateleira
S = sys.argv[1]; SO = set(sys.argv[2:])
r = np.random.default_rng(66)
n = lambda s: int(SR * s)


def toca(notas, dur):
    """notas: (instrumento, segundo, duração, nota, força)"""
    s = Secao('x', -20)
    for ins, t, d, nt, v in notas: s.nota(ins, t, d, nt, v, 64, 110)
    return render(s, 60, dur).mean(axis=1).astype(np.float64)


def norma(x, p=1.0): return x / (np.max(np.abs(x)) + 1e-9) * p
def ruido(d): return r.standard_normal(n(d))
def env(d, a, k): t = np.arange(n(d)) / SR; return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-t * k)
def onda_(d): return np.sin(np.linspace(0, np.pi, n(d))) ** 2
def passa(x, tipo, f, q=2): return signal.sosfilt(signal.butter(q, f, tipo, fs=SR, output='sos'), x)


def tom(f, d, k, a=0.002, f1=None, cai=18):
    t = np.arange(n(d)) / SR; ff = np.full_like(t, f) if f1 is None else f1 + (f - f1) * np.exp(-t * cai)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(d, a, k)


def corda(f, d, k, a=0.01, parc=(1, .5, .28, .12)):
    """nota grave com poucos harmônicos (zumbido de runa)"""
    return sum(p * tom(f * (i + 1) * (1 + r.uniform(-.002, .002)), d, k * (1 + .35 * i), a) for i, p in enumerate(parc))


def ferro(f, d, k, a=0.001, cor=1.0):
    """chapa de ferro grossa: parciais tortos e graves, que morrem rápido"""
    rz = (1, 1.47, 2.09, 2.56, 3.39, 4.08); return sum(tom(f * q * r.uniform(.99, 1.01), d, k * (1 + .5 * i), a) * cor ** i / (1 + .5 * i) for i, q in enumerate(rz))


def varre(d, f0, f1, larg=0.5):
    """vento que muda de altura (golpe no ar)"""
    x = ruido(d); m = n(0.01); y = np.zeros(len(x) + m); w = np.hanning(2 * m)
    for i in range(0, len(x) - 2 * m, m):
        f = f0 * (f1 / f0) ** (i / len(x)); b = signal.butter(1, [f * (1 - larg / 2), min(f * (1 + larg / 2), 20000)], 'bandpass', fs=SR, output='sos')
        y[i:i + 2 * m] += signal.sosfilt(b, x[i:i + 2 * m]) * w
    return y[:len(x)]


def rasga(d, lo, hi, dens=240, k=9):
    """couro, osso ou pedra se partindo: muitos estalos pequenos"""
    y = np.zeros(n(d)); t = 0.0
    while t < d - .012:
        m = n(r.uniform(.003, .012)); a = n(t); g = r.standard_normal(m) * np.exp(-np.arange(m) / m * 5) * r.uniform(.25, 1) ** 2 * np.exp(-t * k); m = min(m, len(y) - a); y[a:a + m] += g[:m]
        t += r.exponential(1 / dens)
    return passa(y, 'bandpass', [lo, hi])


def soma(d, *ps):
    y = np.zeros(n(d))
    for t0, x in ps:
        a = n(t0); m = min(len(x), len(y) - a); y[a:a + m] += x[:m]
    return y


def volume(x):
    """volume do instante mais forte (100 ms), como o ouvido percebe, em dB"""
    k = filtra(x, prateleira(1500, 4.0), sos('highpass', 60)); b = n(.1); p = np.convolve(k ** 2, np.ones(b) / b, 'same'); return 10 * np.log10(p.max() + 1e-12)


def peso(x, d=2.6):
    """satura o grave: cria harmônicos, e o ouvido sente o peso mesmo no alto-falante do celular"""
    return np.tanh(norma(x) * d + .12) - np.tanh(.12)


def pancada(d, fs_, k, a=.0008):
    """ressonâncias curtas de pedra ou osso"""
    return sum(tom(f * r.uniform(.98, 1.02), d, k * (1 + .25 * i), a) * .8 ** i for i, f in enumerate(fs_))


def grava(nome, f, alvo, eco=0.0, seg=1.0, escuro=3200, chao=7.0):
    """f() devolve o som; alvo = volume percebido no alto-falante do celular (acima de 300 Hz), em dB;
    escuro = onde o agudo começa a sumir; chao = quanto o grave pode passar do resto"""
    if SO and nome.rstrip('0123456789') not in SO and nome not in SO: return
    x = norma(f())
    if eco:
        x = np.pad(x, (0, n(seg * 0.85))); ir = sala(seg, 0.55, 2, pre=0.008)[:, 0]; x = x + eco * signal.fftconvolve(x, ir)[:len(x)] * 1.6
    x = filtra(x, sos('highpass', 34), sos('lowpass', escuro, 2)); x = np.tanh(norma(x) * 1.35)
    baixo = signal.sosfiltfilt(sos('lowpass', 250, 2), x); resto = x - baixo; sobra = volume(baixo) - volume(resto) - chao
    if sobra > 0: x = resto + baixo * 10 ** (-sobra / 20)
    cel = lambda y: volume(filtra(y, sos('highpass', 300, 4)))
    for _ in range(3):
        x = x * 10 ** ((alvo - cel(x)) / 20)
        if np.max(np.abs(x)) > .92: x = np.tanh(x / .92) * .92
    x[-n(.02):] *= np.linspace(1, 0, n(.02))
    lim = np.max(np.abs(x)) * 0.006; k = np.nonzero(np.abs(x) > lim)[0]; x = x[:min(len(x), k[-1] + n(0.03))]; x[-n(.03):] *= np.linspace(1, 0, n(.03))
    wavfile.write(f'{S}/{nome}.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); print('%-13s %.2f s  %5.1f dB  no celular %5.1f  pico %.2f' % (nome, len(x) / SR, volume(x), cel(x), np.max(np.abs(x))), flush=True)


HARPA, SINO_I, TROMB, TUBA, TROMPA, MET, COROO, COROA, TAI, BUM, TIMP = o.HARPA, o.SINO_IGREJA, o.TROMBONE, o.TUBA, o.TROMPA, o.METAIS, o.CORO_O, o.CORO_A, o.TAIKO, o.BUMBO_ORQ, o.TIMPANO
CEL, BXO = o.CEL, o.BXO
if __name__ == '__main__':
    # ---------------------------------------------------------------- menus
    grava('toque', lambda: soma(.12, (0, passa(ruido(.03), 'bandpass', [380, 1500]) * env(.03, .0008, 120)), (0, pancada(.09, (330, 520), 62) * .8), (0, tom(210, .1, 58, f1=120) * .7)), -24, .08, .35, 1900)
    grava('gema', lambda: soma(.55, (0, pancada(.12, (290, 440), 38) * .7), (0, peso(tom(130, .18, 26, f1=74)) * .6), (.008, corda(146.8, .5, 10, .010, (.8, 1, .55, .5, .22)) * .75), (.02, corda(174.6, .45, 11, .014, (.5, .7, .25)) * .45)), -18.5, .22, .9, 1500, 5.5)
    # ---------------------------------------------------------------- encaixar e fundir
    grava('colocar', lambda: soma(.75, (0, peso(tom(135, .4, 13, f1=50)) * .9), (0, pancada(.16, (310, 470, 690), 32) * 1.1), (0, passa(ruido(.08), 'bandpass', [220, 1300]) * env(.08, .001, 44) * 1.1), (0, rasga(.26, 320, 1700, 330, 10) * 4.2), (.05, (corda(146.8, .65, 6.5, .05, (.7, 1, .5, .4)) + corda(174.6, .65, 7, .06, (.5, .8, .3)) * .7) * .30)), -14.5, .24, 1.1, 2100)
    grava('fusao', lambda: soma(1.15, (0, varre(.32, 300, 1900, .7) * np.linspace(.05, 1, n(.32)) ** 2 * .7), (.30, peso(tom(180, .7, 8, f1=44)) * 1.0), (.30, ferro(196, .5, 10, cor=.9) * .6), (.30, pancada(.2, (260, 390, 610), 22) * .8), (.30, rasga(.42, 340, 2000, 300, 7) * 3.6), (.33, (corda(146.8, .8, 4.8, .04, (.7, 1, .6, .4)) + corda(220, .8, 5, .05, (.7, .8, .3)) * .7) * .38)), -13, .28, 1.4, 2400, 5)
    # ---------------------------------------------------------------- passar pelos quadros: quase um sussurro
    grava('cura', lambda: soma(.62, (0, passa(ruido(.55), 'bandpass', [330, 1050]) * onda_(.55) * .8), (.03, np.sin(2 * np.pi * np.cumsum(np.linspace(196, 262, n(.52))) / SR) * onda_(.52) * .55), (.03, np.sin(2 * np.pi * np.cumsum(np.linspace(392, 524, n(.50))) / SR) * onda_(.50) * .22)), -26, .22, 1.0, 1300)
    grava('fonte', lambda: soma(.45, (0, tom(560, .28, 18, .004, 230, 30) * .8), (.09, tom(430, .28, 19, .004, 190, 30) * .5), (0, corda(110, .35, 11, .02, (.6, 1, .6, .3)) * .3)), -25, .30, 1.0, 1400)
    grava('escudo', lambda: soma(.4, (0, ferro(205, .3, 20, cor=.8) * .8), (0, pancada(.12, (330, 480), 36) * .7), (0, peso(tom(120, .2, 24, f1=66)) * .6), (0, passa(ruido(.05), 'bandpass', [350, 1400]) * env(.05, .001, 60) * .6)), -23.5, .16, .8, 1600)
    grava('batida', lambda: soma(.8, (0, peso(tom(92, .26, 17, .004, 46)) * 1.0), (0, passa(ruido(.10), 'bandpass', [180, 620]) * env(.10, .004, 40) * .5), (.24, peso(tom(80, .28, 15, .004, 40)) * .75), (.24, passa(ruido(.10), 'bandpass', [160, 520]) * env(.10, .004, 40) * .35)), -17, .30, 1.4, 1100, 8)   # coração, na abertura
    # ---------------------------------------------------------------- prêmios
    grava('nivel', lambda: soma(2.1, (0, norma(toca([(BXO, 0, .34, 34, 104), (TROMB, 0, .34, 46, 104), (TROMB, 0, .34, 53, 100), (TROMPA, 0, .34, 58, 98), (TIMP, 0, .4, 46, 100)] + [(TUBA, .34, 1.1, 38, 112), (TROMB, .34, 1.1, 50, 116), (TROMB, .34, 1.1, 45, 110), (TROMPA, .34, 1.15, 53, 112), (TROMPA, .34, 1.15, 57, 108), (COROO, .30, 1.4, 50, 112), (COROO, .30, 1.4, 57, 110), (COROA, .32, 1.35, 62, 98), (COROA, .32, 1.35, 65, 88), (BUM, .34, 1, 36, 118), (TIMP, .34, 1, 38, 114)], 2.1))), (.34, peso(tom(95, 1.0, 5, f1=42)) * .3)), -13, .32, 2.0, 2800)
    grava('estrela', lambda: soma(1.6, (0, norma(toca([(HARPA, 0, 1, 50, 100), (HARPA, .05, 1, 57, 96), (HARPA, .10, 1, 62, 98), (HARPA, .15, 1, 65, 92), (COROO, .08, 1.0, 50, 108), (COROO, .08, 1.0, 57, 106), (COROA, .10, .9, 62, 92), (TROMPA, .12, .7, 53, 92)], 1.6))), (.12, pancada(.2, (290, 440), 20) * .35), (.12, peso(tom(120, .4, 10, f1=60)) * .35)), -14.5, .30, 1.6, 2000)
    # ---------------------------------------------------------------- luta
    for i in (1, 2, 3):
        h = (1.0, .90, 1.09)[i - 1]
        grava('acerto%d' % i, lambda: soma(.42, (0, peso(tom(165 * h, .24, 24, f1=56 * h)) * .8), (0, pancada(.1, (360 * h, 590 * h, 880 * h), 46) * .8), (0, passa(ruido(.05), 'bandpass', [420 * h, 2000 * h]) * env(.05, .0008, 70) * 1.1), (.012, rasga(.2, 300, 1500, 420, 13) * 4.2)), -18, .13, .6, 2400)
        grava('corte%d' % i, lambda: soma(.46, (0, varre(.21, 2100 * h, 430, .85) * onda_(.21) * .8), (.05, rasga(.2, 420, 2100, 520, 11) * 4.0), (.085, peso(tom(150 * h, .2, 24, f1=58)) * .7), (.08, passa(ruido(.1), 'bandpass', [300, 1300]) * env(.1, .002, 34) * .7)), -16, .15, .7, 2700)

    def raio(h):
        t = np.arange(n(.6)) / SR; gate = np.repeat(r.random(int(len(t) / 420) + 1) ** 1.6, 420)[:len(t)]
        zumbe = passa(ruido(.6) * gate * np.sign(np.sin(2 * np.pi * 57 * h * t)), 'bandpass', [300, 2600]) * np.exp(-t * 6.5)
        return soma(.95, (0, passa(ruido(.06), 'bandpass', [320, 3000]) * env(.06, .0006, 48) * 1.4), (0, zumbe * 1.5), (.005, peso(tom(105 * h, .6, 7, f1=42)) * .7), (.03, passa(ruido(.8), 'bandpass', [120, 520]) * env(.8, .02, 5) * .7))
    for i in (1, 2): grava('raio%d' % i, lambda: raio((1.0, .87)[i - 1]), -15, .24, 1.4, 2900)
    grava('esmagamento', lambda: soma(1.4, (0, peso(tom(120, 1.0, 5.5, f1=32)) * 1.1), (0, pancada(.3, (210, 330, 500), 16) * .7), (0, norma(toca([(TAI, 0, .9, 38, 124), (BUM, 0, .9, 36, 122)], 1.1)) * .75), (0, passa(ruido(.6), 'bandpass', [90, 1100]) * env(.6, .002, 9) * 1.0), (.03, rasga(.8, 300, 1700, 200, 4.5) * 4.4)), -13.5, .24, 1.6, 2200, 7)

    def rosna(d, f0, f1, trem, lo, hi, dist=2.2):
        g = np.arange(n(d)) / SR; f = f1 + (f0 - f1) * np.exp(-((g - d * .25) / (d * .35)) ** 2) + trem * np.sin(2 * np.pi * 23 * g) + 2.5 * np.cumsum(r.standard_normal(len(g))) / 220
        v = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) + .55 * signal.sawtooth(2 * np.pi * np.cumsum(f * .503) / SR) + .6 * r.standard_normal(len(g))
        return passa(np.tanh(passa(v, 'bandpass', [lo, hi]) * dist), 'lowpass', hi * 1.3) * np.sin(np.linspace(0, np.pi, len(g))) ** .7
    grava('dano', lambda: soma(.62, (0, peso(tom(150, .24, 18, f1=50)) * .9), (0, pancada(.12, (270, 420), 34) * .7), (0, passa(ruido(.05), 'lowpass', 1100) * env(.05, .001, 50) * .9), (.015, rosna(.46, 104, 56, 6, 200, 1050) * 1.15)), -15.5, .17, .8, 1900)
    # ---------------------------------------------------------------- chefes e ondas
    grava('onda', lambda: soma(2.1, (0, norma(toca([(TROMPA, 0, 1.25, 50, 118), (TROMPA, .02, 1.25, 45, 116), (TROMB, 0, 1.2, 38, 116), (TROMB, .02, 1.2, 45, 112), (TUBA, 0, 1.2, 38, 108), (TAI, 0, .7, 38, 116), (TAI, .30, .7, 38, 94), (TAI, .60, .9, 36, 124), (BUM, .60, .9, 36, 116)], 2.1))), (0, peso(tom(74, 1.0, 3.5, f1=42)) * .2)), -13.5, .30, 2.1, 2300)
    grava('chefe', lambda: soma(3.0, (0, norma(toca([(BUM, 0, 1.6, 36, 127), (TIMP, 0, 1.6, 38, 122), (TUBA, 0, 1.9, 38, 124), (TROMB, 0, 1.9, 38, 124), (TROMB, 0, 1.9, 45, 120), (TROMB, .02, 1.8, 51, 116), (MET, .02, 1.7, 50, 114), (MET, .02, 1.7, 51, 100), (TROMPA, .0, 1.8, 50, 118), (COROO, .05, 2.2, 45, 114), (COROO, .05, 2.2, 50, 112), (COROA, .08, 2.1, 51, 102), (COROA, .08, 2.1, 56, 96)] + [(TIMP, 1.25 + i * .075, .2, 38, 54 + i * 7) for i in range(10)], 3.0))), (0, peso(tom(82, 1.8, 2.2, f1=32, cai=3)) * .4), (.02, passa(ruido(1.6), 'bandpass', [220, 1000]) * env(1.6, .01, 2.4) * .16)), -11.5, .34, 2.8, 2400)
    grava('thornox', lambda: soma(2.9, (0, rosna(1.7, 92, 48, 7, 130, 1250, 2.8) * 1.1), (0, norma(toca([(COROO, 0, 2.0, 45, 120), (COROO, 0, 2.0, 51, 112), (COROA, .05, 1.9, 57, 106), (COROA, .05, 1.9, 62, 92), (TUBA, 0, 1.8, 38, 116), (TROMB, 0, 1.6, 45, 112), (BUM, 0, 1.4, 36, 122), (BUM, .46, 1.3, 36, 110)], 2.9)) * .75), (0, peso(tom(70, 1.4, 2.6, f1=34, cai=4)) * .4)), -12, .36, 2.8, 2300, 5)
    grava('estouro', lambda: soma(2.2, (0, peso(tom(115, 1.6, 3.4, f1=30, cai=9)) * 1.1), (0, pancada(.4, (190, 300, 450), 11) * .6), (0, passa(ruido(1.4), 'bandpass', [80, 1500]) * env(1.4, .003, 4) * 1.1), (0, passa(ruido(.12), 'bandpass', [500, 2600]) * env(.12, .001, 30) * .7), (.08, rasga(1.5, 300, 1800, 160, 2.4) * 4.0), (0, norma(toca([(BUM, 0, 1.4, 36, 127), (TIMP, 0, 1.2, 38, 122), (COROO, .0, 1.5, 45, 112), (COROO, .0, 1.5, 51, 104), (TROMB, 0, .7, 45, 118)], 2.2)) * .55)), -12.5, .32, 2.4, 2300, 6.5)
