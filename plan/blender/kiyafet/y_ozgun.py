"""Kendi tasarımımız olan oyuncu kıyafetleri SIFIRDAN: tasarım oyundaki hâliyle aynı (liste/oz_sira.txt, kiyas/eski_*.jpg), işçilik Hai Jaketto.
python y_ozgun.py <set> <m|f>  → _tmp/kiyafet_bl/ozgun/<set>_<g>.bin   sonra oz_bitir.py (boya bölgesi, gölge) + ayak_bak.py (ayakkabı)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ozgun2 import *
from y_ozgun_b import *
import y_ozgun_b as B_, y_detay as DT


def set_taki(G):            # deniz mavisi tunik, açık turkuaz yaka, lacivert içlik ve kuşak, çapraz deri kayış
    G.alt(R(.12, .21, .33), R(.35, .43, .47), kol=1.70, bol=.008); G.ust("tunik", R(.21, .49, .50), R(.45, .70, .69), .17, kol=.72, kol_gen=.030, gen=.034, eri=R(.45, .70, .69), eri_en=.020, yirt=.11, biye_en=.0055)
    G.kusak(R(.12, .20, .31), aci=-30, kat=3); G.capraz_bant(R(.17, .27, .47), .012, kal=.0040); G.capraz_bant(R(.32, .20, .14), .024, toka=True); G.kol_sargi(t0=1.62, tur=4); G.ten_kol(1.55, 1.99)

def set_kusa(G):            # ot yeşili uzun yelek tunik, kürk yaka, mor kuşak, file örgülü kol ve baldır
    G.alt(R(.19, .26, .16), R(.17, .23, .14), kol=1.70, pa=.36, bol=.004); G.file_kol(R(.06, .07, .05), 1.02, 1.62); G.file_bacak(R(.06, .07, .05), .10, .60)
    G.ust("tunik", R(.30, .46, .26), R(.16, .24, .13), .30, kol=0, gen=.060, yirt=.14, eri_en=.014); G.kusak(R(.40, .26, .53), aci=14, kat=3); G.kurk_renk(R(.84, .82, .76)); G.kol_sargi(t0=1.62, tur=4); G.ten_kol(1.55, 1.99)

def set_yu(G):              # kızıl cepli yelek, koyu eflatun içlik, sağ uylukta üç bant, sırtta buhar işareti
    o = G.o; K_ = R(.62, .30, .24); G.alt(R(.21, .19, .24), R(.21, .19, .25), kol=1.88, pa=.30, bol=.004); G.uyluk_bant("Right", (.44, .52, .60), .017, KREM); G.bP, G.bN = G.halka("kusak", G.kalca - .048 * o, .034, .0100, R(.10, .09, .11)); G.kese(R(.32, .21, .16), 180, 1.1)
    G.ust("yelek", K_, R(.34, .16, .12), .030, "dik", kol=0, gen=.010, kat=.0085, dik=.034, eri=K_ * .82, eri_en=.012, bel=False); y = G.belY; G.cizgi(0, np.linspace(G.boyun - .035 * o, G.kalca - .02 * o, 30), R(.24, .11, .09), .010, .0032)
    for sg in (-1, 1): G.cep(sg * 35, y + .165 * o, .082, .088, K_ * 1.04); G.cep(sg * 24, y - .012 * o, .040, .055, K_ * .92, dugme=METAL); G.cep(sg * 48, y - .012 * o, .040, .055, K_ * .92, dugme=METAL)
    b = np.linspace(-1, 1, 9); G.arma(KREM, .062, halkalar=(), cizgi=tuple(tuple((dx + .16 * np.sin(q * 3.1), q * .85) for q in b) for dx in (-.55, 0, .55)), en=.0085); G.omuzluk(K_ * .95, sekil="koseli", kat=1, boy=.060, genis=.090, cik=.012); G.kol_sargi(t0=1.80, tur=2); G.ten_kol(1.78, 1.99)

def set_shimo(G):           # kar grisi kapitone mont, koyu kollar, yeşil manşet, iki tur kalın atkı, tahta ilikler
    o = G.o; A = R(.50, .59, .68); G.alt(R(.20, .24, .30), R(.23, .28, .35), pa=.42, bol=.014, sargi=R(.28, .34, .42)); et = G.kalca - .095 * o; G.ust("mont", A, R(.27, .34, .42), .095, "dik", kol=1.80, kol_gen=.016, gen=.012, kat=.006, dik=.022, bel=False)
    G.kol_renk("mont", A, R(.29, .36, .44)); G.kapitone_kol("mont", et); G.kol_bandi(("mont",), 1.70, R(.25, .56, .52)); G.ten_kol(1.70, 1.99); G.cizgi(-9, np.linspace(G.boyun - .05 * o, et + .01, 26), R(.25, .31, .38), .008, .0030)
    for i in range(4): y = G.belY + (.20 - .070 * i) * o; G.cizgi(np.linspace(-19, 2, 7), y, R(.14, .14, .16), .0050, .0045); G.dugme(-9, y, .0062, R(.52, .34, .20), .0070, 2.6)
    G.atki(R(.76, .75, .81), .027, ((1, .27, 16),), dy=-.004); G.atki(R(.71, .71, .77), .021, (), dy=.040)

def set_tani(G):            # toprak rengi deri yelek, krem kenar, yamalar, yan bağcık, omuzluk, dilimli etek
    o = G.o; D = R(.47, .375, .28); C = R(.72, .66, .55); G.alt(R(.24, .20, .16), R(.22, .18, .145), kol=1.84, pa=.18, bol=.008, sargi=R(.32, .24, .17)); G.kalca_levha(D * .95, (-72, -24, 24, 72, 150, -150), .150, .044, kenar=C)
    G.ust("yelek", D, C, .010, "dik", kol=0, gen=.008, kat=.0070, dik=.036, eri=D * .62, eri_en=.014, bel=False); y = G.belY; G.kusak(R(.30, .22, .16), kat=2, uc=False); G.bagcik(-46, y + .055 * o, y + .22 * o, 5, C, halka=METAL)
    G.yama(26, y + .150 * o, .060, .052, D * .84); G.yama(-14, y + .075 * o, .052, .046, D * .90); G.yama(180, y + .150 * o, .115, .085, D * .84, adet=7); G.omuzluk(D * .92, sekil="yuvarlak", kat=2, boy=.120, genis=.110, kenar=C); G.kol_sargi(R(.33, .25, .18), t0=1.52, tur=5); G.ten_kol(1.80, 1.99)

def set_shinobi(G):         # lacivert gömlek, koyu bez kemer, kol sargısı, kunai kılıfı
    G.alt(R(.13, .13, .15), R(.135, .170, .275), pa=.36, bol=.014, kilif=True); G.ust("gi", R(.165, .220, .360), R(.100, .130, .215), .130, kol=1.24, kol_gen=.018, gen=.024, eri_en=.018, yirt=.05); G.kusak(R(.17, .165, .18), aci=10, kat=2); G.kese(R(.13, .13, .15), 180, 1.05); G.kol_sargi(t0=1.26); G.ten_kol(1.10, 1.40)

def set_suna(G):            # kum rengi yüksek yaka, bol şalvar, geniş kuşak, krem kenarlı kiremit kısa pelerin
    o = G.o; C = R(.86, .78, .62); G.alt(R(.30, .24, .18), R(.80, .70, .51), pa=.42, bol=.032, kilif=False, sargi=R(.42, .30, .20)); G.kilif(R(.40, .30, .21)); G.ust("ust", R(.64, .52, .375), R(.42, .33, .235), .040, "dik", kol=1.84, kol_gen=.014, gen=.014, dik=.030, eri=R(.48, .38, .27), eri_en=.014); G.kusak(R(.47, .37, .27), aci=-34, kat=3)
    G.manset(R(.42, .30, .20), 1.80, .030, .0055); G.ten_kol(1.74, 1.99); G.omuz_ortu(R(.60, .335, .24), .135, .290, .44, kenar=C, acik=True, rulo=False); G.dugme(0, G.boyun - .030 * o, .0110, ALTIN, .0050)

def set_tabibito(G):        # biyeli tunik, deri kemer, keseler, sırtta inik başlıklı kısa seyahat pelerini
    o = G.o; P = R(.42, .375, .29); G.alt(R(.26, .21, .165), R(.36, .31, .24), pa=.34, bol=.012); G.ust("tunik", R(.54, .405, .285), R(.27, .19, .13), .165, kol=1.46, kol_gen=.016, gen=.036, eri_en=.018, biye_en=.0120, yirt=.06); G.kemer(R(.24, .165, .115), .026); G.kese(R(.20, .145, .11), 50, .95); G.kese(R(.24, .165, .115), 84, .95)
    G.capraz_bant(R(.24, .165, .115), .018); G.sirt_pelerin(P, G.kalca - .02 * o, 1.35); G.baslik_inik(P * 1.04); G.kol_sargi(t0=1.48, tur=6); G.ten_kol(1.36, 1.99)

def set_kenpo(G):           # beyaz dövüş gi'si, siyah kuşak, sargılı kol, bol paça
    B = R(.92, .91, .87); G.ic(B * .97, yaka=-.03); G.ten_gogus(G.boyun - .16 * G.o); pa = G.ay + .34 * (G.diz - G.ay); G.pantolon(B, pa, .024); G.baldir_sargi(SARGI, pa); G.ust("gi", B, B * .80, .150, kol=1.12, kol_gen=.028, gen=.030, eri=B * .88, eri_en=.026, yirt=.09); G.kusak(R(.11, .11, .13), aci=16, kat=2); G.kol_sargi(t0=1.24); G.ten_kol(1.0, 1.40)

def set_kenshi(G):          # lacivert kimono, krem yaka ve obi, koyu hakama, metal kolluk
    H = R(.205, .205, .240); C = R(.79, .74, .65); G.alt(C, H, hak=.085, yaka=.006); G.ten_gogus(G.boyun - .05 * G.o); G.ust("kimono", R(.215, .260, .385), R(.125, .150, .235), .025, kol=1.22, kol_gen=.042, gen=.010, eri=C, eri_en=.026); G.kusak(C, H * 1.15, aci=8, kat=3); G.kolluk(R(.42, .44, .49), 1.42, 1.94, (.48, .88)); G.ten_kol(1.05, 1.55)

def set_samurai(G):         # koyu kosode, kırmızı bağlı dört sıra omuz ve etek levhaları, file kol, kaval plakası
    Z = R(.255, .280, .355); K_ = R(.60, .14, .13); G.alt(R(.20, .20, .215), R(.215, .235, .315), kol=1.70, pa=.66, bol=.034); G.file_kol(R(.36, .38, .42), 1.02, 1.50, 6, 1.3); G.ust("kosode", R(.295, .305, .330), R(.150, .160, .180), .050, kol=.80, kol_gen=.016, gen=.012, eri=R(.16, .16, .185), eri_en=.022); G.kusak(KREM, aci=0, kat=3, uc=False)
    G.kalca_levha(Z, (-146, -98, -52, -14, 26, 66, 112, 156), .215, .046, lam=3, uc_renk=K_); G.omuzluk(Z * 1.08, sekil="koseli", kat=4, boy=.205, genis=.155, cik=.036, uc_renk=K_, seritler=tuple((lambda t, q=q: q, .0060, K_) for q in (-.55, 0, .55))); G.kolluk(Z, 1.44, 1.94, (.52, .88)); G.kaval(Z, K_); G.ten_kol(1.90, 1.99)

def set_sengoku(G):         # kızıl lake zırh: dilimli göğüs, omuz ve etek levhaları, altın arma, kaval plakası
    o = G.o; Z = R(.50, .105, .095); D = R(.25, .050, .050); G.alt(R(.20, .20, .22), R(.40, .085, .090), kol=1.88, pa=.66, bol=.034); G.zirh(Z, lam=4, kenar=D); G.kusak(R(.16, .16, .18), aci=0, kat=2, uc=False); G.kalca_levha(Z, (-146, -98, -52, -14, 26, 66, 112, 156), .215, .046, lam=3, kenar=D)
    G.omuzluk(Z, sekil="koseli", kat=4, boy=.205, genis=.150, cik=.030, kenar=D); G.dugme(0, G.boyun - .135 * o, .020, ALTIN, .0050); G.kolluk(Z, 1.30, 1.94, (.30, .60, .90)); G.kaval(Z, D, orta=ALTIN); G.ten_kol(1.90, 1.99)

def set_kage_no(G):         # gölge ninja: yüksek yaka, çapraz kayış koşum, uyluk kayışları, keseler
    o = G.o; D = R(.29, .225, .170); G.alt(R(.17, .17, .19), R(.165, .165, .195), pa=.30, bol=.010, sargi=R(.34, .34, .36))
    for sd in ("Left", "Right"): G.uyluk_bant(sd, (.34, .56), .014, D, .0042)
    G.ust("ust", R(.245, .245, .270), R(.135, .135, .155), .020, "dik", kol=1.38, kol_gen=.006, gen=.006, dik=.032, eri_en=.012); G.capraz_bant(D, .019, kal=.0052); G.capraz_bant(D, .019, ters=True, kal=.0074); G.dugme(0, G.boyun - .170 * o, .0125, METAL, .0085); G.dugme(180, G.boyun - .170 * o, .0125, METAL, .0085); G.kemer(D, .028); [G.kese(D * .9, a, .92) for a in (50, 140, 220)]
    G.kolluk(R(.165, .165, .185), 1.30, 1.94, (.45, .66, .88)); G.ten_kol(1.88, 1.99)

def set_soryo(G):           # keşiş cübbesi, turuncu kesa, altın halka, tespih, koyu ip kuşak, bol pantolon
    o = G.o; B = R(.87, .84, .75); T_ = R(.83, .43, .17); G.ic(B * .96, yaka=.004); G.ten_gogus(G.boyun - .04 * o); pa = G.ay + .44 * (G.diz - G.ay); G.pantolon(R(.83, .79, .69), pa, .034); G.baldir_sargi(R(.30, .27, .25), pa); G.ust("cubbe", B, B * .74, .165, kol=1.50, kol_gen=.055, gen=.036, eri=T_ * .72, eri_en=.018, yirt=.08); G.ip(R(.23, .20, .19), aci=-22)
    def kesa(v): q = v[:, 1] - (G.boyun - .150 * o) - .95 * v[:, 0]; return np.minimum(np.minimum(q + .070 * o, .095 * o - q), v[:, 1] - G.belY - .022 * o)
    G.kaplama("kesa", kesa, T_, .0060, .0040, kenar=T_ * .62, kenar_en=.011); a = np.linspace(0, 2 * np.pi, 80, endpoint=False); X_, Z_ = G.yon(20); q = G.cevre(np.radians(20), G.boyun - .085 * o)[0] + Z_ * .019; h = np.linspace(0, 2 * np.pi, 40, endpoint=False); c = q + X_ * np.cos(h)[:, None] * .024 * o + UP * np.sin(h)[:, None] * .024 * o; G.giy("halka", *Y.supur(c, nrm(c - q), np.tile(Z_, (40, 1)), altigen(.0042), True)[:2], ALTIN)
    G.dis(G.kalca, True); y = G.boyun + (.004 - .175 * (.5 + .5 * np.cos(a)) ** 1.3) * o; P = Y.yumusat(G.cevre(a, y), 2, True); G.boncuk(P + nrm(P * [1, 0, 1]) * .0125, .0088, 46, R(.27, .19, .15), (0,)); G.ten_kol(1.38, 1.99)

def set_ronin(G):           # yamalı solgun gi, halat kuşak, yırtık gezgin pelerini
    o = G.o; T_ = R(.44, .395, .32); G.ic(T_ * .8, yaka=-.05); G.ten_gogus(G.boyun - .18 * o); pa = G.ay + .38 * (G.diz - G.ay); G.pantolon(R(.32, .295, .25), pa, .014); G.baldir_sargi(R(.58, .53, .43), pa); G.ust("gi", T_, T_ * .60, .100, kol=.98, kol_gen=.018, gen=.018, eri_en=.020, yirt=.05); y = G.belY
    G.halat(R(.54, .45, .31), r=.0105); G.yama(30, y + .11 * o, .058, .062, R(.36, .28, .20)); G.yama(-38, y + .19 * o, .046, .042, T_ * .78); G.yama(-28, y - .075 * o, .050, .048, R(.36, .30, .23)); G.sirt_pelerin(R(.37, .31, .245), G.diz + .06 * o, 1.30, yirtik=.26, bant=.008); G.kol_sargi(R(.58, .53, .43), t0=1.66, tur=4); G.ten_kol(.86, 1.99)

def set_yuki_tabi(G):       # çift sıra düğmeli deri ceket, kürk yaka ve manşet, uzun gece pelerini
    o = G.o; D = R(.42, .305, .235); G.alt(R(.20, .17, .15), R(.32, .30, .285), pa=.40, bol=.022, sargi=KREM); G.ust("ceket", D, D * .58, .105, "dik", kol=1.78, kol_gen=.018, gen=.016, kat=.005, dik=.020, eri_en=.012); y = G.belY; G.cizgi(0, np.linspace(G.boyun - .04 * o, G.kalca - .095 * o, 30), D * .55, .008, .0028)
    for i in range(4): [G.dugme(sg * 14, y + (.215 - .058 * i) * o, .0072, KREM, .0036) for sg in (-1, 1)]
    for sg in (-1, 1): G.cep(sg * 36, y - .070 * o, .068, .055, D * .90)
    G.kemer(R(.15, .16, .20), .028); G.manset(KREM, 1.80, .040, .0125, .0060); G.ten_kol(1.74, 1.99); G.sirt_pelerin(R(.225, .245, .315), G.diz - .10 * o, 1.45); G.kurk_renk(R(.86, .84, .78))

def set_matsuri(G):         # çizgili festival yukatası, krem geniş obi
    o = G.o; M = R(.29, .375, .64); C = R(.90, .86, .79); G.ic(C, yaka=.004); G.ten_gogus(G.boyun - .05 * o); et = .165 * o; G.ten_bacak(G.ay - .02, et + .085 * o); G.ust("yukata", M, R(.17, .21, .38), (G.kalca - et) / o, kol=1.52, kol_gen=.050, gen=.060, eri=R(.17, .21, .38), eri_en=.024, yirt=.11, ucgen=8000)
    G.cizgile(("yukata", "yukata_on"), C, 34, .27, 11, .27)
    G.kusak(C, C * .78, aci=180, kat=3); G.ten_kol(1.38, 1.99)

def set_kurenai_kenpo(G):   # kızıl dövüş ceketi, siyah omuz yakası, çapraz ilikler, siyah kolluk, uyluk bantları
    o = G.o; K_ = R(.70, .130, .140); S = R(.115, .115, .135); G.alt(S, R(.145, .145, .165), pa=.20, bol=.006, sargi=R(.24, .24, .26))
    for sd in ("Left", "Right"): G.uyluk_bant(sd, (.36, .60), .015, R(.29, .29, .32), .0042)
    G.ust("ceket", K_, S, .135, "dik", kol=1.34, kol_gen=.014, gen=.024, dik=.030, eri=S, eri_en=.014, biye_en=.0095, yirt=.07); y = G.belY; G.kaplama("roba", lambda v: np.minimum(np.minimum(v[:, 1] - (G.boyun - (.120 + .045 * np.exp(-((v[:, 0] + .02) / .075) ** 2) * (v[:, 2] > 0)) * o), G.boyun + .022 * o - v[:, 1]), .19 - np.abs(v[:, 0])), S, .0055, .0030); G.renkle(("ceket",), lambda v: v[:, 1] - (G.boyun - .085 * o), S)
    t = np.linspace(0, 1, 26); A = 6 - 52 * t ** 1.2; yy = G.boyun - .150 * o + (y + .03 * o - G.boyun + .150 * o) * t; G.cizgi(A, yy, S, .010, .0040)
    for q in (.18, .50, .82): a = np.interp(q, t, A); yk = np.interp(q, t, yy); G.cizgi(np.linspace(a - 13, a + 13, 9), np.linspace(yk - .012 * o, yk + .012 * o, 9), S, .0060, .0062); G.dugme(a, yk, .0085, METAL, .0065)
    G.kusak(S, aci=-24, kat=2); G.kolluk(S * 1.15, 1.22, 1.95, (.40, .88)); G.ten_kol(1.20, 1.30)


if __name__ == "__main__": ad, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Ozgun(ad, g); q = ad.split("_"); getattr(B_, "anbu_" + q[2])(G, int(q[3]) if len(q) > 3 else 1) if q[1] == "anbu" else globals()[ad](G); DT.ekle(G, ad); G.yaz(ad, "ozgun"); print("BITTI", ad, g, sum(len(p["f"]) for p in G.T.parca))
