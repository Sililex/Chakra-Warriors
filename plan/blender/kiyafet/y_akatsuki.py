"""set_akatsuki: Akatsuki cübbesi ANİMEDEN SIFIRDAN (2026-12-27, kullanıcı: "akatsuki kıyafetini blender'a geçir").
Kaynak: refs/kiyafet/itachi_a/Itachi_Akatsuki_Mobile.png (Itachi tam boy), refs/akatsuki/Akatsuki__Hidan_and_Kakuzu.png (ön + arka),
refs/akatsuki/Akatsuki__Deidara_and_Sasori.png (yaka yakın), oyundaki eski Akatsuki (kiyas/set_akatsuki.jpg). Ortak tasarım:
  baldıra inen bol siyah cübbe, bileğe inen geniş kollar; boynu ve çenenin altını örten yüksek, dışa açılan dik yaka (içi kırmızı, önde V açık);
  önde yakadan eteğe inen kırmızı çizgi, etek / kol ağzı / ön kenarda kırmızı astar; beyaz kenarlı kırmızı bulutlar (sırtta büyük, omuzda,
  göğüste, kalçada, etek ucunda); altında file örgülü gri içlik, koyu pantolon, baldır sargısı.
python y_akatsuki.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_akatsuki_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ozgun2 import *

SIYAH = R(.085, .082, .095); KIRMIZI = R(.56, .075, .085); KIRK = R(.36, .04, .05); BEYAZ = R(.90, .88, .84)
ICLIK = R(.26, .26, .29); FILE = R(.07, .07, .08); PANT = R(.15, .16, .20); SARGI_ = R(.86, .84, .78)

# bulut: yuvarlak tümsekler (birim: boy; genişlik ~2.2). Akatsuki bulutu: üstte dört-beş tümsek, altı daha düz, sağda kıvrılan uç
TUMSEK = [(-.82, -.02, .25), (-.50, .25, .28), (-.08, .40, .32), (.36, .30, .28), (.76, .06, .25), (.52, -.24, .24), (.06, -.28, .26), (-.42, -.24, .25), (0, .02, .34)]
GIRDAP = [(-.50, .21, .23, 1.1), (-.08, .27, .28, 1.15), (.36, .22, .23, 1.1), (.10, -.15, .19, 1.0)]


def bulut_sdf(u, w):
    d = np.stack([np.hypot(u - x, w - y) - r for x, y, r in TUMSEK]); k = .018; m = d.min(0); return m - k * np.log(np.exp(-(d - m) / k).sum(0))


class Akatsuki(Ozgun):
    def kumas(s):
        """cübbenin kendi yüzeyi (kollar dahil): bulut ve yaka buna oturur"""
        return s.v, s.f

    def yaka_dik(s, h=.135, gap0=.10, gap1=.42, kal=.0050):
        """yüksek dik yaka: boyun dibinden çene hizasına, yukarı doğru dışa açılır; içi kırmızı, önde V açık"""
        o = s.o; nk = s.j["Neck"]; y0 = s.boyun - .030 * o; y1 = s.boyun + h * o; cen = np.array([nk[0], 0, nk[2] - .004]); na, nh = 64, 9
        Yc = K.Yuzey(*s.kumas()); A0 = np.linspace(gap0, 2 * np.pi - gap0, na)
        def isin_r(Yz, A, y):
            d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); O = np.c_[cen[0] + 0 * A, np.full(len(A), y), cen[2] + 0 * A]; t = Yz.isin(O, d, .4)[0]; return np.where(np.isfinite(t), t, np.nan)
        rb = np.nanmax(np.stack([isin_r(s.T.Y, A0, y) for y in np.linspace(y0, y1 - .01 * o, 10)] + [isin_r(Yc, A0, y0 + .012 * o)]), 0)
        rb = np.where(np.isfinite(rb), rb, np.nanmedian(rb)); rb = Y.g1(rb, 3, mode="nearest") + .012 * o
        V = []
        for k, t in enumerate(np.linspace(0, 1, nh)):
            g = gap0 + (gap1 - gap0) * t ** 1.4; A = np.linspace(g, 2 * np.pi - g, na); r = np.interp(A, A0, rb) + (.032 * t ** 1.3) * o; y = y0 + (y1 - y0) * t - .022 * o * t * np.exp(-(((A - np.pi) / .9) ** 2)) * 0 + .014 * o * t * np.cos(A) * 0
            V.append(np.stack([cen[0] + np.sin(A) * r, np.full(na, y), cen[2] + np.cos(A) * r], 1))
        G = np.stack(V, 1)                                                                            # (açı, yükseklik)
        du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); nn = np.cross(du, dv); dis = G - np.array([cen[0], 0, cen[2]]) * [1, 0, 1] - [0, 1, 0] * G[..., 1:2]
        if (nn * dis).sum() < 0: G = G[::-1]
        v, f = Y.levha(G, kal); m = na * nh; c = np.zeros((len(v), 3)); c[:m] = s.boya(v, f, SIYAH)[:m]; c[m:2 * m] = KIRMIZI; c[2 * m:] = KIRK
        s.giy("yaka", v, f, c); s.hedef["yaka"] = 1400
        # yaka ağzı: üst kenarda ince kırmızı biye
        top = G[:, -1]; T_ = nrm(np.gradient(top, axis=0)); N_ = nrm(top * [1, 0, 1] - [cen[0], 0, cen[2]]); vv, ff, _ = Y.supur(top + N_ * .0005, N_, UP + 0 * N_, [(0, 0), (.0015, -.0025), (0, -.0050), (-kal - .001, -.0050), (-kal - .001, 0)]); s.giy("yakab", vv, ff, KIRMIZI * .9)

    def bulut(s, p, boy, aci=0.0, ayna=False, pay=.0028):
        """kırmızı bulut + beyaz kenar + iç girdaplar: cübbenin yüzeyine oturan ayrı kat (kumaşla birlikte oynar)"""
        o = s.o; v0, f0 = s.kumas(); Yc = K.Yuzey(v0, f0); c, fi, w, _ = Yc.yakin(np.atleast_2d(p)); c = c[0]; n = nrm(Yc.al(K.normaller(v0, f0), fi, w))[0]
        X_ = nrm(np.cross(UP, n)[None])[0]; Y_ = np.cross(n, X_); ca, sa = np.cos(np.radians(aci)), np.sin(np.radians(aci)); X2, Y2 = X_ * ca + Y_ * sa, -X_ * sa + Y_ * ca
        if ayna: X2 = -X2
        sz = boy * o; nv = K.normaller(v0, f0); v = v0 + nv * pay; d = v - c; u, ww, h = d @ X2 / sz, d @ Y2 / sz, d @ n
        ok = (np.abs(h) < .07 * o) & ((nv * n).sum(1) > .25) & (np.hypot(u, ww) < 2.0)
        fq = f0[ok[f0].all(1)]; uq0, F0 = np.unique(fq, return_inverse=True); v, f1 = v[uq0], F0.reshape(-1, 3)
        for _ in range(2): v, f1 = K.bol(v, f1)                                                        # kumaş ağı 12 mm: tümsek girintileri için 3 mm'ye böl
        d = v - c; u, ww = d @ X2 / sz, d @ Y2 / sz
        fn = -bulut_sdf(u, ww) * sz; vv, ff = K.kes(v, f1, fn); L = [x for x in s._adalar(ff, len(vv)) if len(x) > 30]
        if not L: print("BULUT YOK", np.round(p, 3)); return
        F_ = max(L, key=len); uq, F2 = np.unique(F_, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0015)
        W = Y.agirlik_kop(s.T, vv, s.kv, s.kW); V2, F3, src, ast = K.kenarla(vv, ff, .0020, .004); s.T.ekle("bulut", V2, F3, np.where((ast > .6)[:, None], KIRK, s.boya(vv, ff, KIRMIZI, .5, .010)[src]), W[src])
        Yq = K.Yuzey(vv, ff)
        for l in K.donguler(ff):
            if len(l) > 14: q, g_, _ = Y.serit(Yq, vv[l], .0068 * o, .0030, True, yum=1.5); s.giy("bulutk", q, g_, BEYAZ)
        for gx, gy, gr, tur in GIRDAP:                                                                # tümseklerin içinde kıvrılan beyaz çizgi
            t = np.linspace(0, 1, 40); a = t * tur * 2 * np.pi; r = gr * (1 - .78 * t); U = gx + np.cos(a + 1.2) * r; Wv = gy + np.sin(a + 1.2) * r
            P = c + np.outer(U * sz, X2) + np.outer(Wv * sz, Y2) + n * .02; q, fi2, w2, _ = Yq.yakin(P); keep = np.linalg.norm(q - P + n * .02, axis=1) < .02
            if keep.sum() > 10: P = q[keep] + nrm(Yq.al(K.normaller(vv, ff), fi2[keep], w2[keep])) * .0016; q2, g2, _ = Y.serit(Yq, P, .0058 * o, .0016, yum=1.0); s.giy("bulutk", q2, g2, BEYAZ * .97)
        s.hedef.update({"bulut": 700, "bulutk": 500})

    def file_gogus(s, n_=11):
        """içliğin göğsü: çapraz file örgü (yakanın V'sinde görünür)"""
        o = s.o; y1 = s.boyun - .005 * o; y0 = s.boyun - .200 * o; A = np.linspace(-34, 34, 2 * n_)
        for k in np.linspace(-1.5, 1.5, n_):
            for sg in (-1, 1):
                yy = np.linspace(y0, y1, 26); a = sg * (k * 24 + (yy - y0) / (y1 - y0) * 70 - 35)
                m = np.abs(a) < 34
                if m.sum() > 4: s.cizgi(a[m], yy[m], FILE, .0022, .0014, "file")


def set_akatsuki(G):
    o = G.o; G.alt(ICLIK, PANT, kol=1.70, sargi=SARGI_, pa=.40, bol=.012, yaka=.020); G.file_gogus()
    et = G.ay + .16 * o; G.ust("palto", SIYAH, KIRMIZI, (G.kalca - et) / o, "acik", kol=1.93, kol_gen=.040, gen=.070, ac=(.004, .030), eri=KIRMIZI, eri_en=.0130, biye_en=.0070, bel=False, ucgen=7000)
    G.yaka_dik()
    G.sirt_pant_sil(et)                                                                              # cübbenin örttüğü pantolon / içlik (oyun duruşunda içinden taşıyordu)
    nz = G.j["Neck"][2]; ac = lambda a, y: np.array([np.sin(np.radians(a)) * .5, y, nz + np.cos(np.radians(a)) * .5])
    yb = G.boyun - .200 * o
    G.bulut(ac(180, yb), 0.095)                                                                         # sırtın ortası, büyük
    G.bulut(ac(150, et + .16 * o), 0.071, 8); G.bulut(ac(-155, et + .22 * o), 0.063, -6, True)           # sırtta etek ucu
    G.bulut(ac(38, G.boyun - .150 * o), 0.061, 4)                                                       # sol göğüs
    G.bulut(ac(-84, et + .30 * o), 0.062, -6, True); G.bulut(ac(55, et + .30 * o), 0.061, 6)            # önde etek
    G.bulut(ac(-100, G.belY - .02 * o), 0.056, 0, True); G.bulut(ac(104, G.belY - .10 * o), 0.056)       # yanlar
    for sd, y_ in Y.YON.items():                                                                       # omuz / üst kol dışı, kol ortası
        a, b, c = G.j[sd + "UpperArm"], G.j[sd + "LowerArm"], G.j[sd + "Hand"]
        G.bulut(a * .45 + b * .55 + X1 * y_ * .15 + UP * .08, 0.056, 0, y_ < 0)
        G.bulut(b * .40 + c * .60 + X1 * y_ * .12, 0.049, 0, y_ < 0)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); from kanon_k import Kn; G = Kn("set_akatsuki", g); set_akatsuki(G); G.yaz("set_akatsuki", "ozgun"); print("BITTI set_akatsuki", g)
