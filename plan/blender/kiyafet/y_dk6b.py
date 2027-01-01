"""dükkân gecesi grup 6 (2026-12-29, BAŞTAN): Shitagi, Kamen Jōnin, Rokudaime Gaitō, Itoguchi, Daidai Ressha / Undōgi, Yabureta Daidai, Nemaki
python y_dk6.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ, KIZIL, L = H("F2EEE6"), H("C23A2E"), H("1E2640")
TUR, SIY = uclu("E8781E", "F08A30", "B05A10"), uclu("1E2034", "282A42", "12141E")


def ss_ic_giysi(G):
    """lacivert uzun kollu dik yakalı üst (omuzda kızıl girdap), lacivert bol pantolon, uylukta üç beyaz bant, beyaz sargılı baldır"""
    o = G.o; alt2(G, L, .45, L, .30, BEYAZ, bol=.024); [G.uyluk_bant(sd, (.26, .32, .38), .012, BEYAZ) for sd in ("Left",)]; G.kilif(L, L)
    giysi(G, uclu("1E2640", "28304E", "141A2E"), .0170, .016, 1.88, G.kalca - .070 * o, .020, bant=H("141A2E"), hedef=6000); dik_yaka(G, H("1E2640"), H("141A2E"), .060, .40, .70); kolda_desen(G, GIRDAP, KIZIL, .030, ad="palto")


def ss_maskeli_jonin(G):
    """lacivert tulum, yeşil yelek (sırtta kızıl girdap), kolda kızıl şerit, uylukta beyaz bant, dize çıkan siyah çizme"""
    o = G.o; alt2(G, L, .0, L, 1.88, H("1A1A1E"), bol=.010); G.baldir_sargi(H("1A1A1E"), G.diz + .02 * o); G.uyluk_bant("Left", (.30, .36), .014, BEYAZ); G.kilif(H("2A2E38"), H("2A2E38"))
    giysi(G, uclu("5A7A44", "6A8C52", "3C5430"), .0175, .002, .36, G.kalca - .060 * o, .020, on_ac=.010, bant=H("3C5430"), mon=GIRDAP, mon_renk=KIZIL, mon_boy=.070, mon_y=.205, hedef=6000); dik_yaka(G, H("5A7A44"), H("3C5430"), .050, .40, .70)
    G.kol_serit(("ic",), .30, KIZIL, .030)


def ss_altinci(G):
    """bileğe inen bol beyaz dik yakalı cübbe, sırtta dikey kızıl 火 yazısı, siyah parmaksız eldiven"""
    o = G.o; alt2(G, L, .30, L, 1.88, None, bol=.010)
    giysi(G, uclu("F2EEE6", "FAF8F2", "C8C2B6"), .0240, .030, 1.86, G.ay + .080 * o, .130, on_ac=.010, bant=H("D8D2C6"), mon=yazi_sdf("火", kalin=3), mon_renk=KIZIL, mon_boy=.070, mon_y=.180, hedef=7000)
    dik_yaka(G, H("F2EEE6"), H("C8C2B6"), .080, .34, .62, .020)


def ss_bes_kalp(G):
    """kolsuz siyah yelek (sırtta beş yuvarlak maske), altında beyaz uzun kol, gri boyun atkısı, mor-gri pantolon, krem bacak bağı"""
    o = G.o; alt2(G, H("5A5470"), .45, BEYAZ, .02, H("C8BCA6"), bol=.016); G.ten_kol(.02, 1.99)
    giysi(G, uclu("F2EEE6", "FAF8F2", "C8C2B6"), .0130, .002, .30, G.kalca - .090 * o, .024, bant=H("C8C2B6"), hedef=5000)
    def bes(u, w): return np.min([np.hypot(u - a, w - b) - .20 for a, b in ((-.42, .45), (.42, .45), (0, 0), (-.42, -.45), (.42, -.45))], 0)
    giysi(G, uclu("1E1E22", "2A2A30", "121216"), .0170, .002, .30, G.kalca - .050 * o, .016, bant=H("121216"), mon=bes, mon_renk=H("E8E0D0"), mon_boy=.100, mon_y=.200, hedef=6000)
    G.atki(H("8A8680"), .030, ())


def ss_turuncu_esofman(G):
    """iki renkli eşofman: üstü lacivert, göğüsten aşağı turuncu ceket (fermuar, omuzda girdap, sırtta kızıl girdap), turuncu pantolon, uylukta beyaz sargı"""
    o = G.o; alt2(G, TUR[0], .30, H("1E1E22"), .30, H("1A1A1E"), bol=.020); [G.uyluk_bant(sd, (.30, .35), .016, BEYAZ) for sd in ("Left",)]; G.kilif(H("2A2E38"), H("2A2E38"))
    giysi(G, TUR, .0170, .014, 1.82, G.kalca - .060 * o, .020, on_ac=.008, bant=SIY[2], mon=GIRDAP, mon_renk=KIZIL, mon_boy=.070, mon_y=.240, hedef=6000); dik_yaka(G, SIY[0], SIY[2], .050, .40, .70)
    G.renkle(("palto",), lambda v: v[:, 1] - (G.boyun - .175 * o), SIY[0]); kolda_desen(G, GIRDAP, KIZIL, .028, ad="palto", t=.30)


def ss_esofman_turuncu2(G):
    """önü açık turuncu kapüşonlu kısa ceket (lastikli bel ve kol), koyu gri bol pantolon yanda turuncu şerit"""
    o = G.o; alt2(G, H("2E2E32"), .30, H("E8E0D0"), .30, None, bol=.026)
    giysi(G, uclu("F08850", "F89A64", "B8602E"), .0220, .020, 1.82, G.belY - .030 * o, .016, on_ac=.060, bant=H("2E2E32"), hedef=6000); dik_yaka(G, H("F08850"), H("B8602E"), .050, .36, .66)


def ss_yirtik_esofman(G):
    """kolsuz lacivert-turuncu açık yelek, file üst, turuncu pantolon (uyluk cepleri), dizde beyaz sargı"""
    o = G.o; alt2(G, TUR[0], .30, H("1E1E22"), 1.70, H("1A1A1E"), bol=.018); G.file_kol(H("2A2A30"), .02, 1.70); [G.cep(a, G.kalca - .050 * o, .030, .030, TUR[2]) for a in ()]
    [G.uyluk_bant(sd, (.80, .86), .016, BEYAZ) for sd in ("Left",)]
    giysi(G, TUR, .0170, .002, .36, G.kalca - .060 * o, .020, on_ac=.060, bant=SIY[2], hedef=6000); dik_yaka(G, SIY[0], SIY[2], .050, .40, .70); G.renkle(("palto",), lambda v: v[:, 1] - (G.boyun - .175 * o), SIY[0])


def ss_pijama(G):
    """bol açık pembe-krem gecelik gömlek (V yaka, sırtta kızıl girdap), aynı renk bol lastikli pantolon"""
    o = G.o; P = H("EADCD6"); alt2(G, P, .10, P, .30, None, bol=.030)
    giysi(G, uclu("EADCD6", "F4E8E2", "BCA8A0"), .0220, .022, 1.86, G.kalca - .130 * o, .040, bant=H("D8C6BE"), mon=GIRDAP, mon_renk=KIZIL, mon_boy=.070, mon_y=.180, hedef=6000)


if __name__ == "__main__":
    calis(sys.modules[__name__])
