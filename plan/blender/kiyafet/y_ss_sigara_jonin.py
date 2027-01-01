"""ss_sigara_jonin: Kemuri Jōnin (yalnız erkek) — 2026-12-29 v3 baştan (oturan yelek, kendi yakası), referans: dükkân fotoğrafı (v1_165).
  - lacivert takım: tam kol, bileğe yakın koyu bilezik; pantolon diz altında biter, incikte beyaz sargı, siyah bot
  - ZEYTİN YEŞİLİ TAKTİK YELEK: kalçaya inen, boynu saran yüksek dik yaka, önde fermuar, göğüste iki çift yatay kapaklı cep, sırtta büyük kızıl girdap
  - üst kolda kalın beyaz sargı bandı, omuz başında kızıl girdap arması
  - belde önden sarkan beyaz üçgen peştamal, ortasında siyah halka içinde kızıl 火
python y_ss_sigara_jonin.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kenshi import sarili_bez
from y_sansho import sarmal_sdf
from y_koylu5 import H

LACI, LACIK = H("2B3140"), H("222733"); YES, YESK = H("525A3A"), H("363C26"); BEYAZ_, KIZIL, SIYAH_ = H("E6E4DC"), H("B83A33"), H("1A1A1E"); GRI, KIZK, KESE = H("B9BBBA"), H("5A1A18"), H("A39478")


def pestamal(G, am, ust, uc, yan):
    """belden önden sarkan üçgen beyaz bez: kenarları yan hizasında, ortası uca iner; bedenin önüne oturur, hafif dalgalı"""
    from scipy.ndimage import gaussian_filter
    o, j = G.o, G.j; nu, nv = 27, 18; A = np.linspace(-am, am, nu); mz = j["Neck"][2] * .5; s_ = np.linspace(0, 1, nv)
    AL = yan + (uc - yan) * (1 - np.abs(A) / am) ** 1.15; YY = ust + (AL[:, None] - ust) * s_[None]
    Hh = np.stack([G.cevre(A, YY[:, k]) for k in range(nv)], 1); r = np.hypot(Hh[:, :, 0], Hh[:, :, 2] - mz); r = np.nan_to_num(r, nan=np.nanmedian(r))
    for k in range(1, nv): r[:, k] = np.maximum(r[:, k], r[:, k - 1] - .004)
    r = gaussian_filter(r, (1.5, 1.2), mode="nearest") + .016 * o + .0022 * o * np.cos(A[:, None] * 14) * s_[None]
    GG = np.stack([np.sin(A)[:, None] * r, YY, np.cos(A)[:, None] * r + mz], 2); v, f = Y.levha(GG, .0040)
    W = G.govde_kop(v); W = (G.kos_ek or G.etek_W(uc, .55, .35))(v, W); c = G.boya(v, f, GRI, .5, .012); G.T.ekle("palto", v, f, c, W); G.carp.append((v, f))


def yelek(G):
    """oturan taktik yelek (2026-12-29 v3): göğüs dolgulu, bel hizasında düz biten etek, kolsuz (omuz başını örter), önde orta fermuar"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; et, yk = G.kalca + .030 * o, G.boyun + .006 * o
    gogus = lambda p: ss(G.belY + .02 * o, G.belY + .16 * o, p[:, 1]) * ss(G.boyun, G.boyun - .07 * o, p[:, 1]) * (p[:, 2] > nz - .02 * o)
    B = T.govde_boru(et - .04, G.belY + .14 * o, lambda y, A: .030 * o, sark=.0)
    def alan(p): return Y.smin(T.Y.isaretli(p, 8)[0] - (.0210 + .0090 * gogus(p)) * o, T.boru_uzak(p, B), .010)
    v, f = K.sdf_ag(alan, [-.42, et - .04, -.34], [.42, yk + .05, .36], h=.0080, yum=1.4, duz=5)
    ust = lambda v: yk - v[:, 1] + .30 * np.maximum(v[:, 2] - nz, 0) * ss(.03 * o, .10 * o, np.abs(v[:, 0]))       # önde hafif açılan oyuk
    kolev = lambda v: np.where(v[:, 0] > 0, G.kol_evi(v, "Left"), G.kol_evi(v, "Right")) + .030 * o
    def kolsuz(v):
        r = np.full(len(v), .05)
        for sd, y_ in (("Left", 1), ("Right", -1)): t, d = T.kol_t(v, sd); r = np.where((v[:, 0] * y_ > .10 * o) & (t > .12), np.minimum(r, d - .085 * o - .4 * (t - .12) * 0), r)
        return r
    for s in (ust, kolev, kolsuz, lambda v: v[:, 1] - et): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); v = G.it(v, .0070, 3); n = K.normaller(v, f)
    a = np.arctan2(v[:, 0], v[:, 2] - nz * .5)
    h = .6 * np.cos(a * 9) * ss(G.belY + .05 * o, et, v[:, 1]) + .5 * np.sin(v[:, 1] / o * 60 + a * 2) * ss(G.boyun - .02 * o, G.belY, v[:, 1]) * .4
    v = v + n * (h * .0016 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30)
    V2, F2, src, ast = K.cift_yuz(v, f, .0080 * o, 1.6)
    c = G.boya(V2, F2, np.where((ast > .6)[:, None], YESK, YES[None] * (1 + .05 * h[src, None])), .5, .010)
    T.ekle("yelek", V2, F2, c, W[src]); G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); return v, f, W


