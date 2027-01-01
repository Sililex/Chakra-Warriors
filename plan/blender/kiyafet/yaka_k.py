"""yaka_k: kaynağa göre biçimlenen dik yaka (2026-12-28 gece). Eski G.yaka (kanon_k → y_akatsuki.yaka_dik) "flare"ı yok sayıp her sete AYNI
dışa açılan huniyi veriyordu ("niye hepsi aynı yaka"). Eski işlev korunan setler için olduğu gibi kalır; yeni setler bunu kullanır.

yaka(G, renk, ic, stil, biye=None, **ayar)   — G.ust ile dış giysi giyildikten sonra çağrılır (G._kum gerekir)
  stil (kaynaklardan, _tmp/ref/yaka/):
    esofman   : Naruto eşofmanı — boyna yakın, çeneye dek dik, önde fermuarda neredeyse kapalı, hafif dışa
    kisa_acik : genç Minato / kısa ceket — alçak dik yaka, önü açık
    yuksek    : Madara savaş cübbesi / Nagato — çok yüksek, boyundan uzak geniş halka, arkası önünden yüksek, önü V açık
    acilan    : On Kuyruk Madara / Hagoromo cübbesi — yüksek; önde iki kanat dışa devrilir (içi görünür)
    devrik    : Kawaki — geniş, dışa yatık devrik yaka, önü geniş açık
    otsutsuki : Isshiki — başın arkasına dek çok yüksek, güçlü dışa açılan, önü geniş açık
  ayar: h (arka boy m), h_on (önde boy oranı), pay (boyundan uzaklık m), flare (tepede dışa açılma m), flare_on (önde ek açılma oranı),
        egri (açılma eğrisi üssü), taban (yaka dibinin giysiden yüksekliği; boyun biyesi taşarsa büyüt), dip (önde taban derinliği; açık renk ceket üstünde koyu yaka dibi görünürse küçült), gap0 / gap1 (ön açıklığın yarım açısı, rad: dipte / tepede), kal (kalınlık), egim (tepede öne / arkaya eğim m)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *

STIL = {
    "esofman":   dict(h=.060, h_on=.82, pay=.012, flare=.010, flare_on=.0, egri=1.8, gap0=.040, gap1=.150, kal=.0060, egim=0.0),
    "kisa_acik": dict(h=.042, h_on=.70, pay=.012, flare=.012, flare_on=.3, egri=1.5, gap0=.300, gap1=.440, kal=.0050, egim=0.0),
    "yuksek":    dict(h=.118, h_on=.55, pay=.030, flare=.026, flare_on=.2, egri=1.4, gap0=.220, gap1=.620, kal=.0065, egim=-.010),
    "acilan":    dict(h=.105, h_on=.40, pay=.022, flare=.040, flare_on=1.4, egri=1.5, gap0=.180, gap1=1.05, kal=.0060, egim=-.006),
    "devrik":    dict(h=.075, h_on=.50, pay=.018, flare=.045, flare_on=.7, egri=1.1, gap0=.300, gap1=.950, kal=.0055, egim=0.0),
    "otsutsuki": dict(h=.125, h_on=.32, pay=.034, flare=.070, flare_on=.6, egri=1.8, gap0=.300, gap1=1.00, kal=.0065, egim=-.018),
}


def yaka(G, renk, ic, stil="esofman", biye=None, ad="yaka", **ayar):
    yz = (getattr(G, "v", None), getattr(G, "f", None))
    try: return _yaka(G, renk, ic, stil, biye, ad, **ayar)
    finally: G.v, G.f = yz                                                                        # arma / desen yine giysiye otursun


def _yaka(G, renk, ic, stil, biye, ad, **ayar):
    if getattr(G, "_kum", None) is None: print("yaka atlandi: dis giysi yok"); return
    P = dict(STIL[stil]); P.update(ayar); o = G.o; nk = G.j["Neck"]; renk, ic = np.asarray(renk, float), np.asarray(ic, float)
    biye = np.asarray(biye, float) if biye is not None else ic * .85
    y0 = G.boyun - .028 * o; cen = np.array([nk[0], 0, nk[2] - .004]); na, nh = 72, 12
    Yc = K.Yuzey(*G.kumas()); A0 = np.linspace(P["gap0"], 2 * np.pi - P["gap0"], na)
    def isin_r(Yz, A, y):
        d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); O = np.c_[cen[0] + 0 * A, np.full(len(A), y), cen[2] + 0 * A]; t = Yz.isin(O, d, .4)[0]; return np.where(np.isfinite(t), t, np.nan)
    ytop = lambda A: G.boyun + P["h"] * o * (P["h_on"] + (1 - P["h_on"]) * ((1 - np.cos(A)) / 2) ** .8)
    yy = np.linspace(G.boyun - .004 * o, G.boyun + P["h"] * o, 10)                                    # taban halkası BOYUN + giysinin boyun ağzı (omuz kumaşı değil: yanlara yayılıyordu)
    rb = np.nanmax(np.stack([isin_r(G.T.Y, A0, y) for y in yy] + [isin_r(Yc, A0, G.boyun + .004 * o)]), 0)
    rb = np.where(np.isfinite(rb), rb, np.nanmedian(rb)); rb = Y.g1(rb, 3, mode="nearest") + .010 * o
    on_a = lambda A: ((1 + np.cos(A)) / 2) ** 2                                                       # 1 önde, 0 arkada
    def rf_al(A):                                                                                     # taban yüksekliğinde giysi yüzeyi: yaka dibi kumaşın üstüne otursun (arada boşluk kalmasın)
        d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); O = np.c_[cen[0] + 0 * A, y0 - P.get("dip", .028) * o * on_a(A) + .006 * o, cen[2] + 0 * A]; t = Yc.isin(O, d, .4)[0]; return np.where(np.isfinite(t), t, np.nan)
    V = []
    for t in np.linspace(0, 1, nh):
        g = P["gap0"] + (P["gap1"] - P["gap0"]) * t ** 1.4; A = np.linspace(g, 2 * np.pi - g, na)
        s_ = np.clip(t / .30, 0, 1); s_ = s_ * s_ * (3 - 2 * s_)                                      # dipte giysiye oturur, sonra paya çıkar
        r_ust = np.interp(A, A0, rb) + P["pay"] * o
        if t == 0.0: rf0 = rf_al(A); rf0 = np.where(np.isfinite(rf0) & (rf0 < r_ust + .060 * o), rf0 + P.get("taban", .002) * o, np.interp(A, A0, rb)); RF = (A.copy(), rf0)
        r_alt = np.interp(A, RF[0], RF[1])
        r = r_alt + (r_ust - r_alt) * s_ + P["flare"] * o * t ** P["egri"] * (1 + P["flare_on"] * on_a(A))
        yb = y0 - P.get("dip", .028) * o * on_a(A); y = yb + (ytop(A) - yb) * t                                    # önde taban daha derin: ceketin alçak ön boyun ağzının altına girer
        z_e = P["egim"] * o * t ** 1.5                                                                # tepe öne (+) / arkaya (-) eğilir
        V.append(np.stack([cen[0] + np.sin(A) * r, y, cen[2] + np.cos(A) * r + z_e], 1))
    Gq = np.stack(V, 1)                                                                               # (açı, yükseklik)
    du = np.gradient(Gq, axis=0); dv = np.gradient(Gq, axis=1); nn = np.cross(du, dv); dis = Gq - np.array([cen[0], 0, cen[2]]) * [1, 0, 1] - [0, 1, 0] * Gq[..., 1:2]
    if (nn * dis).sum() < 0: Gq = Gq[::-1]
    v, f = Y.levha(Gq, P["kal"]); m = na * nh; c = np.zeros((len(v), 3)); c[:m] = G.boya(v, f, renk)[:m]; c[m:2 * m] = ic; c[2 * m:] = biye
    G.giy(ad, v, f, c); G.hedef[ad] = 1600
    top = Gq[:, -1]; N_ = nrm(top * [1, 0, 1] - [cen[0], 0, cen[2]]); k_ = P["kal"]
    vv, ff, _ = Y.supur(top + N_ * .0005, N_, UP + 0 * N_, [(0, 0), (.0015, -.0025), (0, -.0050), (-k_ - .001, -.0050), (-k_ - .001, 0)]); G.giy(ad + "b", vv, ff, biye * .95)
    return Gq
