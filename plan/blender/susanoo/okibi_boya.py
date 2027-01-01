"""okibi_boya.py -- hacim yürütme: alev beden ışın boyunca toplanır (üst üste binen kat kendiliğinden parlar), yoğun levha/yüz/namlu derinliğe göre içine oturur.
python okibi_boya.py <gunduz,gece,yuz> [küçültme]"""
import numpy as np, cv2, sys, os, math
os.environ.setdefault("NUMBA_NUM_THREADS", "8")
import numba as nb
from numba import njit, prange
from PIL import Image
Y = r"D:\Naruto 3D Game\_tmp\susanoo_yeni\yeni_yon" + "\\"
BEDEN, LEVHA, KUMAS, SAC, YUZ, NAMLU, SAP, MADEN, KASK, GOZ = range(1, 11)
lin = lambda c: np.where(np.asarray(c, np.float32) <= .04045, np.asarray(c, np.float32) / 12.92, ((np.asarray(c, np.float32) + .055) / 1.055) ** 2.4).astype(np.float32)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
R3 = np.random.default_rng(77).random((64, 64, 64), dtype=np.float32)
F = dict(nogil=True, fastmath=True, cache=True)
@njit(**F)
def gur(R, x, y, z):
    a, b, c = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - a, y - b, z - c; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); i, j, k = int(a) & 63, int(b) & 63, int(c) & 63; I, J, K = (i + 1) & 63, (j + 1) & 63, (k + 1) & 63
    p = (R[i, j, k] * (1 - w) + R[i, j, K] * w) * (1 - v) + (R[i, J, k] * (1 - w) + R[i, J, K] * w) * v; q = (R[I, j, k] * (1 - w) + R[I, j, K] * w) * (1 - v) + (R[I, J, k] * (1 - w) + R[I, J, K] * w) * v; return p * (1 - u) + q * u
@njit(**F)
def yum(a, b, x):
    t = (x - a) / (b - a); t = 0. if t < 0 else 1. if t > 1 else t; return t * t * (3 - 2 * t)
@njit(**F)
def kat(R, x, y, z, s):
    """alev katı: bükülmüş alanda ince, uzun, yukarı akan levhalar. döner: büyük kat, ince kat (0..1)"""
    wx = gur(R, x * .55 + 9, y * .28 - s * .3, z * .55) - .5; wz = gur(R, x * .55, y * .28 - s * .3 + 21, z * .55 + 7) - .5; w2 = gur(R, x * 1.7, y * .8 - s, z * 1.7 + 31) - .5
    X, Z_ = x + wx * 2.6 + w2 * .55, z + wz * 2.6 - w2 * .4; a = 1 - abs(2 * gur(R, X * .95, y * .20 - s * .25, Z_ * .95 + 3) - 1); b = 1 - abs(2 * gur(R, X * 2.5 + 5, y * .52 - s * .7, Z_ * 2.5) - 1); c = 1 - abs(2 * gur(R, X * 6.1, y * 1.3 - s * 1.5, Z_ * 6.1 + 11) - 1); return a, b, c
