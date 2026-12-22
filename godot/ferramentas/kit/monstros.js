// Monstros novos (22/12), desenhados em SVG com a mesma luz dos outros: corpo
// escuro, textura, contra-luz roxa. Os nomes são do RPG do livro.
// { w, h, svg, atras?, frente? }: "svg" passa pelo filtro de textura; "atras" e
// "frente" (olhos, brilhos) não.
const TAU = Math.PI * 2;
const cristal = (x, y, w, h, g, c1, c2, c3) => `<g transform="translate(${x} ${y}) rotate(${g})"><polygon points="0,${-h} ${w},${-h * .25} ${w * .6},${h * .7} 0,${h} ${-w * .6},${h * .7} ${-w},${-h * .25}" fill="${c2}"/><polygon points="0,${-h} ${w * .25},${-h * .15} 0,${h} ${-w * .4},${-h * .15}" fill="${c1}"/><polygon points="${w * .25},${-h * .15} ${w},${-h * .25} ${w * .6},${h * .7} 0,${h}" fill="${c3}"/></g>`;
const olho = (x, y, r, cor, b = 2.6) => `<circle cx="${x}" cy="${y}" r="${r * b}" fill="${cor}" opacity=".55" filter="url(#borrar)"/><circle cx="${x}" cy="${y}" r="${r}" fill="${cor}"/><circle cx="${x}" cy="${y}" r="${r * .5}" fill="#fff"/>`;
const espadaP = (x, y, g, e = 1) => `<g transform="translate(${x} ${y}) rotate(${g}) scale(${e})"><path d="M-3 0 L-2.4 -40 L0 -46 L2.4 -40 L3 0 Z" fill="#9aa0b4"/><path d="M0 -46 L2.4 -40 L3 0 L0 0 Z" fill="#5d6278"/><rect x="-8" y="-1" width="16" height="4" fill="#6a5a3c"/><rect x="-2" y="2" width="4" height="10" fill="#3a2c20"/></g>`;

