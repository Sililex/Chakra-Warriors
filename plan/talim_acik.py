"""Konoha 3. talim sahasinin cevresindeki orman acikligi (2026-12-31, kullanici: "guzel acik alan, kor etme fazla agacla"): 29 Aralik'ta orman sur dibine kadar
indirilince saha agaclarin altinda kalmisti. Acikligin icindeki agac / cali kalkar, kenar seyrelir, zemin cayir olur, koy yolundan kapiya patika boyanir,
cayira kir cicegi serpilir; arazi degisen seritte esya yeni zemine oturur. Ust uste kosulabilir (cicek ikinci kez dikilmez). Uretim: p20_konoha_dogu.py bittikten sonra.
Once godot/tests/dbg_zemin_dok.gd (yeni zemin). _tmp/sehir/konoha_zemin_once.bin = arazi degismeden onceki zemin (yoksa oturtma atlanir).   python plan/talim_acik.py"""
import json, os, zlib, math, random, numpy as np, scipy.ndimage as nd
KOK = 'D:/Naruto 3D Game/'; OUT = KOK + 'godot/data/world/parsel/'; CX, CZ = 150., 1080.   # saha ortasi (dunya)
P = json.load(open(OUT + 'parsel.json', encoding='utf8')); X0, Z0, B, RES, N = P['x0'], P['z0'], P['boyut'], P['res'], P['n']; AD = P['ad']
def zemin(f): z = np.fromfile(f, '<f4'); k = z[:5].astype(float); return k, z[5:].reshape(int(k[4]), int(k[3]))
K0, ZH = zemin(KOK + '_tmp/sehir/konoha_zemin.bin'); ONCE = KOK + '_tmp/sehir/konoha_zemin_once.bin'; ZE = zemin(ONCE)[1] if os.path.exists(ONCE) else ZH
zem = lambda A, x, z: nd.map_coordinates(A, [(z - K0[1]) / K0[2], (x - K0[0]) / K0[2]], order=1, mode='nearest')
ss = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
def dis(x, z):   # acikligin kenarina uzaklik (icerisi eksi): yuvarlatilmis dikdortgen + dalga; yola dogru genis bogaz
    x, z = np.asarray(x, float), np.asarray(z, float); a, b = abs(x - CX) - 52, abs(z - CZ + 2) - 36; r = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - 26
    y = np.maximum(abs(x - 158) - (13 + .10 * np.maximum(1030 - z, 0)), np.maximum(z - 1040, 948 - z)); t = np.arctan2(z - CZ, x - CX); return np.minimum(r, y) + 5 * np.sin(3 * t + 1) + 3.5 * np.sin(7 * t) + 2 * np.sin(13 * t + 2)
