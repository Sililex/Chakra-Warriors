"""ss_seytan: Akuma Fūdo (yalnız erkek) — 2026-12-28. Kaynak: Daemon (refs/anime/daemon.jpg) + oyundaki tanım
("yeşil tişört üstüne çivili kısa kırmızı kapüşonlu (yıldız uçlu fermuar), gri çizgili kemer ve zincir, çivili kırmızı diz şortu, siyah sandalet").
  - YEŞİL TİŞÖRT
  - KISA KIRMIZI KAPÜŞONLU: belin üstünde biter, önde fermuar + YILDIZ uçlu çekecek, omuz hattında ÇİVİ dizisi, sırtta yatan KAPÜŞON
  - GRİ ÇİZGİLİ KEMER + yana sarkan ZİNCİR; paçası ÇİVİLİ KIRMIZI DİZ ŞORTU
kapuson(), civi_halka(): başka setler de kullanır.
python y_ss_seytan.py m  → _tmp/kiyafet_bl/ozgun/ss_seytan_m.bin, sonra bitir.sh ss_seytan m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_kaguya import burgu

YESIL = R(.300, .640, .520); KIRMIZI = R(.540, .100, .120); KIRMIZIK = R(.340, .050, .070); GRI = R(.520, .520, .540); GRIK = R(.300, .300, .320)
METAL_ = R(.720, .720, .750)


def yildiz_sdf(u, w):
    th = np.arctan2(w, u); rho = np.hypot(u, w); k = (.5 + .5 * np.cos(5 * (th - np.pi / 2))) ** 2; return rho - (.36 + .58 * k)


def kapuson(G, W_k, renk, boy=.170, yari=74, kal=.0045, nr=14, na=22):
    """sırtta yatan kapüşon: boyun arkasından aşağı, ortası kabarık, ucu yuvarlak"""
    o, j = G.o, G.j; zc = j["Neck"][2]; rows = []
    for k in range(nr):
        s_ = k / (nr - 1); y = G.boyun + .012 * o - boy * o * s_; gen = yari * (1 - .82 * s_ ** 1.6) + 4
        A = 180 + np.linspace(-gen, gen, na); P = G.cevre(np.radians(A), np.full(na, y)); ok = np.isfinite(P).all(1)
        if not ok.all(): P[~ok] = np.nan; P = np.array([np.interp(np.arange(na), np.flatnonzero(ok), P[ok, c]) for c in range(3)]).T
        N = nrm((P - [0, y, zc]) * [1, 0, 1]); cth = np.cos(np.radians(np.linspace(-90, 90, na)))
        rows.append(P + N * ((.006 + .026 * np.sin(np.pi * min(1, s_ * 1.25)) * cth ** .7) * o)[:, None])
    e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]; vv, ff = Y.levha(np.array(rows), kal); G.giy("kapuson", vv, ff, renk); G.kv, G.kW = e; G.hedef["kapuson"] = 1600


def civi_halka(G, W_p, sd, y, n, renk, r=.0050):
    """W_p giysisinin sd bacağını y yüksekliğinde saran çivi dizisi"""
    o, j = G.o, G.j; v = W_p["v"]; s_ = Y.YON[sd]; c = j[sd + "UpperLeg"] + (j[sd + "LowerLeg"] - j[sd + "UpperLeg"]) * np.clip((j[sd + "UpperLeg"][1] - y) / (j[sd + "UpperLeg"][1] - j[sd + "LowerLeg"][1]), 0, 1)
    m = (np.abs(v[:, 1] - y) < .006 * o) & (v[:, 0] * s_ > .004); q = v[m]
    if len(q) < 10: return
    a = np.arctan2(q[:, 0] - c[0], q[:, 2] - c[2]); e = G.kv, G.kW; G.kv, G.kW = W_p["v"], W_p["W"]
    for t in np.linspace(-np.pi, np.pi, n, endpoint=False):
        i = np.flatnonzero(np.abs(np.angle(np.exp(1j * (a - t)))) < .25)
        if not len(i): continue
        p = q[i[np.argmax(np.hypot(q[i, 0] - c[0], q[i, 2] - c[2]))]]; Z_ = nrm(((p - c) * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_)
        G.disk(p + Z_ * .001, X_, UP, Z_, r * o, .0055, renk, ad="civi")
    G.kv, G.kW = e


def ss_seytan(G):
    o, T, j = G.o, G.T, G.j
    pa = 1.06; dar.tak(G); G.alt(YESIL, KIRMIZI, kol=.40, sargi=None, pa=pa, bol=.007, yaka=.014)
    G.ten_bacak(G.ay + .030 * o, G.ay + (pa + .03) * (G.diz - G.ay))
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]; hem = G.ay + pa * (G.diz - G.ay)
    for sd in ("Left", "Right"): civi_halka(G, W_p, sd, hem + .022 * o, 12, METAL_)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])
    by = G.belY - .045 * o; P, N = G.halka("kemer", by, .030, .0090, GRI)
    for dy in (-.008, .008): G.halka("kemer", by + dy * o, .0040, .0102, GRIK)
    G.yz(); t = np.linspace(0, 1, 40); A = np.radians(-18 - 96 * t); yy = by - .012 * o - .085 * o * np.sin(np.pi * t)     # sağ yana sarkan zincir
    Q = G.cevre(A, yy); ok = np.isfinite(Q).all(1); Q = Q[ok]; Nq = nrm((Q - [0, 0, j["Hips"][2]]) * [1, 0, 1])
    burgu(G, "zincir", Q + Nq * .010 * o, .0026 * o, METAL_, kollar=2, adim=.7, W_=G.bel_kop)
    et = G.belY - .008 * o                                                                    # (açık kesim için etek ucu belin altında olmalı)
    G.ust("kapusonlu", KIRMIZI, KIRMIZIK, (G.kalca - et) / o, "acik", kol=1.90, kol_gen=.020, gen=.026, ac=(.034, .080), eri=GRIK, eri_en=.0050, biye_en=.0060, bel=False, ucgen=6400)
    yaka_k.yaka(G, KIRMIZI, KIRMIZIK, "kisa_acik", h=.034, pay=.008)
    W_k = [q for q in T.parca if q["ad"] == "kapusonlu"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.yz()
    G.desen(G.cevre(np.radians([-15.0]), [G.belY + .040 * o])[0], .016, yildiz_sdf, METAL_, ad="yildiz", yuzey=(W_k["v"], W_k["f"]), pay=.0040)
    for sx in (-1, 1):
        for a in (34, 46, 58, 70, 82):
            y = G.boyun - .040 * o - .010 * o * (a - 34) / 48
            if np.isfinite(G.cevre(np.radians(sx * a), y)).all(): G.dugme(sx * a, y, .0048 * o, METAL_, kal=.0050)
    kapuson(G, W_k, KIRMIZI * .96)
    G.hedef.update({"kapusonlu": 6400, "zincir": 900, "civi": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_seytan", g); ss_seytan(G); G.yaz("ss_seytan", "ozgun"); print("BITTI ss_seytan", g)
