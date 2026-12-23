#!/usr/bin/env python3
"""Trilha da abertura animada (uns 21 s), com cada batida no corte de cena do jogo.
Os tempos são os mesmos de CINE_* em godot/scripts/jogo.gd; mudou lá, mude aqui.

  0,000  olhos no escuro: zumbido, tremolo que cresce e um respiro de silêncio
  3,125  o rosto: golpe de metais, coro e tambor (e outro em 3,750, "O VILÃO")
  5,625  quatro chefes, um golpe a cada 1,25 s (Si m, Sol, Mi m, Fá#)
 10,625  oito quadros caindo em tercinas; em 12,500 todos batem juntos
 13,125  os irmãos: a luz do Thornox, a sombra que sobe, silêncio
 15,625  o nome: golpe final e o tema do Kravenox (as mesmas notas da abertura do RPG)

Uso: python3 abertura.py WAVS     (depois: finaliza.py WAVS OGG M4A abertura)"""
import sys, os, numpy as np
from scipy.io import wavfile
import orquestra as o
from orquestra import *
OLHOS, ROSTO, CHEFES, QUADROS, JUNTOS, IRMAOS, NOME, FIM = 0.0, 3.125, 5.625, 10.625, 12.5, 13.125, 15.625, 22.0
B = 0.625          # um tempo (96 por minuto)
SI = 35            # si grave: a tônica
S = {}
def sec(nome, alvo, **k):
    if nome not in S: S[nome] = Secao('x', alvo, **k); S[nome].rotulo = nome
    return S[nome]
metais = lambda: sec('metais', -17.5, envio=.55, hp=60, lp=5200)
cordas = lambda: sec('cordas', -22.5, envio=.45, hp=40)
coro = lambda: sec('coro', -20.0, envio=.65, hp=110)
tambor = lambda: sec('tambores', -17.0, envio=.40, hp=32)
motor = lambda: sec('motor', -21.5, envio=.30, hp=45)
tema = lambda: sec('tema', -17.5, envio=.55, hp=90)


def golpe(t, raiz, terca, d, f=1.0):
    """metais graves, contrabaixos e tambor juntos: o "bram" dos trailers"""
    q, m, ex = raiz + 7, metais(), (124, 118, 40)
    for n, v in ((raiz, 118), (raiz + 12, 116), (q + 12, 108)): m.nota(TROMBONE, t, d, n, v * f, 74, 108, ex)
    m.nota(TUBA, t, d, raiz, 116 * f, 64, 108, ex); m.nota(TUBA, t, d, raiz + 12, 104 * f, 60, 96, ex)
    for n in (raiz + 24, terca, q + 24): m.nota(TROMPA, t, d, n, 108 * f, 46, 100, ex)
    c = cordas(); c.nota(BXOF, t, d, raiz, 112 * f, 88, 110, (120, 110, 50)); c.nota(CELF, t, d, raiz + 12, 112 * f, 82, 110, (120, 110, 50))
    b = tambor(); b.nota(TAIKO, t, 2, 36, 122 * f, 60, 118); b.nota(TAIKO, t + .012, 2, 43, 104 * f, 72, 104); b.nota(BUMBO_ORQ, t, 2, 34, 120 * f, 64, 118)


def coral(t, notas, d, v=100, ex=(108, 116, 50)):
    for n, p in zip(notas, (40, 56, 72, 88)): coro().nota(CORO_O, t, d, n, v, p, 100, ex); coro().nota(CORO_A, t, d, n, v - 26, 128 - p, 84, ex)


