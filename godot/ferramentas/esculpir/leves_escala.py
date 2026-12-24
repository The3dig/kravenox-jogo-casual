# As versões leves têm que ter o corpo do mesmo tamanho das completas. A altura engana quando a malha leve perde
# a ponta de uma espada ou de uma asa; a medida certa é o espalhamento da superfície inteira.
#   python3 leves_escala.py PASTA_COMPLETAS PASTA_LEVES      acerta os .glb leves no lugar
import json, os, struct, sys
import numpy as np


def abre(f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def pontos(j, bi, a):
    ac = j['accessors'][a]; bv = j['bufferViews'][ac['bufferView']]; o = bv.get('byteOffset', 0) + ac.get('byteOffset', 0); t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[ac['componentType']]; k = {'VEC3': 3, 'SCALAR': 1}[ac['type']]; return np.frombuffer(bi, t, ac['count'] * k, o).reshape(-1, k)


def espalha(j, bi):
    p = j['meshes'][0]['primitives'][0]; v = pontos(j, bi, p['attributes']['POSITION']); q = v[pontos(j, bi, p['indices']).ravel().astype(int)].reshape(-1, 3, 3); ar = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); c = q.mean(1); m = (c * ar[:, None]).sum(0) / ar.sum(); return float(np.sqrt((((c - m) ** 2).sum(1) * ar).sum() / ar.sum()))


if __name__ == '__main__':
    A, B = sys.argv[1:3]
    for f in sorted(x for x in os.listdir(B) if x.endswith('.glb')):
        j, bi = abre(f'{B}/{f}'); e = espalha(*abre(f'{A}/{f}')) / espalha(j, bi); a = j['meshes'][0]['primitives'][0]['attributes']['POSITION']; ac = j['accessors'][a]; h0 = ac['max'][1] - ac['min'][1]
        if abs(e - 1) > .012:
            bv = j['bufferViews'][ac['bufferView']]; o = bv.get('byteOffset', 0) + ac.get('byteOffset', 0); v = pontos(j, bi, a) * np.float32(e); bi[o:o + v.nbytes] = v.astype(np.float32).tobytes(); ac['min'], ac['max'] = v.min(0).tolist(), v.max(0).tolist(); t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); open(f'{B}/{f}', 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(bi)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(bi)) + b'BIN\0' + bytes(bi))
        print(f'{f:16s} escala {e:.3f} · altura {h0:.2f} -> {ac["max"][1] - ac["min"][1]:.2f}')
