# Gera lojas/produtos.md a partir do próprio jogo, para o que se cadastra na Google Play e na App Store ser o que está na loja.
#   GODOT=/caminho/godot python3 lojas/produtos.py
import json, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.environ.get('GODOT', 'godot')
s = subprocess.run([G, '--headless', '--path', R + '/godot', '-s', 'ferramentas/loja/produtos.gd'], capture_output=True, text=True, timeout=90).stdout
L = json.loads([l for l in s.split('\n') if l.startswith('PRODUTOS ')][0][9:]); num = lambda p: float(p[3:].replace(',', '.')); rs = lambda v: ('R$ %.2f' % v).replace('.', ',')
# sugestão para fora do Brasil; a loja converte para as outras moedas
US = {1.9: 0.49, 2.9: 0.99, 3.9: 0.99, 4.9: 0.99, 6.9: 1.99, 9.9: 1.99, 14.9: 2.99, 17.9: 3.99, 24.9: 4.99}
TIPO = [('passe', 'Passe do Cisma (um por temporada de 30 dias)'), ('pacote', 'Pacotes'), ('skin', 'Skins do Kravenox'), ('traje', 'Trajes da família'), ('mascote', 'Mascotes'), ('caminho', 'Caminhos'), ('aura', 'Auras'), ('moldura', 'Molduras'), ('conforto', 'Conforto')]
br = lambda d: '/'.join(reversed(d.split('-'))) if d else 'desde sempre'
o = ['# Tudo o que o jogo vende', '', '> Gerado por `lojas/produtos.py` a partir do jogo. Não edite à mão: mude em `godot/scripts/jogo.gd` (`LOJA_ITENS`, `TEMPORADAS`) e rode de novo.', '',
     'Todos são produtos **que se compram uma vez** (na Apple, *Non-Consumable*; na Play, *produto único*): ficam para sempre e voltam pelo botão',
     '**Restaurar compras**. O **produto** é o código que se digita no cadastro, igual nas duas lojas. **Nada aqui deixa o Kravenox mais forte.**', '',
     '**O que foi da trilha paga de uma temporada volta avulso 90 dias depois dela** (e a skin da trilha grátis passa a sair nos baús, de graça).', '',
     '"Fica com você" é o preço menos os 15% da loja, **antes de imposto**. O preço em dólar é só uma sugestão.', '']
for t, nome in TIPO:
    l = [p for p in L if p['tipo'] == t and not (t == 'passe' and p['id'].endswith('_t1'))]
    if not l: continue
    o += ['## ' + nome, '', '| Produto | Nome (pt / en) | Descrição (pt / en) | Preço | US$ | Fica com você | Aparece em |', '|---|---|---|---|---|---|---|']
    for p in sorted(l, key=lambda p: (p.get('desde', ''), -num(p['preco']))):
        v = num(p['preco']); ex = ''.join('<br>**Vem com:** ' + ', '.join(p['tem']) for _ in [0] if p['tem']); q = br(p['desde']) + (' a ' + br(p['ate']) if p.get('ate') else '')
        o.append('| `%s` | %s<br>%s | %s<br>%s%s | %s | %.2f | %s | %s |' % (p['id'], p['nome_pt'] + (' (' + p['temporada'].split(' · ')[1] + ')' if p.get('temporada') else ''), p['nome_en'], p['desc_pt'][0].upper() + p['desc_pt'][1:], p['desc_en'][0].upper() + p['desc_en'][1:], ex, p['preco'], US[round(v, 1)], rs(v * .85), q))
    o.append('')
o += ['## Calendário: o que a loja mostra sozinha, sem precisar de versão nova', '', '| Dia | Chega |', '|---|---|']; dias = {}
for p in L:
    if p['desde'] and not p['id'].endswith('_t1'): dias.setdefault(p['desde'], []).append(p['nome_pt'] + (' (de volta)' if p['volta'] else ''))
for d in sorted(dias): o.append('| %s | %s |' % (br(d), ', '.join(dias[d])))
fim = max(p['ate'] for p in L if p.get('ate')); o += ['', 'A última temporada escrita termina em **%s**. Depois dela o Passe continua só com a trilha grátis, até entrar uma temporada nova.' % br(fim), '']
open(R + '/lojas/produtos.md', 'w').write('\n'.join(o)); print(len(L), 'produtos; última temporada até', br(fim))
