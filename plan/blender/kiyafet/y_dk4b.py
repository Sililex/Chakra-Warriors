"""dükkân gecesi grup 4 (2026-12-29, BAŞTAN): Fuji Fūdo Kai, Murasaki Obi, Momo Sētā, Kuro Hanayome, Hi no Gaitō, Murasaki Kunoichi / Kodomo / Nagasukāto
python y_dk4.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ, MOR, MORK = H("F2EEE6"), uclu("7A3A8A", "8C4A9C", "52245E"), H("3A1A44")


def ss_acik_ceket(G):
    """önü açık bol leylak-krem ceket (büyük yaka), altında siyah file üst, kot mavisi kısa şort, lacivert uzun çorap"""
    o = G.o; alt2(G, H("4A6A9A"), 1.75, H("1A1A1E"), .02, None, bol=.016); G.baldir_sargi(H("232A4A"), G.diz + .05 * o)
    giysi(G, uclu("E4DAF0", "F0E8F8", "A898C0"), .0300, .030, 1.30, G.belY - .040 * o, .040, on_ac=.120, bant=H("C8B8E0"), hedef=6000); dik_yaka(G, H("E4DAF0"), H("A898C0"), .060, .30, .55, .030)


def ss_mor_kemer(G):
    """kolsuz pembe-leylak kısa elbise (dik yaka), geniş koyu mor kemer, siyah tayt, uylukta beyaz bant, dize çıkan kahve çizme"""
    o = G.o; alt2(G, H("2A2428"), .0, H("E0C4DC"), .02, H("3A2A26"), bol=0.0); G.baldir_sargi(H("3A2A26"), G.diz + .03 * o); G.uyluk_bant("Left", (.30, .36), .016, BEYAZ); G.kilif(H("2A2428"), H("2A2428"))
    giysi(G, uclu("E0C4DC", "ECD4E8", "A88AA4"), .0150, .002, .30, G.kalca - .160 * o, .050, bant=H("A88AA4"), hedef=6000); dik_yaka(G, H("E0C4DC"), H("A88AA4"), .050, .38, .68); kusak(G, H("4A2A50"), .060)


def ss_pembe_kazak(G):
    """kısa kollu fitilli pembe kazak, altında gri uzun kol, ayak bileğine yakın krem uzun etek (iki pembe çizgi), gri tayt"""
    o = G.o; alt2(G, H("5A5A60"), .60, H("6A6A72"), 1.85, None, bol=0.0)
    etek_giy(G, uclu("F2E8DA", "FAF2E6", "C8BCAA"), G.ay + .180 * o, .110); G.renkle(("palto",), lambda v: np.maximum(.007 * o - np.abs(v[:, 1] - (G.ay + .215 * o)), .005 * o - np.abs(v[:, 1] - (G.ay + .245 * o))), H("E890A8"))
    kisa_ust(G, uclu("F0B4C4", "F8C6D4", "C08494"), G.belY - .035 * o, KOL=.80, yaka=False, pay=.0190)


def ss_gelinlik(G):
    """siyaha yakın mürdüm uzun elbise: dik yakalı kolsuz üst, bele oturan kat, yere yakın geniş etek; dirseğe çıkan siyah eldiven"""
    o = G.o; D = uclu("2E2230", "3A2C3C", "1A121C"); alt2(G, H("1A121C"), .0, D[0], .02, None, bol=0.0); G.ten_kol(.02, 1.99); G.kol_sargi(H("1A1418"), 1.45, 1.99, 0)
    etek_giy(G, D, G.ay + .060 * o, .150, ust=.000); kisa_ust(G, D, G.belY - .030 * o, KOL=.30); kusak(G, H("4A3A4E"), .036)


def ss_ates_pelerin(G):
    """dik yakalı kısa kollu siyah üst, omuzlarda gri kısa örtü, mor kuşak, baldıra inen siyah pantolon, kolda file, bilekte siyah sargı"""
    o = G.o; alt2(G, H("1E1E22"), .45, H("1E1E22"), .55, H("1E1E22"), bol=.020); G.file_kol(H("222226"))
    giysi(G, uclu("222226", "2F2F35", "131316"), .0150, .010, .55, G.kalca - .080 * o, .020, bant=H("131316"), hedef=6000); dik_yaka(G, H("222226"), H("131316"), .055, .40, .70)
    G.omuz_ortu(H("8A8A90"), on=.120, ark=.200, kol=.40); kusak(G, H("3A3270"), .034)


def ss_mor_etek(G):
    """kolsuz dik yakalı mor kısa üst (göbek açık), yanı yırtmaçlı mor kısa etek, dizde file, kolda file kolluk"""
    o = G.o; alt2(G, H("2A2428"), 1.50, H("E8D6B8"), .02, None, bol=0.0); G.file_bacak(H("1A1A1E"), .0, .45, uyluk=False); G.file_kol(H("1A1A1E"), 1.10, 1.60)
    etek_giy(G, MOR, G.kalca - .190 * o, .050, yirt=(.06, G.kalca - .060 * o, .14), ust=.020); kisa_ust(G, MOR, G.belY + .040 * o, KOL=.20)


def ss_mor_genc(G):
    """kolsuz dik yakalı mor üst, ayrı beyaz kollar (mor biye), beyaz bel kuşağı + lacivert ince kemer, dize inen mor etek, kılıf"""
    o = G.o; alt2(G, H("2A2830"), 1.50, BEYAZ, 1.92, None, bol=0.0)
    etek_giy(G, MOR, G.diz + .040 * o, .060); kisa_ust(G, MOR, G.belY + .010 * o, KOL=.30); kusak(G, BEYAZ, .050); G.kol_serit(("ic",), 1.92, MOR[0], .03); G.kol_serit(("ic",), .38, MOR[0], .025)


def ss_mor_uzun(G):
    """kolsuz dik yakalı mor kısa üst (göbek açık), ayak bileğine inen geniş mor etek"""
    o = G.o; alt2(G, H("2A2428"), .0, H("E8D6B8"), .02, None, bol=0.0)
    etek_giy(G, MOR, G.ay + .080 * o, .160, ust=.020); kisa_ust(G, MOR, G.belY + .040 * o, KOL=.20)


if __name__ == "__main__":
    calis(sys.modules[__name__])
