"""DUNYA ARAZISI SIFIRDAN (2026-12-20): eski yukseklik haritasindan yalniz kiyi cizgisi ve koylerin yeri / kotu alinir.
Her ulke kendi dag karakteriyle yukselir, akarsu asindirmasi sirtlari ve vadileri acar, butun sular denize ulasir (ya da Sonun Vadisi'nin ust kanalina).
Cikti: _tmp/yol_ham/dunya_height.bin (yollar.py bundan baslar) + godot/data/world/nehirler.json.   PYTHONPATH=_tmp/pylib python plan/dunya.py"""
import json, sys, math
import numpy as np, scipy.ndimage as nd
from numba import njit
from PIL import Image
KOK = 'D:/Naruto 3D Game/'; W = KOK + 'godot/data/world/'; HAM = KOK + '_tmp/yol_ham/'
w = json.load(open(W + 'world.json', encoding='utf8')); q = w['world']; RS = q['res']; HH, HW = q['h'], q['w']; H0 = np.fromfile(HAM + 'height.bin', '<f4').reshape(HH, HW).astype(float)
F = 2; n, m = HH // F, HW // F; R2 = RS * F; r, c = np.mgrid[0:n, 0:m]; X = q['x0'] + (c + .5) * R2; Y = q['y1'] - (r + .5) * R2; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rg = np.random.default_rng(20)
def gur(L, sekil=None):   # L metre olcekli yumusak gurultu, 0..1
    s = max(2, int(L / R2)); z = nd.zoom(rg.random((n // s + 4, m // s + 4)), s, order=3)[:n, :m]; lo, hi = np.percentile(z, (2, 98)); return np.clip((z - lo) / (hi - lo), 0, 1)
def ornek(A, x, y): return nd.map_coordinates(A, [(q['y1'] - y) / R2 - .5, (x - q['x0']) / R2 - .5], order=1, mode='nearest')
# kiyi: eski kanallar kapatilir, cetvel gibi daire adalar dalgalandirilir
h = H0.reshape(n, F, m, F).mean((1, 3)); ca = nd.binary_closing(h > .5, iterations=3); de = nd.distance_transform_edt(ca) - nd.distance_transform_edt(~ca); de = nd.gaussian_filter(de, 2.) + (gur(900) - .5) * 5 + (gur(330) - .5) * 2.4; kara = de > 0
# Sonun Vadisi = lm_valley_of_end modeli (1.9 kat): dudak y 6520, guney ucu 6117, kuzey ucu 6687. Guneyi kivrilip genisleyen agiz -> deniz; kuzeyi dagdan inen nehir yatagi (kaynak -> ust kanal -> selale)
VX = 1200.; KAN0, KAN1 = 6672., 8500.; kan_x = lambda y: VX + 260 * np.sin((y - 6687) / 520) * ss(0, 700, y - 6687); kan_h = lambda y: 95 + .022 * (y - 6687)
ag_x = lambda y: VX - 130 * np.sin((6100 - y) / 330) * ss(0, 500, 6100 - y); ag_g = lambda y: 68 + np.clip(6100 - y, 0, 1200) * .07 + np.clip(4960 - y, 0, 900) * .3
agiz = (np.abs(X - ag_x(Y)) < ag_g(Y)) & (Y < 6125) & (Y > 3900); kara &= ~agiz
def vadi(X, Y):   # modelin alti: duvarlarin icinde derin, cevresinde plato (model duvarinin tepesi)
    d = X - VX; ic = (d < 148) & (d > -165) & (Y > 6085) & (Y < 6672); hk = (np.abs(d) < 340) & (Y > 6085) & (Y < 6760); V = np.where(hk, np.where((d > -200) & (d < 180), 121., np.where((d > -216) & (d < 196), 138., 142.)), np.nan); V = np.where(ic, np.where((np.abs(d) < 100) & (Y > 6560), 84., -16.), V); V = np.where(ic & (np.abs(d) >= 100) & (Y > 6560), 100., V)
    return np.where((np.abs(X - kan_x(Y)) < 44) & (Y > KAN0) & (Y < KAN1), kan_h(Y), V)
KOY = [(v['id'], v['x'], v['y'], v['r'], float(h[int((q['y1'] - v['y']) / R2), int((v['x'] - q['x0']) / R2)])) for v in w['villages']]
for _, x, y, R, _k in KOY: kara |= np.hypot(X - x, Y - y) < R + 250
lab, k = nd.label(kara); bo = nd.sum(kara, lab, range(1, k + 1)); kara &= np.isin(lab, [i + 1 for i, b in enumerate(bo) if b * (R2 / 1000) ** 2 > .6]); kd = nd.distance_transform_edt(kara) * R2
# ulke karakteri: (tepe yuksekligi m, dag payi 0..1, sirt olcegi m, kiyidan yukselme m)
C = dict(fire=(210, .42, 2600, 900), rivers=(170, .35, 1900, 700), wind=(120, .3, 2400, 900), rain=(90, .3, 1500, 800), grass=(130, .4, 1700, 900), stone=(330, .6, 2100, 700), earth=(560, .62, 3300, 800), waterfall=(340, .6, 1900, 600), sound=(150, .4, 1800, 900),
         hotwater=(270, .5, 1900, 600), frost=(330, .55, 2100, 600), lightning=(640, .62, 2900, 450), iron=(480, .6, 2600, 600), north=(430, .5, 2800, 700), water=(250, .5, 1900, 420), waves=(130, .45, 1500, 450), whirlpool=(110, .45, 1200, 400))
wx, wy = (gur(3200) - .5) * 1900, (gur(3200) - .5) * 1900; D = np.stack([np.hypot(X + wx - k['x'], Y + wy - k['y']) / k['r'] for k in w['countries']]); G = np.exp(-(D - D.min(0)) * 16); G /= G.sum(0); ad = [k['id'] for k in w['countries']]; P = np.array([C[i] for i in ad], float); TEPE, PAY, _s, KIYI = [np.tensordot(P[:, i], G, 1) for i in range(4)]
def sirt(L): z = gur(L); return 1 - np.abs(z * 2 - 1)
dag = np.zeros((n, m))
for L in (1500, 2100, 3000): wg = np.exp(-((np.tensordot(P[:, 2], G, 1) - L) / 620) ** 2); dag += wg * (sirt(L) * .6 + sirt(L * .55) * .25 + gur(L * 1.7) * .4); _s = _s * 0 + 1
_g = gur(7000) * .5 + gur(3600) * .35 + nd.gaussian_filter(dag / max(np.percentile(dag, 99), 1e-6), 6.) * .3; _g = nd.rank_filter(_g, 0, size=1); _q = np.sort(_g[kara]); _g = np.searchsorted(_q, _g) / len(_q); U0 = ss(.95 - PAY, 1.2 - PAY * .5, _g) * .9 + .035 + .22 * gur(420) * ss(.5 - PAY * .5, 1, _g) + .05 * gur(900); U0 *= ss(0, 1, kd / (KIYI * 1.9)) * .85 + .15
UZ = np.full((n, m), 1e9)
for _, x, y, R, _k in KOY: UZ = np.minimum(UZ, np.hypot(X - x, Y - y) - R)
U0 *= ss(-50, 1500, UZ) * .94 + .06   # koyler ova / vadi tabaninda
# Sonun Vadisi'nin kuzeyi: yuksek, duzensiz bir dag kutlesi; guney yamacinin sulari ust kanalda toplanip selaleyi besler
_hk = np.exp(-(((X - 1150 + (gur(1400) - .5) * 900) / 1500) ** 2 + ((Y - 8250 + (gur(1400) - .5) * 700) / 1500) ** 2) ** 1.15) * (.7 + .6 * gur(700))
_ark = np.exp(-(((X + 450 + (gur(1100) - .5) * 700) / 1500) ** 2) ** 1.2 - (((Y - 1750) / 620) ** 2) ** 1.2) * (.45 + .9 * gur(800))   # Hokage kayaliginin arkasindaki siradag
# sabitler: koy duzlugu, Konoha karesi + kayaligin tepesi + kapi vadisi, Sonun Vadisi
KV = np.full((n, m), np.nan)
for i, x, y, R, kt in KOY: KV = np.where(np.hypot(X - x, Y - y) < R + 60, kt, KV)
kk = (np.abs(X + 500) < 1230) & (Y > -1980) & (Y < 420); KV = np.where(kk, 8., KV); KV = np.where((np.abs(X + 500) < 1000 + (gur(500) - .5) * 260) & (Y > 420) & (Y < 900), 172., KV); KV = np.where((X > -1120) & (X < 120) & (Y > -2230) & (Y < -900), 8., KV)
KV = np.where(np.isnan(KV), vadi(X, Y), KV); KAN = (np.abs(X - kan_x(Y)) < 44) & (Y > KAN0) & (Y < KAN1); KD = np.where((Y > KAN0) & (Y < KAN1 + 900), np.hypot(X - kan_x(Y), np.clip(Y - KAN1, 0, None)), 1e9); KH_ = kan_h(np.clip(Y, KAN0, KAN1))


@njit(cache=True)
def it(z, U, sab, cik, n, m, K, mm, dt, R2, adim, dif):
    N = n * m; dy = np.array([-1, -1, -1, 0, 0, 1, 1, 1]); dx = np.array([-1, 0, 1, -1, 1, -1, 0, 1]); L = np.array([1.414, 1, 1.414, 1, 1, 1.414, 1, 1.414]) * R2; al = np.full(N, -1); sira = np.empty(N, np.int64); A = np.ones(N); hz = np.empty(N * 2); hk = np.empty(N * 2, np.int64); g = np.zeros(N, np.bool_)
    for a in range(adim):
        for k in range(N):
            if not sab[k]: z[k] += U[k] * dt
        hn = 0; g[:] = False
        for k in range(N):
            if cik[k]:
                g[k] = True; i = hn; hn += 1   # yigin: ekle
                while i > 0 and hz[(i - 1) // 2] > z[k]: hz[i] = hz[(i - 1) // 2]; hk[i] = hk[(i - 1) // 2]; i = (i - 1) // 2
                hz[i] = z[k]; hk[i] = k; al[k] = -1
        s = 0
        while hn > 0:
            v = hz[0]; k = hk[0]; hn -= 1; ez = hz[hn]; ek = hk[hn]; i = 0
            while True:
                j = 2 * i + 1
                if j >= hn: break
                if j + 1 < hn and hz[j + 1] < hz[j]: j += 1
                if hz[j] >= ez: break
                hz[i] = hz[j]; hk[i] = hk[j]; i = j
            hz[i] = ez; hk[i] = ek; sira[s] = k; s += 1; y0 = k // m; x0 = k % m
            for e in range(8):
                b = y0 + dy[e]; c = x0 + dx[e]
                if b < 0 or c < 0 or b >= n or c >= m: continue
                j = b * m + c
                if g[j]: continue
                g[j] = True; al[j] = k; zz = max(z[j], v + 1e-4); i = hn; hn += 1
                while i > 0 and hz[(i - 1) // 2] > zz: hz[i] = hz[(i - 1) // 2]; hk[i] = hk[(i - 1) // 2]; i = (i - 1) // 2
                hz[i] = zz; hk[i] = j
        A[:] = 1.
        idx = sira   # tasma agaci: kucukten buyuge, her hucre kendinden once islenmis en alcak komsuya akar
        for t in range(s - 1, -1, -1):
            k = idx[t]
            if al[k] >= 0: A[al[k]] += A[k]
        for t in range(s):
            k = idx[t]; j = al[k]
            if j < 0 or sab[k]: continue
            f = K * dt * (A[k] * R2 * R2) ** mm / R2; z[k] = (z[k] + f * min(z[j], z[k])) / (1 + f)
        y = z.copy()
        for k in range(N):
            if sab[k]: continue
            b = k // m; c = k % m
            if b == 0 or c == 0 or b == n - 1 or c == m - 1: continue
            z[k] = y[k] + dif * (y[k - 1] + y[k + 1] + y[k - m] + y[k + m] - 4 * y[k])
    return al, A, sira


cik = (~kara) | KAN; sab = cik | ~np.isnan(KV); olc = np.ones(len(ad)); us = np.maximum(h, 0)
HKU = ARU = 3.
for tur in range(4):
    U = U0 * TEPE / 100. * np.tensordot(olc, G, 1); U = np.maximum(U, _hk * HKU); U = np.maximum(U, _ark * ARU); z = np.where(kara, 3 + 9 * gur(500) + 9 * rg.random((n, m)) + U * 12, -6.); z = np.where(KD < 1100, np.maximum(z, KH_ + 10 + .09 * KD), z); z = np.where(np.isnan(KV), z, KV); z = z.ravel().copy()
    al, A, sira = it(z, U.ravel(), sab.ravel(), cik.ravel(), n, m, .05, .45, 1., R2, 260, .015); z = z.reshape(n, m); bol = D.argmin(0)
    for i, a in enumerate(ad): k = kara & (bol == i) & (UZ > 400) & (_hk < .05) & (_ark < .05); p = np.percentile(z[k], 98.5); olc[i] *= float(np.clip(TEPE[k].mean() / max(p, 1), .25, 4)); print(tur, a, 'tepe %.0f' % p, 'hedef %.0f' % TEPE[k].mean(), flush=True)
    t1, t2 = np.percentile(z[(_hk > .6) & ~KAN & kara], 97), np.percentile(z[(_ark > .6) & kara & np.isnan(KV)], 97); print('vadi dagi %.0f konoha dagi %.0f' % (t1, t2), HKU, ARU); HKU *= float(np.clip(330 / t1, .3, 6)); ARU *= float(np.clip(420 / t2, .3, 6))
A = A.reshape(n, m)
for i_, x, y, R, kt in KOY:   # koy duzlugu cevreye yumusak iner / cikar (tepsi gibi durmaz)
    _d = np.hypot(X - x, Y - y) - R - 60 + (gur(700) - .5) * 260; _t = ss(0, 1500, _d); z = np.where((_d > 0) & kara & np.isnan(KV) & ((i_ != 'konoha') | (Y < 420)), kt * (1 - _t) + z * _t, z)
_d = np.hypot(np.clip(np.abs(X - VX) - 340, 0, None), np.clip(np.abs(Y - 6422) - 338, 0, None)) + (gur(500) - .5) * 160; _t = ss(0, 800, _d); z = np.where((_d > 0) & kara & np.isnan(KV), np.maximum(134 * (1 - _t) + z * _t, z * .6), z)   # plato cevreye dag yamaci olarak iner
z = np.where((KD < 700) & np.isnan(KV) & kara, np.maximum(z, KH_ + 2 + .07 * KD * (1 - ss(400, 700, KD))), z)
_d = np.hypot(np.clip(np.abs(X + 500) - 900, 0, None), np.clip(Y - 880, 0, None)) + (gur(420) - .5) * 260; _t = ss(0, 1250, _d); _w = ss(380, 470, Y); z = np.where(kara & np.isnan(KV) & (Y > 400), np.maximum(z, _w * (1 - _t) * (172 + 60 * gur(600) * ss(100, 600, _d)) + 6), z)   # Hokage kayaliginin ardi: siradaga baglanan sirt
print('ust kanala akan havza km2 %.1f' % (A[KAN].sum() * (R2 / 1000) ** 2))
# deniz tabani + kiyi egimi
dk = nd.distance_transform_edt(~kara) * R2; z = np.where(kara, np.where(np.isnan(KV), np.maximum(z, 1.6), KV), -2.5 - 58 * ss(0, 2600, dk)); np.savez(HAM + 'dunya_ara.npz', z=z, A=A, al=al, kara=kara)
gy, gx = np.gradient(z, R2); s = (.62 + (gx * .7 + gy * .7) * .9).clip(.1, 1.2); t = np.where(kara[..., None], np.array([95, 130, 75]) + (z[..., None] / 500).clip(0, 1) * [120, 90, 90], [60, 110, 170]); t = t * np.where(kara, s, 1)[..., None]; t[(A * (R2 / 1000) ** 2 > 6) & kara] = (70, 130, 200); Image.fromarray(t.clip(0, 255).astype('uint8')).resize((1600, 1333), Image.LANCZOS).save(KOK + '_tmp/sehir/dunya_yeni.png'); 
# 32 m'ye buyutme + yamaclarda ince sirt; koylerin ve vadilerin sabit kotu aynen kalir
def buyut(a, o=1): return nd.map_coordinates(a, [(np.arange(HH)[:, None] + .5) / F - .5 + np.zeros((1, HW)), (np.arange(HW)[None] + .5) / F - .5 + np.zeros((HH, 1))], order=o, mode='nearest')
zb = buyut(z, 3); eg = buyut(np.hypot(gx, gy)); ince = nd.zoom(rg.random((HH // 4 + 2, HW // 4 + 2)), 4, order=3)[:HH, :HW] - .5; zb += ince * 26 * np.clip(eg - .06, 0, .5) * (buyut((~np.isnan(KV)).astype(float)) < .01)
kb = buyut(kara.astype(float)); zb = np.where(kb > .5, np.maximum(zb, 1.3), np.minimum(zb, -1.2))
XB = q['x0'] + (np.arange(HW) + .5) * RS; YB = q['y1'] - (np.arange(HH) + .5) * RS; XB, YB = np.meshgrid(XB, YB); _v = vadi(XB, YB); zb = np.where(np.isnan(_v), zb, _v); _g = (np.abs(XB - ag_x(YB)) < ag_g(YB)) & (YB < 6100) & (YB > 4400); zb = np.where(_g, np.minimum(zb, -3.5), zb)
# nehirler: buyuk akislarin agaci -> cizgiler (kaynaktan denize / birlesime), genislik havzadan
Af = A.ravel() * (R2 / 1000) ** 2; al = al.ravel(); zf = z.ravel(); kf = kara.ravel(); ES = 5.; nehir = (Af > ES) & kf; cocuk = np.zeros(n * m, int); ii = np.flatnonzero(nehir & (al >= 0)); np.add.at(cocuk, al[ii], 1); NEH = []; gor = np.zeros(n * m, bool)
for k0 in sorted(np.flatnonzero(nehir & (cocuk == 0)), key=lambda k: zf[k], reverse=True):
    P = [k0]; gor[k0] = True
    while al[P[-1]] >= 0:
        k = al[P[-1]]; P.append(k)
        if gor[k] or not kf[k]: break
        gor[k] = True
    if len(P) < 9: continue
    P = np.array(P); px_ = q['x0'] + (P % m + .5) * R2; py_ = q['y1'] - (P // m + .5) * R2; b0, b1 = (px_[-1], py_[-1]), (px_[0], py_[0]); px_, py_ = nd.gaussian_filter1d(px_, 2.2, mode='nearest'), nd.gaussian_filter1d(py_, 2.2, mode='nearest'); px_[-1], py_[-1] = b0; zz = np.minimum.accumulate(np.maximum(zf[P], 0.)); ge = np.clip(5 + 4.2 * np.sqrt(Af[P]), 8, 60)
    NEH.append([[round(float(a), 1), round(float(b), 1), round(float(c), 2), round(float(d), 1)] for a, b, c, d in zip(px_, py_, zz, ge)])
_y = np.arange(8480., 6690., -60.); NEH.append([[round(float(kan_x(v)), 1), float(v), round(float(kan_h(v)), 2), round(float(20 + 26 * (8480 - v) / 1800), 1)] for v in _y] + [[VX, 6690., 95., 60.]])   # selaleyi besleyen nehir
json.dump(NEH, open(W + 'nehirler.json', 'w'), separators=(',', ':')); zb.astype('<f4').tofile(HAM + 'dunya_height.bin')
# zemin turu (biyom) ve yuzey gurultusu: ulkeden; su, kiyi, koy ve vadi tabaninda gurultu yok (gurultu nehri / kanyonu yeniden kapatiyordu)
BY = dict(fire=2, rivers=7, wind=3, rain=4, grass=7, stone=5, earth=5, waterfall=2, sound=6, hotwater=7, frost=8, lightning=9, iron=8, north=5, water=10, waves=2, whirlpool=7); ul = np.array([BY[a] for a in ad])[D.argmin(0)]; ulb = np.repeat(np.repeat(ul, F, 0), F, 1); karab = zb > .5
kar_ = (zb > 330) & np.isin(ulb, (5, 9)); ulb = np.where(kar_, 8, ulb); kdb = buyut(kd); ulb = np.where((kdb < 75) & (zb < 5) & (ulb != 8), 1, ulb); ulb = np.where(karab, ulb, 0); egb = np.hypot(*np.gradient(zb, RS))
nm = np.zeros((HH, HW))
for P in NEH:
    for x, y, _z, g in P: i, j = int((q['y1'] - y) / RS), int((x - q['x0']) / RS); nm[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2] = 1
uzb = buyut(UZ); amp = np.clip(.10 + egb * 1.5, 0, .85) * ss(40, 420, kdb) * ss(0, 350, uzb) * (1 - nd.gaussian_filter(nm, 1.2).clip(0, 1)); amp *= 1 - nd.maximum_filter((buyut((~np.isnan(KV)).astype(float)) > .01).astype(float), 5); amp = np.where(karab, amp, 0)
Bb = np.zeros((HH, HW, 4), 'uint8'); Bb[..., 0] = ulb; Bb[..., 3] = (amp * 255).astype('uint8'); Image.fromarray(Bb).save(HAM + 'dunya_biome.png')
SK = dict(wind=(.05, .25, .5, 0), stone=(.2, .45, 0, 0), earth=(.25, .4, 0, 0), north=(.3, .1, 0, 0), lightning=(.35, 0, 0, 0)); Sb = np.tensordot(np.array([SK.get(a, (.12, 0, 0, 0)) for a in ad]).T, G, 1); Sb = np.stack([buyut(s) for s in Sb], -1); Image.fromarray((Sb.clip(0, 1) * 255).astype('uint8')).save(W + 'shape.png')
print('nehir', len(NEH), 'km %.0f' % (sum(len(p) for p in NEH) * R2 / 1000)); print('DUNYA_OK')
