# Materiais que mais de uma criatura usa.
from oficina import *


def m_luz(c, f):
    m = Material('luz')
    return m.liga(m.no('Emission', {'Color': cor(c), 'Strength': f}).outputs[0])


def m_osso(escuro='#3a2a22', claro='#e8dcc0', brilho=0.0, c_brilho='#ff7030'):
    """dente, chifre e garra: escuro na raiz, claro na ponta"""
    m = Material('osso')
    t = m.atributo('comp')
    n = m.barulho(30, 6, 0.6, 0.5)
    c = m.mistura(m.faixa(m.conta('ADD', t, m.conta('MULTIPLY', n, 0.3)), 0.15, 0.75), cor(escuro), cor(claro))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.38, 'Normal': m.relevo(n, 0.3, 0.008), 'Subsurface Weight': 0.08})
    if brilho:
        p.inputs['Emission Color'].default_value = cor(c_brilho)
        m.t.links.new(m.faixa(t, 0.0, 0.5, brilho, 0.0), p.inputs['Emission Strength'])
    return m.liga(p.outputs[0])


def m_pele(c0='#17101f', c1='#3d2b4a', c2='#7a6288', veio='#ff3a28', f_veio=0.0, rug=(0.42, 0.72), esc=1.0, escama=0.0):
    """couro e escama; usa os atributos 'fenda' (sulco) e 'brasa' (calor de dentro)"""
    m = Material('pele')
    n1, n2 = m.barulho(4 * esc, 7, 0.62, 0.5), m.barulho(24 * esc, 8, 0.7)
    q = m.quina()
    c = m.mistura(m.faixa(n1, 0.32, 0.70), cor(c0), cor(c1))
    c = m.mistura(m.faixa(q, 0.505, 0.57), c, cor(c2))
    c = m.mistura(m.faixa(q, 0.42, 0.49, 1, 0), c, cor('#050307'))
    alt = m.conta('ADD', n2, m.conta('MULTIPLY', m.barulho(80 * esc, 4, 0.6), 0.4))
    normal = m.relevo(alt, 0.45, 0.015)
    if escama:
        pos = m.no('NewGeometry').outputs['Position']
        vd = m.no('TexVoronoi', {'Vector': pos, 'Scale': escama, 'Randomness': 0.75}, feature='DISTANCE_TO_EDGE').outputs['Distance']
        borda = m.faixa(vd, 0.0, 0.16)
        c = m.mistura(m.faixa(vd, 0.0, 0.07, 0.75, 0.0), c, cor('#050307'))
        normal = m.no('Bump', {'Height': borda, 'Strength': 0.75, 'Distance': 0.018, 'Normal': normal}).outputs[0]
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': m.faixa(n2, 0.3, 0.7, *rug), 'Normal': normal})
    br, fd = m.atributo('brasa'), m.atributo('fenda')
    f = m.conta('ADD', m.conta('MULTIPLY', m.faixa(br, 0.05, 1.0), 3.2), m.conta('MULTIPLY', m.conta('MULTIPLY', m.faixa(fd, 0.4, 1.0), m.faixa(m.barulho(2.6, 3, 0.5), 0.5, 0.65)), f_veio))
    e = m.no('Emission', {'Color': m.mistura(m.faixa(br, 0.1, 1.0), cor(veio), cor('#ffb050')), 'Strength': f})
    return m.liga(m.no('AddShader', {0: p.outputs[0], 1: e.outputs[0]}).outputs[0])


def m_cristal(c0='#1c0644', c1='#8d3dff', brilho=0.55, borda=0.35, base=0.12, vidro=0.35):
    m = Material('cristal')
    t = m.atributo('comp')
    fr = m.no('LayerWeight', {'Blend': 0.35}).outputs['Facing']
    c = m.mistura(m.faixa(t, 0.0, 0.95), cor(c0), cor(c1))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.12, 'IOR': 1.6, 'Transmission Weight': vidro, 'Coat Weight': 0.6, 'Coat Roughness': 0.05, 'Emission Color': c})
    m.t.links.new(m.conta('ADD', m.faixa(t, 0.1, 1.0, base, brilho), m.conta('MULTIPLY', fr, borda)), p.inputs['Emission Strength'])
    return m.liga(p.outputs[0])


def m_casca(c0='#0d0809', c1='#33211f', c2='#6a4c44'):
    m = Material('casca')
    n = m.barulho(9, 8, 0.7, 0.6)
    c = m.mistura(m.faixa(n, 0.3, 0.7), cor(c0), cor(c1))
    s = m.atributo('sulco')
    c = m.mistura(m.faixa(m.conta('ADD', s, m.conta('MULTIPLY', n, 0.8)), 0.6, 1.7), c, cor(c2))
    c = m.mistura(m.faixa(s, -1.2, -0.25, 0.85, 0.0), c, cor('#040203'))
    p = m.no('BsdfPrincipled', {'Base Color': c, 'Roughness': 0.62, 'Normal': m.relevo(m.barulho(40, 8, 0.7, 1.0), 0.8, 0.02)})
    return m.liga(p.outputs[0])


def bola_de_luz(pos, escala, mat, giro=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=24, location=pos, rotation=[math.radians(g) for g in giro])
    o = bpy.context.object
    o.scale = escala if hasattr(escala, '__len__') else (escala,) * 3
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o