# ---- olhos no escuro
for n, p in ((SI, 90), (SI + 12, 80), (SI + 19, 54), (SI + 24, 44)): cordas().nota({SI: BXOT, SI + 12: CELT}.get(n, VLAT), .3, ROSTO - .42, n, 88, p, 104, (8, 40, 122))
coro().nota(CORO_O, 1.2, ROSTO - 1.35, SI + 19, 70, 64, 90, (6, 40, 112)); coro().nota(CORO_O, 1.2, ROSTO - 1.35, SI + 20, 62, 64, 90, (6, 34, 108))     # meio tom raspando: o desconforto
sec('pratos', -25, envio=.5, hp=180, lp=3400).nota(PRATO_REV, ROSTO - 1.55, 1.5, 58, 96, 64, 104)
# ---- o rosto
golpe(ROSTO, SI, SI + 27, 2.3); coral(ROSTO, (47, 54, 59, 62), 2.35, 108)
golpe(ROSTO + B, SI, SI + 27, 1.5, .80)
for k, n in enumerate((SI, SI, SI + 3, SI + 2)): motor().nota(CELF, ROSTO + 2 * B + k * B / 2, B / 2 * .8, n + 12, 88 + 8 * k, 80, 108); motor().nota(BXOF, ROSTO + 2 * B + k * B / 2, B / 2 * .8, n, 84 + 8 * k, 88, 104)
sec('pratos', -25).nota(PRATO_REV, CHEFES - 1.0, .95, 60, 88, 64, 100)
# ---- os chefes: um acorde por corte e as cordas correndo por baixo
for i, (rz, tc, voz) in enumerate(((35, 62, (47, 54, 59, 62)), (31, 59, (43, 50, 55, 59)), (28, 55, (40, 52, 55, 59)), (30, 58, (42, 49, 54, 58)))):
    t = CHEFES + i * 2 * B; golpe(t, rz, tc, 1.05, .94 + .03 * i); coral(t, voz, 1.05, 104 + 4 * i, (118, 104, 56))
    for k, x in enumerate((0, 0, 12, 0, 7, 0, 12, 3 if i < 1 else 7)):
        tt = t + k * B / 4; motor().nota(CELF, tt, B / 4 * .72, rz + 12 + x, 104 if k % 4 == 0 else 84, 82, 108); motor().nota(VLAF, tt, B / 4 * .72, rz + 24 + x, 98 if k % 4 == 0 else 78, 48, 96)
    for k, v in ((3, 66), (4, 96), (6, 74), (7, 88)): tambor().nota(TAIKO, t + k * B / 4, 1, 45 if v < 90 else 40, v, 76, 104)
# ---- os quadros caindo, cada um meio tom acima, e todos juntos
for k, n in enumerate((0, 1, 3, 4, 6, 7, 9, 10)):
    t = QUADROS + k * B / 3; v = 84 + 5 * k
    for ins, h in ((TROMBONE, 12), (TUBA, 0), (TROMPA, 24)): metais().nota(ins, t, .16, SI + h + n, v, 66, 100)
    motor().nota(CELF, t, .17, SI + 12 + n, v, 82, 108); motor().nota(BXOF, t, .17, SI + n, v, 90, 106); motor().nota(VLAF, t, .17, SI + 24 + n, v - 6, 48, 96)
    tambor().nota(TAIKO, t, 1, 38 + k, v + 8, 50 + 4 * k, 110)
sec('pratos', -25).nota(PRATO_REV, JUNTOS - .85, .82, 60, 100, 64, 108)
golpe(JUNTOS, 30, 58, .85); coral(JUNTOS, (42, 49, 54, 58), .8, 112, (120, 110, 70))
# ---- os irmãos: a luz (cordas abertas, harpa grave) e a sombra que cresce por baixo
luz = sec('luz', -21.5, envio=.8, hp=150)
for n, p in ((50, 80), (57, 66), (62, 50), (66, 40)): luz.nota(VLA if n < 60 else VLN, IRMAOS, 2.0, n, 84, p, 104, (40, 104, 66)); luz.nota(CORO_A, IRMAOS, 2.0, n, 72, 128 - p, 92, (30, 100, 60))
for k, n in enumerate((50, 57, 62, 66, 69, 74)): luz.nota(HARPA, IRMAOS + k * .10, 2.4, n, 76 - 3 * k, 50 + 5 * k, 100)
for n, h in ((TROMBONE, 30), (TUBA, 18 + 12), (TROMBONE, 37)): metais().nota(n, IRMAOS + .9, 1.28, h, 100, 72, 104, (10, 56, 126))
cordas().nota(BXOT, IRMAOS + .7, 1.45, 30, 100, 88, 108, (14, 60, 126)); cordas().nota(CELT, IRMAOS + .7, 1.45, 42, 100, 82, 108, (14, 60, 126)); cordas().nota(CELT, IRMAOS + .7, 1.45, 46, 92, 76, 104, (10, 50, 122))
for k in range(9): tambor().nota(TIMPANO, IRMAOS + 1.05 + k * .125, .2, 42, 44 + 8 * k, 70, 110)
sec('pratos', -25).nota(PRATO_REV, NOME - 1.75, 1.45, 60, 104, 64, 112)
# ---- o nome
golpe(NOME, SI, SI + 27, 3.6); coral(NOME, (47, 54, 59, 62), 4.2, 116, (124, 112, 60)); golpe(NOME + 4 * B, 31, 59, 1.9, .72); golpe(NOME + 7 * B, SI, SI + 27, 1.9, .62)
sec('sino', -23, envio=.9, hp=90, lp=1700).nota(SINO_IGREJA, NOME, 6, 47, 112, 64, 110); sec('sino', -23).nota(SINO_IGREJA, NOME + 7 * B, 6, 47, 84, 64, 110)
t = NOME + .02
for n, d in ((59, 1.5), (66, .5), (66, 1), (64, .5), (62, .5), (62, 1), (64, 1), (59, 3.2)):      # ré-lá-lá-sol-fá | fá-sol-ré, no tom sombrio
    ex = (100, 118, 84) if d < 2 else (112, 104, 20); tema().nota(TROMPA, t, d * B * 1.02, n, 112, 46, 108, ex); tema().nota(TROMBONE, t, d * B * 1.02, n - 12, 104, 78, 100, ex); tema().nota(CELF, t, d * B * 1.02, n - 12, 104, 84, 104, ex); tema().nota(CORO_O, t, d * B * 1.02, n, 96, 64, 100, ex); t += d * B


