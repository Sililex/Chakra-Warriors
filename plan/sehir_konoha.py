"""KONOHA YERLESIM PLANI (2026-12-19): DUZENLI sehir: dumduz ana cadde, dik bulvarlar, esit adalar, yola hizali sira evler (rastgele sokak / yon / aralik yok).
Cikti: godot/data/world/sehir/konoha.json + konoha_yol.bin (1 m sokak mesafesi, int8 / 20). Yerel koordinat konoha_bl.gd ile ayni (x dogu, z guney)."""
import json, math, random, re, struct, sys, os
import numpy as np
from scipy import ndimage as nd
KOK = 'D:/Naruto 3D Game/'; R = random.Random(41); kod = open(KOK + 'godot/scripts/world/konoha_bl.gd', encoding='utf8').read(); olcu = open(KOK + 'godot/scripts/world/k3_olcu.gd', encoding='utf8').read(); olcu2 = open(KOK + 'godot/scripts/world/k2_olcu.gd', encoding='utf8').read()
FP = {k: tuple(map(float, v.split(','))) for k, v in re.findall(r'"(k(?:onoha|2|3)_\w+)": \[([-\d., ]+)\]', kod[kod.index('var FP := {'):kod.index('const HOMES')] + olcu[:olcu.index('const YUK')] + olcu2[:olcu2.index('const YUK')])}
XM, ZM, W, H = -800, -700, 1601, 1461; X, Z = np.meshgrid(np.arange(W) + XM, np.arange(H) + ZM); CCZ = -700.; WALL = (0., -60., 800.); HILL = (-470., -160.); ARENA = (290., 512.)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
nehir = lambda z: 380 + 40 * np.sin(np.asarray(z, float) / 150) + ss(-200, 700, z) * 30
ana = lambda z: 0.   # ana cadde dumduz: kapidan Hokage binasina
D = np.hypot(X, Z - CCZ); DW = np.hypot(X - WALL[0], Z - WALL[1]); DR = X - nehir(Z); HD = np.hypot(X - HILL[0], Z - HILL[1])
UCH = (Z > -316) & (Z < 350) & (DR > 28) & (DR < 211)
ALAN = (D > 531.5) & (DW < 786) & (np.abs(DR) > 25) & ~UCH & (HD > 106) | (Z > -304) & (Z < 324) & (DR > 38) & (DR < 199) & (Z > -690)   # K1 duzlugu
MAH = [(a, float(b), float(c)) for a, b, c in re.findall(r'\["(\w+)", Vector2\((-?\d+), (-?\d+)\)\]', kod[kod.index('const MAH :='):kod.index('const MAH_EV')])]


def mah(x, z):
    if -316 < z < 345 and 28 < x - float(nehir(z)) < 211: return 'uchiha'
    return min(MAH, key=lambda m: (x - m[1]) ** 2 + (z - m[2]) ** 2)[0]


# ---- sabit yapilar (simge / mekan): glb sinirindan taban izi
def sinir(nm):
    for d in ('konoha2', 'konoha', 'common'):
        p = KOK + f'godot/assets/world_bl/{d}/{nm}.glb'
        if os.path.exists(p): break
    else: return None
    b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for n in j['nodes']:
        if 'mesh' not in n or 'col' in n.get('name', '').lower(): continue
        t, s = np.array(n.get('translation', (0, 0, 0))), np.array(n.get('scale', (1, 1, 1)))
        for q in j['meshes'][n['mesh']]['primitives']:
            a = j['accessors'][q['attributes']['POSITION']]; u, v = np.array(a['min']) * s + t, np.array(a['max']) * s + t; lo, hi = np.minimum(lo, np.minimum(u, v)), np.maximum(hi, np.maximum(u, v))
    return lo[0], hi[0], lo[2], hi[2]


SABIT = [('konoha_hyuga_compound', -430, 270, 0), ('konoha_academy', -240, 630, 0), ('konoha_contract_hall', 34.2, 51.8, math.pi / 2), ('konoha_scrolls', ana(49) - 8.6, 49, math.pi / 2), ('konoha_graveyard', -600, 150, 0), ('konoha_invest_plot', -330, 430, 0), ('konoha_invest_plot', 210, 660, 0), ('konoha_invest_plot', -520, 540, 0), ('konoha_dojo', -140.5, 510.5, math.pi / 2), ('konoha_forge', 140, 470, 0), ('konoha_fish_market', float(nehir(470)) - 30, 470, math.pi / 2), ('konoha_orphan_shelter', -670.1, 299.1, -.9708), ('konoha_gate_guard_booth', 13, 726, 0), ('konoha_academy_swing_tree', -190, 646, .4), ('konoha_naka_shrine', float(nehir(150)) + 150, 150, -math.pi / 2), ('konoha_uchiha_police', float(nehir(-60)) + 50, -60, -math.pi / 2)]
DOLU = np.zeros((H, W), bool); SAB = []   # dolu hucre


