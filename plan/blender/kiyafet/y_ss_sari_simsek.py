"""ss_sari_simsek: Kōsen Haori — 2026-12-28. Kaynak: Minato (refs/anime/minato.jpg: lacivert-mavi uzun kollu içlik, ön kolda iki gri bant, yeşil yelek (yüksek yaka,
dörder bölmeli parşömen cepleri), dar mavi pantolon, sağ uylukta kılıf, bilekte beyaz sargı) + oyundaki tanım ("Konoha takımı üstüne alev etekli beyaz haori").
  - KONOHA TAKIMI: mavi içlik (ön kolda iki gri bant), yeşil yelek (yüksek yuvarlak yaka, fermuar, iki dörtlü parşömen cebi), mavi pantolon + bilek sargısı
  - DİZE İNEN BEYAZ HAORİ: önü açık, dirseğe kısa kollar, etek ucunda yukarı yalayan KIRMIZI ALEVLER (kumaştan kesilmiş şerit)
python y_ss_sari_simsek.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_sari_simsek_<g>.bin, sonra bitir.sh ss_sari_simsek mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

MAVI = R(.130, .250, .380); YESIL = R(.420, .500, .340); YESILK = R(.260, .320, .200); GRI = R(.700, .710, .730); BEYAZ_ = R(.900, .900, .890); BEYAZK = R(.700, .700, .700)
KIRMIZI = R(.780, .160, .100); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def alev_bant(G, W, et, renk, adim=26.0, taban=.030, boy=.110, pay=.0016, ad="alev"):
    """W parçasının etek ucunda yukarı doğru sivrilen alev dilleri: kumaşın kopyası kesilir, alev çizgisinin altı kalır"""
    o = G.o; v0, f0 = np.asarray(W["v"], float), np.asarray(W["f"]); nv = K.normaller(v0, f0); v = v0 + nv * pay * o
    ok = v[:, 1] < et + (taban + boy + .03) * o; fq = f0[ok[f0].all(1)]
    uq0, F0 = np.unique(fq, return_inverse=True); v, f1 = v[uq0], F0.reshape(-1, 3)
    for _ in range(2): v, f1 = K.bol(v, f1)
    rs = np.random.RandomState(7); n_ = int(round(360 / adim)); amp = .55 + .45 * rs.rand(n_); egik = (rs.rand(n_) - .5) * .5
    def h(vv):
        a = (np.degrees(np.arctan2(vv[:, 0], vv[:, 2])) + 360) % 360; k = (a // adim).astype(int) % n_; t = (a % adim) / adim
        tt = np.clip(t + egik[k] * 0, 0, 1); dil = (1 - np.abs(2 * tt - 1)) ** 1.6
        return et + (taban + boy * amp[k] * dil) * o
    hz = h(v); vv, ff = K.kes(v, f1, hz - v[:, 1]); L = [x for x in G._adalar(ff, len(vv)) if len(x) > 6]
    if not L: print("ALEV YOK"); return
    F_ = np.concatenate(L); uq, F2 = np.unique(F_, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0012)
    Wt = Y.agirlik_kop(G.T, vv, v0, W["W"]); renk = np.asarray(renk, float); V2, F3, src, ast = K.kenarla(vv, ff, .0016, .003)
    G.T.ekle(ad, V2, F3, np.where((ast > .6)[:, None], renk * .7, G.boya(vv, ff, renk, .4, .008)[src]), Wt[src]); G.hedef.update({ad: 2400})


def ss_sari_simsek(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(MAVI, kol=1.88, yaka=.050)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]
    for sd in ("Left", "Right"):
        for t in (1.12, 1.80): uzuv_halka(G, W_i, sd, "kol", t, .022, GRI, kal=.0035, yuk=.0010)     # ön kolda iki gri bant
    hem = G.ay + .30 * (G.diz - G.ay)
    G.pantolon(MAVI, hem, 0, False, False); G.kilif(SARGI_, KOMUR_)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .42 * (G.diz - G.ay), pay=.0105)
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.62, 1.74, 1.85): uzuv_halka(G, W_s, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_s, sd, "bacak", 1.585, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    G.ust("yelek", YESIL, YESILK, (G.kalca - (G.kalca - .010 * o)) / o, "dik", kol=0, gen=.012, dik=.018, kat=.014, bel=True, ucgen=6000)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    G.atki(YESIL * .96, .040, (), dy=.010)                                                          # yüksek yuvarlak yaka
    G.cizgi(np.zeros(30), np.linspace(G.boyun - .020 * o, G.kalca - .012 * o, 30), YESILK, .0045, .0026, "fermuar")
    for a in (-24, 24):
        G.cep(a, G.belY + .120 * o, .074, .080, YESIL * .94, .010, False)                               # dörtlü parşömen cebi
        for dx in (-1.5, -.5, .5, 1.5): G.cizgi(np.full(10, a + dx * 6.0), np.linspace(G.belY + .085 * o, G.belY + .155 * o, 10), YESILK, .0030, .0034, "cep_dikis")
    et = G.diz - .010 * o
    G.ust("haori", BEYAZ_, BEYAZK, (G.kalca - et) / o, "acik", kol=.95, kol_gen=.018, gen=.040, kat=.012, ac=(.080, .110), eri=BEYAZ_ * .95, eri_en=.020, biye_en=.0050, yirt=.30, bel=False, ucgen=8000)
    W_h = [q for q in T.parca if q["ad"] == "haori"][-1]; G.sirt_pant_sil(et)
    alev_bant(G, W_h, et, KIRMIZI)
    G.hedef.update({"haori": 7400, "yelek": 5600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sari_simsek", g); ss_sari_simsek(G); G.yaz("ss_sari_simsek", "ozgun"); print("BITTI ss_sari_simsek", g)
