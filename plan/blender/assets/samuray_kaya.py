"""Samuray Koprusu cevresi (bolum 208): kivrimli sari yar (sk_yar_a/b, 44x48 m, on yuz -Y, orijin dipte), yuvarlak sivri koni kayalar (sk_sivri_a/b/c), yara tutunan kokler (sk_kok, ustu z=0).
Doku _tmp/assets/tex/sk_sari.png, sk_kabuk.png. blender -b --python samuray_kaya.py"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V
from mathutils import noise
import asset_kit as K, _cliff_kit as C


def orgu(r, ad, m, G, uv, kapali=False, smooth=True):   # G[i][j] nokta izgarasi
    bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); W = [[bm.verts.new(p) for p in s] for s in G]; n = len(G); k = len(G[0])
    for i in range(n - 1):
        for j in range(k if kapali else k - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; f = bm.faces.new([W[a][b % k] for a, b in q])
            for l, (a, b) in zip(f.loops, q): l[u].uv = uv(a, b)
    if kapali: bm.faces.new(W[-1])
    return K.mesh_obj(r, ad, bm, m, col=True, smooth=smooth)


def yar(t):   # dikey yuvarlak kivrimlar + derin yariklar; ustu hafif geriye yatik
    s = 5. + t * 31; H, W = 48., 44.; G = []
    for i in range(27):
        z = -4 + (H + 4) * i / 26; S = []
        for j in range(45):
            x = -W / 2 + W * j / 44; e = min(1, (22 - abs(x)) / 5); w = x + z * .16 + 9 * noise.noise(V((x * .05, z * .04, s))); kv = 1 - abs(noise.noise(V((w * .115, z * .012, s)))) * 2.6; kv2 = 1 - abs(noise.noise(V((w * .3, z * .05, s + 4)))) * 2
            bs = .5 + .5 * math.tanh(3 * noise.noise(V((x * .05, z * .13, s + 20)))); y = -6.5 * max(0, kv) * (.35 + .65 * e) - 1.5 * kv2 - 2.4 * bs - 1.6 * noise.noise(V((x * .16, z * .16, s + 9))) + (z / H) * 6 + 9 * max(0, z / H - .84); kb = 5 * math.exp(-max(0, z) / 6); u = H + 4 * noise.noise(V((x * .09, s, 2)))
            S.append((x, y - kb, min(z, u)))
        G.append(S)
    G.append([(x, y + 7, z + .5) for x, y, z in G[-1]]); G.append([(x, y + 9, z - 9) for x, y, z in G[-1]]); return G


def sivri(h, r, t):
    G = []; n = 20
    for i in range(17):
        q = 1 - (1 - i / 16) ** 1.35; z = -5 + (h + 5) * q; S = []; rr = r * (1 - max(0, z / h) ** 2.4) ** .55 * (1 + .18 * math.exp(-max(0, z) / 4)) + .05
        for j in range(n): a = j * math.tau / n; d = V((math.cos(a), math.sin(a), 0)); k = 1 + .42 * noise.noise(V((d.x * 1.5, d.y * 1.5, z * .07 + t * 13))) + 0.17 * noise.noise(V((d.x * 4, d.y * 4, z * .16 + t))); S.append((d.x * rr * k + .9 * math.sin(z * .12 + t) * q, d.y * rr * k, z))
        G.append(S)
    return G


def kok(r, m, R):   # kalin kokler yar yuzunden asagi akar
    for i in range(9):
        a = -1.25 + 2.5 * i / 8 + R.uniform(-.12, .12); p = V((math.sin(a) * 1.1, -math.cos(a) * .9, .6)); P = [p.copy()]; y = R.uniform(7, 15); yon = V((math.sin(a) * 1.2, -.7, -.35)); n = 11
        for k in range(n): yon = yon.lerp(V((math.sin(a) * .35 + R.uniform(-.5, .5), R.uniform(-.1, .12), -1)), .42); p = p + yon.normalized() * y / n; P.append(p.copy())
        G = []
        for k, q in enumerate(P):
            t = (P[min(k + 1, n)] - P[max(k - 1, 0)]).normalized(); c = t.to_track_quat('Z', 'Y'); g = .62 * (1 - k / (n + .6)) ** .8; G.append([q + c @ V((math.cos(w) * g, math.sin(w) * g, 0)) for w in [j * math.tau / 7 for j in range(7)]])
        orgu(r, 'k%d' % i, m, G, lambda a, b: (b / 7 * .5, a * .12), True)


for n, G in (('yar_a', lambda: yar(0)), ('yar_b', lambda: yar(1)), ('sivri_a', lambda: sivri(30, 8.5, 1)), ('sivri_b', lambda: sivri(21, 7, 2)), ('sivri_c', lambda: sivri(12, 5, 3)), ('kok', None)):
    K.reset(); ad = 'sk_' + n; r = K.root(ad)
    if G: g = G(); m = K.mat_tex('sk_sari', normal=False); orgu(r, 'g', m, g, (lambda a, b: (b / 44 * 3, a / 26 * 3)) if n[0] == 'y' else (lambda a, b: (b / 20 * 2.5, a / 16 * 1.6)), n[0] == 's')
    else: kok(r, K.mat_tex('sk_kabuk', normal=False), random.Random(5))
    C.finish(r, ad, views=((20, 12), (-35, 16), (70, 10)))
print('KAYA_OK')
