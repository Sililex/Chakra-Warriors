"""ss_kod: Kokuin Shōzoku (yalnız erkek) — 2026-12-28. Kaynak: Code (refs/anime/code.jpg) + oyundaki tanım
("lila çan manşetli dik yakalı koyu gömlek, solda lila şeritli siyah takım yeleği ve beyaz kravat, lila çan paçalı siyah pantolon, siyah sandalet").
  - DİK YAKALI KOYU GÖMLEK, bilekte açılan LİLA ÇAN MANŞET
  - SİYAH TAKIM YELEĞİ: önde V, dört düğme, sol önde dikey LİLA ŞERİT; altında BEYAZ KRAVAT
  - SİYAH PANTOLON, bilekte açılan LİLA ÇAN PAÇA
can(): uzvun ekseni boyunca giderek açılan çan biçimli manşet / paça; başka setler de kullanır.
python y_ss_kod.py m  → _tmp/kiyafet_bl/ozgun/ss_kod_m.bin, sonra bitir.sh ss_kod m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KOYU = R(.200, .180, .240); SIYAH = R(.090, .085, .100); SIYAHK = R(.050, .048, .058); LILA = R(.660, .560, .820); BEYAZ_ = R(.920, .920, .930); METAL_ = R(.560, .560, .600)


def can(G, A, B, t0, t1, p0, p1, renk, ad="manset", na=44, nt=12, kal=.0030):
    """A→B ekseninde t0..t1 arası çan: bedene uzaklık + p0'dan p1'e (karesel) açılan pay"""
    o, T = G.o, G.T; e_ = nrm((B - A)[None])[0]; ref = R(0, 0, 1) if abs(e_[2]) < .9 else R(1, 0, 0)
    x0 = nrm(np.cross(e_, ref)[None])[0]; y0 = np.cross(e_, x0); ang = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.outer(np.cos(ang), x0) + np.outer(np.sin(ang), y0); rows = []
    for k, t in enumerate(np.linspace(t0, t1, nt)):
        c = A + (B - A) * t; d = T.Y.isin(np.tile(c, (na, 1)), D, .25)[0]; ok = np.isfinite(d)
        d = np.where(ok, d, np.median(d[ok]) if ok.any() else .04 * o); d = Y.g1(d, 2, mode="wrap"); s_ = k / (nt - 1)
        rows.append(c + D * (d + (p0 + (p1 - p0) * s_ ** 2) * o)[:, None])
    Gd = np.array(rows); Gd = np.concatenate([Gd, Gd[:, :1]], 1); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    vv, ff = Y.levha(Gd, kal); G.giy(ad, vv, ff, renk); G.kv, G.kW = e; G.hedef[ad] = 1600


def kravat_sdf(u, w):
    hw = .070 + .060 * np.clip((.70 - w) / 1.5, 0, 1); hw = np.where(w < -.80, hw * np.clip((w + .98) / .18, 0, 1), hw)
    bicak = np.maximum.reduce([np.abs(u) - hw, w - .70, -.98 - w])
    dugum = np.maximum(np.abs(u) - (.085 - .025 * np.clip((.90 - w) / .18, 0, 1)), np.abs(w - .81) - .09)
    return np.minimum(bicak, dugum)


def ss_kod(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(KOYU, SIYAH, kol=1.80, sargi=None, pa=.04, bol=.007, yaka=.056)
    for sd in ("Left", "Right"):
        can(G, j[sd + "LowerArm"], j[sd + "Hand"], .66, 1.04, .008, .030, LILA, "manset")
        can(G, j[sd + "LowerLeg"], j[sd + "Foot"], .52, .90, .021, .044, LILA, "paca")
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.yz()
    G.desen(G.cevre(np.radians([0.0]), [G.boyun - .095 * o])[0], .100, kravat_sdf, BEYAZ_, ad="kravat", yuzey=(W_i["v"], W_i["f"]), pay=.0035)
    et = G.belY - .075 * o
    G.ust("yelek", SIYAH, SIYAHK, (G.kalca - et) / o, "acik", kol=0, gen=.016, ac=(.008, .072), eri=SIYAH * 1.3, eri_en=.0080, biye_en=.0050, yirt=.0, bel=False, ucgen=5600)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    yy = np.linspace(et + .012 * o, G.boyun - .030 * o, 30); G.cizgi(np.full(30, 34.0), yy, LILA, .012, .0024, "cizgi")
    for k in range(4): G.dugme(-4, G.belY - .055 * o + k * .040 * o, .0055 * o, METAL_, kal=.0040)
    G.hedef.update({"yelek": 5600, "kravat": 700})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kod", g); ss_kod(G); G.yaz("ss_kod", "ozgun"); print("BITTI ss_kod", g)
