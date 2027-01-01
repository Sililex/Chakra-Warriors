"""dükkân gecesi grup 2 (2026-12-29, BAŞTAN, referans = oyundaki kendi fotoğrafı): Akasuna Gaitō Ni, Midori Tsunagi (1-2), Hyōsetsu Kimono, Hime Hakama, Mori Yoroi (+Wakate), Kizoku Gaitō
python y_dk2.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *
from y_kurosuki import parsomen

YESIL, TURUNCU, BEYAZ = H("1F4A2A"), H("E0782A"), H("E8E4DA")


def ss_kizil_palto2(G):
    """önü göğüsten açık uzun kızıl palto, dik yaka; göğüste ve sırtta krem tomar taşıyıcı levha + iki kuşak; siyah pantolon"""
    o = G.o; alt2(G, H("1E1E24"), .35, H("1E1E24"), .30, None); KR = H("CDBFA6")
    giysi(G, uclu("8C1D22", "A3282D", "5B1216"), .0190, .012, 1.88, G.diz - .150 * o, .064, on_ac=.040, bant=H("5B1216"), hedef=7000); dik_yaka(G, H("8C1D22"), H("5B1216"), .050, .34, .62)
    for a in (0, 180): G.cep(a, G.boyun - .200 * o, .040, .085, KR, kapak=False)
    for y in (.150, .235): G.halka("kemer", G.boyun - y * o, .016, .0070, KR * .9)


def tulum(G, yelek, bant, kemer=None, mon=GIRDAP):
    o = G.o; alt2(G, YESIL, .80, YESIL, 1.92, TURUNCU, bol=.006); [G.uyluk_bant(sd, (.30, .37), .018, BEYAZ) for sd in ("Left", "Right")]; G.kilif(H("2A2E38"), H("2A2E38"))
    giysi(G, yelek, .0175, .002, .36, G.kalca - .060 * o, .020, on_ac=.010, bant=bant, mon=mon, mon_renk=H("C23A2E"), mon_boy=.070, mon_y=.205, hedef=6000); dik_yaka(G, yelek[0], bant, .044, .40, .70)
    if kemer is not None: G.kemer(kemer, en=.034, dy=.004)


def ss_yesil_canavar(G):
    """yeşil tulum, açık yeşil yelek (sırtta kızıl girdap, göğüs cepleri), turuncu bacak ısıtıcı, uylukta beyaz bant, kılıf, kese"""
    o = G.o; tulum(G, uclu("8DAA6E", "9FBB80", "60784A"), H("60784A"))
    for a in (-24, 24): G.cep(a, G.boyun - .215 * o, .026, .030, H("7A955E"))
    G.bP, G.bN = G.halka("kemer", G.belY - .012 * o, .010, .0050, H("60784A")); G.kese(H("4A3A30"), 180)


def ss_yesil_canavar2(G):
    """yeşil tulum, koyu yeşil yelek, kızıl kemer + beyaz toka, turuncu bacak ısıtıcı, uylukta beyaz bant"""
    tulum(G, uclu("3E8A3E", "4E9E4E", "276027"), H("276027"), kemer=H("C2322E"), mon=None)


def ss_buz_kimono(G):
    """kısa kollu lacivert kimono (krem yaka), çizgili kahve içlik kolu, geniş kahve kuşak, dize inen çizgili kahve pantolon, beyaz sargılı baldır"""
    o = G.o; KH = H("4A3A30"); alt2(G, KH, .82, KH, 1.90, BEYAZ, bol=.016); G.cizgile(("ic", "pant"), H("8C7A66"), n=34, oran=.22, kol_n=12, kol_oran=.22)
    giysi(G, uclu("26388A", "33479E", "18245E"), .0160, .014, 1.02, G.kalca - .095 * o, .026, bant=H("E8E0C8"), hedef=6000); kusak(G, H("6A4A30"), .062, aci=-20)


def ss_hime_hakama(G):
    """bol kollu altın sarısı kimono, çok geniş kızıl hakama, önde beyaz kordon fiyonk, zōri"""
    o = G.o; dar.tak(G); G.ic(H("F2EEE5"), kol=.30, yaka=.018); G.hakama(H("C8282A"), bol=.068, plise=13); G.ten_kol(1.62, 1.99); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    giysi(G, uclu("E8A82A", "F2BC45", "B07818"), .0160, .040, 1.74, G.kalca - .070 * o, .020, bant=H("F2EEE5"), hedef=6500); G.halat(H("F2EEE5"), r=.0060, y=G.belY + .010 * o, fiyonk=True, aci=0)


def ss_orman_zirh(G):
    """lacivert uzun kollu takım, kızıl göğüs zırhı (lamlı), omuz ve kol koruyucu, sırtta büyük tomar, lacivert pantolon, beyaz baldır sargısı"""
    o = G.o; L = H("232C4A"); alt2(G, L, .40, L, 1.92, BEYAZ, bol=.012); KZ, KZK = H("B32228"), H("6E1216")
    G.zirh(KZ, ust=.070, alt=-.010, lam=3, kenar=KZK, yaka=.40); G.kv, G.kW = G.zv, G.zW; G.omuzluk(KZ, kat=2, boy=.120, genis=.110, kenar=KZK); G.kolluk(KZ, 1.30, 1.88, (), pay=.0085)
    parsomen(G, G.boyun - .200 * o, .046 * o, .190 * o, 1.12)


def ss_orman_zirh_genc(G):
    """lacivert takım, haki göğüs zırhı ve dize inen lamlı ön / arka etek levhaları, krem halat kuşak, kese, baldırı açık lacivert pantolon"""
    o = G.o; L = H("232C4A"); alt2(G, L, .70, L, 1.40, H("2A2E3C"), bol=.010); HK, HKK = H("8A8C6A"), H("4E5040")
    G.zirh(HK, ust=.070, alt=-.020, lam=0, kenar=HKK, yaka=.40); G.kv, G.kW = G.zv, G.zW; G.omuzluk(HK, kat=1, boy=.090, genis=.100, kenar=HKK)
    G.kalca_levha(HK, acilar=(-35, 35, 145, -145), boy=.250, en=.090, lam=3, kenar=HKK); G.halat(H("D8C8A0"), r=.0105, y=G.belY + .004 * o, aci=25); G.bP, G.bN = G.halka("kemeri", G.belY + .004 * o, .004, .0050, H("D8C8A0")); G.kese(H("6B4A30"), 200)


def ss_soylu_pelerin(G):
    """bileğe inen beyaz uzun kimono, lacivert obi, üstünde önü açık uzun kollu koyu yeşil uzun palto"""
    o = G.o; alt2(G, H("1E2440"), .30, BEYAZ, .30, None)
    giysi(G, uclu("E6E1D5", "F2EEE5", "B7B0A2"), .0150, .004, .40, G.ay + .140 * o, .070, bant=H("E6E1D5"), hedef=6000); kusak(G, H("22285A"), .052)
    giysi(G, uclu("1E3A24", "284A2E", "112016"), .0300, .026, 1.86, G.ay + .110 * o, .095, on_ac=.090, bant=H("112016"), hedef=7000)


if __name__ == "__main__":
    calis(sys.modules[__name__])
