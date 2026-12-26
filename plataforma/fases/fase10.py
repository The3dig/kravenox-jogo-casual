# Fase 10 · Coração do Primeiro (livro, cap. 17 a 19): a passagem debaixo de Valdora, as luzes que se apagam, Seraphyne que muda de lado, e um lugar vivo: o chão existe só em metade das batidas do coração.
from obra import *
o = Obra(10, 'Coração do Primeiro', 304, 48, '17 a 19', z=32)
o.poe(0, 0, 1, 47); o.x = 2
o.chao(18, 'inicio@3.5 moeda@7x3 raiz@14', 'coluna@2/h=5 arco@8/h=5.6 coluna@14/h=5', t=8); x0 = o.x
# quem observava apaga as luzes
o.chao(16, 'encontro:sombra@6 moeda@11x2', 'coluna@4/h=5 coluna@12/h=5/quebrada=1', t=8); x1 = o.x; o.desce(2).chao(12, 'verme@5 eco@8,3 cristal@10', 'raizona@4/l=3', t=8); o.pontas(3, 'moeda@1.5,2.4x2', t=9); o.chao(9, 'raiz@4 raiz@7', 'cranio@5', t=9); o.buraco(6, 8, 'moeda@1.5,7 moeda@4.5,4 moeda@1.5,2').tab((4.5, 3.2)); o.chao(14, 'soldado@7 fragmento@10,4 memoria:1@1.6,5.4', 'costelas@5/l=3/h=2 raizona@10/l=3', t=9).tab((4, 2.6), (1.6, 4.8)); o.escuro(x1, o.x, 0, 60, .95)
# as primeiras batidas
o.chao(9, 'ponto@2.4 cristal@6', 'costelas@5/l=3/h=2', t=10).aviso(3, 0); o.fosso(18, 'moeda@2.4,1.8 moeda@6.8,2.6 moeda@11.2,2.0 moeda@15.6,1.8', t=13).pulso((2.4, .4, 0), (6.8, 1.2, 1), (11.2, .6, 0), (15.6, .4, 1))
o.chao(26, 'ponto@2.4 encontro:seraphyne@17 moeda@6x3', 'cristalzao@4/h=4 costelas@10/l=4/h=3 cristalzao@21/h=5', t=13).cerco(3, 11, 'raiz*2 fragmento, arauto') if 0 else o.chao(30, 'ponto@2.4 encontro:seraphyne@23 moeda@6x3 cristal@28', 'cristalzao@4/h=4 costelas@11/l=4/h=3 cristalzao@26/h=5', t=13).cerco(3, 15, 'raiz*2 fragmento, arauto').tab((10.5, 2.6))
# a artéria: subir no compasso
o.chamine(10, 18, 'moeda@2.4,3.8 moeda@7.4,6.4 moeda@2.4,9 moeda@7.4,11.6 moeda@2.4,14.2 moeda@7.4,16.8 servo@5,8').pulso((2.4, 2.6, 0), (7.4, 5.2, 1), (2.4, 7.8, 0), (7.4, 10.4, 1), (2.4, 13.0, 0), (7.4, 15.6, 1))
o.chao(12, 'ponto@2.4 soldado@8 ovo:cristal@10.6', 'cristalzao@5/h=3.4', t=10); o.pontas(8, 'moeda@4,3.4x3', t=10).pulso((2, 1.6, 0), (6, 1.6, 1)); o.chao(8, 'raiz@4', 'raizona@4/l=3', t=10)
# a câmara das artérias: o caminho pelo alto guarda a memória
o.fosso(30, 'moeda@3,2 moeda@8,3 moeda@13,2.4 moeda@18,3.4 moeda@23,2.4 moeda@27.6,2 servo@10,6 servo@21,6 memoria:2@18,7.8 moeda@13,6.8 moeda@23,6.8', t=15).pulso((3, .6, 0), (8, 1.8, 1), (13, 1.0, 0), (18, 2.2, 1), (23, 1.0, 0), (27.4, .6, 1), (13.6, 4.4, 1), (18, 6.6, 0), (22.4, 4.4, 1)); o.labareda(10.6, -11, 11.4, 3.2, .9); o.labareda(20.6, -11, 11.4, 3.2, .9, 1.6)
o.chao(9, 'soldado@5 cristal:1@7.6', 'costelas@4/l=3/h=2.4', t=11); o.desce(3).chao(7, 'raiz@4', 'cranio@5', t=10); o.desce(3).chao(9, 'ponto@6 moeda@3x2', 'cristalzao@4/h=3', t=10)
o.poe(o.x0 - 8, o.z, o.x0 - 1, o.z + 2, '.'); o.rachada(-1, 3); o.e('memoria', o.x0 - 6, o.z, n=3); o.e('moeda', o.x0 - 3.4, o.z + 1.2, n=2)
o.arena(28, 'caos', 14, plats=(('tabua', 4.5, 2.6), ('tabua', 14, 4.8), ('tabua', 23.5, 2.6), ('tabua', 9, 7.4), ('tabua', 19, 7.4)), d='costelas@4/l=4/h=4 cristalzao@14/h=7 costelas@24/l=4/h=4 cristalzao@8.6/h=4 cristalzao@20/h=4')
o.saida(14, 'moeda@4x3', 'cristalzao@6/h=3 costelas@10/l=3/h=2')
o.enfeita([(3, 'raizona/l=2'), (3, 'costelas/l=2.6/h=1.6'), (2, 'cristalzao/h=2.6'), (1, 'cranio')], (3.2, 6)); o.fim()
if __name__ == '__main__': o.mostra(); print(o.x, len(o.E), len(o.D))
