"""dükkân gecesi grup 5 (2026-12-29, BAŞTAN): Sumi, Ten no Koromo, Karasu Tunikku / Koromo, Iwa Sodenashi, Kara Koromo, Shinku Yoroi, Kakashi Gaiden
python y_dk5.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ, KIZIL = H("F2EEE6"), H("B3262A")


def ss_murekkep(G):
    """koyu mor kısa kollu üst, önde ve arkada iki kızıl dikey şerit, gri geniş kuşak, kolda file, mor pantolon, uylukta iki beyaz bant"""
    o = G.o; M = H("3A2E5A"); alt2(G, M, .20, M, .30, None, bol=.012); G.file_kol(H("1A1A1E"), .40, 1.88); [G.uyluk_bant(sd, (.32, .39), .012, BEYAZ) for sd in ("Left", "Right")]
    giysi(G, uclu("3A2E5A", "4A3C6C", "262040"), .0150, .010, .55, G.kalca - .060 * o, .020, bant=H("262040"), hedef=6000); dik_yaka(G, H("3A2E5A"), H("262040"), .040)
    G.renkle(("palto",), lambda v: np.where((v[:, 1] > G.belY) & (np.abs(v[:, 0]) < .20 * o), .010 * o - np.abs(np.abs(v[:, 0]) - .050 * o), -1), KIZIL); kusak(G, H("7A7480"), .060)


def ss_goksel_beyaz(G):
    """bileğe inen önü açık beyaz palto: kızıl yüksek dik yaka, kızıl astar ve kol ağzı, sırtta dokuz kızıl nokta halkası; siyah içlik, siyah bol pantolon"""
    o = G.o; alt2(G, H("1E1E22"), .30, H("1E1E22"), .30, None, bol=.022)
    def halka(u, w): a = np.arctan2(w, u); k = np.round(a / (2 * np.pi / 9)) * (2 * np.pi / 9); return np.minimum(np.hypot(u - .78 * np.cos(k), w - .78 * np.sin(k)) - .16, np.hypot(u, w) - .14)
    giysi(G, uclu("F2EEE6", "FAF8F2", "C8C2B6"), .0200, .016, 1.88, G.ay + .120 * o, .090, on_ac=.090, bant=KIZIL, mon=halka, mon_renk=KIZIL, mon_boy=.090, mon_y=.180, hedef=7000)
    G.kol_serit(("palto",), 1.86, KIZIL, .06); dik_yaka(G, KIZIL, H("7A1418"), .085, .26, .52, .030)


def ss_karga_tunik(G):
    """uyluğa inen kısa kollu gri-mor tunik (V yaka), krem ip kuşak, mor diz altı pantolon, gri sargılı baldır"""
    o = G.o; M = H("4E4A6E"); alt2(G, M, .55, H("3A3650"), .30, H("8A8A86"), bol=.014)
    giysi(G, uclu("6A668A", "7A769A", "48445E"), .0150, .010, .55, G.kalca - .150 * o, .040, yan_ac=G.kalca - .070 * o, bant=H("48445E"), hedef=6000); G.halat(H("E0D6C0"), r=.0050, y=G.belY, aci=30)


def ss_karga_cubbe(G):
    """baldıra inen fermuarlı koyu kızıl cübbe: yüksek dik yaka, belden aşağı açık; siyah diz altı pantolon, beyaz sargılı baldır"""
    o = G.o; alt2(G, H("1E1E22"), .55, H("1E1E22"), .30, BEYAZ, bol=.014)
    giysi(G, uclu("6A1418", "7E1E22", "420A0E"), .0220, .022, 1.86, G.diz - .140 * o, .080, yirt=(0.0, G.belY - .040 * o, .20), bant=H("420A0E"), hedef=7000); dik_yaka(G, H("6A1418"), H("420A0E"), .090, .24, .50, .030)


def ss_kaya_paltosu(G):
    """kolsuz uzun petrol yeşili açık palto (kızıl astar, dik yaka), gri içlik, kahve kemer, lacivert bol pantolon, kolda beyaz sargı"""
    o = G.o; alt2(G, H("22283E"), .20, H("8A8278"), .02, BEYAZ, bol=.026); G.kol_sargi(BEYAZ, 1.30, 1.62, 6); G.kemer(H("4A3022"), en=.026, dy=.0)
    giysi(G, uclu("1E5A52", "286C62", "123E38"), .0220, .002, .36, G.diz - .150 * o, .100, on_ac=.110, bant=H("8A1E22"), hedef=7000); dik_yaka(G, H("1E5A52"), H("8A1E22"), .060, .30, .56)


def ss_kabuk_cubbe(G):
    """dize inen beyaz bol haori: eteğinde ve kol ucunda siyah dikey çizgi sırası, kızıl kuşak ve önde kızıl halka; kızıl içlik kolu, siyah pantolon"""
    o = G.o; alt2(G, H("1E1E22"), .20, KIZIL, 1.88, None, bol=.008)
    giysi(G, uclu("F2EEE6", "FAF8F2", "C8C2B6"), .0240, .030, 1.05, G.diz - .060 * o, .070, on_ac=.070, bant=KIZIL, hedef=7000)
    za = G.j["Hips"][2]; ci = lambda v, a: .45 - np.abs(((a * 18 / np.pi) % 1.0) - .5) * 2
    G.renkle(("palto",), lambda v: np.where((v[:, 1] < G.diz + .030 * o) & (np.hypot(v[:, 0], v[:, 2] - za) > .10 * o), ci(v, np.arctan2(v[:, 0], v[:, 2] - za)), -1), H("1A1A1E")); kusak(G, KIZIL, .034)
    G.desen(R(0, G.belY, .30), .020, lambda u, w: np.abs(np.hypot(u, w) - .70) - .25, KIZIL, pay=.0080)


def ss_kizil_zirh(G):
    """siyah içlik, kızıl dik yakalı göğüs zırhı (lamlı) ve omuzluk, kızıl bol pantolon, dizden aşağı kızıl kaval, beyaz sargı"""
    o = G.o; alt2(G, H("C8423E"), .45, H("1E1E22"), 1.88, BEYAZ, bol=.022); KZ, KZK = H("B32228"), H("6E1216")
    G.zirh(KZ, ust=.075, alt=-.030, lam=3, kenar=KZK, yaka=.40); G.kv, G.kW = G.zv, G.zW; G.omuzluk(KZ, kat=1, boy=.090, genis=.100, kenar=KZK); G.kaval(KZ, KZK, t0=.15, t1=.75)


def ss_maskeli_gaiden(G):
    """lacivert tulum, sırtta ve göğüste çapraz kahve kayış (ortada metal halka), kolda gri kolluk, uylukta beyaz bant, beyaz sargılı baldır"""
    o = G.o; L = H("1E2640"); alt2(G, L, .45, L, 1.88, BEYAZ, bol=.016); [G.uyluk_bant(sd, (.30, .36), .014, BEYAZ) for sd in ("Left", "Right")]
    giysi(G, uclu("1E2640", "28304E", "141A2E"), .0140, .010, 1.88, G.kalca - .060 * o, .018, bant=H("141A2E"), hedef=6000); dik_yaka(G, H("1E2640"), H("141A2E"), .060, .40, .70)
    G.capraz_bant(H("7A4E30"), en=.026); G.capraz_bant(H("7A4E30"), en=.026, ters=True); G.kolluk(H("6A6E78"), 1.30, 1.86, ()); kemer_kese(G, H("C8B89A"), .022, kese=H("5A5A60"), aci=180)


if __name__ == "__main__":
    calis(sys.modules[__name__])
