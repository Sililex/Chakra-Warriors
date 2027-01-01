"""ss_genis_yaka: Kuro Hiroeri (erkek + kadın) — 2026-12-29, BAŞTAN. Referans: oyundaki kendi fotoğrafı (163).
  - bol siyah gömlek (kalçayı örter), dik geniş yaka, derin V boyun, yarım bol kol
  - ince altın zincir; krem bol (şalvar olmayan) baldır boyu pantolon; yeşil açık burunlu bot (ayak_bak ekler)
python y_ss_genis_yaka.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_set_shonin import govde
from y_set_shakunetsu import ekle_kat
from y_kaguya import burgu

H = K.hexc
S, SA, SG = H("22222A"), H("2E2E38"), H("121217"); KREM = H("CDC4A4"); ALTIN = H("E3B23F")


def gomlek(G):
    o, j = G.o, G.j; nz = j["Neck"][2]; et = G.kalca - .100 * o
    dip = G.boyun - .165 * o                                                                     # V boyun ucu
    vk = lambda v: np.where((v[:, 2] > nz) & (v[:, 1] > dip - .03 * o), np.abs(v[:, 0]) - .052 * o * np.clip((v[:, 1] - dip) / (G.boyun - dip), -.3, 1.3), .05)
    c, k, kd, t, ust = govde(G, "palto", .0190, .024, 1.02, et, .030, .0090, (S, SA, SG), ek=(vk,)); v, f, W, n = k
    c = ekle_kat(c, [(k, np.where(kd, -.05, .010 * o - (v[:, 1] - et)), .0022 * o, SG), (k, np.where(kd, .014 * o - (1.02 - t) * .24 * o, -.05), .0026 * o, SG),
                     (k, np.where(kd, -.05, .012 * o - vk(v)), .0026 * o, SG)])
    G.T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = 6500


def ss_genis_yaka(G):
    o, j = G.o, G.j; dar.tak(G); pa = G.ay + .42 * (G.diz - G.ay)
    G.ic(S, kol=.30, yaka=.004); G.pantolon(KREM, pa, bol=.020); G.ten_kol(.92, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); gomlek(G); G._dn = None; G.yz()
    G._kum = G.carp[-1]; n0 = len(G.T.parca); G.yaka(S, SG, .055, .45, .80)
    nk = j["Neck"]; y0, y1 = G.boyun - .030 * o, G.boyun + .055 * o                              # yaka ağzı boyna yaklaştırılır
    for q in G.T.parca[n0:]:
        w = np.array(q["v"], float); t = np.clip((w[:, 1] - y0) / (y1 - y0), 0, 1); d = w[:, [0, 2]] - [nk[0], nk[2] - .004]; r = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        w[:, [0, 2]] -= d / r[:, None] * (.026 * o * t ** 1.3)[:, None]; q["v"] = w; print("yaka parcasi", q["ad"])
    G.yz(); r = .0026 * o; a = np.linspace(0, 2 * np.pi, 120, endpoint=False); P = Y.yumusat(G.cevre(a, G.boyun - .012 * o - .065 * o * np.clip(np.cos(a), 0, 1) ** 6), 3, True)
    P = P[np.isfinite(P).all(1)]
    if len(P) > 20: N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); burgu(G, "zincir", P + N * r * 1.2, r, ALTIN, kapali=True, adim=1.2, W_=G.bel_kop); G.hedef["zincir"] = 900


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_genis_yaka", g); ss_genis_yaka(G); G.yaz("ss_genis_yaka", "ozgun"); print("BITTI", g)
