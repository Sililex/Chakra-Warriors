"""ss_esofman: Kuro Ressha (yalnız erkek) — 2026-12-29 SIFIRDAN, referans: dükkân fotoğrafı (v1_167).
  - beyaz tişört (siyah ince yaka biyesi)
  - önü açık siyah eşofman ceketi: bele inen, altta ve kol ağzında lastikli fitilli bant, yüksek dik yaka (içi pembe), fermuar kenarı gri,
    kolun dış yanında omuzdan bileğe pembe şerit, sırtta kızıl girdap
  - siyah jogger eşofman altı (bilekte lastik), sol uylukta iki beyaz sargı bandı + lacivert kılıf
kol_serit(): kolun dış yanı boyunca omuzdan bileğe şerit; başka setler de kullanır.
python y_ss_esofman.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_sansho import sarmal_sdf
from y_koylu5 import H

SIYAH, SIYAHK, PEMBE, BEYAZ_, KIZIL, GRI, LAC = H("1C1C20"), H("111114"), H("E04A70"), H("EEEAE2"), H("C2302E"), H("8A8A90"), H("232C48")


def kol_serit(G, W_c, renk, en=.012, t0=.05, t1=1.92, kal=.0026, kayma=0.0):
    """W_c (ceket parçası) kolunun dış yanında omuzdan bileğe şerit; kayma: öne (+) / arkaya (-) kaydırma (rad)"""
    o, j = G.o, G.j; e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]
    for sd, s_ in (("Left", 1), ("Right", -1)):
        m = G.kolda(W_c["v"], sd) & (W_c["v"][:, 0] * s_ > .05); fm = W_c["f"][m[W_c["f"]].all(1)]
        if len(fm) < 50: continue
        Yk = K.Yuzey(W_c["v"], fm); Q = []
        for t in np.linspace(t0, t1, 60):
            a_, b_ = (j[sd + "UpperArm"], j[sd + "LowerArm"]) if t <= 1 else (j[sd + "LowerArm"], j[sd + "Hand"]); tt = t if t <= 1 else t - 1
            ek = nrm((b_ - a_)[None])[0]; x_ = R(s_, 0, 0); out = nrm((x_ - ek * (ek @ x_))[None])[0]; z_ = np.cross(ek, out) * s_
            d = nrm((out * np.cos(kayma) + z_ * np.sin(kayma))[None])[0]; Q.append(a_ + (b_ - a_) * tt + d * .12 * o)
        q = Yk.yakin(np.array(Q))[0]; G.giy("serit", *Y.serit(Yk, q, en * o, kal, False, yum=2.0)[:2], renk)
    G.kv, G.kW = e


def ss_esofman(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(BEYAZ_, SIYAH, kol=.40, sargi=None, pa=.05, bol=.010, yaka=.016)
    G.halka("yaka", G.boyun - .004 * o, .008, .0055, SIYAH)
    pv = [q for q in T.parca if q["ad"] == "pant"][-1]; G.renkle(("pant",), lambda v: G.ay + .075 * o - v[:, 1], SIYAHK)   # bilek lastiği
    e = G.kv, G.kW; G.kv, G.kW = pv["v"], pv["W"]; Yp = K.Yuzey(pv["v"], pv["f"]); a_, b_ = j["LeftUpperLeg"], j["LeftLowerLeg"]; ek = nrm((b_ - a_)[None])[0]
    for t in (.40, .47): G.giy("bant", *Y.halka(T, Yp, a_ + (b_ - a_) * t, ek, .012 * o, .0050, na=60, egim=(.03, -.02), ic=.003)[:2], BEYAZ_)
    G.kv, G.kW = e
    et = G.belY - .055 * o
    G.ust("ceket", SIYAH, SIYAHK, (G.kalca - et) / o, "acik", kol=1.86, kol_gen=.008, gen=.024, ac=(.070, .085), eri=GRI, eri_en=.0055, biye_en=.0055, bel=False, ucgen=6400)
    yaka_k.yaka(G, SIYAH, PEMBE, "kisa_acik", h=.070, flare=.020, flare_on=.9, gap0=.24, gap1=.60)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    G.renkle(("ceket",), lambda v: np.where(G.kolda(v, "Left") | G.kolda(v, "Right"), -1, et + .040 * o - v[:, 1]), SIYAHK)        # altta lastikli bant
    kol_serit(G, W_c, PEMBE, en=.012)
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.yz(); e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]
    G.desen(G.cevre(np.radians([180.0]), [G.boyun - .140 * o])[0], .058, sarmal_sdf(1.9, .10), KIZIL, ad="desen", yuzey=(W_c["v"], W_c["f"]), pay=.0040)
    G.kv, G.kW = e; G.kilif(LAC, LAC)
    G.hedef.update({"serit": 1200, "desen": 1200, "ceket": 6400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_esofman", g); ss_esofman(G); G.yaz("ss_esofman", "ozgun"); print("BITTI ss_esofman", g)
