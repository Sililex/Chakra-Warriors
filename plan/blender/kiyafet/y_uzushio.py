"""set_uzushio: Uzushio Yoroi — animeden (2026-12-28). Kaynak: Ashina Uzumaki (refs/kiyafet/uzushio/Ashina_Uzumaki.png, Uzumaki-Senju_clans.png) + Uzushio arması.
  - koyu yüksek yakalı içlik (uzun kol), üstünde kahve-gri çapraz yakalı kimono (uzun kol, uyluğa iner)
  - gri savaş zırhı: göğüs levhası + altta üç lam, göğüste iki bağ düğmesi; kalçada lamlı levhalar (önde, yanlarda, arkada)
  - omuzların arkasından yukarı-dışa kalkan iki krem BURGU İP (sırta bağlı, bağ yerinde sarım)
  - zırhın sırtında kızıl Uzumaki girdabı (sarmal + dış halka)
  - koyu pantolon bedene oturur (dar.py), incikte gri koruyucu
python y_uzushio.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_uzushio_<g>.bin, sonra bitir.sh set_uzushio mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kaguya import burgu
from scipy.spatial import cKDTree

IC = R(.195, .185, .215); KIM = R(.430, .360, .300); KIMK = R(.300, .250, .205); ZIRH = R(.500, .515, .550); ZIRHK = R(.300, .310, .335)
PANT = R(.215, .205, .235); IP = R(.860, .820, .700); KIZIL = R(.720, .120, .110); SARGI_ = R(.300, .290, .310)


def girdap_sdf(tur=2.35, kal=.085):
    th = np.linspace(.35, tur * 2 * np.pi, 1400); r = .10 + .80 * (th - th[0]) / (th[-1] - th[0]); P = np.c_[np.cos(th) * r, np.sin(th) * r]
    kd = cKDTree(P)
    def f(u, w):
        d = kd.query(np.c_[np.ravel(u), np.ravel(w)])[0].reshape(np.shape(u)); return np.minimum(d, np.abs(np.hypot(u, w) - 1.0)) - kal
    return f


def set_uzushio(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(IC, PANT, kol=1.88, sargi=SARGI_, pa=.30, bol=0, yaka=.062)
    G.ust("kimono", KIM, KIMK, .250, "capraz", kol=1.86, kol_gen=.018, gen=.022, eri=KIM * .82, eri_en=.0140, vy=1.150, bel=True, ucgen=6400)
    zv, zf = G.zirh(ZIRH, ust=.070, alt=-.004, lam=3, kenar=ZIRHK, yaka=.40)
    G.kv, G.kW = G.zv, G.zW
    for sx in (-1, 1): G.dugme(sx * 18, G.boyun - .175 * o, .0085 * o, ZIRHK * .9, kal=.0040)
    G.kalca_levha(ZIRH, acilar=(-150, -100, -45, 0, 45, 100, 150), boy=.190, en=.060, lam=3, kenar=ZIRHK)
    G.kaval(ZIRH, ZIRHK, t0=.18, t1=.82)
    # --- sırtta kızıl girdap (zırhın üstüne ince kat)
    nz = j["Neck"][2]; pc = R(0, G.boyun - .215 * o, nz - .40)
    G.desen(pc, .070, girdap_sdf(), KIZIL, ad="desen", yuzey=(zv, zf), pay=.0072)
    # --- omuzların arkasından kalkan iki burgu ip
    Yz = K.Yuzey(zv, zf); e = G.kv, G.kW
    for sx in (-1, 1):
        O = np.array([[sx * .085 * o, G.boyun - .135 * o, nz - .40]]); q, fi, w, _ = Yz.yakin(O + R(0, 0, .30)[None] * 0)
        t = Yz.isin(O, np.array([[0, 0, 1.0]]), .6)[0]; B = (O + np.array([[0, 0, 1.0]]) * t[:, None])[0] if np.isfinite(t[0]) else q[0]
        B = B + R(0, 0, -.026 * o); tt = np.linspace(0, 1, 60)
        Q = B + np.outer(tt, R(sx * .110 * o, .380 * o, -.045 * o)) + np.outer(np.sin(tt * np.pi), R(sx * .018 * o, 0, -.022 * o))
        burgu(G, "dugum", Q, .0300 * o, IP * (1 - .03 * (sx > 0)))
        for k in range(3):                                                                    # bağ yerinde sarım
            a = np.linspace(0, 2 * np.pi, 40); Tq = nrm(Q[4] - Q[0]); X2 = nrm(np.cross(Tq, UP + R(0, 0, .01))); Y2 = np.cross(Tq, X2)
            P = Q[3 + k * 2] + (np.outer(np.cos(a), X2) + np.outer(np.sin(a), Y2)) * .0360 * o; G.tel(P, .0048 * o, ZIRHK * .8, "dugum", kapali=True)
        uc = Q[-1]; Tq = nrm(Q[-1] - Q[-5])
        for q_ in range(6):                                                                   # ucu: kısa çözük lifler
            aq = q_ * 2 * np.pi / 6; X2 = nrm(np.cross(Tq, UP + R(.01, 0, .02))); Y2 = np.cross(Tq, X2); dv = X2 * np.cos(aq) + Y2 * np.sin(aq)
            P2 = uc + dv * .009 * o + np.outer(np.linspace(0, 1, 6), Tq * .036 * o + dv * .014 * o); G.tel(P2, .0040 * o, IP * .9, "dugum")
    G.kv, G.kW = e; G.hedef.update({"dugum": 3600, "desen": 1200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_uzushio", g); set_uzushio(G); G.yaz("set_uzushio", "ozgun"); print("BITTI set_uzushio", g)