@njit(parallel=True, **F)
def yuru(G, lo, dx, R, O, M, ax, ay, sh, H, W, dep, solC, solA, adim, sure, gece, C1, C2, C3, CD, mask, golge):
    """önden arkaya birikim. döner: ışıma + geçirgenlik"""
    out = np.zeros((H, W, 4), np.float32); nx, ny, nz = G.shape[0] - 2, G.shape[1] - 2, G.shape[2] - 2
    for i in prange(H):
        for j in range(W):
            T = 1.; r = g = b = 0.; sx = (2 * (j + .5) / W - 1) * ax; sy = (1 - 2 * (i + .5) / H) * ay + sh * 2 * ax; dX = M[0, 0] * sx + M[0, 1] * sy - M[0, 2]; dY = M[1, 0] * sx + M[1, 1] * sy - M[1, 2]; dZ = M[2, 0] * sx + M[2, 1] * sy - M[2, 2]; n = math.sqrt(dX * dX + dY * dY + dZ * dZ); d0, d1, d2 = dX / n, dZ / n, -dY / n   # dünya -> birim (x, y yukarı, z ön)
            t0, t1 = 0., 60.
            for q in range(3):
                o_ = O[q]; dd = (d0, d1, d2)[q]; a_ = lo[q] + dx; b_ = lo[q] + dx * (G.shape[q] - 3)
                if abs(dd) < 1e-6: continue
                u0, u1 = (a_ - o_) / dd, (b_ - o_) / dd
                if u0 > u1: u0, u1 = u1, u0
                t0 = max(t0, u0); t1 = min(t1, u1)
            t = t0 + adim * R[i & 63, j & 63, (i >> 6) + (j >> 6) & 63]; ds = dep[i, j]; yapildi = ds > 900
            while T > .012:
                if not yapildi and t >= ds:
                    a_ = solA[i, j]; r += T * a_ * solC[i, j, 0]; g += T * a_ * solC[i, j, 1]; b += T * a_ * solC[i, j, 2]; T *= 1 - a_; yapildi = True
                if t >= t1:
                    if yapildi: break
                    t = ds + 1e-4; continue
                x, y, z = O[0] + d0 * t, O[1] + d1 * t, O[2] + d2 * t; fx, fy, fz = (x - lo[0]) / dx, (y - lo[1]) / dx, (z - lo[2]) / dx; a, b0, c = int(fx), int(fy), int(fz)
                if a < 0 or b0 < 0 or c < 0 or a > nx or b0 > ny or c > nz: t += adim; continue
                near = G[a, b0, c, 0]
                if near > .5: t += max(adim, (near - .4) * .5); continue
                fx -= a; fy -= b0; fz -= c; v0 = v1 = v2 = v3 = 0.
                for p in range(8):
                    pa, pb, pc = p & 1, (p >> 1) & 1, p >> 2; w = (fx if pa else 1 - fx) * (fy if pb else 1 - fy) * (fz if pc else 1 - fz); v0 += w * G[a + pa, b0 + pb, c + pc, 0]; v1 += w * G[a + pa, b0 + pb, c + pc, 1]; v2 += w * G[a + pa, b0 + pb, c + pc, 2]; v3 += w * G[a + pa, b0 + pb, c + pc, 3]
                if v0 < .16:
                    A, B, C = kat(R, x, y, z, sure); yas = min(1., max(0., v1)); alev_ = yum(.02, .30, v2)   # 0 beden içi, 1 serbest alev
                    kop = gur(R, x * 1.1, y * .55 - sure * .8, z * 1.1 + 40); d = v0 + (.05 + .34 * yas) * (1 - B) + .10 * (1 - C) - .06 + alev_ * yum(.45, .9, yas) * yum(.42, .60, kop) * .5   # kenar lif lif açılır, uçlar kopar
                    ro = yum(.035, -.045, d)
                    if ro > .002:
                        ic = yum(-.10, -.75, v2); A4 = A ** 9; B4 = B ** 7; C4 = C ** 4; kv = A4 * .95 + B4 * .80 + A4 * B4 * 2.4 + B4 * C4 * .8; dip = yum(3.2, -.6, y); kab = math.exp(-max(0., v3 + .02) * 9.) 
                        isi = kv * (1 - .62 * yas) * (.55 + .55 * alev_ + .10 * dip) * (1 - .55 * ic) + .10 * alev_ * (1 - yas); sig = (1.15 + 2.9 * (1 - alev_) + 2.2 * ic) * (.55 + .9 * kv) * ro
                        q = isi * 1.15; w1 = yum(.02, .42, q); w2 = yum(.80, 1.55, q); w3 = yum(1.7, 3.0, q); em = (.16 + 1.9 * isi) * ro; e0 = CD[0] * (1 - w1) + C1[0] * w1; e1 = CD[1] * (1 - w1) + C1[1] * w1; e2 = CD[2] * (1 - w1) + C1[2] * w1; e0 += (C2[0] - e0) * w2; e1 += (C2[1] - e1) * w2; e2 += (C2[2] - e2) * w2; e0 += (C3[0] - e0) * w3; e1 += (C3[1] - e1) * w3; e2 += (C3[2] - e2) * w3
                        kk = kab * ro * 2.6 * (.35 + .65 * B); al = 1 - math.exp(-sig * adim * 1.9); k = T * al * (.20 + 1.30 * isi) * golge; r += k * e0; g += k * e1; b += k * e2; k2 = T * adim * kk; r += k2 * C2[0]; g += k2 * C2[1]; b += k2 * C2[2]; T *= 1 - al
                t += adim
            out[i, j, 0] = r; out[i, j, 1] = g; out[i, j, 2] = b; out[i, j, 3] = T
    return out
