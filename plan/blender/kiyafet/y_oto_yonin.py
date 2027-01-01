"""set_oto_yonin: Oto no Yonin Shōzoku — animeden (2026-12-28). Kaynak: Kidōmaru (refs/kiyafet/kidomaru/Full_Kidomaru.png), Tayuya (refs/kiyafet/tayuya/Full_Tayuya.png).
Ortak tasarım:
  - açık bej tunik: kısa kol (üst kolun yarısı), çapraz V yaka (içinden siyah içlik), önde ve arkada dizin altına inen paneller, yanlar kalçadan yırtmaçlı
  - ön panelde dikey oval yin-yang (beyaz zemin, siyah yarım, iki nokta)
  - belde ÇOK KALIN lavanta-mor burgu ip, arkada büyük fiyonk + sarkan iki uç
  - siyah dizüstü tayt (bedene oturur), dizler açık; incikte beyaz sargı; ön kolda siyah kolluk
python y_oto_yonin.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_oto_yonin_<g>.bin, sonra bitir.sh set_oto_yonin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kaguya import burgu

BEJ = R(.800, .745, .660); BEJK = R(.620, .565, .490); SIYAH_ = R(.125, .125, .145); MOR = R(.560, .500, .665); BEYAZ_ = R(.930, .925, .915); SARGI_ = R(.900, .895, .880)


def yinyang(sx=1.0):
    big = daire(0, 0, 1.0); yarim = kesisim(big, lambda u, w: u * sx)
    yin = fark(birlesim(yarim, daire(0, .5, .5)), daire(0, -.5, .5))
    return big, yin, daire(0, .5, .14), daire(0, -.5, .14)


def set_oto_yonin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa_t = G.diz + .07 * o                                                         # tayt dizin üstünde biter, diz açık
    G.ic(SIYAH_, yaka=.045, kol=0); G.pantolon(SIYAH_, pa_t, 0.0, False, True); G.pant_renk = SIYAH_; G._pa = pa_t
    G.baldir_sargi(SARGI_, G.diz - .055 * o)
    et = G.diz - .085 * o; n0 = len(T.parca)
    G.ust("palto", BEJ, BEJK, (G.kalca - et) / o, "capraz", kol=.52, kol_gen=.018, gen=.030, eri=BEJ * .90, eri_en=.0120, vy=1.120, yirt=(G.kalca - .05 * o - et) / o, bel=True, ucgen=7200)
    for p in T.parca[n0:]:
        if p["ad"] == "palto_on": p["ad"] = "serit"                                           # çapraz üst kat cübbeyle birlikte sallansın
    G.ten_kol(.36, 1.30); G.kolluk(SIYAH_, 1.18, 1.93, (), pay=.0060)                          # kısa kolla kolluk arası çıplak ten
    # --- ön panelde yin-yang (dikey oval)
    G.yz(); W_p = [q for q in T.parca if q["ad"] == "palto"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); yy = G.kalca - .095 * o
    pc = G.cevre(np.array([-.34]), np.array([yy]))[0] + R(0, 0, .02); big, yin, d1, d2 = yinyang()
    ov = lambda f_: (lambda u, w: f_(u * 1.0, w / 1.32) * .9)
    G.desen(pc, .040, ov(big), BEYAZ_, ad="desen", pay=.0040, kenar=SIYAH_, kenar_en=.0030)
    G.desen(pc, .040, ov(yin), SIYAH_, ad="kanji", pay=.0058); G.desen(pc, .040, ov(d1), BEYAZ_, ad="kanji", pay=.0072); G.desen(pc, .040, ov(d2), SIYAH_, ad="kanji", pay=.0072)
    # --- çok kalın burgu ip
    G.yz(); r = .0330 * o; a = np.linspace(0, 2 * np.pi, 260, endpoint=False); yb = G.belY - .020 * o
    P = Y.yumusat(G.cevre(a, np.full(260, yb)), 3, True); N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); M = P + N * r * .95
    burgu(G, "halat", M, r, MOR, kapali=True, W_=G.bel_kop); G.hedef["halat"] = 3600
    # --- arkada büyük fiyonk: iki yana yatay geniş ilmek + göbek + sarkan iki uç
    i = int(np.argmin(M[:, 2])); Z_ = nrm((N[i] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = M[i] + Z_ * r * 1.05
    e = G.kv, G.kW; m = T.kolW < .3; G.kv, G.kW = T.v[m], T.W[m]
    for sx in (-1, 1):
        t = np.linspace(0, 1, 56); aa = t * 2 * np.pi
        Q = D + X_ * (sx * .110 * o * (1 - np.cos(aa)) * .5)[:, None] + UP * (.048 * o * np.sin(aa) + .010 * o * (1 - np.cos(aa)) * .5)[:, None] + Z_ * (r * .9 * np.sin(aa / 2) + .012 * o * (1 - np.cos(aa)) * .5)[:, None]
        burgu(G, "dugum", Q, r * .78, MOR * .97)
    for k in range(4):
        t = np.linspace(0, 1, 34); aa = t * 2 * np.pi; Q = D + X_ * ((k - 1.5) * r * .55) + UP * (np.sin(aa) * r * 1.10)[:, None] + Z_ * (np.cos(aa) * r * 1.0 + r * .6)[:, None]
        burgu(G, "dugum", Q, r * .66, MOR * .92, kapali=True)
    G.hedef["dugum"] = 3000
    for sx, L_ in ((-1, .24), (1, .29)):
        t = np.linspace(0, 1, 40); Q = D - UP * (L_ * o * t)[:, None] + X_ * (sx * (.022 + .040 * t) * o)[:, None] + Z_ * ((.016 + .030 * t * (1 - t)) * o)[:, None]
        burgu(G, "ipuc", Q, r * .80, MOR * .99)
    G.kv, G.kW = e; G.hedef["ipuc"] = 2600; G.hedef["serit"] = 1400


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_oto_yonin", g); set_oto_yonin(G); G.yaz("set_oto_yonin", "ozgun"); print("BITTI set_oto_yonin", g)
