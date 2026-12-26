# O rosto de cada fase: pedra, luz, o que brota no chão e no teto, e as cores das peças de cenário. A fase 1 é o molde; as outras só dizem o que muda.
BASE = dict(
    modo='rocha', brabo=1.0, pedra=('#1a1418', '#4a383a', '#a88a7e'), mancha='#3a2a44', brasa='#ff2a10', forca=10.0,      # modo: rocha (blocos partidos), tijolo (parede feita à mão), terra (mais macia, com raiz)
    ess='#ff2408', ess_f=6.0, fossa='#d8180a', luz_fossa='#ff3010', vivo=('#12020a', '#ff2814', 5.0), negro=('#030207', '#1a1224', .3),
    topo=dict(pedra=3.2, cristal=.30, capim=0, osso=0, cogumelo=0), teto='espinho', mundo=('#3a2c40', .42), expo=.25,
    sois=[((.50, .70, -.72), 4.2, '#ffd2bc', 16), ((-.75, -.62, -.60), 5.5, '#8a74ff', 6), ((.8, -.5, -.35), 2.2, '#ff5a34', 8)], pecas={})
T = {1: {},
  2: dict(modo='terra', pedra=('#14131b', '#3f3b45', '#948f98'), mancha='#2a2c44', brasa='#8a40ff', forca=2.0, ess='#8a30ff', ess_f=4.0, fossa='#5a18c8', luz_fossa='#8a40ff', vivo=('#0a0414', '#9a50ff', 4.0), topo=dict(pedra=2.6, cristal=.06, capim=1.6, osso=0, cogumelo=0), teto='raiz', mundo=('#343a5c', .55),
      sois=[((.45, .70, -.75), 4.0, '#c4ceff', 14), ((-.75, -.62, -.60), 5.0, '#7a80ff', 6), ((.8, -.5, -.30), 1.6, '#ffa864', 8)]),
  3: dict(modo='terra', pedra=('#120f0d', '#3a3128', '#857a64'), mancha='#1e2c20', brasa='#50ff80', forca=0.0, ess='#28c060', ess_f=2.6, fossa='#0c5a30', luz_fossa='#40d080', vivo=('#04140c', '#50ffa0', 3.0), topo=dict(pedra=1.6, cristal=.03, capim=3.4, osso=.12, cogumelo=.35), teto='raiz', mundo=('#2e4038', .55),
      sois=[((.45, .70, -.75), 3.6, '#c8ecd8', 14), ((-.75, -.62, -.60), 4.6, '#6ac0b0', 6), ((.8, -.5, -.35), 1.2, '#a0ff90', 8)]),
  4: dict(modo='tijolo', pedra=('#191512', '#4d4338', '#b3a184'), mancha='#2a2436', brasa='#a050ff', forca=1.5, ess='#7030ff', ess_f=4.5, fossa='#3a10a0', luz_fossa='#7a40ff', vivo=('#0a0414', '#a060ff', 4.0), topo=dict(pedra=1.4, cristal=.08, capim=.8, osso=.10, cogumelo=0), teto='raiz', mundo=('#3a3230', .50),
      sois=[((.45, .70, -.75), 4.4, '#ffd8a4', 14), ((-.75, -.62, -.60), 4.8, '#7a7cff', 6), ((.8, -.5, -.35), 2.0, '#ffa050', 8)]),
  5: dict(modo='rocha', pedra=('#0e101b', '#2b3350', '#8a9ccc'), mancha='#3a2458', brasa='#38b0ff', forca=9.0, ess='#20a8ff', ess_f=5.0, fossa='#0c50c8', luz_fossa='#38a0ff', vivo=('#04102a', '#50c0ff', 6.0), negro=('#120a2c', '#8a50ff', 2.0), topo=dict(pedra=2.2, cristal=.75, capim=0, osso=0, cogumelo=0), teto='cristal', mundo=('#28305c', .60),
      sois=[((.45, .70, -.75), 4.0, '#b8d0ff', 14), ((-.75, -.62, -.60), 5.5, '#9a60ff', 6), ((.8, -.5, -.35), 2.4, '#30b0ff', 8)]),
  6: dict(modo='terra', pedra=('#161618', '#46454a', '#b0b0b4'), mancha='#2c3038', brasa='#ffffff', forca=0.0, ess='#8098b0', ess_f=1.6, fossa='#3c4c60', luz_fossa='#a0b8d0', vivo=('#101418', '#c0e0ff', 2.0), topo=dict(pedra=2.6, cristal=0, capim=1.2, osso=.55, cogumelo=0), teto='espinho', mundo=('#4a5260', .70),
      sois=[((.45, .70, -.75), 3.6, '#e0e8f0', 24), ((-.75, -.62, -.60), 3.8, '#90a8d0', 10), ((.8, -.5, -.35), 1.0, '#c0d0ff', 12)]),
  7: dict(modo='tijolo', pedra=('#0a1719', '#234a4c', '#8cc0b2'), mancha='#12302a', brasa='#30ffe0', forca=1.0, ess='#18c8c0', ess_f=3.4, fossa='#086a70', luz_fossa='#30d0d0', vivo=('#02141a', '#50ffe8', 4.0), topo=dict(pedra=1.6, cristal=.06, capim=2.2, osso=.10, cogumelo=0), teto='raiz', mundo=('#1e4650', .70),
      sois=[((.35, .55, -.85), 4.2, '#a8fff0', 14), ((-.75, -.62, -.60), 4.8, '#50a0ff', 6), ((.8, -.5, -.35), 1.4, '#30ffd0', 8)]),
  8: dict(modo='rocha', brabo=.8, pedra=('#2a2230', '#867884', '#fff0d8'), mancha='#6a5a90', brasa='#ffc860', forca=7.0, ess='#ffb040', ess_f=5.0, fossa='#c87818', luz_fossa='#ffc060', vivo=('#2a1808', '#ffd080', 6.0), negro=('#3a3040', '#fff0ff', 1.6), topo=dict(pedra=1.8, cristal=.55, capim=.5, osso=0, cogumelo=0), teto='cristal', mundo=('#6a5c74', .70),
      sois=[((.40, .65, -.78), 4.6, '#fff0d0', 18), ((-.75, -.62, -.60), 5.0, '#c0a0ff', 8), ((.8, -.5, -.35), 2.4, '#ffc060', 8)]),
  9: dict(modo='tijolo', pedra=('#1c181f', '#5a5060', '#cabcbc'), mancha='#40304c', brasa='#ff8030', forca=1.0, ess='#ff5a18', ess_f=5.0, fossa='#c83808', luz_fossa='#ff7030', vivo=('#1a0806', '#ff9040', 4.0), topo=dict(pedra=1.8, cristal=.03, capim=.4, osso=.05, cogumelo=0), teto=None, mundo=('#4c4058', .55),
      sois=[((.50, .70, -.65), 4.6, '#ffc49a', 14), ((-.75, -.62, -.60), 5.0, '#8a80ff', 6), ((.8, -.5, -.30), 2.4, '#ff8a40', 8)]),
  10: dict(modo='rocha', brabo=1.25, pedra=('#1a080e', '#5c222c', '#c07a6c'), mancha='#40103a', brasa='#ff5a30', forca=16.0, ess='#ff3818', ess_f=6.5, fossa='#d82808', luz_fossa='#ff5030', vivo=('#1c0408', '#ff6a40', 6.0), topo=dict(pedra=1.6, cristal=.22, capim=0, osso=.18, cogumelo=0), teto='raiz', mundo=('#4a2030', .50),
      sois=[((.45, .70, -.75), 3.8, '#ffb8a8', 14), ((-.75, -.62, -.60), 5.2, '#c050ff', 6), ((.8, -.5, -.35), 3.0, '#ff5030', 8)]),
  11: dict(modo='tijolo', pedra=('#1c2230', '#5a6884', '#dce8fa'), mancha='#304070', brasa='#80c0ff', forca=1.0, ess='#a8c8ff', ess_f=1.8, fossa='#6a8cc8', luz_fossa='#b0d0ff', vivo=('#08142a', '#90d0ff', 4.0), topo=dict(pedra=2.0, cristal=.04, capim=.5, osso=0, cogumelo=0), teto=None, mundo=('#506890', .70),
      sois=[((.50, .70, -.65), 5.0, '#fff0e0', 12), ((-.75, -.62, -.60), 5.4, '#80b0ff', 6), ((.8, -.5, -.30), 1.6, '#c0d8ff', 8)]),
  12: dict(modo='tijolo', pedra=('#10121f', '#343b5c', '#98a6d8'), mancha='#30205c', brasa='#40e0ff', forca=5.0, ess='#28c8ff', ess_f=4.5, fossa='#1068c0', luz_fossa='#40c0ff', vivo=('#041428', '#60e8ff', 6.0), topo=dict(pedra=1.2, cristal=.12, capim=0, osso=0, cogumelo=0), teto='cristal', mundo=('#283460', .60),
      sois=[((.45, .70, -.75), 4.2, '#c0d8ff', 14), ((-.75, -.62, -.60), 5.4, '#8060ff', 6), ((.8, -.5, -.35), 2.2, '#40d8ff', 8)]),
  13: dict(modo='rocha', pedra=('#07070c', '#1f1f2c', '#8c84b4'), mancha='#2c2050', brasa='#e8e0ff', forca=9.0, ess='#e0d8ff', ess_f=3.4, fossa='#7a68c8', luz_fossa='#d8d0ff', vivo=('#0c0a18', '#f0e8ff', 6.0), topo=dict(pedra=2.4, cristal=.40, capim=0, osso=0, cogumelo=0), teto='cristal', mundo=('#2c2a48', .55),
      sois=[((.45, .70, -.75), 4.2, '#f0ecff', 14), ((-.75, -.62, -.60), 5.4, '#9070ff', 6), ((.8, -.5, -.35), 2.0, '#ffffff', 8)]),
  14: dict(modo='tijolo', pedra=('#281e13', '#7a6242', '#f0d8a0'), mancha='#4a3850', brasa='#ffc050', forca=4.0, ess='#ffa028', ess_f=4.5, fossa='#c86a10', luz_fossa='#ffb040', vivo=('#241404', '#ffd070', 5.0), topo=dict(pedra=2.0, cristal=.06, capim=.8, osso=.06, cogumelo=0), teto='raiz', mundo=('#54462e', .60),
      sois=[((.45, .70, -.70), 4.8, '#ffe4b0', 14), ((-.75, -.62, -.60), 4.8, '#8a90ff', 6), ((.8, -.5, -.35), 2.4, '#ffb050', 8)]),
  15: dict(modo='tijolo', pedra=('#09080d', '#27232f', '#7c7496'), mancha='#38103a', brasa='#ff2050', forca=6.0, ess='#ff1840', ess_f=5.5, fossa='#b00828', luz_fossa='#ff2850', vivo=('#14020a', '#ff3060', 6.0), topo=dict(pedra=1.4, cristal=.18, capim=0, osso=.30, cogumelo=0), teto='espinho', mundo=('#2c2438', .50),
      sois=[((.45, .70, -.75), 4.0, '#e0c8ff', 12), ((-.75, -.62, -.60), 5.6, '#8060ff', 6), ((.8, -.5, -.35), 2.8, '#ff3058', 8)]),
  16: dict(modo='terra', pedra=('#160f0f', '#4c3432', '#b48c7c'), mancha='#30184c', brasa='#ff7a28', forca=7.0, ess='#9030ff', ess_f=5.5, fossa='#5810c0', luz_fossa='#a040ff', vivo=('#10041c', '#b050ff', 6.0), topo=dict(pedra=2.8, cristal=.22, capim=.8, osso=.16, cogumelo=0), teto='espinho', mundo=('#44304c', .55),
      sois=[((.50, .70, -.65), 4.4, '#ffc8a0', 14), ((-.75, -.62, -.60), 5.6, '#9a50ff', 6), ((.8, -.5, -.30), 2.8, '#ff7a30', 8)])}
PECAS = {2: dict(bloco=('#1c1b22', '#57535c'), telha=('#17131c', '#3c3444')), 3: dict(casca=('#0e0b0a', '#3c332a', '#8a7a64'), bloco=('#1a1a16', '#4c4a40')), 4: dict(bloco=('#241e18', '#6a5c48'))}
def tema(n):
    n = int(n); d = {**BASE, **T.get(n, {})}; d['topo'] = {**BASE['topo'], **T.get(n, {}).get('topo', {})}; d['pecas'] = T.get(n, {}).get('pecas', PECAS.get(n, {})); return d