@njit(parallel=True, **F)
def yuzey_kat(R, P, m, s, kx, ky, kz):
    H, W = m.shape; o = np.zeros((H, W, 3), np.float32)
    for i in prange(H):
        for j in range(W):
            if m[i, j]: a, b, c = kat(R, P[i, j, 0] * kx, P[i, j, 2] * ky, -P[i, j, 1] * kz, s); o[i, j, 0] = a; o[i, j, 1] = b; o[i, j, 2] = c
    return o
ANA, KOR, UCU, DER = lin((.07, .60, .60)) * 1.25, lin((1.0, .66, .24)) * 1.25, lin((1.0, .90, .66)) * 1.45, lin((.020, .085, .115))
def kati_renk(d, sure, gece, yakin=False):
    """yoğun kısımlar: aynı ateşin koyu, sıkışmış katları. döner renk, alfa, derinlik"""
    m = d["m"]; f_ = 13 if yakin else 7; p = cv2.bilateralFilter(np.where(m[..., None], d["p"], 0).astype(np.float32), f_, .10, f_ / 3); n = cv2.bilateralFilter(d["n"].astype(np.float32), f_, .35, f_ / 3.5); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6; k = np.where(m, np.clip(np.round(d["v"][..., 0]), 0, 12), 0).astype(int); u, v = d["v"][..., 1], d["v"][..., 2]; vw = d["kam"] - p; dep = np.linalg.norm(vw, axis=-1); vw /= dep[..., None] + 1e-6; c = (n * vw).sum(-1); n = np.where(c[..., None] < 0, -n, n); nv = np.clip(np.abs(c), 0, 1); K = yuzey_kat(R3, p, m, sure, 1.25, 1.25, 1.25); A, B, C_ = K[..., 0], K[..., 1], K[..., 2]; kv = A ** 9 + B ** 7 * .8 + (A * B) ** 6 * 2; fv = v - np.floor(v)
    g = 1.0 if not gece else .10; gun = np.clip((n * np.array([.62, -.42, .66])).sum(-1), 0, 1) * 1.15 * g + (.42 * g + .02) * (.5 + .5 * n[..., 2]); alt = np.clip(-n[..., 2] * .8 - n[..., 1] * .25 + .1, 0, 1)   # alttan vuran kendi ateşi
    T = np.zeros(m.shape + (3,), np.float32)
    for a, c_ in {BEDEN: (.07, .20, .23), LEVHA: (.060, .185, .215), KASK: (.10, .20, .22), YUZ: (.20, .30, .31), NAMLU: (.20, .33, .36), SAP: (.05, .09, .11), MADEN: (.30, .25, .15), GOZ: (1, 1, 1)}.items(): T[k == a] = lin(c_)
    C = T * gun[..., None] * (.55 + .75 * B[..., None] ** 2) + T * ANA * alt[..., None] * 5; ak = np.select([k == YUZ, k == NAMLU, k == MADEN, k == SAP, k == KASK, k == BEDEN], [.10, 0, .08, .05, .12, .16], .20); C += ANA * (np.clip(B, 0, 1) ** 3 * (.10 + .9 * np.where(k == LEVHA, fv, .35) ** 2) * np.isin(k, (LEVHA, BEDEN, KASK)) * .55)[..., None]; C += (ANA * .85) * (kv * ak)[..., None] + KOR * (np.clip(kv - .8, 0, 2) * ak * .55)[..., None]
    L = k == LEVHA; dikis = np.where(L, ss(.80, .99, fv + (B - .5) * .10), 0); C += (KOR * .75 + ANA * .4) * (dikis * (.25 + .9 * B ** 2))[..., None]; ince = np.where(L, ss(.90, .985, np.abs(((u + .5) % 1) - .5) * 2), 0); C *= (1 - .45 * ince)[..., None]; C += ANA * ((1 - nv) ** 3 * np.where(np.isin(k, (YUZ, NAMLU, MADEN)), .12, .5))[..., None]
    Yz = k == YUZ
    if Yz.any():   # yüz: gölgede, kendi göz ışığı ve alttan ateş
        ko = np.clip((n * np.array([.50, -.45, .74])).sum(-1), 0, 1); asg = np.clip((n * np.array([-.35, -.55, -.75])).sum(-1), 0, 1); gz = (k == GOZ).astype(np.float32); s_ = max(2., m.shape[1] * (.022 if yakin else .0025)); hal = cv2.GaussianBlur(gz, (0, 0), s_) * 1.0; ce = cv2.GaussianBlur(np.where(Yz, dep, 0).astype(np.float32), (0, 0), s_ * .35) / np.maximum(cv2.GaussianBlur(Yz.astype(np.float32), (0, 0), s_ * .35), 1e-3) - dep; ce2 = np.clip(ce * (26 if yakin else 12), -1, .8); dok = .80 + .4 * K[..., 2] ** 2
        c_ = lin((.25, .34, .35)) * (ko ** 1.7 * (1.15 if not gece else .20) + .02)[..., None] + ANA * T * (asg ** 1.4 * 3.0)[..., None] + KOR * (np.clip(hal, 0, .6) * np.clip(ce2 * -1.5 + .55, .15, 1.6) * (1.15 if yakin else .8))[..., None]; c_ = c_ * (np.clip(.80 + ce2 * 1.1, .10, 1.35) * (.72 + .5 * K[..., 2] ** 1.5))[..., None]; catl = B ** 16 * (A > .62); c_ += (KOR * .8)[None, None] * (catl * .7)[..., None]; C = np.where(Yz[..., None], c_, C)
    KS = k == KASK; C = np.where(KS[..., None], C * (.45 + .9 * gun[..., None]), C); C += (KOR * .8 + ANA * .4) * (np.where(KS, ss(.62, .97, v + (B - .5) * .25), 0) * .45 * (.2 + B ** 3))[..., None]
    N = k == NAMLU; dal = .30 + .055 * np.sin(v * 95) + .05 * np.sin(v * 41 + 1.3) + .03 * np.sin(v * 173); C = np.where(N[..., None], DER * .9 + C * .42 + ANA * .10 * (B ** 3)[..., None], C); C = np.where((N & (u < dal))[..., None], C + lin((.45, .74, .72)) * .42, C); C = np.where((N & (np.abs(u - dal) < .03))[..., None], C + UCU * .22, C); C = np.where((N & (u < .07))[..., None], KOR * .5 + UCU * .75, C)
    S = k == SAP; a = np.abs(((u * 2 + v) % 1) - .5) * 2; b = np.abs(((u * 2 - v) % 1) - .5) * 2; bag = np.maximum(ss(.36, .44, a), ss(.36, .44, b)); C = np.where(S[..., None], C * (.5 + bag[..., None]) + KOR * .12 * (1 - bag[..., None]), C); C = np.where((k == GOZ)[..., None], UCU * 1.7 + KOR * .5, C)
    # levha kenarı yanarak biter: alt ucu ve dış çizgisi lif lif
    al = np.where(m, 1., 0.); er = np.where(L, .30 * ss(.45, 1, fv) + .10, 0); al = np.where(L, ss(.0, .10, .62 * B + .38 * C_ + .30 - er - .36 * ss(.70, 1, fv)) * .93, al); al = np.where(k == BEDEN, .95, al); al = np.where(KS, ss(0, .08, 1.12 - v + (B - .6) * .30), al); yan = np.where(L, ss(.16, .02, .62 * B + .38 * C_ + .30 - er - .36 * ss(.70, 1, fv)) , 0) * al; C += (KOR * .9 + ANA * .5) * yan[..., None]
    return C.astype(np.float32), al.astype(np.float32), np.where(m, dep, 1e3).astype(np.float32), k