def kose(x, z, yaw, x0, x1, z0, z1):
    c, s = math.cos(yaw), math.sin(yaw); return [(x + a * c + b * s, z - a * s + b * c) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


def maske(x, z, yaw, x0, x1, z0, z1, pay=0.):   # donuk dikdortgenin hucreleri
    q = kose(x, z, yaw, x0 - pay, x1 + pay, z0 - pay, z1 + pay); a0, a1 = int(min(p[0] for p in q)) - 1 - XM, int(max(p[0] for p in q)) + 2 - XM; b0, b1 = int(min(p[1] for p in q)) - 1 - ZM, int(max(p[1] for p in q)) + 2 - ZM
    if a0 < 0 or b0 < 0 or a1 >= W or b1 >= H: return None
    dx, dz = X[b0:b1, a0:a1] - x, Z[b0:b1, a0:a1] - z; c, s = math.cos(yaw), math.sin(yaw); u, v = dx * c - dz * s, dx * s + dz * c
    return (slice(b0, b1), slice(a0, a1)), (u >= x0 - pay) & (u <= x1 + pay) & (v >= z0 - pay) & (v <= z1 + pay)


for nm, x, z, yaw in SABIT:
    b = sinir(nm); s, m = maske(x, z, yaw, *b, pay=1.5); DOLU[s] |= m; SAB.append((nm, kose(x, z, yaw, *b)))
DOLU |= (np.hypot(X - ARENA[0], Z - ARENA[1]) < 66); DOLU |= (np.abs(X + 240) < 19) & (np.abs(Z - 592) < 13)   # arena, akademi talim avlusu
YOL, KAV = [], []; MES = np.full((H, W), -6., np.float32)


def egri(p, adim=4.):
    p = [np.array(q, float) for q in p]; o = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; n = max(2, int(np.hypot(*(c - b)) / adim))
        for k in range(n):
            t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [p[-1]])


def ciz(p, hw):
    for a, b in zip(p, p[1:]):
        pad = hw + 6; x0, x1 = max(0, int(min(a[0], b[0]) - pad) - XM), min(W, int(max(a[0], b[0]) + pad) + 2 - XM); z0, z1 = max(0, int(min(a[1], b[1]) - pad) - ZM), min(H, int(max(a[1], b[1]) + pad) + 2 - ZM)
        if x1 <= x0 or z1 <= z0: continue
        s = (slice(z0, z1), slice(x0, x1)); ab = b - a; t = np.clip(((X[s] - a[0]) * ab[0] + (Z[s] - a[1]) * ab[1]) / max(ab @ ab, 1e-4), 0, 1); MES[s] = np.maximum(MES[s], hw - np.hypot(X[s] - a[0] - ab[0] * t, Z[s] - a[1] - ab[1] * t))


def yol(p, hw, tur):
    p = np.asarray(p, float); YOL.append([p, hw, tur]); ciz(p, hw)



# ---- IZGARA: bulvar (B) + sokak; ada ici iki sira ev + agacli avlu
# onayli ornek mahallenin tarifi (konoha2/mahalle.py): caddeye kosut dar sokaklar, iki yanda yuksek karisik binalar, arada buyuk agacli avlu
XL = [(47.5 * k, 2 if k == 0 else int(k % 4 == 0)) for k in range(-16, 17)]
ZL = [(z, int((z - 126) % 152 == 0)) for z in range(-634, 735, 76)]; HW = {0: 4.2, 1: 5., 2: 6.2}; GERI = {0: .6, 1: 4.4, 2: .6}; KOPRU = [430., 278., 126.]
yol(np.array([(0., z) for z in np.arange(738, -168, -4.)]), 6.2, 'ana')
SAG = ALAN & ~DOLU


def acik(a, b, hw):   # sokak parcasi: simge yapiya, surlara, nehre girmeyen kesimler
    a, b = np.array(a, float), np.array(b, float); n = max(2, int(np.hypot(*(b - a)) / 4)); P = [a + (b - a) * i / n for i in range(n + 1)]; run = []; L = []
    for p in P:
        i, j = int(round(p[0])) - XM, int(round(p[1])) - ZM; w = int(hw) + 1
        ok = 0 <= i - w and i + w < W and 0 <= j - w and j + w < H and SAG2[max(0, j - w):j + w + 1, max(0, i - w):i + w + 1].all()
        if ok: run.append(p)
        else:
            if len(run) > 5: L.append(np.array(run))
            run = []
    if len(run) > 5: L.append(np.array(run))
    return L


