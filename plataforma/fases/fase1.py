# Fase 1 · Abismo Carmesim (livro, cap. 1). Começa tudo pedra e o caminho é cavado. Grava fases/1.txt (o mapa) e fases/1.json (o que mora nele).
# Pulo simples: 2,9 casas de altura e 5 de distância; com o segundo impulso: 5 de altura e 9 de distância.
import json, os; AQ = os.path.dirname(os.path.abspath(__file__)); W, H = 192, 30; G = [['#'] * W for _ in range(H)]; E = []
def cava(x0, z0, x1, z1, c='.'):
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1): G[z][x] = c
def pedra(x0, z0, x1, z1): cava(x0, z0, x1, z1, '#')
def tem(tipo, x, z, **k): E.append(dict(t=tipo, x=x, z=z, **k))
# 1 · a câmara do cristal negro: ele cai de joelhos aqui
cava(3, 5, 21, 13); cava(5, 14, 16, 14); pedra(14, 5, 21, 5); pedra(3, 5, 4, 7); tem('casulo', 7, 5); tem('inicio', 8.6, 5); tem('larva', 17.5, 6); tem('moeda', 12, 6.4, n=3)
# 2 · os primeiros fossos
cava(22, 6, 36, 12); cava(25, 1, 27, 5); cava(25, 1, 27, 2, '~'); tem('moeda', 26.5, 8.4, n=3, arco=1); tem('larva', 30, 6); pedra(33, 6, 36, 7); tem('larva', 35, 8)
# 3 · a caverna das poças, com pedras soltas no ar
cava(37, 4, 55, 19); pedra(37, 4, 39, 7); pedra(40, 4, 40, 5); cava(41, 1, 51, 3); cava(41, 1, 51, 2, '~'); pedra(43, 7, 45, 7); pedra(48, 9, 50, 9); pedra(52, 4, 55, 6); pedra(42, 13, 45, 13); pedra(37, 15, 39, 15)
tem('moeda', 44.5, 9.2, n=3); tem('eco', 47, 12); tem('memoria', 38.5, 16, n=1); tem('moeda', 43.5, 15, n=2); tem('longa', 53.8, 7)
# 4 · o poço: escalar de um lado para o outro
cava(56, 7, 67, 27); tem('ponto', 57.6, 7); pedra(64, 7, 67, 9); pedra(56, 12, 59, 12); pedra(63, 15, 67, 15); pedra(56, 18, 59, 18); pedra(63, 21, 67, 21); tem('larva', 65.5, 10); tem('moeda', 58, 14, n=2); tem('eco', 61.5, 17); tem('moeda', 65.5, 17, n=2); tem('longa', 65.5, 22)
# 5 · a galeria alta: lajes que desabam, e embaixo um túnel com uma memória
cava(68, 22, 97, 27); cava(75, 12, 82, 21); cava(70, 12, 96, 16); cava(92, 17, 96, 21); pedra(92, 14, 93, 14); pedra(95, 17, 96, 17); pedra(92, 19, 93, 19); pedra(70, 12, 71, 12)
for x in range(75, 83): tem('laje', x + .5, 22)
tem('ponto', 70, 22); tem('memoria', 71.4, 13, n=2); tem('larva', 86, 12); tem('longa', 80, 12); tem('longa', 87.5, 22); tem('moeda', 89, 24, n=3); cava(92, 22, 94, 22); tem('laje', 92.5, 22); tem('laje', 93.5, 22); tem('laje', 94.5, 22); tem('estaca', 85, 27); tem('estaca', 90.5, 27)
# 6 · a descida
cava(98, 20, 103, 27); cava(104, 17, 109, 25); cava(110, 14, 117, 23); tem('longa', 101, 20); tem('estaca', 106.5, 25); tem('eco', 108, 21); tem('larva', 113, 14); tem('larva', 115.5, 14); tem('moeda', 112, 16.4, n=3)
# 7 · a travessia do abismo
cava(118, 3, 142, 24); cava(118, 1, 142, 2, '~'); pedra(118, 3, 119, 10); pedra(118, 11, 118, 12); pedra(126, 3, 127, 10); pedra(135, 3, 136, 12); tem('lousa', 122.5, 12, dx=2.0, dz=0, v=.9); tem('lousa', 131, 12, dx=0, dz=2.6, v=.8); tem('lousa', 139.4, 14, dx=1.5, dz=0, v=1.0); tem('eco', 124.5, 16); tem('eco', 132.5, 18); tem('moeda', 131.5, 18, n=3); tem('ponto', 126.9, 11)
pedra(128, 20, 129, 20); cava(143, 19, 148, 21); cava(143, 19, 143, 21, 'Q'); tem('rachada', 143, 19, h=3); tem('memoria', 147, 19, n=3); pedra(138, 17, 140, 17)
# 8 · a antecâmara e a arena da Larva-Mãe
cava(143, 13, 152, 17); tem('ponto', 146, 13); tem('moeda', 149, 14.4, n=3); cava(153, 11, 176, 22); pedra(153, 11, 153, 12); tem('portao', 153, 13, h=5, x1=177); tem('chefe', 170, 11, quem='larvamae')
# pedras no ar da arena (o Rone pediu para onde fugir por cima): duas baixas, que um pulo alcança, e uma alta que passeia. A corrida e a onda passam por baixo; o salto dela alcança
tem('lousa', 157.6, 13.7, dx=0, dz=.08, v=1.1); tem('lousa', 172.4, 13.7, dx=0, dz=.08, v=1.1); tem('lousa', 165, 16.1, dx=2.2, dz=0, v=.7)
# 9 · a fenda: quando a Larva-Mãe cai, a parede da arena se abre; já na segunda forma, ele sobe com as garras na pedra até a luz fria de fora
cava(177, 11, 178, 13, 'Q'); tem('rachada', 177, 11, h=3, so=1); tem('rachada', 178, 11, h=3, so=1); cava(179, 11, 182, 27); cava(183, 22, 190, 27); pedra(183, 26, 190, 27)
for x, z in ((182.3, 13.6), (179.7, 15.6), (182.3, 17.6), (179.7, 19.6), (182.3, 21.4)): tem('moeda', x, z)
tem('luz', 188, 24.2); tem('saida', 188.4, 22)
# mais perigo nos trechos longos (o robô passava sem nenhuma morte)
for q in (('eco', 29.5, 9.6), ('larva', 60.5, 7), ('eco', 79, 25), ('larva', 73, 22), ('longa', 107, 17), ('eco', 129.5, 14.5), ('longa', 149, 13), ('larva', 49, 10), ('eco', 62, 24.5), ('larva', 105, 17)): tem(*q)
# cristais da vida (a vitalidade cai sem parar) e ovos de poder, trazidos do jogo antigo do Rone
for x, z in ((20.6, 6), (37.8, 8), (54.7, 7), (66.6, 10), (73.0, 22), (81.0, 12), (102.6, 20), (116.6, 14), (136.0, 13), (144.4, 13)): tem('cristal', x, z)
for x, z in ((88.6, 12), (139.2, 18)): tem('cristal', x, z, g=1)
for x, z, d in ((18.9, 6, 'lamina'), (45.2, 14, 'moedas'), (58.4, 19, 'moedas'), (83.6, 12, 'centelha'), (100.4, 20, 'maldicao'), (111.4, 14, 'centelha'), (147.6, 13, 'cristal')): tem('ovo', x, z, d=d)
open(AQ + '/1.txt', 'w').write('\n'.join(['Abismo Carmesim', 'MAPA'] + [''.join(l) for l in G[::-1]]) + '\n'); json.dump(dict(nome='Abismo Carmesim', cap=1, W=W, H=H, coisas=E, luzes=[[189.6, 24.4, 1.2, '#9db8ff', 900, 3.0], [181, 26.5, .4, '#8fa8ff', 260, 1.6]]), open(AQ + '/1.json', 'w'), ensure_ascii=False)
if __name__ == '__main__':
    M = [l[:] for l in G]
    for e in E:
        x, z = int(e['x']), int(e['z'])
        if M[z][x] in '.~': M[z][x] = {'larva': 'l', 'longa': 'L', 'eco': 'e', 'moeda': '*', 'cristal': 'c', 'ovo': '0', 'memoria': 'M', 'ponto': 'P', 'laje': '=', 'lousa': '-', 'casulo': 'O', 'inicio': 'K', 'estaca': 'v', 'chefe': 'B', 'saida': 'S', 'portao': '|', 'rachada': 'x', 'luz': 'o'}.get(e['t'], '?')
    print('\n'.join(''.join(l) for l in M[::-1]))