YOL = np.array([(168, 951), (164, 972), (156, 995), (153, 1015), (149, 1030), (150, 1036)], float); YOL = np.array([YOL[i] + (YOL[i + 1] - YOL[i]) * t for i in range(len(YOL) - 1) for t in np.linspace(0, 1, 12)])
yolu = lambda x, z: np.min(np.hypot(np.asarray(x, float)[..., None] - YOL[:, 0], np.asarray(z, float)[..., None] - YOL[:, 1]), -1)
def golde(x, z): px, pz = (CX - x) / 50, (z - CZ - 31) / 9.5; t = np.arctan2(pz, px); return np.hypot(px, pz) / (1 + .1 * np.sin(2 * t + .6) + .07 * np.sin(5 * t + 1.2)) < 1.12
pl = lambda a: (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes(); OT = ('gc_', 'grass'); CICEK = [AD.index(a) for a in ('gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c', 'gc_clover_patch', 'gc_grass_seedhead') if a in AD]
D = {f: open(OUT + f'kare_{f:02d}.bin', 'rb').read() for f in {k['f'] for k in P['kare']}}; Y = {}; top = [0, 0, 0]; R = np.random.default_rng(77)
for j in P['kare']:
    f = j['f']; ham = D[f][j['o']:j['o'] + j['l']]; ox, oz = X0 + j['k'][0] * B, Z0 + j['k'][1] * B; Y.setdefault(f, [[], 0])
    if ox < CX + 150 and ox + B > CX - 150 and oz < CZ + 150 and oz + B > CZ - 170:
        b = zlib.decompress(ham); n = N * N; a = 6 * n; nb, nk = j['buyuk'], j['kucuk']; m = nb + nk; assert a + 13 * m == len(b); M = np.frombuffer(b, 'u1', 4 * n, 2 * n).reshape(4, N, N).astype(float).copy()
        gx, gz = np.meshgrid(ox + np.arange(N) * RES, oz + np.arange(N) * RES); d = dis(gx, gz); ic = 1 - ss(-3, 9, d); yy = yolu(gx, gz) + 1.2 * np.sin(gx * .9) * np.sin(gz * .7); yk = .9 * (1 - ss(1.4, 3.6, yy))
        M[0] = M[0] * (1 - ic); M[1] = np.maximum(M[1] * (1 - ic), 15 * yk); M[3] = np.maximum(M[3], 9 * ic) * (1 - np.clip(yk, 0, 1)); M = np.round(M).clip(0, 15).astype('u1')
        u = lambda i: np.frombuffer(b, 'u1', m, a + 2 * i * m).astype(np.int64) | (np.frombuffer(b, 'u1', m, a + (2 * i + 1) * m).astype(np.int64) << 8)
        S = [u(i) for i in range(6)]; son = np.frombuffer(b, 'u1', m, a + 12 * m).copy(); x, z = S[1] / 43. + ox - 200, S[2] / 43. + oz - 200; ad = np.array([AD[i] for i in S[0]]); d = dis(x, z); ot = np.array([s.startswith(OT) for s in ad], bool)
        zar = ((x * 7.31 + z * 3.17) % 1); saha_ = (abs(x - CX) < 46) & (abs(z - CZ) < 44); sil = np.where(ot, (d < 4) & (saha_ | np.char.find(ad, 'fern') .__ge__(0) | np.char.find(ad, 'mush').__ge__(0) | np.char.find(ad, 'litter').__ge__(0) | np.char.find(ad, 'moss').__ge__(0)), (d < 7) | ((d < 26) & (zar < .55 * (1 - (d - 7) / 19)))) | (yolu(x, z) < 3.2) & (z < 1040)
        dy = zem(ZH, x, z) - zem(ZE, x, z); S[3] = np.clip(np.round(S[3] + dy * 50), 0, 65535).astype(np.int64); top[0] += int(sil.sum()); top[1] += int((abs(dy) > .05).sum())
        kal = ~sil; nb2 = int(kal[:nb].sum()); ek = []
        if not j.get('talim_cicek'):
            for _ in range(2600):
                cx, cz = R.uniform(CX - 95, CX + 95), R.uniform(CZ - 125, CZ + 80)
                if not (ox <= cx < ox + B and oz <= cz < oz + B): continue
                q = math.sin(cx * .11 + 1) * math.sin(cz * .13) + .4 * math.sin(cx * .31 + cz * .23)
                if dis(cx, cz) > 2 or q < .45 or golde(cx, cz) or yolu(np.array(cx), np.array(cz)) < 3.5 or (abs(cx - CX) < 44 and -44 < cz - CZ < 18 and R.random() < .8) or (abs(cx - CX) < 18 and -50 < cz - CZ < 16): continue
                ek.append((R.choice(CICEK), round((cx - ox + 200) * 43), round((cz - oz + 200) * 43), round((float(zem(ZH, np.array([cx]), np.array([cz]))[0]) - .04 + 100) * 50), round(R.uniform(0, 6.28) * 10000), round(R.uniform(1.1, 1.8) * 2000), 0))
            j['talim_cicek'] = 1; top[2] += len(ek)
        ek = np.array(ek, np.int64).reshape(-1, 7); S = [np.r_[s[kal], ek[:, i]] for i, s in enumerate(S)]; son = np.r_[son[kal], ek[:, 6].astype('u1')]; j['buyuk'], j['kucuk'] = nb2, len(son) - nb2
        b = b[:2 * n] + M.tobytes() + b''.join(pl(s) for s in S) + son.tobytes(); ham = zlib.compress(b, 7); j['l'] = len(ham); j['n'] = len(b)
        print(j['k'], 'silinen', int(sil.sum()), 'cicek', len(ek), 'kalan', len(son))
    j['o'] = Y[f][1]; Y[f][0].append(ham); Y[f][1] += len(ham)
print('silinen %d, yeniden oturan %d, cicek %d' % tuple(top))
if 'KURU' not in os.environ:
    for f, (L, _) in Y.items():
        if b''.join(L) != D[f]: open(OUT + f'kare_{f:02d}.bin', 'wb').write(b''.join(L)); print('yazildi', f)
    json.dump(P, open(OUT + 'parsel.json', 'w'), separators=(',', ':'))
    if os.path.exists(ONCE): os.replace(ONCE, ONCE + '.kullanildi')   # ikinci kosuda esya bir daha kaydirilmasin