SAG2 = (D > 524) & (DW < 776) & ((DR < -18) | (DR > 18)) & ~((Z > -322) & (Z < 356) & (DR > 18) & (DR < 217)) & (HD > 102) & ~DOLU
for x, b in XL:
    if b != 2:
        for p in acik((x, -700), (x, 745), HW[b]): yol(p, HW[b], 'cadde' if b else 'sokak')
for z, b in ZL:
    for p in acik((-780, z), (780, z), HW[b]): yol(p, HW[b], 'cadde' if b else 'sokak')
KAV = [(x, z) for x, b in XL for z, c in ZL if b and c and -770 < x < 770 and SAG2[min(H - 1, max(0, z - ZM)), int(x) - XM]]
yol(np.array([(770 * math.sin(a), -60 + 770 * math.cos(a)) for a in np.arange(-2.3, 2.3, .006)]), 3.6, 'sur')
yol(np.array([(float(nehir(z)) - 21.5, z) for z in np.arange(-640, 650, 4.)]), 3., 'kiyi'); yol(np.array([(float(nehir(z)) + 21.5, z) for z in np.arange(352, 650, 4.)]), 3., 'kiyi')
yol(np.array([(527 * math.sin(a), CCZ + 527 * math.cos(a)) for a in np.arange(-1.5, 1.5, .008)]), 4.2, 'halka')
# Uchiha semti: surun icinde uc kosut sokak + esit arali dik gecitler
UO = (62., 118., 174.); UZ = [-246., -184., -122., -60., 2., 64., 126., 188., 250., 300.]; ux = lambda z, o: float(nehir(z)) + o
for o, hw in zip(UO, (2.8, 4.4, 2.8)): yol(np.array([(ux(z, o), z) for z in np.arange(-290, 316, 4.)]), hw, 'cadde' if o == 118 else 'sokak')
for z in UZ: yol(np.array([(ux(z, o), z) for o in np.arange(40, 198, 4.)]), 2.8, 'sokak')
yol(np.array([(ux(278, o), 278.) for o in np.arange(27, 64, 4.)]), 3.6, 'sokak'); yol(np.array([(ux(126, o), 126.) for o in np.arange(27, 64, 4.)]), 3.6, 'sokak')
MEYDAN = [('kapi', 0, 712, 24, 14), ('uchiha', ux(126, 118), 126, 14, 14), ('carsi', -45, 563, 38, 16), ('kuyu', -190, 278, 17, 17), ('agac', 190, 278, 17, 17), ('iskele', float(nehir(278)) - 38, 278, 13, 17), ('akademi', -240, 662, 26, 8), ('hyuga', -380, 430, 17, 17), ('kuzey', 0, 126, 18, 17), ('zanaat', 190, 430, 17, 17), ('dogu', 640, 430, 17, 17), ('mezar', -570, 126, 16, 16), ('arena', 290, 596, 24, 10), ('sur_bati', -570, 278, 16, 16), ('dere', 190, 126, 16, 16)]
for ad, x, z, a, b in MEYDAN: MES = np.maximum(MES, np.clip(np.minimum(a - np.abs(X - x), b - np.abs(Z - z)), -6, 6).astype(np.float32))
SET = []
for k, r in enumerate((520., 470., 420., 370., 320., 270.)): SET.append((np.array([((r - 6) * math.sin(a), CCZ + (r - 6) * math.cos(a)) for a in np.arange(-1.5, 1.5, 4. / (r - 6))]), 3., 10. + 4 * k, r))
# ---- YAPILAR
BL = ['flora_broadleaf_' + c for c in 'abc']; YAPI = []; AGAC = []; DOL2 = DOLU | ~ALAN; SOK = MES > -.15; OTO = np.zeros((H, W), bool); RENK = 1
DUKKAN = ['konoha_hotel', 'konoha_dango_shop', 'konoha_weapon_shop', 'konoha_bookshop', 'konoha_tailor', 'konoha_ramen', 'konoha_bbq', 'konoha_florist', 'konoha_pharmacy', 'konoha_teahouse', 'konoha_gamble', 'konoha_inn']
# mahalle: bina agirliklari, cati renkleri (0 kirmizi, 1 mavi, 2 arduvaz, 3 petrol, 5 kahve, 6 haki), avlunun ikinci agaci
KARMA = dict(blok_a=13, blok_b=9, blok_c=10, blok_d=12, blok_e=8, ev_a=10, ev_b=10, ev_c=4, kule_gri=5, kule_kahve=3, yuvarlak_kat=10, sutunlu=5, kademeli=6, teras=5, koni_ev=4, kose=4, uzun=4)
SEMT = dict(carsi=(dict(sutunlu=10, blok_b=8, kose=6), (0,), 'flora_maple_b'), eski=(dict(ev_a=12, ev_b=12, ev_c=8, dar_ev=8), (0, 0, 0, 5), 'flora_maple_a'), kule=(dict(yuvarlak_kat=16, kule_gri=8, koni_ev=6), (0, 0, 1), 'flora_broadleaf_b'),
            zanaat=(dict(blok_c=10, uzun=10, kule_kahve=4, kure_depo=2), (0, 0, 6), 'flora_broadleaf_b'), bahce=(dict(ev_a=12, kanatli_ev=8, teras=8), (0, 0, 3), 'flora_sakura_a'), klan=(dict(kanatli_ev=14, ev_c=14, teras=8), (1, 2, 0), 'flora_pine_jp_a'), uchiha=({}, (0,), ''))


