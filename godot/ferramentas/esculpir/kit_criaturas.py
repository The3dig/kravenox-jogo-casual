# Monta kravenox-jogar/kit-kravenox/criaturas: copia os .glb feitos com --glb (ver criatura_glb.py) e
# escreve o LEIA-ME.md com as medidas lidas de cada arquivo.   python3 kit_criaturas.py MODELOS SAIDA
# Com nomes no fim (kit_criaturas.py MODELOS SAIDA caos primeiro) só copia esses e mostra as linhas da tabela.
import json, os, struct, sys
import numpy as np
MOD, SAI = sys.argv[1:3]
RPG = 'nome do RPG do livro'
# arquivo, nome, papel, como anda no Quadros do Cisma, de onde veio
L = [
    ('larva', 'Larva da Essência', 'monstro', 'rasteja', 'Universo do Rone (`universo/inimigos`, repositório `kravenox`): "larvas grandes, cinza-arroxeadas, olhos roxos brilhando, boca cheia de dentes"'),
    ('esfera', 'Sentinela Esférica', 'monstro', 'flutua', 'Universo do Rone: o autômato redondo da arte da Cratera do Cisma (o nome é do jogo)'),
    ('verme', 'Verme de Dentes', 'monstro', 'avança mordendo', 'Universo do Rone: os vermes de dentes, que ainda não têm nome (este é provisório)'),
    ('sentinela', 'Sentinela do Vazio', 'monstro', 'marcha', 'Universo do Rone: "guerreiros de armadura negra rachada por veios roxos"'),
    ('raiz', 'Raiz Rastejante', 'monstro', 'rasteja', RPG[0].upper() + RPG[1:] + '; as raízes negras são do cap. 2'),
    ('eco', 'Eco Faminto', 'monstro', 'flutua', 'Nome do RPG do livro (lá ele "sussurra seu nome")'),
    ('fragmento', 'Fragmento Errante', 'monstro', 'flutua girando', 'Nome do RPG do livro'),
    ('soldado', 'Soldado de Pedra', 'monstro', 'marcha', 'RPG do Livro 2: "quatro braços, quatro armas"'),
    ('servo', 'Servo do Primeiro', 'monstro', 'voa', 'Livro I, cap. 21: "corpos alongados, asas de cristal, olhos vazios"; nome do RPG'),
    ('larvamae', 'Larva-Mãe', 'chefe', 'rasteja', 'Criada para o jogo: a larva do universo, enorme, com a ninhada nas costas'),
    ('semrosto', 'Sentinela sem Rosto', 'chefe', 'marcha', 'Criada para o jogo, a partir da Sentinela do Vazio'),
    ('coisa', 'A Coisa que Dormia', 'chefe', 'marcha', 'Livro I, cap. 7: "Era enorme, feita de pedra, sombra e raízes, e não tinha rosto — apenas uma abertura vertical"'),
    ('devorador', 'O Primeiro Devorador', 'chefe', 'voa', 'Livro I, cap. 30: "As asas cobriam o horizonte, o corpo parecia feito de matéria e sombra ao mesmo tempo, e os olhos eram mundos mortos"'),
    ('reivazio', 'O Rei do Vazio', 'chefe', 'flutua', 'Livro I, cap. 34: "a primeira coisa que existiu antes da criação"; "dois olhos brancos, sem pupilas"'),
    ('caos', 'Caos', 'chefe', 'flutua', 'Livro II, cap. 7: "um corpo de raízes e ossos, seis olhos no rosto e, no peito, uma marca que nenhum deles conhecia"; no cap. 8, cada olho mostra um mundo'),
    ('primeiro', 'O Primeiro Irmão', 'chefe', 'voa', 'Livro II, cap. 11: "humanoide, mas gigantesco, com quatro braços, seis asas e um rosto sem boca. No centro do peito havia um coração negro"'),
    ('gigante', 'O Gigante do Vazio', 'chefe', 'fica no fundo do cenário', 'Livro I, cap. 17: "seu corpo era tão imenso que parecia parte do próprio céu"'),
    ('gigante-punho', 'Punho do Gigante', 'peça', 'cai do alto', 'O golpe do Gigante no modo Colosso'),
]


def mede(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); lo, hi, t = np.full(3, 9e9), np.full(3, -9e9), 0
    for m in j['meshes']:
        for p in m['primitives']: a = j['accessors'][p['attributes']['POSITION']]; lo, hi = np.minimum(lo, a['min']), np.maximum(hi, a['max']); t += j['accessors'][p['indices']]['count'] // 3
    return hi - lo, lo, t, j.get('extensionsUsed', []), len(b) // 1024, len(j['materials'])


# para onde a escultura olha (graus, de +Z para +X): no jogo em 2D várias olham para a direita
OLHA = {'verme': 90, 'servo': 86, 'larva': 50, 'larvamae': 50}      # larvas: entre a cabeça (40) e o corpo (55), para rastejarem reto


