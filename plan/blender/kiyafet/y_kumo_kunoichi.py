"""set_kumo_kunoichi: Kumo Kunoichi Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Samui (refs/kiyafet/samui/Samui_full_body.png, Samui.png, Team_Samui.PNG).
  - GRİ KISA ELBİSE: geniş kısa kollu, önü çapraz kapanan derin V yaka (altında koyu file içlik), etek ucu çapraz (sol yanı uzun) koyu eteğin üstüne düşer
  - belde Kumo usulü BEYAZ GENİŞ KUŞAK-YELEK: göğüs altından bele, üst kenarı çapraz, bej çapraz çizgi
  - koyu gri kısa etek (uyluk ortası, sarılı, sallanır), çıplak bacak
  - bilekte BORDO KOL BANDI; dizin altına çıkan koyu gri uzun konç, önde V oyuk
python y_kumo_kunoichi.py f  → _tmp/kiyafet_bl/ozgun/set_kumo_kunoichi_f.bin, sonra bitir.sh set_kumo_kunoichi f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
from y_shugonin import parca_kes
from y_kumo_kenshi import sarili_bez

GRI = R(.520, .520, .530); GRIK = R(.360, .360, .370); FILE = R(.170, .170, .185); ETEK = R(.250, .255, .265); BEYAZ_ = R(.915, .915, .915); BEJ = R(.640, .600, .530)
BORDO = R(.520, .120, .200); KONC = R(.270, .280, .290)


def konc(G, renk, y0, y1, centik=.050):
    """bedenin baldır derisinden uzun konç: dizin altında biter, önde V oyuk; 6 mm dışarıda"""
    o, T, j = G.o, G.T, G.j; y_ = T.v[:, 1]; x = T.v[:, 0]; zc = np.where(x > 0, j["LeftLowerLeg"][2], j["RightLowerLeg"][2]); xc = np.where(x > 0, j["LeftLowerLeg"][0], j["RightLowerLeg"][0])
    an = np.arctan2(x - xc, T.v[:, 2] - zc); ust = y1 - centik * o * np.clip(np.cos(an), 0, 1) ** 3
    s_ = np.where((T.kolW < .05) & (y_ < G.diz), np.minimum(y_ - y0, ust - y_), -1); v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); n = nrm(n)
    v = K.duzle(v + n * (.0062 * o), f, 6); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3)
    G.T.ekle("cizme", V2, F2, np.where((ast > .6)[:, None], renk * .72, G.boya(v, f, renk)[src]), W[src]); G.carp.append((v, f)); G.hedef["cizme"] = 1800


def kat_kes(G, fn, ad, renk, koyu, etek, *a, **k):
    """üst katı kurar ve fn > 0 kalacak biçimde keser; alt katta yalnız kesilmiş katın örttüğü silinir"""
    eski = {id(p) for p in G.T.parca}; gz = G.gizle; G.gizle = lambda v, f, once, *a_, **k_: gz(*K.kes(v, f, fn(v))[:2], once, *a_, **k_)
    G.ust(ad, renk, koyu, etek, *a, **k); G.gizle = gz; pv, pf = G.carp[-1]
    yeni = [p for p in G.T.parca if id(p) not in eski]; dis = [p for p in G.T.parca if id(p) in eski]     # alt kat parçası silinince sıra kayar: yeni parçaları kimlikten bul
    G.T.parca[:] = dis + yeni; parca_kes(G.T, len(dis), fn); return pv, pf


def set_kumo_kunoichi(G):
    o, T, j = G.o, G.T, G.j
    G.ic(FILE, kol=0, yaka=.020); G.ten_bacak(G.ay + .02 * o, G.kalca - .10 * o); G.ten_kol(.50, 1.99)
    konc(G, KONC, G.ay - .005 * o, G.diz - .035 * o)
    G.kolluk(BORDO, 1.52, 1.90, (), pay=.0075)
    # --- koyu kısa etek: belden uyluk ortasına, sarılı
    G.dis(G.kalca - .20 * o, True); G.yz()
    sarili_bez(G, "palto", np.radians(-195), np.radians(180), G.kalca + .020 * o, G.kalca - .165 * o, .006, ETEK, kat=.0050, dal=.0060, etek=.012, faz=np.radians(80), capraz=3.0)
    # --- gri elbise üstü: geniş kısa kol, derin V, etek ucu çapraz (sol yan uzun)
    hy = G.kalca - .030 * o
    def etek_ucu(v): return v[:, 1] - (hy - .055 * o * np.clip(v[:, 0] / (.14 * o), -1, 1) - .015 * o)
    uv, uf = kat_kes(G, etek_ucu, "ust", GRI, GRIK, (G.kalca - (hy - .075 * o)) / o, "capraz", kol=.56, kol_gen=.046, gen=.022, kat=.010, vy=1.185, eri=GRI * .92, eri_en=.0110, bel=False, ucgen=6400)
    Yu = K.Yuzey(uv, uf); W_u = [q for q in T.parca if q["ad"] == "ust"][-1]; G.yuzey(W_u["v"], W_u["f"], W_u["W"])
    for q, kap in Y.kesit(uv, uf, etek_ucu(uv)):                                               # kesik etek ucuna kıvrık kenar
        if len(q) > 12: q = Y.yumusat(Y.yeniden(q, max(40, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .006)), kap), 8, kap); vv, ff, _ = Y.serit(Yu, q, .0070 * o, .0062, kap, yum=3.0); G.giy("eri", vv, ff, GRI * .90)
    # --- beyaz geniş kuşak-yelek: göğüs altından bele, üst kenarı çapraz
    ya = G.belY - .010 * o; yu = G.belY + .105 * o
    def bant(v): return np.minimum(v[:, 1] - ya, (yu + .040 * o * np.clip(v[:, 0] / (.14 * o), -1, 1)) - v[:, 1])
    pv, pf = kat_kes(G, bant, "yelek", BEYAZ_, BEJ, (G.kalca - (G.belY - .030 * o)) / o, "dik", kol=0, gen=.026, dik=.004, bel=False, ucgen=4800)
    Yp = K.Yuzey(pv, pf); W_p = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"])
    for q, kap in Y.kesit(pv, pf, bant(pv)):
        if len(q) > 12: q = Y.yumusat(Y.yeniden(q, max(40, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .006)), kap), 8, kap); vv, ff, _ = Y.serit(Yp, q, .0060 * o, .0070, kap, yum=3.0); G.giy("eri", vv, ff, BEYAZ_ * .86)
    yy = np.linspace(G.belY + .010 * o, G.belY + .085 * o, 24); G.cizgi(np.linspace(-40, 30, 24), yy, BEJ, .0055, .0030, "cizgi")
    G.hedef.update({"cizgi": 400, "eri": 600, "palto": 2600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kumo_kunoichi", g); set_kumo_kunoichi(G); G.yaz("set_kumo_kunoichi", "ozgun"); print("BITTI set_kumo_kunoichi", g)
