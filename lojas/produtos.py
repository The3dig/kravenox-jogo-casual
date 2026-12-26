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
# A App Store pede nome de até 30 letras e descrição de até 45 (a Google Play aceita 55 e 200). Aqui, a versão curta de cada um: (pt, en)
CURTA = {
    'passe_l': ('Trilha paga, skin lendária e um enfeite extra', 'Paid track, legendary skin, extra cosmetic'), 'passe': ('Skins, auras e enfeites da temporada, e o 4×', "The season's skins, auras, cosmetics and 4×"),
    'elementos': ('Quatro skins: Gelo, Ouro, Vazio e Brasa', 'Four skins: Ice, Gold, Void and Ember'), 'apoiador': ('Skin Coroa Rubra, aura, eco, moldura e selo', 'Crimson Crown skin, aura, echo, frame, badge'),
    'boasvindas': ('Uma skin, um mascote e uma aura', 'A skin, a pet and an aura'), 'familia': ('Um traje para cada um dos cinco companheiros', 'An outfit for each of the five companions'),
    'skin_gelo': ('Gelo de verdade, com cristais nos ombros', 'Real ice, with crystals on his shoulders'), 'skin_ouro': ('Ouro maciço, martelado e polido, com rubis', 'Solid hammered gold, set with rubies'),
    'skin_sombrio': ('Pedra negra rachada de luz roxa', 'Black stone cracked with violet light'), 'skin_brasa': ('Carvão aceso, com fogo nas rachaduras', 'Burning coal, with fire deep in the cracks'),
    'skin_espinhos': ('Armadura negra em brasa e coroa de espinhos', 'Smoldering black armor, a crown of thorns'), 'skin_futuro': ('Mais velho, mais ferido, com outra armadura', 'Older, more wounded, in unknown armor'),
    'skin_ossos': ('Armadura e coroa de ossos de mundos mortos', 'Armor and crown of bones from dead worlds'), 'skin_silencio': ('Todo feito de escuro, virando fumaça', 'Made entirely of darkness, fading to smoke'),
    'skin_rubro': ('Laca vermelha com escamas em fio de ouro', 'Red lacquer with scales traced in gold'), 'skin_obsidiana': ('Vidro de vulcão, com o fio roxo e azul', 'Volcanic glass with violet and blue edges'),
    'skin_aurora': ('Noite gelada com a aurora pelo corpo', 'A frozen night, aurora across his body'), 'skin_magma': ('Rocha escura boiando em lava', 'Dark rock floating on lava'),
    'skin_essencia': ('Lapidado num só cristal de Essência', 'Cut from a single Essence crystal'), 'skin_galaxia': ('Um céu cheio de estrelas dentro dele', 'A sky full of stars inside him'),
    'skin_tinta': ('Tinta fresca escorrendo pelo corpo', 'Fresh ink dripping down his body'), 'skin_runas': ('Pedra escura com letras antigas acesas', 'Dark stone with glowing ancient letters'),
    'skin_vitral': ('Vidro colorido, com uma rosácea no peito', 'Stained glass, a rose window on his chest'), 'skin_reiouro': ('Armadura, capa e coroa do Primeiro Rei', "The First King's armor, cape and crown"),
    'skin_reibranco': ('Armadura branca e uma coroa de luz fria', 'White armor and a crown of cold light'), 'skin_reiasas': ('Armadura de corvo e asas negras', 'Raven armor and black wings'),
    'traje_thornox_ausencia': ('Olhos brancos e roupa negra', 'White eyes and black robes'), 'traje_seraphyne_carmesim': ('Armadura e capa da cor do Abismo Carmesim', 'Armor and cape in Crimson Abyss red'),
    'traje_erya_outono': ('O vestido e as portas em tons de folha seca', 'Dress and doors in fallen-leaf tones'), 'traje_lyra_ouro': ('Vestido de ouro velho e cristais de âmbar', 'A dress of old gold and amber crystals'),
    'traje_mae_noite': ('Vestido de céu escuro, com estrelas em volta', 'A dress of dark sky, stars around her'), 'traje_thornox_ossos': ('Armadura negra e a coroa de ossos', 'Black armor and the crown of bones'),
    'mascote_chama': ('A chama da última cidade, numa lanterna', "The last city's flame, in a lantern"), 'mascote_mundinho': ('Um mundo inteiro, do tamanho de uma maçã', 'A whole world, the size of an apple'),
    'mascote_semente': ('A semente que Azul plantou, já brotando', 'The seed Azul planted, already sprouting'), 'mascote_livrovazio': ('O livro do Primeiro Leitor, que voa', "The First Reader's book, which can fly"),
    'mascote_corvo': ('Um corvo de olhos claros, que nunca pousa', 'A pale-eyed raven that never lands'), 'caminho_ouro': ('Barras de ouro lavradas, com rubis', 'Engraved gold bars, with rubies'),
    'caminho_essencia': ('Pedra negra com a Essência por dentro', 'Black stone with the Essence inside'), 'caminho_estrelas': ('Um pedaço de céu polido como vidro', 'A piece of sky polished like glass'),
    'caminho_ossos': ('O chão do último mundo', 'The floor of the last world'), 'aura_gelo': ('Floco de neve no chão, cristais e neve', 'A snowflake circle, crystals and snow'),
    'aura_ouro': ('Círculo de ouro, pontas e moedas no ar', 'Golden circle, spikes and floating coins'), 'aura_vazio': ('Redemoinho do Vazio e chamas escuras', 'A whirl of the Void and dark flames'),
    'aura_cisma': ('Chão rachado em magenta e cacos do Cisma', 'Cracked magenta ground, Schism shards'), 'aura_aurora': ('Cortinas de aurora dançando em volta dele', 'Curtains of aurora dancing around him'),
    'aura_magma': ('Anel de rocha em brasa, faíscas e fogo', 'A ring of glowing rock, sparks and fire'), 'aura_estrelas': ('Constelação no chão e estrelas em órbita', 'A constellation and orbiting stars'),
    'aura_tinta': ('Tinta viva que sobe do chão em gotas', 'Living ink rising from the ground'), 'aura_runas': ('Círculo de runas e pedras acesas', 'A circle of runes and glowing stones'),
    'aura_corte': ('Círculo de coroa, safiras e pontas de ouro', 'A crown circle, sapphires, golden spikes'), 'moldura_brasa': ('Borda de rocha em brasa nos poderes', 'A glowing rock frame for your powers'),
    'moldura_cisma': ('Borda rachada, com cristais do Cisma', 'A cracked frame, with Schism crystals'), 'moldura_estrelas': ('Borda de céu, com estrelas nos cantos', 'A night-sky frame, stars in the corners'),
    'moldura_vitral': ('Borda de vitral colorido nos poderes', 'A stained glass frame for your powers'), 'moldura_corte': ('Borda de prata, com safiras', 'A silver frame, with sapphires'),
    'vel4': ('O botão de velocidade ganha o 4×', 'The speed button gains 4×')}
