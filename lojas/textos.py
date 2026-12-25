"""Textos das lojas, em português e inglês. Rode `python3 lojas/textos.py` para
conferir os limites de letras e gerar lojas/textos.md (o que se copia e cola)."""
import os
T = {
 "pt-BR": {
  "nome": "Kravenox: Quadros do Cisma",
  "subtitulo": "Monte o caminho, seja o vilão",
  "curta": "Monte um caminho de poderes e solte o vilão. Roguelite que joga sem internet.",
  "promocional": "Festa de fim de ano: presente do dia em dobro e a skin Kravenox Natalino até 6 de janeiro. E a temporada 2 do Passe, O Eco das Estrelas, já começou.",
  "palavras": "roguelite,offline,vilão,estratégia,defesa,torre,horda,monstro,combo,fusão,deckbuilder,chefe,ação",
  "completa": """Você não enfrenta o vilão. Você é o vilão.

O Kravenox anda sozinho por um caminho de quadros. Você decide o que cada quadro faz: garras, espinhos, raios, cristais, escudos. Quando ele pisa, o poder dispara. Monte bem o caminho e veja a horda cair.

COMO SE JOGA
• Arraste poderes da loja para os quadros.
• Junte dois iguais e eles sobem de nível, até virar lendários.
• Ponha os poderes certos lado a lado e descubra combinações.
• Entre as ondas, escolha bênçãos e caminhos. Cada partida é diferente.
• Encheu a Fúria? Solte e veja a tela tremer.

O QUE TEM NO JOGO
• 19 mundos e 76 capítulos, cada mundo com o seu caminho e o seu clima.
• A história do livro: antes de cada capítulo, uma conversa curta com mais de quarenta personagens, do Arauto de quatro braços à menina Azul. Dá para pular e rever quando quiser.
• A família luta ao seu lado: Thornox, Lyra, Seraphyne, Erya e a Mãe, cada um com um poder, dez formas e um mapa próprio.
• Chefes de verdade: o Rei do Vazio, o Primeiro Devorador, a Coisa que Dormia.
• Modo Pesadelo: os capítulos de volta, bem mais difíceis.
• Melhorias, formas novas e uma Maestria que não tem fim.
• Horda, Colosso, Refúgio e Caçada, com níveis sem fim.
• Abismo sem Fim: até onde você chega?
• Desafio do Dia, missões, evento da semana e 36 conquistas.
• Mais de 20 visuais para colecionar.
• Duelo ao vivo contra um amigo, Ordem e ranking da semana.

JOGA SEM INTERNET
Só o ranking, a Ordem e o Duelo usam internet. O resto roda no avião, no metrô ou na fila. A conta é opcional: serve para guardar o progresso e jogar em outro celular.

JUSTO DE VERDADE
Sem anúncios. Nada à venda deixa você mais forte: é só visual e conforto. Baú com sorteio nunca é vendido.

Em português e inglês. Feito no Brasil.""",
 },
 "en-US": {
  "nome": "Kravenox: Schism Tiles",
  "subtitulo": "Build the path, be the villain",
  "curta": "Build a path of powers and unleash the villain. An offline-friendly roguelite.",
  "promocional": "Holiday event: double daily gifts and the Christmas Kravenox skin until January 6. And season 2 of the Pass, The Echo of the Stars, has begun.",
  "palavras": "roguelite,offline,villain,strategy,tower,defense,horde,monster,combo,merge,deckbuilder,boss,action",
  "completa": """You don't fight the villain. You are the villain.

Kravenox walks a path of tiles on his own. You decide what each tile does: claws, thorns, lightning, crystals, shields. When he steps on it, the power fires. Build the path well and watch the horde fall.

HOW TO PLAY
• Drag powers from the shop onto the tiles.
• Merge two of a kind and they level up, all the way to legendary.
• Place the right powers side by side to discover combos.
• Between waves, choose blessings and paths. Every run is different.
• Is the Fury full? Unleash it and feel the screen shake.

WHAT'S IN THE GAME
• 19 worlds and 76 chapters, each world with its own path and weather.
• The story of the book: before every chapter, a short dialogue with more than forty characters, from the four-armed Herald to the girl Azul. Skip it or watch it again whenever you like.
• The family fights by your side: Thornox, Lyra, Seraphyne, Erya and Mother, each with a power, ten forms and a map of their own.
• Real bosses: the King of the Void, the First Devourer, the Thing That Slept.
• Nightmare mode: the chapters again, much harder.
• Upgrades, new forms and a Mastery that never ends.
• Horde, Colossus, Refuge and Hunt, with endless levels.
• Endless Abyss: how far can you go?
• Daily Challenge, missions, a weekly event and 36 achievements.
• More than 20 looks to collect.
• Live duels against a friend, Orders and a weekly ranking.

PLAY OFFLINE
Only the ranking, Orders and Duels use the internet. Everything else runs on a plane, on the subway or in a queue. The account is optional: it keeps your progress safe and lets you play on another phone.

TRULY FAIR
No ads. Nothing on sale makes you stronger: only looks and comfort. Random chests are never sold.

In English and Portuguese. Made in Brazil.""",
 },
}
LIM = {"nome": (30, "Nome (Apple e Google, até 30)"), "subtitulo": (30, "Subtítulo (só Apple, até 30)"), "curta": (80, "Descrição curta (só Google, até 80)"), "promocional": (170, "Texto promocional (só Apple, até 170)"), "palavras": (100, "Palavras-chave (só Apple, até 100, separadas por vírgula)"), "completa": (4000, "Descrição completa (as duas, até 4000)")}
md = "# Textos das lojas\n\nGerado por `lojas/textos.py` (que confere os limites de letras). É só copiar e colar.\n"; ruim = 0
for l, d in T.items():
    md += f"\n## {'Português (Brasil)' if l == 'pt-BR' else 'Inglês'} · {l}\n"
    for k, (m, r) in LIM.items():
        n = len(d[k]); ruim += n > m; print(l, k, n, "/", m, "PASSOU DO LIMITE" if n > m else "ok"); md += f"\n**{r} · {n} letras**\n\n```\n{d[k]}\n```\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "textos.md"), "w").write(md); print("ERROS:", ruim)
