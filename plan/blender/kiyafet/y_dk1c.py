"""dükkân gecesi grup 1 (2026-12-29, BAŞTAN, referans = oyundaki kendi fotoğrafı): Kemuri Jōnin, Kuro Ressha (1-2-yırtık), Shoku Haori, Ne no Osa, Akasuna Gaitō, Suna Kodomo
python y_dk1.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ, PEMBE, SIYAH3 = H("E8E4DA"), H("D2456A"), uclu("222226", "2F2F35", "131316")


def ss_sigara_jonin(G):
    """lacivert uzun kollu takım, zeytin yelek (dik yaka, göğüs cepleri, sırtta kızıl girdap), üst kolda beyaz sargı ve omuzda girdap, belde beyaz peştamal"""
    o = G.o; L = H("1F2A44"); alt2(G, L, .30, L, 1.92, BEYAZ, bol=.008); kolda_desen(G, GIRDAP, H("B8382E"), .032)
    G.pazu_sargi(BEYAZ, .46, .84, 5)
    def peştamal(u, w): ucgen = np.maximum(np.abs(u) - .95 * (w + 1.0) / 1.9, np.maximum(w - .95, -w - .98)); return np.where(np.hypot(u, w - .40) < .30, .02 - np.abs(np.hypot(u, w - .40) - .20) + .0, ucgen)
    G.desen(R(0, G.kalca - .070 * o, .30), .085, peştamal, BEYAZ, yuzey=G.yuzey_ad("pant"), pay=.0050, kal=.0030); G.desen(R(0, G.kalca - .040 * o, .30), .022, lambda u, w: np.abs(np.hypot(u, w) - .70) - .22, H("B8382E"), yuzey=G.yuzey_ad("pant"), pay=.0085)
    giysi(G, uclu("5B6247", "6C7457", "3C412E"), .0175, .002, .36, G.kalca - .070 * o, .020, on_ac=.010, bant=H("3C412E"), mon=GIRDAP, mon_renk=H("B8382E"), mon_boy=.072, mon_y=.205, hedef=6000)
    dik_yaka(G, H("5B6247"), H("3C412E"), .042, .40, .70)
    for a in (-24, 24): G.cep(a, G.boyun - .215 * o, .026, .030, H("4E5540"))


def ceket(G, renk, et, bant, mon_renk, on_ac=.040, KOL=1.74):
    giysi(G, renk, .0160, .012, KOL, et, .014, on_ac=on_ac, bant=bant, mon=GIRDAP, mon_renk=mon_renk, mon_boy=.064, mon_y=.200, hedef=6000)


def ss_esofman(G):
    """siyah eşofman: önü açık fermuarlı ceket, kollarda pembe şerit, içi pembe dik yaka, sırtta pembe girdap; beyaz tişört, siyah pantolon, uylukta beyaz bant"""
    o = G.o; alt2(G, H("1E1E22"), .20, BEYAZ, .30, None); G.uyluk_bant("Left", (.34, .40), .018, BEYAZ); G.kilif(H("1F2638"), H("1F2638"))
    ceket(G, SIYAH3, G.kalca - .020 * o, H("1A1A1E"), PEMBE); kol_seridi(G, PEMBE); dik_yaka(G, H("222226"), PEMBE)


def ss_esofman2(G):
    """kısa siyah ceket (pembe biye, sırtta girdap) altında uyluğa inen beyaz uzun tişört, zincir, diz altı siyah pantolon pembe paça"""
    o = G.o; pa = alt2(G, H("1E1E22"), .55, BEYAZ, .30, None); G.renkle(("pant",), lambda v: pa + .022 * o - v[:, 1], PEMBE); G.kilif(H("6B4A30"), H("6B4A30"))
    giysi(G, uclu("E6E1D5", "F2EEE5", "B7B0A2"), .0140, .010, .55, G.kalca - .150 * o, .030, yan_ac=G.kalca - .060 * o, bant=H("E6E1D5"), hedef=5000)
    ceket(G, SIYAH3, G.belY + .010 * o, PEMBE, PEMBE, on_ac=.060); kol_seridi(G, PEMBE, .006); dik_yaka(G, H("222226"), PEMBE, .040); zincir(G, H("C9CDD2"))


def ss_esofman_yirtik(G):
    """yıpranmış siyah ceket (üst kolda iki kızıl bant, sırtta kızıl girdap), beyaz uzun tişört, siyah pantolon, uzun kahve çizme"""
    o = G.o; K_ = H("B3262A"); alt2(G, H("1E1E22"), .45, BEYAZ, .30, None)
    giysi(G, uclu("E6E1D5", "F2EEE5", "B7B0A2"), .0140, .010, .55, G.kalca - .100 * o, .024, bant=H("E6E1D5"), hedef=5000)
    ceket(G, SIYAH3, G.kalca - .030 * o, H("1A1A1E"), K_, on_ac=.050); [G.kol_serit(("palto",), t, K_, .022) for t in (.50, .64)]; dik_yaka(G, H("222226"), H("222226"), .040)


def ss_yemek(G):
    """önü açık yeşil kısa kollu haori, göğsünde halka içinde 食 olan beyaz tişört, kızıl kemer, dize inen bordo pantolon"""
    o = G.o; alt2(G, H("5A2424"), .95, BEYAZ, .45, KREM, bol=.010); y = yazi_sdf("食", kalin=3)
    G.desen(R(0, G.boyun - .150 * o, .30), .055, lambda u, w: np.minimum(np.abs(np.hypot(u, w) - .88) - .09, y(u * 1.45, w * 1.45) / 1.45), H("B8322E"), yuzey=G.yuzey_ad("ic"), pay=.0040)
    kusak(G, H("B8322E"), .024); giysi(G, uclu("2F7A3A", "3D9149", "1E5226"), .0300, .022, 1.05, G.kalca - .060 * o, .030, on_ac=.105, bant=H("1E5226"), hedef=6000)


def ss_kok_reisi(G):
    """bol kollu beyaz kimono, lavanta obi, siyah hakama, zōri"""
    o = G.o; dar.tak(G); G.ic(H("E8E3D6"), kol=.30, yaka=.018); G.hakama(H("1D1D22"), bol=.034, plise=11); G.ten_kol(1.60, 1.99); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    giysi(G, uclu("E8E3D6", "F4F0E7", "B8B1A2"), .0170, .034, 1.72, G.kalca - .095 * o, .022, bant=H("CFC8B8"), hedef=6500); kusak(G, H("9C88B0"), .052, aci=-25)


def ss_kizil_palto(G):
    """baldıra inen kızıl dik yakalı palto: önü düğmeli, belden aşağı açık, iki kahve kemer, siyah kol ağzı; siyah pantolon"""
    o = G.o; alt2(G, H("1E1E24"), .35, H("1E1E24"), .30, None)
    giysi(G, uclu("8E1E22", "A62A2E", "5E1216"), .0190, .012, 1.88, G.diz - .170 * o, .060, yirt=(0.0, G.belY - .020 * o, .22), bant=H("5E1216"), hedef=7000)
    G.kol_serit(("palto",), 1.86, H("1A1A1E"), .06); dik_yaka(G, H("8E1E22"), H("5E1216"), .046, .30, .56)
    for y in (.17, .12, .07, .02): G.dugme(0, G.belY + y * o, .0058, H("2A1A16"), .0030)
    G.kemer(H("8A5A2C"), en=.024, dy=.020); G.halka("kemeri", G.belY - .032 * o, .020, .0060, H("8A5A2C"))


def ss_kum_cocuk(G):
    """koyu kahve kısa kollu tunik, tek omuzdan inen beyaz kumaş, çapraz kahve kayışlar, bol olmayan kahve pantolon, bilekte krem sargı, kese"""
    o = G.o; alt2(G, H("3A2A24"), .40, H("3A2A24"), .30, KREM, bol=.008)
    giysi(G, uclu("4A3A32", "5A483E", "2E241F"), .0150, .010, .52, G.kalca - .085 * o, .022, bant=H("6A5446"), hedef=6000)
    G.capraz_bant(H("E3DCCB"), en=.050); G.capraz_bant(H("7A5236"), en=.018, ters=True); kemer_kese(G, H("7A5236"), .024, kese=H("7A5236"), aci=200)


if __name__ == "__main__":
    calis(sys.modules[__name__])
