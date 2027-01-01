"""set_kumo_uta: Raiun Shōzoku — animeden (2026-12-28). Kaynak: Killer B (refs/kiyafet/bee/B_body.png, Killer_B.png, Killer_B_Part_III.png).
  - BEYAZ KOLSUZ ÜST, üstünde Kumo usulü TEK OMUZ KAYIŞI (sol omuzdan sağ kalçaya, göğüste havalandırma yarıkları)
  - boyunda kalın BEYAZ ATKI, sırttan dize sarkan uzun yırtık uçlu beyaz örtü (sallanır)
  - belde KIRMIZI-BEYAZ BURGU HALAT: arkada düğüm, iki kalın uç dize kadar sarkar, uçları püskül
  - bilekte beyaz kolluk + iki kırmızı şerit; çıplak kollar
  - gri pantolon bedene oturur (dar.py); dizde beyaz bant; incikte KIRMIZI-BEYAZ ÇİZGİLİ koruma
python y_kumo_uta.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kumo_uta_<g>.bin, sonra bitir.sh set_kumo_uta mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

BEYAZ_ = R(.925, .925, .915); BEYAZK = R(.700, .700, .700); KIRMIZI = R(.640, .110, .120); PANT = R(.330, .345, .330); SARGI_ = R(.910, .905, .890)


def burgu_r(G, ad, Q, r, renkler, adim=1.0, kapali=False, W_=None):
    """burgulu halat, her kol kendi renginde (kırmızı-beyaz)"""
    Q = np.asarray(Q, float); T_ = nrm(np.gradient(Q, axis=0)); ref = np.where(np.abs(T_[:, 1:2]) > .9, R(1.0, 0, 0)[None], UP[None])
    N_ = nrm(np.cross(T_, ref)); B_ = nrm(np.cross(T_, N_)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    pr = [(np.cos(q) * r * .56, -np.sin(q) * r * .56) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)]; n = len(renkler)
    for k, rk in enumerate(renkler):
        u = L / (r * 3.1) * adim + k * 2 * np.pi / n; M = Q + (N_ * np.cos(u)[:, None] + B_ * np.sin(u)[:, None]) * r * .50
        vv, ff, _ = Y.supur(M, N_, B_, pr, kapali); c = np.tile(np.asarray(rk, float), (len(vv), 1))
        if W_ is None: G.giy(ad, vv, ff, c)
        else: G.T.ekle(ad, vv, ff, c, W_(vv))


def set_kumo_uta(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa = .50; G.alt(BEYAZ_, PANT, kol=0, sargi=SARGI_, pa=pa, bol=0, yaka=.020)
    G.ten_kol(.06, 1.62)
    # --- incikte kırmızı-beyaz çizgili koruma: beyaz sargının üstünde üç kırmızı geniş bant
    for sd in ("Left", "Right"):
        a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; e = G.kv, G.kW; G.kv, G.kW = T.v, T.W; yt = G.ay + pa * (G.diz - G.ay)
        for k, (dy, rn, en) in enumerate(((-.030, KIRMIZI, .030), (-.075, KIRMIZI, .030), (-.118, KIRMIZI, .022))):
            c = a + (b - a) * ((a[1] - (yt + dy * o)) / (a[1] - b[1])); G.giy("bant", *Y.halka(G.T, T.Y, c, ek, en * o, .0040, yuk=.0074, na=60, egim=(.02, -.02), ic=.003)[:2], rn)
        G.kv, G.kW = e
    G.uyluk_bant("Left", .90, .036, SARGI_); G.uyluk_bant("Right", .90, .036, SARGI_)
    # --- bilek: beyaz kolluk + iki kırmızı şerit
    G.kolluk(BEYAZ_, 1.60, 1.95, (), pay=.0075); G.kolluk(KIRMIZI, 1.70, 1.76, (), pay=.0105); G.kolluk(KIRMIZI, 1.84, 1.90, (), pay=.0105)
    # --- beyaz kolsuz üst (kalçaya iner)
    et = G.kalca - .060 * o
    G.ust("ust", BEYAZ_, BEYAZK, (G.kalca - et) / o, "dik", kol=0, gen=.016, dik=.004, bel=False, ucgen=5600)
    # --- tek omuz kayışı: sol omuzdan sağ kalçaya, önde ve arkada
    W_u = [q for q in T.parca if q["ad"] == "ust"][-1]; G.yuzey(W_u["v"], W_u["f"], W_u["W"])
    for z in (1, -1):
        yy = np.linspace(G.boyun - .010 * o, G.belY - .040 * o, 50); yy[:6] += np.linspace(.03, 0, 6) * o
        A2 = np.where(z > 0, np.radians(np.linspace(30, -28, 50)), np.radians(np.linspace(150, 208, 50)))
        G.cizgi(np.degrees(A2), yy, R(.860, .860, .850), .048, .0062, "kayis")
    for k in range(5):                                                                        # göğüste havalandırma yarıkları
        yy = np.linspace(G.boyun - .085 * o, G.boyun - .120 * o, 8); G.cizgi(np.full(8, 14 + k * 3.4) - np.linspace(0, 4, 8), yy, BEYAZK * .9, .0030, .0070, "kayis")
    # --- belde kırmızı-beyaz burgu halat + arkada düğüm + sarkan uçlar
    G.yz(); r = .0235 * o; a = np.linspace(0, 2 * np.pi, 240, endpoint=False); yb = G.belY - .020 * o
    P = Y.yumusat(G.cevre(a, np.full(240, yb)), 3, True); N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); M = P + N * r * .95
    RR = (KIRMIZI, KIRMIZI * .92, BEYAZ_ * .95); burgu_r(G, "halat", M, r, RR, adim=5.0, kapali=True, W_=G.bel_kop); G.hedef["halat"] = 3200
    i = int(np.argmin(np.abs(np.degrees(a) - 228))); Z_ = nrm((N[i] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = M[i] + Z_ * r * 1.0
    e = G.kv, G.kW; m = T.kolW < .3; G.kv, G.kW = T.v[m], T.W[m]
    for k in range(3):
        t = np.linspace(0, 1, 30); aa = t * 2 * np.pi; Q = D + X_ * ((k - 1) * r * .60) + UP * (np.sin(aa) * r * 1.10)[:, None] + Z_ * (np.cos(aa) * r * .95 + r * .45)[:, None]
        burgu_r(G, "dugum", Q, r * .70, RR, adim=5.0, kapali=True)
    G.hedef["dugum"] = 1600
    for sx, L_ in ((-1, .46), (1, .54)):
        t = np.linspace(0, 1, 50); Q = D - UP * (L_ * o * t)[:, None] + X_ * (sx * (.010 + .026 * t) * o)[:, None] + Z_ * ((.010 + .040 * t * (1 - t)) * o)[:, None]
        burgu_r(G, "ipuc", Q, r * .88, RR, adim=5.0)
        for q in range(8):
            aq = q * 2 * np.pi / 8; t2 = np.linspace(0, 1, 8); B = Q[-1] + (X_ * np.cos(aq) + Z_ * np.sin(aq)) * r * .30
            P2 = B - UP * (.045 * o * t2)[:, None] + (X_ * np.cos(aq) + Z_ * np.sin(aq)) * (r * .40 * t2)[:, None]; G.tel(P2, r * .17, KIRMIZI * .90, "ipuc")
    G.kv, G.kW = e; G.hedef["ipuc"] = 2600
    # --- kalın beyaz atkı + arkadan sarkan uzun kuyruk
    G.atki(R(.955, .955, .950), kalin=.026, uc=(), dy=.004)
    G.sirt_pelerin(R(.955, .955, .950), G.diz - .110 * o, aci=.30, kenar=BEYAZK * 1.1, bant=.006, dal=.004, yirtik=.32, ac=.10)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kumo_uta", g); set_kumo_uta(G); G.yaz("set_kumo_uta", "ozgun"); print("BITTI set_kumo_uta", g)
