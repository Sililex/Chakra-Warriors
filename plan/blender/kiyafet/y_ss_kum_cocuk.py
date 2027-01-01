"""ss_kum_cocuk: Suna Kodomo — 2026-12-28. Kaynak: Gaara Part I (refs/anime/full/gaara/Gaara_first_Part_I_png) + oyundaki tanım
("kol ağzı file bantlı kısa kollu siyah tulum, sağ omuzdan dize sarkan kırık beyaz şal, çapraz kahve kayış, bol siyah pantolon, beyaz bilek sargısı, siyah sandalet").
  - KISA KOLLU SİYAH TULUM, kol ağzının altında FİLE BANT
  - SAĞ OMUZDAN önde dize, arkada uyluğa sarkan KIRIK BEYAZ ŞAL
  - sol omuzdan sağ kalçaya ÇAPRAZ KAHVE KAYIŞ (iki metal toka); siyah pantolon (hafif pay), baldırda BEYAZ SARGI
sal(): omuzdan sarkan şal; başka setler de kullanır.
python y_ss_kum_cocuk.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kum_cocuk_<g>.bin, sonra bitir.sh ss_kum_cocuk mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

SIYAH = R(.150, .130, .125); BEYAZ_ = R(.860, .855, .830); KAHVE = R(.400, .255, .160); FILE_ = R(.180, .170, .180); METAL_ = R(.640, .640, .670); SARGI_ = R(.900, .890, .860)


def sal(G, x0, en, on_y, arka_y, renk, kal=.0035, n=40, nw=7):
    """x0 hizasındaki omuzdan sarkan şal: önde on_y'ye, arkada arka_y'ye iner. Göğsün en önünden dikey düşer"""
    o, T = G.o, G.T; V = T.v; xs = x0 + np.linspace(-en / 2, en / 2, nw) * o; tepe = []
    def yuz(y, x, on):
        m = (np.abs(V[:, 1] - y) < .012 * o) & (np.abs(V[:, 0] - x) < .020 * o) & (T.kolW < .3)
        return (V[m, 2].max() if on else V[m, 2].min()) if m.any() else np.nan
    for x in xs:
        mt = (np.abs(V[:, 0] - x) < .015 * o) & (T.kolW < .3) & (np.abs(V[:, 2] - G.j["Neck"][2]) < .05 * o) & (V[:, 1] < G.boyun + .02 * o); tepe.append(V[mt, 1].max())
    G_ = []
    for x, ty in zip(xs, tepe):
        col = []
        for on, y_son in ((True, on_y), (False, arka_y)):
            ys = np.linspace(ty - .010 * o, y_son, n); z = np.array([yuz(y, x, on) for y in ys]); z = np.where(np.isfinite(z), z, np.nan)
            z = np.fmax.accumulate(np.nan_to_num(z, nan=-9)) if on else -np.fmax.accumulate(np.nan_to_num(-z, nan=-9))
            z = z + (.012 if on else -.012) * o; col.append(np.c_[np.full(n, x), ys, z])
        f_, b_ = col; zc = G.j["Neck"][2]
        k = np.linspace(0, np.pi, 9)[1:-1]; ust = np.c_[np.full(len(k), x), ty + .012 * o + .004 * o * np.sin(k), zc + (f_[0, 2] - zc) * (1 + np.cos(k)) / 2 + (b_[0, 2] - zc) * (1 - np.cos(k)) / 2]
        G_.append(np.r_[f_[::-1], ust, b_])
    Gd = np.array(G_).transpose(1, 0, 2); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W; vv, ff = Y.levha(Gd, kal); G.giy("sal", vv, ff, renk); G.kv, G.kW = e
    G.carp.append((vv, ff)); G.hedef["sal"] = 1800


def yol(G, K3, n=90, pay=.0):
    """kontrol noktalarından geçen yolu en dış yüzeye oturtur (en yakın nokta, 3 tur yumuşatma); döner P, N"""
    Yb = getattr(G, "_Yb", None) or K.Yuzey(G.T.v, G.T.f); G._Yb = Yb; P = Y.yeniden(np.asarray(K3, float), n)
    for _ in range(4):
        q, fi, w, _u = Yb.yakin(P); N = nrm(Yb.al(Yb.n, fi, w)); P = q
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    q, fi, w, _u = Yb.yakin(P); N = nrm(Yb.al(Yb.n, fi, w)); N = nrm(np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode="edge"), np.ones(7) / 7, "valid"), 0, N))
    return q + N * pay, N


def bant(G, P, N, kal, en, renk, ad, kabar=0.0, kat=0, seed=0):
    """yol boyunca bez bandı: yuvarlak köşeli kesit; kabar > 0 ise toplu bez (enine kıvrımlar, boy boyu değişen kabarma)"""
    o = G.o; T_ = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(N, T_)); n = len(P); m = 28; t = np.linspace(0, 2 * np.pi, m, endpoint=False)
    u = np.linspace(0, 1, n)[:, None]; rng = np.random.default_rng(seed)
    kv = kal * (1 + kabar * (.5 + .5 * np.sin(u * 23 + rng.uniform(0, 6)))) * o
    ev = en * o * (1 - kabar * .25 * (.5 + .5 * np.sin(u * 17 + 1.3)))
    bx = np.cos(t)[None] * ev / 2; nx = (.5 + .5 * np.sin(t))[None] * kv * (1 - .3 * (np.abs(np.cos(t)) ** 6)[None])
    if kabar: nx = nx + kabar * .006 * o * np.sin(np.cos(t)[None] * 9 + u * 5) * (np.sin(t)[None] > 0)
    prof = np.stack([nx + .0015, bx], 2); v, f, _ = Y.supur(P, N, B, prof); G.giy(ad, v, f, renk); G.carp.append((v, f))


def sal_ucu(G, a0, a1, y0, y1, renk, kal=.0040):
    """şalın kalçadan dize sarkan ucu: önde a0..a1 açı aralığında, kıvrımlı dikey bez"""
    from scipy.ndimage import gaussian_filter
    o = G.o; nz = G.j["Neck"][2] * .5; nu, nv = 11, 26; A = np.radians(np.linspace(a0, a1, nu)); s_ = np.linspace(0, 1, nv); YY = y0 + (y1 - y0) * s_
    P = np.stack([G.cevre(A, np.full(nu, y)) for y in YY], 1); r = np.hypot(P[..., 0], P[..., 2] - nz); r = np.where(np.isfinite(r), r, np.nan)
    for k in range(1, nv): r[:, k] = np.fmax(r[:, k], np.nan_to_num(r[:, k - 1], nan=0) - .004 * o)
    r = np.nan_to_num(r, nan=np.nanmedian(r)); r = gaussian_filter(r, (1.0, 1.5), mode="nearest") + (.022 + .030 * s_[None] + .010 * np.sin(np.linspace(0, 4 * np.pi, nu))[:, None] * (.3 + s_[None])) * o
    A2 = A[:, None] + .10 * s_[None] * np.sin(np.linspace(0, np.pi, nu))[:, None] * 0
    GG = np.stack([np.sin(A2) * r, np.broadcast_to(YY[None], r.shape), np.cos(A2) * r + nz], 2); v, f = Y.levha(GG, kal)
    W = K.agirlik(v, f, G.T.Y, G.T.W, 30); G.T.ekle("sal", v, f, G.boya(v, f, renk, .5, .012), W); G.carp.append((v, f)); G.hedef["sal"] = 2400


def ss_kum_cocuk(G):
    """2026-12-29 v2 baştan, kaynak refs/anime/full/gaara/Gaara_first_Part_I_png.jpg"""
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, SIYAH * .92, kol=.42, sargi=SARGI_, pa=.36, bol=.026, yaka=.030)
    G.ten_kol(.38, 1.99)
    Yz = K.Yuzey(T.v + nrm(T.n) * .0016 * o, T.f); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], .36, .78, Yz, FILE_, 18, .7, .0011)   # kol ağzının altında dirseğe dek file
    G.kv, G.kW = e
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    nz, cz, ax = j["Neck"][2], j["Hips"][2], abs(j["LeftUpperArm"][0])
    def capraz_yol(sx, y_alt, yan):          # sx: başlangıç omzu (+1 sol, -1 sağ); karşı kalçaya iner; yan: kalçada ne kadar yana
        F = [(-sx * yan * o, y_alt, cz + .25), (-sx * .045 * o, G.belY + .030 * o, cz + .25), (sx * .005 * o, G.belY + .110 * o, nz + .25), (sx * .055 * o, G.boyun - .085 * o, nz + .25),
             (sx * .085 * o, G.boyun - .030 * o, nz + .10)]
        Bk = [(x, y, nz - (z - nz) * 1.0) for x, y, z in F[::-1]]
        return F + [(sx * .100 * o, G.boyun + .000 * o, nz)] + Bk
    P, N = yol(G, capraz_yol(1, G.kalca + .000 * o, .115)); P = G.it(P + N * (.006 + .014 * ss(G.belY + .14 * o, G.boyun - .02 * o, P[:, 1]) * ss(nz, nz + .05 * o, P[:, 2]))[:, None] * o, .004, 3); bant(G, P, N, .0050, .058, KAHVE, "kayis")
    G._dn = None; G.yz()
    for k in (30, 46):                                                                                  # kayış üstünde iki toka
        T_ = nrm((P[k + 1] - P[k - 1])[None])[0]; Bv = nrm(np.cross(N[k], T_)[None])[0]; G.disk(P[k] + N[k] * .007 * o, Bv, T_, N[k], .015 * o, .0050, METAL_, n=4, ad="toka")
    aci = np.degrees(np.arctan2(P[4, 0], P[4, 2] - nz * .5)); G.cep(aci, P[4, 1], .062 * o, .034 * o, METAL_, kal=.0070, kapak=False, kose=.05, ad="plaka")   # kalçada Suna alın plakası
    # kırık beyaz şal: sağ omuzdan göğsü çaprazlayıp sol kalçaya; ucu önde dize sarkar
    P, N = yol(G, capraz_yol(-1, G.belY - .030 * o, .085), pay=.017 * o); P = P + N * (.016 * o * ss(G.belY + .14 * o, G.boyun - .02 * o, P[:, 1]) * ss(nz, nz + .05 * o, P[:, 2]))[:, None]; P = G.it(P, .008, 3); bant(G, P, N, .0130, .105, BEYAZ_, "sal", kabar=.30, seed=3)
    G._dn = None; G.yz()
    sal_ucu(G, 10, 42, G.belY - .010 * o, G.diz + .090 * o, BEYAZ_ * .98)
    G.hedef.update({"kayis": 1200, "toka": 200, "sal": 2400, "plaka": 300, "desen": 600})

if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kum_cocuk", g); ss_kum_cocuk(G); G.yaz("ss_kum_cocuk", "ozgun"); print("BITTI ss_kum_cocuk", g)
