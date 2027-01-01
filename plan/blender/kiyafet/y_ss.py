"""Dükkân setleri (ss_) SIFIRDAN Blender (2026-12-27 gece). Tasarım / renk oyundaki açıklamadan (striker_sets.gd desc) ve eski görünüşten
(eski_bak.py paftası). python y_ss.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from y_kanon2 import *
from y_kanon2 import _anbu

S_ = R(.10, .10, .11); B_ = R(.92, .90, .86); LC = R(.14, .16, .28)

def gunes_sdf(u, w):
    r = np.hypot(u, w); a = np.arctan2(w, u); return np.minimum(r - .45, np.maximum(r - (.62 + .30 * np.maximum(np.cos(a * 8), 0) ** 3), -1))

def magatama(G, y, renk, n=9, a0=-70, a1=70):
    for a in np.linspace(a0, a1, n): G.desen(on(G, a, y), .016, lambda u, w: np.minimum(np.hypot(u, w + .25) - .55, np.maximum(np.hypot(u - .3, w - .45) - .35, -u)), renk, ad="desen", bol=1)

def set_gunes(G, ic, pant, bez):
    o = G.o; T = R(.95, .55, .12); G.alt(ic, pant, kol=1.70, pa=.40, bol=.030, sargi=None)
    G.ust("kimono", T, R(.85, .30, .08), (G.kalca - (G.diz + .04 * o)) / o, "capraz", kol=.70, kol_gen=.040, gen=.050, eri=R(.85, .30, .08), eri_en=.008, bel=True, ucgen=6500)
    G.yaka(ic, ic * .85, .07, .14, .40, flare=.01); G.kemer(S_, .036); magatama(G, G.belY - .045 * o, R(.98, .86, .30)); G.desen(on(G, 28, G.boyun - .12 * o), .035, gunes_sdf, R(.98, .92, .60), ad="desen")
    G.onluk_r(G.diz + .02 * o, .045, bez)

def ss_gunesi(G): set_gunes(G, R(.95, .55, .12), R(.95, .55, .12), R(.62, .14, .10))
def ss_yirminci(G): set_gunes(G, S_, LC, B_)

def hemsire(G, gom, onl, biye, kemer, arka):
    o = G.o; G.alt(gom, B_, kol=.45, pa=.85, bol=.0, sargi=None); G.ten_bacak(G.diz + .10 * o, G.kalca - .10 * o); G.ten_kol(.40, 1.99)
    G.ust("ust", gom, gom * .8, .02, "dik", kol=.45, kol_gen=.040, gen=.010, dik=.020, bel=False)
    G.ust("onluk", onl, biye, (G.kalca - (G.diz + .14 * o)) / o, "dik", kol=0, gen=.050, dik=.020, eri=biye, eri_en=.008, bel=False)
    for y_ in np.linspace(G.boyun - .08 * o, G.belY + .02 * o, 4):
        for a in (-12, 12): G.dugme(a, y_, .007, biye)
    G.kemer(kemer, .030); arka(G)

def ss_iryo_hemsire(G): hemsire(G, R(.92, .66, .72), B_, R(.75, .12, .14), R(.75, .12, .14), lambda G: G.kanji("医", sirt(G, G.boyun - .16 * G.o), .040, R(.75, .12, .14)))
def ss_iryo_hemsire_bahar(G): hemsire(G, B_, R(.30, .70, .58), R(.95, .82, .30), R(.95, .90, .70), lambda G: G.desen(sirt(G, G.boyun - .16 * G.o), .040, birlesim(daire(0, -.2, .55), daire(-.25, .55, .18), daire(.25, .55, .18), kutu(-.25, .75, .12, .3), kutu(.25, .75, .12, .3)), B_, ad="desen"))

def ss_genis_yaka(G):       # bol geniş yakalı siyah gömlek (altın zincir), krem bol pantolon
    o = G.o; G.ten_gogus(G.belY + .10 * o); G.alt(R(.9, .7, .6), R(.88, .82, .68), kol=0, pa=.40, bol=.040, sargi=None); G.ten_kol(.65, 1.99)
    G.ust("gomlek", S_, S_ * .8, .12, "acik", kol=.70, kol_gen=.050, gen=.050, ac=(.110, .030), bel=False); G.yaka(S_, S_ * .9, .08, .55, .90, flare=.06)
    G.tel(np.array([[np.sin(t) * .07, G.boyun - .03 * o - np.cos(t) * .05, G.j["Neck"][2] + .085] for t in np.linspace(-1.2, 1.2, 20)]), .0025, R(.90, .72, .25))

def ss_tehlike_ceket(G):    # file tulum, siyah kemer, dize inen açık kahve trençkot (torba cep, geniş manşet), koyu kahve mini etek, kaval
    o = G.o; K_ = R(.82, .70, .52); et = G.diz - .02 * o; G.ic(S_, kol=0); G.pantolon(R(.30, .20, .14), G.kalca - .12 * o, .010); G.file_bacak(S_, .05, .95); G.ten_bacak(G.ay + .05, G.kalca); G.file_kol(S_, .05, 1.9)
    G.kemer(S_, .022)
    G.ust("palto", K_, K_ * .75, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.025, gen=.070, dik=.050, ac=(.080, .120), bel=False, ucgen=7000); G.manset(K_ * .9, 1.78, .045)
    G.cep(50, G.belY - .06 * o, .06, .07, K_ * .9); G.cep(-50, G.belY - .06 * o, .06, .07, K_ * .9); G.kaval(R(.82, .70, .52)); G.sirt_pant_sil(et)

def ss_sigara_jonin(G):     # lacivert tulum, koyu yeşil taktik yelek (omuzda girdap), üst kolda beyaz sargı, belde 火 açık mavi örtü
    o = G.o; G.alt(LC, LC, kol=1.70, pa=.40, bol=.010); G.ust("yelek", R(.28, .32, .22), R(.18, .21, .14), .040, "dik", kol=0, gen=.012, kat=.010, dik=.055, bel=False)
    G.desen(sirt(G, G.boyun - .18 * o), .070, sarmal_sdf, R(.70, .16, .12), yuzey=G.kumas()); G.pazu_sargi(); G.onluk_r(G.kalca - .10 * o, .07, R(.62, .78, .90))
    G.kanji("火", on(G, 0, G.kalca - .02 * o), .020, R(.70, .16, .12)); G.manset(R(.30, .45, .70), 1.88, .025)

def ss_alti_yol(G):         # yüksek yakalı bileğe inen beyaz cübbe, göğüste 6 sırtta 9 tomoe, geniş lacivert obi, çok geniş kollar
    o = G.o; et = G.ay + .06 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010); G.ust("cubbe", B_, B_ * .85, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.070, gen=.080, dik=.020, bel=True, ucgen=7000)
    G.yaka(B_, B_ * .9, .12, .10, .35, flare=.03); G.kusak(LC, aci=180, kat=4, uc=False); G.sirt_pant_sil(et)
    to = lambda u, w: np.minimum(np.hypot(u, w) - .6, np.maximum(np.hypot(u - .4, w + .7) - .55, -w))
    for k in range(9): G.desen(sirt(G, G.belY + .05 * o) + R((k - 4) * .022, 0, 0), .010, to, S_, ad="desen", bol=1)
    for k in range(6): G.desen(on(G, 10, G.boyun - (.05 + k * .03) * o), .010, to, S_, ad="desen", bol=1)
    G.desen(sirt(G, G.boyun - .14 * o), .060, lambda u, w: np.min([np.abs(np.hypot(u, w) - r) - .035 for r in (.25, .5, .75, 1.0)], 0), S_, ad="desen")

def esofman(G, ic, alt_, ser, yirtik=False):
    o = G.o; G.alt(ic, S_, kol=1.70, pa=.40 if not yirtik else .40, bol=.016, sargi=None, kilif=not yirtik)
    G.ust("ceket", S_, ser, .08, "dik", kol=1.82, kol_gen=.020, gen=.030, dik=.050, ac=(.050, .060), eri=ser, eri_en=.005, yirt=.3 if yirtik else 0, bel=False)
    G.cizgi(np.full(30, 75.0), np.linspace(G.boyun, G.belY, 30), ser, .006, .0024, "serit"); G.cizgi(np.full(30, -75.0), np.linspace(G.boyun, G.belY, 30), ser, .006, .0024, "serit")
    G.kol_serit(("ceket",), .45, ser, .03)

def ss_esofman(G): esofman(G, B_, S_, R(.92, .36, .58)); G.desen(sirt(G, G.boyun - .18 * G.o), .065, sarmal_sdf, R(.92, .36, .58), ad="desen")
def ss_esofman2(G): o = G.o; esofman(G, B_, S_, R(.92, .36, .58)); G.ust("tunik", B_, B_ * .85, (G.kalca - (G.diz + .10 * o)) / o, "dik", kol=0, gen=.040, dik=.010, bel=False)
def ss_esofman_yirtik(G): esofman(G, B_, S_, R(.75, .12, .12), True); G.kemer(R(.42, .28, .16), .026)

def ss_kutlama(G):          # kırmızı kutlama kimonosu (mavi kenar, alev deseni), kürk atkı, sol omuzluk, ip kuşak, lacivert hakama
    o = G.o; K_ = R(.82, .14, .12); M = R(.20, .32, .70); et = G.diz - .10 * o; G.alt(S_, LC, kol=1.70, hak=.040)
    G.ust("kimono", K_, M, (G.kalca - et) / o, "capraz", kol=1.50, kol_gen=.050, gen=.060, eri=M, eri_en=.020, bel=True, ucgen=7000); G.kusak(S_, aci=0, kat=2, uc=False)
    G.atki(R(.90, .88, .84), .028, ()); G.omuzluk(R(.88, .86, .82), yan=("Left",), kat=2); G.halat(R(.90, .80, .40), r=.008, y=G.belY - .05 * o); G.sirt_pant_sil(et)
    for a in (-120, 150, 30): G.desen(on(G, a, et + .09 * o), .055, alev_sdf, R(.98, .80, .24), ad="desen")


def yildiz_sdf(u, w, n=5, r0=.42):
    a = np.arctan2(w, u) - np.pi / 2; r = np.hypot(u, w); k = np.mod(a, 2 * np.pi / n) - np.pi / n; return r - (r0 + (1 - r0) * (1 - np.abs(k) / (np.pi / n)) ** 2)

def ss_kimono_etek(G):      # file iç, kolsuz beyaz kimono üst, turuncu obi + fiyonk, kahve kemer, beyaz mini etek, siyah kolluk, diz üstü siyah çorap
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.file_gogus(); G.file_kol(S_, .05, .60); G.ten_kol(0, 1.99)
    G.ust("kimono", B_, B_ * .85, .16, "capraz", kol=0, gen=.040, bel=True); G.kusak(R(.95, .55, .15), aci=-20, kat=3); G.kemer(R(.42, .28, .16), .016, -.035); G.kese(R(.90, .76, .30), 180, 1.1); G.kolluk(S_, .70, 1.92, ())

def ss_yemek(G):            # 食 amblemli kırık beyaz tişört, geniş kollu kısa yeşil ceket, gümüş plakalı kırmızı kemer, koyu kırmızı kapri
    o = G.o; G.alt(R(.90, .88, .82), R(.36, .12, .10), kol=.40, pa=.60, bol=.020, sargi=None); G.ten_kol(.65, 1.99); G.ten_bacak(G.ay + .05, G.ay + .60 * (G.diz - G.ay))
    G.ust("ceket", R(.20, .50, .20), R(.14, .36, .14), .06, "acik", kol=.70, kol_gen=.060, gen=.050, ac=(.080, .090), bel=False); G.kemer(R(.70, .12, .12), .030)
    G.desen(on(G, 0, G.boyun - .17 * o), .028, daire_sdf, R(.62, .14, .12), ad="desen", yuzey=G.yuzey_ad("ic")); G.kanji("食", on(G, 0, G.boyun - .17 * o), .017, R(.62, .14, .12), yuzey=G.yuzey_ad("ic"))

def bulut_st(G, ust, etek, kusak, atki, sargi, pant, desen=None):
    o = G.o; G.alt(ust, pant, kol=.50, pa=.40, bol=.020, sargi=sargi); G.ten_kol(.45, 1.99); G.kol_sargi(sargi, t0=1.20, tur=7)
    G.ust("ust", ust, ust * .8, .02, "dik", kol=.50, gen=.010, dik=.010, bel=False)
    G.ust("etek", etek, B_, (G.kalca - (G.diz + .04 * o)) / o, "capraz", kol=0, gen=.050, eri=B_, eri_en=.008, bel=False); G.kusak(kusak, aci=0, kat=2, uc=False); G.atki(atki, .026, ())
    if desen: desen(G)

def ss_bulut_striker(G): bulut_st(G, R(.60, .60, .60), R(.72, .12, .12), R(.80, .80, .80), B_, B_, R(.20, .28, .55))
def ss_bulut_striker_toprak(G): bulut_st(G, R(.16, .56, .38), S_, R(.16, .50, .34), B_, R(.42, .30, .18), R(.30, .22, .14), lambda G: G.serit_y(G.diz + .08 * G.o, R(.16, .56, .38), .020, ad="serit"))
def ss_bulut_striker_yildiz(G):
    bulut_st(G, R(.66, .86, .90), R(.14, .20, .55), R(.30, .40, .70), R(.40, .70, .80), R(.14, .20, .55), R(.66, .86, .90))
    for a in (-140, -60, 20, 100, 170): G.desen(on(G, a, G.diz + .12 * G.o), .012, yildiz_sdf, B_, ad="desen", bol=1)

def ss_kod(G):              # lila çan manşetli koyu gömlek, lila şeritli siyah yelek, beyaz kravat, lila çan paçalı siyah pantolon
    o = G.o; L_ = R(.70, .56, .76); G.alt(R(.16, .14, .16), S_, kol=1.70, pa=.40, bol=.012, sargi=None)
    G.ust("yelek", S_, L_, .06, "dik", kol=0, gen=.010, dik=.030, eri=L_, eri_en=.004, bel=False); G.manset(L_, 1.75, .070, tuy=.02); G.cizgi(np.full(20, 0.0), np.linspace(G.boyun, G.belY + .06 * o, 20), B_, .014, .003, "kravat")
    G.kolluk(L_, 1.75, 1.95, ())

def ss_samuray_kuro(G):     # siyah samuray zırhı (kırmızı kenar), önde kalın beyaz shimenawa fiyonku, lacivert hakama
    o = G.o; K_ = R(.62, .12, .10); G.alt(LC, LC, kol=1.70, hak=.045, sargi=K_); G.ust("kimono", LC, LC * .7, .08, "capraz", kol=1.60, gen=.020, bel=True)
    G.zirh(S_ * 1.3, lam=4, kenar=K_); G.omuzluk(S_ * 1.3, sekil="koseli", kat=4, boy=.14, genis=.13, kenar=K_); G.kalca_levha(S_ * 1.3, (-60, -20, 20, 60, 120, 160, -160, -120), .20, .060, lam=4, kenar=K_)
    G.halat(B_, r=.016, kat=1, fiyonk=True)

def ss_siyah_tulum(G):      # beyaz-pembe hatlı simsiyah tulum, göğüste kayışlar, kaval koruyucu
    o = G.o; G.alt(S_, S_, kol=1.82, pa=.40, bol=.0, sargi=None); G.capraz_bant(S_ * 1.5, .016); G.kaval(S_ * 1.4)
    for a in (-35, 35): G.cizgi(np.full(30, a), np.linspace(G.boyun, G.kalca, 30), R(.95, .80, .90), .003, .0022, "hat")

def ss_seytan(G):           # yeşil tişört, çivili kısa kırmızı kapüşonlu (yıldız uçlu fermuar), gri kemer + zincir, çivili kırmızı diz şortu
    o = G.o; K_ = R(.80, .12, .12); G.alt(R(.20, .55, .25), K_, kol=0, pa=.60, bol=.020, sargi=None); G.ten_bacak(G.ay + .05, G.ay + .60 * (G.diz - G.ay))
    G.ust("ceket", K_, K_ * .75, .05, "dik", kol=1.80, kol_gen=.020, gen=.030, dik=.030, bel=False); G.baslik_inik(K_ * .95); G.kemer(R(.50, .50, .52), .026)
    G.desen(sirt(G, G.belY + .02 * o), .040, yildiz_sdf, B_, ad="desen")
    for a in np.linspace(-150, 150, 14): G.dugme(a, G.kalca - .02 * o, .004, R(.80, .80, .82))

def ss_kok_reisi(G):        # beyaz kimono üst (soluk mor kuşak), siyah uzun hakama, belin önünde bej örtü, sağ kol baştan sona sargı
    o = G.o; G.alt(B_, S_, kol=0, hak=.050); G.ten_kol(.90, 1.99); G.kol_sargi(t0=.95, tur=12)
    G.ust("kimono", B_, B_ * .85, .12, "capraz", kol=.95, kol_gen=.050, gen=.040, bel=True); G.kusak(R(.66, .56, .72), aci=0, kat=2, uc=True); G.onluk_r(G.kalca - .12 * o, .10, R(.86, .78, .60))

def ss_delta(G):            # omzu açık balon kollu soluk mavi mini elbise (sırtta pembe üçgen), siyah-pembe çizgili tayt, uyluk boyu beyaz çizme
    o = G.o; M = R(.56, .68, .60); G.alt(S_, S_, kol=0, pa=.90, bol=.0, sargi=None); G.kol_bandi(("pant",), .5, R(.90, .50, .62))
    G.ust("elbise", M, B_, (G.kalca - (G.kalca - .10 * o)) / o + .10, "dik", kol=1.70, kol_gen=.060, gen=.040, dik=.040, bel=False); G.manset(B_, 1.80, .030)
    G.desen(sirt(G, G.boyun - .12 * o), .030, lambda u, w: np.maximum(np.abs(u) * 1.7 + w - .9, -w - .7), R(.92, .50, .62), ad="desen")

def ss_denki(G):            # kapaklı göğüs cepli kısa kollu mavi gömlek, açık mavi fular, siyah kemer, kıvrık paçalı mavi diz şortu, uzun lacivert çorap
    o = G.o; M = R(.20, .42, .78); G.alt(M, M, kol=.45, pa=.62, bol=.020, sargi=None); G.ten_kol(.40, 1.99)
    G.ust("gomlek", M, M * .8, .04, "dik", kol=.45, kol_gen=.020, gen=.020, dik=.020, bel=False); G.cep(25, G.boyun - .12 * o, .045, .050, M * .9); G.cep(-25, G.boyun - .12 * o, .045, .050, M * .9)
    G.atki(R(.60, .82, .92), .016, ((1, .10, 0),)); G.kemer(S_, .022)


def ss_gezegen(G):          # dik boğazlı kabarık beyaz bluz (balon kol, mavi bilezik), gezegen-yıldız baskılı siyah yüksek bel şort
    o = G.o; G.alt(B_, S_, kol=0, pa=.92, bol=.010, sargi=None); G.ten_bacak(G.ay + .05, G.kalca - .06 * o)
    G.ust("bluz", B_, B_ * .85, .02, "dik", kol=1.70, kol_gen=.070, gen=.040, dik=.050, bel=False); G.manset(R(.30, .62, .70), 1.82, .022)
    for a in (-150, -90, -30, 30, 90, 150): G.desen(on(G, a, G.kalca - .05 * o), .010, yildiz_sdf if a % 60 else daire(0, 0, 1.0), R(.40, .80, .50), ad="desen", bol=1, yuzey=(G.pant[0], G.pant[3].f))

def ss_kurbaga(G):          # boğazdan bileğe kabarık yeşil kurbağa tulumu, açık sarı karın
    o = G.o; Y_ = R(.40, .76, .22); G.alt(Y_, Y_, kol=1.90, pa=.30, bol=.030, sargi=None); G.ust("tulum", Y_, Y_ * .8, .10, "dik", kol=1.90, kol_gen=.030, gen=.040, dik=.050, bel=False)
    G.desen(on(G, 0, G.belY), .085, daire(0, 0, 1.0), R(.92, .90, .52), ad="desen")

def kizil_palto(G, zirh=False):
    o = G.o; K_ = R(.58, .10, .10); et = G.ay + .14 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=None)
    G.ust("palto", K_, K_ * .7, (G.kalca - et) / o, "dik", kol=1.82, kol_gen=.020, gen=.070, dik=.070, ac=(.004, .030), yirt=.40, bel=False, ucgen=7000); G.manset(S_, 1.80, .020); G.sirt_pant_sil(et)
    for y_ in np.linspace(G.boyun - .06 * o, G.belY + .02 * o, 5):
        for a in (-14, 14): G.dugme(a, y_, .007, S_)
    if zirh: G.zirh(R(.56, .56, .56), lam=2, kenar=R(.40, .40, .40))
    else:
        for dy in (0, -.06): G.kemer(R(.48, .30, .16), .024, dy)

def ss_kizil_palto(G): kizil_palto(G)
def ss_kizil_palto2(G): kizil_palto(G, True)

def ss_kum_cocuk(G):        # kısa kollu siyah tulum (file kol ağzı), sağ omuzdan dize sarkan beyaz şal, çapraz kahve kayış, bol siyah pantolon, bilek sargısı
    o = G.o; G.alt(S_, S_, kol=.50, pa=.40, bol=.030); G.ten_kol(.45, 1.99); G.file_kol(S_, .45, .62); G.ust("ust", S_, S_ * .8, .04, "dik", kol=.50, gen=.010, dik=.020, bel=False)
    G.sirt_pelerin(R(.90, .88, .80), G.diz + .05 * o, aci=.60, ac=.10); G.capraz_bant(R(.42, .28, .16), .020); G.kol_sargi(t0=1.70, tur=4)

def yesil_c(G, yelek, kemer, girdap=True):
    o = G.o; Y_ = R(.16, .34, .16); G.alt(Y_, Y_, kol=1.70, pa=.75, bol=.006, sargi=R(.95, .55, .15), kilif=True)
    G.ust("yelek", yelek, yelek * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.060, bel=False); G.kemer(kemer, .030)
    if girdap: G.desen(sirt(G, G.boyun - .18 * o), .065, sarmal_sdf, R(.70, .16, .12), yuzey=G.kumas())

def ss_yesil_canavar(G): yesil_c(G, R(.46, .62, .36), R(.70, .14, .12))
def ss_yesil_canavar2(G): yesil_c(G, R(.22, .50, .26), R(.70, .14, .12), False)

def ss_buz_kimono(G):       # çizgili koyu dik yakalı tulum, beyaz yaka bandı + kol ağzı olan mavi kısa kimono, kahve obi, çizgili koyu hakama
    o = G.o; M = R(.16, .26, .58); G.alt(R(.20, .18, .16), R(.26, .22, .18), kol=1.70, hak=.030); G.cizgile(("ic", "hakama"), R(.40, .36, .30), n=30, oran=.15)
    G.ust("kimono", M, B_, (G.kalca - (G.diz + .10 * o)) / o, "capraz", kol=.70, kol_gen=.030, gen=.040, eri=B_, eri_en=.014, biye_en=.014, bel=True); G.kusak(R(.50, .32, .16), aci=0, kat=3, uc=False)

def ss_buz_kimono2(G):      # girdap desenli soluk pembe diz boyu kimono, önde kırmızı şerit, beyaz obi
    o = G.o; P = R(.94, .84, .82); et = G.diz - .06 * o; G.alt(P, P, kol=0, pa=.40, bol=.0, sargi=None); G.ten_bacak(G.ay + .05, G.diz)
    G.ust("kimono", P, R(.75, .14, .14), (G.kalca - et) / o, "capraz", kol=1.45, kol_gen=.040, gen=.050, eri=R(.75, .14, .14), eri_en=.008, bel=True); G.kusak(B_, aci=180, kat=3)
    for a in range(-160, 180, 40):
        for y_ in (G.diz + .05 * o, G.kalca - .05 * o, G.boyun - .15 * o): G.desen(on(G, a + (20 if y_ == G.kalca - .05 * o else 0), y_), .014, sarmal_sdf, R(.60, .30, .50), ad="desen", bol=1)

def ss_hime_hakama(G):      # çok geniş kollu iki tonlu turuncu kimono, soluk sarı kuşak + fiyonk, kırmızı hakama
    o = G.o; T = R(.98, .62, .16); G.alt(T, R(.84, .14, .12), kol=0, hak=.060, pa=.05)
    G.ust("kimono", T, R(.95, .80, .30), .10, "capraz", kol=1.50, kol_gen=.080, gen=.040, eri=R(.98, .90, .50), eri_en=.010, bel=True); G.halat(R(.98, .92, .60), r=.008, fiyonk=True)

def ss_orman_zirh(G):       # kısa kesim lacivert tulum, kızıl zırh + kolluklar, beyaz bacak sargısı
    o = G.o; K_ = R(.62, .12, .12); G.alt(LC, LC, kol=1.70, pa=.40, bol=.012); G.zirh(K_, lam=3, kenar=K_ * .6); G.omuzluk(K_, sekil="koseli", kat=2, boy=.11, genis=.11)
    G.kolluk(K_, 1.20, 1.92, ()); G.capraz_bant(R(.42, .30, .18), .020)

def ss_orman_zirh_genc(G):  # lacivert kimono üstüne zeytin zırh + omuzluk, belden dize zırh önlüğü, bej ip kuşak, file çoraplı lacivert pantolon
    o = G.o; Z = R(.42, .44, .30); G.alt(LC, LC, kol=1.70, pa=.62, bol=.010, sargi=None); G.file_bacak(S_, .05, .40)
    G.ust("kimono", LC, LC * .7, .06, "capraz", kol=1.70, gen=.020, bel=True); G.zirh(Z, lam=0, kenar=Z * .7); G.omuzluk(Z, kat=2); G.kalca_levha(Z, (-25, 25), .26, .08, lam=3, kenar=Z * .7)
    G.halat(R(.86, .78, .58), r=.010)


def flak(G, renk, girdap=False, cep=True):
    """taktik yelek: dik yaka, önde fermuar, cepler"""
    o = G.o; renk = np.asarray(renk, float); G.ust("yelek", renk, renk * .7, .040, "dik", kol=0, gen=.012, kat=.010, dik=.055, bel=False)
    G.cizgi(np.full(30, 3.0), np.linspace(G.boyun + .03 * o, G.belY - .02 * o, 30), renk * .6, .004, .0024, "fermuar")
    if cep:
        for a in (-24, 24):
            for y_ in (G.belY + .03 * o, G.belY + .10 * o): G.cep(a, y_, .045, .040, renk * .9)
    if girdap: G.desen(sirt(G, G.boyun - .18 * o), .065, sarmal_sdf, R(.70, .16, .12), yuzey=G.kumas())

def ss_soylu_pelerin(G):    # bileğe inen beyaz kimono + lacivert obi, önü açık koyu yeşil uzun cübbe (geniş kol)
    o = G.o; et = G.ay + .04 * o; G.alt(B_, B_, kol=1.70, pa=.40, bol=.0, sargi=None); G.ust("kimono", B_, B_ * .85, (G.kalca - et) / o, "capraz", kol=1.60, gen=.040, bel=True); G.kusak(LC, aci=180, kat=3, uc=False)
    D = R(.12, .22, .14); G.ust("cubbe", D, D * .7, (G.kalca - et) / o, "acik", kol=1.80, kol_gen=.060, gen=.090, ac=(.080, .140), bel=False, ucgen=7000); G.sirt_pant_sil(et)

def ss_kumo_genin(G):       # kısa kollu lacivert tulum, tek omzu askılı beyaz-gri ceket, uyluk bantları
    o = G.o; G.alt(LC, LC, kol=1.70, pa=.40, bol=.010, kilif=True); G.ust("ceket", R(.86, .84, .78), R(.55, .55, .56), .04, "capraz", kol=0, gen=.010, eri=R(.55, .55, .56), eri_en=.010, bel=False)
    G.uyluk_bant("Left", .55, .016, B_); G.uyluk_bant("Right", .55, .016, B_)

def ss_konoha_genin(G): G.alt(LC, LC, kol=1.50, pa=.50, bol=.010, kilif=True); flak(G, R(.40, .55, .36), True)
def ss_suna_genin(G): o = G.o; G.alt(R(.20, .14, .10), R(.20, .14, .10), kol=1.70, pa=.50, bol=.010, kilif=True); flak(G, R(.42, .32, .22)); G.omuzluk(R(.42, .32, .22), kat=3, boy=.11, genis=.11)
def ss_kiri_genin(G):
    o = G.o; G.alt(R(.20, .16, .14), R(.22, .17, .14), kol=1.70, pa=.40, bol=.010, sargi=None); G.zirh(R(.56, .54, .58), lam=2, kenar=R(.40, .40, .42)); G.omuzluk(R(.56, .54, .58), kat=2)
    G.kolluk(R(.40, .48, .58), 1.05, 1.92, ()); G.cizgile(("kolluk",), R(.25, .30, .40), kol_n=10); G.kaval(R(.40, .48, .58))
def ss_iwa_genin(G):
    o = G.o; K_ = R(.72, .14, .12); G.alt(K_, K_, kol=1.70, pa=.62, bol=.020, sargi=None); G.file_bacak(S_, .05, .35); D = R(.42, .28, .18)
    G.ust("ceket", D, D * .7, .04, "dik", kol=0, gen=.012, kat=.008, dik=.040, bel=False); G.kese(S_, 180, 1.4); G.capraz_bant(K_, .024)

def kapusonlu(G, renk, kol_renk=None, boy=.10, ac=None, kapusonlu=True):
    o = G.o; G.ust("ceket", renk, renk * .8, boy, "dik" if ac is None else "acik", kol=1.80, kol_gen=.050, gen=.050, dik=.020, ac=ac or (.030, .062), bel=False)
    if kol_renk is not None: G.kol_renk("ceket", renk, kol_renk)
    if kapusonlu: G.baslik_inik(renk * .95)

def ss_gunebakan(G):        # uyluğa inen bol sarı kapüşonlu (kanguru cebi), mavi + pembe fırfırlı katlı etek, diz üstü siyah çorap
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.ten_bacak(G.diz + .12 * o, G.kalca)
    G.ust("etek", R(.95, .66, .74), R(.60, .86, .84), (G.kalca - (G.kalca - .16 * o)) / o, "dik", kol=0, gen=.080, dik=.0, bel=False)
    kapusonlu(G, R(.98, .86, .40), boy=.20); G.cep(0, G.kalca + .02 * o, .09, .05, R(.95, .82, .36), kapak=False)

def ss_lavanta_ceket(G): o = G.o; G.alt(S_, LC, kol=0, pa=.40, bol=.030, sargi=None, kilif=True); G.file_gogus(); kapusonlu(G, R(.72, .64, .86), B_, .12)
def ss_pembe_ceket(G):
    o = G.o; G.alt(B_, R(.76, .66, .42), kol=1.80, pa=.88, bol=.030, sargi=R(.46, .26, .46)); G.ten_bacak(G.diz + .04 * o, G.kalca - .12 * o)
    kapusonlu(G, R(.94, .70, .78), boy=-.02); G.kemer(R(.56, .44, .70), .020)
def ss_acik_ceket(G):
    o = G.o; G.alt(S_, R(.28, .44, .66), kol=0, pa=.95, bol=.010, sargi=LC); G.file_gogus(); G.ten_bacak(G.diz + .02 * o, G.kalca - .04 * o); G.kemer(LC, .018)
    kapusonlu(G, R(.74, .66, .86), B_, .10, ac=(.080, .120))
def ss_mor_kemer(G):
    o = G.o; L_ = R(.74, .64, .80); G.alt(R(.20, .18, .22), R(.34, .22, .40), kol=0, pa=.95, bol=.006, sargi=S_); G.ten_kol(0, 1.99)
    G.ust("ust", L_, L_ * .8, .04, "dik", kol=0, gen=.010, dik=.050, bel=False); G.cizgile(("ust",), L_ * .82, n=36, oran=.2); G.kusak(R(.34, .22, .40), aci=180, kat=4, uc=False)
def ss_pembe_kazak(G):
    o = G.o; P = R(.94, .70, .74); G.alt(R(.50, .50, .52), R(.36, .36, .38), kol=1.80, pa=.55, bol=.010, sargi=None)
    G.ust("kazak", P, B_, .04, "dik", kol=.55, gen=.020, dik=.020, eri=B_, eri_en=.006, bel=False); G.ust("etek", R(.90, .86, .80), P, (G.kalca - (G.ay + .12 * o)) / o, "dik", kol=0, gen=.080, dik=0, bel=False)
    for dy in (.06, .10): G.serit_y(G.ay + (.12 + dy) * o, P, .006, ad="serit")

def ss_gelinlik(G):         # boyundan bağlı kolsuz, belde fırfırlı, yere inen iki tonlu siyah gelinlik, uzun siyah eldiven
    o = G.o; S2 = R(.20, .16, .20); et = G.ay - .02 * o; G.alt(S_, S_, kol=0, pa=.40, bol=.0, sargi=None); G.ten_kol(0, 1.0)
    G.ust("elbise", S2, S_, (G.kalca - et) / o, "dik", kol=0, gen=.090, dik=.040, bel=False, ucgen=7000); G.kolluk(S_, .80, 1.96, ()); G.serit_y(G.belY - .02 * o, S_, .040, ad="serit"); G.sirt_pant_sil(et)

def ss_ates_pelerin(G):     # file kollu siyah gi + tulum, gri omuzluk, sağ kolda zırhlı kolluk, file incik
    o = G.o; G.alt(S_, S_, kol=.50, pa=.40, bol=.026, sargi=None); G.file_kol(S_, .45, 1.6); G.file_bacak(S_, .05, .30); G.ust("gi", S_, S_ * .8, .10, "capraz", kol=.50, gen=.020, bel=True)
    G.kusak(LC, aci=0, kat=1, uc=False); G.omuzluk(R(.50, .50, .52), kat=1); G.kolluk(R(.40, .40, .42), 1.20, 1.90, (.5,), yanlar=("Right",))

def mor_ust(G, etek_y, yirt=.0):
    o = G.o; M = R(.52, .22, .58); G.ten_kol(0, 1.99); G.ten_bacak(G.ay + .05, G.kalca)
    G.ust("ust", M, M * .8, -.12, "dik", kol=0, gen=.010, dik=.040, bel=False); G.ust("etek", M, M * .7, (G.kalca - etek_y) / o, "capraz", kol=0, gen=.060, yirt=yirt, bel=False)

def ss_mor_etek(G): o = G.o; G.alt(S_, R(.50, .50, .52), kol=0, pa=.92, sargi=None); mor_ust(G, G.kalca - .15 * o, .2); G.file_kol(S_, .85, 1.15); G.file_bacak(S_, .40, .62)
def ss_mor_genc(G):
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, sargi=None); mor_ust(G, G.kalca - .16 * o); G.kolluk(B_, .50, 1.85, ()); G.kemer(R(.30, .40, .70), .020); G.kusak(B_, aci=0, kat=2, uc=False)
def ss_mor_uzun(G): o = G.o; G.alt(S_, S_, kol=0, pa=.95, sargi=None); mor_ust(G, G.ay + .25 * o)

def ss_murekkep(G):         # file kollu gri gövdeli iç, kırmızı kayışlı kısa kollu siyah kısa ceket, siyah pantolon, kılıf
    o = G.o; G.alt(R(.45, .45, .46), S_, kol=0, pa=.40, bol=.010, kilif=True); G.file_kol(S_, .40, 1.85); G.ten_kol(.40, 1.99)
    G.ust("ceket", S_, S_ * .8, -.08, "dik", kol=.50, gen=.010, dik=.050, bel=False)
    for a in (-20, 20): G.cizgi(np.full(30, a), np.linspace(G.boyun - .02 * o, G.belY + .06 * o, 30), R(.70, .12, .12), .010, .0026, "kayis")

def ss_goksel_beyaz(G):     # çıplak göğüs, dize inen önü açık beyaz palto (yüksek kırmızı yaka, kırmızı biye ve manşet), bol siyah pantolon
    o = G.o; K_ = R(.72, .12, .12); et = G.diz - .04 * o; G.ten_gogus(G.kalca); G.alt(R(.9, .7, .6), S_, kol=0, pa=.40, bol=.040, sargi=None)
    G.ust("palto", B_, K_, (G.kalca - et) / o, "acik", kol=1.70, kol_gen=.040, gen=.070, ac=(.110, .140), eri=K_, eri_en=.010, bel=False, ucgen=7000); G.manset(K_, 1.68, .030)
    G.yaka(K_, K_ * .85, .13, .55, .80, flare=.05); to = lambda u, w: np.minimum(np.hypot(u, w) - .6, np.maximum(np.hypot(u - .4, w + .7) - .55, -w))
    for k in range(9): G.desen(sirt(G, G.boyun - .17 * o) + R(np.cos(k * .7) * .05, np.sin(k * .7) * .05, 0), .010, to, K_, ad="desen", bol=1)

def ss_karga_tunik(G):
    o = G.o; M = R(.36, .38, .52); G.alt(S_, M, kol=1.70, pa=.62, bol=.020, sargi=R(.45, .45, .46)); G.file_gogus()
    G.ust("tunik", M, M * .75, .14, "capraz", kol=.55, gen=.020, vy=1.10, bel=True); G.kusak(B_, aci=0, kat=1, uc=False)
def ss_karga_cubbe(G):
    o = G.o; B2 = R(.42, .10, .12); et = G.diz - .02 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=B_)
    G.ust("palto", B2, R(.60, .56, .40), (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.030, gen=.070, dik=.040, ac=(.004, .030), yirt=.35, bel=False, ucgen=7000); G.baslik_inik(B2)
    G.cizgi(np.full(30, 0.0), np.linspace(G.boyun, et + .05 * o, 30), R(.80, .78, .70), .004, .0024, "fermuar"); G.sirt_pant_sil(et)
def ss_kaya_paltosu(G):
    o = G.o; T_ = R(.12, .36, .34); et = G.ay + .20 * o; G.alt(R(.50, .50, .50), LC, kol=0, pa=.40, bol=.012, sargi=LC); G.ten_kol(0, 1.99); G.kemer(R(.42, .28, .16), .026)
    G.ust("palto", T_, R(.62, .14, .12), (G.kalca - et) / o, "acik", kol=0, gen=.070, ac=(.060, .090), bel=False, ucgen=7000); G.kol_sargi(t0=1.10, tur=8); G.sirt_pant_sil(et)
def ss_kabuk_cubbe(G):
    o = G.o; K_ = R(.72, .12, .12); et = G.ay + .06 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", B_, B_ * .85, (G.kalca - et) / o, "dik", kol=1.60, kol_gen=.070, gen=.080, dik=.040, ac=(.010, .050), bel=False, ucgen=7000); G.kusak(K_, aci=0, kat=2, uc=True); G.kolluk(K_, 1.50, 1.92, ())
    for a in range(-170, 180, 20): G.cizgi(np.full(10, float(a)), np.linspace(et + .01 * o, et + .07 * o, 10), S_, .010, .0024, "serit")
    G.sirt_pant_sil(et)
def ss_kurbaga_bilge(G):
    o = G.o; Y_ = R(.62, .72, .52); K_ = R(.72, .12, .12); et = G.diz - .02 * o; G.alt(Y_, Y_, kol=1.80, pa=.40, bol=.040, sargi=None); G.file_bacak(S_, .05, .30)
    G.ust("kimono", Y_, Y_ * .8, .10, "capraz", kol=1.80, kol_gen=.020, gen=.030, bel=True); G.ust("yelek", K_, K_ * .7, (G.kalca - et) / o, "acik", kol=0, gen=.060, ac=(.060, .080), bel=False)
    for a in (-30, 30): G.desen(on(G, a, G.boyun - .10 * o), .022, daire(0, 0, 1.0), R(.95, .82, .20), ad="desen")
    G.sirt_pant_sil(et)


def ss_kurbaga_bilge2(G): o = G.o; ss_kurbaga_bilge(G); G.file_kol(S_, 1.60, 1.95)

def ss_yilan_cubbe(G):      # bileğe inen koyu kırmızı kapüşonlu cübbe (önde beyaz şerit, gri-yeşil astarlı geniş kollar), koyu kırmızı pantolon
    o = G.o; K_ = R(.40, .08, .10); et = G.ay + .04 * o; G.alt(K_, K_, kol=1.70, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", K_, R(.50, .56, .48), (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.060, gen=.080, dik=.040, ac=(.004, .030), yirt=.30, bel=False, ucgen=7000); G.baslik_inik(K_ * .95)
    G.cizgi(np.full(40, 0.0), np.linspace(G.boyun, et + .03 * o, 40), B_, .006, .0024, "serit"); G.sirt_pant_sil(et)

def ss_kizil_zirh(G):       # siyah dar üst, kızıl göğüs zırhı + kolluk + kaval, bol kızıl pantolon
    o = G.o; K_ = R(.80, .16, .16); G.alt(S_, R(.86, .34, .34), kol=1.70, pa=.40, bol=.040, sargi=B_); G.zirh(K_, lam=3, kenar=K_ * .6); G.omuzluk(K_, kat=2, boy=.10)
    G.kolluk(K_, 1.20, 1.92, ()); G.kaval(K_); G.kemer(S_, .024)

def ss_tavsan_tanri(G):     # yere inen çan etekli beyaz kimono, çapraz sarı-mor kuşak, siyah düğmeler, sarı-mor biyeli çan kollar
    o = G.o; Y_ = R(.95, .80, .30); M = R(.46, .20, .58); et = G.ay - .03 * o; G.alt(B_, B_, kol=1.70, pa=.40, bol=.0, sargi=None)
    G.ust("kimono", B_, M, (G.kalca - et) / o, "dik", kol=1.70, kol_gen=.080, gen=.100, dik=.040, eri=Y_, eri_en=.012, biye_en=.016, bel=False, ucgen=7000); G.serit_y(et + .035 * o, M, .012, ad="serit")
    for y_ in np.linspace(G.boyun - .05 * o, G.belY, 5): G.dugme(18, y_, .006, S_)
    G.sirt_pant_sil(et)

def ss_tavsan_tanri2(G):    # yere inen önü açık bembeyaz cübbe, önde ince siyah çizgiler, geniş kollar, yüksek yaka
    o = G.o; et = G.ay - .03 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.0, sargi=None)
    G.ust("cubbe", B_, S_, (G.kalca - et) / o, "acik", kol=1.80, kol_gen=.080, gen=.090, ac=(.040, .060), eri=S_, eri_en=.003, bel=False, ucgen=7000); G.yaka(B_, B_ * .9, .12, .25, .55, flare=.03)
    for a in (-14, 14): G.cizgi(np.full(40, float(a)), np.linspace(G.boyun - .02 * o, et + .03 * o, 40), S_, .003, .0022, "serit")
    G.sirt_pant_sil(et)

def konoha_takim(G, kol=1.70):
    o = G.o; G.alt(LC, LC, kol=kol, pa=.40, bol=.012, kilif=True); G.yaka(LC, LC * .85, .10, .14, .40, flare=.01)

def ss_maskeli_gaiden(G):
    o = G.o; konoha_takim(G, .55); G.ust("ust", LC, LC * .8, .04, "dik", kol=.55, gen=.010, dik=.030, bel=False); G.ten_kol(.50, 1.99); G.kol_bandi(("ust",), .40, R(.60, .60, .62))
    G.capraz_bant(R(.42, .28, .16), .022); G.capraz_bant(R(.42, .28, .16), .022, ters=True); G.kemer(R(.70, .56, .40), .026); G.kolluk(LC * 1.3, 1.10, 1.92, (.3, .6))
def ss_ic_giysi(G): konoha_takim(G); G.desen(on(G, 70, G.boyun - .10 * G.o), .025, sarmal_sdf, R(.70, .16, .12), ad="desen")
def ss_maskeli_jonin(G): o = G.o; konoha_takim(G); flak(G, R(.32, .46, .26), True); G.kol_serit(("ic",), .35, R(.72, .14, .12), .07); G.kaval(S_)
def ss_maskeli_genc(G): o = G.o; konoha_takim(G); flak(G, R(.48, .58, .40), True); G.manset(R(.30, .45, .75), 1.85, .030)
def ss_altinci(G):          # bileğe inen önü kapalı kırık beyaz cübbe (kalın sargı yaka, geniş kol), sırtta 六代目火影
    o = G.o; et = G.ay + .04 * o; konoha_takim(G); G.ust("cubbe", B_, B_ * .85, (G.kalca - et) / o, "dik", kol=1.75, kol_gen=.060, gen=.080, dik=.020, ac=(.004, .030), bel=False, ucgen=7000)
    G.atki(B_ * .95, .034, ()); G.sirt_pant_sil(et)
    for k, ch in enumerate("六代目火影"): G.kanji(ch, sirt(G, G.boyun - (.08 + k * .055) * o), .022, R(.72, .14, .12))

def ss_bes_kalp(G):         # kolsuz koyu lacivert üst, kalın gri boyunluk, geniş beyaz kuşak, mor-gri pantolon, beyaz bacak sargısı
    o = G.o; G.alt(S_, R(.40, .38, .48), kol=0, pa=.40, bol=.020, sargi=B_); G.ten_kol(0, 1.99); G.ust("ust", R(.10, .12, .18), S_, .06, "dik", kol=0, gen=.010, dik=.020, bel=False)
    G.atki(R(.52, .52, .52), .032, ()); G.kusak(B_, aci=0, kat=2, uc=False)
    for a, y_ in ((-160, .14), (160, .14), (-160, .05), (160, .05)): G.desen(on(G, a, G.belY + y_ * o), .016, daire(0, 0, 1.0), B_, ad="desen", bol=1)

def ss_kukla(G):            # siyah balıkçı yaka takım, belde kırmızı kuşaklı siyah önlük, göğüste beyaz omuz kayışları, bol siyah pantolon
    o = G.o; G.alt(S_, S_, kol=1.80, pa=.40, bol=.030, sargi=None); G.yaka(S_, S_ * .85, .08, .12, .30, flare=.01)
    G.ust("onluk", S_ * 1.2, S_, (G.kalca - (G.diz + .02 * o)) / o, "dik", kol=0, gen=.040, dik=.010, bel=False); G.kusak(R(.70, .12, .12), aci=0, kat=1, uc=False)
    for a in (-24, 24): G.cizgi(np.full(30, float(a)), np.linspace(G.boyun - .01 * o, G.belY + .10 * o, 30), B_, .012, .0026, "kayis")

def kabuk_palto(G, renk, yaka_r, uz, ic_r, pant_r, pa=.40):
    o = G.o; et = uz; G.alt(ic_r, pant_r, kol=.55, pa=pa, bol=.016, sargi=None); G.ten_kol(.50, 1.99)
    G.ust("palto", renk, yaka_r, (G.kalca - et) / o, "acik", kol=0, gen=.070, ac=(.060, .090), eri=yaka_r, eri_en=.014, bel=False, ucgen=6500); G.yaka(renk, yaka_r, .10, .40, .70, flare=.04); G.sirt_pant_sil(et)

def ss_kabuk_cocuk(G): o = G.o; kabuk_palto(G, R(.20, .36, .70), R(.60, .74, .90), G.diz - .02 * o, R(.20, .55, .25), S_, .62); G.kemer(R(.42, .28, .16), .020)
def ss_kabuk_okul(G): o = G.o; kabuk_palto(G, R(.18, .30, .48), R(.14, .24, .38), G.diz - .10 * o, B_, LC)
def ss_kabuk_yirtik(G): o = G.o; kabuk_palto(G, R(.26, .22, .32), R(.20, .17, .25), G.diz - .02 * o, R(.80, .76, .68), R(.80, .76, .68)); G.atki(R(.30, .24, .36), .028, ((1, .15, 10),))

def ss_kizil_kayis(G):      # bele inen kapalı bordo ceket (koyu dik yaka, üç gümüş tokalı kayış, üst kolda üç gri bant), bordo kapri, kahve kemer
    o = G.o; B2 = R(.52, .10, .12); G.alt(B2, B2, kol=1.80, pa=.62, bol=.012, sargi=S_, kilif=True); G.ust("ceket", B2, S_ * 2, .04, "dik", kol=1.80, kol_gen=.010, gen=.020, dik=.050, ac=(.004, .030), bel=False)
    for dy in (.05, .11, .17): G.cizgi(np.linspace(-40, 40, 20), np.full(20, G.boyun - dy * o), S_ * 2, .010, .0026, "kayis"); G.dugme(0, G.boyun - dy * o, .007, R(.80, .80, .82))
    for t in (.30, .36, .42): G.kol_serit(("ceket",), t, R(.50, .50, .52), .012)
    G.kemer(R(.42, .28, .16), .026, -.03); G.kolluk(R(.30, .30, .32), 1.40, 1.92, ())

def ss_kagit_melek(G):      # file iç + file kol, geniş sarı çapraz yakalı dirsek kollu siyah kısa kimono, açık mavi bantlı etek, mor çanta, diz çorabı
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.file_kol(S_, .05, 1.85); G.ten_bacak(G.diz + .05 * o, G.kalca)
    G.ust("kimono", S_, R(.90, .70, .20), .04, "capraz", kol=1.0, kol_gen=.050, gen=.030, eri=R(.90, .70, .20), eri_en=.022, bel=False)
    G.ust("etek", R(.50, .55, .60), R(.66, .80, .92), (G.kalca - (G.kalca - .16 * o)) / o, "capraz", kol=0, gen=.050, eri=R(.66, .80, .92), eri_en=.014, bel=False); G.kese(R(.40, .26, .46), 30, 1.1)

def ss_yeni_nesil(G):       # kolu kıvrık lacivert gömlek, yakasız düz panelli yeşil yelek (perçinli omuzluk), yandan düğümlü mavi atkı, kırmızı kol bandı
    o = G.o; G.alt(LC, LC, kol=1.50, pa=.30, bol=.020, sargi=None); flak(G, R(.40, .62, .32), False, False); G.omuzluk(R(.36, .56, .28), kat=1, boy=.08)
    G.atki(R(.30, .55, .80), .020, ((1, .12, 10),)); G.kol_serit(("ic",), .35, R(.72, .14, .12), .07)
def ss_yeni_nesil2(G):
    o = G.o; G.alt(R(.50, .50, .56), R(.46, .40, .50), kol=0, pa=.62, bol=.020, sargi=None, kilif=True)
    G.ust("ceket", R(.66, .66, .56), LC, .10, "dik", kol=1.80, kol_gen=.020, gen=.040, dik=.020, eri=LC, eri_en=.008, ac=(.004, .030), bel=False); G.atki(R(.20, .62, .66), .028, ((-1, .45, 0),))

def yaprak_st(G, ceket, gomlek, yelek, kemer, pant, panel=None, desen=False):
    o = G.o; G.alt(gomlek, pant, kol=1.80, pa=.40, bol=.030, sargi=None); G.ust("yelek", yelek, yelek * .7, .02, "dik", kol=0, gen=.010, dik=.020, bel=False)
    G.ust("ceket", ceket, ceket * .7, -.06, "dik", kol=1.80, kol_gen=.030, gen=.030, dik=.050, ac=(.060, .080), bel=False); G.kemer(kemer, .028)
    if panel is not None: G.onluk_r(G.diz + .08 * o, .07, panel)
    if desen:
        for a in (-140, -60, 60, 140): G.desen(on(G, a, G.boyun - .12 * o), .040, lambda u, w: np.abs(u * 2.2) + np.abs(w * 1.1) ** 1.5 - 1, R(.30, .50, .28), ad="desen")

def ss_yaprak_striker(G): yaprak_st(G, R(.72, .88, .72), R(.55, .55, .56), LC, B_, LC, R(.40, .52, .72), True)
def ss_yaprak_striker_matador(G): yaprak_st(G, S_, S_, B_, R(.90, .72, .25), S_, R(.80, .14, .14)); G.manset(R(.90, .72, .25), 1.80, .020)
def ss_yaprak_striker_kovboy(G): yaprak_st(G, R(.25, .40, .70), R(.95, .82, .30), B_, R(.42, .28, .16), R(.30, .45, .70), R(.56, .28, .18))

def ss_simsek_kiyafet(G):   # sarı şimşek desenli gri-beyaz takım, yeşil kuşak
    o = G.o; Bg = R(.86, .84, .78); G.alt(Bg, Bg, kol=1.80, pa=.40, bol=.020, sargi=None)
    G.ust("tunik", Bg, R(.95, .82, .20), (G.kalca - (G.diz + .02 * o)) / o, "dik", kol=.62, gen=.040, dik=.030, eri=R(.95, .82, .20), eri_en=.006, bel=True); G.kusak(R(.30, .50, .26), aci=0, kat=2)
    for a in (-120, -30, 50, 150):
        A = a + np.array([0, 8, -4, 10.0]); Yy = G.belY + np.array([.18, .10, .06, -.04]) * o; G.cizgi(A, Yy, R(.95, .82, .20), .006, .0024, "simsek")

def ss_savas_reisi(G):      # baldıra inen koyu mor savaş cübbesi, kızıl lamel zırh, siyah eldiven, bacak sargısı
    o = G.o; M = R(.26, .18, .32); K_ = R(.66, .12, .12); et = G.ay + .14 * o; G.alt(S_, S_, kol=1.80, pa=.40, bol=.010, sargi=B_)
    G.ust("cubbe", M, M * .7, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.030, gen=.070, dik=.050, ac=(.060, .090), yirt=.30, bel=False, ucgen=7000)
    G.zirh(K_, lam=4, kenar=K_ * .6); G.omuzluk(K_, kat=3, boy=.12); G.kalca_levha(K_, (-50, 0, 50), .14, .06, lam=3, kenar=K_ * .6); G.sirt_pant_sil(et)


TO_ = lambda u, w: np.minimum(np.hypot(u, w) - .6, np.maximum(np.hypot(u - .4, w + .7) - .55, -w))

def ss_savas_reisi2(G):     # yüksek yakalı (içi kızıl) bileğe inen beyaz cübbe, etek ucunda ve kolda siyah magatama dizisi
    o = G.o; et = G.ay + .04 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", B_, B_ * .85, (G.kalca - et) / o, "dik", kol=1.75, kol_gen=.060, gen=.090, dik=.020, ac=(.004, .030), bel=False, ucgen=7000); G.yaka(B_, R(.55, .12, .12), .11, .20, .45, flare=.04)
    for a in range(-170, 180, 24): G.desen(on(G, a, et + .05 * o), .011, TO_, S_, ad="desen", bol=1)
    for y_ in np.linspace(G.boyun - .05 * o, G.belY, 4): G.desen(on(G, 16, y_), .009, TO_, S_, ad="desen", bol=1)
    G.sirt_pant_sil(et)

def savas_c(G, renk, kusak=None, sargi=B_, uchiha=True, kayis=False):
    o = G.o; et = G.ay + .14 * o; G.alt(S_, S_, kol=1.80, pa=.40, bol=.010, sargi=sargi)
    G.ust("cubbe", renk, renk * .7, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.050, gen=.070, dik=.080, ac=(.030, .060), yirt=.30, bel=False, ucgen=7000)
    if kusak is not None: G.kusak(kusak, aci=0, kat=3, uc=False)
    if kayis: G.capraz_bant(R(.42, .28, .16), .016); G.kemer(S_, .016)
    if uchiha: G.uchiha(sirt(G, G.boyun - .17 * o), .075)
    G.sirt_pant_sil(et)

def ss_savas_reisi3(G): savas_c(G, R(.14, .16, .34), kayis=True)
def ss_savas_reisi_genc(G): savas_c(G, R(.38, .26, .44), R(.60, .56, .54))

def ss_su_elbise(G):        # file iç (boyuna), omzu açık sağ bacaktan yırtmaçlı bileğe inen mavi elbise, çan kollar, ince sarı kemer
    o = G.o; M = R(.20, .36, .76); et = G.ay + .04 * o; G.alt(S_, R(.80, .76, .70), kol=0, pa=.40, bol=.0, sargi=None); G.file_gogus()
    G.ust("elbise", M, M * .75, (G.kalca - et) / o, "dik", kol=1.70, kol_gen=.050, gen=.070, dik=.010, yirt=.45, bel=False, ucgen=7000); G.kemer(R(.92, .80, .40), .012); G.sirt_pant_sil(et)

def ss_kara_palto(G):       # göğsü açık bileğe inen koyu gri cübbe, gri yaka bandı, geniş kollar, bej etek bandı
    o = G.o; A = R(.24, .22, .24); et = G.ay + .04 * o; G.ten_gogus(G.belY + .05 * o); G.alt(R(.9, .7, .6), S_, kol=0, pa=.40, bol=.0, sargi=None)
    G.ust("cubbe", A, R(.70, .64, .52), (G.kalca - et) / o, "capraz", kol=1.70, kol_gen=.060, gen=.080, vy=1.02, eri=R(.48, .46, .48), eri_en=.016, biye_en=.030, bel=True, ucgen=7000)
    G.kusak(LC, aci=0, kat=1, uc=True); G.sirt_pant_sil(et)

def ss_metal_canavar(G): o = G.o; G.alt(R(.14, .44, .22), R(.14, .44, .22), kol=1.80, pa=.75, bol=.006, sargi=R(.95, .55, .15), kilif=True); G.atki(R(.95, .55, .15), .028, ()); G.kemer(R(.30, .30, .32), .030); G.kol_sargi(t0=1.40, tur=6)

def ss_sari_simsek(G):      # Konoha takımı + yelek üstüne alev etekli beyaz haori (sırtta 四代目火影)
    o = G.o; et = G.diz - .04 * o; konoha_takim(G); flak(G, R(.40, .52, .32), False, False)
    G.ust("haori", B_, B_ * .85, (G.kalca - et) / o, "acik", kol=.80, kol_gen=.040, gen=.070, ac=(.080, .110), bel=False, ucgen=7000); G.sirt_pant_sil(et)
    for a in np.arange(0, 360, 40): G.desen(on(G, a, et + .05 * o), .060, alev_sdf, R(.85, .14, .10), ad="desen")
    for k, ch in enumerate("四代目火影"): G.kanji(ch, sirt(G, G.boyun - (.08 + k * .05) * o), .020, R(.72, .14, .12))

def ss_sari_simsek_genc(G): o = G.o; G.alt(S_, R(.30, .48, .70), kol=0, pa=.40, bol=.030, sargi=S_); G.file_gogus(); G.ust("ceket", B_, B_ * .85, .02, "dik", kol=1.80, kol_gen=.040, gen=.040, dik=.050, ac=(.060, .080), bel=False)

def sis_st(G, tunik, kol_r, isit, pant, biye=None, satranc=False):
    o = G.o; G.alt(R(.20, .18, .26), pant, kol=.60, pa=.40, bol=.030, sargi=isit); G.kolluk(isit, 1.0, 1.92, ())
    G.ust("tunik", tunik, biye if biye is not None else tunik * .7, (G.kalca - (G.kalca - .10 * o)) / o + .10, "dik", kol=.60, kol_gen=.040, gen=.040, dik=.050, eri=biye, eri_en=.006, bel=False)
    G.kol_renk("tunik", tunik, kol_r); G.cizgile(("tunik",), tunik * .82, n=24, oran=.15)
    G.capraz_bant(R(.62, .80, .30) if not satranc else S_, .014); G.kemer(R(.62, .80, .30) if not satranc else S_, .016)

def ss_sis_striker(G): sis_st(G, R(.62, .52, .70), R(.30, .22, .34), R(.62, .70, .80), R(.24, .18, .30))
def ss_sis_striker_beyaz(G): sis_st(G, R(.88, .86, .82), S_, R(.70, .70, .72), R(.86, .84, .80), R(.92, .80, .30), True)
def ss_sis_striker_siyah(G): sis_st(G, R(.55, .55, .55), S_, R(.40, .40, .42), S_, R(.92, .80, .30), True)

def ss_yilan_zirh(G):       # koyu gri üniforma üstüne açık gri plaka zırh, perçinli omuzluk
    o = G.o; A = R(.24, .24, .25); P = R(.70, .70, .70); G.alt(A, A, kol=1.80, pa=.62, bol=.006, sargi=S_); G.zirh(P, lam=3, kenar=P * .7); G.omuzluk(P, kat=2, boy=.10)

def ss_yilan_kimono(G):     # sağ yarısı beyaz iki tonlu mavi kimono üst (geniş kol), hilal plakalı kahve kuşak, lacivert pantolon
    o = G.o; M = R(.20, .56, .80); G.alt(S_, LC, kol=1.70, pa=.62, bol=.040, sargi=S_)
    G.ust("kimono", M, B_, .14, "capraz", kol=1.60, kol_gen=.060, gen=.040, eri=B_, eri_en=.010, bel=True); G.renkle(("kimono",), lambda v: -v[:, 0] - .002, B_); G.kemer(R(.46, .32, .20), .040)

def ss_kurucu_palto(G):     # baldıra inen dik yakalı siyah cübbe, önden inen ince kızıl şerit, gri obi, bacak sargısı
    o = G.o; et = G.ay + .14 * o; G.alt(S_, S_, kol=1.80, pa=.40, bol=.010, sargi=B_)
    G.ust("cubbe", S_, S_ * 1.4, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.050, gen=.070, dik=.090, ac=(.004, .030), yirt=.30, bel=False, ucgen=7000); G.kusak(R(.45, .45, .46), aci=0, kat=2, uc=False)
    G.cizgi(np.full(40, 0.0), np.linspace(G.boyun + .05 * o, et + .03 * o, 40), R(.72, .14, .12), .004, .0024, "serit"); G.sirt_pant_sil(et)

def ss_kurucu_genc(G): o = G.o; G.alt(S_, S_, kol=0, pa=.62, bol=.010, sargi=B_); G.file_kol(S_, .05, 1.85); G.ust("kimono", S_, R(.90, .70, .20), .06, "capraz", kol=1.0, kol_gen=.050, gen=.030, eri=R(.90, .70, .20), eri_en=.022, bel=True); G.kusak(R(.66, .80, .92), aci=0, kat=3, uc=False)

def esof_k(G, ceket, pant, yaka=None, girdap=True, ac=False, kol=1.82, bant=None, pa=.40):
    o = G.o; G.alt(B_, pant, kol=1.70, pa=pa, bol=.020, sargi=None, kilif=True); y = yaka if yaka is not None else ceket * .7
    G.ust("ceket", ceket, y, .06, "dik", kol=kol, kol_gen=.030, gen=.040, dik=.060, ac=(.060, .080) if ac else (.004, .030), bel=False)
    if not ac: G.cizgi(np.full(30, 0.0), np.linspace(G.boyun + .05 * o, G.kalca, 30), R(.85, .85, .85), .004, .0024, "fermuar")
    if girdap: G.desen(sirt(G, G.boyun - .18 * o), .065, sarmal_sdf, R(.70, .16, .12), ad="desen")
    if bant is not None: G.kol_serit(("ceket",), .32, bant, .06)

def ss_turuncu_esofman(G): o = G.o; esof_k(G, R(.95, .50, .12), R(.95, .50, .12), S_); G.renkle(("ceket",), lambda v: v[:, 1] - (G.boyun - .08 * G.o), S_)
def ss_yaz(G): o = G.o; G.alt(LC, R(.95, .50, .12), kol=.50, pa=.62, bol=.020, sargi=None, kilif=True); G.ten_kol(.45, 1.99); G.ust("yelek", R(.95, .50, .12), R(.80, .40, .10), .04, "dik", kol=0, gen=.010, dik=.060, bel=False); G.desen(sirt(G, G.boyun - .18 * o), .065, sarmal_sdf, R(.70, .16, .12), ad="desen"); G.manset(B_, 1.88, .018)
def ss_kizil_takim(G): o = G.o; esof_k(G, R(.56, .10, .12), R(.56, .10, .12), B_, False, pa=.62); G.kanji("紅", sirt(G, G.boyun - .16 * o), .030, B_)
def ss_turuncu_ceket(G): o = G.o; esof_k(G, R(.95, .55, .14), S_, S_); G.serit_y(G.kalca + .02 * o, S_, .010, ad="serit")
def ss_siyah_ceket(G): esof_k(G, S_, R(.95, .62, .50), R(.95, .50, .12), False, bant=R(.72, .14, .12), pa=.62)
def ss_esofman_turuncu2(G): o = G.o; esof_k(G, R(.96, .62, .48), R(.24, .24, .26), B_, False, True); G.baslik_inik(R(.96, .62, .48))
def ss_yirtik_esofman(G): o = G.o; esof_k(G, S_, R(.95, .50, .12), S_, False, True); G.file_gogus(); G.yama(-20, G.diz + .10 * o, .05, .05, R(.85, .45, .12))
def ss_pijama(G): o = G.o; P = R(.84, .84, .86); G.alt(P, P, kol=1.80, pa=.30, bol=.040, sargi=None); G.ust("gomlek", P, P * .85, .14, "acik", kol=1.80, kol_gen=.040, gen=.050, ac=(.030, .040), bel=False); G.desen(sirt(G, G.boyun - .18 * o), .060, sarmal_sdf, R(.70, .16, .12), ad="desen")
def ss_turuncu_genc(G): o = G.o; esof_k(G, R(.95, .55, .14), R(.95, .55, .14), B_); G.renkle(("ceket",), lambda v: np.maximum(v[:, 1] - (G.boyun - .06 * G.o), 0) + np.maximum(.02 * G.o - np.abs(v[:, 1] - G.kalca), 0) - 1e-4, R(.20, .36, .76))


def ss_sakaci(G):           # siyah tişört, bele bağlı turuncu ceket (kollar önde düğüm), turuncu pantolon
    o = G.o; T = R(.95, .50, .12); G.alt(S_, T, kol=.50, pa=.40, bol=.030, sargi=None); G.ten_kol(.45, 1.99); G.ust("ust", S_, S_ * .8, .04, "dik", kol=.50, gen=.010, dik=.010, bel=False)
    G.ust("etek", T, LC, (G.kalca - (G.kalca - .14 * o)) / o, "acik", kol=0, gen=.050, ac=(.15, .15), bel=False); G.kusak(T, aci=0, kat=2, uc=True)

def ss_kader_genc(G):       # önde yatay çin düğmeli dik yakalı kırık beyaz kısa kollu gömlek, diz boyu lacivert şort, kol ve bacakta sargı
    o = G.o; G.alt(B_, R(.30, .22, .40), kol=.50, pa=.62, bol=.012, sargi=B_, kilif=True); G.ten_kol(.45, 1.99); G.ust("gomlek", B_, B_ * .85, .10, "dik", kol=.50, gen=.020, dik=.040, bel=False)
    for y_ in np.linspace(G.boyun - .04 * o, G.belY, 5): G.cizgi(np.linspace(-6, 10, 6), np.full(6, y_), B_ * .7, .005, .0026, "dugme")
    G.kol_sargi(t0=.90, tur=8, yanlar=("Right",))

def ss_ninja_yolu_tisort(G):  # önünde mühür baskılı turuncu tişört (lacivert kol), lacivert pantolon
    o = G.o; G.alt(LC, LC, kol=.50, pa=.40, bol=.010, sargi=None); G.ten_kol(.45, 1.99); G.ust("tisort", R(.95, .62, .16), LC, .08, "dik", kol=.50, gen=.010, dik=.010, bel=False); G.kol_renk("tisort", R(.95, .62, .16), LC)
    G.desen(on(G, 0, G.belY + .06 * o), .050, sarmal_sdf, B_, ad="desen")

def ss_maske_pelerin(G): savas_c(G, R(.30, .24, .52), R(.82, .76, .88))
def ss_gozluk_genc(G): o = G.o; esof_k(G, LC, LC, R(.95, .50, .12), False); G.uchiha(sirt(G, G.boyun - .17 * o), .070); G.kemer(B_, .012)

def ss_on_kuyruk(G):        # göğüste altı tomoe, yere inen önü açık soluk yeşil-beyaz cübbe, lacivert alt
    o = G.o; et = G.ay - .03 * o; G.alt(B_, LC, kol=0, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", R(.90, .90, .80), R(.80, .82, .70), (G.kalca - et) / o, "acik", kol=1.80, kol_gen=.050, gen=.090, ac=(.090, .140), yirt=.25, bel=False, ucgen=7000); G.yaka(R(.90, .90, .80), R(.80, .80, .72), .11, .45, .80, flare=.05)
    for k in range(6): G.desen(on(G, 0, G.boyun - (.05 + k * .035) * o), .011, TO_, S_, ad="desen", bol=1, yuzey=(G.T.v, G.T.f), pay=.011)
    G.sirt_pant_sil(et)

def ss_tas_yasli(G):        # siyah Iwa takımı, turuncu kenarlı yeşil kısa pelerin, kızıl yaka
    o = G.o; G.alt(S_, S_, kol=1.80, pa=.62, bol=.030, sargi=None); G.file_bacak(S_, .05, .35); G.ust("ust", S_, S_ * .8, .12, "dik", kol=1.80, gen=.020, dik=.020, bel=True)
    G.sirt_pelerin(R(.56, .64, .32), G.diz + .06 * o, kenar=R(.95, .55, .15), astar=R(.40, .46, .22)); G.atki(R(.66, .14, .12), .030, ())

def ss_yilan_sanin(G):      # siyah balıkçı yaka içlik, uyluğa inen kısa kollu krem tunik, kalın mor burgu ip kuşak, lacivert pantolon
    o = G.o; G.alt(S_, R(.34, .36, .46), kol=1.70, pa=.40, bol=.030); G.yaka(S_, S_ * .85, .08, .12, .30, flare=.01)
    G.ust("tunik", R(.92, .86, .66), R(.80, .74, .56), (G.kalca - (G.diz + .10 * o)) / o, "dik", kol=.55, kol_gen=.040, gen=.040, dik=.010, yirt=.25, bel=True); G.halat(R(.46, .32, .62), r=.016, fiyonk=True)

def kaya_st(G, gi, kol_r, kusak, cizgi_r, pant):
    o = G.o; G.alt(R(.9, .7, .6), pant, kol=0, pa=.62, bol=.012, sargi=None, kilif=True); G.file_bacak(S_, .05, .40)
    G.ust("gi", gi, cizgi_r, .16, "capraz", kol=.50, gen=.030, eri=cizgi_r, eri_en=.006, bel=True); G.kol_renk("gi", gi, kol_r); G.ten_kol(.45, 1.99); G.kemer(kusak, .036)
    for a in (-30, 30): G.kese(kusak * 1.4, a, 1.0)

def ss_kaya_striker(G): o = G.o; kaya_st(G, R(.60, .12, .12), R(.86, .40, .40), S_, R(.95, .80, .20), R(.72, .16, .16)); G.atki(R(.30, .22, .16), .026, ())
def ss_kaya_striker_kurtarici(G): kaya_st(G, R(.95, .45, .10), S_, S_, B_, S_)
def ss_kaya_striker_postaci(G): o = G.o; kaya_st(G, R(.16, .36, .76), B_, S_, B_, S_); G.atki(B_, .024, ())

def ss_murekkep_ceket(G):   # gri fermuarlı dik yaka gömlek, kısa lacivert-mor bolero (omuzda kırmızı şerit), beyaz-kırmızı kemer, lacivert kapri
    o = G.o; G.alt(R(.50, .50, .52), LC, kol=1.80, pa=.62, bol=.012, sargi=None, kilif=True); G.yaka(R(.50, .50, .52), R(.40, .40, .42), .08, .12, .30, flare=.01)
    G.ust("bolero", R(.20, .20, .34), R(.14, .14, .24), -.06, "acik", kol=1.80, kol_gen=.010, gen=.020, ac=(.050, .050), bel=False); G.kol_serit(("bolero",), .10, R(.72, .14, .12), .05); G.kemer(B_, .022)

def cin_elbise(G, renk, biye, et, kol=.50, kusak=None, halka=True, kolsuz=False):
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.ten_bacak(G.ay + .05, G.kalca - .05 * o)
    G.ust("elbise", renk, biye, (G.kalca - et) / o, "dik", kol=0 if kolsuz else kol, kol_gen=.020, gen=.040, dik=.040, yirt=.55, eri=biye, eri_en=.006, bel=False)
    G.ten_kol(0 if kolsuz else kol - .05, 1.99)
    if kusak is not None: G.kusak(kusak, aci=0, kat=2, uc=False)
    if halka: G.desen(sirt(G, G.boyun - .16 * o), .050, daire_sdf, B_, ad="desen")

def ss_pembe_kunoichi(G): o = G.o; cin_elbise(G, R(.80, .14, .14), B_, G.belY - .02 * o, kolsuz=True, halka=False); G.ust("etek", R(.94, .70, .72), R(.80, .50, .52), (G.kalca - (G.kalca - .12 * o)) / o, "dik", kol=0, gen=.050, dik=0, yirt=.6, bel=False); G.kolluk(R(.94, .70, .72), .90, 1.10, ()); G.kemer(S_, .016)
def ss_pembe_genc(G): o = G.o; cin_elbise(G, R(.72, .12, .14), B_, G.diz + .04 * o)
def ss_pembe_kunoichi2(G): o = G.o; cin_elbise(G, R(.72, .12, .14), B_, G.kalca - .10 * o, kolsuz=True, kusak=S_); G.kolluk(R(.94, .70, .72), .90, 1.10, ())
def ss_son_savas(G): o = G.o; konoha_takim(G); G.kol_sargi(t0=1.20, tur=6, yanlar=("Right",))
def ss_kizil_fermuar(G):
    o = G.o; cin_elbise(G, R(.86, .20, .18), B_, G.kalca - .14 * o, kolsuz=True, halka=False); G.uchiha(sirt(G, G.boyun - .17 * o), .065, yuzey=G.kumas()); G.kolluk(LC, .60, 1.85, ())
def ss_kizil_elbise(G):
    o = G.o; cin_elbise(G, R(.40, .56, .80), B_, G.kalca - .12 * o, kolsuz=True, halka=False); G.atki(R(.95, .82, .30), .016, ((1, .10, 0),)); G.kemer(B_, .014); G.kolluk(R(.46, .30, .56), 1.80, 1.96, ())

def ss_kukla_genc(G): o = G.o; G.alt(R(.26, .18, .30), R(.40, .36, .40), kol=1.80, pa=.40, bol=.020, kilif=True); G.ust("ceket", R(.26, .18, .30), R(.20, .14, .24), .08, "dik", kol=1.80, gen=.020, dik=.050, ac=(.004, .030), bel=False); G.kemer(R(.46, .32, .20), .022)

def yelpaze(G, ust, kolsuz=False, ortu=True):
    o = G.o; G.alt(S_, S_, kol=0, pa=.40, bol=.020, sargi=None); G.ust("ust", ust, ust * .8, .06, "dik", kol=0 if kolsuz else .50, gen=.020, dik=.060, ac=(.060, .040), bel=False)
    G.ten_kol(0 if kolsuz else .45, 1.99); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())
    if ortu: G.ust("ortu", LC, LC * .7, (G.kalca - (G.diz + .02 * o)) / o, "acik", kol=0, gen=.070, ac=(.10, .20), bel=False)
    G.halat(R(.46, .32, .62), r=.018, kat=1, fiyonk=True)

def ss_yelpaze(G): yelpaze(G, R(.66, .66, .72)); G.manset(LC, 1.86, .020)
def ss_yelpaze_kolsuz(G): yelpaze(G, R(.50, .50, .52), True); G.kol_sargi(t0=1.50, tur=5)
def ss_yelpaze_genc2(G): o = G.o; G.alt(S_, S_, kol=0, pa=.62, bol=.012, sargi=None); G.ust("ust", S_, R(.50, .50, .52), .06, "dik", kol=.50, gen=.010, dik=.050, eri=R(.50, .50, .52), eri_en=.005, bel=False); G.ten_kol(.45, 1.99); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas()); G.kol_sargi(t0=1.20, tur=7)
def ss_mikoshi(G): o = G.o; G.ten_gogus(G.belY); G.alt(R(.9, .7, .6), S_, kol=0, hak=.030, pa=.55); G.ust("gomlek", S_, S_ * .8, .08, "acik", kol=1.70, gen=.020, ac=(.100, .060), bel=False); G.kusak(R(.60, .60, .62), aci=0, kat=3, uc=False); G.renkle(("hakama",), lambda v: (G.belY - .05 * o) - v[:, 1], R(.72, .14, .12))
def ss_yelpaze_takim(G):
    o = G.o; G.alt(R(.30, .30, .32), S_, kol=1.80, pa=.40, bol=.012, sargi=None); G.yaka(R(.30, .30, .32), R(.24, .24, .26), .09, .12, .30, flare=.01)
    G.ust("palto", R(.80, .84, .88), R(.60, .64, .70), (G.kalca - (G.kalca - .06 * o)) / o + .06, "acik", kol=0, gen=.040, ac=(.040, .060), bel=False); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas()); G.capraz_bant(R(.30, .30, .32), .016)


def ss_sokak(G): o = G.o; G.alt(S_, R(.50, .50, .52), kol=.50, pa=.40, bol=.020, sargi=None, kilif=True); G.ten_kol(.45, 1.99); G.ust("gomlek", R(.42, .26, .52), R(.32, .20, .40), .10, "acik", kol=.50, kol_gen=.020, gen=.030, ac=(.080, .090), bel=False)
def ss_yelpaze_b(G): o = G.o; G.alt(LC, LC, kol=.50, pa=.30, bol=.030, sargi=None); G.ten_kol(.45, 1.99); G.ust("gomlek", R(.66, .68, .74), R(.52, .54, .60), .08, "dik", kol=.50, gen=.020, dik=.060, ac=(.040, .040), bel=False); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())

def ss_tsuchi_kunoichi(G):  # boyundan bağlı kolsuz açık kahve yelek (yanda beyaz fermuar), file iç, kapaklı kahve şort, siyah tayt, kol sargısı, kahve çizme
    o = G.o; D = R(.62, .46, .30); G.alt(S_, S_, kol=0, pa=.40, bol=.0, sargi=D, kilif=True); G.file_gogus(); G.ten_kol(0, 1.99); G.kol_sargi(t0=.90, tur=10)
    G.ust("sort", D * .9, D * .6, (G.kalca - (G.kalca - .10 * o)) / o, "dik", kol=0, gen=.030, dik=0, bel=False)
    G.ust("yelek", D, D * .7, .02, "dik", kol=0, gen=.010, dik=.030, bel=False); G.cizgi(np.full(30, 70.0), np.linspace(G.boyun - .05 * o, G.belY, 30), B_, .006, .0024, "fermuar")

def ss_midori_furisode(G):  # uyluk ortasına inen koyu yeşil kruvaze tunik, bileği aşan geniş yen, tokalı kahve kemer + verev kemer, uzun siyah çorap
    o = G.o; Y_ = R(.14, .32, .20); G.alt(S_, S_, kol=0, pa=.90, bol=.0, sargi=LC); G.ten_bacak(G.diz + .10 * o, G.kalca)
    G.ust("tunik", Y_, Y_ * .7, (G.kalca - (G.kalca - .16 * o)) / o + .14, "capraz", kol=1.95, kol_gen=.080, gen=.040, bel=True); G.kemer(R(.46, .32, .20), .026); G.capraz_bant(R(.46, .32, .20), .018, ters=True)

def ss_shiro_zukin(G, kol=False):      # kukuletalı beyaz şal (göğüste çapraz, iki düğme), geniş kuşaklı kolsuz kırmızı elbise, önü belden açılan bileğe inen etek, siyah tayt
    o = G.o; K_ = R(.70, .14, .14); et = G.ay + .04 * o; G.alt(S_, S_, kol=1.80 if kol else 0, pa=.40, bol=.0, sargi=R(.42, .28, .16)); G.ten_kol(0, 1.99) if not kol else None
    G.ust("elbise", K_, K_ * .7, (G.kalca - et) / o, "acik", kol=0, gen=.070, ac=(.004, .200), bel=False, ucgen=7000); G.kusak(K_ * .8, aci=0, kat=3, uc=False)
    G.omuz_ortu(B_, .200, .250, .55, rulo=False); G.baslik_inik(B_); G.dugme(-14, G.boyun - .08 * o, .009, R(.40, .30, .20)); G.dugme(14, G.boyun - .08 * o, .009, R(.40, .30, .20)); G.sirt_pant_sil(et)

def ss_kiri_seta(G):        # gri örgülü balıkçı yaka kazak (kalçaya), göğüs altında biten kısa siyah yelek, kamuflaj pantolon
    o = G.o; A = R(.55, .55, .56); G.alt(A, R(.58, .50, .38), kol=1.80, pa=.55, bol=.020, sargi=S_, kilif=True); G.yaka(A, A * .85, .08, .12, .30, flare=.01)
    G.ust("kazak", A, A * .8, .12, "dik", kol=1.80, gen=.020, dik=.010, bel=False); G.cizgile(("kazak",), A * .82, n=40, oran=.25); G.ust("yelek", S_, S_ * .8, -.14, "dik", kol=0, gen=.010, dik=.010, bel=False)
    for a, y_ in ((-40, .35), (30, .45), (150, .40), (-150, .5), (85, .7), (-90, .25)): G.desen(on(G, a, G.ay + y_ * (G.kalca - G.ay)), .040, lambda u, w: np.abs(u) * .8 + np.abs(w) - .9, R(.40, .34, .22), ad="desen", yuzey=G.yuzey_ad("pant"))

def ss_tenbin_ko(G): o = G.o; G.alt(R(.80, .80, .80), R(.66, .74, .60), kol=.50, pa=.55, bol=.040, sargi=None); G.ten_kol(.45, 1.99); G.ten_bacak(G.ay + .05, G.ay + .55 * (G.diz - G.ay)); G.ust("tisort", R(.80, .80, .80), R(.70, .70, .70), .10, "dik", kol=.55, kol_gen=.030, gen=.040, dik=.0, bel=False)

def ss_indra_koromo(G):     # baldıra inen sağ yanı yırtmaçlı beyaz cübbe, çeneyi aşan dik yaka, göğüste üçer tomoe, lacivert obi, içi siyah geniş yen
    o = G.o; et = G.ay + .14 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=S_)
    G.ust("cubbe", B_, S_, (G.kalca - et) / o, "dik", kol=1.70, kol_gen=.070, gen=.070, dik=.020, ac=(.004, .030), yirt=.40, bel=True, ucgen=7000); G.yaka(B_, B_ * .9, .14, .10, .30, flare=.04); G.kusak(LC, aci=0, kat=3, uc=False)
    for a in (-18, 18):
        for k in range(3): G.desen(on(G, a, G.boyun - (.06 + k * .035) * o), .011, TO_, S_, ad="desen", bol=1)
    G.sirt_pant_sil(et)

def ss_ne_nagagi(G):        # çeneyi örten dik yakalı baldır boyu koyu gri-yeşil palto, kızıl sırt kayışları, üç sıra kızıl kemer, kalçada çanta
    o = G.o; A = R(.24, .28, .24); K_ = R(.62, .12, .12); et = G.ay + .14 * o; G.alt(S_, S_, kol=1.80, pa=.40, bol=.010, sargi=R(.40, .40, .40))
    G.ust("palto", A, A * .7, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.020, gen=.060, dik=.090, ac=(.004, .120), bel=False, ucgen=7000)
    for dy in (.02, -.02, -.06): G.kemer(K_, .014, dy)
    G.capraz_bant(K_, .016); G.kese(A * .9, 90, 1.2); G.kese(A * .9, -90, 1.2); G.sirt_pant_sil(et)

def ss_iryo_maekake(G):     # V yakalı dirsek kollu koyu yeşil üst, belden bağlı soluk pembe önlük-etek (fiyonk), koyu tayt şort, bordo uzun çorap, kızıl bilezik
    o = G.o; Y_ = R(.16, .32, .22); G.alt(Y_, S_, kol=1.0, pa=.80, bol=.0, sargi=R(.40, .10, .14)); G.ten_kol(.95, 1.99); G.ten_bacak(G.diz + .08 * o, G.kalca - .14 * o)
    G.ust("ust", Y_, Y_ * .7, .04, "capraz", kol=1.0, gen=.010, bel=False); G.ust("onluk", R(.94, .80, .82), R(.80, .62, .66), (G.kalca - (G.diz + .06 * o)) / o, "acik", kol=0, gen=.060, ac=(.10, .30), bel=False)
    G.halat(R(.94, .80, .82), r=.008, fiyonk=True); G.manset(R(.72, .14, .12), 1.90, .016)

def ss_sango_haori(G):      # yüksek dik yakalı kısa kollu mercan ceket (karında açılır, arkada dize inen kuyruk, krem biye), siyah kolluk, pembe şort, siyah tayt
    o = G.o; M = R(.92, .46, .38); G.alt(S_, R(.96, .76, .76), kol=0, pa=.40, bol=.0, sargi=R(.46, .30, .18)); G.ten_kol(.45, 1.99); G.kolluk(S_, 1.0, 1.92, ())
    G.ust("ceket", M, R(.92, .86, .72), (G.kalca - (G.diz + .02 * o)) / o, "dik", kol=.50, kol_gen=.020, gen=.040, dik=.080, ac=(.004, .260), eri=R(.92, .86, .72), eri_en=.006, bel=False)

def ss_kinrin_yoroi(G):     # yatay pullu kırmızı uzun zırh-cübbe (dik yaka, V açıklık, altın kolye, solda yırtmaç), gri-beyaz kuşak, kolda ve bacakta altın girdaplı yeşil zırh
    o = G.o; K_ = R(.72, .12, .12); Y_ = R(.18, .32, .20); et = G.ay + .10 * o; G.alt(Y_, Y_, kol=1.80, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", K_, K_ * .7, (G.kalca - et) / o, "dik", kol=0, gen=.060, dik=.080, ac=(.060, .030), yirt=.40, bel=False, ucgen=7000); G.cizgile(("cubbe",), K_ * .7, n=8, oran=.05)
    G.kusak(R(.78, .78, .80), aci=0, kat=2, uc=True); G.kolluk(Y_, .30, 1.92, ()); G.kaval(Y_); G.halat(R(.90, .72, .25), r=.005, y=G.boyun - .03 * o); G.sirt_pant_sil(et)

def ss_muhoko_hotai(G):     # boyundan bileklere gövdeyi saran gri-beyaz sargı turları, yüksek sargılı boğaz, bol haki şalvar, baldırdan bileğe sargı
    o = G.o; W_ = R(.80, .78, .74); G.alt(W_, R(.56, .52, .38), kol=1.95, pa=.45, bol=.040, sargi=W_); G.yaka(W_, W_ * .9, .08, .10, .20, flare=0)
    [G.serit_y(y_, W_ * .78, .004, ad="serit") for y_ in np.arange(G.belY - .02 * G.o, G.boyun + .02 * G.o, .022 * G.o)]; G.kol_sargi(W_, t0=.10, tur=20)

def ss_bosha_koromo(G):     # diz altına inen kül-kahve geniş cübbe (içi açık gri), boyna düşmüş kapüşon, çok geniş yen; altında beyaz gövde ve bol pantolon
    o = G.o; D = R(.30, .26, .22); et = G.diz - .08 * o; G.alt(B_, B_, kol=1.95, pa=.40, bol=.040, sargi=None)
    G.ust("cubbe", D, R(.62, .62, .62), (G.kalca - et) / o, "acik", kol=1.70, kol_gen=.090, gen=.080, ac=(.060, .090), bel=False, ucgen=7000); G.baslik_inik(D); G.sirt_pant_sil(et)

def ss_hyuga_maedare(G):    # kruvaze krem üst (bileğe geniş kollar), geniş koyu haki kuşak, kuşaktan diz altına ön ve arka haki önlük, krem bol pantolon
    o = G.o; Kr = R(.88, .84, .74); H = R(.36, .34, .24); G.alt(Kr, Kr, kol=1.80, pa=.40, bol=.040, sargi=None)
    G.ust("ust", Kr, Kr * .85, .06, "capraz", kol=1.90, kol_gen=.050, gen=.030, bel=True); G.kusak(H, aci=0, kat=3, uc=False)
    G.onluk_r(G.diz - .06 * o, .10, H); G.sirt_pelerin(H, G.diz - .06 * o, aci=.70, ac=.10, ust=G.belY)

def ss_raiko_ei(G):         # dik boğazlı fermuarlı kolsuz koyu zeytin üst, verev dört çizgili beyaz göğüslük, kalçada sarkan bez, uylukta çapraz beyaz bant, çizgili kaval
    o = G.o; Z = R(.24, .26, .18); G.alt(Z, Z, kol=0, pa=.40, bol=.012, sargi=None); G.ten_kol(0, 1.99); G.ust("ust", Z, Z * .7, .04, "dik", kol=0, gen=.010, dik=.060, bel=False)
    G.capraz_bant(B_, .040); G.kaval(R(.72, .14, .12), B_); G.kolluk(S_, 1.40, 1.92, ()); G.uyluk_bant("Right", .40, .020, B_); G.onluk_r(G.diz + .04 * o, .07, Z * 1.3)

def ss_shion_nagagi(G):     # önü açık dik yakalı kolsuz mor tunik (V'de file), yırtmaçlı ön-arka panel, file kollar, uyluk üstü siyah çorap
    o = G.o; M = R(.44, .24, .52); G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.file_gogus(); G.file_kol(S_, .05, 1.85); G.ten_bacak(G.diz + .15 * o, G.kalca)
    G.ust("tunik", M, M * .7, (G.kalca - (G.ay + .25 * o)) / o, "dik", kol=0, gen=.040, dik=.050, ac=(.040, .060), yirt=.80, bel=False)

def ss_akaeri_jaji(G):      # fermuarı açık siyah eşofman ceketi (pembe yaka içi ve şerit), siyah yakalı beyaz tişört, bol siyah pantolon, sağ uylukta sargı ve kılıf
    o = G.o; esof_k(G, S_, S_, R(.92, .40, .60), False, True); G.kol_serit(("ceket",), .45, R(.92, .40, .60))

def ss_tabi_manto(G):       # iki omzu örten baldıra inen dik yakalı lacivert pelerin, lila uzun kollu üst, koyu gri pantolon
    o = G.o; G.alt(R(.66, .56, .78), R(.28, .28, .30), kol=1.80, pa=.40, bol=.010, sargi=S_); G.ust("ust", R(.66, .56, .78), R(.50, .42, .60), .08, "dik", kol=1.80, gen=.010, dik=.020, bel=False)
    G.sirt_pelerin(LC, G.ay + .14 * o, aci=1.60, ac=.20); G.yaka(LC, LC * .85, .10, .30, .60, flare=.03)

def ss_makimono_tsukai(G):  # dik yakalı turuncu fermuarlı yelek, koyu mor üst ve pantolon, önde parşömenli gri önlük, baldırda siyah sargı
    o = G.o; P = R(.28, .20, .32); G.alt(P, P, kol=1.80, pa=.40, bol=.012, sargi=S_); G.ust("yelek", R(.95, .50, .12), R(.80, .40, .10), .02, "dik", kol=0, gen=.010, dik=.060, bel=False)
    G.onluk_r(G.diz + .04 * o, .10, R(.55, .55, .56))
    for dy in (.04, .10, .16):
        for a in (-12, 0, 12): G.dugme(a, G.kalca - dy * o, .010, R(.90, .86, .76), en=2.0)

def ss_kage_hoi(G):         # önü açık baldıra inen geniş kollu koyu cübbe, çıplak göğüs, kat kat sarılı teal kuşak, bilekte toplanan mor pantolon
    o = G.o; et = G.ay + .14 * o; G.ten_gogus(G.belY); G.alt(R(.9, .7, .6), R(.36, .24, .44), kol=0, pa=.30, bol=.040, sargi=None)
    G.ust("cubbe", R(.14, .13, .16), R(.10, .10, .12), (G.kalca - et) / o, "acik", kol=1.80, kol_gen=.070, gen=.080, ac=(.100, .120), bel=False, ucgen=7000); G.kusak(R(.12, .44, .46), aci=0, kat=4, uc=False); G.sirt_pant_sil(et)

def ss_gezgin_palto(G):     # dize inen dik yakalı kapalı gri palto, çapraz kılıç kayışı, gri pantolon
    o = G.o; A = R(.50, .50, .50); et = G.diz - .02 * o; G.alt(A * .8, A, kol=1.80, pa=.40, bol=.012, sargi=S_)
    G.ust("palto", A, A * .7, (G.kalca - et) / o, "dik", kol=1.82, kol_gen=.020, gen=.060, dik=.070, ac=(.004, .030), yirt=.30, bel=False, ucgen=7000); G.capraz_bant(R(.42, .28, .16), .020); G.sirt_pant_sil(et)

def ss_yelpaze_cocuk(G): o = G.o; P = R(.36, .24, .42); G.alt(P, P, kol=1.80, pa=.62, bol=.010, sargi=None); G.ust("yelek", R(.55, .55, .56), R(.40, .40, .42), .04, "dik", kol=0, gen=.010, dik=.040, bel=False); G.kusak(B_, aci=0, kat=2, uc=False); G.kolluk(P * .8, 1.10, 1.92, ())
def ss_yelpaze_yirtik(G): o = G.o; G.alt(LC, LC, kol=.50, pa=.30, bol=.030, sargi=None); G.ten_kol(.45, 1.99); G.ust("gomlek", R(.62, .64, .70), R(.50, .52, .58), .06, "dik", kol=.50, gen=.020, dik=.060, yirt=.40, bel=False); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())


PEM = R(.94, .66, .74); LAV = R(.74, .64, .86); MOR = R(.40, .22, .50); KRM = R(.90, .86, .74)

def ss_yelpaze_genc(G): o = G.o; G.alt(LC, B_, kol=.50, pa=.62, bol=.020, sargi=None); G.ten_kol(.45, 1.99); G.ust("gomlek", LC, LC * .8, .06, "dik", kol=.50, gen=.020, dik=.070, bel=False); G.kolluk(B_, 1.10, 1.92, ()); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())
def ss_mevsim(G):
    o = G.o; G.alt(PEM, PEM, kol=.50, pa=.62, bol=.040, sargi=None); G.cizgile(("pant",), B_, n=24, oran=.30); G.ten_kol(.45, 1.99); G.kemer(B_, .018)
    G.ust("haori", PEM * .95, R(.60, .85, .55), .10, "acik", kol=.60, kol_gen=.040, gen=.040, ac=(.070, .090), eri=R(.60, .85, .55), eri_en=.008, bel=False); G.kanji("食", on(G, 0, G.boyun - .14 * o), .018, R(.72, .14, .12), yuzey=G.yuzey_ad("ic"))
def ss_golge_genc(G): o = G.o; esof_k(G, R(.94, .88, .60), S_, None, False); G.kol_serit(("ceket",), .35, S_, .06)
def ss_golge_jonin(G):
    o = G.o; G.ten_gogus(G.belY + .08 * o); G.alt(R(.9, .7, .6), LC, kol=1.80, pa=.40, bol=.006, sargi=None); Y_ = R(.94, .86, .56)
    G.ust("ceket", Y_, Y_ * .8, (G.kalca - (G.diz + .02 * o)) / o, "dik", kol=1.80, gen=.040, dik=.050, ac=(.060, .300), bel=False); G.kolluk(R(.46, .32, .20), 1.80, 1.96, ())
def ss_demir_kum(G): o = G.o; et = G.ay + .04 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.0, sargi=None); G.ust("cubbe", S_, S_ * 1.4, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.070, gen=.080, dik=.080, ac=(.004, .030), bel=False, ucgen=7000); G.sirt_pant_sil(et)
def ss_yelpaze_kilic(G): o = G.o; G.alt(S_, LC, kol=.50, pa=.40, bol=.020, sargi=None); G.ten_kol(.45, 1.99); G.ust("tisort", S_, S_ * .8, .06, "dik", kol=.50, gen=.010, dik=.060, bel=False); G.capraz_bant(R(.46, .32, .20), .020); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())
def ss_yelpaze_zirh(G):
    o = G.o; LM = R(.62, .54, .70); G.alt(S_, LM, kol=1.80, pa=.40, bol=.030, sargi=None); G.zirh(R(.66, .14, .14), lam=0, kenar=R(.50, .10, .10)); G.halat(MOR, r=.016, kat=1)
    G.kalca_levha(S_, (-60, -20, 20, 60, 140, -140), .16, .06, lam=2, kenar=B_); G.kaval(S_)
def ss_okul_mor(G):
    o = G.o; G.alt(S_, MOR, kol=.50, pa=.95, bol=.0, sargi=S_); G.ten_bacak(G.diz + .12 * o, G.kalca)
    G.ust("elbise", LAV, B_, (G.kalca - (G.kalca - .12 * o)) / o, "capraz", kol=.50, kol_gen=.050, gen=.050, eri=B_, eri_en=.020, bel=True); G.kusak(MOR, aci=0, kat=2, uc=False); G.kolluk(S_, .60, 1.92, ()); G.atki(MOR, .012, ((1, .08, 0),))
def ss_mor_genin(G):
    o = G.o; G.alt(S_, LC, kol=0, pa=.62, bol=.010, sargi=None, kilif=True); G.ten_kol(0, 1.99); G.ust("ust", LAV, B_, .04, "dik", kol=0, gen=.010, dik=.050, eri=B_, eri_en=.004, bel=False)
    G.cizgi(np.full(30, 0.0), np.linspace(G.boyun + .04 * o, G.kalca, 30), B_, .004, .0024, "fermuar"); G.kolluk(S_, 1.10, 1.92, ())
def gosterisli(G, ceket, astar, pant, eld):
    o = G.o; G.alt(pant, pant, kol=1.80, pa=.40, bol=.0, sargi=None); G.ust("ceket", ceket, astar, (G.kalca - (G.diz - .04 * o)) / o, "dik", kol=1.82, gen=.050, dik=.070, ac=(.004, .220), eri=astar, eri_en=.006, bel=False)
    G.kolluk(eld, 1.80, 1.96, ())
def ss_gosterisli(G): gosterisli(G, S_, LAV, S_, LC)
def ss_gosterisli_hava(G): gosterisli(G, B_, R(.95, .82, .40), B_, R(.46, .32, .20)); G.kol_renk("ceket", B_, R(.46, .32, .20))
def ss_gosterisli_bahar(G): gosterisli(G, R(.20, .50, .26), R(.95, .82, .30), B_, B_); G.kol_renk("ceket", R(.20, .50, .26), B_); G.kemer(R(.95, .82, .30), .020)
def tatli(G, ic, kazak, pant, desen=None):
    o = G.o; G.alt(ic, pant, kol=0, pa=.40, bol=.0, sargi=None); G.ust("ust", ic, ic * .8, .02, "dik", kol=0, gen=.010, dik=.040, bel=False)
    G.ust("kazak", kazak, kazak * .8, -.06, "dik", kol=1.80, kol_gen=.050, gen=.030, dik=.0, bel=False)
    if desen: desen(G)
def ss_tatli(G): tatli(G, LAV, KRM, LC)
def ss_tatli_baklava(G): tatli(G, KRM, R(.72, .14, .14), R(.42, .28, .18), lambda G: [G.desen(on(G, a, G.boyun - .12 * G.o), .030, lambda u, w: np.abs(u) + np.abs(w) - 1, KRM, ad="desen") for a in (-30, 30, 150, -150)])
def ss_tatli_kultur(G): tatli(G, B_, LC, LC * 1.2, lambda G: G.serit_y(G.belY - .02 * G.o, B_, .012, ad="serit"))
def ss_kuyruklu_beyaz(G): o = G.o; G.alt(B_, B_, kol=1.80, pa=.40, bol=.040, sargi=None); G.ust("ust", B_, S_, .10, "dik", kol=1.80, kol_gen=.040, gen=.040, dik=.020, eri=S_, eri_en=.004, bel=False); G.capraz_bant(R(.30, .50, .80), .050)
def ss_flut(G):
    o = G.o; G.alt(S_, S_, kol=.50, pa=.95, bol=.0, sargi=B_); G.ten_kol(.45, 1.99); G.ten_bacak(G.ay + .30 * (G.diz - G.ay), G.kalca - .08 * o)
    G.ust("tunik", PEM, PEM * .8, (G.kalca - (G.kalca - .14 * o)) / o + .14, "dik", kol=.50, gen=.030, dik=.020, bel=True); G.halat(MOR, r=.016, fiyonk=True); G.kolluk(S_, 1.10, 1.92, ()); G.desen(on(G, 0, G.boyun - .12 * o), .030, daire(0, 0, 1.0), B_, ad="desen")
def ss_ruzgar_kimono(G): o = G.o; G.alt(S_, S_, kol=0, pa=.80, bol=.0, sargi=None); G.ten_bacak(G.diz + .10 * o, G.kalca - .05 * o); G.ust("kimono", LC, LC * .8, (G.kalca - (G.kalca - .16 * o)) / o + .16, "capraz", kol=1.60, kol_gen=.070, gen=.050, bel=True); G.kusak(R(.30, .30, .34), aci=180, kat=3); G.halat(PEM, r=.005)
def ss_ruzgar_elbise(G):
    o = G.o; G.alt(S_, S_, kol=.50, pa=.95, bol=.0, sargi=None); G.file_kol(S_, .05, .50); G.file_bacak(S_, .40, .95); G.ten_bacak(G.diz, G.kalca)
    G.ust("elbise", R(.30, .16, .38), R(.20, .10, .26), (G.kalca - (G.kalca - .14 * o)) / o, "capraz", kol=0, gen=.040, bel=False); G.kusak(LAV, aci=0, kat=3, uc=False); G.kese(R(.30, .16, .38), 80, 1.0)
def ruzgar_z(G, etek, uz):
    o = G.o; G.alt(LAV, LAV * .8, kol=1.80, pa=.95, bol=.0, sargi=None); G.ust("etek", etek, etek * .8, (G.kalca - uz) / o, "dik", kol=0, gen=.060, dik=0, bel=False)
    G.zirh(R(.60, .60, .62), lam=3, kenar=R(.40, .40, .42)); G.kusak(R(.70, .14, .14), aci=0, kat=2)
def ss_ruzgar_elbise2(G): ruzgar_z(G, LC, G.kalca - .16 * G.o)
def ss_ruzgar_zirh(G): ruzgar_z(G, MOR, G.diz); G.kolluk(LC, 1.80, 1.96, ())
def ss_ruzgar_genc(G): o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.file_gogus(); G.ten_bacak(G.diz, G.kalca - .05 * o); G.ust("tunik", PEM, PEM * .8, (G.kalca - (G.diz + .06 * o)) / o, "capraz", kol=1.80, gen=.040, bel=True); G.kusak(R(.70, .14, .14), aci=0, kat=2)
def ss_silah_ustasi(G):
    o = G.o; G.alt(B_, R(.98, .76, .66), kol=1.70, pa=.40, bol=.040, sargi=None); G.ust("ust", B_, R(.72, .14, .14), .08, "dik", kol=1.70, gen=.020, dik=.040, eri=R(.72, .14, .14), eri_en=.006, bel=False); G.manset(R(.72, .14, .14), 1.65, .040)
    for y_ in np.linspace(G.boyun - .04 * o, G.belY, 4): G.cizgi(np.linspace(-8, 8, 6), np.full(6, y_), R(.72, .14, .14), .005, .0026, "dugme")
def ss_turuncu_maske(G):
    o = G.o; G.alt(R(.40, .22, .50), LC, kol=1.80, pa=.40, bol=.030, sargi=B_); G.ust("ceket", LC, LC * .7, .10, "capraz", kol=1.05, kol_gen=.030, gen=.030, bel=True); G.kusak(R(.26, .16, .30), aci=0, kat=3, uc=False)
    G.atki(R(.18, .32, .22), .036, ()); G.kolluk(R(.50, .50, .52), 1.80, 1.96, ())
def ss_su_zirh(G): o = G.o; G.alt(LC, LC, kol=1.50, pa=.62, bol=.010, sargi=None); G.zirh(R(.30, .48, .80), lam=2, kenar=R(.20, .32, .56)); G.omuzluk(R(.30, .48, .80), kat=2); G.atki(R(.86, .84, .80), .030, ())
def ss_ay_cubbe(G):
    o = G.o; Z = R(.86, .86, .76); et = G.ay + .04 * o; G.ten_gogus(G.belY + .06 * o); G.alt(R(.9, .7, .6), B_, kol=0, pa=.40, bol=.010, sargi=None)
    G.ust("cubbe", Z, Z * .85, (G.kalca - et) / o, "acik", kol=1.70, kol_gen=.050, gen=.080, ac=(.090, .110), bel=False, ucgen=7000); G.capraz_bant(R(.56, .52, .36), .036); G.kolluk(S_, 1.70, 1.96, ())
    for a in np.linspace(-60, 60, 9): G.desen(on(G, a, G.boyun + .01 * o), .010, TO_, S_, ad="desen", bol=1, yuzey=(G.T.v, G.T.f))
    G.sirt_pant_sil(et)
def antrenman(G, alt_r, iç_yaka, etek=False):
    o = G.o; G.ust("gi", B_, iç_yaka, .08, "capraz", kol=.70, kol_gen=.060, gen=.030, eri=iç_yaka, eri_en=.008, bel=True); G.capraz_bant(R(.95, .82, .30), .014); G.capraz_bant(R(.95, .82, .30), .014, ters=True)
def ss_antrenman(G): o = G.o; G.alt(B_, R(.30, .46, .76), kol=0, hak=.060); G.ten_kol(.65, 1.99); antrenman(G, None, R(.60, .80, .92)); G.serit_y(G.ay + .06 * o, B_, .012, ad="serit")
def ss_antrenman_geishun(G):
    o = G.o; G.alt(B_, B_, kol=0, pa=.85, bol=.0, sargi=None); G.ten_kol(.65, 1.99); G.ten_bacak(G.diz + .05 * o, G.kalca); antrenman(G, None, R(.72, .14, .14))
    G.ust("etek", R(.72, .14, .14), B_, (G.kalca - (G.diz + .06 * o)) / o, "dik", kol=0, gen=.070, dik=0, eri=B_, eri_en=.010, bel=False); G.halat(R(.72, .14, .14), r=.006, fiyonk=True)
def ss_naginata(G):
    o = G.o; G.alt(B_, PEM, kol=0, pa=.30, bol=.050, sargi=None); G.ust("kimono", B_, R(.72, .14, .14), .08, "capraz", kol=.70, kol_gen=.060, gen=.030, eri=R(.72, .14, .14), eri_en=.008, bel=True)
    G.halat(PEM * .9, r=.012, fiyonk=True); G.kolluk(S_, .70, 1.92, ())
def ss_kumarbaz(G):
    o = G.o; et = G.diz - .02 * o; G.alt(R(.70, .70, .72), LC, kol=1.70, pa=.40, bol=.012, sargi=None); G.ust("kimono", R(.70, .70, .72), S_, .06, "capraz", kol=1.70, gen=.020, eri=S_, eri_en=.010, bel=True); G.kusak(LC, aci=0, kat=3, uc=False)
    G.ust("haori", R(.26, .50, .30), R(.20, .40, .24), (G.kalca - et) / o, "acik", kol=1.70, kol_gen=.050, gen=.060, ac=(.080, .110), bel=False, ucgen=7000); G.sirt_pant_sil(et)
def ss_kedi(G):
    o = G.o; G.alt(S_, R(.56, .52, .38), kol=0, pa=.62, bol=.040, sargi=R(.46, .32, .20), kilif=True); G.file_bacak(S_, .05, .40); G.ten_kol(0, 1.99); G.ust("ust", R(.62, .84, .56), R(.50, .70, .44), .02, "dik", kol=0, gen=.010, dik=.050, bel=False)
    G.kemer(MOR, .020); G.kolluk(R(.50, .50, .52), 1.70, 1.96, ())
def hirka(G, ic, hirka_r, pant, desen=None):
    o = G.o; G.alt(ic, pant, kol=.50, pa=.62, bol=.030, sargi=None); G.ust("hirka", hirka_r, hirka_r * .8, .06, "acik", kol=1.80, kol_gen=.050, gen=.040, ac=(.080, .090), bel=False); G.manset(hirka_r * .85, 1.80, .030)
    if desen: desen(G)
def ss_harika(G): hirka(G, R(.30, .50, .80), R(.56, .56, .58), S_)
def ss_harika_yildiz(G): hirka(G, B_, S_, R(.30, .50, .80), lambda G: G.desen(on(G, 0, G.belY + .06 * G.o), .030, yildiz_sdf, S_, ad="desen", yuzey=G.yuzey_ad("ic")))
def genclik(G, renk, pant, kol_r=None, desen=None):
    o = G.o; G.alt(renk, pant, kol=1.80, pa=.30, bol=.040, sargi=None); kapusonlu(G, renk, kol_r, .10)
    if desen: desen(G)
def ss_genclik(G): genclik(G, S_, B_, desen=lambda G: G.manset(R(.94, .50, .66), 1.86, .020))
def ss_genclik_ruh(G): genclik(G, B_, LC, R(.72, .14, .14), lambda G: G.desen(sirt(G, G.boyun - .18 * G.o), .050, daire(0, 0, 1.0), R(.95, .55, .15), ad="desen"))
def ss_genclik_ayi(G): genclik(G, R(.66, .80, .92), B_, desen=lambda G: G.desen(on(G, 0, G.belY + .06 * G.o), .040, birlesim(daire(0, 0, .7), daire(-.6, .6, .3), daire(.6, .6, .3)), R(.50, .36, .24), ad="desen"))
def ss_genclik_kedi(G): genclik(G, R(.30, .56, .30), R(.40, .40, .42), desen=lambda G: G.serit_y(G.belY + .04 * G.o, B_, .012, ad="serit"))
def ss_iblis(G):
    o = G.o; G.alt(S_, S_, kol=0, pa=.40, bol=.040, sargi=R(.66, .80, .90)); G.ten_kol(0, 1.99); G.ust("ust", S_, S_ * .8, .06, "dik", kol=0, gen=.020, dik=.0, bel=False)
    G.atki(B_, .024, ((1, .30, 0),)); G.kolluk(R(.66, .80, .90), .90, 1.90, ())
def ss_inuzuka_ceket(G):
    o = G.o; G.alt(S_, S_, kol=0, pa=.62, bol=.012, sargi=None, kilif=True); G.ust("ceket", S_, S_ * 1.4, .04, "capraz", kol=1.82, kol_gen=.010, gen=.020, eri=S_ * 1.4, eri_en=.020, bel=False)
    G.kemer(R(.50, .50, .52), .036); G.cizgi(np.linspace(-30, 20, 30), np.linspace(G.boyun - .02 * o, G.belY, 30), R(.70, .70, .72), .004, .0024, "fermuar")
def kum_st(G, tunik, atki, kayis, pant):
    o = G.o; G.alt(tunik, pant, kol=0, pa=.40, bol=.040, sargi=None); G.ten_kol(0, 1.99); G.ust("tunik", tunik, tunik * .8, .16, "dik", kol=0, gen=.030, dik=.010, bel=False)
    G.atki(atki, .030, ()); G.capraz_bant(kayis, .020); G.kemer(R(.50, .50, .52), .036); G.kolluk(R(.40, .32, .22), 1.0, 1.92, ())
def ss_kum_striker(G): kum_st(G, R(.94, .88, .60), B_, R(.42, .28, .18), R(.46, .32, .20))
def ss_kum_striker_balon(G): kum_st(G, R(.30, .50, .82), LC, B_, LC)
def ss_kum_striker_kabile(G): kum_st(G, MOR, S_, R(.95, .82, .30), S_)
def ss_kegawa_koto(G):
    o = G.o; Kr = R(.90, .86, .74); G.alt(Kr, R(.38, .40, .48), kol=1.80, pa=.62, bol=.020, sargi=None)
    G.ust("ceket", Kr, B_, (G.kalca - (G.kalca - .14 * o)) / o + .14, "dik", kol=1.82, kol_gen=.040, gen=.050, dik=.050, ac=(.004, .030), eri=B_, eri_en=.030, bel=False); G.kol_serit(("ceket",), .30, R(.72, .14, .14), .06); G.kol_serit(("ceket",), .30, R(.95, .80, .30), .035)
def ss_shoku_haori(G):
    o = G.o; G.alt(B_, R(.46, .32, .20), kol=.50, pa=.62, bol=.020, sargi=B_); G.ten_kol(.45, 1.99); G.kol_sargi(t0=1.10, tur=6, yanlar=("Right",))
    G.ust("haori", R(.26, .52, .26), R(.20, .40, .20), (G.kalca - (G.kalca - .12 * o)) / o + .12, "acik", kol=.55, kol_gen=.040, gen=.050, ac=(.080, .100), bel=False)
    G.kanji("食", on(G, 0, G.boyun - .14 * o), .018, R(.72, .14, .12), yuzey=G.yuzey_ad("ic")); G.atki(B_, .018, ((-1, .45, 0), (1, .45, 0)))


def ss_takaeri_koto(G):
    o = G.o; A = R(.64, .68, .62); G.alt(A * .8, R(.42, .30, .20), kol=1.80, pa=.62, bol=.020, sargi=None); None
    G.ust("palto", A, A * .75, (G.kalca - (G.kalca - .16 * o)) / o + .16, "dik", kol=1.95, kol_gen=.040, gen=.050, dik=.060, ac=(.004, .030), bel=False); G.yaka(A, A * .85, .15, .10, .22, flare=.02)
    G.cizgi(np.full(30, 4.0), np.linspace(G.boyun + .06 * o, G.kalca - .12 * o, 30), A * .6, .010, .0026, "fermuar"); G.cep(55, G.kalca + .02 * o, .05, .05, A * .9); G.cep(-55, G.kalca + .02 * o, .05, .05, A * .9)
def ss_momo_tofuku(G):
    o = G.o; P = R(.94, .66, .72); G.alt(P, R(.12, .30, .34), kol=0, pa=.30, bol=.040, sargi=None); G.ten_kol(0, 1.99); G.ust("ust", P, R(.72, .14, .14), .12, "dik", kol=0, gen=.020, dik=.040, eri=R(.72, .14, .14), eri_en=.006, bel=False)
    G.cizgi(np.linspace(0, -60, 20), np.linspace(G.boyun, G.boyun - .14 * o, 20), R(.72, .14, .14), .012, .0026, "serit"); G.kese(R(.86, .80, .64), 180, 1.2)
def ss_hai_paka(G):
    o = G.o; A = R(.52, .52, .54); G.alt(A, R(.30, .30, .32), kol=1.80, pa=.62, bol=.020, sargi=None); kapusonlu(G, A, boy=.10, ac=None); G.manset(R(.14, .13, .14), 1.80, .040, tuy=.02); G.serit_y(G.kalca - .08 * o, A * .8, .020, ad="serit")
def ss_kuro_kugutsu_ko(G): o = G.o; G.alt(S_, S_, kol=1.95, pa=.30, bol=.006, sargi=R(.50, .50, .52)); G.yaka(S_, S_ * .85, .07, .12, .30, flare=.0); G.kemer(R(.30, .30, .32), .012); G.uyluk_bant("Right", .35, .016, R(.50, .50, .52)); G.uyluk_bant("Right", .50, .016, R(.50, .50, .52))
def ss_kon_kosode(G):
    o = G.o; G.alt(LC, R(.30, .26, .34), kol=0, pa=.40, bol=.040, sargi=B_); G.ust("kosode", LC, S_, (G.kalca - (G.kalca - .16 * o)) / o + .16, "capraz", kol=1.80, kol_gen=.050, gen=.040, eri=S_, eri_en=.012, yirt=.4, bel=True)
    G.kusak(R(.42, .28, .18), aci=0, kat=2, uc=False); G.halat(R(.80, .74, .60), r=.006)
def ss_kanazuchi_maedare(G):
    o = G.o; G.alt(R(.36, .22, .44), S_, kol=1.80, pa=.40, bol=.012, sargi=R(.50, .50, .52)); G.atki(B_, .034, ()); G.onluk_r(G.diz - .06 * o, .10, R(.52, .52, .54))
    G.kolluk(R(.50, .50, .52), 1.10, 1.92, ()); G.cizgile(("kolluk",), R(.36, .36, .38), kol_n=8)
def ss_shima_haori(G):
    o = G.o; Bj = R(.84, .78, .64); et = G.diz - .02 * o; G.alt(B_, S_, kol=1.80, pa=.40, bol=.010, sargi=R(.50, .50, .52)); G.yaka(B_, B_ * .9, .07, .12, .30, flare=0)
    G.ust("haori", Bj, Bj * .8, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.050, gen=.060, dik=.0, ac=(.004, .200), bel=False, ucgen=7000); G.cizgile(("haori",), Bj * .75, n=46, oran=.12); G.sirt_pant_sil(et)
def ss_kuro_sodenashi(G): o = G.o; G.alt(S_, S_, kol=0, pa=.40, bol=.012, sargi=R(.50, .50, .52)); G.ten_kol(0, 1.99); G.ust("ust", S_, S_ * .8, .06, "dik", kol=0, gen=.010, dik=.050, bel=False); G.atki(B_, .020, ()); G.kolluk(R(.50, .50, .52), 1.10, 1.92, ())
def ss_shiro_daikoto(G):
    o = G.o; et = G.diz - .02 * o; G.alt(S_, R(.30, .30, .32), kol=.55, pa=.30, bol=.040, sargi=B_); G.cizgile(("pant",), R(.40, .40, .42), n=30, oran=.12)
    G.ust("palto", B_, B_ * .85, (G.kalca - et) / o, "acik", kol=.80, kol_gen=.050, gen=.080, ac=(.040, .080), bel=False, ucgen=7000); G.atki(KRM, .036, ()); G.ten_kol(.75, 1.99); G.kolluk(R(.50, .50, .52), 1.10, 1.92, ()); G.sirt_pant_sil(et)
def ss_midori_hanten(G):
    o = G.o; G.alt(R(.86, .82, .86), R(.30, .32, .20), kol=1.80, pa=.40, bol=.040, sargi=B_); G.cizgile(("ic",), MOR, n=30, oran=.25)
    G.ust("ceket", R(.20, .50, .26), R(.14, .36, .18), .02, "dik", kol=1.80, kol_gen=.020, gen=.030, dik=.050, ac=(.060, .080), bel=False)
def ss_akanawa_munaate(G): o = G.o; A = R(.26, .26, .28); G.alt(A, A, kol=1.80, pa=.30, bol=.030, sargi=B_); G.zirh(R(.66, .66, .68), lam=0, kenar=R(.50, .50, .52)); G.halat(R(.72, .14, .14), r=.008, y=G.boyun - .02 * o)
def ss_fuji_zukin(G): o = G.o; G.alt(R(.42, .10, .16), R(.42, .10, .16), kol=1.80, pa=.40, bol=.0, sargi=B_); kapusonlu(G, LAV, boy=.06, ac=(.050, .080))
def ss_naname_munaate(G):
    o = G.o; A = R(.26, .26, .28); G.alt(A, KRM, kol=.50, pa=.40, bol=.040, sargi=None); G.ten_kol(.45, 1.99); G.kol_sargi(t0=1.10, tur=7); G.zirh(R(.66, .66, .68), lam=0, kenar=R(.50, .50, .52))
    G.ust("bez", R(.20, .20, .22), R(.14, .14, .16), (G.kalca - (G.diz + .02 * o)) / o, "capraz", kol=0, gen=.050, ac=(.10, .20), bel=False)
def ss_uzu_haori(G):
    o = G.o; Z = R(.36, .40, .22); et = G.ay + .14 * o; G.alt(B_, S_, kol=1.70, pa=.40, bol=.040, sargi=S_); G.ust("kimono", B_, B_ * .85, .06, "capraz", kol=1.70, gen=.020, bel=True); G.kusak(LC, aci=0, kat=3, uc=False)
    G.ust("haori", Z, Z * .75, (G.kalca - et) / o, "acik", kol=1.75, kol_gen=.050, gen=.060, ac=(.080, .110), bel=False, ucgen=7000); G.sirt_pant_sil(et)
    for a in range(-160, 180, 40): G.desen(on(G, a, et + .06 * o), .030, sarmal_sdf, B_, ad="desen")
def ss_kuro_akamaki(G): o = G.o; esof_k(G, S_, S_, S_, False); G.kusak(R(.72, .14, .14), aci=0, kat=3, uc=False); G.atki(R(.72, .14, .14), .022, ((-1, .50, 0),))
def ss_kochu_paka(G):
    o = G.o; Bj = R(.80, .74, .58); G.alt(Bj, R(.36, .38, .24), kol=1.80, pa=.40, bol=.040, sargi=B_, kilif=True)
    G.ust("parka", Bj, MOR, (G.kalca - (G.kalca - .14 * o)) / o + .14, "dik", kol=1.82, kol_gen=.030, gen=.050, dik=.080, ac=(.004, .030), eri=MOR, eri_en=.018, bel=False); G.capraz_bant(R(.46, .32, .20), .020)
def ss_hai_jaketto(G): o = G.o; G.alt(S_, R(.66, .62, .84), kol=1.80, pa=.95, bol=.0, sargi=None, kilif=True); G.yaka(S_, S_, .07, .12, .30, flare=0); G.ust("ceket", R(.30, .30, .32), R(.22, .22, .24), .06, "dik", kol=1.80, gen=.030, dik=.030, ac=(.080, .090), bel=False); G.kemer(MOR, .018)
def ss_fuji_hansode(G): o = G.o; G.alt(S_, R(.50, .50, .52), kol=1.80, pa=.62, bol=.020, sargi=None); G.ust("gomlek", LAV, LAV * .8, .08, "dik", kol=.55, gen=.020, dik=.040, ac=(.004, .030), bel=False); G.capraz_bant(R(.46, .32, .20), .018); G.kese(R(.46, .32, .20), -60, 1.3)
def ss_sumire_koshimaki(G):
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.ust("ceket", MOR, MOR * .8, -.14, "dik", kol=1.80, gen=.010, dik=.030, ac=(.040, .060), bel=False)
    G.ust("etek", MOR * 1.1, R(.50, .50, .52), (G.kalca - (G.ay + .06 * o)) / o, "acik", kol=0, gen=.070, ac=(.10, .30), bel=False); G.capraz_bant(R(.72, .14, .14), .014)
def ss_aburame_naga(G):
    o = G.o; Y_ = R(.30, .58, .30); et = G.ay + .14 * o; G.alt(R(.42, .10, .16), R(.42, .10, .16), kol=1.70, pa=.40, bol=.0, sargi=None)
    G.ust("palto", Y_, Y_ * .7, (G.kalca - et) / o, "dik", kol=1.82, kol_gen=.030, gen=.060, dik=.090, ac=(.004, .030), bel=False, ucgen=7000); G.yaka(Y_, Y_ * .85, .09, .10, .25, flare=.02); G.kemer(S_ * 2, .044); G.sirt_pant_sil(et)
def ss_murasaki_tare(G):
    o = G.o; G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=None); G.file_kol(S_, .05, 1.85); G.ust("ust", MOR, MOR * .8, .02, "dik", kol=0, gen=.010, dik=.050, bel=False)
    G.onluk_r(G.ay + .20 * o, .10, MOR * .9); G.kolluk(S_, 1.30, 1.92, ())
def ss_kon_hakama(G):
    o = G.o; G.alt(R(.30, .30, .32), R(.44, .44, .46), kol=1.70, hak=.050); G.cizgile(("hakama",), R(.34, .34, .36), n=24, oran=.12); G.ust("kimono", R(.30, .30, .32), S_, .06, "capraz", kol=1.70, gen=.020, bel=True); G.kusak(KRM, aci=0, kat=2, uc=False)
    G.ust("haori", LC, LC * .75, (G.kalca - (G.kalca - .16 * o)) / o + .16, "acik", kol=1.75, kol_gen=.050, gen=.050, ac=(.080, .110), bel=False); G.halat(B_, r=.006, fiyonk=True)
    G.uchiha(on(G, 30, G.boyun - .10 * o), .025, yuzey=G.kumas())
def ss_ao_choshan(G):
    o = G.o; P = R(.12, .36, .40); et = G.ay + .14 * o; G.alt(S_, S_, kol=1.70, pa=.40, bol=.010, sargi=None)
    G.ust("choshan", P, S_, (G.kalca - et) / o, "dik", kol=1.82, kol_gen=.020, gen=.060, dik=.040, ac=(.004, .030), yirt=.45, eri=S_, eri_en=.006, bel=False, ucgen=7000)
    G.cizgi(np.linspace(0, -55, 20), np.linspace(G.boyun, G.boyun - .14 * o, 20), S_, .006, .0024, "serit"); G.manset(S_, 1.80, .025); G.sirt_pant_sil(et)
def ss_kon_osode(G):
    o = G.o; et = G.diz - .02 * o; G.alt(R(.30, .24, .34), R(.30, .24, .34), kol=1.70, pa=.40, bol=.030, sargi=B_)
    G.ust("cubbe", LC, LC * .75, (G.kalca - et) / o, "dik", kol=1.80, kol_gen=.080, gen=.060, dik=.090, ac=(.004, .030), bel=True, ucgen=7000); G.kusak(R(.50, .50, .52), aci=0, kat=3, uc=False); G.halat(R(.30, .50, .80), r=.008); G.sirt_pant_sil(et)
def ss_murasaki_kaji(G): o = G.o; G.alt(S_, R(.36, .38, .22), kol=.50, pa=.40, bol=.030, sargi=None); G.ten_kol(.45, 1.99); G.ust("ceket", R(.30, .16, .36), R(.22, .12, .28), .06, "dik", kol=.55, kol_gen=.030, gen=.030, dik=.060, ac=(.080, .090), bel=False)
def ss_fuji_obi(G): o = G.o; G.alt(S_, LC, kol=0, pa=.62, bol=.010, sargi=B_, kilif=True); G.ten_kol(0, 1.99); G.ust("ust", MOR, MOR * .8, .02, "dik", kol=0, gen=.010, dik=.050, bel=False); G.kusak(LAV, aci=180, kat=3); G.kolluk(LC, 1.10, 1.92, ())
def ss_hai_kunoichi(G):
    o = G.o; G.alt(S_, S_, kol=.50, pa=.95, bol=.0, sargi=None); G.ten_kol(.45, 1.99); G.ten_bacak(G.diz + .12 * o, G.kalca - .08 * o); G.ust("ust", R(.76, .64, .68), R(.60, .50, .54), .02, "dik", kol=.50, gen=.010, dik=.050, bel=False)
    G.kusak(R(.50, .50, .52), aci=0, kat=2, uc=False); G.ust("etek", LC, LC * .8, (G.kalca - (G.kalca - .16 * o)) / o, "dik", kol=0, gen=.050, dik=0, yirt=.6, bel=False); G.kolluk(R(.50, .50, .52), 1.10, 1.92, ())
def ss_sumire_seifuku(G): ss_okul_mor(G)
def ss_lila_kapusonlu(G): o = G.o; G.alt(B_, R(.56, .52, .38), kol=1.80, pa=.88, bol=.030, sargi=R(.30, .30, .32)); G.ten_bacak(G.diz + .04 * o, G.kalca - .12 * o); kapusonlu(G, LAV, boy=.06); G.kol_renk("ceket", LAV, LAV)
def ss_kiiro_kegawa(G):
    o = G.o; G.alt(S_, B_, kol=1.80, pa=.88, bol=.020, sargi=PEM); G.ten_bacak(G.diz + .04 * o, G.kalca - .12 * o); kapusonlu(G, R(.95, .82, .30), boy=.10, ac=(.060, .080)); G.kese(R(.46, .32, .20), 70, 1.0)
def ss_midori_dogubukuro(G):
    o = G.o; P = R(.28, .20, .32); G.alt(P, P, kol=1.80, pa=.40, bol=.012, sargi=None); G.ust("yelek", R(.95, .50, .12), R(.80, .40, .10), .02, "dik", kol=0, gen=.010, dik=.080, bel=False)
    G.capraz_bant(R(.46, .32, .20), .020); G.onluk_r(G.diz + .06 * o, .10, R(.82, .74, .58)); G.kolluk(S_, 1.0, 1.96, ())
def ss_kuro_udewa(G): o = G.o; G.alt(S_, R(.95, .50, .12), kol=1.80, pa=.62, bol=.020, sargi=None); G.ust("ceket", S_, S_ * 1.4, (G.kalca - (G.kalca - .14 * o)) / o + .14, "dik", kol=1.80, gen=.030, dik=.060, ac=(.004, .030), bel=False); G.kol_serit(("ceket",), .35, R(.72, .14, .14), .07); G.manset(R(.50, .50, .52), 1.78, .030)
def ss_uchiha_tabibito(G): o = G.o; G.alt(R(.50, .50, .52), R(.28, .28, .30), kol=1.80, pa=.62, bol=.020, sargi=LC); G.yaka(R(.50, .50, .52), R(.40, .40, .42), .09, .12, .30, flare=0); G.ust("yelek", R(.80, .78, .90), R(.64, .62, .74), .04, "capraz", kol=0, gen=.010, bel=False); G.uchiha(sirt(G, G.boyun - .17 * o), .060, yuzey=G.kumas())
def ss_cha_kunoichi(G):
    o = G.o; D = R(.42, .28, .18); G.alt(S_, S_, kol=0, pa=.95, bol=.0, sargi=D, kilif=True); G.file_gogus(); G.ten_kol(0, 1.99); G.kol_sargi(t0=.90, tur=10); G.ten_bacak(G.diz + .12 * o, G.kalca - .08 * o)
    G.ust("ust", D, B_, -.08, "dik", kol=0, gen=.010, dik=.030, bel=False); G.kalca_levha(D, (-60, -20, 20, 60, 120, 180, -120), .12, .05, lam=1, kenar=D * .7)
def ss_midori_hirosode(G): o = G.o; Y_ = R(.14, .32, .20); G.alt(S_, S_, kol=0, pa=.90, bol=.0, sargi=LC); G.ten_bacak(G.diz + .10 * o, G.kalca); G.ust("kimono", Y_, Y_ * .7, (G.kalca - (G.kalca - .16 * o)) / o + .14, "capraz", kol=1.50, kol_gen=.100, gen=.040, bel=True); G.kemer(R(.46, .32, .20), .020); G.kemer(R(.46, .32, .20), .020, -.05)
def ss_aka_kappa(G): ss_shiro_zukin(G, kol=True)
def ss_taka_kosode(G):
    o = G.o; G.ten_gogus(G.belY + .02 * o); G.alt(R(.9, .7, .6), S_, kol=0, pa=.40, bol=.040, sargi=S_); G.ust("kosode", B_, B_ * .85, .06, "capraz", kol=1.00, kol_gen=.050, gen=.030, vy=1.00, bel=False)
    G.ust("ortu", LC, LC * .7, (G.kalca - (G.diz + .02 * o)) / o, "acik", kol=0, gen=.070, ac=(.10, .20), bel=False); G.halat(MOR, r=.018, kat=1, fiyonk=True); G.ten_kol(.95, 1.99)


TEN2 = dict(ss_golge_genc=(1.82, 1.99), ss_turuncu_maske=(1.05, 1.80), ss_kegawa_koto=(1.82, 1.99), ss_midori_furisode=(1.90, 1.99), ss_indra_koromo=(1.66, 1.99), ss_kinrin_yoroi=(0, .30), ss_yaz=(.45, 1.99), ss_ates_pelerin=(.45, 1.99), ss_goksel_beyaz=(1.66, 1.99), ss_karga_tunik=(.50, 1.99), ss_kumo_genin=(0, 1.99), ss_hime_hakama=(1.40, 1.99), ss_buz_kimono2=(1.38, 1.99), ss_buz_kimono=(.65, 1.99), ss_kok_reisi=(1.40, 1.99), ss_gunesi=(.65, 1.99), ss_yirminci=(.65, 1.99), ss_kutlama=(1.40, 1.99), ss_alti_yol=(1.72, 1.99))

if __name__ == "__main__":
    ad, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn(ad, g); globals()[ad](G)
    if ad in TEN2: G.ten_kol(*TEN2[ad])
    G.yaz(ad, "ozgun"); print("BITTI", ad, g)
