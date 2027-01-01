"""BUTUN DUNYANIN DOGAL YER SEKLI (2026-12-20): su asinmasi butun adalarda birlikte calisir; yol = vadi tabani, deniz + buyuk nehir = akisin dibi.
Ulkenin kuvveti farkli: sert / yumusak kaya, sev acisi, yukselme. Cikti: _tmp/sehir/dogal.npz (16 m yukseklik) + _tmp/sehir/dogal_dere.json (dogal dereler). ~10 dk
python plan/dogal.py [--kaba]   (--kaba: yalniz 32 m, hizli bakis)"""
import sys, time, json
import numpy as np, scipy.ndimage as nd, heapq
from numba import njit, prange
KOK = 'D:/Naruto 3D Game/'; sys.path.insert(0, KOK + 'plan'); _k = sys.argv[:]; sys.argv = ['x', '--el']; ELR = []
exec(open(KOK + 'plan/parsel.py', encoding='utf8').read().split('def kenar(x, z):')[0]); KABA = '--kaba' in _k; t0 = time.time()
from asinma import akis
#            yukselti, sertlik K, sev, yayilma, dogal kabarma (m)
GUC = dict(fire=(.8, .9, .55, .05, 62), rivers=(.7, 1.2, .5, .05, 46), wind=(.45, .6, .4, .06, 14), rain=(.35, 1.3, .3, .07, 10), grass=(.45, .9, .28, .07, 22), stone=(.8, .6, .8, .03, 70), earth=(1., .6, .8, .03, 96), waterfall=(.9, .9, .8, .04, 84), sound=(.5, 1., .34, .06, 22), hotwater=(.8, .9, .55, .05, 56), frost=(.8, .8, .5, .07, 64), lightning=(1.1, .8, .7, .02, 140), iron=(1.05, .7, .8, .03, 112), north=(.9, .7, .8, .04, 84), water=(.55, 1., .5, .05, 30), waves=(.6, 1., .45, .06, 30), whirlpool=(.7, .9, .55, .05, 38))
TAVAN = dict(fire=170, rivers=130, wind=46, rain=26, grass=52, stone=230, earth=330, waterfall=250, sound=58, hotwater=170, frost=190, lightning=330, iron=340, north=230, water=105, waves=85, whirlpool=110)   # en yuksek doruklar bunun ~1,3 kati


@njit(cache=True, parallel=True)
def yamac(h, sabit, D, tal, dx):
    n, m = h.shape; g = h.copy()
    for i in prange(1, n - 1):
        for j in range(1, m - 1):
            if sabit[i, j]: continue
            v = D[i, j] * (g[i - 1, j] + g[i + 1, j] + g[i, j - 1] + g[i, j + 1] - 4 * g[i, j]); lim = tal[i, j] * dx
            for q in range(4):
                a = i + (-1, 1, 0, 0)[q]; b = j + (0, 0, -1, 1)[q]; e = g[i, j] - g[a, b]
                if e > lim: v -= .08 * (e - lim)
                elif e < -lim: v += .08 * (-e - lim)
            h[i, j] += v


@njit(cache=True)
def oyma(h, al, sira, dx, K, mm, dt):
    n, m = h.shape; N_ = n * m; alan = np.full(N_, dx * dx)
    for s in range(len(sira) - 1, -1, -1):
        k = sira[s]
        if al[k] != k: alan[al[k]] += alan[k]
    for s in range(len(sira)):
        k = sira[s]; r = al[k]
        if r == k: continue
        i, j = k // m, k % m; a, b = r // m, r % m; L = dx * (1.4142 if i != a and j != b else 1.); f = K[i, j] * dt * alan[k] ** mm / L; y = (h[i, j] + f * h[a, b]) / (1 + f)
        if y < h[i, j]: h[i, j] = y
    return alan


def tur(h, U_, sabit, dx, K, D, tal, n, dt, ad):
    for t in range(n):
        h[~sabit] += (U_ * dt)[~sabit]; al, s = akis(h, sabit); A = oyma(h, al, s, dx, K, .5, dt)
        for _ in range(6): yamac(h, sabit, D, tal, dx)
        if t % 10 == 9 or t == n - 1: print(ad, t + 1, 'sn %.0f' % (time.time() - t0), 'yuk', np.percentile(h[~sabit], [50, 90, 99]).round(), flush=True)
        if t % 8 == 7 and t < n - 12: o = nd.gaussian_filter(HED_[0], 8 * 32 / dx) / np.maximum(nd.gaussian_filter(h, 8 * 32 / dx), 1.); U_ *= np.clip(o, .4, 2.5) ** .7
    return al, s, A


