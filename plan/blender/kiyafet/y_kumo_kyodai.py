"""set_kumo_kyodai: Kumo Kyōdai Shōzoku — animeden (2026-12-28). Kaynak: Kinkaku (refs/kiyafet/kinkaku/Kinkaku_268.png, Kinkaku's_Tools.png).
  - MOR KOLSUZ ÜST, önü açık, yüksek açık MOR YAKA (boynun iki yanında dikilir)
  - üstünde BEYAZ Kumo tek omuz yeleği: sol omuzdan sağ göğüs altına çapraz kesik, kesikte koyu biye, göğüste havalandırma yarıkları
  - belden dizin altına sarılı MOR HAKAMA bezi (kıvrımlı, sallanır); altında gri pantolon (bedene oturur, dar.py)
  - sol ön kolda koyu kolluk, çıplak kollar
python y_kumo_kyodai.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kumo_kyodai_<g>.bin, sonra bitir.sh set_kumo_kyodai mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_shugonin import parca_kes
from y_kumo_kenshi import sarili_bez

MOR = R(.360, .230, .420); MORK = R(.220, .130, .260); BEYAZ_ = R(.920, .920, .915); KOYU = R(.200, .200, .230); PANT = R(.380, .385, .400); SARGI_ = R(.880, .875, .860)


def set_kumo_kyodai(G):
    o, T, j = G.o, G.T, G.j; ny = j["Neck"][1]
    dar.tak(G); G.alt(MOR, PANT, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.020)
    G.ten_kol(.06, 1.99); G.kolluk(KOYU, 1.40, 1.93, (), yanlar=("Left",), pay=.0080)
    G.ust("ust", MOR, MORK, (G.kalca - (G.belY - .050 * o)) / o, "acik", kol=0, gen=.014, ac=(.020, .070), eri=MOR * .9, eri_en=.0110, bel=False, ucgen=5200)
    yaka_k.yaka(G, MOR, MORK, "yuksek", h=.075, pay=.014, flare=.030, flare_on=.5, gap0=.55, gap1=.78)   # Kinkaku: boynun iki yanında dikilen, önde derin V açık yaka
    # --- beyaz tek omuz yelek (sol omuzdan sağ göğüs altına çapraz)
    n0 = len(T.parca); bv = T.v[(np.abs(T.v[:, 1] - G.belY) < .02 * o) & (T.kolW < .05)]; xr = bv[:, 0].min() - .012 * o
    x0, y0, y1 = .035 * o, ny + .020 * o, G.belY + .070 * o; egim = (y0 - y1) / (x0 - xr)
    def kesa(v): yl = y0 + egim * (v[:, 0] - x0); return np.maximum(yl, y1) - v[:, 1]
    gz = G.gizle; G.gizle = lambda v, f, once, *a, **k: gz(*K.kes(v, f, kesa(v))[:2], once, *a, **k)
    ety = G.belY - .040 * o
    G.ust("yelek", BEYAZ_, KOYU, (G.kalca - ety) / o, "dik", kol=0, gen=.020, dik=.004, bel=False, ucgen=5600)
    G.gizle = gz; pv, pf = G.carp[-1]; parca_kes(T, n0, kesa)
    Yp = K.Yuzey(pv, pf); W_p = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"])
    for q, kap in Y.kesit(pv, pf, kesa(pv)):
        if len(q) > 12 and np.ptp(q[:, 1]) > .05 * o: q = Y.yumusat(Y.yeniden(q, max(40, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .006)), kap), 10, kap); vv, ff, _ = Y.serit(Yp, q, .0070 * o, .0076, kap, yum=4.0); G.giy("eri", vv, ff, KOYU)
    yy = np.linspace(G.belY + .040 * o, G.belY + .150 * o, 30); G.cizgi(np.linspace(-15, 50, 30), yy, KOYU, .0050, .0030, "cizgi")
    for k in range(4):
        yy = np.linspace(G.belY + .170 * o, G.belY + .125 * o, 8); G.cizgi(np.full(8, 24 + k * 4.2) + np.linspace(0, 2, 8), yy, KOYU, .0036, .0040, "cizgi")
    # --- mor hakama bezi
    G.dis(G.kalca - .20 * o, True); G.yz()
    hv, hf = sarili_bez(G, "palto", np.radians(-200), np.radians(170), G.belY - .045 * o, G.diz - .090 * o, .016, MOR * 1.05, kat=.0070, dal=.0110, etek=.030, faz=np.radians(-40), capraz=4.0)
    G.v, G.f = hv, hf; G.sirt_pant_sil(G.diz - .060 * o, ust=G.kalca - .030 * o)             # hakamanın her yönden örttüğü pantolon silinir (kumaştan taşmasın)
    G.halka("kusak", G.belY - .050 * o, .030, .0140, MORK)
    G.hedef.update({"cizgi": 500, "eri": 700, "palto": 4200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kumo_kyodai", g); set_kumo_kyodai(G); G.yaz("set_kumo_kyodai", "ozgun"); print("BITTI set_kumo_kyodai", g)