def ciz(ad, gece, sure=0., adim=.045, bol=1):
    d = dict(np.load(Y + "gecis\\" + ad + ".npz")); hv = np.load(Y + "gecis\\okibi_hacim.npz"); W, H = [int(x) for x in d["res"]]; C, al, dep, k = kati_renk(d, sure, gece, ad.endswith("yuz")); ax = math.tan(math.radians(float(d["fov"])) / 2); ax, ay = (ax, ax * H / W) if W >= H else (ax * W / H, ax)
    if bol > 1: C, al, dep = C[::bol, ::bol], al[::bol, ::bol], dep[::bol, ::bol]; H, W = dep.shape
    M = d["M"]; O = np.array([d["kam"][0], d["kam"][2], -d["kam"][1]], np.float64); o = yuru(hv["g"], hv["lo"].astype(np.float64), float(hv["dx"]), R3, O, M.astype(np.float64), ax, ay, float(d["shift"]), H, W, dep, C, al, adim, sure, gece, ANA, KOR, UCU, DER, dep, 1.25 if not gece else 1.5); return o, k
def zemin(gece):
    """oyun karesi (Konoha çevresi, güneydoğu). gök 230 satır aynalanarak uzatıldı"""
    a = np.array(Image.open(r"D:\Naruto 3D Game\Ekran görüntüleri\2026-12-20_harita\OYUN_konoha_cevresi_once.png").convert("RGB").crop((0, 1154, 960, 1670))); a = a.astype(np.float32); a[:56, :176] = cv2.GaussianBlur(a[:56, 180:186].mean(1), (1, 1), 0)[:, None]
    for q in range(3): a[:56, :176, q] = np.convolve(np.pad(a[:56, 180:186, q].mean(1), 8, mode="edge"), np.ones(17) / 17, "valid")[:, None]
    t0 = np.median(a[:6].reshape(-1, 3), 0); t1 = np.median(a[60:80, 300:500].reshape(-1, 3), 0); u = np.linspace(1, 0, 230)[:, None, None]; ust = t0 + (t0 - t1) * .9 * u ** .8 + 0 * a[:1]; ge = ss(0, 1, np.linspace(0, 1, 46))[:, None, None]; ust[-46:] = ust[-46:] * (1 - ge) + (a[1:47][::-1]) * ge; a = np.clip(np.vstack([ust, a]), 0, 255).astype(np.uint8); a = np.array(Image.fromarray(a).resize((1920, 1492), Image.LANCZOS)); z = lin(a / 255.)
    if gece: l = z.mean(-1, keepdims=True); z = (z * .35 + l * .65) * np.array([.030, .050, .105], np.float32) * 1.25; yy = np.linspace(0, 1, 1492)[:, None, None]; z = z * (1 - .25 * yy)
    return z