def copia(de, para, olha=0):
    """copia o .glb com a malha chamada "corpo", virada para +Z e com o centro no meio"""
    b = open(de, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = bytearray(b[28 + n:]); j['meshes'][0]['name'] = 'corpo'
    for o in j['nodes']: o['name'] = 'corpo'; assert not {'rotation', 'scale', 'matrix'} & set(o), o
    a = np.radians(-olha); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    for p in j['meshes'][0]['primitives']:
        for at in ('POSITION', 'NORMAL', 'TANGENT'):
            if at not in p['attributes']: continue
            ac = j['accessors'][p['attributes'][at]]; bv = j['bufferViews'][ac['bufferView']]; k = 4 if at == 'TANGENT' else 3; assert ac['componentType'] == 5126 and bv.get('byteStride', k * 4) == k * 4; q0 = bv.get('byteOffset', 0) + ac.get('byteOffset', 0); v = np.frombuffer(bytes(bi[q0:q0 + ac['count'] * k * 4]), np.float32).reshape(-1, k).copy(); v[:, :3] = v[:, :3] @ R.T
            if at == 'POSITION': m = (v.min(0) + v.max(0)) / 2; v[:, 0] -= m[0]; v[:, 2] -= m[2]; ac['min'], ac['max'] = v.min(0).tolist(), v.max(0).tolist()
            bi[q0:q0 + v.nbytes] = v.astype(np.float32).tobytes()
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); open(para, 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(bi)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(bi)) + b'BIN\0' + bytes(bi))


if __name__ == '__main__':
    os.makedirs(SAI, exist_ok=True); T = []
    for a, nome, papel, anda, de in [x for x in L if len(sys.argv) < 4 or x[0] in sys.argv[3:]]:
        f = f'{SAI}/{a}.glb'; copia(f'{MOD}/{a}.glb', f, OLHA.get(a, 0)); tam, lo, tri, ext, kb, mat = mede(f); assert not ext and mat == 1 and abs(lo[1]) < .01, (a, ext, mat, lo)
        n = lambda x, c=2: f'{x:.{c}f}'.replace('.', ',')
        T.append(f'| `{a}.glb` | {nome} | {papel} | {n(tam[1])} | {n(tam[0])} x {n(tam[2])} | {tri:,} | {kb} KB | {anda} | {de} |'.replace(f'{tri:,}', f'{tri:,}'.replace(',', '.'))); print(T[-1][:110])
    if len(sys.argv) > 3: print('\n'.join(T)); sys.exit()
    open(SAI + '/LEIA-ME.md', 'w').write('''# Chefes e monstros do Kravenox em 3D

> **Versão leve** dos nove monstros comuns, do Caos e do Primeiro Irmão em `leves/` (de 1.600 a 3.900 triângulos).
>
> **Todos foram refeitos em 24/12/2026.** Nos primeiros arquivos, braços, mãos, cabeças e lâminas saíam quase pretos por um
> erro meu ao assar a sombra dos cantos. Medidas, nomes, malhas e a frente são os mesmos: é só trocar os arquivos.

As criaturas do **Quadros do Cisma**, esculpidas em dezembro de 2026, em versão leve para o **Reino
Quebrado Online** e outros projetos do universo Kravenox. `criaturas.jpg` mostra todas na mesma escala.

## Tamanhos e origem

A altura já está na proporção do Quadros do Cisma, com o Kravenox (`../evolucoes`) medindo 1,8.

| Arquivo | Nome | Papel | Altura | Largura x fundo | Triângulos | Peso | Como anda no Quadros do Cisma | De onde veio |
|---|---|---|---|---|---|---|---|---|
''' + '\n'.join(T) + '''

**O Gigante** é da cintura para cima e não tem mãos: no Quadros do Cisma ele surge do fundo do
cenário e o punho, que é outra peça, cai do alto. Ponha a base dele atrás de um muro, de montanhas ou
dentro da névoa. A bola acesa no peito é o núcleo, o ponto fraco.

As frases entre aspas são do livro ou das fichas do universo. Onde está "criada para o jogo", não há nada no
livro. O Thornox e a família ficam em `../herois`.

## O modelo

- glTF binário **sem extensões**; uma malha (`corpo`), um material e três texturas JPG de 1024: cor,
  brilho (`emissiveMap`) e relevo (`normalMap`). Testado no three.js r149 com `GLTFLoader`.
- **Y para cima, frente para +Z, base em y = 0, centro em x = z = 0.** Quem voa ou flutua também está
  com a parte mais baixa em y = 0: levante no jogo.
- As sombras dos cantos já estão pintadas na cor. A luz, não: ela vem do jogo.
- O material é visto dos dois lados, por causa das capas, asas e mantos.
- **Não têm esqueleto nem animação.** No Quadros do Cisma elas se mexem por código, inteiras: balanço,
  passo, mordida, flutuação. A coluna "como anda" diz qual combina com cada uma.

## Como refazer ou mudar

As esculturas são feitas por código em `kravenox-jogo-casual/godot/ferramentas/esculpir` (veja o
`LEIAME.md` de lá). Exemplo, com menos triângulos:

```
python coisa.py --glb=coisa.glb --altura=3.86 --tri=5000 --passo=0.017
```
''')
