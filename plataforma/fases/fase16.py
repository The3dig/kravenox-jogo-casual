# Fase 16 · A Invasão (livro, cap. 34 e 35): a passagem entre os mundos, as mãos negras, quem é atingido some; a Fonte, o silêncio dentro da Essência com seus pedaços de mundo, e o Rei do Vazio.
from obra import *
o = Obra(16, 'A Invasão', 336, 56, '34 e 35', z=14)
o.poe(0, 0, 1, 55); o.x = 2; o.fundo = 13
# a passagem: a invasão em ondas
o.chao(16, 'inicio@3.5 moeda@7x3 mao@12', 'torre@4/w=3.4/h=8/falha=.4 entulho@9 estandarte@13/h=3'); o.chao(26, 'moeda@4x3 cristal@24', 'casa@5/w=4.4/h=3.2/luz=0 entulho@12 torre@20/w=3.2/h=8/falha=.4').cerco(2, 19, 'soldado*3, servo*2 eco*2, arauto soldado').tab((8, 2.6), (15, 2.6), (11.5, 5.0))
o.chao(10, 'ponto@2.4 encontro:apagam@7', 'coluna@4/h=5/quebrada=1'); o.sobe(2).chao(14, 'mao@3 mao@6.4 mao@9.6 servo@8,4 moeda@4x2 moeda@10x2', 'costelas@5/l=4/h=2.4 estandarte@11/h=3'); o.pontas(4, 'moeda@2,2.6x3~'); o.chao(8, 'soldado@4 cristal@6.6', 'entulho@3')
# a luz some
xe = o.x; o.chao(20, 'mao@4 eco@9,3 mao@12 fragmento@16 moeda@6x2 moeda@14x2 ovo:centelha@18', 'cranio@4 coluna@9/h=5/quebrada=1 cranio@15'); o.escuro(xe + 1, o.x - 1, 0, 99, .9); o.fosso(13, 'moeda@3,2x2 moeda@6.5,3.4x3 moeda@10,2x2 servo@6.5,6').lajes(0, 0, 3).tab((5.6, 1.4)).lajes(9, .4, 4)
o.chao(24, 'ponto@2.4 moeda@6x3 cristal@22', 'torre@5/w=3.4/h=9/falha=.4 costelas@12/l=5/h=3 torre@20/w=3/h=8/falha=.4').cerco(3, 17, 'carcereiro servo, arauto soldado*2, servo*3 arauto').tab((8, 2.6), (15, 2.6), (11.5, 5.0))
# a Fonte
o.chao(20, 'encontro:fonte@11 ponto@4 moeda@16x3', 'cristalzao@4/h=4 arvorec@13/h=11 cristalzao@18/h=3')
# dentro da Essência: pedaços de mundos ligados por fios; o chão vem com a batida, o vento leva
o.chao(5).aviso(2, 0); o.fosso(24, 'moeda@3,2 moeda@7.6,3.4 moeda@12.2,2.4 moeda@16.8,3.6 moeda@21.4,2.4 fragmento@10,6 fragmento@18,7').pulso((2.6, .4, 0), (7.4, 1.4, 1), (12.2, .6, 0), (17, 1.8, 1), (21.6, .6, 0)); o.chao(7, 'ponto@2.4 cristal@5', 'cristalzao@4/h=3').aviso(4, 1)
o.fosso(18, 'moeda@4,6 moeda@4,10 moeda@11,12 moeda@15.6,14 memoria:1@15.9,16.6 servo@8,10').vento(2, 4, 0, 55, 0, 9).pedra(8, 5, 3, 2).vento(11, 3.2, 0, 55, 0, 9).tab((9.4, 12.4), (15.9, 15.4)); o.sobe(10).chao(20, 'encontro:portas@11 ponto@2.4 moeda@5x3 moeda@16x3', 'arco@5/h=6 arco@11/h=7 arco@17/h=6')
o.fosso(16, 'moeda@4,3x2 moeda@8,4.6x2 moeda@12,3x2 memoria:2@8,8.4 esfera@8,2').pulso((3, .8, 0), (8, 2.2, 1), (13, .8, 0), (5.4, 4.8, 0), (8, 7.0, 1)); o.desce(3).chao(9, 'arauto@5 ovo:cristal@7.4', 'cristalzao@4/h=3'); o.desce(4).chao(8, 'soldado@4 moeda@3x3', 'entulho@4')
o.chao(12, 'ponto@3 cristal:1@6 cristal@8 memoria:3@10.4,7.6', 'coluna@5/h=6/quebrada=1 torre@10/w=3/h=9/falha=.4').tab((5, 2.6), (9.8, 4.4), (10.2, 6.6))
o.arena(31, 'reivazio', 15, plats=(('tabua', 5, 2.6), ('tabua', 11, 4.4), ('tabua', 20, 4.4), ('tabua', 26, 2.6), ('tabua', 15.5, 6.6), ('tabua', 6, 7.2), ('tabua', 25, 7.2)), d='arvorec@15.5/h=13 torre@3/w=3/h=8/falha=.4 torre@28/w=3/h=8/falha=.4')
o.saida(14, 'moeda@4x3', 'arvorec@7/h=6 casa@11/w=4/h=3')
o.enfeita([(3, 'entulho'), (3, 'estandarte/h=2.8'), (2, 'cranio'), (2, 'coluna/h=4.6/quebrada=1')], (3.6, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
