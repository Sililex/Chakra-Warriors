"""ss_yeni_nesil: Shinsedai Jōnin (yalnız erkek) — 2026-12-28. Kaynak: yetişkin Konohamaru (refs/anime/konohamaru.jpg: boyunda kalın mavi atkı) + oyundaki tanım
("kolu kıvrık lacivert gömlek, yakasız düz panelli yeni nesil yeşil yelek (perçinli omuzluk, belde bant, önlük), boyunda yandan düğümlü mavi atkı, sol kolda
kırmızı bant, bilekte toplanan lacivert pantolon, siyah alçak sandalet").
  - KOLU KIVRIK LACİVERT GÖMLEK, SOL KOLDA KIRMIZI BANT
  - YAKASIZ DÜZ PANELLİ YENİ NESİL YEŞİL YELEK: dikey panel dikişleri, PERÇİNLİ OMUZLUK, belde koyu BANT, önde ÖNLÜK
  - boyunda YANDAN DÜĞÜMLÜ MAVİ ATKI; BİLEKTE TOPLANAN LACİVERT PANTOLON
python y_ss_yeni_nesil.py m  → _tmp/kiyafet_bl/ozgun/ss_yeni_nesil_m.bin, sonra bitir.sh ss_yeni_nesil m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kenshi import sarili_bez
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.120, .150, .260); LACK = R(.070, .085, .160); YESIL = R(.345, .490, .340); YESILK = R(.230, .340, .230); MAVI = R(.160, .380, .640); KIRMIZI = R(.450, .085, .095); METAL_ = R(.620, .630, .660)


def ss_yeni_nesil(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(1.30, 1.99); G.ic(LAC, kol=1.40, yaka=.020)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_i, sd, "kol", 1.36, .026, LAC * 1.08, kal=.0070, yuk=.0020)   # kıvrık kol
    uzuv_halka(G, W_i, "Left", "kol", .58, .030, KIRMIZI, kal=.0040, yuk=.0012)                         # sol kolda kırmızı bant
    G.pantolon(LAC, G.ay + .040 * o, .024, True, False)                                  # bol pantolon, bilekte toplanır
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.92, .022, LACK, kal=.0050, yuk=.0016)  # bilekte toplanan paça
    G.ust("yelek", YESIL, YESILK, (G.kalca - (G.belY - .105 * o)) / o, "dik", kol=0, gen=.008, dik=-.010, kat=.012, bel=True, ucgen=6000)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    for a in (0,): G.cizgi(np.full(20, float(a)), np.linspace(G.boyun - .060 * o, G.belY - .020 * o, 20), YESILK, .0075, .0030, "panel")   # ortadaki fermuar
    G.halka("bant", G.belY - .035 * o, .058, .0080, YESIL * 1.16)                                      # geniş açık yeşil kemer
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.omuzluk(YESIL * 1.08, sekil="yuvarlak", kat=1, boy=.062, genis=.080, kenar=YESILK, cik=.002)      # omza yatık küçük kapaklar
    for sd in ("Left", "Right"):
        a_ = j[sd + "UpperArm"]; s_ = Y.YON[sd]
        for dz in (-.022, .022): G.giy("percin", *Y.kutu(a_ + R(s_ * .010 * o, .052 * o, dz * o), R(1, 0, 0), UP, R(0, 0, 1), .0045 * o, .0030 * o, .0045 * o, .0015 * o), METAL_)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.atki(MAVI, .040, (), dy=.012)                                                                   # boyunda kalın sargı
    kok = R(-.078 * o, G.boyun + .012 * o, j["Neck"][2] + .030 * o)                                  # sağ yandaki düğümün iki sivri kulağı
    for yon_, boy_ in ((R(-1.0, .42, .05), .105), (R(-.95, -.20, .12), .085)):
        d = yon_ / np.linalg.norm(yon_); u = np.linspace(0, 1, 12)[:, None]; en = np.cross(d, R(0, 0, 1)); en = en / np.linalg.norm(en)
        M = kok + d * u * boy_ * o; w = (.018 * np.sin(np.pi * np.clip(u * .82 + .14, 0, 1))) * o * (1 - u ** 4 * .92)
        Gz = np.stack([M + en * w * q for q in (-1, -.35, .35, 1)], 1); G.giy("atki_uc", *Y.levha(Gz, .0050), MAVI)
    G.hedef.update({"yelek": 5800, "atki_uc": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yeni_nesil", g); ss_yeni_nesil(G); G.yaz("ss_yeni_nesil", "ozgun"); print("BITTI ss_yeni_nesil", g)
