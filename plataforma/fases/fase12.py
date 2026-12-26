# Fase 12 · Fortaleza dos Guardiões (livro, cap. 21 e 22): torres negras de luz azul, feixes por toda parte, selos que abrem as portas, as imagens do passado e o homem que Kravenox seria.
from obra import *
o = Obra(12, 'Fortaleza dos Guardiões', 304, 48, '21 e 22', z=14)
o.poe(0, 0, 1, 47); o.x = 2; o.fundo = 13
o.chao(18, 'inicio@3.5 moeda@7x3 soldado@14', 'torre@3/w=3/h=9 estandarte@8/h=3 torre@15/w=3.4/h=10'); o.chao(12, 'moeda@4x2 moeda@9x2', 'coluna@2/h=6 coluna@10/h=6', t=8).feixe(3.5, 7.8, 0, -7.8, 2.6, 1.1); o.feixe(8.4, 7.8, 0, -7.8, 2.6, 1.1, 1.3)
o.chao(14, 'soldado@9 sentinela@5 cristal@12.4', 'estandarte@4/h=3 estandarte@10/h=3', t=8).olho(13.6, 5.4, 2.4)
# a sala dos três andares: um selo em cada um
o.chao(26, 'ponto@2.4 sentinela@12 esfera@19 moeda@6,3.8x2 moeda@16,6.4x3 moeda@7,9x3 servo@14,10', 'coluna@4/h=12 coluna@13/h=12 coluna@22/h=12', t=15)
b = o.x0; z = o.z; o.poe(b + 4, z + 4, b + 18, z + 4); o.poe(b + 9, z + 9, b + 25, z + 9); o.tab((21, 2.4), (2, 6.6), (6, 8.2)); o.sentinelas = None; o.coisas('soldado@11,5 sentinela@18,10 memoria:1@23.4,10'); o.selo(23.6, .1, 1); o.selo(5.4, 5.1, 1); o.selo(12, 10.1, 1); o.feixe(9, 9, 0, -4, 2.4, 1.0); o.feixe(15, 14.8, 0, -4.8, 2.4, 1.0, 1.2); o.feixe(20, 14.8, 0, -4.8, 2.4, 1.0)
o.chao(5, '', t=5).porta(0, 1, 3)
# o corredor das imagens
o.chao(24, 'ponto@2.4 encontro:imagem@12 moeda@19x3', 'arco@5/h=6 estatua@12/h=3 arco@19/h=6', t=10)
# elevador de luz: lousas entre feixes atravessados
o.chamine(11, 20, 'moeda@2.4,4 moeda@8.4,8 moeda@2.4,12 moeda@8.4,16'); o.x0 -= 11; o.tab((13.4, 2.6), (19.4, 5.0)); o.lousa(16.4, 7.4, 3.2, 0, .9); o.tab((13.2, 9.8), (19.4, 12.2)); o.lousa(16.4, 14.4, 3.2, 0, 1.1); o.tab((13.2, 16.6), (19.4, 18.4))
o.feixe(11.1, 6.2, 10.8, 0, 3.0, .9); o.feixe(21.9, 11.0, -10.8, 0, 3.0, .9, 1.5); o.feixe(11.1, 15.6, 10.8, 0, 3.0, .9, .7); o.x0 += 11
o.chao(12, 'ponto@2.4 soldado@7 cristal:1@10', 'estandarte@5/h=3', t=9); o.fosso(20, 'moeda@4,2.4x3 moeda@10,3.6x3 moeda@16,2.4x3 fragmento@10,6', t=12).lousa(3.4, 0, 0, 1.4, 1.0).lousa(10, 1.2, 2.2, 0, .9).lousa(16.6, 0, 0, 1.4, 1.0); o.feixe(6.7, 11.8, 0, -13, 2.6, .9); o.feixe(13.4, 11.8, 0, -13, 2.6, .9, 1.3); o.olho(10, 11.2, 2.6)
o.chao(24, 'cristal@22', 'coluna@4/h=8 coluna@12/h=8 coluna@20/h=8', t=12).cerco(2, 19, 'sentinela*2 esfera*2, soldado*2 servo, arauto servo*2').tab((7, 2.6), (16, 2.6), (11.5, 5.0))
o.desce(3).chao(8, 'esfera@5', 'estandarte@4/h=3', t=9); o.pontas(6, 'moeda@3,3x3', t=9); o.feixe(3, 8.8, 0, -8.8, 2.4, 1.0); o.chao(9, 'soldado@5 ovo:lamina@7.6', 'coluna@3/h=6', t=9).nicho(o.z - 6, 7, 3, 'memoria:2@5 moeda@3x2') if 0 else o.chao(9, 'soldado@5 ovo:lamina@7.6', 'coluna@3/h=6', t=9)
o.buraco(6, 11, 'moeda@3,9 moeda@3,6 moeda@3,3'); o.feixe(.1, 7.6, 5.8, 0, 2.4, .9); o.feixe(5.9, 3.8, -5.8, 0, 2.4, .9, 1.2); o.poe(o.x0 - 8, o.z, o.x0 - 1, o.z + 2, '.'); o.rachada(-1, 3); o.e('memoria', o.x0 - 6, o.z, n=2); o.e('cristal', o.x0 - 3.6, o.z)
o.chao(12, 'sentinela@5 sentinela@9 ponto@2', 'estandarte@4/h=3 estandarte@9/h=3', t=8); o.chao(8, 'memoria:3@6.6,5.2 cristal@3', 'coluna@4/h=6', t=9).tab((3.4, 2.6), (6.4, 4.6))
o.arena(28, 'kfuturo', 14, plats=(('tabua', 5, 2.6), ('tabua', 14, 4.8), ('tabua', 23, 2.6), ('tabua', 9.4, 7.4), ('tabua', 18.6, 7.4)), d='trono@14/h=6 coluna@3/h=10 coluna@9/h=10 coluna@19/h=10 coluna@25/h=10')
o.saida(14, 'moeda@4x3', 'coluna@6/h=5/quebrada=1 entulho@9')
o.enfeita([(3, 'estandarte/h=2.6'), (3, 'coluna/h=5'), (2, 'entulho'), (1, 'cristalzao/h=2.4')], (3.5, 7)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