def monta_audio():
    n = int(FIM * SR); hall = sala(3.4, .66, 3); seco = np.zeros((n, 2)); eco = np.zeros((n, 2)); info = []
    for nome, s in S.items():
        x = render(s, 60, FIM)                        # 60 por minuto: 1 tempo = 1 segundo
        if s.hp: x = filtra(x, sos('highpass', s.hp))
        if s.lp: x = filtra(x, sos('lowpass', s.lp))
        if nome == 'cordas': x = filtra(x, pico(300, -1.5, .8), prateleira(4500, -4))
        if nome == 'tambores': x = compressor(filtra(x, pico(70, 2.5, 1), pico(420, 2, .9)), -20, 2.5, .012, .16) * 1.2
        nv = nivel(x); info.append('%s %.0f' % (nome, nv)); x = x * 10 ** ((s.alvo - nv) / 20); seco += x; eco += x * s.envio
    z = zumbido(FIM, FIM, SI, 5); t = np.arange(n) / SR      # o zumbido entra do nada, some no silêncio e volta nos golpes
    env = np.interp(t, [0, .25, 2.9, 3.06, 3.12, 3.2, 10.6, 12.4, 13.0, 13.3, 15.3, 15.5, 15.62, 15.7, 19.0, 21.4, FIM], [0, .5, 1.5, .1, .1, .9, .8, .9, .9, .25, .9, .06, .06, 1.0, .7, 0, 0])
    z = z * 10 ** ((-23 - nivel(z)) / 20) * env[:, None]; seco += z; eco += z * .2
    m = seco + .95 * filtra(convolui(eco, hall), sos('highpass', 130))
    # o respiro antes do rosto e do nome: tudo cala por um instante (a cauda da sala fica bem baixa)
    g = np.ones(n)
    for a in (ROSTO, NOME): g *= np.interp(t, [0, a - .20, a - .13, a - .012, a - .002, FIM], [1, 1, .05, .03, 1, 1])
    # impacto: um tantinho de vazio antes de cada corte, e o golpe mais alto que o que vem depois dele
    for h, f in ((ROSTO, .55), (ROSTO + B, .25), *[(CHEFES + i * 2 * B, .60) for i in range(4)], (QUADROS, .2), (JUNTOS, .65), (IRMAOS, 0), (NOME, .55), (NOME + 4 * B, .2)):
        g *= np.interp(t, [0, h - .11, h - .05, h - .004, h, FIM], [1, 1, .38, .38, 1, 1]) * (1 + f * np.exp(-np.maximum(0, t - h) / .22) * (t >= h - .004))
    m *= g[:, None]; m = filtra(m, sos('highpass', 28), pico(3000, -2, .8), prateleira(6500, -4))
    m = compressor(m, -14, 1.4, .05, .3); fim = np.interp(t, [0, 19.6, 21.6, FIM], [1, 1, 0, 0]) ** 1.5
    return m * fim[:, None], info


if __name__ == '__main__':
    y, info = monta_audio()
    for _ in range(2): y = limitador(y * 10 ** ((-14.5 - lufs(y)) / 20))
    os.makedirs(sys.argv[1], exist_ok=True); wavfile.write(sys.argv[1] + '/abertura.wav', SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    print('abertura %.1f s  %.1f LUFS  pico %.2f | %s' % (len(y) / SR, lufs(y), np.abs(y).max(), ' '.join(info)))
