# Fase 9 · Valdora (livro, cap. 14 a 16): a cidade em chamas, os telhados, a praça com a estátua do pai, a escada que se abre, a porta das três marcas, o pai acorrentado e Seraphyne.
from obra import *
o = Obra(9, 'Valdora', 304, 46, '14 a 16', z=20)
o.poe(0, 0, 1, 45); o.x = 2
o.chao(20, 'inicio@3.5 moeda@7x3 sentinela@14 encontro:homem@9.5', 'cerca@2/l=3 casa@14/w=4/h=3/luz=0 estandarte@19/h=3').aviso(12, 0); o.fosso(4, 'moeda@2,2.4x3~')
# os portões e a rua em chamas
o.chao(24, 'sentinela@8 sentinela@19 esfera@15 moeda@5.4,3.8x2 moeda@13,6.4x3 cristal@22', 'torre@2/w=3.4/h=9 casa@8.6/w=5/h=4.4 casa@15.6/w=4.6/h=3.2 estandarte@20/h=3 torre@22.6/w=3/h=8').tab((5.4, 2.6), (9, 4.8), (13, 5.4), (17, 4.0)); o.labareda(11.6, 0, 3.4, 3.0, 1.3); o.labareda(18, 0, 3.4, 3.0, 1.3, 1.5)
o.fosso(17, 'moeda@4,3x3 moeda@12.4,3.4x3 servo@9,5').lajes(1, 0, 3).tab((6.4, 1.2)).pedra(8.6, 1, 2, 2).tab((12.4, 1.6)).lajes(14.4, 0, 2); o.labareda(5, -17, 19, 3.4, 1.0); o.labareda(11, -17, 19.5, 3.4, 1.0, 1.7)
o.chao(9, 'ponto@2.4 soldado@6', 'casa@5/w=5/h=3.4'); o.sobe(3).chao(10, 'sentinela@5 ovo:lamina@8', 'casa@4.6/w=5/h=3 estandarte@8.6/h=3'); o.sobe(2).chao(8, 'esfera@4 moeda@4,2x2', 'torre@4/w=3/h=7')
# a chuva de cacos do Vazio sobre os telhados
o.fosso(9, 'moeda@4.5,2.6x4~').tab((4.5, 1.0)); o.chao(18, 'sentinela@6 sentinela@13 memoria:1@16.6,7.6 moeda@4,3.8x2 moeda@10,6.4x2', 'casa@4/w=5/h=3.4 casa@11/w=5/h=4.4 campanario@16.4/h=6').tab((4, 2.6), (8, 4.8), (12.4, 5.2), (16.4, 6.8)).pedras(1, 34, 13, 1.1); o.desce(2).chao(9, 'soldado@5', 'casa@5/w=5/h=3'); o.pontas(3, 'moeda@1.5,2.4x2'); o.chao(6, 'cristal@3', 'estandarte@4/h=3')
# a praça: cerco em volta da estátua do pai
o.desce(3).chao(28, 'ponto@2.4 encontro:estatua@21', 'casa@4/w=5/h=3.6 lampiao@8 pai@15/h=4.4 lampiao@22 casa@25/w=4.6/h=4').cerco(4, 21, 'sentinela*3, esfera*2 servo*2, soldado sentinela*2').tab((8, 2.6), (22, 2.6), (15, 5.4))
# a escadaria sob a estátua
o.chao(3); o.buraco(6, 9, 'moeda@1.4,8 moeda@4.6,6 moeda@1.4,4 moeda@4.6,2').tab((1.4, 6.4), (4.6, 4.0)); o.chao(12, 'raiz@5 fragmento@8,4', 'coluna@3/h=5 estandarte@8/h=3', t=7, cume=o.z + 14).olho(11.6, 5.4, 2.6)
o.poe(o.x0 - 12, o.z, o.x0 - 7, o.z + 2, '.'); o.rachada(-7, 3); o.e('memoria', o.x0 - 10.6, o.z, n=2); o.e('moeda', o.x0 - 8.8, o.z + 1.2, n=2)
o.fosso(13, 'moeda@6.5,3x5', t=9, cume=o.z + 14).lousa(3, 0, 0, 1.2, 1.0).lousa(9.6, .6, 0, 1.4, .8); o.labareda(6.4, -7, 9.6, 2.8, 1.0); o.chao(10, 'soldado@6 ponto@2', 'coluna@4/h=6', t=9, cume=o.z + 14)
# a porta das três marcas
o.chao(18, 'moeda@4,1.2x2 cristal:1@14.6', 'coluna@3/h=8 estandarte@7/h=3 coluna@11/h=8 estandarte@15/h=3', t=12).tab((4, 2.6), (8.6, 4.8), (13.4, 7.0), (5, 7.4)).selo(1.4, .1, 1).selo(5, 7.9, 1).selo(13.4, 7.5, 1); o.olho(9, 11.4, 2.6); o.chao(4, '', t=5).porta(0, 1, 3)
o.chao(22, 'encontro:pai@13 memoria:3@20,5.2 moeda@6x3', 'coluna@3/h=8 trono@13/h=5 coluna@8/h=8 coluna@18/h=8', t=12).tab((17.6, 2.6), (20, 4.6)); o.chao(5, 'ponto@2.4', t=6)
o.arena(27, 'seraphyne2', 14, plats=(('tabua', 5, 2.6), ('tabua', 13.5, 4.8), ('tabua', 22, 2.6), ('tabua', 9, 7.4), ('tabua', 18, 7.4)), d='coluna@2/h=10 coluna@8/h=9/quebrada=1 trono@13.5/h=5 coluna@19/h=9/quebrada=1 coluna@25/h=10')
o.saida(14, 'moeda@4x3', 'entulho@4 coluna@8/h=5/quebrada=1')
o.enfeita([(3, 'entulho'), (2, 'cerca/l=3'), (2, 'estandarte/h=2.6'), (2, 'lampiao'), (1, 'casa/w=4/h=2.6/luz=0')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
