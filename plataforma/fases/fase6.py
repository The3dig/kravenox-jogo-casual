# Fase 6 · Vale dos Mortos (livro, cap. 8): névoa, túmulos sem conta, mãos pálidas que saem da terra, vozes que imitam quem ele perdeu e a ponte de ossos que cai. Thornox vai junto.
from obra import *
o = Obra(6, 'Vale dos Mortos', 304, 34, 8, z=12)
o.poe(0, 0, 1, 33); o.x = 2
o.chao(18, 'inicio@3.5 moeda@7x3 mao@12 mao@15.4', 'tumulo@2 tumulo@6.4 tumulo@9 arvore@11.4/h=6 tumulo@14.4').aviso(9, 0)
o.desce(1).chao(14, 'mao@3 eco@7,3 mao@10 cristal@12.6', 'tumulo@1.6 cranio@5 tumulo@8 tumulo@12'); o.desce(1).chao(12, 'soldado@7 mao@3', 'costelas@5/l=3/h=2 tumulo@10')
# o fosso das costelas
o.fosso(14, 'moeda@4,2.6x3 moeda@10.4,3x3 eco@7,4.6').tab((2.4, .4), (7, 1.8), (11.6, .6)); o.chao(12, 'ponto@2.4 mao@6 mao@8.6 memoria:1@10.6,5.8', 'tumulo@4 arvore@8/h=7.5 tumulo@11'); o.tab((7.6, 2.6), (10.4, 5.0))
# a voz da mãe, na névoa
o.chao(26, 'encontro:voz@11 moeda@4x3 mao@17 mao@20 mao@23', 'tumulo@2 tumulo@5.6 costelas@14/l=3.4/h=2.2 tumulo@17.6 tumulo@21.4 arvore@24/h=6').cerco(13, 12, 'eco*2, eco*2 mao*2, soldado eco*2')
# os montes: sobe e desce por entre ossadas, com a névoa fechando
o.sobe(2).chao(7, 'mao@4 cristal@5.6', 'cranio@3/r_=.9'); o.sobe(2).chao(8, 'longa@4 moeda@4,1.4x3', 'tumulo@2 tumulo@6'); o.pontas(4, 'moeda@2,2.6x3~'); o.sobe(1).chao(9, 'soldado@5 ovo:maldicao@7.4', 'costelas@4/l=4/h=2.6'); x0 = o.x
# a cripta: escuro, só a luz deles
o.buraco(5, 9, 'moeda@2.5,7 moeda@2.5,4'); o.chao(14, 'eco@6,3 raiz@10 moeda@4x2 moeda@11x2', 'coluna@3/h=5 tumulo@7 coluna@11/h=5', t=7, cume=o.z + 13).olho(13.4, 5.6, 2.8); o.pontas(4, 'moeda@2,2.6x2', t=7, cume=o.z + 13); o.chao(12, 'ponto@2.4 raiz@6 cristal:1@10', 'coluna@4/h=5 tumulo@8', t=7, cume=o.z + 13).nicho(o.z - 5, 1, 3) if 0 else o.chao(12, 'ponto@2.4 raiz@6 cristal:1@10', 'coluna@4/h=5 tumulo@8', t=7, cume=o.z + 13)
o.poe(o.x0 + 12, o.z, o.x0 + 18, o.z + 2, '.'); x1 = o.x + 7; o.escuro(x0 + 1, x1, 0, o.z + 7); zc = o.z; xc = o.x
o.chamine(5, 9, 'moeda@2.5,3 moeda@2.5,6').tab((1.5, 2.6), (3.5, 5.2)); o.rachada(5, 3); z_ = o.z; o.z0 = zc; o.e('memoria', o.x + 3.6, zc, n=2); o.e('moeda', o.x + 1.8, zc + 1.2, n=2)
o.chao(10, 'mao@4 mao@7 ponto@2', 'arvore@5/h=7 tumulo@8'); o.poe(o.x0 + 1, zc, o.x0 + 5, zc + 2, '.'); o.rachada(0, 3, zc - o.z0)
# a ponte dos mortos: cada passo é uma voz; ela cai atrás dele
o.sobe(1).chao(7, 'mao@4', 'tumulo@2 costelas@5/l=2.4/h=1.6'); xp = o.x
o.chao(3).fuga(1, 62, 4.6, 'A ponte está caindo. Corra!'); o.fosso(9, 'moeda@4.5,1.6x5').lajes(0, 0, 9); o.chao(3, 'cristal@1.5', 'cranio@1.6/r_=.7'); o.fosso(12, 'moeda@3,2x3 moeda@9,2x3').lajes(0, 0, 4).lajes(6, 0, 6); o.sobe(1).chao(4, 'eco@3,3.4', 'costelas@2/l=2.6/h=2'); o.fosso(10, 'moeda@5,3x4~').lajes(1, 0, 2).pedra(4.4, 1, 1, 3).lajes(6.4, 0, 3); o.chao(3, 'moeda@1.5x2'); o.fosso(13, 'moeda@6,2x6 memoria:3@6.5,5').lajes(0, 0, 13).tab((6.5, 3.6)); o.desce(1)
o.chao(9, 'ponto@3 cristal@6 moeda@7.6', 'tumulo@5 cranio@8')
o.arena(27, 'primeiroguardiao', 14, plats=(('tabua', 4.5, 2.6), ('tabua', 13.5, 4.8), ('tabua', 22.5, 2.6), ('lousa', 13.5, 8.0, dict(dx=3.2, dz=0, v=.7))), d='costelas@4/l=4/h=3 tumulo@9 arco@13.5/h=7 tumulo@18 costelas@23/l=4/h=3')
o.saida(14, 'moeda@4x3', 'tumulo@4 tumulo@7 arvore@9/h=6')
o.enfeita([(6, 'tumulo'), (2, 'costelas/l=2.6/h=1.6'), (2, 'cranio'), (1, 'arvore/h=6'), (1, 'entulho')], (2.2, 4.6)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
