"""10 başlangıç kıyafeti (KENDİ TASARIMIMIZ, kaynak çizim yok): 5 erkek + 5 kadın, her birinin kesimi ayrı.
python y_baslangic.py <ad>  → _tmp/kiyafet_bl/baslangic/<ad>_<m|f>.bin"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from giysi import *
ad = sys.argv[1]


def bas_hayate(G):          # Hayate Dōgi: kolsuz çapraz dōgi, altında uzun kollu siyah içlik, ip kuşak, ön kolda sargı, bol pantolon
    o = G.o; pa = G.ay + .40 * (G.diz - G.ay); G.ic(R(.115, .120, .135), kol=1.30); G.pantolon(R(.175, .185, .205), pa, .016); G.kilif(); G.ust("dogi", R(.300, .400, .395), R(.175, .245, .245), .110, kol=0, gen=.018, eri=R(.80, .77, .68), eri_en=.017, yirt=.075)
    G.ip(R(.56, .42, .26)); G.kol_sargi(t0=1.24); G.ten_kol(1.10, 1.36); G.baldir_sargi(SARGI, pa)

def bas_yamaji(G):          # Yamaji Hanten: pas rengi önü açık kısa hanten, krem band, koyu içlik, bez kuşak, sırtta dağ arması
    o = G.o; pa = G.ay + .40 * (G.diz - G.ay); G.ic(R(.135, .135, .150)); G.pantolon(R(.215, .200, .185), pa, .008); G.ust("hanten", R(.520, .245, .140), R(.290, .130, .080), .120, "acik", kol=1.22, kol_gen=.026, gen=.022, eri=R(.86, .81, .69), eri_en=.030, ac=(.030, .058))
    G.kusak(R(.185, .215, .300), aci=20, kat=2); G.arma(R(.86, .81, .69), .058, halkalar=(1.0,), cizgi=(((-.62, -.38), (-.12, .42), (.14, .02), (.34, .26), (.66, -.38)),)); G.ten_kol(.80, 1.99); G.kolluk(R(.250, .175, .120), 1.55, 1.95, ()); G.baldir_sargi(SARGI, pa)

def bas_tetsuji(G):         # Tetsuji Shōzoku: dik yakalı kısa kollu üst, geniş deri kemer + iki kese, deri kolluk, düz pantolon
    o = G.o; pa = G.ay + .30 * (G.diz - G.ay); G.pantolon(R(.155, .160, .180), pa, .010); G.kilif(R(.60, .58, .54)); G.ust("ust", R(.415, .395, .345), R(.230, .215, .190), .075, "dik", kol=.70, kol_gen=.012, gen=.012, eri=R(.230, .215, .190), eri_en=.014, dik=.026)
    G.kemer(R(.270, .175, .110), .036); G.kese(R(.300, .195, .125), 150, .9); G.kese(R(.300, .195, .125), 215, .9); G.kolluk(R(.270, .175, .110), 1.30, 1.95, (.48, .90)); G.ten_kol(.45, 1.42); G.baldir_sargi(R(.60, .58, .54), pa)

def bas_shirogane(G):       # Shirogane Haori: uzun kollu lacivert tunik üstüne kolsuz uzun gri haori, bordo kuşak
    o = G.o; pa = G.ay + .30 * (G.diz - G.ay); G.ic(R(.12, .12, .14)); G.pantolon(R(.140, .145, .175), pa, .008); G.ust("tunik", R(.165, .200, .310), R(.100, .120, .200), .090, kol=1.80, kol_gen=.010, gen=.012, eri=R(.62, .64, .68), eri_en=.012); G.kusak(R(.400, .120, .140), aci=15, kat=2, uc=True)
    G.evi = .014; G.ust("haori", R(.560, .570, .600), R(.330, .340, .380), .290, "acik", kol=0, gen=.040, kat=.0135, eri=R(.330, .340, .380), eri_en=.022, ac=(.066, .056), bel=False); G.ten_kol(1.66, 1.99); G.baldir_sargi(SARGI, pa)

def bas_arashi(G):          # Arashi Happi: diz üstü bol şort pantolon, uzun kollu çapraz üst, tek omuzda koyu sargı, boyun bezi
    o = G.o; pa = G.diz - .080 * o; G.ic(R(.12, .12, .135)); G.pantolon(R(.270, .285, .235), pa, .018); G.ust("ust", R(.235, .305, .250), R(.130, .175, .140), .060, kol=1.05, kol_gen=.020, gen=.014, eri=R(.130, .175, .140), eri_en=.013); G.kusak(R(.640, .440, .170), aci=-40, kat=2)
    G.atki(R(.640, .440, .170)); G.kol_sargi(R(.80, .76, .67), t0=1.18); G.ten_kol(.80, 1.30); G.baldir_sargi(SARGI, pa)

def bas_sakuya(G):          # Sakuya Kosode: uyluk boyu çapraz kosode, dirsek boyu geniş kol, geniş obi, dar siyah pantolon
    o = G.o; pa = G.ay + .30 * (G.diz - G.ay); G.ic(R(.13, .12, .14)); G.pantolon(R(.150, .140, .165), pa, .0); G.ust("kosode", R(.560, .300, .345), R(.330, .155, .195), .200, kol=1.12, kol_gen=.036, gen=.030, eri=R(.88, .84, .78), eri_en=.018, yirt=.130)
    G.kusak(R(.225, .205, .310), R(.78, .62, .30), aci=180); G.kolluk(R(.150, .140, .165), 1.30, 1.95, ()); G.ten_kol(.62, 1.40); G.baldir_sargi(SARGI, pa)

def bas_tsubame(G):         # Tsubame Dōgi: kolsuz dik yakalı lacivert üst, ayrı kol sargısı, kısa pantolon, uyluk kılıfı
    o = G.o; pa = G.diz + .070 * o; G.koltuk = .090; G.evi = .012; G.ic(R(.105, .115, .150), kol=.44, yaka=.030); G.pantolon(R(.150, .155, .175), pa, .006, yig=False); G.kilif(); G.ust("ust", R(.215, .275, .420), R(.120, .155, .255), .085, "dik", kol=0, gen=.016, eri=R(.84, .82, .76), eri_en=.012, dik=.030, yirt=.060)
    G.kusak(R(.780, .760, .700), aci=70, kat=2); G.kol_sargi(t0=1.10); G.ten_kol(.30, 1.26); G.ten_bacak(G.ay + .02, pa + .05); G.baldir_sargi(SARGI, G.diz - .085 * o)

def bas_kaede(G):           # Kaede Hanten: kısa turuncu-kahve açık ceket, içte uzun krem tunik, ip kuşak, sırtta yaprak damarı değil düz halka
    o = G.o; pa = G.ay + .40 * (G.diz - G.ay); G.ic(R(.14, .13, .13)); G.pantolon(R(.235, .195, .170), pa, .008); G.ust("tunik", R(.800, .745, .640), R(.560, .490, .390), .150, kol=0, gen=.024, eri=R(.560, .490, .390), eri_en=.012, yirt=.090); G.ip(R(.44, .24, .14))
    G.ust("ceket", R(.640, .350, .140), R(.360, .185, .080), -.060, "acik", kol=1.36, kol_gen=.020, gen=.006, kat=.0120, eri=R(.360, .185, .080), eri_en=.018, ac=(.075, .078), bel=False); G.arma(R(.86, .80, .66), .046, halkalar=(1.0, .62)); G.ten_kol(1.10, 1.99); G.kolluk(R(.235, .195, .170), 1.60, 1.95, ()); G.baldir_sargi(SARGI, pa)

def bas_mizuki(G):          # Mizuki Shōzoku: yandan derin yırtmaçlı uzun çapraz tunik, dar kollar, deri kemer, kese
    o = G.o; pa = G.ay + .22 * (G.diz - G.ay); G.ic(R(.12, .13, .15)); G.pantolon(R(.150, .165, .190), pa, .004); G.ust("tunik", R(.330, .440, .430), R(.185, .260, .260), .300, kol=1.74, kol_gen=.008, gen=.026, eri=R(.185, .260, .260), eri_en=.014, yirt=.300, vy=1.175)
    G.kemer(R(.225, .165, .130), .030); G.kese(R(.250, .185, .145), 215); G.ten_kol(1.60, 1.99); G.baldir_sargi(R(.70, .69, .66), pa)

def bas_suzume(G):          # Suzume Haori: koyu kısa kollu dōgi + tayt üstüne açık leylak ince haori, bordo kordon
    o = G.o; pa = G.ay + .30 * (G.diz - G.ay); G.ic(R(.13, .13, .15)); G.pantolon(R(.165, .155, .185), pa, .0); G.ust("dogi", R(.235, .215, .275), R(.140, .125, .175), .080, kol=0, gen=.014, eri=R(.62, .56, .70), eri_en=.012); G.kusak(R(.440, .150, .190), aci=0, kat=2)
    G.ust("haori", R(.600, .545, .690), R(.390, .330, .480), .200, "acik", kol=1.40, kol_gen=.038, gen=.034, kat=.0130, eri=R(.390, .330, .480), eri_en=.020, ac=(.070, .076), bel=False); G.ten_kol(1.14, 1.99); G.kol_sargi(t0=1.45, tur=6); G.baldir_sargi(SARGI, pa)


CINS = dict(bas_hayate="m", bas_yamaji="m", bas_tetsuji="m", bas_shirogane="m", bas_arashi="m", bas_sakuya="f", bas_tsubame="f", bas_kaede="f", bas_mizuki="f", bas_suzume="f")
if __name__ == "__main__": G = Giysi(ad, CINS[ad]); globals()[ad](G); G.yaz(ad, "baslangic")