def desen(mh, n=14):
    w = dict(KARMA)
    for k, v in SEMT[mh][0].items(): w[k] = w.get(k, 0) + v
    L = []
    while len(L) < n:
        k = 'k2_' + R.choices(list(w), list(w.values()))[0]
        if k not in L[-2:]: L.append(k)
    return L


def dene(nm, x, z, yaw, y, tag, zorla=None, renk=(1, 0), kuru=False):
    f = FP[nm]; q = maske(x, z, yaw, f[0], f[1], -f[2], 0., .03)
    if q is None: return False
    s, m = q
    if (OTO[s] & m).any() or (SOK[s] & m).any() or (zorla is None and (DOL2[s] & m).any()) or (zorla is not None and not zorla(X[s][m], Z[s][m])): return False
    if kuru: return True
    OTO[s] |= m; YAPI.append([nm, round(x, 2), round(z, 2), round(yaw, 4), y, tag, *renk]); return True


def dizi(a, b, yuz, desen, kose, ara, geri, renk, y=6., tag='K1 ev'):   # a-b: yol kenari; evler iki uca tam oturur, aralik esit
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; n = np.array(yuz, float); yaw = math.atan2(n[0], n[1]); ax = np.array([math.cos(yaw), -math.sin(yaw)]); w = lambda q: 7. if q == 'AGAC' else FP[q][1] - FP[q][0]; l = [kose, kose] if kose else []; i = 0
    while sum(map(w, l)) + w(desen[i % len(desen)]) + ara * len(l) <= L: l.insert(len(l) - 1 if kose else len(l), desen[i % len(desen)]); i += 1
    if len(l) < 1 or sum(map(w, l)) > L: return 0
    g = (L - sum(map(w, l))) / max(1, len(l) - 1); g = min(g, ara + 2.5); t = (L - sum(map(w, l)) - g * (len(l) - 1)) / 2; k = 0
    for q in l:
        if q == 'AGAC':
            c = a + d * (t + 3.5) - n * 4.5; AGAC.append([R.choice(BL), round(float(c[0]), 1), round(float(c[1]), 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.9, 1.15), 2)]); t += 7 + g; continue
        c = a + d * (t + w(q) / 2) - n * geri - ax * ((FP[q][0] + FP[q][1]) / 2); k += dene(q, c[0], c[1], yaw, y, tag, None, renk if isinstance(renk[0], int) else (R.choice(renk[0]), 0 if 'kahve' in q else R.choice((1, 0)))); t += w(q) + g
    return k


# oyuncunun evi: carsinin bir sokak arkasi, onu guneye
EVYER = (-118.75, 430 - 5. - 5.6); f = FP['k3_oyuncu_ev']; s, m = maske(*EVYER, 0., f[0], f[1], -f[2], 5., .8); DOL2[s] |= m; SAB.append(('k3_oyuncu_ev', kose(*EVYER, 0., f[0], f[1], -f[2], 5.)))
# ANA CADDE: ornek resimdeki giris (kure depo + sutunlu solda, kahve kule sagda), sonra dukkan - yuksek bina sirali
CAD = 8.6


def cadde_koy(nm, yan, t):
    f = FP[nm]; w = f[1] - f[0]; yaw = -yan * math.pi / 2; off = (f[0] + f[1]) / 2 * (1 if yaw > 0 else -1)
    return dene(nm, yan * CAD, t - w / 2 + off, yaw, 6., 'çarşı' if 'konoha_' in nm else 'K1 ev', None, (0, 0)), t - w - 1.6


