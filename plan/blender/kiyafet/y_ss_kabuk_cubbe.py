"""ss_kabuk_cubbe: Kara Koromo (yalnız erkek) — 2026-12-28. Kaynak: Jigen (refs/anime/jigen.jpg: beyaz kimono cübbe, çapraz derin yaka) + oyundaki tanım
("bileğe inen beyaz cübbe (etek ucu ve geniş kol ağızlarında siyah şeritler, halkalı püsküllü kırmızı kuşak), kırmızı kol ısıtıcı, siyah pantolon, terlik").
  - BİLEĞE İNEN BEYAZ CÜBBE: çapraz derin yaka, GENİŞ KOLLAR; etek ucunda ve kol ağızlarında İKİ SİYAH ŞERİT
  - KIRMIZI KUŞAK: önde düğüm, sarkan uçlar, HALKA ve PÜSKÜL
  - önkolda KIRMIZI KOL ISITICI, SİYAH PANTOLON
python y_ss_kabuk_cubbe.py m  → _tmp/kiyafet_bl/ozgun/ss_kabuk_cubbe_m.bin, sonra bitir.sh ss_kabuk_cubbe m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

BEYAZ_ = R(.900, .900, .910); BEYAZK = R(.700, .700, .730); SIYAH = R(.090, .085, .095); KIRMIZI = R(.600, .120, .130); ALTIN = R(.780, .620, .300)


def kol_t(G, v, sd):
    """v'nin sd önkolu boyunca konumu: 1 dirsek, 2 bilek (yalnız o kolda)"""
    a, b = G.j[sd + "LowerArm"], G.j[sd + "Hand"]; d = b - a; t = ((v - a) @ d) / (d @ d)
    return np.where(G.kolda(v, sd) & (v[:, 0] * Y.YON[sd] > .14 * G.o), 1.0 + t, -9.0)


def ss_kabuk_cubbe(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); G.ten_gogus(G.belY + .090 * o)
    G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False)
    G.kolluk(KIRMIZI, 1.30, 1.94, (), pay=.0050)                                                    # kol ısıtıcı
    et = G.ay + .070 * o
    G.ust("cubbe", BEYAZ_, BEYAZK, (G.kalca - et) / o, "capraz", kol=1.60, kol_gen=.050, gen=.026, kat=.010, vy=G.boyun - .190 * o, eri=BEYAZ_ * .97, eri_en=.022, biye_en=.0050, yirt=.18, bel=True, ucgen=8000)
    G.sirt_pant_sil(et + .040 * o)
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.kusak(KIRMIZI, aci=24, kat=3, uc=True); bP, bN = G.bP, G.bN
    for sd in ("Left", "Right"):                                                                   # kol ağzında iki siyah şerit
        for t, en in ((1.555, .020), (1.500, .008)): uzuv_halka(G, W_c, sd, "kol", t, en, SIYAH, kal=.0030, yuk=.0010)
    for yy, en in ((et + .030 * o, .022), (et + .058 * o, .009)):                                  # etek ucunda iki siyah şerit (yırtmaçta kesilir)
        G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
        A = np.linspace(-180, 180, 181); a_ = np.radians(A); d_ = np.stack([np.sin(a_), 0 * a_, np.cos(a_)], 1)
        ok = np.isfinite(G.D.isin(np.c_[d_[:, 0] * .7, np.full(181, yy), d_[:, 2] * .7 + j["Neck"][2] * .5], -d_, 1.2)[0]); dd = np.diff(np.r_[0, ok.astype(int), 0]); b0, b1 = np.where(dd == 1)[0], np.where(dd == -1)[0]
        for u0, u1 in zip(b0, b1):
            if u1 - u0 >= 4: G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0])); G.cizgi(A[u0:u1], np.full(u1 - u0, yy), SIYAH, en, .0030, "serit")
    p, X_, Z_ = G._yer(bP, bN, 44); c = p + Z_ * .018 * o - UP * .036 * o; a = np.linspace(0, 2 * np.pi, 33)
    G.tel(c + np.outer(np.cos(a), X_) * .021 * o + np.outer(np.sin(a), UP) * .021 * o, .0032 * o, ALTIN, ad="halka", kapali=True)
    for k, dx in enumerate((-.004, -.0015, .0015, .004)):                                          # püskül
        q0 = c - UP * .021 * o + X_ * dx * o; G.tel(np.array([q0 - UP * s * .110 * o + Z_ * .003 * o * np.sin(s * 3 + k) for s in np.linspace(0, 1, 10)]), .0020 * o, KIRMIZI * .9, ad="puskul")
    G.hedef.update({"cubbe": 7600, "halka": 120, "puskul": 200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kabuk_cubbe", g); ss_kabuk_cubbe(G); G.yaz("ss_kabuk_cubbe", "ozgun"); print("BITTI ss_kabuk_cubbe", g)
