"""set_kumo_kenshi: Kumo Kenshi Shōzoku — animeden (2026-12-28). Kaynak: Darui (refs/kiyafet/darui/Darui's_full_body.png, Darui.png, Darui_Part_III.png).
  - koyu gri kolsuz üst, önü V açık dik yaka
  - BEYAZ TEK OMUZ YELEK (Kumo usulü): sol omuzdan sağ böğre çapraz kesik, altta bel boyunca bant; kesik kenarda bej biye, göğüste bej çapraz çizgi
    + dört havalandırma yarığı, sol omuzda düğme
  - belden sarılı koyu gri BEZ (uyluğun üstüne iner, sarmal sarılır, kıvrımlı) + sol yanda dize sarkan açık kahve-gri uzun bez (ikisi de sallanır)
  - bilekte beyaz sargı, çıplak kollar; koyu gri pantolon bedene oturur (dar.py)
python y_kumo_kenshi.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kumo_kenshi_<g>.bin, sonra bitir.sh set_kumo_kenshi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_shugonin import parca_kes

KOYU = R(.300, .305, .300); KOYUK = R(.200, .205, .200); BEYAZ_ = R(.910, .910, .905); BEJ = R(.640, .600, .520); BEZ = R(.320, .320, .300)
SARKAN = R(.470, .440, .380); PANT = R(.300, .300, .285); SARGI_ = R(.910, .905, .890); METAL_ = R(.780, .780, .790)


def sarili_bez(G, ad, a0, a1, ust, alt, ek, renk, kat=.0060, dal=.0060, n=(64, 22), etek=0.0, faz=0.0, capraz=6.0):
    """belden sarkan sarılı bez: a0..a1 açısı boyunca bedenin çevresine oturur, aşağı genişler, kıvrımlı; sarmal (üst üste binen kısım dışta)"""
    o, j = G.o, G.j; nu, nv = n; A = np.linspace(a0, a1, nu); s_ = np.linspace(0, 1, nv) ** 1.1; mz = j["Neck"][2] * .5
    AL = alt + etek * o * np.sin(A - faz); YY = ust + (AL[:, None] - ust) * s_[None]; yy = YY.mean(0)      # etek ucu açıya göre eğik
    H = np.stack([G.cevre(A, YY[:, k]) for k in range(nv)], 1); r = np.hypot(H[:, :, 0], H[:, :, 2] - mz); r = np.nan_to_num(r, nan=np.nanmedian(r))
    for k in range(1, nv): r[:, k] = np.maximum(r[:, k], r[:, k - 1] - .02 * (yy[k - 1] - yy[k]))
    t = np.clip((ust - yy) / (ust - alt), 0, 1)[None]; u = np.linspace(0, 1, nu)[:, None]
    r = gaussian_filter(r, (2.0, 1.2), mode="nearest") + ek * o + kat * o * u + dal * o * t ** .9 * np.cos((A[:, None] - a0) * 9.0 + capraz * t + .6) + .0025 * o * np.cos(t * 19.0 + A[:, None] * 3) * (1 - t)
    GG = np.stack([np.sin(A)[:, None] * r, YY, np.cos(A)[:, None] * r + mz], 2); v, f = Y.levha(GG, .0040)
    W = G.govde_kop(v); W = (G.kos_ek or G.etek_W(alt, .55, .35))(v, W); c = G.boya(v, f, renk, .5, .012); G.T.ekle(ad, v, f, c, W); G.carp.append((v, f)); return v, f


def set_kumo_kenshi(G):
    o, T, j = G.o, G.T, G.j; ny = j["Neck"][1]
    dar.tak(G); G.alt(KOYU, PANT, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.020)
    G.ten_kol(.06, 1.62); G.kol_sargi(SARGI_, t0=1.60, t1=1.95, tur=5, pay=.0075)
    G.ust("ust", KOYU, KOYUK, (G.kalca - (G.belY - .050 * o)) / o, "acik", kol=0, gen=.012, ac=(.030, .060), eri=KOYU * .9, eri_en=.0100, bel=False, ucgen=5200)
    # --- beyaz tek omuz yelek: sol omuzdan sağ böğre çapraz, altta tam bant
    n0 = len(T.parca); bv = T.v[(np.abs(T.v[:, 1] - G.belY) < .02 * o) & (T.kolW < .05)]; xr = bv[:, 0].min() - .012 * o
    x0, y0, y1 = .040 * o, ny + .020 * o, G.belY + .032 * o; egim = (y0 - y1) / (x0 - xr)
    def kesa(v): yl = y0 + egim * (v[:, 0] - x0); return np.maximum(yl, y1) - v[:, 1]
    gz = G.gizle; G.gizle = lambda v, f, once, *a, **k: gz(*K.kes(v, f, kesa(v))[:2], once, *a, **k)
    ety = G.belY - .035 * o
    G.ust("yelek", BEYAZ_, BEJ, (G.kalca - ety) / o, "dik", kol=0, gen=.018, dik=.010, bel=False, ucgen=5600)
    G.gizle = gz; pv, pf = G.carp[-1]; parca_kes(T, n0, kesa)
    Yp = K.Yuzey(pv, pf); W_p = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"])
    for q, kap in Y.kesit(pv, pf, kesa(pv)):
        if len(q) > 12 and np.ptp(q[:, 1]) > .05 * o: q = Y.yumusat(Y.yeniden(q, max(40, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .006)), kap), 10, kap); vv, ff, _ = Y.serit(Yp, q, .0080 * o, .0076, kap, yum=4.0); G.giy("eri", vv, ff, BEJ)
    yy = np.linspace(G.belY + .050 * o, G.belY + .150 * o, 30); G.cizgi(np.linspace(-20, 52, 30), yy, BEJ, .0060, .0030, "cizgi")      # göğüste bej çapraz çizgi
    for k in range(4):
        yy = np.linspace(G.belY + .160 * o, G.belY + .120 * o, 8); G.cizgi(np.full(8, 22 + k * 4.0) + np.linspace(0, 2, 8), yy, BEJ * .85, .0032, .0040, "cizgi")
    G.dugme(52, ny - .020 * o, .0075 * o, METAL_, kal=.0062)
    # --- belden sarılı koyu bez + sol yanda dize sarkan uzun bez
    G.dis(G.kalca - .20 * o, True); G.yz()
    sarili_bez(G, "palto", np.radians(-200), np.radians(175), G.belY - .015 * o, G.kalca - .150 * o, .010, BEZ, kat=.0070, dal=.0095, etek=.050, faz=np.radians(60), capraz=7.0)
    sarili_bez(G, "palto", np.radians(72), np.radians(122), G.belY - .040 * o, G.diz - .010 * o, .024, SARKAN, kat=.002, dal=.0045, n=(18, 30), etek=.020, faz=np.radians(10))
    G.halka("kusak", G.belY - .022 * o, .028, .0140, BEZ * .92)
    G.hedef.update({"cizgi": 600, "eri": 700, "palto": 3600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kumo_kenshi", g); set_kumo_kenshi(G); G.yaz("set_kumo_kenshi", "ozgun"); print("BITTI set_kumo_kenshi", g)
