# Fase 7 · Cidade Submersa (livro, cap. 9 a 11): sozinho na escuridão onde o chão só aparece de perto, Lyra, o Rio das Memórias (nadar), a porta dos três espinhos, a Sombra e a fuga enquanto os sinos tocam.
from obra import *
o = Obra(7, 'Cidade Submersa', 320, 52, '9, 10 e 11', z=26)
o.poe(0, 0, 1, 51); o.x = 2
o.chao(22, 'inicio@3.5 moeda@7x3 encontro:guardiao@15', 'coluna@2/h=6 arco@7/h=6 coluna@12/h=7/quebrada=1 torre@18.6/w=3/h=9'); o.desce(2).chao(9, 'eco@5,3 cristal@7', 'arco@4/h=5.4')
# não havia chão, mas a cada passo seus pés encontravam uma superfície
x0 = o.x; o.fosso(38, 'moeda@3,2 moeda@7.6,3.4 moeda@12.2,2.4 moeda@16.8,4.4 moeda@21.4,5.6 moeda@26,4.0 moeda@30.6,2.6 moeda@35.2,3.0 memoria:1@16.8,7.6 fragmento@19,7 fragmento@29,6').veus((3, .6), (7.6, 2.0), (12.2, 1.0), (16.8, 3.0), (21.4, 4.2), (26, 2.6), (30.6, 1.2), (35.2, 1.6), (16.8, 6.2)); o.aviso(-2, 0)
o.chao(20, 'ponto@2.4 encontro:lyra@11 cristal@18', 'coluna@4/h=5/quebrada=1 cristalzao@8/h=3 arco@14/h=6 coluna@18/h=6'); o.escuro(x0 - 4, o.x - 11, 0, 60, .95)
# o Rio das Memórias: a cidade embaixo d'água e três selos
o.desce(4).chao(5, 'moeda@2.5x2', 'coluna@3/h=4/quebrada=1'); xl = o.x; W = 74; o.z = 5; o._base(W, t=0); o.poe(o.x0, 0, o.x - 1, o.z - 1); o.plano.append((o.x0, o.x, o.z)); o.lago(xl, xl + W, 5, 20); S = 15
o.aviso(1, 1)
P = lambda dx, z0, w, z1: o.poe(xl + dx, z0, xl + dx + w - 1, z1)
P(8, 5, 3, 12); P(8, 13, 3, 13)      # primeira torre afundada, passa por cima
P(19, 11, 4, 51); P(19, 5, 4, 6)      # parede que desce até perto do fundo: mergulhe
P(28, 5, 4, 14); P(32, 11, 7, 12); P(39, 5, 3, 7)      # casa com um selo dentro
P(48, 9, 4, 51)      # outra parede; por baixo
P(56, 5, 3, 13); P(59, 12, 6, 13)
o.coisas('moeda@4,9x3 moeda@13,14x3 moeda@20.5,2.4x4 moeda@25,8x3 eco@14,6 fragmento@26,10 eco@34,12 moeda@35,3x3 cristal:1@25.6,0 servo@43,9 moeda@49.5,2x3 eco@53,8 moeda@61,3x4 servo@66,9 memoria:2@62,.2 cristal@44.6,0 moeda@69,11x3 ovo:centelha@36,8.2 raiz@13 raiz@45')
o.selo(15.5, .1, 1); o.selo(35.4, .2, 1); o.selo(61, 9.2, 1); o.dec('coluna@5/h=7 arco@13/h=7 casa@25/w=4/h=3/luz=0 coluna@43/h=8 arco@53/h=8 estatua@68/h=3 coluna@72/h=9 raizona@15/l=3 raizona@46/l=3 campanario@61,9/h=5')
o.z = 21; o.chao(7, 'ponto@2 moeda@4.6x2', 'coluna@1.6/h=6 coluna@5.6/h=6').porta(6, 1, 4)
o.desce(12); o.x0 = o.x; o.buraco(5, 0, 'moeda@2.5,8 moeda@2.5,5 moeda@2.5,2'); o.chao(7, 'cristal@2 ponto@4.6', 'arco@4/h=5', t=7, cume=o.z + 12)
za = o.z; o.arena(28, 'sombra', 14, plats=(('tabua', 4, 5.4), ('tabua', 14, 6.6), ('tabua', 24, 5.4), ('tabua', 9, 8.6), ('tabua', 19, 8.6)), d='coluna@3/h=9 arco@9/h=8 coluna@14/h=10/quebrada=1 arco@19/h=8 coluna@25/h=9'); xa = o.x - 30
o.lago(xa, xa + 28, za, za + 5)
# o sétimo sino: a cidade some por baixo; suba
o.chao(5, '', 'coluna@2.6/h=5', t=8, cume=o.z + 11); o.x0 = o.x; H = 30; o._base(11, t=0); o.poe(o.x0, 0, o.x - 1, o.z - 1); o.sobefuga(.5, H - 1, 2.7, 'Os sinos! Suba!', 2.2)
o.tab((2, 2.6), (6.6, 4.8), (2.4, 7.2), (6.4, 9.8), (9, 12.0), (4.4, 14.0), (8.6, 16.6), (3, 18.8), (7, 21.2), (2.6, 23.6), (6.6, 26.0), (9, 28.2)); o.coisas('moeda@2,4 moeda@6.6,6 moeda@2.4,8.6 moeda@6.4,11 cristal@9,12.1 moeda@4.4,15.4 moeda@8.6,18 moeda@3,20 memoria:3@1.6,28 moeda@7,22.6 moeda@2.6,25 moeda@6.6,27.4').tab((2.2, 27.4)); o.dec('sino@5.4,13/corda=3 sino@8,23/corda=3 arco@5.4/h=8 torre@3,14/w=3/h=8')
o.poe(o.x0 - 7, za + 8, o.x0 - 6, 51); o.poe(o.x0 - 1, za + 9, o.x0 - 1, 51); o.z += H; o.saida(13, 'moeda@4x3', 'arco@8/h=6 coluna@3/h=5')
o.enfeita([(3, 'coluna/h=5/quebrada=1'), (3, 'entulho'), (3, 'raizona/l=2'), (2, 'arco/h=5'), (1, 'cranio')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D), 'lago', xl, 'arena', xa)
