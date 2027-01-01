"""dükkân gecesi grup 3 (2026-12-29, BAŞTAN, referans = oyundaki kendi fotoğrafı): beş köyün genin takımı, Himawari Fūdo, Fuji Fūdo, Momo Uwagi
python y_dk3.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dk_ortak import *

BEYAZ = H("E8E4DA")


def yelek(G, renk, bant, mon=None, mon_renk=None, et=None, cep=True):
    o = G.o; giysi(G, renk, .0175, .002, .36, G.kalca - .060 * o if et is None else et, .020, on_ac=.010, bant=bant, mon=mon, mon_renk=mon_renk, mon_boy=.070, mon_y=.205, hedef=6000); dik_yaka(G, renk[0], bant, .044, .40, .70)
    if cep: [G.cep(a, G.boyun - .215 * o, .026, .030, renk[0] * .9) for a in (-24, 24)]


def ss_kumo_genin(G):
    """lacivert uzun kollu takım; tek omuzdan çapraz inen krem göğüs örtüsü, belde lacivert önlük; diz altında krem kaval, üstünde üç kızıl çizgi"""
    o = G.o; L = H("232A44"); alt2(G, L, 1.05, L, 1.92, None, bol=.006); G.kaval(H("DCD2BE"), H("8A8070"), t0=.08, t1=.86); [G.uyluk_bant(sd, (.62, .78), .010, BEYAZ, egim=.10) for sd in ("Left", "Right")]
    giysi(G, uclu("F2EEE6", "FAF7F0", "B8B2A6"), .0150, .002, .30, G.belY + .010 * o, .016, bant=H("A89E8A"), hedef=5000)
    kusak(G, L, .040); G.onluk_r(G.kalca - .060 * o, .110, L)
    G.renkle(("kaval",), lambda v: np.where(np.abs(np.abs(v[:, 0]) - .095 * o) < .060 * o, .006 * o - np.abs(((v[:, 0] * Y.YON["Left"] * np.sign(v[:, 0]) + .3) % (.020 * o)) - .010 * o), -1) * (v[:, 1] < G.ay + .55 * (G.diz - G.ay)) * (v[:, 2] > 0), H("B3262A"))


def ss_konoha_genin(G):
    """lacivert takım, açık yeşil yelek (sırtta kızıl girdap, göğüs cepleri), uylukta beyaz bant, kılıf, beyaz sargılı baldır"""
    L = H("232A44"); alt2(G, L, .45, L, 1.92, BEYAZ, bol=.010); [G.uyluk_bant(sd, (.30, .37), .016, BEYAZ) for sd in ("Left", "Right")]; G.kilif(H("2A2E38"), H("2A2E38"))
    yelek(G, uclu("8EAE7E", "A0C090", "62805A"), H("62805A"), GIRDAP, H("C23A2E"))


def ss_kiri_genin(G):
    """koyu kahve takım, gri-mavi çizgili kol ve baldır, leylak gri yelek: yaprak biçimli omuzluk, dize inen ön önlük"""
    o = G.o; KH = H("3A2C26"); alt2(G, KH, .75, KH, 1.92, None, bol=.010); G.cizgile(("ic",), H("7A8CA0"), n=30, oran=.45, kol_n=14, kol_oran=.45); G.renkle(("ic",), lambda v: np.where(np.abs(v[:, 0]) > .20 * o, -1, 1), KH)
    G.kaval(H("8E9EB0"), H("5A6A7C"), t0=.05, t1=.90, aci=3.1, pay=.012); G.cizgile(("kaval",), H("5A6A7C"), n=40, oran=.40)
    V = uclu("9C8E9C", "AE9FAE", "6E626E"); G.zirh(V[0], ust=.060, alt=-.030, lam=0, kenar=V[2], yaka=.42); G.kv, G.kW = G.zv, G.zW; G.omuzluk(V[0], sekil="yaprak", boy=.110, genis=.120, kenar=V[2], cik=.035)
    G.onluk_r(G.kalca - .220 * o, .085, V[0])


def ss_suna_genin(G):
    """kahve takım, koyu kahve çizgili kol, kahve kum yeleği (yan çıkıntılı omuz, göğüs cepleri, sırtta yük çantası), uylukta beyaz bant, kılıf"""
    o = G.o; KH = H("3A2C26"); alt2(G, KH, .45, KH, 1.92, BEYAZ, bol=.010); G.cizgile(("ic",), H("2A1E1A"), n=30, oran=.30, kol_n=14, kol_oran=.35); [G.uyluk_bant(sd, (.30, .37), .016, BEYAZ) for sd in ("Left", "Right")]; G.kilif(H("2A2E38"), H("2A2E38"))
    yelek(G, uclu("7A5E42", "8C6E50", "54402C"), H("54402C")); G.omuzluk(H("7A5E42"), sekil="yaprak", boy=.080, genis=.090, kenar=H("54402C"), cik=.030); G.cep(180, G.boyun - .190 * o, .070, .085, H("6A5038"))


def ss_iwa_genin(G):
    """kızıl takım (tek kol kısa), uyluk önünde koyu kızıl yama, kahve yelek (sırtta büyük cep), baldırda file"""
    o = G.o; KZ = H("B3262A"); alt2(G, KZ, .60, KZ, 1.92, None, bol=.014); G.file_bacak(H("1A1A1E"), .38, .95)
    G.renkle(("pant",), lambda v: np.where((v[:, 0] > .02 * o) & (v[:, 2] > 0) & (v[:, 1] < G.kalca - .06 * o) & (v[:, 1] > G.diz + .04 * o), 1, -1), H("7A1418"))
    yelek(G, uclu("6A4A34", "7C5A40", "4A3222"), H("4A3222"), cep=False); G.cep(180, G.boyun - .170 * o, .060, .060, H("3E3A3A")); G.cep(-20, G.boyun - .230 * o, .028, .034, H("5A3E2C"))


def ss_gunebakan(G):
    """bol sarı kısa panço (dik yaka, ipli), altında kat kat pembe etek, siyah uzun çorap"""
    o = G.o; dar.tak(G); G.ic(H("F2EEE5"), kol=.30, yaka=.018); G.pantolon(H("16161A"), G.ay + .02 * o, bol=0.0); G.ten_kol(.28, 1.99); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    giysi(G, uclu("E8909C", "F2A4AE", "B8646E"), .0160, .002, .20, G.kalca - .200 * o, .090, bant=H("F4E6DA"), hedef=5000)
    giysi(G, uclu("F2CC4A", "F8DA66", "C09A28"), .0400, .040, .95, G.kalca - .110 * o, .060, bant=H("C09A28"), hedef=6500); dik_yaka(G, H("F2CC4A"), H("C09A28"), .050, .36, .66)


def ss_lavanta_ceket(G):
    """krem uzun kollu içlik üstünde önü fermuarlı, aşağı doğru genişleyen kolsuz lavanta ceket; lacivert bol olmayan pantolon, dizde beyaz bant"""
    o = G.o; L = H("2E3A8A"); alt2(G, L, .25, H("F6F3EC"), 1.92, None, bol=.012); G.renkle(("pant",), lambda v: np.where(np.abs(v[:, 1] - (G.diz + .08 * o)) < .012 * o, 1, -1), BEYAZ)
    giysi(G, uclu("B8A2D6", "C8B4E2", "8A74A8"), .0180, .002, .36, G.kalca - .060 * o, .080, on_ac=.008, bant=H("8A74A8"), hedef=6000); dik_yaka(G, H("EDE4D2"), H("D8CCB8"), .050, .36, .66)


def ss_pembe_ceket(G):
    """kısa kollu pembe kapüşonlu ceket, altında krem uzun kol, hardal kısa şort, mor uzun çorap"""
    o = G.o; pa = alt2(G, H("D8B060"), 1.70, H("EDE4D2"), 1.92, None, bol=.016); G.pantolon(H("5A2E6A"), G.diz + .06 * o, bol=0.0) if False else None
    G.baldir_sargi(H("5A2E6A"), G.diz + .05 * o)
    giysi(G, uclu("EBB4C8", "F4C6D6", "B8849A"), .0180, .014, .62, G.belY - .030 * o, .022, on_ac=.010, bant=H("B8849A"), hedef=6000); dik_yaka(G, H("EBB4C8"), H("B8849A"), .046, .38, .68)


if __name__ == "__main__":
    calis(sys.modules[__name__])