def kaydet(a, ad): Image.fromarray((np.clip(srgb(a), 0, 1) * 255 + .5).astype(np.uint8)).save(Y + ad); print(ad, a.shape, flush=True)
def ton(a): return np.where(a < .6, a, .6 + .4 * (1 - np.exp(-(a - .6) / .4)))
def g2(H, W, fx, fy, t): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return yuzey_g(R3, xx * fx, yy * fy, t * 7.3)
@njit(parallel=True, **F)
def yuzey_g(R, X, Y_, z):
    o = np.zeros(X.shape, np.float32)
    for i in prange(X.shape[0]):
        for j in range(X.shape[1]): o[i, j] = gur(R, X[i, j], Y_[i, j], z)
    return o
def tam(gece):
    z = zemin(gece); H, W = z.shape[:2]; o, k = ciz("okibi_kati", gece); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); P = 78.; gx, gy = 1090 + .3 * P, 910 + 3.1 * P; ufuk = 905
    zem = ss(ufuk - 10, ufuk + 30, yy); U = lambda cx, cy, a, b: ((xx - cx) / a) ** 2 + ((yy - cy) / b) ** 2; r = g2(H, W, .017, .055, 1); r2 = g2(H, W, .05, .15, 2)
    # basılmış, kavrulmuş toprak; elin altında ayrı çukur
    for cx, cy, a, b in ((gx, gy + 8, 5.4 * P, 1.25 * P), (1090 + 4.6 * P, gy + 1.0 * P, 2.0 * P, .60 * P)): kv = ss(1.05, .45, U(cx, cy, a, b) + (r - .5) * 1.1 + (r2 - .5) * .5) * zem; z = z * (1 - .90 * kv[..., None]) + lin((.12, .085, .07)) * (.05 if gece else .55) * kv[..., None]; cat = np.abs(2 * g2(H, W, .035, .10, 5) - 1); z += KOR * (ss(.07, .0, cat) * ss(.35, .9, kv) * .55)[..., None]
    isk = np.exp(-U(gx, gy, 9.0 * P, 3.0 * P) * 1.1) * zem + np.exp(-U(gx, gy - 1.2 * P, 11 * P, 1.6 * P)) * .55 * (yy > 700); z = z * (1 + isk[..., None] * np.array([.35, 1.5, 1.45]) * (7.5 if gece else .55)) + isk[..., None] * ANA * (.035 if gece else .0)
    gol = np.exp(-U(gx - 3.4 * P, gy + .9 * P, 5.0 * P, .75 * P)) * zem * (0 if gece else .5); z = z * (1 - gol[..., None])
    # ısı havayı büker: gövdenin çevresindeki manzara dalgalanır
    par = 1 - o[..., 3]; hl = cv2.GaussianBlur(par, (0, 0), 42) * (yy < gy); bx = (g2(H, W, .022, .012, 11) - .5) * 26 * hl; by = (g2(H, W, .022, .012, 12) - .5) * 16 * hl; z = cv2.remap(z.astype(np.float32), xx + bx, yy + by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if not gece: z = z * (1 - .16 * cv2.GaussianBlur(par, (0, 0), 150)[..., None])   # yanında hava kararır
    im = z * o[..., 3:4] + o[..., :3]; ag = np.load(Y + "gecis\\okibi_agac%d.npy" % int(gece)).astype(np.float32); aa = ag[..., 3:4]; on = ag[..., :3] * (1 if gece else .9); dip = ss(gy + 60, gy - 150, yy)[..., None]; im = im * (1 - aa) + on
    # kopan kıvılcımlar
    rg = np.random.default_rng(5); L = np.zeros((H, W), np.float32)
    for _ in range(300): x = gx + rg.normal() * 4.2 * P; y = gy + 60 - abs(rg.normal()) * 6.0 * P; l = rg.uniform(2, 9); cv2.line(L, (int(x), int(y)), (int(x + rg.normal() * 4), int(y - l)), float(rg.uniform(.3, 1)), 1 if rg.random() < .75 else 2, cv2.LINE_AA)
    im = im + KOR * L[..., None] * 1.1
    if gece: par_ = cv2.GaussianBlur(np.clip(im - .55, 0, 3), (0, 0), 9); im = im + par_ * .22
    kaydet(ton(im), "OKIBI_%s.png" % ("gece" if gece else "gunduz"))
def yakin(gece=False):
    o, k = ciz("okibi_yuz", gece, adim=.03); z = cv2.resize(zemin(gece)[60:700, 300:1100].astype(np.float32), (o.shape[1], o.shape[0]), interpolation=cv2.INTER_CUBIC); z = cv2.GaussianBlur(z, (0, 0), 6); kaydet(ton(z * o[..., 3:4] + o[..., :3]), "OKIBI_yuz.png")
if __name__ == "__main__":
    for i in sys.argv[1].split(","): {"gunduz": lambda: tam(False), "gece": lambda: tam(True), "yuz": lambda: yakin(False)}[i]()
