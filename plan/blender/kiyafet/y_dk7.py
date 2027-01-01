"""dükkân gecesi grup 7 (2026-12-29, BAŞTAN): Daidai Kodomo, Itazura Kozō, Unmei Wakate, Kamen Gaitō, Gōguru Wakate, Jūbi Koromo, Iwa Rōjin, Hebi Sannin
python y_dk7.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ, KIZIL, L = H("F2EEE6"), H("C23A2E"), H("1E2640")
TUR = uclu("E8781E", "F08A30", "B05A10")


def yelpaze(u, w):
    """yuvarlak yelpaze + sap (aile arması)"""
    return np.minimum(np.maximum(np.hypot(u, w - .18) - .62, -(w + .02)), np.maximum(np.abs(u) - .07, np.abs(w + .30) - .30))


def ss_turuncu_genc(G):
    """turuncu tulum ceket: lacivert omuz boyunduruğu, beyaz yüksek yaka, sırtta ve omuzda kızıl girdap, lacivert bel; turuncu pantolon, uylukta beyaz sargı, kılıf"""
    o = G.o; alt2(G, TUR[0], .30, TUR[0], .30, None, bol=.020); [G.uyluk_bant(sd, (.30, .36), .018, BEYAZ) for sd in ("Left",)]; G.kilif(L, L)
    giysi(G, TUR, .0170, .014, 1.82, G.kalca - .060 * o, .020, on_ac=.006, bant=L, mon=GIRDAP, mon_renk=KIZIL, mon_boy=.070, mon_y=.200, hedef=6000); dik_yaka(G, BEYAZ, H("C8C2B6"), .060, .40, .70)
    G.renkle(("palto",), lambda v: (v[:, 1] - (G.boyun - .080 * o)) * (v[:, 2] > G.j["Hips"][2]), H("2E4A9A")); kolda_desen(G, GIRDAP, KIZIL, .028, ad="palto", t=.30); G.halka("kemeri", G.belY + .010 * o, .014, .0060, H("2E4A9A"))


def ss_sakaci(G):
    """siyah kısa kollu tişört, belden bağlı turuncu ceket kolları (önde düğüm), turuncu pantolon"""
    o = G.o; alt2(G, TUR[0], .30, H("1E2034"), .55, None, bol=.020)
    giysi(G, uclu("1E2034", "282A42", "12141E"), .0140, .010, .55, G.kalca - .070 * o, .016, bant=H("12141E"), hedef=5000)
    etek_giy(G, TUR, G.kalca - .130 * o, .050, ust=.010, yirt=(.06, G.kalca - .02 * o, .20)); G.halat(TUR[0], r=.0180, y=G.belY - .010 * o, fiyonk=True, aci=0)


def ss_kader_genc(G):
    """kısa kollu krem çin yakalı üst (önde kurdele düğmeler), mor diz üstü şort, beyaz sargılı kol ve baldır, kılıf"""
    o = G.o; alt2(G, H("3A2E5A"), 1.10, BEYAZ, .30, BEYAZ, bol=.010); G.kol_sargi(BEYAZ, 1.20, 1.90, 8, ("Right",)); G.kilif(H("2A2E38"), H("2A2E38"))
    giysi(G, uclu("F2EAD6", "FAF4E6", "C8BEA8"), .0150, .012, .60, G.kalca - .090 * o, .020, on_ac=.004, bant=H("C8BEA8"), hedef=6000); dik_yaka(G, H("F2EAD6"), H("C8BEA8"), .036, .40, .70)
    for y in (.08, .13, .18): G.halka("dugmeb", G.boyun - y * o, .004, .0050, H("D8CCB4")) if False else G.dugme(0, G.boyun - y * o, .0070, H("D8CCB4"))


def ss_maske_pelerin(G):
    """koyu mor uzun kollu cübbe: çok yüksek dik yaka, belden aşağı açık geniş etek, turuncu astar, sırtta yelpaze arması; beyaz-mor kuşak, siyah eldiven"""
    o = G.o; alt2(G, H("1E1E22"), .45, H("1E1E22"), .30, BEYAZ, bol=.010)
    giysi(G, uclu("3A2A7A", "4A388E", "261A54"), .0220, .022, 1.70, G.ay + .150 * o, .120, yirt=(0.0, G.belY - .040 * o, .24), bant=H("D88A30"), mon=yelpaze, mon_renk=KIZIL, mon_boy=.070, mon_y=.170, hedef=7000)
    dik_yaka(G, H("3A2A7A"), H("261A54"), .095, .26, .50, .030); kusak(G, H("E8E0EE"), .050); G.halka("kemeri", G.belY + .006 * o, .012, .0060, H("8A78B8")); G.kol_sargi(H("1A1A1E"), 1.75, 1.99, 0)


def ss_gozluk_genc(G):
    """lacivert ceket: turuncu biyeli yüksek yaka ve kol ağzı, sırtta yelpaze arması; lacivert pantolon, uylukta beyaz bant, beyaz sargılı baldır"""
    o = G.o; alt2(G, L, .45, L, .30, BEYAZ, bol=.018); [G.uyluk_bant(sd, (.30, .36), .014, BEYAZ) for sd in ("Left", "Right")]
    giysi(G, uclu("1E2640", "28304E", "141A2E"), .0170, .014, 1.86, G.kalca - .040 * o, .020, on_ac=.006, bant=H("E8781E"), mon=yelpaze, mon_renk=KIZIL, mon_boy=.060, mon_y=.140, hedef=6000)
    dik_yaka(G, H("E8781E"), H("B05A10"), .060, .36, .66); G.kol_serit(("palto",), 1.85, H("E8781E"), .03); kemer_kese(G, H("141A2E"), .020)


def ss_on_kuyruk(G):
    """bileğe inen önü açık beyaz uzun cübbe, yırtık kenarlı etek; kolsuz beyaz içlik, lacivert pantolon"""
    o = G.o; alt2(G, H("22284A"), .30, BEYAZ, .02, BEYAZ, bol=.020)
    giysi(G, uclu("F2EEE6", "FAF8F2", "C8C2B6"), .0220, .002, .30, G.ay + .100 * o, .110, on_ac=.120, bant=H("D8D2C6"), hedef=7000); dik_yaka(G, H("F2EEE6"), H("C8C2B6"), .060, .26, .50, .030)
    G.omuzluk(H("EEE8DC"), sekil="yaprak", boy=.140, genis=.060, kenar=H("C8C2B6"), cik=.060)


def ss_tas_yasli(G):
    """siyah takım, kızıl yüksek kapüşon yaka, dize inen önü açık zeytin yeşili turuncu biyeli yelek, siyah bol pantolon, baldırda file"""
    o = G.o; alt2(G, H("1E1E22"), .70, H("1E1E22"), 1.88, None, bol=.026); G.file_bacak(H("1A1A1E"), .30, .92)
    giysi(G, uclu("A8BC6A", "B8CC7A", "7A8A48"), .0220, .002, .36, G.diz + .040 * o, .060, on_ac=.080, bant=H("E8781E"), hedef=7000); dik_yaka(G, H("A82A2A"), H("6E1818"), .070, .30, .56, .020)


def ss_yilan_sanin(G):
    """siyah dik yakalı içlik, dize yakın krem-sarı kolsuz bol üst, mor kalın ip kuşak (arkada düğüm), gri-lacivert bol pantolon, beyaz sargılı baldır"""
    o = G.o; alt2(G, H("4A5068"), .45, H("1E1E22"), 1.88, BEYAZ, bol=.030); dik_yaka(G, H("1E1E22"), H("121216"), .050, .40, .70)
    giysi(G, uclu("EEDCA0", "F6E8B4", "C0AC74"), .0240, .002, .36, G.kalca - .200 * o, .070, yan_ac=G.kalca - .080 * o, bant=H("C0AC74"), hedef=6000); G.halat(H("7A4A9A"), r=.0120, y=G.belY, fiyonk=True, aci=180)


if __name__ == "__main__":
    calis(sys.modules[__name__])
