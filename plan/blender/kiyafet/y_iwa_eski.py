"""set_iwa_eski: Kyū Iwa Shōzoku — animeden (2026-12-28). Kaynak: eski Iwa yeleği (refs/kiyafet/eski/Old_Iwa_Flak_Jacket.png).
  - gri-kahve yelek: önde açık gri fermuar şeridi, omuzlarda perçinli levha, KARINDA BÜYÜK YATAY CEP (kapaklı, açık lila-gri), altta kalın bant
  - koyu yüksek yakalı içlik, Iwa usulü TEK KOL: sol kol kapalı, sağ kol çıplak
  - koyu pantolon bedene oturur (dar.py), bilekte gri sargı
python y_iwa_eski.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_iwa_eski_<g>.bin, sonra bitir.sh set_iwa_eski mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

YELEK = R(.430, .410, .375); YELEKK = R(.290, .275, .250); IC = R(.215, .200, .200); FER = R(.720, .720, .735); CEP = R(.560, .530, .590)
PANT = R(.200, .200, .220); SARGI_ = R(.600, .585, .560); METAL_ = R(.700, .700, .720)
try: TEN_ = TEN
except NameError: TEN_ = R(.90, .72, .58)


def tek_ten_kol(G, sd, t0, t1):
    y_ = Y.YON[sd]; t, d = G.T.kol_t(G.T.v, sd)
    v, f, W, n = K.kes(G.T.v, G.T.f, np.where((G.T.v[:, 0] * y_ > .1) & (G.T.kolW > .5), np.minimum(t - t0, t1 - t) * .2, -1), G.T.W, G.T.n); G.T.ekle("ten", v + nrm(n) * .0006, f, TEN_, W, nrm(n))


def set_iwa_eski(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); n0 = len(T.parca); G.alt(IC, PANT, kol=1.86, sargi=SARGI_, pa=.26, bol=0, yaka=.062)
    for p in T.parca[n0:]:                                                                    # sağ kol çıplak: içliğin sağ kolu kesilir
        if p["ad"] not in ("ic", "icbiye"): continue
        v = p["v"]; t, d = T.kol_t(v, "Right"); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); s_ = np.where((v[:, 0] < -.12) & (t > .20) & (kw > .80), -1.0, 1.0)   # yalnız kol (gövde kalır)
        m = (s_[p["f"]] > 0).all(1); u, inv = np.unique(p["f"][m], return_inverse=True)
        for k in ("v", "c", "W"): p[k] = p[k][u]
        if p.get("n") is not None: p["n"] = p["n"][u]
        p["f"] = inv.reshape(-1, 3)
    tek_ten_kol(G, "Right", .06, 1.99)
    ety = G.kalca - .020 * o
    G.ust("yelek", YELEK, YELEKK, (G.kalca - ety) / o, "dik", kol=0, gen=.010, dik=.004, bel=False, ucgen=5600)
    yy = np.linspace(ety + .01 * o, G.boyun + .00 * o, 40); G.cizgi(np.zeros(40), yy, FER, .011, .0030, "cizgi")
    G.halka("yelekalt", ety + .026 * o, .050, .0090, YELEK * .92)
    G.omuzluk(YELEK * .96, sekil="koseli", boy=.080, genis=.100, cik=.014, kenar=YELEKK)
    for sx in (-1, 1): G.dugme(sx * 62, G.boyun - .015 * o, .0060 * o, METAL_, kal=.0060)
    G.cep(0, G.belY + .010 * o, .200 * o, .072 * o, CEP, kal=.0150, kapak=True, kose=.18)
    G.hedef.update({"cizgi": 600, "yelekalt": 600, "cep": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_iwa_eski", g); set_iwa_eski(G); G.yaz("set_iwa_eski", "ozgun"); print("BITTI set_iwa_eski", g)