o += ['', '## Para a App Store: nome de até 30 letras e descrição de até 45', '', '> A ajuda da Apple diz 30 e 45; se o formulário aceitar mais (35 e 55), estes textos continuam servindo.', '', '| Produto | Nome pt | Descrição pt | Nome en | Descrição en |', '|---|---|---|---|---|']; mau = []
for p in L:
    if p['id'].endswith('_t1'): continue
    k = p['id'].removeprefix('kx_'); k = k[:-3] if k[-3:-1] == '_t' and k.startswith('passe') else k; c = CURTA.get(k)
    if not c: mau.append(p['id'] + ' sem texto curto'); continue
    mau += ['%s: %s (%d)' % (p['id'], x, len(x)) for x, m in ((p['nome_pt'], 30), (p['nome_en'], 30), (c[0], 45), (c[1], 45)) if len(x) > m]; o.append('| `%s` | %s | %s | %s | %s |' % (p['id'], p['nome_pt'], c[0], p['nome_en'], c[1]))
print('textos curtos: ' + ('todos cabem' if not mau else 'ERRO ' + '; '.join(mau)))
fim = max(p['ate'] for p in L if p.get('ate')); o += ['', 'A última temporada escrita termina em **%s**. Depois dela o Passe continua só com a trilha grátis, até entrar uma temporada nova.' % br(fim), '']
open(R + '/lojas/produtos.md', 'w').write('\n'.join(o)); print(len(L), 'produtos; última temporada até', br(fim))
