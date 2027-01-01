"""Konoha ve Suna için KENDİ TASARIMIMIZ dört takım (kaynak çizim yok; bilinen yelek / üniforma kesimi kullanılmaz), her biri erkek + kadın.
python y_koy.py <ad> <m|f>  → _tmp/kiyafet_bl/ozgun/<ad>_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ozgun2 import *

BAMBU = (((0, -.80), (0, .80)), ((-.30, -.28), (.30, -.28)), ((-.30, .30), (.30, .30)), ((.06, .34), (.62, .74)), ((-.06, -.24), (-.62, .16)))      # boğumlu bambu dalı
KUMUL = tuple(tuple((x, y0 + .16 * np.sin(x * 3.6 + f)) for x in np.linspace(-g, g, 11)) for y0, g, f in ((.38, .62, 0), (0, .82, .9), (-.38, .62, 1.8)))   # üç rüzgâr izi


def set_kogarashi(G):       # Kogarashi Dōfuku: kestane rengi kısa kollu çapraz ceket, kehribar kenar, petrol içlik, tek omuzda dikişli deri omuzluk, sırtta bambu
    o = G.o; K_ = R(.430, .215, .165); A = R(.800, .560, .235); G.alt(R(.110, .205, .225), R(.190, .180, .190), kol=1.80, pa=.36, bol=.012, kilif=True)
    G.ust("ceket", K_, R(.235, .115, .095), .115, kol=.80, kol_gen=.024, gen=.026, eri=A, eri_en=.018, yirt=.08, biye_en=.0070); G.kusak(R(.110, .205, .225), A, aci=32, kat=3); G.kese(R(.245, .160, .110), 205, 1.0)
    G.omuzluk(R(.250, .165, .120), yan=("Left",), sekil="yuvarlak", kat=2, boy=.120, genis=.105, kenar=A); G.arma(A, .058, halkalar=(1.0,), cizgi=BAMBU); G.kolluk(R(.250, .165, .120), 1.42, 1.95, (.54, .85)); G.ten_kol(1.70, 1.99)

def set_kuretake(G):        # Kuretake Nagagi: mürekkep moru uzun yırtmaçlı üst, gümüş kenar, geniş kuşak, iki kat dar omuz örtüsü, sırtta bambu
    o = G.o; K_ = R(.215, .185, .290); A = R(.700, .710, .740); G.alt(R(.115, .115, .135), R(.150, .145, .175), kol=1.84, pa=.28, bol=.006, sargi=R(.48, .47, .50))
    G.ust("tunik", K_, R(.120, .100, .170), .300, "dik", kol=1.30, kol_gen=.020, gen=.030, dik=.034, eri=A, eri_en=.013, yirt=.260, biye_en=.0060); G.kusak(R(.500, .165, .185), R(.80, .64, .32), aci=-28, kat=3)
    G.arma(A, .050, y=G.belY - .165 * o, halkalar=(1.0,), cizgi=BAMBU); G.omuz_ortu(R(.130, .110, .185), .105, .150, .34, kenar=A, acik=True, rulo=False); G.kolluk(R(.150, .130, .150), 1.36, 1.95, (.48, .85)); G.ten_kol(1.24, 1.42)

def set_shamal(G):          # Suna: çivit mavisi çapraz sarma üst, kum rengi enli kuşak, tek omuzdan inen kiremit şal, bol şalvar, sırtta rüzgâr izi
    o = G.o; K_ = R(.200, .285, .420); C = R(.835, .735, .555); G.alt(R(.310, .235, .185), R(.690, .600, .455), kol=1.60, pa=.40, bol=.028, sargi=R(.560, .420, .300))
    G.ust("tunik", K_, R(.115, .165, .260), .150, kol=.56, kol_gen=.026, gen=.028, eri=C, eri_en=.022, yirt=.10); G.kusak(C, C * .70, aci=-46, kat=4); G.capraz_bant(R(.620, .300, .215), .060, kal=.0055); G.capraz_bant(R(.360, .225, .155), .018, kal=.0075, toka=True)
    G.arma(C, .046, y=G.belY - .120 * o, halkalar=(), cizgi=KUMUL, en=.0075); G.kol_sargi(R(.800, .720, .585), t0=1.18); G.ten_kol(1.10, 1.30)

def set_hakusa(G):          # Suna: kemik rengi uzun yırtmaçlı üst, turkuaz kenar, bakır plakalı kalça levhası, kiremit omuz örtüsü, sırtta rüzgâr izi
    o = G.o; K_ = R(.780, .725, .620); T_ = R(.165, .420, .420); B = R(.560, .330, .200); G.alt(R(.215, .165, .145), R(.285, .215, .180), kol=1.84, pa=.34, bol=.014, sargi=R(.560, .420, .300))
    G.ust("tunik", K_, R(.500, .430, .335), .270, "dik", kol=1.24, kol_gen=.022, gen=.030, dik=.030, eri=T_, eri_en=.016, yirt=.230, biye_en=.0075); G.kalca_levha(B, (-64, 64), .130, .046, kenar=R(.300, .175, .110)); G.kusak(T_, aci=18, kat=3)
    G.arma(T_, .050, y=G.belY - .155 * o, halkalar=(), cizgi=KUMUL, en=.0075); G.omuz_ortu(R(.560, .265, .190), .120, .210, .40, kenar=T_, acik=True, rulo=False); G.kolluk(R(.300, .205, .150), 1.30, 1.95, (.35, .85)); G.ten_kol(1.18, 1.36)


if __name__ == "__main__":
    ad, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Ozgun(ad, g); globals()[ad](G); G.yaz(ad, "ozgun"); print("BITTI", ad, g, sum(len(p["f"]) for p in G.T.parca))
