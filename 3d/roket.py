#!/usr/bin/env python3
"""Membuat roket.glb, model contoh untuk demo 3D (buatan sendiri, lisensi sama dengan repo ini).

    python3 roket.py

Hanya pustaka standar. Bentuknya benda putar (profil jari-jari per tinggi)
ditambah sirip; satuan meter, alas nosel di y = 0.
"""
import json
import math
import os
import struct

SEGMEN = 64


def putar(profil, seg=SEGMEN):
    """Benda putar dari [(jari-jari, y), …]; normal halus di sepanjang profil."""
    pos, nor, idx = [], [], []
    for i, (r, y) in enumerate(profil):
        a = profil[max(i - 1, 0)]
        b = profil[min(i + 1, len(profil) - 1)]
        nr, ny = b[1] - a[1], a[0] - b[0]
        p = math.hypot(nr, ny) or 1
        for s in range(seg + 1):
            t = 2 * math.pi * s / seg
            pos.append((r * math.cos(t), y, r * math.sin(t)))
            nor.append((nr / p * math.cos(t), ny / p, nr / p * math.sin(t)))
    w = seg + 1
    for i in range(len(profil) - 1):
        for s in range(seg):
            a, b = i * w + s, i * w + s + 1
            idx += [a, a + w, b, b, a + w, b + w]
    return pos, nor, idx


def prisma(titik, tebal, sudut):
    """Sirip: poligon (jari-jari, y) setebal `tebal`, diputar `sudut` di sumbu y."""
    c, s = math.cos(sudut), math.sin(sudut)

    def dunia(x, y, z):
        return (x * c - z * s, y, x * s + z * c)
    pos, nor, idx = [], [], []

    def bidang(p, n):
        d = len(pos)
        pos.extend(dunia(*q) for q in p)
        nor.extend(dunia(*n) for _ in p)
        for i in range(1, len(p) - 1):
            idx.extend((d, d + i, d + i + 1))
    h = tebal / 2
    bidang([(x, y, h) for x, y in titik], (0, 0, 1))
    bidang([(x, y, -h) for x, y in reversed(titik)], (0, 0, -1))
    for (x1, y1), (x2, y2) in zip(titik, titik[1:] + titik[:1]):
        p = math.hypot(x2 - x1, y2 - y1)
        bidang([(x1, y1, -h), (x2, y2, -h), (x2, y2, h), (x1, y1, h)], ((y2 - y1) / p, (x1 - x2) / p, 0))
    return pos, nor, idx


def cakram(r, depan, y, arah=1):
    """Jendela: kubah pipih menghadap +z."""
    pos, nor, idx = [], [], []
    for i in range(9):
        t = i / 8 * math.pi / 2
        for s in range(33):
            a = 2 * math.pi * s / 32
            n = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))
            pos.append((r * n[0], y + r * n[1], depan + r * .35 * n[2]))
            nor.append(n)
    for i in range(8):
        for s in range(32):
            a = i * 33 + s
            idx += [a, a + 33, a + 1, a + 1, a + 33, a + 34]
    return pos, nor, idx


def gabung(*bagian):
    pos, nor, idx = [], [], []
    for p, n, i in bagian:
        d = len(pos)
        pos += p
        nor += n
        idx += [d + k for k in i]
    return pos, nor, idx


sirip = [(.42, .55), (.95, .1), (.95, .75), (.45, 1.55)]
BAGIAN = [
    ('Badan', (.93, .93, .95), .1, .35, putar([(.42, .5), (.47, .9), (.5, 1.5), (.5, 2.4), (.47, 2.95)])),
    ('Hidung', (.85, .05, .02), .1, .35, putar([(.47, 2.95), (.4, 3.35), (.28, 3.75), (.13, 4.08), (.03, 4.24), (.0001, 4.25)])),
    ('Pita', (.1, .11, .16), .3, .4, putar([(.5, 1.62), (.515, 1.63), (.515, 1.77), (.5, 1.78)])),
    ('Sirip', (.85, .05, .02), .1, .4, gabung(*[prisma(sirip, .07, math.pi / 4 + k * math.pi / 2) for k in range(4)])),
    ('Nosel', (.3, .31, .35), .9, .3, putar([(.0001, .3), (.2, .3), (.36, 0), (.39, 0), (.24, .34), (.25, .5), (.42, .5)])),
    ('Bingkai jendela', (.55, .57, .62), .9, .25, cakram(.24, .455, 2.35)),
    ('Jendela', (.02, .18, .6), .2, .05, cakram(.18, .49, 2.35)),
]

biner, views, accs, mats, prims = b'', [], [], [], []
for nama, warna, logam, kasar, (pos, nor, idx) in BAGIAN:
    for data, tipe, komp, target in ((pos, 'VEC3', 5126, 34962), (nor, 'VEC3', 5126, 34962), (idx, 'SCALAR', 5125, 34963)):
        isi = struct.pack(f'<{len(data)}I', *data) if tipe == 'SCALAR' else b''.join(struct.pack('<3f', *v) for v in data)
        views.append({'buffer': 0, 'byteOffset': len(biner), 'byteLength': len(isi), 'target': target})
        acc = {'bufferView': len(views) - 1, 'componentType': komp, 'count': len(data), 'type': tipe}
        if data is pos:
            acc['min'] = [min(v[k] for v in pos) for k in range(3)]
            acc['max'] = [max(v[k] for v in pos) for k in range(3)]
        accs.append(acc)
        biner += isi
    n = len(accs)
    mats.append({'name': nama, 'doubleSided': True,
                 'pbrMetallicRoughness': {'baseColorFactor': [*warna, 1], 'metallicFactor': logam, 'roughnessFactor': kasar}})
    prims.append({'attributes': {'POSITION': n - 3, 'NORMAL': n - 2}, 'indices': n - 1, 'material': len(mats) - 1})

gltf = json.dumps({
    'asset': {'version': '2.0', 'generator': 'crootss roket.py', 'copyright': 'crootss'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'Roket'}],
    'meshes': [{'primitives': prims}], 'materials': mats, 'accessors': accs,
    'bufferViews': views, 'buffers': [{'byteLength': len(biner)}],
}, separators=(',', ':')).encode()
gltf += b' ' * (-len(gltf) % 4)
keluar = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'roket.glb')
with open(keluar, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(gltf) + 8 + len(biner)))
    f.write(struct.pack('<I4s', len(gltf), b'JSON') + gltf)
    f.write(struct.pack('<I4s', len(biner), b'BIN\0') + biner)
print(f'{keluar}: {os.path.getsize(keluar)} byte')