module.exports = {
  eco: { w: 128, h: 132,
    defs: `<linearGradient id="ecoC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a593cc"/><stop offset=".45" stop-color="#63518c"/><stop offset=".8" stop-color="#362752"/><stop offset="1" stop-color="#241838" stop-opacity=".15"/></linearGradient>`,
    svg: `<path d="M66 5 C40 5 31 27 29 50 C26 74 19 96 7 121 L21 113 L27 129 L39 112 L49 131 L60 113 L70 131 L81 112 L93 128 L100 111 L118 120 C107 96 104 73 101 49 C98 25 90 5 66 5 Z" fill="url(#ecoC)"/>
      <path d="M50 14 C43 34 40 62 34 104 M84 15 C92 38 93 66 100 100 M66 78 C64 92 66 104 62 118" stroke="#1d1230" stroke-width="3" fill="none" opacity=".55"/>
      <path d="M33 62 C20 64 12 72 5 70 L13 76 L4 82 L16 82 L12 91 L25 82 C31 78 35 74 37 70 Z" fill="#c9bedd"/><path d="M97 62 C110 66 116 76 124 76 L116 81 L124 88 L112 86 L114 95 L103 84 C98 79 95 74 94 70 Z" fill="#a89cc4"/>`,
    frente: `<path d="M68 19 C86 19 92 36 90 52 C88 70 77 80 67 79 C54 77 46 62 48 45 C50 28 57 19 68 19 Z" fill="#0b0613"/><path d="M57 64 Q69 57 82 64 Q79 77 69 77 Q60 76 57 64 Z" fill="#3a0a12"/><path d="M58.500 64 l3 5 l3 -6.500 l3.500 6.500 l3.500 -6.500 l3.500 6 l3 -5" stroke="#efe6d6" stroke-width="1.8" fill="none"/>${olho(60, 45, 4.4, '#ff6a2a')}${olho(80, 45, 4.4, '#ff6a2a')}` },

  raiz: { w: 140, h: 132,
    defs: `<linearGradient id="raC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a7250"/><stop offset=".5" stop-color="#5a4430"/><stop offset="1" stop-color="#2c1f16"/></linearGradient>`,
    svg: `<g fill="none" stroke="url(#raC)" stroke-linecap="round"><path d="M56 96 C44 104 30 104 20 114 C14 120 8 120 3 126" stroke-width="12"/><path d="M84 96 C98 102 108 106 118 114 C126 120 132 120 137 127" stroke-width="12"/><path d="M62 100 C56 112 48 118 42 128" stroke-width="10"/><path d="M80 100 C84 112 92 118 98 128" stroke-width="10"/><path d="M71 100 V128" stroke-width="9"/>
      <path d="M52 40 C38 34 30 20 14 20 M32 24 C30 14 24 8 20 3 M40 31 C34 36 24 40 16 38" stroke-width="7.500"/><path d="M88 38 C102 34 108 18 124 14 M108 25 C114 32 126 34 132 32 M101 31 C104 20 102 10 106 3" stroke-width="7"/></g>
      <path d="M47 104 C42 82 40 60 48 42 C52 28 60 18 68 14 C82 16 92 30 95 46 C99 66 98 86 94 104 C80 112 60 112 47 104 Z" fill="url(#raC)"/>
      <path d="M56 26 C52 46 52 76 57 102 M84 28 C90 50 89 78 84 102 M70 78 C68 90 72 98 70 106" stroke="#1c120b" stroke-width="3" fill="none" opacity=".65"/>
      <path d="M46 44 C52 36 60 40 62 32 C68 36 78 26 82 34 C88 34 92 40 95 46 C88 42 84 46 78 42 C72 48 64 42 58 46 C54 44 50 46 46 44 Z" fill="#5f8a3a"/><ellipse cx="24" cy="21" rx="7" ry="4" fill="#5f8a3a"/><ellipse cx="117" cy="17" rx="7" ry="4" fill="#5f8a3a"/>`,
    frente: `<path d="M50 60 L66 66 L52 70 Z M94 58 L78 66 L92 70 Z" fill="#10160a"/><path d="M56 84 L64 80 L70 86 L77 80 L86 84 L80 96 L70 92 L61 97 Z" fill="#160d08"/>${olho(58, 65.500, 3.6, '#a8ff60')}${olho(86, 65.500, 3.6, '#a8ff60')}` },

  fragmento: { w: 124, h: 128,
    atras: `<circle cx="62" cy="64" r="34" fill="#35e0e0" opacity=".35" filter="url(#borrar)"/>`,
    svg: cristal(62, 22, 11, 21, 4, '#e4ffff', '#4fd6dc', '#14707f') + cristal(96, 42, 10, 19, 62, '#d8feff', '#3cc2cc', '#0f5f70') + cristal(98, 86, 9, 17, 118, '#d8feff', '#3cc2cc', '#0f5f70') + cristal(64, 108, 10, 18, 178, '#d8feff', '#36b4c0', '#0c5464') + cristal(28, 88, 10, 18, 236, '#e4ffff', '#4fd6dc', '#14707f') + cristal(26, 44, 11, 20, 300, '#e4ffff', '#46ccd4', '#126878') + `<circle cx="62" cy="64" r="19" fill="#1d2a44"/><path d="M62 45 L78 56 L76 76 L60 83 L46 73 L47 54 Z" fill="#2b4468"/><path d="M62 45 L78 56 L63 64 Z" fill="#4c78a8"/><path d="M62 45 L63 64 L47 54 Z" fill="#6aa0cc"/>`,
    frente: olho(62.500, 64, 7.4, '#7dffff', 2.4) + `<g stroke="#a8ffff" stroke-width="1.3" opacity=".75" stroke-linecap="round"><path d="M50 34 L56 48 M84 50 L76 57 M84 78 L76 73 M62 92 L62 84 M40 80 L48 74 M38 52 L47 57"/></g>` },

  soldado: { w: 150, h: 156,
    defs: `<linearGradient id="soC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b3a698"/><stop offset=".5" stop-color="#7b6f68"/><stop offset="1" stop-color="#3f3638"/></linearGradient>`,
    atras: espadaP(24, 52, -28, 1.05) + espadaP(128, 52, 28, 1.05),
    svg: `<g fill="url(#soC)"><path d="M52 148 L54 112 L72 112 L72 150 Z M80 150 L80 112 L98 112 L101 148 Z"/><path d="M46 150 H74 V156 H44 Z M78 150 H104 L107 156 H78 Z"/>
      <path d="M44 62 L58 52 H94 L108 62 L102 96 L96 116 H56 L50 96 Z"/><path d="M42 58 L24 52 L18 64 L36 76 Z M110 58 L128 52 L134 64 L116 76 Z"/><path d="M44 78 L26 90 L20 106 L31 111 L38 98 L50 92 Z M108 78 L126 90 L132 106 L121 111 L114 98 L102 92 Z"/>
      <path d="M58 24 Q76 6 94 24 L95 46 L86 54 H66 L57 46 Z"/></g><path d="M76 6 L80 26 L76 22 L72 26 Z" fill="#c98a4a"/>
      <path d="M56 74 H96 M54 92 H98 M76 52 V74 M66 74 V92 M88 74 V92 M76 92 V116 M60 34 H92" stroke="#2a2224" stroke-width="2.6" fill="none"/>
      <path d="M62 60 l6 8 l-4 5 M92 98 l-7 6 l3 7 M30 58 l5 7" stroke="#1c1516" stroke-width="1.8" fill="none"/>` ,
    frente: espadaP(26, 116, -128, .82) + espadaP(126, 116, 128, .82) + `<path d="M61 36 H91 L87 43 H65 Z" fill="#120a08"/>${olho(69, 39.500, 3, '#ff9a3c')}${olho(83, 39.500, 3, '#ff9a3c')}<path d="M70 78 L76 71 L82 78 L79 88 H73 Z" fill="#ff8a30" opacity=".9"/><path d="M70 78 L76 71 L82 78 L79 88 H73 Z" fill="#ffb060" opacity=".6" filter="url(#borrar)"/>` },

  servo: { w: 170, h: 130,
    defs: `<linearGradient id="seA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6fbff"/><stop offset=".4" stop-color="#6cc4f0"/><stop offset="1" stop-color="#1c4a86"/></linearGradient><linearGradient id="seC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6b7690"/><stop offset="1" stop-color="#1d2333"/></linearGradient>`,
    svg: `<path d="M88 62 C78 34 56 14 30 4 C36 20 34 26 22 26 C32 36 32 44 20 48 C34 56 40 62 52 60 C62 66 76 68 88 66 Z" fill="url(#seA)"/><path d="M88 62 C70 44 52 24 30 4 M84 60 C62 48 42 34 22 26 M80 62 C60 56 40 50 20 48" stroke="#dff6ff" stroke-width="1.6" fill="none" opacity=".75"/>
      <path d="M96 58 C100 32 112 14 134 3 C131 16 136 22 146 20 C138 32 142 40 152 40 C140 52 126 60 112 62 Z" fill="url(#seA)" opacity=".92"/><path d="M98 58 C108 38 120 18 134 3 M102 60 C116 46 132 30 146 20" stroke="#dff6ff" stroke-width="1.5" fill="none" opacity=".7"/>
      <path d="M150 74 C142 60 126 58 110 62 C94 56 76 62 64 76 C50 92 34 98 10 100 C6 104 6 110 12 112 C40 116 62 108 80 98 C96 104 112 98 122 86 C132 92 146 90 154 84 L168 80 Z" fill="url(#seC)"/><path d="M84 72 C72 82 60 94 44 102 M104 66 C98 78 92 86 84 94" stroke="#0e121c" stroke-width="2.4" fill="none" opacity=".7"/><path d="M92 98 L86 118 L94 112 L98 122 L104 98 Z M112 92 L112 110 L118 104 L124 112 L122 88 Z" fill="#3b4660"/>
      <path d="M128 60 L122 46 L134 56 Z M138 62 L138 48 L146 62 Z" fill="#9fd8f4"/>`,
    frente: olho(143, 72, 4.2, '#bff4ff') + `<path d="M152 82 L166 80 M150 84 l3 4 l2 -4 l3 3 l2 -4" stroke="#e8f6ff" stroke-width="1.4" fill="none"/>` },

  // ---------------------------------------------------------------- chefes
  coisa: { w: 230, h: 220,
    defs: `<linearGradient id="coC" x1="0" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="#6d7450"/><stop offset=".45" stop-color="#424632"/><stop offset="1" stop-color="#1b1d16"/></linearGradient><linearGradient id="coH" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8b8ff"/><stop offset="1" stop-color="#4b2a86"/></linearGradient>`,
    svg: `<path d="M74 46 C62 34 60 18 66 3 C76 14 86 26 90 40 Z M156 46 C168 34 170 18 164 3 C154 14 144 26 140 40 Z" fill="url(#coH)"/>
      <path d="M115 26 C146 26 160 46 164 62 C190 60 214 76 218 104 C224 134 220 158 210 182 L182 184 C184 160 180 144 174 132 C176 160 170 184 158 198 L150 216 H122 L120 204 H110 L108 216 H80 L72 198 C60 184 54 160 56 132 C50 144 46 160 48 184 L20 182 C10 158 6 134 12 104 C16 76 40 60 66 62 C70 46 84 26 115 26 Z" fill="url(#coC)"/>
      <path d="M40 74 C30 80 24 92 24 104 C32 98 38 100 44 92 C52 96 56 86 62 88 C58 80 50 74 40 74 Z M190 74 C200 80 206 92 206 104 C198 98 192 100 186 92 C178 96 174 86 168 88 C172 80 180 74 190 74 Z M84 34 C96 26 134 26 146 34 C138 38 130 34 122 40 C112 34 100 42 84 34 Z" fill="#6f9440"/>
      <path d="M78 100 C70 122 74 150 88 178 M152 100 C160 122 156 150 142 178 M115 108 V130" stroke="#12130d" stroke-width="4" fill="none" opacity=".6"/>
      <path d="M20 182 l-5 16 l11 -7 l2 16 l9 -14 l9 13 l2 -22 Z M210 182 l5 16 l-11 -7 l-2 16 l-9 -14 l-9 13 l-2 -22 Z" fill="#a98cf0"/>`,
    frente: `<ellipse cx="115" cy="58" rx="26" ry="20" fill="#0d0a06"/><circle cx="115" cy="58" r="15" fill="#ffefe0"/><circle cx="115" cy="58" r="22" fill="#ff7a30" opacity=".5" filter="url(#borrar)"/><circle cx="116" cy="59" r="9.500" fill="#f0531c"/><ellipse cx="116" cy="59" rx="2.8" ry="7.500" fill="#200a04"/>
      <path d="M84 88 Q115 78 146 88 Q142 108 115 109 Q88 108 84 88 Z" fill="#170806"/><path d="M88 88 l6 11 l6 -13 l6 13 l6 -14 l6 14 l6 -13 l6 12 l6 -11" stroke="#efe2ff" stroke-width="3" fill="none" stroke-linejoin="round"/>
      <g stroke="#ff8a3a" fill="none" stroke-linecap="round"><path d="M92 122 L98 136 L90 148 L97 164 M140 120 L132 134 L141 148 L134 166 M58 104 L50 116 L56 128 M174 104 L182 116 L176 128 M115 134 L108 146 L117 156 L111 174" stroke-width="4.500"/><path d="M92 122 L98 136 L90 148 L97 164 M140 120 L132 134 L141 148 L134 166 M58 104 L50 116 L56 128 M174 104 L182 116 L176 128 M115 134 L108 146 L117 156 L111 174" stroke="#ffe0a0" stroke-width="1.6"/></g>` },

  devorador: { w: 280, h: 200,
    defs: `<linearGradient id="deA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4a8c"/><stop offset=".55" stop-color="#38224f"/><stop offset="1" stop-color="#1a0f28"/></linearGradient><radialGradient id="deC" cx=".42" cy=".3" r=".8"><stop offset="0" stop-color="#5d4670"/><stop offset=".6" stop-color="#2b1c3b"/><stop offset="1" stop-color="#120a1b"/></radialGradient>`,
    svg: `<path d="M118 74 C96 34 54 14 4 12 C22 30 22 44 12 60 C32 62 38 74 32 92 C50 88 60 98 58 116 C76 108 92 112 104 124 Z" fill="url(#deA)"/><path d="M162 74 C184 34 226 14 276 12 C258 30 258 44 268 60 C248 62 242 74 248 92 C230 88 220 98 222 116 C204 108 188 112 176 124 Z" fill="url(#deA)"/>
      <path d="M116 76 C82 46 44 24 4 12 M112 86 C76 72 44 62 12 60 M108 98 C82 92 56 90 32 92 M164 76 C198 46 236 24 276 12 M168 86 C204 72 236 62 268 60 M172 98 C198 92 224 90 248 92" stroke="#a987cf" stroke-width="3" fill="none" opacity=".55"/>
      <path d="M118 44 L104 6 L130 34 Z M162 44 L176 6 L150 34 Z" fill="#8a6fb0"/>
      <path d="M140 28 C166 28 178 48 176 72 C186 92 188 122 176 148 C168 170 154 186 140 196 C126 186 112 170 104 148 C92 122 94 92 104 72 C102 48 114 28 140 28 Z" fill="url(#deC)"/>
      <path d="M112 128 L92 150 L104 150 L98 168 L116 152 Z M168 128 L188 150 L176 150 L182 168 L164 152 Z" fill="#7a5f9c"/>`,
    frente: `${olho(124, 58, 6.500, '#ffb02a')}${olho(156, 58, 6.500, '#ffb02a')}<ellipse cx="124" cy="58" rx="1.7" ry="5" fill="#2a1002"/><ellipse cx="156" cy="58" rx="1.7" ry="5" fill="#2a1002"/>
      <path d="M112 78 Q140 70 168 78 Q168 108 140 114 Q112 108 112 78 Z" fill="#16040a"/><path d="M115 79 l5 13 l6 -14 l6 16 l8 -17 l8 17 l6 -16 l6 14 l5 -13 M120 103 l6 -9 l6 13 l8 -13 l8 13 l6 -13 l6 9" stroke="#f3e7d6" stroke-width="2.8" fill="none" stroke-linejoin="round"/>
      ${[[122, 130, 3.2], [140, 138, 4], [158, 130, 3.2], [130, 152, 2.8], [150, 152, 2.8], [140, 168, 2.6]].map(([x, y, r]) => olho(x, y, r, '#ff8a3a', 2.2)).join('')}` },

  reivazio: { w: 230, h: 230,
    defs: `<radialGradient id="rvC" cx=".45" cy=".3" r=".85"><stop offset="0" stop-color="#4a3872"/><stop offset=".5" stop-color="#1d1236"/><stop offset="1" stop-color="#06030e"/></radialGradient><linearGradient id="rvF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d1236"/><stop offset=".6" stop-color="#120a24" stop-opacity=".85"/><stop offset="1" stop-color="#0a0516" stop-opacity="0"/></linearGradient><linearGradient id="rvO" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2c0"/><stop offset=".5" stop-color="#d79a3c"/><stop offset="1" stop-color="#6b3a10"/></linearGradient>`,
    atras: `<ellipse cx="115" cy="120" rx="92" ry="82" fill="#7a3cff" opacity=".28" filter="url(#borrar)"/>`,
    svg: `<path d="M70 150 C50 176 44 200 20 226 C48 222 60 214 70 200 C72 214 78 222 84 229 C94 220 96 208 100 196 C106 210 112 220 118 229 C126 220 128 208 132 196 C138 210 144 222 152 228 C158 218 160 208 162 198 C174 214 188 222 212 224 C188 200 182 176 162 150 Z" fill="url(#rvF)"/>
      <path d="M58 96 C34 92 16 104 6 128 C20 122 26 126 22 142 C34 132 42 134 44 148 C52 136 60 132 70 134 Z M172 96 C196 92 214 104 224 128 C210 122 204 126 208 142 C196 132 188 134 186 148 C178 136 170 132 160 134 Z" fill="url(#rvC)"/>
      <path d="M115 40 C150 40 174 64 178 100 C182 134 172 166 150 182 C134 190 96 190 80 182 C58 166 48 134 52 100 C56 64 80 40 115 40 Z" fill="url(#rvC)"/>
      <path d="M72 52 L62 8 L86 30 L98 2 L115 28 L132 2 L144 30 L168 8 L158 52 Q115 38 72 52 Z" fill="url(#rvO)"/>`,
    frente: `<path d="M76 54 Q115 40 154 54 L153 60 Q115 47 77 60 Z" fill="#7a4414"/><circle cx="115" cy="36" r="5.500" fill="#b056ff"/><circle cx="113.500" cy="34" r="1.8" fill="#fff"/><circle cx="87" cy="42" r="3.4" fill="#ff4a5a"/><circle cx="143" cy="42" r="3.4" fill="#ff4a5a"/>
      <path d="M76 88 L106 96 L82 106 Z M154 88 L124 96 L148 106 Z" fill="#fff"/><path d="M76 88 L106 96 L82 106 Z M154 88 L124 96 L148 106 Z" fill="#e3ccff" filter="url(#borrar)"/>
      <path d="M88 128 Q115 118 142 128 Q134 140 115 140 Q96 140 88 128 Z" fill="#000"/><path d="M90 128 Q115 121 140 128" stroke="#8a5cff" stroke-width="1.6" fill="none"/>
      ${[[70, 130], [160, 128], [96, 160], [134, 162], [115, 172], [60, 108], [170, 110]].map(([x, y], k) => `<circle cx="${x}" cy="${y}" r="${1.6 + k % 3 * .7}" fill="#c9a0ff"/>`).join('')}` },
};
