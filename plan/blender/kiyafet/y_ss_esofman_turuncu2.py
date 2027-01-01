"""ss_esofman_turuncu2: Daidai Undōgi — 2026-12-28. Kaynak: yetişkin Naruto gündelik hali (refs/anime/naruto.jpg yüz) + oyundaki tanım ("beyaz tişört üstüne
önü açık somon kapüşonlu ceket, bol koyu gri eşofman altı"). Eşofman altı kurala göre hafif bol (8 mm).
  - BEYAZ TİŞÖRT
  - ÖNÜ AÇIK SOMON KAPÜŞONLU CEKET: sırtta yatan kapüşon, önde iki beyaz kapüşon ipi, bel ve kol ağzı lastiği
  - KOYU GRİ EŞOFMAN ALTI (hafif bol, bilekte lastik)
python y_ss_esofman_turuncu2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_esofman_turuncu2_<g>.bin, sonra bitir.sh ss_esofman_turuncu2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_seytan import kapuson
from y_ss_esofman_yirtik import uzuv_halka

BEYAZ_ = R(.910, .910, .900); SOMON = R(.900, .520, .400); SOMONK = R(.700, .360, .270); KGRI = R(.240, .245, .260)


def ss_esofman_turuncu2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(BEYAZ_, KGRI, kol=.30, sargi=None, pa=.06, bol=.008, yaka=.020)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.92, .022, KGRI * .85, kal=.0050, yuk=.0016)   # bilek lastiği
    et = G.kalca - .030 * o
    G.ust("ceket", SOMON, SOMONK, (G.kalca - et) / o, "acik", kol=1.84, kol_gen=.010, gen=.018, kat=.012, ac=(.070, .085), eri=SOMON * .96, eri_en=.010, biye_en=.0045, bel=False, ucgen=6600)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.80, .026, SOMONK, kal=.0050, yuk=.0016)   # kol ağzı lastiği
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    kapuson(G, W_c, SOMON * .95)                                                                      # sırtta kapüşon
    for sg in (-1, 1):                                                                                # kapüşon ipleri
        p0 = G.cevre(np.radians([sg * 22.0]), [G.boyun - .010 * o])[0]
        if np.isfinite(p0).all():
            X_, Z_ = G.yon(sg * 22.0); P = np.array([p0 + Z_ * (.008 + .003 * k) * o - UP * k * .016 * o for k in range(9)]); G.tel(P, .0022 * o, BEYAZ_, "ip", False)
    G.hedef.update({"ceket": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_esofman_turuncu2", g); ss_esofman_turuncu2(G); G.yaz("ss_esofman_turuncu2", "ozgun"); print("BITTI ss_esofman_turuncu2", g)
