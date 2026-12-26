# Fase 5 · Câmara dos Cristais (livro, cap. 6 e 7): caíram os dois. Feixes que acendem e apagam, selos que os desligam, o Arauto, os últimos sobreviventes do Cisma e a Coisa que Dormia.
from obra import *
o = Obra(5, 'Câmara dos Cristais', 304, 42, '6 e 7', z=12)
o.poe(0, 0, 1, 41); o.x = 2
o.chao(16, 'inicio@4 moeda@8x3 fragmento@13,3', 'entulho@3 entulho@7 cristalzao@10/h=3.0 coluna@2/h=3/quebrada=1', t=13).aviso(9, 0)
# o corredor dos feixes
o.chao(17, 'moeda@4.5 moeda@9 moeda@13.4', 'cristalzao@2/h=2.6 cristalzao@15/h=3.4', t=6).feixe(3, 5.8, 0, -5.8, 2.6, 1.2); o.feixe(7.5, 5.8, 0, -5.8, 2.6, 1.2, 1.3); o.feixe(12, 5.8, 0, -5.8, 2.2, 1.2, .5)
o.sobe(2).chao(10, 'esfera@6 cristal@3', 'cristalzao@7/h=3', t=8); o.pontas(4, 'moeda@2,2.6x3~', t=9); o.chao(8, 'soldado@4 ovo:lamina@6.6', t=9)
# o poço que sobe, com feixes atravessados
o.chamine(5, 14, 'moeda@2.5,3 moeda@2.5,6.6 moeda@2.5,10.4'); o.tab((1.5, 2.6), (3.5, 5.2), (1.5, 7.8), (3.5, 10.4)); o.x0 -= 5; o.feixe(5.1, 4.8, 4.8, 0, 2.4, 1.0); o.feixe(9.9, 8.6, -4.8, 0, 2.4, 1.0, 1.1); o.feixe(5.1, 12, 4.8, 0, 2.4, 1.0, .4); o.x0 += 5
o.chao(13, 'ponto@2.4 fragmento@7,3 moeda@6x3 memoria:1@11.4,5.6', 'cristalzao@5/h=3.2 cristalzao@10/h=2.4', t=11); o.tab((8, 2.6), (11, 4.8))
# dois selos desligam a grade de luz
o.desce(3).chao(20, 'esfera@7 esfera@14', 'cristalzao@4/h=4 cristalzao@12/h=3', t=14).tab((3.4, 2.6), (6.4, 5.0), (10, 7.2), (14, 5.2)).selo(10, 7.7, 1).selo(16.6, .2, 1); o.feixe(18.6, 13.6, 0, -13.6, 9, 8.9, 0, 1); o.feixe(19.4, 13.6, 0, -13.6, 9, 8.9, 0, 1); o.olho(19.6, 9, 2.6)
# o Arauto
o.chao(26, 'ponto@2.4 encontro:arauto@13 cristal@24', 'coluna@4/h=7 cristalzao@9/h=4 cristalzao@18/h=4 coluna@23/h=7', t=13).tab((8, 2.6), (18, 2.6), (13, 4.8)).cerco(4, 19, 'arauto, arauto fragmento*2')
o.fosso(18, 'moeda@4,3x3 moeda@13,3.4x3 fragmento@9,5', t=13).lousa(3, 0, 1.4, 0, .9).lousa(8.6, 1.0, 0, 1.4, 1.0).lousa(14.2, 0, 1.4, 0, .9); o.feixe(5.8, 12.6, 0, -13, 3.0, 1.0); o.feixe(11.6, 12.6, 0, -13, 3.0, 1.0, 1.5)
# os últimos sobreviventes do Cisma, dentro dos cristais; e Lira, coberta de luz
o.chao(28, 'ponto@2.4 encontro:lira@16 memoria:2@26,6.4 moeda@6x3', 'cristalzao@3.6/h=4.6 cristalzao@8/h=3.6 cristalzao@12/h=5 cristalzao@20/h=4.6 cristalzao@24.4/h=3.6', t=13); o.tab((21, 2.6), (24.4, 4.8))
o.sobe(2).chao(9, 'soldado@5', 'cristalzao@7/h=3', t=10); o.pontas(5, 'moeda@2.5,2.6x3~', t=10); o.chao(11, 'soldado@5 ovo:cristal@9', 'cristalzao@3/h=3.4', t=10); o.olho(5.5, 9.2, 2.4)
# desce pela fenda
o.buraco(6, 13, 'moeda@1,11 moeda@5,8 moeda@1,5'); o.feixe(.1, 9.4, 5.8, 0, 2.2, .9); o.feixe(5.9, 5.0, -5.8, 0, 2.2, .9, 1.1)
o.chao(10, 'eco@5,3 fragmento@7,4 cristal:1@8', 'cristalzao@4/h=3.6', t=8).nicho(o.z - 5, 1, 3) if 0 else o.chao(10, 'fragmento@6,4 cristal:1@8', 'cristalzao@4/h=3.6', t=8)
o.poe(o.x0 - 13, o.z, o.x0 - 7, o.z + 2, '.'); o.rachada(-7, 3); o.e('memoria', o.x0 - 11.4, o.z, n=3); o.e('cristal', o.x0 - 9, o.z)
o.chao(8, 'ponto@3 moeda@5.5x2', 'cristalzao@6/h=2.6', t=8)
o.arena(28, 'coisa', 14, plats=(('tabua', 4.5, 2.6), ('tabua', 9.5, 5.0), ('tabua', 18.5, 5.0), ('tabua', 23.5, 2.6)), d='cristalzao@2.6/h=5 cristalzao@8/h=3.6 cristalzao@14/h=6 cristalzao@20/h=3.6 cristalzao@25.6/h=5')
o.saida(14, 'moeda@4x3', 'cristalzao@6/h=3 entulho@10')
o.enfeita([(4, 'cristalzao/h=2.8'), (3, 'entulho'), (1, 'coluna/h=3.4/quebrada=1'), (1, 'cranio')], (3.0, 6)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
