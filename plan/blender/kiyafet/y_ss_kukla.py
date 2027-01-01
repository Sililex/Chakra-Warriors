"""ss_kukla: Kugutsu Shōzoku v3 (yalnız erkek) — 2026-12-28. Kaynak: refs/kiyafet/kankuro/ (e.png tam boy, c.png + h.png arma, a.png yaka / kayış):
  - BOL SİYAH ÜST ("tunik"): uzun kollu, kalçanın altına inen, etekte açılan; belde siyah sargı kuşak
  - DAR YÜKSEK BALIKÇI YAKA: çeneye kadar, yatay katlı
  - iki KREM KAYIŞ: omuz üstünden iner, koltuk altından sırta döner (sırt çantası gibi)
  - göğüste YUVARLAK ARMA: beyaz çerçeve, yarısı sarı yarısı kızıl
  - bol siyah pantolon, baldır sargısı, eldiven
python y_ss_kukla.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from parca import supur

H = K.hexc
SIYAH, SIYAH_A, SIYAH_G = H("1D1B20"), H("2C2A31"), H("121115")
BEJ, BEJ_G = H("D9CCAE"), H("A89A7E")
SARI, KIZIL, CERCEVE = H("D8BC6A"), H("74202F"), H("D5D3CF")
sar = lambda a: np.mod(a + np.pi, 2 * np.pi) - np.pi


def ton(h, orta, acik, koyu):
    k, a = ss(-.15, -.6, h)[:, None], ss(.3, .75, h)[:, None]; c = orta * (1 - k) + koyu * k; return c * (1 - a) + acik * a


def yuzeye(P, Yq, off, tur=4, f=None):
    """eğriyi yüzeye yatır: en yakın nokta + normal yönünde pay; araya düzgünleştirme"""
    for _ in range(tur):
        q, fi, w, _u = Yq.yakin(P); n = nrm(Yq.al(Yq.n, fi, w)); P = q + n * off
        P = np.r_[P[:1], (P[:-2] + 2 * P[1:-1] + P[2:]) / 4, P[-1:]]
    q, fi, w, _u = Yq.yakin(P); n = nrm(Yq.al(Yq.n, fi, w)); return q + n * off, n


def tunik(G):
    """bol uzun kollu üst: gövdeden ayrık, etekte açılır, kolda bol; bel kuşağında büzülür"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; cz = j["Hips"][2]; bel = G.belY; et = G.kalca - .095 * o
    B = T.govde_boru(et - .05, 1.17 * o, lambda y, A: (.020 - .010 * np.exp(-((y - bel) / (.05 * o)) ** 2) + .026 * ss(bel - .02, et, y)) * o, sark=.08)
    def alan(p):
        d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kw = T.Y.al(T.kolW, fi, w)
        pay = .0185 + .006 * ss(.2, .6, kw) * np.sin(np.pi * np.clip(t / 1.85, 0, 1)) - .008 * ss(1.45, 1.8, t) * ss(.3, .7, kw)   # kol bol, bilekte dar
        return Y.smin(d - pay * o, T.boru_uzak(p, B), .016)
    v, f = K.sdf_ag(alan, [-.70, et - .06, -.36], [.70, 1.45 * o, .38], h=.0092, yum=1.5, duz=6)
    v, f = K.kes(v, f, G.boyun + .006 * o - .22 * (v[:, 2] - nz) - v[:, 1])
    tl, tr = T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]
    v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) > .17 * o, 1.80 - np.where(v[:, 0] > 0, tl, tr), .5))     # kol ağzı
    v, f = K.kes(v, f, v[:, 1] - et - .004 * o * np.sin(np.arctan2(v[:, 0], v[:, 2] - cz) * 5))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); v = G.it(v, .0090, 3)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); x, y = np.abs(v[:, 0]), v[:, 1]; alt = ss(bel, et, y)
    r = np.random.RandomState(2); h = np.zeros(len(v))
    for c in np.linspace(-np.pi, np.pi, 11, endpoint=False): d = sar(a - c - r.uniform(-.15, .15)) / r.uniform(.10, .16); h += (1 if r.rand() < .6 else -1) * np.exp(-d * d) * r.uniform(.6, 1)
    buz = np.sin((y - .5 * x) / o * 150) * np.exp(-((y - bel - .035 * o) / (.040 * o)) ** 2)                 # kuşak üstünde büzgü
    h = np.clip(h * alt + .8 * buz, -1, 1); v = v + K.normaller(v, f) * (h * .0062 * o)[:, None]; v = K.duzle(G.it(v, .0072, 2), f, 2)
    W = K.agirlik(v, f, T.Y, T.W, 35); hp = np.zeros(W.shape[1]); hp[T.P.i("Hips")] = 1; b = (.55 * ss(G.kalca + .03 * o, et, v[:, 1]))[:, None]; W = W * (1 - b) + hp * b
    V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); c = ton(h, SIYAH * 1.10, SIYAH_A * 1.12, SIYAH_G); c = np.where((ast > .6)[:, None], SIYAH_G, c[src])
    T.ekle("tunik", V2, F2, c, W[src]); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["tunik"] = 9000
    return v, f, W