def agirlik(x, z):
    D_ = np.stack([np.hypot(x - c[1], z - c[2]) / c[3] for c in CO]).astype(np.float32); k = np.exp(-(D_ - D_.min(0)) * 26); return k / k.sum(0)


def alanlar(dx):
    n, m = int(HH * RS / dx), int(HW * RS / dx); X, Z = np.meshgrid(X0 + (np.arange(m) + .5) * dx, Z0 + (np.arange(n) + .5) * dx); k = agirlik(X, Z); P = [sum(k[i] * GUC[c[0]][j] for i, c in enumerate(CO)) for j in range(5)]; tv = sum(k[i] * TAVAN[c[0]] for i, c in enumerate(CO)); del k
    HS = bil(nd.gaussian_filter(H, 4.), X, Z); HD = bil(nd.gaussian_filter(H, 9.), X, Z)
    hed = np.maximum(HD * P[0], 3) + P[4] * (.25 + 1.1 * ss(.32, .72, fbm(X, Z, 1900, 811))) * ss(2, 26, HD); hed = tv * (1 - np.exp(-hed / tv))   # ulke kabarmasi: genis kutleler + aralarinda duzlukler
    deniz = bil(H, X, Z) < 2.; kor = np.full(X.shape, 1e9, np.float32)
    for k_ in KV: kor = np.minimum(kor, koy_uz(X, Z, k_, 1))
    hed *= .14 + .86 * ss(0, 520, kor)   # koyun cevresi alcak etek: dag koyun dibinde duvar gibi baslamaz
    for x0, z0, s in MAN: kor = np.minimum(kor, np.hypot(np.maximum(np.maximum(x0 - X, X - x0 - s), 0), np.maximum(np.maximum(z0 - Z, Z - z0 - s), 0)))
    hk = ham(X, Z); sab = deniz | (kor < 0); h0 = np.where(sab, hk, 0.)
    # yol: denizden / nehirden yuksek, cevresinin alcagindan gecen yumusak kot -> vadi tabani
    yh = YK; i, j = ((YA[:, 1] - Z0) / dx).astype(int), ((YA[:, 0] - X0) / dx).astype(int); ic = (i >= 0) & (j >= 0) & (i < n) & (j < m); y_ = np.full(X.shape, 1e9); np.minimum.at(y_, (i[ic], j[ic]), yh[ic]); m_ = (y_ < 1e8) & ~sab; h0[m_] = y_[m_]; yol = m_.copy()
    for Q in NH:
        i, j = ((Q[:, 1] - Z0) / dx).astype(int), ((Q[:, 0] - X0) / dx).astype(int); ic = (i >= 0) & (j >= 0) & (i < n) & (j < m); i, j = i[ic], j[ic]; l = Q[ic, 2]; g = ~sab[i, j]; h0[i[g], j[g]] = l[g]; yol[i[g], j[g]] = True
    sab = sab | yol; return X, Z, P, hed, sab, h0, kor, deniz


# yol kotu: genis suzulmus kabartinin alcagi; egim en cok ~%9
HG = nd.minimum_filter(nd.gaussian_filter(H, 6.), 5); HG = nd.gaussian_filter(HG, 3.); gk = [GUC[ulke(x, z)][0] for x, z in YA[::20]]; gk = np.repeat(gk, 20)[:len(YA)]; YK = np.maximum(bil(HG, YA[:, 0], YA[:, 1]) * .55 * np.maximum(gk, .6), 3.2); b = 0
kz_ = np.maximum.reduce([1 - ss(0, 420, koy_uz(YA[:, 0], YA[:, 1], k_, 1)) for k_ in KV] + [1 - ss(0, 260, np.hypot(np.maximum(np.maximum(x0 - YA[:, 0], YA[:, 0] - x0 - s), 0), np.maximum(np.maximum(z0 - YA[:, 1], YA[:, 1] - z0 - s), 0))) for x0, z0, s in MAN]); YK = YK * (1 - kz_) + YAH * kz_
for Q in YP:
    l = YK[b:b + len(Q)]
    for _ in range(3): l = nd.gaussian_filter1d(l, 14, mode='nearest')
    YK[b:b + len(Q)] = np.where(kz_[b:b + len(Q)] > .9, YAH[b:b + len(Q)], l); b += len(Q)