for yan in (-1, 1):
    l = ['k2_kure_depo', 'k2_sutunlu'] if yan < 0 else ['k2_kule_kahve', 'k2_blok_b']; dk = DUKKAN[::2] + DUKKAN[1::4] if yan < 0 else DUKKAN[1::2] + DUKKAN[::4]; ds = desen('carsi', 60)
    for i in range(60): l += dk[i:i + 1] + ds[i:i + 1]
    t = 694.
    while t > -158:
        for j in range(4):
            ok, t2 = cadde_koy(l[j], yan, t)
            if ok: l.pop(j); t = t2; break
        else: t -= 1.
# adalar
ADA = []; xs = [(-773, 0)] + XL; PARK = []; KORU = []; BOSTAN = []; OZEL = {}
for tur, L in dict(koru=((-238, 183), (-332, -46), (142, 221), (-618, -8), (-428, 544), (238, 69), (-618, 373), (600, 525), (142, 600), (-522, -236), (677, 107), (677, -198), (-142, 31)), bostan=((-522, 31), (-713, -84), (677, 335), (-428, 50), (-618, 450), (677, -46)), park=((-48, 487), (48, 259), (-238, 487), (-332, 335), (48, 31), (238, 183), (-428, 107), (-142, -46), (-618, 221), (520, 487), (677, 221), (-332, 107), (238, 335))).items():
    for p in L: OZEL[p] = tur
for (x0, b0), (x1, b1) in zip(XL, XL[1:]):
    for (z0, c0), (z1, c1) in zip(ZL, ZL[1:]):
        if x0 < 362 + 1 and x1 > 440 and z0 > -700: ADA_RIVER = True
        ax0, ax1, az0, az1 = x0 + HW[b0] + GERI[b0], x1 - HW[b1] - GERI[b1], z0 + HW[c0] + GERI[c0], z1 - HW[c1] - GERI[c1]; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if x0 == 0: ax0 = 22.
        if x1 == 0: ax1 = -22.
        i0, i1, j0, j1 = int(ax0) - XM, int(ax1) - XM, int(az0) - ZM, int(az1) - ZM
        if i0 < 0 or j0 < 0 or i1 >= W or j1 >= H: continue
        pay = float((ALAN & ~DOLU)[j0:j1, i0:i1].mean())
        if pay < .25 or (-316 < cz < 350 and cx > float(nehir(cz)) and cx < float(nehir(cz)) + 211): continue
        mh = mah(cx, cz); oz = None
        for p, q in OZEL.items():
            if abs(p[0] - cx) < (x1 - x0) / 2 and abs(p[1] - cz) < 38 and pay > .9: oz = q
        ADA.append((ax0, ax1, az0, az1, mh, oz, int(round((x0 + 800) / 95)) + int(round((z0 + 700) / 76)), b0, b1, c0, c1))
