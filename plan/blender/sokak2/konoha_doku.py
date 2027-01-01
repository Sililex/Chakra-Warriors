"""Konoha sokak takımının dokusu: konoha2 atlası + 葉 / 火 yazılı kareler (Konoha binalarının atlasına dokunmaz)"""
import os, re, sys, numpy as np
from PIL import Image
sys.path.insert(0, 'D:/Naruto 3D Game/plan/blender/ortak_ev'); sys.argv = ['x', 'hicbiri']; import koy_yazi as y
B = 'D:/Naruto 3D Game/plan/blender/'; T = B + 'konoha2/tex_sokak/'; os.makedirs(T, exist_ok=True); A = np.asarray(Image.open(B + 'konoha2/tex/parca.png').convert('RGB'), float).copy() / 255; q = A.shape[0] // 4; xx = np.arange(q) / q
A[3 * q:, q:2 * q] = (y.muhur(q, '火') * (.95 + .05 * np.sin(xx * 40)))[..., None]; m = y.muhur(q // 2, '葉')[..., None]; [A.__setitem__((slice(q + a * q // 2, q + a * q // 2 + q // 2), slice(q + b * q // 2, q + b * q // 2 + q // 2)), y.muhur(q // 2, s)[..., None]) for a, b, s in ((0, 0, '茶'), (0, 1, '麺'), (1, 0, '花'), (1, 1, '葉'))]
P = Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8')); P.save(T + 'parca.png'); [Image.open(B + k + '/tex/' + a + '.png').convert('RGB').save(T + a + '.png') for a, k in (('siva', 'konoha2'), ('beton', 'konoha2'), ('kaya', 'kiri2'))]
z = Image.new('RGB', (1024, 4096)); [z.paste(Image.open(T + a + '.png').resize((1024, 1024), Image.LANCZOS), (0, 1024 * i)) for i, a in enumerate(('siva', 'kaya', 'beton', 'parca'))]
D = 'D:/Naruto 3D Game/godot/assets/world_bl/sokak/konoha/'; os.makedirs(D, exist_ok=True); z.save(D + 'sk_konoha_dizi.png'); s = open('D:/Naruto 3D Game/godot/assets/world_bl/kiri2/ki_dizi.png.import', encoding='utf8').read(); s = re.sub(r'\nuid=.*|\npath.*|\ndest_files=.*', '', s).replace('kiri2/ki_dizi.png', 'sokak/konoha/sk_konoha_dizi.png'); open(D + 'sk_konoha_dizi.png.import', 'w', encoding='utf8', newline='\n').write(s); print('KONOHA_DOKU_OK', z.size)