ag_ = cKDTree(YA); d_, i_ = ag_.query(YA, k=24, distance_upper_bound=40); i_ = np.where(np.isfinite(d_), i_, np.arange(len(YA))[:, None]); YK = YK[i_].mean(1)   # kavsakta kollar ayni kotta
NH = []
for L_ in json.load(open(W + 'nehirler.json')):
    Q = np.array([(x, -y) for x, y, z_, g in L_]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; tt = np.arange(0, t[-1], 8.); Q = np.c_[np.interp(tt, t, Q[:, 0]), np.interp(tt, t, Q[:, 1])]; lv = np.minimum.accumulate(np.maximum(nd.gaussian_filter1d(bil(HG, Q[:, 0], Q[:, 1]) * .42, 12, mode='nearest') - 3, .1)); NH.append(np.c_[Q, lv])
print('yol', len(YA), 'nehir', len(NH), 'egim p99', np.percentile(abs(np.diff(YK))[np.hypot(*np.diff(YA, axis=0).T) < 9] / 8, [50, 95, 99]).round(3), flush=True)
KK = .14; HED_ = [None]; dx = 32.; X, Z, P, hed, sab, h, kor, deniz = alanlar(dx); HED_[0] = hed; h = np.where(sab, h, 2. + 4 * fbm(X, Z, 260, 821) + hed * .15)
UK = hed * .03; al, s, A = tur(h, UK, sab, dx, P[1] * KK, P[3], P[2], 72, 1., 'kaba'); son = h; print('kaba bitti', round(time.time() - t0), flush=True)
if not KABA:
    h32 = h; U32 = UK; dx = 16.; X, Z, P, hed, sab, h0, kor, deniz = alanlar(dx); HED_[0] = hed; q = lambda A_: nd.zoom(A_, 2, order=1, mode='nearest', grid_mode=True); h = np.where(sab, h0, q(h32) + 2.5 * (fbm(X, Z, 60, 823) - .5)); U_ = q(U32) * .5
    al, s, A = tur(h, U_, sab, dx, P[1] * KK, P[3], P[2], 14, 1., 'ince'); son = h
# dereler: yalniz denize / buyuk nehre akan su (yol akisin dibi degil; dere yolu keser, orada kopru olur)
dip = deniz | (kor < 0)
for Q in NH: i, j = ((Q[:, 1] - Z0) / dx).astype(int), ((Q[:, 0] - X0) / dx).astype(int); ic = (i >= 0) & (j >= 0) & (i < h.shape[0]) & (j < h.shape[1]); dip[i[ic], j[ic]] = True
kv_ = np.full(h.shape, 1e9)
for k_ in KV:
    if k_[4] > 40: continue
    v_ = koy_uz(X, Z, k_, 1); kv_ = np.minimum(kv_, v_); h = np.where(v_ < 110, h + 45 * (1 - ss(-60, 110, v_)), h)   # dere koyde kaybolmaz: cevresinden dolanip denize iner
dip = dip & ~(kv_ < 0) | deniz; al, s = akis(h, dip); m = h.shape[1]; A = np.full(h.size, dx * dx)
@njit(cache=True)
def topla(A, al, s):
    for q in range(len(s) - 1, -1, -1):
        if al[s[q]] != s[q]: A[al[s[q]]] += A[s[q]]
topla(A, al, s); A = A.reshape(h.shape)
np.savez(KOK + '_tmp/sehir/dogal.npz', h=son.astype('f4'), A=np.log10(A).astype('f4'), al=al.astype('i4'), dx=dx, YK=YK.astype('f4'), dip=dip); gy, gx = np.gradient(h, dx); e = np.hypot(gx, gy); kr = ~(deniz | (kor < 0))
for i, c in enumerate(CO): v = kr & (np.hypot(X - c[1], Z - c[2]) < c[3] * .8); print('%-10s yuk p50/95/max %4.0f %4.0f %4.0f egim p50/90/99 %.2f %.2f %.2f' % (c[0], *np.percentile(h[v], [50, 95, 100]), *np.percentile(e[v], [50, 90, 99]))) if v.any() else 0
from PIL import Image
sh = np.clip(.72 + .9 * (gx * .65 + gy * .5), .15, 1.5)[..., None]; y = np.clip(h / 220, 0, 1)[..., None]; c = np.array([120, 155, 85.]) * (1 - y) + np.array([205, 195, 175.]) * y; c = np.where((A > 1.2e6)[..., None] & kr[..., None], [60, 120, 190], c * sh); c = np.where(deniz[..., None], [70, 110, 150], c); c = np.where((kor < 0)[..., None] & ~deniz[..., None], c * .6 + 60, c)
Image.fromarray(c.clip(0, 255).astype('u1')).save(KOK + '_tmp/sehir/dogal.png'); print('DOGAL_OK %.0f sn' % (time.time() - t0), h.shape)
