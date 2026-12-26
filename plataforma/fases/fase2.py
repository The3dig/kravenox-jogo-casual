# Fase 2 · Vila Sem Nome (livro, cap. 2 e 3): noite, chuva, casas de luz acesa e ninguém. A mulher das raízes, as Sentinelas do Vazio e a Sentinela sem Rosto.
from obra import *
o = Obra(2, 'Vila Sem Nome', 256, 30, 2, z=9)
o.poe(0, 0, 1, 29); o.x = 2
o.chao(16, 'inicio@3.5 moeda@8x3 sentinela@13.4', 'arvore@1.5/h=6.5 tumulo@6 cerca@8/l=4 tumulo@13.2 lampiao@15')
o.fosso(3, 'moeda@1.5,2x3~'); o.chao(8, 'raiz@5 cristal@1.5', 'arvore@5.5/h=5.5'); o.sobe(1)
# a primeira rua: telhados e sacadas de tábua por cima
o.chao(23, 'sentinela@9 esfera@18 moeda@5.5,3.8x3 moeda@12,6.6x3 memoria:1@19,7.2 ovo:lamina@21.4', 'casa@4.6/w=4.6/h=2.8 casa@11.5/w=5.0/h=4.4 casa@18.6/w=4.2/h=3.2/rota=.3 lampiao@8 lampiao@15.2')
o.tab((5.5, 2.6), (8.8, 4.1), (12, 5.3), (15.5, 5.3), (19, 6.6))
o.fosso(12, 'fragmento@6.5,5 moeda@6.4,3.4x3'); o.tab((2.2, .2), (6.4, 1.0)); o.lousa(10, .8, 0, 1.0, .9)
# a praça: a estátua dos dois irmãos e a mulher que esperava por ele
o.chao(26, 'ponto@2.5 moeda@7x3 encontro:raizes@16.5 cristal:1@23.5', 'casa@3.2/w=4.0/h=3.0/luz=0 estatua@11.0/h=2.6 poco@14 casa@19.8/w=5.2/h=3.4 lampiao@8.2 lampiao@23.6')
o.pontas(3, 'moeda@1.5,2.4x3~'); o.sobe(1).chao(12, 'sentinela@5 esfera@9 moeda@3,3.9x2 ovo:moedas@7,5', 'casa@3.6/w=4.4/h=3.0 casa@9/w=4.0/h=2.6/rota=.4'); o.tab((3.4, 2.7), (7, 5.0), (10.6, 2.7))
# o porão: um buraco na rua, vermes, e a subida com as garras; atrás da parede rachada, uma memória
o.buraco(5, 8, 'cristal@3.5'); o.chao(8, 'verme@4.5 moeda@2x2', 'entulho@6 coluna@2/h=4.6', t=5, cume=11); o.pontas(3, 'moeda@1.5,2.4x2'); o.chao(12, 'raiz@4 ponto@7 verme@10', 'coluna@3/h=4.6 cranio@9.6/r_=.4 coluna@11/h=4.6')
o.chamine(4, 8, 'moeda@.6,3 moeda@3.4,5'); o.chao(7, 'fragmento@4', 'lampiao@1.4 entulho@5').nicho(3, 6, 3, 'memoria:2@4.4 cristal@2.6')
# telhados que desabam
o.fosso(13, 'fragmento@4,4 moeda@3.8,2x4 moeda@10.2,2.6x3'); o.lajes(1, 0, 5); o.pedra(6, 1, 2, 2); o.lajes(8, 1, 4)
o.chao(8, 'ponto@2 ovo:centelha@6 moeda@4.4x2', 'casa@6/w=4.2/h=3.2/rota=.2 arvore@1.2/h=5.5'); o.sobe(2).chao(8, 'sentinela@4', 'casa@4.4/w=4.6/h=2.8'); o.sobe(2).chao(10, 'sentinela@4 esfera@8 moeda@5,6.2x3 memoria:3@1.4,7.2', 'torre@5/w=3.0/h=7'); o.tab((8.4, 2.7), (4.8, 5.0), (1.6, 6.6))
o.desce(3).chao(8, 'raiz@3 raiz@6.5', 'arvore@3.4/h=6'); o.chao(7, 'ponto@2.4 cristal@5.4', 'lampiao@1.2 cerca@4/l=3')
o.arena(25, 'semrosto', 13, plats=(('tabua', 5, 2.6), ('tabua', 12.5, 4.9), ('tabua', 20, 2.6)), d='casa@5/w=5.0/h=3.6 campanario@12.5/h=7.5 casa@20/w=5.0/h=3.2 lampiao@8.6 lampiao@16.6')
o.saida(14, 'moeda@4x3', 'arvore@4/h=7 arvore@9/h=6 tumulo@6.4')
o.enfeita([(3, 'arvore/h=5.5'), (2, 'cerca/l=3'), (2, 'entulho'), (2, 'tumulo'), (1, 'lampiao'), (2, 'raizona/l=2')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
