"""ss_esofman_yirtik: Yabureta Ressha — 2026-12-28. Kaynak: Boruto (refs/anime/boruto.jpg, başlangıç bölümü kıyafeti) + oyundaki tanım
("yırtık beyaz tişört üstüne eteği dişli yırtık siyah eşofman ceketi (kollarda kırmızı bantlar), kahve kemer, paçası kırmızı bantlı siyah eşofman altı, kahve bot").
  - etek ucu yırtık BEYAZ TİŞÖRT
  - önü açık SİYAH CEKET: eteği DİŞLİ YIRTIK, alçak dik yaka, üst ve ön kolda KIRMIZI BANT
  - KAHVE KEMER; siyah eşofman altı (hafif pay), paçada kırmızı bant
uzuv_halka(): giysinin kol / bacak yüzeyine oturan halka (yalnız o uzvun yüzü; gövdeye çarpmaz). Başka setler de kullanır.
python y_ss_esofman_yirtik.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_esofman_yirtik_<g>.bin, sonra bitir.sh ss_esofman_yirtik mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_kumo_kunoichi import kat_kes

SIYAH = R(.100, .100, .115); SIYAHK = R(.060, .060, .070); KIZIL = R(.720, .150, .150); BEYAZ_ = R(.880, .890, .910); BEYAZK = R(.660, .670, .700); KAHVE = R(.360, .250, .160); GRI = R(.400, .400, .420)


def uzuv_halka(G, W_p, sd, uzuv, t, en, renk, kal=.0040, yuk=.0012, egim=(0, 0)):
    """W_p giysisinin sd kolunda (uzuv='kol', t 0 omuz..2 bilek) ya da bacağında (uzuv='bacak', t 0 kalça..2 bilek) halka"""
    o, j = G.o, G.j; s_ = Y.YON[sd]; v, f = W_p["v"], W_p["f"]
    if uzuv == "kol": a_, b_ = (j[sd + "UpperArm"], j[sd + "LowerArm"]) if t <= 1 else (j[sd + "LowerArm"], j[sd + "Hand"]); m = G.kolda(v, sd) & (v[:, 0] * s_ > .05)
    else: a_, b_ = (j[sd + "UpperLeg"], j[sd + "LowerLeg"]) if t <= 1 else (j[sd + "LowerLeg"], j[sd + "Foot"]); m = (v[:, 0] * s_ > .004) & (v[:, 1] < G.kalca - .02 * o)
    fm = f[m[f].all(1)]
    if len(fm) < 30: return
    tt = t if t <= 1 else t - 1; e = G.kv, G.kW; G.kv, G.kW = v, W_p["W"]
    G.giy("bant", *Y.halka(G.T, K.Yuzey(v, fm), a_ + (b_ - a_) * tt, nrm((b_ - a_)[None])[0], en * o, kal, yuk=yuk, na=60, egim=egim, ic=.003)[:2], renk); G.kv, G.kW = e


def disli(G, et, gen, dis=9, faz=0.0):
    """açıya göre dişli (testere) etek ucu kesimi"""
    cz = G.j["Hips"][2]
    def fn(v):
        a = np.arctan2(v[:, 0], v[:, 2] - cz) * dis / (2 * np.pi) + faz; tri = np.abs((a % 1.0) - .5) * 2           # 0..1 diş
        return v[:, 1] - (et + gen * G.o * tri)
    return fn


def ss_esofman_yirtik(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(BEYAZ_, SIYAH * 1.05, kol=0, sargi=None, pa=.08, bol=.008, yaka=.012)
    W_pn = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_pn, sd, "bacak", 1.80, .024, KIZIL)        # paçada kırmızı bant
    G.halka("kemer", G.belY - .035 * o, .024, .0090, KAHVE)
    kat_kes(G, disli(G, G.kalca - .060 * o, .030, 11, .3), "tisort", BEYAZ_, BEYAZK, (G.kalca - (G.kalca - .100 * o)) / o, "dik", kol=.40, kol_gen=.010, gen=.012, dik=-.010, bel=False, ucgen=5200)
    et = G.kalca - .060 * o
    kat_kes(G, disli(G, et, .060, 9), "ceket", SIYAH, SIYAHK, (G.kalca - (et - .010 * o)) / o, "acik", kol=1.88, kol_gen=.016, gen=.024, ac=(.070, .080), eri=GRI, eri_en=.0060, biye_en=.0060, yirt=.0, bel=False, ucgen=6400)
    yaka_k.yaka(G, SIYAH, SIYAH * 1.3, "kisa_acik", h=.036, gap1=.50)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"):
        for t in (.58, 1.45): uzuv_halka(G, W_c, sd, "kol", t, .030, KIZIL)                 # kollarda kırmızı bant
    G.hedef.update({"ceket": 6000, "tisort": 4400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_esofman_yirtik", g); ss_esofman_yirtik(G); G.yaz("ss_esofman_yirtik", "ozgun"); print("BITTI ss_esofman_yirtik", g)
