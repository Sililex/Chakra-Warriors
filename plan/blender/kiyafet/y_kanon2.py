"""Kanon setler SIFIRDAN (2026-12-27 gece, kullanıcı: "köylülerinki hariç hepsini yap"). Tasarım, renk, kesim oyundaki hâlden (eski_bak.py paftası)
ve anime referansından; model Blender kumaş benzetimiyle sıfırdan. Kanji / yelpaze / arma kumaşa oturan ayrı ince kat.
python y_kanon2.py <set> <m|f>  → _tmp/kiyafet_bl/ozgun/<set>_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *

BEYAZ_K = R(.90, .88, .82); LAC_ = R(.13, .15, .26)
sirt = lambda G, y: np.array([0, y, G.j["Neck"][2] - .5])                    # sırt ortası (en yakın kumaş noktası alınır)
on = lambda G, a, y: np.array([np.sin(np.radians(a)) * .5, y, G.j["Neck"][2] + np.cos(np.radians(a)) * .5])


def kage_cubbe(G, trim, ch, etek_y, kol=1.80, ic=BEYAZ_K, pant=BEYAZ_K, hak=.030, ky=None, eri_en=.020, biye_en=.018, gen=.080, kol_gen=.060, ac=(.050, .062), sargi=None, iki=False):
    """Kage cübbesi: beyaz, önü açık uzun cübbe; etek ucu ve ön kenar köy renginde, sırtta köyün kanjisi"""
    o = G.o; G.alt(ic, pant, kol=1.70, hak=hak, sargi=sargi or SARGI)
    G.ust("cubbe", BEYAZ_K, trim, (G.kalca - etek_y) / o, "acik", kol=kol, kol_gen=kol_gen, gen=gen, ac=ac, eri=trim, eri_en=eri_en, biye_en=biye_en, bel=False, ucgen=7000)
    if iki: G.serit_y(etek_y + .045 * o, trim, .010, ad="serit")
    G.sirt_pant_sil(etek_y)
    G.kanji(ch, sirt(G, ky if ky is not None else G.boyun - .23 * o), .100, trim)


def set_hokage(G):          # beyaz cübbe, kalın kızıl etek bandı (üstünde beyaz çizgi) + kol ağzı, kızıl içlik, beyaz rulo boyun atkısı, sırtta 火, beyaz hakama
    o = G.o; K_ = R(.74, .12, .10); kage_cubbe(G, K_, "火", G.diz - .02 * o, ic=K_ * .95, biye_en=.034); G.serit_y(G.diz + .040 * o, K_, .012, ad="serit"); G.atki(BEYAZ_K, .022, ())

def set_kazekage(G):        # beyaz uzun cübbe, yeşil çift etek çizgisi + ön çizgi, büyük beyaz başlık yaka, sırtta 風
    o = G.o; kage_cubbe(G, R(.16, .46, .26), "風", G.ay + .10 * o, ky=G.belY - .14 * o, iki=True, eri_en=.010, biye_en=.012); G.yaka(BEYAZ_K, BEYAZ_K * .9, .10, .20, .55, flare=.05)

def set_mizukage(G):        # beyaz cübbe, enli mavi ön bant + etek bandı, sırtta 水, lacivert içlik
    o = G.o; kage_cubbe(G, R(.16, .34, .72), "水", G.diz - .06 * o, ic=LAC_, eri_en=.030, biye_en=.030)

def set_tsuchikage(G):      # beyaz cübbe, kahve etek + ön kenar, kızıl boyun atkısı, sırtta 土
    o = G.o; kage_cubbe(G, R(.40, .24, .14), "土", G.diz - .06 * o, ic=R(.42, .27, .17), biye_en=.030); G.atki(R(.62, .14, .12), .020, ((1, .10, 14),))

def set_raikage(G):         # kısa kollu beyaz haori (göğüs açık, ten), sarı kenar, dik beyaz yaka, altın kemer + kolluk, zeytin pantolon, sırtta 雷
    o = G.o; Y_ = R(.92, .72, .14); G.ten_gogus(G.belY - .02 * o); pa = G.alt(R(.9, .72, .58), R(.32, .34, .20), kol=0, pa=.40, sargi=R(.88, .86, .82), bol=.010)
    G.kemer(R(.80, .62, .18), .040); G.kolluk(R(.85, .66, .18), 1.30, 1.92, (.35, .70))
    G.ust("haori", BEYAZ_K, Y_, (G.kalca - (G.diz + .02 * o)) / o, "acik", kol=.62, kol_gen=.045, gen=.060, ac=(.090, .110), eri=Y_, eri_en=.016, biye_en=.020, bel=False, ucgen=6500)
    G.yaka(BEYAZ_K, BEYAZ_K * .92, .12, .45, .75, flare=.04); G.kanji("雷", sirt(G, G.boyun - .22 * o), .085, Y_)

def set_kage(G):            # lacivert tulum üstüne kolsuz beyaz uzun haori, kızıl kenar, sırtta 影
    o = G.o; G.alt(LAC_, LAC_ * .95, kol=1.70, sargi=SARGI, pa=.40, bol=.006)
    G.ust("haori", BEYAZ_K, R(.74, .12, .10), (G.kalca - (G.diz - .04 * o)) / o, "acik", kol=0, gen=.060, ac=(.060, .070), eri=R(.74, .12, .10), eri_en=.012, biye_en=.014, bel=False, ucgen=6000)
    G.kol_sargi(t0=1.62, tur=5); G.sirt_pant_sil(G.diz - .04 * o); G.kanji("影", sirt(G, G.boyun - .23 * o), .085, R(.74, .12, .10))

def set_uchiha(G):          # lacivert dik yakalı kısa kollu üst (sırtta yelpaze), siyah kolluk, siyah diz altı şort, baldır sargısı, uyluk kılıfı
    o = G.o; N_ = R(.12, .14, .24); G.alt(N_ * .9, R(.10, .10, .12), kol=0, pa=.62, bol=.010, kilif=True)
    G.ust("ust", N_, N_ * .70, .10, "dik", kol=.55, kol_gen=.020, gen=.020, dik=.060, bel=False, ucgen=6000)
    G.yaka(N_, N_ * .85, .11, .14, .42, flare=.020); G.kolluk(R(.09, .09, .10), 1.18, 1.92, ()); G.uchiha(sirt(G, G.boyun - .20 * o), .095)


def alev_sdf(u, w):
    """etek ucundan yukarı yalayan siyah alev dişleri (Sennin cübbesi)"""
    fr = np.mod(u * .9 + .5, 1.0); dis = (1 - np.abs(2 * fr - 1)) ** 1.6; return np.maximum(w - (-.55 + 1.25 * dis), np.maximum(-1.0 - w, np.abs(u) - 1.5))

def sarmal_sdf(u, w):
    """Uzumaki sarmalı: açılı spiral şerit + dış halka"""
    P_ = .30; r = np.hypot(u, w); a = np.arctan2(w, u); t = (r - P_ * np.mod(a, 2 * np.pi) / (2 * np.pi)) / P_; d = (np.abs(t - np.round(t)) * P_) - .055
    d = np.where(r < .10, np.maximum(d, .10 - r), d)
    return np.maximum(np.minimum(d, np.abs(r - .95) - .05), r - 1.0)

def set_aburame(G):         # zeytin yeşili dize inen kapüşonlu palto (dik yaka, ön fermuar çizgisi), sırtta kese, koyu zeytin diz altı pantolon
    o = G.o; Z = R(.42, .45, .26); G.alt(Z * .7, R(.25, .27, .16), kol=1.70, pa=.40, bol=.012)
    G.ust("palto", Z, Z * .72, (G.kalca - (G.diz + .02 * o)) / o, "dik", kol=1.86, kol_gen=.040, gen=.070, dik=.075, bel=False, ucgen=7000)
    G.baslik_inik(Z * .95); G.cizgi(4, np.linspace(G.boyun + .04 * o, G.diz + .03 * o, 40), R(.80, .78, .62), .0040, .0026, "fermuar"); G.sirt_pant_sil(G.diz + .02 * o)

def set_yamanaka(G):        # lacivert uzun kollu takım, yeşil dolgulu yelek, kolsuz dize inen kızıl haori, kol sargısı
    o = G.o; N_ = R(.14, .17, .29); G.alt(N_, N_ * .95, kol=1.70, pa=.40, bol=.006); G.ust("yelek", R(.36, .42, .24), R(.24, .28, .15), .040, "dik", kol=0, gen=.012, kat=.008, dik=.030, bel=False)
    K_ = R(.58, .11, .12); G.ust("haori", K_, K_ * .62, (G.kalca - (G.diz - .02 * o)) / o, "acik", kol=0, gen=.060, ac=(.080, .085), eri=K_ * .8, eri_en=.012, bel=False); G.kol_sargi(t0=1.55, tur=5); G.sirt_pant_sil(G.diz - .02 * o)

def set_kaguya(G):          # açık gri bol kimono (derin V yaka), kalın mor ip kuşak (fiyonklu), koyu pantolon, baldır sargısı
    o = G.o; A = R(.80, .79, .78); G.alt(R(.20, .19, .22), R(.17, .16, .19), kol=0, pa=.40, bol=.010)
    G.ust("kimono", A, A * .72, (G.kalca - (G.diz + .06 * o)) / o, "capraz", kol=1.45, kol_gen=.050, gen=.050, vy=1.06, yirt=.10, bel=True, ucgen=7000); G.halat(R(.42, .30, .58), r=.0170, kat=1, fiyonk=True)

def set_chinoike(G):        # gri kısa çapraz dōgi, kızıl kuşak, gri boyun bezi, bol gri pantolon, çizgili baldır sargısı
    o = G.o; A = R(.44, .43, .41); G.alt(R(.30, .29, .28), R(.36, .35, .33), kol=1.70, pa=.40, bol=.026, sargi=R(.62, .60, .56))
    G.ust("dogi", A, A * .70, .14, "capraz", kol=1.60, kol_gen=.020, gen=.026, bel=True); G.kusak(R(.62, .12, .12), aci=10, kat=2); G.atki(R(.28, .28, .27), .017, ())

def set_goken(G):           # yeşil tek parça takım + yeşil dolgulu yelek, kızıl bel bandı, turuncu baldır ısıtıcısı, kol sargısı
    o = G.o; Y_ = R(.13, .40, .18); G.alt(Y_, Y_ * .95, kol=1.70, pa=.80, bol=.0, sargi=R(.95, .50, .10)); G.ust("yelek", R(.22, .42, .20), R(.15, .28, .13), .030, "dik", kol=0, gen=.010, kat=.008, dik=.030, bel=False)
    G.kemer(R(.70, .12, .10), .034); G.kol_sargi(t0=1.40, tur=6); G.atki(R(.95, .50, .10), .020, ())

def set_sennin_shugyo(G):   # turuncu takım üstüne dirsek kollu uzun kızıl cübbe, etek ucunda siyah alev dişleri, siyah kol ağzı
    o = G.o; G.alt(R(.95, .48, .10), R(.95, .48, .10), kol=1.70, pa=.40, bol=.010); K_ = R(.80, .16, .10); et = G.ay + .12 * o
    G.ust("cubbe", K_, R(.08, .07, .08), (G.kalca - et) / o, "acik", kol=1.05, kol_gen=.050, gen=.080, ac=(.060, .070), eri=K_ * .85, eri_en=.012, biye_en=.012, bel=False, ucgen=7000); G.sirt_pant_sil(et)
    for a in np.arange(0, 360, 40): G.desen(on(G, a, et + .055 * o), .060, alev_sdf, R(.08, .07, .08), ad="desen")

def set_hagoromo(G):        # koyu gri uzun cübbe, omuzlarda koyu pelerin örtüsü, içi kızıl dik yaka, kızıl kuşak, gri pantolon
    o = G.o; A = R(.30, .30, .33); G.alt(A * .9, A, kol=1.70, pa=.40, bol=.012); et = G.diz - .05 * o
    G.ust("cubbe", A, A * .7, (G.kalca - et) / o, "capraz", kol=1.80, kol_gen=.030, gen=.050, yirt=.18, bel=True, ucgen=7000); G.kusak(R(.50, .12, .14), aci=0, kat=2, uc=False)
    G.omuz_ortu(A * .82, .150, .300, .46, kenar=A * .6, rulo=False); G.sirt_pelerin(A * .82, G.diz, kenar=R(.50, .10, .12), astar=R(.50, .10, .12)); G.yaka(A * .8, R(.55, .12, .12), .11, .25, .50, flare=.030); G.sirt_pant_sil(et)

def set_uzushio(G):         # kahve lamlı zırh + omuzluk + kalça levhaları, sırtta kızıl sarmal, çizgili kahve bol pantolon, omuzda halat
    o = G.o; D = R(.44, .34, .24); G.alt(R(.30, .22, .16), R(.30, .20, .14), kol=1.70, hak=.040)
    G.zirh(D, lam=0, kenar=D * .6); G.omuzluk(D * .95, kat=2, boy=.11, genis=.10); G.kalca_levha(D * .92, (-60, -20, 20, 60, 140, -140), .160, .050, lam=2, kenar=D * .6)
    G.desen(sirt(G, G.boyun - .20 * o), .085, sarmal_sdf, R(.70, .14, .12), yuzey=(G.zv, G.zf)); G.halat(R(.86, .80, .64), r=.010, y=G.boyun - .02 * o)

def set_uzushio_hime(G):    # beyaz uzun kimono, yeşil-turkuaz kenar, geniş kollar, siyah obi (arkada büyük düğüm)
    o = G.o; B = R(.92, .90, .84); G.alt(B, B, kol=0, pa=.40, bol=.0, sargi=None); et = G.ay + .03 * o
    G.ust("kimono", B, R(.15, .52, .48), (G.kalca - et) / o, "capraz", kol=1.45, kol_gen=.070, gen=.050, eri=R(.15, .52, .48), eri_en=.010, bel=True, ucgen=7000); G.kusak(R(.08, .08, .10), aci=180, kat=3); G.sirt_pant_sil(et)

def set_uzumaki_haha(G):    # beyaz kısa kollu gömlek üstüne kolsuz uzun yeşil elbise (V yaka), sade
    o = G.o; G.ic(R(.92, .91, .88), kol=.55); G.ten_kol(.50, 1.99); et = G.diz - .14 * o; G.pantolon(R(.20, .20, .22), G.ay + .30 * (G.diz - G.ay), .008)
    G.ust("elbise", R(.36, .45, .24), R(.26, .33, .17), (G.kalca - et) / o, "capraz", kol=0, gen=.060, vy=1.08, bel=False, ucgen=6000); G.sirt_pant_sil(et)

def set_nanao(G):           # beyaz kısa kolsuz üst + kızıl çapraz kayışlar, file karın, beyaz mini etek + önde kızıl bez, beyaz kol örtüsü
    o = G.o; G.ic(R(.10, .10, .12), kol=0); G.ten_bacak(G.ay + .05, G.kalca - .10 * o); W_ = R(.90, .88, .84); K_ = R(.72, .12, .12)
    G.ust("ust", W_, K_, .16, "dik", kol=0, gen=.030, dik=.010, bel=True); G.capraz_bant(K_, .022); G.capraz_bant(K_, .022, ters=True); G.kolluk(W_, 1.05, 1.92, ()); G.kemer(K_, .020)

def set_ne(G):              # siyah uzun kollu takım + siyah dik yakalı zırh yelek, gri kol bantları, kol sargısı, sırtta 根
    o = G.o; S = R(.10, .10, .12); G.alt(S, S, kol=1.70, pa=.40, bol=.008, kilif=True); G.zirh(S * 1.2, ust=.10, lam=0, kenar=S * .7)
    G.kol_serit(("ic",), .62, R(.78, .76, .70), .018); G.kol_serit(("ic",), .72, R(.78, .76, .70), .018); G.kol_sargi(t0=1.40, tur=7); G.capraz_bant(R(.24, .20, .16), .016); G.kanji("根", sirt(G, G.boyun - .18 * o), .060, R(.42, .42, .44), yuzey=(G.zv, G.zf))


def daire_sdf(u, w): return np.abs(np.hypot(u, w) - .85) - .10

def set_aogiri(G):          # koyu yeşil uzun palto, krem kürklü yaka + ön kenar, siyah içlik ve pantolon
    o = G.o; Y_ = R(.10, .36, .30); K_ = R(.90, .84, .62); et = G.diz - .10 * o; G.alt(R(.12, .12, .13), R(.13, .13, .14), kol=1.70, pa=.40, bol=.006)
    G.ust("palto", Y_, K_, (G.kalca - et) / o, "acik", kol=1.80, kol_gen=.030, gen=.070, ac=(.040, .050), eri=K_, eri_en=.020, biye_en=.010, bel=False, ucgen=7000); G.atki(K_, .024, ()); G.sirt_pant_sil(et)

def set_awa(G):             # açık gri-mavi uzun açık cübbe (lacivert kenar), göğüs açık, turuncu enli kuşak (sarkan uç), koyu pantolon
    o = G.o; A = R(.64, .72, .70); L_ = R(.22, .26, .44); et = G.ay + .14 * o; G.ten_gogus(G.belY + .04 * o); G.alt(R(.9, .7, .6), R(.16, .17, .22), kol=0, pa=.40, bol=.010)
    G.ust("cubbe", A, L_, (G.kalca - et) / o, "acik", kol=1.70, kol_gen=.050, gen=.070, ac=(.070, .050), eri=L_, eri_en=.012, biye_en=.010, bel=False, ucgen=7000)
    G.kusak(R(.95, .50, .12), aci=-30, kat=2); G.onluk_r(G.diz + .02 * o, .03, R(.95, .50, .12)); G.sirt_pant_sil(et)

def set_funato(G):          # beyaz kısa kabarık kollu dik yakalı tunik (mavi kenar), gri uzun içlik kolu, ip kuşak, beyaz pantolon
    o = G.o; B = R(.92, .90, .84); M = R(.30, .46, .58); G.alt(R(.30, .33, .36), B * .97, kol=1.70, pa=.40, bol=.012)
    G.ust("tunik", B, M, (G.kalca - (G.diz + .10 * o)) / o, "dik", kol=.72, kol_gen=.060, gen=.040, dik=.040, eri=M, eri_en=.008, biye_en=.008, bel=True, ucgen=6500); G.ip(B * .85); G.cizgi(np.linspace(0, -55, 20), np.linspace(G.boyun, G.boyun - .16 * o, 20), M, .008, .0026, "serit")

def set_genso(G):           # krem bez sargılı kısa tunik (koyu çizgiler), kızıl kuşak, çıplak bacak, omuzda kızıl çanta
    o = G.o; Kr = R(.88, .82, .72); G.ten_bacak(G.ay + .05, G.kalca - .08 * o); G.ic(Kr * .9, kol=1.6); G.file_gogus()
    G.ust("tunik", Kr, R(.55, .12, .12), .12, "capraz", kol=1.60, kol_gen=.010, gen=.020, eri=R(.55, .12, .12), eri_en=.010, bel=True); G.cizgile(("tunik", "ic"), R(.30, .22, .18), n=14, oran=.10)
    G.kusak(R(.55, .12, .12), aci=0, kat=1, uc=False); G.kese(R(.55, .12, .12), 95, 1.5)

def set_iburi(G):           # kahve kısa kollu yamalı tunik (göğüste bağcık), ip kuşak, diz altı kahve pantolon, çıplak baldır
    o = G.o; D = R(.46, .34, .20); G.alt(D * .9, R(.36, .26, .15), kol=0, pa=.55, bol=.012, sargi=None); G.ten_bacak(G.ay + .05, G.ay + .55 * (G.diz - G.ay))
    G.ust("tunik", D, D * .7, .13, "dik", kol=.55, kol_gen=.015, gen=.025, dik=.020, bel=True); G.ip(R(.70, .62, .46)); G.bagcik(0, G.boyun - .02 * o, G.boyun - .12 * o, 4, R(.25, .18, .10))
    G.yama(30, G.belY - .05 * o, .05, .05, D * .8); G.yama(-150, G.belY + .05 * o, .06, .05, D * .8)

def set_iryonin(G):         # krem dize inen önlük (dik yaka, kol sargısı), sırtta daire içinde 医, koyu tayt, belde kese
    o = G.o; Kr = R(.90, .86, .72); Kz = R(.66, .16, .14); et = G.diz + .08 * o; G.alt(R(.16, .17, .22), R(.16, .17, .22), kol=1.70, pa=.40, bol=.0, kilif=True)
    G.ust("palto", Kr, Kr * .8, (G.kalca - et) / o, "dik", kol=1.15, kol_gen=.025, gen=.050, dik=.040, ac=(.004, .030), bel=False, ucgen=6500); G.cizgi(np.full(30, 3.0), np.linspace(G.boyun + .03 * o, et + .02 * o, 30), R(.55, .52, .46), .006, .0024, "fermuar"); G.kol_sargi(t0=1.15, tur=6); G.ip(Kr * .8); G.kese(R(.35, .33, .32), 210, 1.2); G.sirt_pant_sil(et)
    c = sirt(G, G.boyun - .20 * o); G.desen(c, .075, daire_sdf, Kz, ad="desen"); G.kanji("医", c, .045, Kz); G.desen(on(G, 28, G.boyun - .13 * o), .042, daire_sdf, Kz, ad="desen"); G.kanji("医", on(G, 28, G.boyun - .13 * o), .025, Kz)

def set_iwa_eski(G):        # haki yelek (cepler, enli omuz), kahve uzun kollu içlik, kahve pantolon, kahve baldır sargısı, bel çantası
    o = G.o; H = R(.40, .38, .26); G.alt(R(.30, .22, .15), R(.28, .21, .15), kol=1.70, pa=.40, bol=.010, sargi=R(.48, .40, .28))
    G.ust("yelek", H, H * .7, .060, "dik", kol=0, gen=.012, kat=.010, dik=.045, bel=False); G.cep(25, G.belY + .06 * o, .055, .050, H * .9); G.cep(-25, G.belY + .06 * o, .055, .050, H * .9); G.kese(R(.46, .40, .38), 60, 1.3)

def set_iwa_kunoichi(G):    # kahve dolgulu yelek, kızıl uzun kollu üst, arkası uzun koyu yeşil önü kısa kızıl etek, file tayt
    o = G.o; G.alt(R(.56, .14, .14), R(.10, .10, .11), kol=1.70, pa=.95, bol=.0, sargi=None); G.file_bacak(R(.10, .10, .11), .05, .70); G.ten_bacak(G.ay + .05, G.kalca - .05 * o)
    G.ust("etek", R(.30, .36, .30), R(.56, .14, .14), (G.kalca - (G.diz - .08 * o)) / o, "acik", kol=0, gen=.040, ac=(.20, .20), bel=False)
    G.ust("yelek", R(.42, .30, .18), R(.30, .21, .12), .060, "dik", kol=0, gen=.012, kat=.010, dik=.030, bel=False)

def set_jinmon(G):          # dize inen koyu kahve açık palto, gri yelekli takım, deri kemer, baldır sargısı
    o = G.o; D = R(.20, .16, .13); et = G.diz - .10 * o; G.alt(R(.36, .34, .32), R(.30, .29, .28), kol=1.70, pa=.40, bol=.012)
    G.ust("yelek", R(.36, .34, .32), R(.25, .24, .23), .060, "dik", kol=0, gen=.010, kat=.006, dik=.020, bel=False); G.kemer(R(.12, .10, .08), .024)
    for y_ in np.linspace(G.boyun - .06 * o, G.belY + .02 * o, 5): G.dugme(0, y_, .007, R(.20, .19, .18))
    G.ust("palto", D, D * .7, (G.kalca - et) / o, "acik", kol=1.86, kol_gen=.030, gen=.080, ac=(.110, .150), bel=False, ucgen=7000); G.yaka(D, D * .8, .13, .30, .55, flare=.05); G.sirt_pant_sil(et)

def set_joki(G):            # zeytin kısa dōgi + kızıl lamlı omuzluk ve kalça levhaları (samuray zırhı), koyu kemer, zeytin bol pantolon
    o = G.o; Z = R(.36, .36, .22); K_ = R(.58, .12, .10); G.alt(K_, Z, kol=1.80, pa=.40, bol=.028); G.kolluk(K_, .10, 1.55, ()); [G.kol_serit(("kolluk",), t, K_ * .40, .016) for t in np.arange(.18, 1.55, .09)]
    G.ust("dogi", Z, Z * .7, .08, "capraz", kol=0, gen=.020, bel=True); G.kolluk(R(.12, .10, .08), 1.55, 1.96, ()); G.halat(K_ * .8, r=.010, y=G.boyun + .01 * o); G.kalca_levha(K_, (-50, 0, 50, 130, 180, -130), .12, .06, lam=3, kenar=K_ * .6); G.kemer(R(.12, .10, .08), .030)

def set_kazekiri(G):        # haki dik yakalı uzun kollu üst + çanta kemeri, haki bol pantolon, bir dizde sargı
    o = G.o; H = R(.44, .42, .26); G.alt(H * .95, H * .9, kol=1.70, pa=.40, bol=.018)
    G.ust("ust", H, H * .7, .08, "dik", kol=1.70, gen=.020, dik=.070, bel=False); G.cep(20, G.belY - .02 * o, .05, .045, H * .9); G.cep(-20, G.belY - .02 * o, .05, .045, H * .9); G.kemer(H * .7, .022); G.uyluk_bant("Right", .45, .060, R(.88, .82, .70)); G.yaka(H, H * .85, .12, .14, .30, flare=.03)

def set_keimu(G):           # zeytin dolgulu yelek (sırtta Uchiha yelpazesi), lacivert uzun kollu içlik, mor uzun etek (etekte krem baklava)
    o = G.o; G.alt(R(.12, .14, .24), R(.12, .14, .24), kol=1.70, pa=.40, bol=.006); et = G.diz - .14 * o; P = R(.30, .16, .24)
    G.ust("etek", P, P * .7, (G.kalca - et) / o, "acik", kol=0, gen=.080, ac=(.06, .26), bel=False, ucgen=6000)
    for a in np.arange(0, 360, 24): G.desen(on(G, a, et + .035 * o), .026, lambda u, w: np.abs(u) + np.abs(w) - 1.0, R(.88, .80, .60), ad="desen")
    Z = R(.40, .44, .26); G.ust("yelek", Z, Z * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.095, bel=False); G.uchiha(sirt(G, G.boyun - .18 * o), .075, yuzey=G.kumas())
    G.cizgi(np.full(30, 3.0), np.linspace(G.boyun + .05 * o, G.belY - .02 * o, 30), R(.86, .82, .70), .004, .0024, "fermuar")
    for a in (-34, -20, 20, 34): G.cep(a, G.belY - .01 * o, .022, .036, Z * .9)


def set_kiri_atki(G):       # zeytin katlı pelerin-atkı (omuzdan göğse), gri kolsuz üst, yeşil ip kuşak, katlı zeytin etek, gri şort, kahve baldırlık
    o = G.o; Z = R(.46, .46, .22); G.alt(R(.50, .49, .46), R(.48, .47, .44), kol=0, pa=.55, bol=.014, sargi=R(.42, .28, .18))
    G.ust("etek", Z, Z * .7, (G.kalca - (G.diz + .02 * o)) / o, "acik", kol=0, gen=.060, ac=(.10, .14), bel=False); G.ust("ust", R(.50, .49, .46), R(.36, .35, .33), .02, "dik", kol=0, gen=.010, dik=.020, bel=False)
    G.omuz_ortu(Z * .95, .230, .280, .40, kenar=Z * .7, rulo=False); G.atki(Z * .95, .036, ()); G.kusak(R(.42, .62, .38), aci=-40, kat=2)

def set_kiri_kenshi(G):     # koyu yeşil kolsuz üst, krem boyun bezi, deri enli kemer, pembe-kahve bol pantolon, çizgili baldır sargısı
    o = G.o; G.alt(R(.20, .22, .18), R(.56, .44, .42), kol=0, pa=.40, bol=.022, sargi=R(.62, .60, .56)); G.ten_kol(0, 1.99)
    G.ust("ust", R(.18, .22, .16), R(.12, .14, .10), .03, "dik", kol=0, gen=.010, dik=.020, bel=False); G.kemer(R(.42, .26, .14), .040); G.atki(R(.84, .78, .64), .040, ())

def set_kiri_kunoichi(G):   # hardal çizgili bol kısa ceket (dik yaka), bel bandı, siyah balon pantolon, krem boyun bezi
    o = G.o; H = R(.50, .40, .20); G.alt(R(.42, .40, .36), R(.14, .14, .15), kol=1.70, pa=.40, bol=.040, sargi=R(.62, .60, .56))
    G.ust("ceket", H, H * .7, .16, "dik", kol=1.60, kol_gen=.030, gen=.040, dik=.040, bel=True, ucgen=6500); G.cizgile(("ceket",), H * .72, n=40, oran=.25); G.atki(R(.84, .78, .64), .030, ())

def set_konoha_eski(G):     # eski Konoha: haki yelek (omuzda ve sırtta kızıl sarmal), lacivert takım, baldır sargısı, uyluk kılıfı
    o = G.o; N_ = R(.14, .17, .30); H = R(.56, .56, .36); G.alt(N_, N_, kol=1.70, pa=.40, bol=.008, kilif=True)
    G.ust("yelek", H, H * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.055, bel=False); G.cep(22, G.belY + .07 * o, .055, .05, H * .9); G.cep(-22, G.belY + .07 * o, .055, .05, H * .9)
    G.desen(sirt(G, G.boyun - .18 * o), .070, sarmal_sdf, R(.70, .16, .12), yuzey=G.kumas()); [G.kol_serit(("ic",), t, R(.86, .84, .76), .012) for t in (1.70, 1.78, 1.86)]; G.cizgi(np.full(30, 3.0), np.linspace(G.boyun + .03 * o, G.belY - .02 * o, 30), H * .6, .004, .0024, "fermuar")

def set_kumo_kenshi(G):     # krem tek omuzlu sarma üst + koyu zeytin kolsuz ceket, koyu zeytin pantolon, kol sargısı
    o = G.o; Z = R(.28, .27, .18); G.alt(R(.88, .84, .70), Z, kol=0, pa=.40, bol=.014); G.ten_kol(0, 1.99)
    G.ust("ceket", Z, Z * .7, .14, "dik", kol=0, gen=.020, dik=.050, ac=(.080, .060), bel=False); G.kol_sargi(t0=1.60, tur=4); G.ip(R(.70, .62, .46))

def set_kumo_kunoichi(G):   # gri kısa kollu bol üst (file göğüs), beyaz bel bandı, kızıl bileklik, koyu kısa etek-şort, uzun gri çizme
    o = G.o; A = R(.56, .54, .50); G.alt(R(.10, .10, .11), R(.30, .32, .26), kol=0, pa=.70, bol=.020); G.ten_bacak(G.diz + .02, G.kalca - .10 * o)
    G.ust("ust", A, A * .7, .10, "acik", kol=.55, kol_gen=.040, gen=.040, ac=(.040, .060), bel=False); G.file_gogus(); G.kemer(R(.88, .86, .84), .040); G.manset(R(.60, .12, .14), 1.85, .040)

def set_kumo_kyodai(G):     # mor uzun kolsuz cübbe (dik yaka, krem astar), krem içlik, koyu pantolon, siyah kolluk
    o = G.o; M = R(.38, .20, .42); et = G.ay + .14 * o; G.alt(R(.86, .80, .66), R(.12, .12, .13), kol=1.20, pa=.40, bol=.010)
    G.ust("cubbe", M, R(.86, .78, .56), (G.kalca - et) / o, "dik", kol=0, gen=.070, dik=.090, ac=(.080, .100), eri=R(.86, .78, .56), eri_en=.012, bel=False, ucgen=7000); G.kolluk(R(.12, .12, .13), 1.30, 1.92, ()); G.sirt_pant_sil(et)

def set_kumo_uta(G):        # krem bol yırtık uzun üst, kalın beyaz rulo atkı, kızıl-beyaz burgu ip kuşak, lacivert çizgili pantolon
    o = G.o; Kr = R(.90, .86, .74); et = G.diz - .04 * o; G.alt(R(.14, .16, .28), R(.14, .16, .28), kol=0, pa=.40, bol=.010); G.ten_kol(0, 1.99)
    G.ust("palto", Kr, Kr * .8, (G.kalca - et) / o, "acik", kol=0, gen=.060, ac=(.020, .200), yirt=.25, bel=False, ucgen=6500); G.atki(R(.94, .93, .90), .030, ()); G.halat(R(.80, .12, .12), r=.014, kat=1)
    G.cizgile(("pant",), R(.86, .84, .80), n=16, oran=.08); G.sirt_pant_sil(et)

def set_kurama(G):          # krem bol kimono üst (yeşil ince kenar), gri geniş hakama, koyu kuşak
    o = G.o; Kr = R(.86, .85, .78); G.alt(Kr, R(.45, .47, .46), kol=0, hak=.040)
    G.ust("kimono", Kr, R(.30, .50, .30), .10, "capraz", kol=1.50, kol_gen=.060, gen=.040, eri=R(.30, .50, .30), eri_en=.006, bel=True); G.kusak(R(.20, .22, .24), aci=180, kat=2, uc=False)

def set_kuro_iryo(G):       # siyah uzun kimono-cübbe (krem kenar), dirsek kollar, lila kuşak, göğüs açık
    o = G.o; S = R(.12, .10, .10); et = G.ay + .06 * o; G.ten_gogus(G.belY + .10 * o); G.alt(R(.9, .7, .6), S, kol=0, pa=.40, bol=.010)
    G.ust("cubbe", S, R(.86, .76, .58), (G.kalca - et) / o, "capraz", kol=1.20, kol_gen=.060, gen=.060, vy=1.04, eri=R(.86, .76, .58), eri_en=.010, bel=True, ucgen=7000); G.kusak(R(.62, .54, .66), aci=180, kat=3); G.sirt_pant_sil(et)

def set_kurosuki(G):        # siyah kolsuz uzun yelek-tabard (turuncu kenar), yüksek siyah yaka, krem sargılı kollar, açık bej şort, baldır sargısı
    o = G.o; S = R(.10, .10, .11); G.alt(R(.86, .82, .70), R(.72, .70, .62), kol=1.70, pa=.55, bol=.016); G.kol_sargi(t0=1.0, tur=12)
    G.ust("palto", S, R(.88, .44, .12), (G.kalca - (G.diz - .04 * o)) / o, "dik", kol=0, gen=.040, dik=.090, ac=(.050, .080), eri=R(.88, .44, .12), eri_en=.008, yirt=.30, bel=False); G.manset(S, 1.86, .040)

def set_nekomata(G):        # zeytin kısa kollu takım, pembe göğüs önlüğü, kızıl enli kuşak, kol sargısı, uyluk kılıfı
    o = G.o; Z = R(.36, .40, .22); G.alt(Z, Z, kol=.55, pa=.40, bol=.006, kilif=True); G.ust("ust", Z, Z * .7, .06, "dik", kol=.55, gen=.010, dik=.030, bel=False)
    G.kaplama("onluk", lambda v: -np.max([np.abs(v[:, 0]) - .075 * o, v[:, 1] - (G.boyun - .05 * o), G.belY - v[:, 1], G.j["Neck"][2] - v[:, 2]], 0), R(.80, .60, .70))
    G.kusak(R(.62, .14, .16), aci=0, kat=3, uc=False); G.kol_sargi(t0=1.10, tur=7)


def set_nidaime_koromo(G):  # bej-gri çizgili uzun bol kimono (yüksek dik yaka), koyu gri obi, koyu yeşil içlik ve pantolon
    o = G.o; A = R(.70, .66, .60); et = G.ay + .10 * o; G.alt(R(.16, .26, .18), R(.20, .26, .18), kol=1.70, pa=.40, bol=.010)
    G.ust("cubbe", A, A * .7, (G.kalca - et) / o, "capraz", kol=1.75, kol_gen=.050, gen=.070, yirt=.12, bel=True, ucgen=7000); G.cizgile(("cubbe",), R(.30, .28, .26), n=34, oran=.12)
    G.kusak(R(.28, .27, .27), aci=180, kat=3, uc=False); G.yaka(A, A * .85, .12, .14, .40, flare=.04); G.sirt_pant_sil(et)

def set_oinin(G):           # zeytin kısa kollu dōgi (krem kenar), kahve halat kuşak, çizgili kahve hakama-etek, kollarda örgü kolluk, çıplak bacak
    o = G.o; Z = R(.36, .38, .26); G.ten_bacak(G.ay + .05, G.diz + .05 * o); G.alt(Z * .8, R(.46, .34, .20), kol=0, hak=.050, sargi=None)
    G.ust("dogi", Z, R(.86, .76, .52), .10, "capraz", kol=.55, kol_gen=.030, gen=.030, eri=R(.86, .76, .52), eri_en=.008, bel=True); G.halat(R(.42, .30, .18), r=.014, kat=1)
    G.kolluk(R(.46, .32, .18), .60, 1.60, ()); G.cizgile(("kolluk",), R(.30, .20, .12), kol_n=9)

def set_oto(G):             # turuncu-sarı kısa kollu bol üst (kızıl ip kuşak, göğüste kızıl yazı), gri benekli bol pantolon, gri atkı, siyah içlik kolu
    o = G.o; T = R(.90, .62, .30); G.alt(R(.10, .10, .11), R(.62, .58, .64), kol=1.70, pa=.62, bol=.030, sargi=R(.10, .10, .11))
    G.ust("ust", T, T * .7, .14, "capraz", kol=.55, kol_gen=.050, gen=.040, bel=False); G.ip(R(.62, .12, .10))
    for y_ in (G.boyun - .10 * o, G.boyun - .17 * o): G.kanji("音", on(G, -18, y_), .024, R(.60, .14, .10), pay=.007)
    for a in (-6, 8, 172, 186): G.cizgi(np.full(30, float(a)), np.linspace(G.boyun - .04 * o, G.belY - .04 * o, 30), R(.08, .08, .09), .007, .0026, "serit")
    G.atki(R(.62, .58, .64), .040, ())
    for a, y_ in ((-40, .30), (35, .55), (150, .45), (-140, .70), (80, .80), (-95, .40)): G.desen(on(G, a, G.ay + y_ * (G.kalca - G.ay)), .040, lambda u, w: np.abs(u) * .8 + np.abs(w) - .9, R(.36, .30, .42), ad="desen", yuzey=G.yuzey_ad("pant"))

def set_oto_jonin(G):       # pembe-gri kolsuz uzun yelek-tunik, siyah takım, kahve halat kuşak, kürk boyun atkısı
    o = G.o; P = R(.62, .52, .54); et = G.diz - .02 * o; G.alt(R(.12, .12, .13), R(.12, .12, .13), kol=1.70, pa=.40, bol=.006)
    G.ust("palto", P, P * .7, (G.kalca - et) / o, "dik", kol=0, gen=.040, dik=.020, yirt=.30, bel=False); G.halat(R(.42, .30, .18), r=.012, kat=2); G.atki(R(.56, .52, .48), .026, ()); G.sirt_pant_sil(et)

def set_oto_yonin(G):       # açık kum rengi kısa kollu uzun üst (yan yırtmaç, siyah V yaka), kalın mor ip kuşak (fiyonk), siyah şort, siyah kolluk
    o = G.o; Kr = R(.84, .72, .52); et = G.diz + .02 * o; G.alt(R(.10, .10, .11), R(.10, .10, .11), kol=0, pa=.70, bol=.006)
    G.ust("tunik", Kr, R(.10, .10, .11), (G.kalca - et) / o, "capraz", kol=.55, kol_gen=.030, gen=.040, yirt=.35, eri=R(.10, .10, .11), eri_en=.010, bel=True)
    G.halat(R(.42, .30, .58), r=.020, kat=1, fiyonk=True); G.kolluk(R(.10, .10, .11), 1.20, 1.92, ())

def set_rengo(G):           # Müttefik Ordu: gri-yeşil dolgulu yelek (sırtta 忍), lacivert takım, uyluk kılıfı, kese
    o = G.o; N_ = R(.13, .15, .26); H = R(.38, .40, .36); G.alt(N_, N_, kol=1.70, pa=.40, bol=.008, kilif=True)
    G.ust("yelek", H, H * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.050, bel=False); G.cep(22, G.belY + .07 * o, .055, .05, H * .9); G.cep(-22, G.belY + .07 * o, .055, .05, H * .9)
    G.kanji("忍", sirt(G, G.boyun - .16 * o), .055, R(.90, .88, .82), yuzey=G.kumas()); G.kese(R(.24, .22, .20), 160, 1.2)

def set_sansho(G):          # bej-gri dolgulu yelek (göğüste sarmallar), tek omuzda koyu pelerin, zeytin bol pantolon, kol sargısı
    o = G.o; B = R(.56, .52, .46); G.alt(R(.20, .20, .20), R(.40, .40, .28), kol=1.70, pa=.40, bol=.020)
    G.ust("yelek", B, B * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.050, bel=False); G.omuz_ortu(R(.18, .16, .14), .10, .30, .50, kenar=R(.12, .10, .10), rulo=False)
    for a in (-22, 22): G.desen(on(G, a, G.boyun - .13 * o), .030, sarmal_sdf, R(.20, .18, .16), ad="desen")
    G.kol_sargi(t0=1.10, tur=8); G.kemer(R(.22, .20, .18), .024)

def set_shakunetsu(G):      # siyah kolsuz üst, lila önü açık kolsuz uzun ceket, krem bel bandı, lila kol örtüsü, siyah çizme
    o = G.o; L_ = R(.56, .46, .52); et = G.diz + .02 * o; G.alt(R(.10, .10, .11), R(.10, .10, .11), kol=0, pa=.40, bol=.006)
    G.ust("palto", L_, L_ * .7, (G.kalca - et) / o, "acik", kol=0, gen=.040, ac=(.060, .200), bel=False); G.kemer(R(.86, .82, .70), .040); G.kolluk(L_, .50, 1.80, ()); G.sirt_pant_sil(et)

def set_shugonin(G):        # Shugonin Jūnishi: gri diz boyu kolsuz kimono (krem kenar), siyah içlik, krem bel bandı (火 arması), kol sargısı
    o = G.o; A = R(.46, .44, .42); Kr = R(.88, .82, .66); G.alt(R(.12, .12, .13), R(.12, .12, .13), kol=1.70, pa=.40, bol=.008)
    G.ust("kimono", A, Kr, (G.kalca - (G.diz + .04 * o)) / o, "capraz", kol=0, gen=.040, eri=Kr, eri_en=.010, yirt=.15, bel=True); G.kemer(Kr, .050)
    G.kanji("火", on(G, 0, G.belY), .018, R(.12, .12, .13)); G.kanji("火", sirt(G, G.belY), .018, R(.12, .12, .13)); G.kol_sargi(t0=1.0, tur=10)

def set_suna_rojo(G):       # koyu kahve uzun cübbe (açık mor astar), krem kalın omuz örtüsü-başlık
    o = G.o; D = R(.26, .20, .18); et = G.ay + .06 * o; G.alt(R(.20, .18, .18), R(.20, .18, .18), kol=1.70, pa=.40, bol=.010)
    G.ust("cubbe", D, R(.60, .52, .60), (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.030, gen=.080, dik=.020, ac=(.040, .120), bel=False, ucgen=7000)
    G.omuz_ortu(R(.88, .80, .64), .200, .250, .50, rulo=True); G.sirt_pant_sil(et)

def set_taka_kenshi(G):     # leylak kolsuz dik yakalı yelek, kahve kemer + bacak kayışı, krem bol pantolon (yanda bez), kahve baldırlık
    o = G.o; L_ = R(.62, .40, .58); G.alt(R(.12, .12, .13), R(.80, .74, .62), kol=0, pa=.40, bol=.022, sargi=R(.44, .30, .18)); G.ten_kol(0, 1.99)
    G.ust("yelek", L_, L_ * .7, .030, "dik", kol=0, gen=.010, dik=.050, bel=False); G.kemer(R(.40, .26, .16), .030); G.kemer(R(.40, .26, .16), .024, -.06)

def set_taka_kunoichi(G):   # leylak dik yakalı uzun kollu ceket (dirsekte yarık), yeşil bel bandı, siyah şort, kahve uyluk çorabı
    o = G.o; L_ = R(.68, .50, .62); G.alt(R(.12, .12, .13), R(.10, .10, .11), kol=0, pa=.85, bol=.006, sargi=None); G.ten_bacak(G.diz + .12 * o, G.kalca - .06 * o)
    G.ust("ceket", L_, L_ * .7, .12, "dik", kol=1.80, kol_gen=.015, gen=.020, dik=.050, bel=False); G.kemer(R(.62, .64, .42), .036)


def _anbu(G, alt_r, zirh_r, pant=None, pa=.32, sargi=R(.86, .84, .78), sarmal=True, kol_r=R(.12, .12, .13)):
    """ANBU temel: koyu içlik + gri-krem göğüs zırhı + omuzluk + kolluk, sol pazuda kızıl sarmal dövmesi"""
    o = G.o; G.alt(alt_r, pant if pant is not None else alt_r, kol=0, pa=pa, sargi=sargi, kilif=True); G.ten_kol(.06, 1.99); G.zirh(zirh_r, lam=0, alt=-.020)
    G.omuzluk(kol_r * 1.4, sekil="koseli", boy=.100, genis=.120, cik=.020); G.kolluk(kol_r, 1.10, 1.95, (.25, .60)); G.kolluk(zirh_r * .95, .55, .95, (), yanlar=("Left", "Right"))
    if sarmal:
        a, b = G.j["LeftUpperArm"], G.j["LeftLowerArm"]; G.desen(a * .55 + b * .45 + R(.06, 0, 0), .035, sarmal_sdf, R(.70, .14, .12), ad="desen", yuzey=(G.T.v, G.T.f))

def set_anbu(G):            # Konoha ANBU: siyah içlik, krem zırh, kolda sarmal, siyah pantolon, krem baldır sargısı
    _anbu(G, R(.10, .10, .11), R(.84, .82, .76))

def set_anbu_konoha(G):     # Konoha ANBU (eski): krem zırh, siyah takım, bacakta krem kayış
    _anbu(G, R(.10, .10, .11), R(.80, .78, .70)); G.uyluk_bant("Right", .35, .030, R(.86, .84, .78))

def set_anbu_kaptan(G):     # ANBU kaptanı: krem zırh üstüne kolsuz siyah kısa pelerin, kızıl kol bandı
    o = G.o; _anbu(G, R(.10, .10, .11), R(.82, .80, .74)); G.sirt_pelerin(R(.10, .10, .11), G.belY - .02 * o, kenar=R(.06, .06, .07)); G.kol_serit(("kolluk",), 1.35, R(.70, .12, .12), .025)

def set_anbu_kasumi(G):     # ANBU (sis birliği): krem-gri zırh, koyu mor takım, yeşil atkı + önde yeşil bel bezi
    o = G.o; Y_ = R(.22, .46, .40); _anbu(G, R(.18, .14, .18), R(.74, .72, .72)); G.atki(Y_, .030, ((1, .30, 10),)); G.onluk_r(G.diz + .05 * o, .060, Y_)

def set_anbu_wakate(G):     # genç ANBU: koyu mor kısa kollu dik yakalı üst, krem zırh, mor bol pantolon
    o = G.o; P = R(.24, .18, .28); G.alt(P, P, kol=.55, pa=.40, bol=.026, sargi=R(.86, .84, .78)); G.ten_kol(.50, 1.99); G.ust("ust", P, P * .7, .04, "dik", kol=.55, gen=.010, dik=.060, bel=False); G.zirh(R(.74, .72, .74), lam=0, alt=-.020)
    G.kolluk(R(.10, .10, .11), 1.10, 1.95, ())

def set_anbu_yami(G):       # karanlık ANBU: tümüyle siyah takım, gri-lila zırh, beyaz baldır bantları
    o = G.o; _anbu(G, R(.07, .07, .08), R(.72, .68, .72), pa=.40, sargi=R(.10, .10, .11)); G.uyluk_bant("Right", .82, .025, R(.90, .90, .88)); G.uyluk_bant("Left", .82, .025, R(.90, .90, .88))

def set_anbu_byakue(G):     # beyaz kapüşonlu uzun pelerin (dize), içte siyah ANBU takımı, koyu bacak sargısı
    o = G.o; _anbu(G, R(.10, .10, .11), R(.80, .78, .74), sargi=R(.16, .15, .16), sarmal=False); B = R(.90, .87, .80); et = G.diz - .06 * o
    G.ust("palto", B, B * .8, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.040, gen=.080, dik=.040, ac=(.010, .040), bel=False, ucgen=7000); G.baslik_inik(B * .97); G.sirt_pant_sil(et)

def set_ame(G):             # Ame: gri kapüşonlu uzun yağmurluk-panço (önü kapalı, cepler), gri takım
    o = G.o; A = R(.33, .345, .36); et = G.kalca - .24 * o; G.alt(A * .9, A, kol=1.70, pa=.40, bol=.010)
    G.ust("palto", A, A * .7, (G.kalca - et) / o, "dik", kol=1.70, kol_gen=.040, gen=.080, dik=.050, ac=(.004, .030), bel=False, ucgen=7000); G.baslik_inik(A * .95)
    G.cep(-24, G.belY + .04 * o, .05, .05, A * .85, dugme=R(.20, .20, .20)); G.cizgi(np.full(30, 0.0), np.linspace(G.boyun, et + .02 * o, 30), A * .6, .004, .0024, "fermuar"); G.sirt_pant_sil(et)

def set_genin(G):           # Konoha genin: turuncu dik yakalı fermuarlı ceket (omuzlar siyah, sırtta kızıl sarmal), lacivert pantolon, uyluk kılıfı
    o = G.o; T = R(.95, .48, .12); S = R(.10, .10, .12); G.alt(S, R(.15, .18, .30), kol=1.70, pa=.40, bol=.012, kilif=True)
    G.ust("ceket", T, S, .06, "dik", kol=1.80, kol_gen=.020, gen=.030, dik=.070, bel=False)
    G.renkle(("ceket",), lambda v: v[:, 1] - (G.boyun - .07 * o), S); G.cizgi(np.full(30, 0.0), np.linspace(G.boyun + .04 * o, G.kalca, 30), R(.88, .86, .82), .004, .0024, "fermuar")
    G.desen(sirt(G, G.boyun - .20 * o), .075, sarmal_sdf, R(.74, .14, .10), ad="desen")

def set_tetsu_sho(G):       # Tetsu samurayı: gri kimono üst + beyaz kuşak, yeşil lamlı omuzluk ve etek zırhı (kızıl kenar), gri hakama
    o = G.o; A = R(.52, .52, .48); Y_ = R(.20, .36, .24); K_ = R(.62, .12, .10); G.alt(A * .9, A, kol=1.70, hak=.040)
    G.ust("kimono", A, A * .7, .10, "capraz", kol=1.50, kol_gen=.030, gen=.030, bel=True); G.kusak(R(.90, .88, .84), aci=0, kat=2, uc=True)
    G.omuzluk(Y_, sekil="koseli", kat=4, boy=.14, genis=.13, kenar=K_); G.kalca_levha(Y_, (-60, -20, 20, 60, 120, 160, -160, -120), .20, .060, lam=4, kenar=K_)

def set_yogan(G):           # Yōgan: bordo uzun kollu takım, kahve deri göğüs-sırt önlüğü + uzun kahve bel levhaları, file göğüs, çizme
    o = G.o; B = R(.50, .20, .26); D = R(.42, .28, .16); G.alt(B, B, kol=1.70, pa=.40, bol=.012, sargi=R(.36, .30, .22))
    G.ust("dogi", B, B * .7, .10, "capraz", kol=1.70, gen=.020, bel=True); G.file_gogus(); G.zirh(D, lam=0, alt=-.010, kenar=D * .7); G.kalca_levha(D, (-40, 40, 180), .24, .08, lam=1, kenar=D * .7); G.kemer(D * .7, .030)


# açıkta kalan kol (oyun kıyafet altındaki teni gizler: görünen kol ten parçası olmalı)
TEN = dict(set_uchiha=(.50, 1.99), set_raikage=(.55, 1.99), set_iburi=(.50, 1.99), set_kumo_kunoichi=(.50, 1.99), set_kurama=(1.40, 1.99), set_kuro_iryo=(1.10, 1.99),
           set_nekomata=(.50, 1.99), set_nanao=(0, 1.99), set_kaguya=(1.38, 1.99), set_uzushio_hime=(1.38, 1.99), set_kiri_atki=(0, 1.99), set_kumo_kyodai=(1.10, 1.99),
           set_awa=(1.60, 1.99), set_oinin=(.50, 1.99), set_oto_yonin=(.50, 1.99), set_shakunetsu=(0, 1.99), set_shugonin=(0, 1.99), set_genso=(1.50, 1.99), set_sennin_shugyo=(1.62, 1.99), set_hokage=(1.72, 1.99), set_kazekage=(1.72, 1.99), set_mizukage=(1.72, 1.99), set_tsuchikage=(1.72, 1.99))

if __name__ == "__main__":
    ad, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn(ad, g); globals()[ad](G)
    if ad in TEN: G.ten_kol(*TEN[ad])
    G.yaz(ad, "ozgun"); print("BITTI", ad, g)