def kayislar(G, Yb):
    """omuz üstünden inip koltuk altından sırta dönen yassı bez kayış (sağ + sol kapalı halka)"""
    o, j = G.o, G.j; nz = j["Neck"][2]; ch = j["UpperChest"][1]
    from scipy.interpolate import CubicSpline
    for sg in (-1, 1):
        K_ = np.array([[.072, G.boyun + .022 * o, nz], [.074, G.boyun - .030 * o, nz + .12], [.098, ch - .005 * o, nz + .16], [.122, ch - .075 * o, nz + .12],
                       [.170, ch - .100 * o, nz], [.112, ch - .075 * o, nz - .12], [.084, ch - .005 * o, nz - .16], [.074, G.boyun - .030 * o, nz - .11], [.072, G.boyun + .022 * o, nz]])
        K_[:, 0] *= sg
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K_, axis=0), axis=1))]; s = np.linspace(0, t[-1], 150)
        P = CubicSpline(t, K_, bc_type="periodic")(s); P, N = yuzeye(P, Yb, .0045)
        Tt = nrm(np.gradient(P, axis=0)); U = nrm(np.cross(N, Tt)); N = nrm(np.cross(Tt, U)); en, kal = .032 * o, .0062 * o
        ks = [(x * en / 2, kal * (.6 + .4 * np.cos(x * np.pi / 2) ** .6)) for x in np.linspace(-1, 1, 9)] + [(x * en / 2, -.0015) for x in np.linspace(1, -1, 5)[1:-1]]
        V, F = supur(P, U, N, ks, False, True); W = K.agirlik(V, F, G.T.Y, G.T.W, 25)
        A = G.T.P; kol_ = [x for x, ad in enumerate(A.ad) if "Arm" in ad or "Hand" in ad]; W[:, kol_] *= .15; W /= W.sum(1, keepdims=True)
        hh = np.r_[np.cos(np.linspace(-1, 1, 9) * np.pi / 2) - .4, np.full(3, -1.0)]; hv = np.r_[np.tile(hh, len(P)), 0, 0]
        G.T.ekle("kayis", V, F, ton(hv, BEJ, BEJ * 1.05, BEJ_G), W)
    G.hedef["kayis"] = 2400


def arma(G, Yb):
    """göğüste yuvarlak arma: kumaşa oturan disk; beyaz çerçeve, sol yarı sarı, sağ yarı kızıl"""
    o = G.o; nz = G.j["Neck"][2]; cy = G.j["UpperChest"][1] - .045 * o; R_ = .062 * o
    rs = np.r_[np.linspace(0, .84, 12), .86, .93, 1.0]; na = 64; a = np.arange(na) * 2 * np.pi / na + np.pi / 2
    P = np.array([[r * R_ * np.cos(q), cy + r * R_ * np.sin(q), nz + .25] for r in rs for q in a])
    d = np.tile([0, 0, -1.0], (len(P), 1)); hit = Yb.isin(P, d, .5)[0]
    hit = np.where(np.isfinite(hit), hit, np.nanmedian(hit[np.isfinite(hit)])); P = P + d * hit[:, None]; P[:, 2] += .0042
    i = np.arange(na); k = (i + 1) % na; F = np.concatenate([np.r_[np.c_[i, i + na, k + na], np.c_[i, k + na, k]] + na * m for m in range(len(rs) - 1)])
    if K.normaller(P, F)[:, 2].mean() < 0: F = F[:, ::-1]
    rr = np.repeat(rs, na); c = np.where((P[:, 0] < 0)[:, None], SARI, KIZIL); c = np.where((rr > .85)[:, None], CERCEVE, c)
    W = K.agirlik(P, F, G.T.Y, G.T.W, 20); G.T.ekle("arma", P, F, c, W); G.hedef["arma"] = 1900


def yaka(G):
    """dar yüksek balıkçı yaka: boynu sarar, çeneye kadar, yatay katlar"""
    o, T, j = G.o, G.T, G.j; N = j["Neck"]; nu, nv = 80, 26; U_ = np.linspace(0, 2 * np.pi, nu, endpoint=False); S = np.linspace(0, 1, nv); UU, SS = np.meshgrid(U_, S, indexing="ij")
    rr = o * (.066 - .022 * ss(0, .45, SS) + .0035 * np.sin(SS * np.pi * 4.5) * (1 - .4 * ss(.7, 1, SS)) + .002 * ss(.85, 1, SS))
    yy = G.boyun - .016 * o + (.072 - .014 * np.cos(UU)) * o * SS
    P = np.stack([np.sin(UU) * rr * 1.06, yy, N[2] + .006 + np.cos(UU) * rr], -1).reshape(-1, 3)
    f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu; n = K.normaller(P, f); d_ = P - N; d_[:, 1] = 0
    if (n * d_).sum() < 0: f = f[:, ::-1]
    W = K.agirlik(P, f, T.Y, T.W, 30); A = T.P; ek = np.zeros(W.shape[1]); ek[A.i("Neck")] = .7; ek[A.i("UpperChest")] = .3; W = W * .25 + ek * .75; W /= W.sum(1, keepdims=True)
    V2, F2, src, ast = K.cift_yuz(P, f, .0040 * o, 1.3); h = (np.sin(SS * np.pi * 4.5) * .9).ravel(); c = ton(h, SIYAH, SIYAH_A, SIYAH_G); c = np.where((ast > .6)[:, None], SIYAH_G, c[src])
    T.ekle("yaka", V2, F2, c, W[src]); G.hedef["yaka"] = 2200


def ss_kukla(G):
    o, T = G.o, G.T
    dar.tak(G); G.alt(SIYAH, SIYAH * .92, kol=1.88, sargi=SIYAH * .85, pa=.30, bol=.022, yaka=.020)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    v, f, W = tunik(G); Yb = K.Yuzey(v, f)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.kusak(SIYAH_A * 1.15, aci=-40, kat=2, uc=False)
    yaka(G); kayislar(G, Yb); arma(G, Yb)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kukla", g); ss_kukla(G); G.yaz("ss_kukla", "ozgun"); print("BITTI ss_kukla", g)
