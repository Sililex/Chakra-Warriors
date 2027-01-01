"""ss_delta: Sankaku Tsunagi (yalnız kadın) — 2026-12-28. Kaynak: Delta (refs/anime/delta.jpg) + oyundaki tanım
("omzu açık balon kollu soluk mavi mini elbise (anahtar deliği, beyaz manşet, sırtta pembe üçgen), siyah-pembe çizgili tayt, uyluk boyu beyaz çizme").
  - SOLUK MAVİ MİNİ ELBİSE: dik boğaz, göğüste ANAHTAR DELİĞİ + aşağı inen fermuar çizgisi, OMUZ OYUĞU, BALON KOL, pembe düğmeli BEYAZ MANŞET, sırtta PEMBE ÜÇGEN
  - dikey SİYAH-PEMBE ÇİZGİLİ TAYT, UYLUK BOYU BEYAZ ÇİZME
python y_ss_delta.py f  → _tmp/kiyafet_bl/ozgun/ss_delta_f.bin, sonra bitir.sh ss_delta f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_shugonin import parca_kes
from y_ss_kimono_etek import corap

MAVI = R(.300, .450, .530); MAVIK = R(.190, .290, .360); BEYAZ_ = R(.900, .910, .920); PEMBE = R(.840, .420, .520); SIYAH = R(.120, .100, .110)


def ucgen_sdf(u, w):
    k = np.sqrt(3) / 2; return np.maximum.reduce([-w - .5, k * u + .5 * w - .5, -k * u + .5 * w - .5])


def ss_delta(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(SIYAH, G.ay - .010 * o, 0, False, False)
    def serit(v):                                                                               # taytta dikey çizgiler
        out = np.zeros(len(v))
        for sd, s_ in (("Left", 1), ("Right", -1)):
            J = [j[sd + k] for k in ("Foot", "LowerLeg", "UpperLeg")]; ys = [q[1] for q in J]
            cx = np.interp(v[:, 1], ys, [q[0] for q in J]); cz = np.interp(v[:, 1], ys, [q[2] for q in J]); m = v[:, 0] * s_ > 0
            out = np.where(m, np.sin(7 * np.arctan2(v[:, 0] - cx, v[:, 2] - cz)), out)
        return out
    G.renkle(("pant",), serit, PEMBE)
    corap(G, BEYAZ_, G.ay - .005 * o, G.diz + .120 * o, pay=.0135)
    G.ten_gogus(G.boyun - .170 * o); G.ten_kol(.04, .52)
    n0 = len(T.parca); et = G.kalca - .150 * o; yk = G.boyun - .085 * o
    G.ust("elbise", MAVI, MAVIK, (G.kalca - et) / o, "dik", kol=1.74, kol_gen=.040, gen=.004, dik=.046, bel=True, ucgen=6800)
    def oyuk(v):
        d = np.hypot(v[:, 0] / (.030 * o), (v[:, 1] - yk) / (.058 * o)) - 1; out = np.where(v[:, 2] > 0, d, 1.0)            # anahtar deliği
        for sd, s_ in (("Left", 1), ("Right", -1)):                                              # omuz oyuğu: üst kolun üst yüzü
            t, _ = T.kol_t(v, sd); a_, b_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; ay_ = a_[1] + (b_[1] - a_[1]) * np.clip(t, 0, 1)
            m = (v[:, 0] * s_ > .06) & G.kolda(v, sd); u_ = np.hypot((t - .28) / .17, np.clip((ay_ + .004 * o - v[:, 1]) / (.040 * o), 0, 9)) - 1
            out = np.where(m & (u_ < 0), -1.0, out)
        return out
    parca_kes(T, n0, oyuk)
    W_e = [q for q in T.parca if q["ad"] == "elbise"][-1]; G.yuzey(W_e["v"], W_e["f"], W_e["W"]); G.yz()
    yy = np.linspace(et + .010 * o, yk - .056 * o, 30); G.cizgi(np.full(30, 0.0), yy, MAVIK, .0030, .0020, "cizgi")
    G.desen(G.cevre(np.radians([180.0]), [G.belY + .090 * o])[0], .045, ucgen_sdf, PEMBE, ad="ucgen", yuzey=(W_e["v"], W_e["f"]), pay=.0035)
    G.kolluk(BEYAZ_, 1.70, 1.96, (), pay=.0070)
    W_m = [q for q in T.parca if q["ad"] == "kolluk"]; e = G.kv, G.kW
    for Wm in W_m:
        v = Wm["v"]; sd = "Left" if v[:, 0].mean() > 0 else "Right"; s_ = Y.YON[sd]; t, _ = T.kol_t(v, sd); G.kv, G.kW = v, Wm["W"]
        for t0 in (1.78, 1.88):
            i = np.flatnonzero(np.abs(t - t0) < .03)
            if not len(i): continue
            c = j[sd + "LowerArm"] + (j[sd + "Hand"] - j[sd + "LowerArm"]) * (t0 - 1); k = i[np.argmax((v[i] - c) @ R(s_, 0, .35))]; Z_ = nrm((v[k] - c)[None])[0]
            X_ = nrm(np.cross(UP, Z_)[None])[0]; G.disk(v[k] + Z_ * .001, X_, np.cross(Z_, X_), Z_, .0042 * o, .0040, PEMBE, ad="dugme")
    G.kv, G.kW = e
    G.hedef.update({"elbise": 6400, "ucgen": 500})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_delta", g); ss_delta(G); G.yaz("ss_delta", "ozgun"); print("BITTI ss_delta", g)
