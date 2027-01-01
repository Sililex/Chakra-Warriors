"""ss_metal_canavar: Hagane Midori (yalnız erkek) — 2026-12-28. Kaynak: Metal Lee (refs/anime/lee.jpg: yeşil boğazlı tulum) + oyundaki tanım ("uzun kollu yeşil tulum,
turuncu kalın boyunluk ve tozluk, belde metal plakalı koyu gri alın koruyucu kemer, sargılı ön kollar ve eller, uylukta kılıf"). Sargılar oyunun sargı sisteminden.
  - UZUN KOLLU YEŞİL TULUM (dar, bileğe kadar)
  - TURUNCU KALIN BOYUNLUK; incikte TURUNCU TOZLUK (üstü kıvrık bant)
  - belde KOYU GRİ ALIN KORUYUCU KEMERİ, önde METAL PLAKA (perçinli); uylukta kılıf
python y_ss_metal_canavar.py m  → _tmp/kiyafet_bl/ozgun/ss_metal_canavar_m.bin, sonra bitir.sh ss_metal_canavar m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

YESIL = R(.180, .420, .260); TURUNCU = R(.900, .450, .120); KGRI = R(.200, .205, .220); METAL_ = R(.640, .650, .680); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_metal_canavar(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(YESIL, kol=1.88, yaka=.050)
    G.pantolon(YESIL * .96, G.ay + .020 * o, 0, False, False); G.kilif(SARGI_, KOMUR_)
    corap(G, TURUNCU, G.ay - .005 * o, G.ay + .52 * (G.diz - G.ay), pay=.0150)                    # turuncu tozluk
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_s, sd, "bacak", 1.49, .022, TURUNCU * .90, kal=.0060, yuk=.0018)   # kıvrık üst bant
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.atki(TURUNCU, .032, (), dy=-.004)                                                                # kalın boyunluk
    P, N = G.halka("kemer", G.belY - .030 * o, .034, .0060, KGRI)                                    # alın koruyucu kemeri
    p, X_, Z_ = G._yer(P, N, 0); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    c = p + Z_ * .006 * o; G.giy("plaka", *Y.kutu(c, X_, UP, Z_, .070 * o, .040 * o, .006 * o, .004 * o), METAL_)
    for sx in (-1, 1):
        for sy in (-1, 1): G.giy("percin", *Y.kutu(c + X_ * sx * .058 * o + UP * sy * .013 * o + Z_ * .004 * o, X_, UP, Z_, .004 * o, .004 * o, .003 * o, .0015 * o), METAL_ * .8)
    G.kv, G.kW = e
    G.hedef.update({"kemer": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_metal_canavar", g); ss_metal_canavar(G); G.yaz("ss_metal_canavar", "ozgun"); print("BITTI ss_metal_canavar", g)
