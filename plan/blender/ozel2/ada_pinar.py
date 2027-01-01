"""Kabuk Pinari: ada kaplumbagasinin tepesinden dort basamakla inen kendi tasarimimiz olan dere + ayak havuzu -> oz_ada_pinar.glb (tek malzeme ADA_su).
Bicim plan/ada_kabuk.py'deki yataktan olculur, koordinat kaplumbagayla ayni (0,0,0'a konur). UV: x 0..1 en, y akis boyu (m); COLOR.r dikligi, g kopuk, b kenar.
Kullanim: blender -b -t 2 --python plan/blender/ozel2/ada_pinar.py"""
import bpy, sys, os, re, math, hashlib, numpy as np
sys.path.insert(0, 'D:/Naruto 3D Game/plan'); from ada_kabuk import *
D = 'D:/Naruto 3D Game/godot/assets/world_bl/ozel2/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; V, F, UV, C = [], [], [], []


def izgara(P, U, R):
    n, m = P.shape[:2]; k = len(V); V.extend(P.reshape(-1, 3).tolist()); UV.extend(U.reshape(-1, 2).tolist()); C.extend(R.reshape(-1, 3).tolist())
    for i in range(n - 1):
        for j in range(m - 1): a = k + i * m + j; F.append((a, a + 1, a + m + 1, a + m))


# 1) yatak boyunca kesit: su asagi akis yonunde hep iner; onundeki kaya yuksekse arkasinda birikir (basamaklardaki golcukler)
y = np.arange(34., HAVUZ[1] + HAVUZ[3] * .55, -.2); x = su_yolu(y); z = KAB(x, y); z = np.maximum.accumulate(z[::-1])[::-1] + .20; z[-1] = z[-2]; hz = float(KAB(-HAVUZ[2] * 1.12, HAVUZ[1])) - .32   # havuz yuzu
z = np.maximum(z, hz + .02); eg = np.clip(-np.gradient(z, .2) * -1, 0, None); eg = np.abs(np.gradient(z, .2)); K_ = np.ones(9) / 9; dik = np.clip((np.convolve(np.pad(eg, 4, mode='edge'), K_, 'valid') - .45) / 1.3, 0, 1)
P = np.stack([x, y - .55 * dik, z], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], int(s[-1] / .55)); P = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); dk = np.interp(q, s, dik)
vur = np.zeros(len(q)); son = np.flatnonzero((dk[:-1] > .3) & (dk[1:] <= .3))      # dususun bittigi yer: kopuk
for i in son: vur = np.maximum(vur, np.exp(-((q - q[i]) / 1.5) ** 2))
T = np.gradient(P[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.c_[-T[:, 1], T[:, 0]]; en = 3.5 - 1.1 * dk + .35 * np.sin(q * .8); m = 9; u = np.linspace(-1, 1, m); G, U, R = np.zeros((len(q), m, 3)), np.zeros((len(q), m, 2)), np.zeros((len(q), m, 3))
for j, a in enumerate(u):
    xy = P[:, :2] + N_ * (a * en)[:, None]; G[:, j, :2] = xy; kiv = .22 * dk * np.sin(q * .9 + a * 5) ; G[:, j, 1] -= kiv; G[:, j, 2] = P[:, 2] + .10 * (1 - a * a) - .05 * abs(a) ** 4 * (1 - dk); U[:, j] = np.stack([np.full(len(q), (a + 1) / 2), q], 1); R[:, j] = np.stack([dk, vur, np.full(len(q), abs(a) ** 3)], 1)
izgara(G, U, R)
# 2) ayak havuzu: yayvan elips, dere girisinde kopuk halkasi
gx, gy = P[-1, 0], P[-1, 1]; ha, hr = np.linspace(0, 2 * np.pi, 41), np.linspace(0, 1.08, 9); G, U, R = np.zeros((41, 9, 3)), np.zeros((41, 9, 2)), np.zeros((41, 9, 3))
for i, a in enumerate(ha):
    for j, r in enumerate(hr): X, Y = HAVUZ[0] + math.cos(a) * r * HAVUZ[2], HAVUZ[1] + math.sin(a) * r * HAVUZ[3]; d = math.hypot(X - gx, Y - gy); G[i, j] = X, Y, hz; U[i, j] = i / 40, d; R[i, j] = 0, max(0, 1 - abs(d - 1.2) / 2.1), max(0, (r - .8) / .28)
izgara(G, U, R)
me = bpy.data.meshes.new('pinar'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('pinar', me); sc.collection.objects.link(o); me.shade_smooth(); v = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', v)
nz = np.array([p.normal.z for p in me.polygons]); print('yukari bakan', (nz > 0).mean()); ters = [i for i, p in enumerate(me.polygons) if p.normal.z < 0]
for i in ters: me.polygons[i].flip()
me.loops.foreach_get('vertex_index', v); w = me.uv_layers.new(name='UV'); w.data.foreach_set('uv', (np.array(UV)[v] * np.array([1, -1]) + np.array([0, 1])).ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.c_[np.clip(np.array(C), 0, 1), np.ones(len(C))][v].ravel())
mt = bpy.data.materials.new('ADA_su'); me.materials.append(mt); ad = 'oz_ada_pinar.glb'
bpy.ops.export_scene.gltf(filepath=D + ad, export_format='GLB', export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
i_ = open(D + 'oz_kaplumbaga.glb.import', encoding='utf8').read(); i_ = re.sub(r'\nuid="[^"]*"', '', i_).replace('oz_kaplumbaga.glb', ad).replace('ADA_tek', 'ADA_su'); i_ = re.sub(r'-[0-9a-f]{32}\.scn', '-' + hashlib.md5(('res://assets/world_bl/ozel2/' + ad).encode()).hexdigest() + '.scn', i_); open(D + ad + '.import', 'w', encoding='utf8', newline='\n').write(i_)
print('PINAR', len(V), 'kose', len(F), 'yuz', 'kot %.1f -> %.1f' % (P[0, 2], P[-1, 2]), 'havuz %.1f' % hz, 'basamak', len(son), 'uzunluk %.0f' % q[-1])