def yaka(G):
    """kalın yuvarlak dik yaka: boyun dibinden çene altına, arkada biraz daha yüksek; önde dar açıklık, ağzı hafif dışa döner"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; y0 = G.boyun - .010 * o
    top = lambda p: G.boyun + (.036 + .062 * ss(nz + .04 * o, nz - .04 * o, p[:, 2])) * o
    def alan(p):
        t = np.clip((p[:, 1] - y0) / (.08 * o), 0, 1); ra, rb = (.068 + .018 * t) * o, (.060 + .016 * t) * o
        return (np.hypot(p[:, 0] / ra, (p[:, 2] - nz + .012 * o) / rb) - 1) * rb
    v, f = K.sdf_ag(alan, [-.20, y0 - .03, nz - .20], [.24, G.boyun + .15, nz + .24], h=.0055, yum=1.3, duz=4)
    on = lambda v: np.where(v[:, 2] > nz, np.abs(v[:, 0]) - .028 * o - .35 * np.maximum(v[:, 1] - G.boyun - .02 * o, 0), .05)
    for s in (lambda v: top(v) - v[:, 1], lambda v: v[:, 1] - y0, on): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.004); v = G.it(v, .0050, 3); v = v + (T.Y.isaretli(v, 8)[0] < .006 * o)[:, None] * 0; W = K.agirlik(v, f, T.Y, T.W, 20)
    V2, F2, src, ast = K.cift_yuz(v, f, .0095 * o, 1.8)
    c = G.boya(V2, F2, np.where((ast > .6)[:, None], YESK, YES * .97), .5, .010); T.ekle("yaka", V2, F2, c, W[src]); G.carp.append((v, f))


def ss_sigara_jonin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LACI, LACIK, kol=1.90, sargi=BEYAZ_, pa=.30, bol=.020, yaka=.020); G.kilif(BEYAZ_, LACIK * 1.1)
    G.kolluk(SIYAH_, 1.72, 1.80, (), pay=.0055)                                                     # bilekte koyu bilezik
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yi = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    for sd, s_ in (("Left", 1), ("Right", -1)):
        a_, b_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; ek = nrm((b_ - a_)[None])[0]
        for t, k in ((.56, 0), (.65, 1), (.74, 2)): G.giy("bant", *Y.halka(G.T, Yi, a_ + (b_ - a_) * t, ek, .012 * o, .0030, yuk=.0008, na=60, egim=(.02 * (-1) ** k, 0), ic=.002)[:2], BEYAZ_ * (1 - .02 * k))
        q_ = a_ + (b_ - a_) * .30 + R(s_ * .060, .008, 0) * o; G.desen(q_, .036, lambda u, w: np.maximum(np.maximum(np.abs(u), np.abs(w)), (np.abs(u) + np.abs(w)) / 1.35) - .85, KIZIL, ad="desen", yuzey=(W_i["v"], W_i["f"]), pay=.0028, ayna=(s_ < 0))
        G.desen(q_, .026, sarmal_sdf(2.2, .07), KIZK, ad="desen", yuzey=(W_i["v"], W_i["f"]), pay=.0040, ayna=(s_ < 0))
    G.kv, G.kW = e
    v_y, f_y, W_y = yelek(G); yaka(G); G._dn = None; G.yz(); G.yuzey(v_y, f_y, W_y)
    for a in (-31, -23, -15, 15, 23, 31): G.cep(a, G.belY + .085 * o, .018 * o, .100 * o, YES * .88, kal=.0120, kapak=False, kose=.08)
    for a in (-24, 24): G.cep(a, G.boyun - .085 * o, .070 * o, .060 * o, YES * .95, kal=.0090, kapak=True, dugme=H("8C8E8A"), kose=.20)
    yy = np.linspace(G.kalca + .035 * o, G.boyun + .000 * o, 30); G.cizgi(np.full(30, 0.0), yy, H("C9C4B4"), .0028, .0022, "cizgi")       # fermuar
    G.desen(R(0, G.boyun - .140 * o, -.40), .080, sarmal_sdf(2.9, .075), KIZIL, ad="desen", yuzey=(v_y, f_y), pay=.0040)
    G.dis(G.kalca - .20 * o, True); G._dn = None; G.yz()
    G.halka("kusak", G.kalca + .010 * o, .030, .0060, GRI * .97); G._dn = None; G.yz()
    pestamal(G, np.radians(34), G.kalca + .020 * o, G.kalca - .130 * o, G.kalca - .030 * o)
    W_o = [q for q in T.parca if q["ad"] == "palto"][-1]; p = W_o["v"][np.argmax(W_o["v"][:, 2] - np.abs(W_o["v"][:, 1] - (G.kalca - .040 * o)) * 3 - np.abs(W_o["v"][:, 0]) * 6)]
    G.desen(p, .022, yazi_sdf("火", kalin=3), KIZIL, ad="desen", yuzey=(W_o["v"], W_o["f"]), pay=.0040)
    G.hedef.update({"desen": 2200, "cizgi": 300, "palto": 1000, "yelek": 7000, "yaka": 2000, "bant": 600})

if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sigara_jonin", g); ss_sigara_jonin(G); G.yaz("ss_sigara_jonin", "ozgun"); print("BITTI ss_sigara_jonin", g)