for ax0, ax1, az0, az1, mh, oz, no, b0, b1, c0, c1 in ADA:
    rk = (SEMT[mh][1], 0); cx, cz = (ax0 + ax1) / 2, (az0 + az1) / 2; a, b = (ax1 - ax0) / 2, (az1 - az0) / 2
    if oz == 'koru':
        tr = [['flora_broadleaf_a', 'flora_broadleaf_c'], ['flora_sakura_a', 'flora_sakura_b'], ['flora_maple_a', 'flora_broadleaf_a']][no % 3]; KORU.append((cx, cz, a, b))
        for i in range(int((2 * a - 6) // 11) + 1):
            for j in range(int((2 * b - 5) // 11) + 1): AGAC.append([tr[(i + j) % 2], round(ax0 + 4 + i * 11 + ((2 * a - 8) % 11) / 2, 1), round(az0 + 4 + j * 11 + ((2 * b - 8) % 11) / 2, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.9, 1.08), 2)])
        s, m = maske(cx, cz, 0., -a, a, -b, b); DOL2[s] |= m; continue
    if oz == 'bostan':
        BOSTAN.append((cx, cz, a - 1, b - 1, 0.)); s, m = maske(cx, cz, 0., -a, a, -b, b); DOL2[s] |= m; continue
    if oz == 'park':
        q = maske(cx, az1 - .4, 0., -10.6, 10.6, -20.6, .4)
        if not (DOL2[q[0]] & q[1]).any() and not (MES[q[0]][q[1]] > .6).any(): DOL2[q[0]] |= q[1]; PARK.append((round(cx, 1), round(az1 - .4, 1), 0.)); SAB.append(('park', kose(cx, az1 - .4, 0., -10.4, 10.4, -20.4, 0)))
    for x, n, cad in ((ax0, -1, ax0 == 22.), (ax1, 1, ax1 == -22.)):   # iki sira: yuzu kosut sokaklara
        if cad: continue
        l = desen(mh)
        l.insert(R.randrange(1, 3), 'AGAC')
        if R.random() < .4: l.insert(5, 'AGAC')
        dizi((x, az0 + .6), (x, az1 - .6), (n, 0), l, None, 1.7, 0., rk)
    z = az0 + 5.   # avlu: ortada buyuk agac sirasi
    while z < az1 - 3:
        x = cx + R.uniform(-2.2, 2.2); q = maske(x, z, 0., -1.3, 1.3, -1.3, 1.3)
        if q and not (OTO[q[0]] & q[1]).any() and not (DOL2[q[0]] & q[1]).any() and not (SOK[q[0]] & q[1]).any(): AGAC.append([SEMT[mh][2] if R.random() < .16 else R.choice(BL), round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.95, 1.35), 2)])
        z += R.uniform(8.5, 11.5)
# Uchiha siralari
for za, zb in zip([-300.] + UZ, UZ + [318.]):
    for o, hw, yon in ((62, 2.8, -1), (62, 2.8, 1), (118, 4.4, -1), (118, 4.4, 1), (174, 2.8, -1), (174, 2.8, 1)):
        oo = o + yon * (hw + .4); a, b = np.array([ux(za + 3, oo), za + 3.2]), np.array([ux(zb - 3, oo), zb - 3.2]); d = (b - a) / np.hypot(*(b - a)); n = np.array([d[1], -d[0]]) * -yon; n = n if n[0] * -yon > 0 else -n
        if zb - za > 20: dizi(a, b, n, ['k3_uchiha_a', 'k3_uchiha_b'], None, 2.6, 1.2, (0, 0))
# set teraslari: cephe yayi boyunca esit aralikli tek sira
for p, hw, y, r in SET:
    if r <= 300: continue
    zor = lambda a, b, r=r: bool(np.all((np.hypot(a, b - CCZ) < r - 2.6) & (np.hypot(a, b - CCZ) > r - 48.6) & (np.abs(np.hypot(a, b - CCZ) - (r - 6)) > 3.2) & (np.abs(a - nehir(b)) > 25) & (b > -690) & (np.hypot(a - HILL[0], b - HILL[1]) > 100) & (np.hypot(a / 1.6, b + 450) > 64) & np.all([np.abs(np.arctan2(a, b - CCZ) - sa) * r > 5.6 for sa in (0, -.62, .62, -1.15, 1.15)], axis=0)))
    L = ['k2_ev_a', 'k2_blok_a', 'k2_ev_b', 'k2_kademeli', 'k2_blok_c', 'k2_yuvarlak_kat', 'k2_blok_d']; th = -1.5; i = 0; rr = r - 9.9
    while th < 1.5:
        nm = L[i % 7]; f = FP[nm]; w = f[1] - f[0]; t = th + w / 2 / rr; yaw = t; off = (f[0] + f[1]) / 2
        if dene(nm, rr * math.sin(t) - math.cos(yaw) * off, CCZ + rr * math.cos(t) + math.sin(yaw) * off, yaw, y, 'K2 ev', zor, (0, 0)): th += (w + 1.2) / rr; i += 1
        else: th += 1. / rr
# bulvar agaclari: iki yanda, 16 m arayla
for p, hw, tr in YOL:
    if tr != 'cadde' or abs(p[0][0] - p[-1][0]) > 5 and abs(p[0][1] - p[-1][1]) > 5: continue
    d = (p[-1] - p[0]) / np.hypot(*(p[-1] - p[0])); n = np.array([-d[1], d[0]]); L = np.hypot(*(p[-1] - p[0])); t = 8.
    while t < L - 4:
        for yan in (-1, 1):
            c = p[0] + d * t + n * yan * (hw + 2.1); q = maske(c[0], c[1], 0., -1.1, 1.1, -1.1, 1.1)
            if q and not (OTO[q[0]] & q[1]).any() and not (DOL2[q[0]] & q[1]).any() and MES[q[0]][q[1]].max() < -.2: AGAC.append(['flora_broadleaf_b', round(float(c[0]), 1), round(float(c[1]), 1), round(R.uniform(0, 6.28), 2), .7])
        t += 16.
# ---- meydanlarin ici: her meydanin isi baska
ESY = []; M = {a: (x, z) for a, x, z, _, _ in MEYDAN}; pi = math.pi


def koy(ad, nm, dx, dz, yaw=0.): ESY.append([nm, round(M[ad][0] + dx, 2), round(M[ad][1] + dz, 2), round(yaw, 3)])


def halka(ad, nm, r, n, bas=0., ic=False):
    for i in range(n): a = bas + 2 * pi * i / n; koy(ad, nm, r * math.sin(a), r * math.cos(a), a + (pi if ic else 0))


for i in range(5):   # carsi: karsilikli iki tezgah sirasi, ortada agac
    koy('carsi', 'konoha_market_stall_' + 'abcab'[i], -14 + i * 6., -11., 0.); koy('carsi', 'konoha_market_stall_' + 'cabca'[i], -14 + i * 6., 11., pi)
koy('carsi', 'flora_broadleaf_a', -7, 0); halka('carsi', 'bench_red', 3.6, 4); ESY[-4][1] = ESY[-4][1]
for i, q in enumerate(M): M[q] = (M[q][0], M[q][1])
ESY[-5][1:3] = [M['carsi'][0] - 7, M['carsi'][1]]
for e in ESY[-4:]: e[1] = round(e[1] - 7, 2)
for dx, dz, nm in ((-20, -3, 'k2_esya_sebze'), (-20, 2, 'konoha_life_crates_sacks'), (-21, 6, 'k2_esya_fici'), (5, 2, 'k2_esya_araba')): koy('carsi', nm, dx, dz, pi / 2)
koy('kapi', 'konoha_life_notice_board', -15, 6, pi / 2); koy('kapi', 'konoha_life_signpost', -11, -9, .4); koy('kapi', 'flora_broadleaf_a', -19, 1); koy('kapi', 'flora_broadleaf_c', 19, -2); koy('kapi', 'bench_red', -17.5, 1, pi / 2); koy('kapi', 'bench_red', 17.5, -2, -pi / 2); koy('kapi', 'k2_esya_araba', 14, 6, .4); koy('kapi', 'konoha_market_stall_b', -15, -7, pi / 4); koy('kapi', 'konoha_market_stall_c', 15, -8, -pi / 4); koy('kapi', 'k2_esya_sandik', 11, 8, 1.); koy('uchiha', 'konoha_life_stone_lantern', 9, -5); koy('uchiha', 'konoha_life_stone_lantern', 9, 5); koy('uchiha', 'flora_pine_jp_a', -7, 5)
koy('kuyu', 'k2_esya_tas_kuyu', 0, 0); koy('kuyu', 'flora_sakura_a', -7, -6); halka('kuyu', 'bench_red', 5.5, 3, .5); koy('kuyu', 'konoha_wash_steps', 60, 0) if 0 else None; koy('kuyu', 'k2_esya_fici', 2.4, -1.5)
koy('agac', 'flora_broadleaf_c', 0, 0); halka('agac', 'bench_red', 4., 5); halka('agac', 'konoha_life_stone_lantern', 8.5, 3, .6)
koy('iskele', 'konoha_fish_stall', -5, -6, pi / 2); koy('iskele', 'konoha_fish_stall', -5, 1, pi / 2); koy('iskele', 'konoha_life_crates_sacks', -6, 7, pi / 2); koy('iskele', 'k2_esya_sandik', -3, 9, 1.)
koy('akademi', 'konoha_life_notice_board', 12, -5, 0); koy('akademi', 'bench_red', -8, -5, 0); koy('akademi', 'bench_red', 5, -5, 0)
koy('hyuga', 'konoha_life_stone_lantern', -5, -7); koy('hyuga', 'konoha_life_stone_lantern', 5, -7); koy('hyuga', 'flora_pine_jp_a', 0, 1); halka('hyuga', 'bench_red', 4, 2, pi / 2)
koy('kuzey', 'konoha_small_shrine', 0, -6, 0); koy('kuzey', 'flora_sakura_a', -6, -3); koy('kuzey', 'flora_sakura_a', 7, -2); koy('kuzey', 'bench_red', -4, 3, pi); koy('kuzey', 'bench_red', 4, 3, pi)
koy('zanaat', 'k2_esya_araba', -4, 1, .5); koy('zanaat', 'k2_esya_odun', -9, -5, .3); koy('zanaat', 'k2_esya_insaat', 8, -5, -.4); koy('zanaat', 'k2_esya_sandik', 2, 4, 1.2); koy('zanaat', 'k2_esya_tas_kuyu', 7, 4)
koy('dogu', 'konoha_park_pavilion', 0, 0); halka('dogu', 'konoha_life_stone_lantern', 9, 4, pi / 4)
koy('mezar', 'flora_pine_jp_a', 0, 0); halka('mezar', 'konoha_life_stone_lantern', 5, 3); koy('sur_bati', 'k2_esya_tas_kuyu', 0, 0); koy('sur_bati', 'flora_broadleaf_b', -6, 5); koy('sur_bati', 'bench_red', 4, 4, pi)
koy('dere', 'flora_broadleaf_b', 0, 0); halka('dere', 'bench_red', 3.2, 3); koy('arena', 'k2_esya_tezgah', -13, 4, pi / 2); koy('arena', 'k2_esya_tezgah', 13, 4, -pi / 2)



yolda = lambda x, z, r: MES[max(0, int(z - r) - ZM):int(z + r) + 1 - ZM, max(0, int(x - r) - XM):int(x + r) + 1 - XM].max() > -.3
for x, z, a, b, yaw in BOSTAN:
    s, m = maske(x, z, yaw, -a, a, -b, b); print('bostan', x, z, 'yola tasan m2', int((MES[s][m] > 0).sum()))
for x, z, a, b, yaw in BOSTAN:   # bostan: tarh siralari + cit
    c, s = math.cos(yaw), math.sin(yaw); kon = lambda u, v: (round(x + u * c + v * s, 2), round(z - u * s + v * c, 2))
    for i in range(int(2 * (a - 3) / 4.2) + 1):
        for j in range(int(2 * (b - 3) / 3.4) + 1):
            if True: ESY.append(['k2_esya_bahce', *kon(-a + 3 + i * 4.2, -b + 3 + j * 3.4), yaw])
    n = int(2 * a / 7.4)
    for i in range(n):
        u = -a + 3.7 + i * (2 * a - 7.4) / max(n - 1, 1); ESY.append(['konoha_bamboo_fence', *kon(u, -b), yaw])
        if i != n // 2: ESY.append(['konoha_bamboo_fence', *kon(u, b), yaw])
print('agac', len(AGAC))
n0 = len(ESY); ESY = [e for e in ESY if not (e[0] in ('k2_esya_bahce', 'konoha_life_veg_box') and yolda(e[1], e[2], 2.) or e[0] == 'konoha_bamboo_fence' and yolda(e[1], e[2], 3.5))]; print('yoldan kalkan bostan parcasi', n0 - len(ESY))
json.dump(dict(agac=AGAC, bostan=BOSTAN, kopru=KOPRU, ev=EVYER, park=PARK, esya=ESY, yapi=YAPI, yol=[[np.round(p, 1).tolist(), round(hw, 2), t] for p, hw, t in YOL], kav=[[round(float(a), 1), round(float(b), 1)] for a, b in KAV], meydan=[[a, round(x, 1), round(z, 1), p, q] for a, x, z, p, q in MEYDAN]), open(KOK + 'godot/data/world/sehir/konoha.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
np.clip(MES * 20, -120, 120).astype(np.int8).tofile(KOK + 'godot/data/world/sehir/konoha_yol.bin')
exec(compile(open(KOK + 'plan/konoha_yol.py', encoding='utf8').read(), 'konoha_yol', 'exec'), {})   # koylulerin yurudugu sokak agi
from collections import Counter
print('sokak', len(YOL), 'yapi', len(YAPI), Counter(q[5] for q in YAPI), 'adada doluluk %.2f' % ((OTO & ALAN).sum() / (ALAN & ~SOK).sum()), 'eksik dukkan', set(DUKKAN) - {q[0] for q in YAPI})
from PIL import Image, ImageDraw
RK = dict(uchiha=(90, 90, 160), carsi=(214, 120, 80), eski=(188, 150, 100), kule=(150, 150, 165), zanaat=(165, 120, 85), bahce=(200, 175, 120), klan=(120, 130, 175)); K = 2; im = np.full((H, W, 3), (120, 160, 85), np.uint8); im[(D < 534)] = (135, 165, 100); im[MES > 0] = (222, 200, 160); im[np.abs(DR) < 19] = (80, 140, 190); im[DW > 792] = (70, 110, 60); im[DOLU] = (150, 185, 105)
im = Image.fromarray(im).resize((W * K, H * K), 0); d = ImageDraw.Draw(im)
for nm, x, z, yaw, y, tag, *_ in YAPI:
    f = FP[nm]; q = [((a - XM) * K, (b - ZM) * K) for a, b in kose(x, z, yaw, f[0], f[1], -f[2], 0)]; c = {0: (60, 60, 75), 1: (226, 130, 60), 2: (205, 70, 60), 3: (95, 150, 90), 4: (80, 120, 190), 6: (70, 150, 150), 7: (140, 95, 65)}.get(_[0], (150, 120, 80)); d.polygon(q, fill=c, outline=(50, 40, 35))
for nm, q in SAB: d.polygon([((a - XM) * K, (b - ZM) * K) for a, b in q], fill=(250, 235, 120), outline=(60, 50, 20))
for nm, x, z, a, o in AGAC: d.ellipse([(x - XM - 3 * o) * K, (z - ZM - 3 * o) * K, (x - XM + 3 * o) * K, (z - ZM + 3 * o) * K], fill=(45, 110, 45) if 'sakura' not in nm else (235, 150, 180))
im.save(KOK + '_tmp/sehir/plan.png'); im.resize((1500, int(1500 * H / W))).save(KOK + '_tmp/sehir/plan_k.png')
