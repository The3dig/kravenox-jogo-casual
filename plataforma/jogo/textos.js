'use strict';
// Kravenox Plataforma · as palavras: formas, fases e loja. O texto das fases é do livro (Reino Quebrado, Livro I).
const VERSAO = '2026-12-26 · prévia 1';
// as formas são as primeiras das dez do kit (folha do Rone); cada uma traz um poder
const FORMAS = ['Despertar Frágil', 'Essência Retornando', 'Espinhos Aflorados', 'Sede de Poder', 'Corrupção Crescente'], FORMA_N = ['Primeira forma', 'Segunda forma', 'Terceira forma', 'Quarta forma', 'Quinta forma'];
const PODERES = { 1: ['Garras na pedra', 'Encoste na parede e pule'] }, FORMAS_PRONTAS = 1;      // até que forma já existe a folha de figuras
const FASES = {
  1: { nome: 'Abismo Carmesim', cap: 1, forma: 1, musica: 'abismo', nevoa: [.020, .007, .012], breve: 'Próximo lugar: Vila Sem Nome (em construção)', depois: 'A vila parecia morta, mas Kravenox sabia que lugares verdadeiramente mortos não guardavam luz.',
    abre: [['n', 'Nas profundezas do Abismo Carmesim, um cristal negro pulsava. Devagar.'], ['n', 'Então rachou. Uma linha vermelha atravessou sua superfície, depois outra.'], ['n', 'Do interior, uma silhueta espinhosa caiu de joelhos.'], ['K', 'A Essência... ainda vive...'], ['K', 'Ainda está fraca. É hora de terminar o que comecei.'], ['n', 'Pequenas criaturas saíam das rachaduras do chão.']],
    mem: ['Quando sua mão tocou o chão, espinhos negros brotaram entre os dedos e penetraram a pedra.', 'Uma floresta. Uma torre. Uma voz. Thornox.', 'Numa das paredes, duas marcas: dois espinhos entrelaçados.'] }
};
// a loja fica com a mulher das raízes (cap. 2). Cada preço é um nível
const LOJA = [
  { id: 'vigor', ic: 'ic_vigor', nome: 'Vigor', diz: '+20 de vitalidade máxima', preco: [30, 50, 70] }, { id: 'garra', ic: 'ic_garra', nome: 'Garras afiadas', diz: 'O golpe fere mais', preco: [40, 75] }, { id: 'casca', ic: 'ic_casca', nome: 'Casca de espinhos', diz: 'Você apanha menos', preco: [45, 80] },
  { id: 'passo', ic: 'ic_passo', nome: 'Passo sombrio', diz: 'Pula mais alto e corre mais', preco: [35] }, { id: 'lamina', ic: 'ic_lamina', nome: 'Lâmina de sombra', diz: 'Já começa com ela na mão', preco: [50] }
];
const VENDEDORA = { chega: 'Você demorou.', compra: ['Leve. Vai precisar.', 'Isso já foi de alguém.', 'As raízes não cobram barato.'], pobre: 'Ainda falta moeda. Volte com mais.' };
