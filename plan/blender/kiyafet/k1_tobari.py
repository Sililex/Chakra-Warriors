"""1. Tobari Junkai-gi (özgün): kapitone çapraz kapanan devriye yeleği, katlı omuzluk, sargılı önkol, bölmeli etek levhaları, dolak + tabi."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as P, ortak as O
from kit import ss, nrm, hexc
from takim import Takim, boya, disari
from scipy.ndimage import gaussian_filter1d
T = Takim(1, "tobari", "TOBARI JUNKAI-GI"); TAZE = "eski" not in sys.argv
LAC, OKR, KOM, TAS, BEZ, DERI, AHS, MET = (hexc(x) for x in ("46597a", "c98f3f", "4a424e", "6a6058", "d9ccb0", "6f4a33", "a5713f", "8d8f94")); by, bh = T.b("boyun"), T.b("kalca")

# ---- 1. benzetim: gömlek + pantolon
def f_gom(p):
    d, kl, W = T.d(p); q = np.maximum(O.kol_s(T, p, "l") * (p[:, 0] > 0), O.kol_s(T, p, "r") * (p[:, 0] < 0)); of = 0.007 + 0.009 * np.clip(kl, 0, 1) * ss(0.02, 0.12, q); of = of - 0.012 * ss(0.27, 0.325, q) * (kl > 0.5); of = of - 0.002 * ss(1.42, 1.46, p[:, 1]); return d - of
gv, gf = K.sdf_ag(f_gom, (-.52, .88, -.22), (.52, 1.58, .22), 0.0088, 1.2)
for s, g in O.YS: gv, gf = K.kes(gv, gf, np.where(gv[:, 0] * g > 0.17, 0.345 - O.kol_s(T, gv, s), 1))
gv, gf = K.kes(gv, gf, 1.487 - gv[:, 1] + 0.30 * (by[2] - gv[:, 2]).clip(-.05, .06)); gv, gf = K.kes(gv, gf, np.where(np.abs(gv[:, 0]) < .2, gv[:, 1] - 0.95, 1)); gv, gf = K.en_buyuk(gv, gf)
_, kl, _ = T.d(gv); kls = kl.copy(); L = K.komsu(gf, len(gv))
for _ in range(10): kls = 0.5 * kls + 0.5 * (L @ kls)
pr = O.birikim([(0, .02), (.10, .06), (.18, .22), (.26, .30), (.31, .30), (.35, .05)]); rest = O.kol_uzat(T, gv, pr, ss(0.3, 0.8, kls)); qs = np.where(gv[:, 0] > 0, O.kol_s(T, gv, "l"), O.kol_s(T, gv, "r")); kk = np.abs(gv[:, 0]) > 0.17
pin = np.maximum(ss(1.44, 1.462, gv[:, 1]) * (~kk), np.maximum(ss(0.318, 0.333, qs) * kk, ss(0.985, 0.965, gv[:, 1]) * (~kk)))
T.sim_ekle("gom", gv, gf, pin, rest, buyu=0.012, kare=45, egil=1.6, ger=20)
def f_pan(p):
    d, kl, W = T.d(p); y = p[:, 1]; of = 0.008 + 0.016 * ss(0.98, 0.80, y) * ss(0.36, 0.60, y) + 0.008 * ss(0.62, 0.44, y) - 0.012 * ss(0.44, 0.36, y); return np.where(kl > 0.4, 0.08, d - of)
pv, pf = K.sdf_ag(f_pan, (-.30, .28, -.22), (.30, 1.10, .24), 0.009, 1.2); pv, pf = K.kes(pv, pf, 1.05 - pv[:, 1]); pv, pf = K.kes(pv, pf, pv[:, 1] - 0.335); pv, pf = K.en_buyuk(pv, pf)
pr2 = O.birikim([(-1.05, .0), (-.90, .02), (-.70, .05), (-.60, .16), (-.50, .20), (-.40, .26), (-.335, .08)]); r2 = pv.copy(); r2[:, 1] -= pr2(-pv[:, 1]); r2[:, 0] = r2[:, 0] + 0.03 * (pv[:, 0] - np.sign(pv[:, 0]) * .09) * ss(1.0, .85, pv[:, 1])
T.sim_ekle("pan", pv, pf, np.maximum(ss(1.0, 1.03, pv[:, 1]), ss(0.372, 0.352, pv[:, 1])), r2, buyu=0.012, kare=45, egil=1.6, ger=20)
R = T.sim(TAZE)
gv, pv = K.duzle(R["gom"], gf, 2), K.duzle(R["pan"], pf, 2); gv, gf = K.bol(gv, gf); gv = K.duzle(gv, gf, 3); pv, pf = K.bol(pv, pf); pv = K.duzle(pv, pf, 3)
Wg, Wp = K.agirlik(gv, gf, T.Y, T.W), K.agirlik(pv, pf, T.Y, T.W); Yp = K.Yuzey(pv, pf); Yg = K.Yuzey(gv, gf)

# ---- 2. yelek: gerdirilmiş kalıp, kapitone kanallar, köprücükten kalçaya çapraz kapanış
def f_yel(p):
    d, kl, W = T.d(p); of = 0.021 + 0.004 * ss(1.35, 1.2, p[:, 1]) + 0.004 * ss(1.05, .95, p[:, 1]); return np.where(kl > 0.55, 0.05, d - of)
yv, yf = K.sdf_ag(f_yel, (-.26, .90, -.20), (.26, 1.56, .22), 0.0075, 2.0); xl = lambda y: 0.158 - 0.014 * ss(1.40, 1.33, y) + 0.10 * ss(1.305, 1.265, y)
yv, yf = K.kes(yv, yf, xl(yv[:, 1]) - np.abs(yv[:, 0])); yv, yf = K.kes(yv, yf, yv[:, 1] - (0.965 - 0.02 * np.cos(np.arctan2(yv[:, 0], yv[:, 2])))); bo = lambda v: (np.hypot(v[:, 0] / 0.066, (v[:, 2] - by[2]) / np.where(v[:, 2] > by[2], 0.070, 0.040)) - 1) * 0.08 + ss(1.41, 1.37, v[:, 1]) * .3
yv, yf = K.kes(yv, yf, 1.452 - yv[:, 1])
yv, yf = K.kes(yv, yf, bo(yv)); yv, yf = K.en_buyuk(yv, yf); yv, yf = K.bol(yv, yf); yv = K.duzle(yv, yf, 2)
def kapitone(v, f, A=0.0050):
    n = K.normaller(v, f); a = np.arctan2(v[:, 0], v[:, 2]); yan = np.abs(np.sin(a)); t = (v[:, 1] - 0.36 * np.abs(v[:, 0]) * np.where(v[:, 2] > 0, 1, 1)) / 0.047; q = np.abs(2 * (t - np.floor(t)) - 1); h = A * (1 - q ** 3.2); s = v[:, 0] / 0.092 + 0.5 * (np.floor(t) % 2); q2 = np.abs(2 * (s - np.floor(s)) - 1); return v + n * h[:, None] - n * (0.0018 * ss(0.90, 1.0, q))[:, None]
hat = lambda v: v[:, 0] - (0.062 - 0.55 * (1.40 - v[:, 1]))                                                   # kapanış: sol köprücükten sağ kalçaya
onde = lambda v: v[:, 2] > 0.0
sol_v, sol_f = K.kes(yv, yf, np.where(onde(yv), hat(yv) + 0.022, 1)); sag_v, sag_f = K.kes(yv, yf, np.where(yv[:, 2] > -.004, -hat(yv), -1)); sag_v, sag_f = K.kes(sag_v, sag_f, sag_v[:, 2] + 0.003); sag_v, sag_f = K.en_buyuk(sag_v, sag_f)
sn = K.normaller(sag_v, sag_f); sag_v = sag_v + sn * (0.0085 * ss(0.0, 0.055, sag_v[:, 2]) + 0.0015)[:, None]
for ad, (v, f) in (("yelek_a", (sol_v, sol_f)), ("yelek_b", (sag_v, sag_f))):
    v = kapitone(v, f); v = disari(v, Yg, 0.004); v2, f2, src, ast = K.kenarla(v, f, 0.005, 0.03); c = boya(v2, f2, LAC, 1.25, 0.05, ast=ast, astar=KOM * .8, e0=0.0009); T.ekle(ad, v2, f2, c, hedef=3200 if ad == "yelek_a" else 1400, tur=16)
    bv, bf = P.biye(v, f, 0.012, 0.0030, ad=0.017); T.ekle("biye_" + ad[-1], bv, bf, boya(bv, bf, OKR, 0.8, 0.06, olcek=0.05), tur=16)
    if ad == "yelek_a": Ya = K.Yuzey(v, f)
    else: Yb = K.Yuzey(v, f)
Yy = K.Yuzey(*P.birlestir((Ya.v, Ya.f), (Yb.v, Yb.f)))

# ---- 3. dik yaka: iki katlı, önde çapraz açık
def yaka(h0, h1, r0, r1, bos, c, kal=0.0065, kay_=0.0):
    a = np.linspace(-np.pi + bos, np.pi - bos, 36) + np.pi + 0.35; t = np.linspace(0, 1, 5); V = []
    Yt = K.Yuzey(*P.birlestir((Yy.v, Yy.f), (Yg.v, Yg.f))); q = np.stack([np.sin(a) * r0, np.full(len(a), 1.475), by[2] + .004 + np.cos(a) * r0 * 1.02], 1); h, _, _ = Yt.isin(q, np.array([[0, -1., 0]]), .2); h = np.where(np.isfinite(h), 1.475 - h, np.nan); h = np.where(np.isnan(h), np.nanmedian(h), h); tb = gaussian_filter1d(h, 2.5, mode="nearest") - .004; print("yaka tabani", tb.min().round(3), tb.max().round(3))
    for q in t:
        r = r0 + (r1 - r0) * q; y = tb + (h1 - h0) * q - 0.018 * q * np.exp(-((((a - 0.35 + np.pi) % (2 * np.pi)) - np.pi) / 0.5) ** 2); V.append(np.stack([np.sin(a) * r, y, by[2] + 0.004 + np.cos(a) * r * 1.02 + 0.006 * q], 1))
    v = np.concatenate(V); f = K.izgara_yuz(len(t), len(a)); m = K.normaller(v, f); f = f if (m * (v - [0, 1.46, by[2]])).sum() > 0 else f[:, ::-1]; bz = (v, f); v, f, _, ast = K.cift_yuz(v, f, kal); return v, f, ast, bz
v, f, ast, bz = yaka(1.430, 1.486, 0.079, 0.075, 0.42, LAC); bv, bf = P.biye(*bz, .009, .0024, ad=.013); T.ekle("yakab", bv, bf, boya(bv, bf, OKR, .8, .06, olcek=.05), tur=20); T.ekle("yaka", v, f, boya(v, f, LAC * 0.92, 1, 0.05, ast=ast, astar=OKR * 0.85), tur=20)

# ---- 4. omuzluk: üst üste iki dolgulu kat
def f_omz(of):
    return lambda p: T.d(p)[0] - of
for s, g in O.YS:
    o, d, b, a1, a2 = O.kol_ek(T, s); lo = np.minimum(o - .12, o + .12) - [.02, .06, .03]; hi = o + [.14, .10, .14]; uz = nrm(a1 * [1, 1, .3]); Yo = K.nrm(np.array([g * 0.80, 0.62, 0.0]))
    for k, (of, bas, son, yan) in enumerate(((0.030, 0.030, 0.128, 0.076), (0.040, -0.030, 0.078, 0.066))):
        v, f = K.sdf_ag(f_omz(of), lo, hi, 0.0085, 2.4); q = (v - o) @ nrm(np.array([g * 0.62, -0.78, 0])); zz = v[:, 2] - o[2] - 0.004
        m = np.minimum(np.minimum(son - 0.020 * (zz / yan) ** 2 - q, q + (0.055 if k else 0.012)), yan * (1 - 0.22 * ss(0.03, son, q)) - np.abs(zz)); m = np.minimum(m, (v - o) @ Yo + 0.030); v, f = K.kes(v, f, m); v, f = K.en_buyuk(v, f, en_az=.5); v, f = K.bol(v, f); v = K.duzle(v, f, 3); n = K.normaller(v, f); q = ((v - o) @ nrm(np.array([g * 0.62, -0.78, 0]))) / 0.030; e = np.abs(2 * (q - np.floor(q)) - 1); v = v + n * (0.0040 * (1 - e ** 3))[:, None]
        v = disari(v, Yy if False else Yg, 0.006); v2, f2, _, ast = K.kenarla(v, f, 0.006, 0.02); T.ekle("omuz%d_%s" % (k, s), v2, f2, boya(v2, f2, LAC * (0.90 if k == 0 else 1.06), 1.2, 0.05, ast=ast, astar=KOM * .7, e0=0.0009), hedef=560, tur=26); bv, bf = P.biye(v, f, 0.010, 0.0026, ad=0.017); T.ekle("omuzb%d_%s" % (k, s), bv, bf, boya(bv, bf, OKR, .8, .06, olcek=.05), tur=26)

# ---- 5. gömlek (yeleğin örttüğü yer atılır) + pantolon
n = K.normaller(gv, gf); t, _, _ = Yy.isin(gv, n, 0.05); q = np.where(np.isfinite(t), 1.0, 0.0); L = K.komsu(gf, len(gv))
for _ in range(26): q = 0.4 * q + 0.6 * (L @ q)
qk = O.kol_s(T, gv, "l") * (gv[:, 0] > 0) + O.kol_s(T, gv, "r") * (gv[:, 0] < 0); v, f, W = K.kes(gv, gf, 0.992 - q, Wg); W = K.nrm(W) if False else W / W.sum(1, keepdims=True); v, f, W = K.en_buyuk(v, f, W, en_az=.1); T.ekle("gomlek", v, f, boya(v, f, KOM, 1.1, 0.035, olcek=.2, yum=9, e0=.0014), W=W, hedef=3300)
v, f, W = K.kes(pv, pf, 1.0 - pv[:, 1], Wp); T.ekle("pantolon", v, f, boya(v, f, TAS, 1.1, 0.035, olcek=.2, yum=10, e0=.0016, toz=(0.34, 0.60, hexc("85775f"), 0.30)), W=W, hedef=3500)

# ---- 6. önkol sargısı + bilek bağı
Ygk = K.Yuzey(*P.birlestir((T.v, T.G.f), K.kes(gv, gf, np.abs(gv[:, 0]) - .2)[:2]))
for s, g in O.YS:
    o, d, b, a1, a2 = O.kol_ek(T, s); v, f = P.sargi(Ygk, d, a2, [0, 0, 1], 0.092, 0.236, 6, 0.0040, egim=0.007, nt=26, pay=0.0050, R0=0.09, tohum=3 + (g > 0)); T.ekle("sargi_" + s, v, f, boya(v, f, BEZ, 1.0, 0.07, olcek=0.03, e0=0.0008))
    for h in (0.108, 0.205):
        v, f = P.bilezik(Ygk, d, a2, [0, 0, 1], h, h + 0.009, 0.0030, pay=0.0085, nt=30, R0=0.09, egim=0.004); T.ekle("bag_%s%d" % (s, h * 1000), v, f, boya(v, f, DERI, .8, .05))

# ---- 7. dolak (baldır) + tabi + taban
T.zorla = lambda v: v[:, 1] < 0.30
Ybp = K.Yuzey(*P.birlestir((T.v, T.G.f), K.kes(pv, pf, 0.42 - pv[:, 1])[:2]))
for s, g in O.YS:
    dz, ab = T.b("baldir_" + s), T.b("ayak_" + s); e = nrm(dz - ab); h1 = np.linalg.norm(dz - ab); v, f = P.sargi(Ybp, ab, e, [0, 0, 1], 0.030, 0.252, 7, 0.0042, egim=0.010, nt=26, pay=0.006, R0=0.12, tohum=11 + (g > 0), yum=1.6); T.ekle("dolak_" + s, v, f, boya(v, f, LAC * 0.80, 1, .06, olcek=.06, toz=(0.10, 0.26, hexc("8a7a62"), 0.4)))
    for h in (0.075, 0.150, 0.225):
        v, f = P.bilezik(Ybp, ab, e, [0, 0, 1], h, h + 0.013, 0.0032, pay=0.0118, nt=26, R0=0.12, yum=1.8); T.ekle("dbag_%s%d" % (s, h * 1000), v, f, boya(v, f, OKR * .95, .8, .05)); C = T.Y.isin((ab + e * (h + 0.006) + nrm(np.array([g, 0, .35])) * .12)[None], -nrm(np.array([g, 0, .35]))[None])[0][0]; q = ab + e * (h + .006) + nrm(np.array([g, 0, .35])) * (.12 - C + 0.0145); v, f = P.dondur([(0.0, .0045), (.0055, .0042), (.0075, .002), (.0078, -.004)], q, nrm(np.array([g, 0, .35])), n=10); T.ekle("dug_%s%d" % (s, h * 1000), v, f, boya(v, f, AHS, .3, .0), tur=2)
    v, f = O.cizme(T, s, 0.0065, 0.165, 0.0075); n = K.normaller(v, f); v, f, _, ast = K.kenarla(v, f, 0.003, 0.012); T.ekle("tabi_" + s, v, f, boya(v, f, KOM * 0.95, .9, .05, toz=(-0.01, 0.07, hexc("7d6d58"), 0.45)), hedef=700); v, f = O.ayak_taban(T, s, 0.0085, 0.0062); T.ekle("taban_" + s, v, f, boya(v, f, DERI * 0.75, .6, .05), hedef=300, tur=4)

# ---- 8. etek levhaları: önde iki, arkada iki, yanda birer; belden sarkan kapitone kat
def f_etk(p): d, kl, W = T.d(p); y = p[:, 1]; return np.where(kl > .4, .08, d - (0.026 + 0.030 * ss(0.98, 0.74, y)))
ev, ef = K.sdf_ag(f_etk, (-.28, .60, -.24), (.28, 1.06, .26), 0.0085, 2.6); aci = lambda v: np.degrees(np.arctan2(v[:, 0], v[:, 2] - 0.0))
for i, (m0, yr, alt, kt) in enumerate(((30.5, 24, .775, 1), (-30.5, 24, .775, 1), (149.5, 24, .772, 1), (-149.5, 24, .772, 1), (90, 36, .800, 0), (-90, 36, .800, 0))):
    a = (aci(ev) - m0 + 180) % 360 - 180; t = ss(1.0, .76, ev[:, 1]); m = np.minimum((yr + 1.5 * t - np.abs(a)) / 57 * 0.16, np.minimum(ev[:, 1] - alt - 0.05 * (np.abs(a) / yr) ** 3 * 0.55, 0.992 - ev[:, 1])); v, f = K.kes(ev, ef, m); v, f = K.en_buyuk(v, f, en_az=.6); v, f = K.bol(v, f); v = K.duzle(v, f, 2); n = K.normaller(v, f); q = (v[:, 1] - .5) / 0.047 - 0.9 * np.abs((aci(v) - m0 + 180) % 360 - 180) / 57 * 1.0; e = np.abs(2 * (q - np.floor(q)) - 1); v = v + n * (0.0045 * (1 - e ** 3) + 0.0065 * kt)[:, None]; v = disari(v, Yp, 0.007)
    v2, f2, _, ast = K.kenarla(v, f, 0.005, 0.035); yg = 0 if i > 3 else int(np.sign(np.sin(np.radians(m0)))); T.ekle("etek%d" % i, v2, f2, boya(v2, f2, LAC * .97 if kt else KOM * 1.05, 1.2, .05, ast=ast, astar=KOM * .8, e0=.0009), hedef=480, W=T.yanli(v2, f2, yg)); We = T.yanli(v, f, yg); Ye = K.Yuzey(v, f); bv, bf = P.biye(v, f, .011, .0026, ad=.019); T.ekle("etekb%d" % i, bv, bf, boya(bv, bf, OKR, .8, .06, olcek=.05), kay=(Ye, We))

# ---- 9. kemer, toka, cepler, ahşap düğmeler
Yk = K.Yuzey(*P.birlestir((Yy.v, Yy.f), (ev, ef))); v, f = P.bilezik(Yk, [0, 0.985, 0.004], [0, 1, 0], [0, 0, 1], -.012, .032, .0055, pay=.004, nt=72, R0=.30, yum=3); T.ekle("kemer", v, f, boya(v, f, DERI, .9, .07, olcek=.05, gloss=.10), tur=30); Yk2 = K.Yuzey(v, f)
def tak(ad, o, u, w, hat, kal, renk, gl=0, tur=20, **k):
    v, f, S, nn = P.yama(Yk2 if k.pop("k2", 0) else k.pop("Y", Yy), o, u, w, hat, kal, **k); T.ekle(ad, v, f, boya(v, f, renk, .7, .05, olcek=.04, gloss=gl), tur=tur); return v, f, S, nn
tak("toka", [0.0, .995, .2], [1, 0, 0], [0, 1, 0], (.052, .056), .0050, MET, .8, k2=1, nu=12, nv=12, bombe=.003, uzak=.3); tak("toka2", [0.0, .995, .2], [1, 0, 0], [0, 1, 0], (.030, .030), .0098, MET * .72, .5, k2=1, nu=8, nv=8, bombe=.002, uzak=.3)
Yh = K.Yuzey(*P.birlestir((Yy.v, Yy.f), (Yk2.v, Yk2.f), (ev, ef)))
for g in (1, -1):
    an = np.radians(62 * g); d = np.array([np.sin(an), 0, np.cos(an)]); u = np.array([np.cos(an), 0, -np.sin(an)]); o = np.array([0, .935, .0]) + d * .17; v, f, S, nn = P.yama(Yh, o, u, [0, 1, 0], (.082, .088), .026, bombe=.006, d=d, nu=14, nv=14, kose=.014, uzak=.2, yum=4, pay=.004); T.ekle("cep%d" % g, v, f, boya(v, f, DERI * 1.08, 1, .06, olcek=.04, gloss=.05), tur=30); Yc = K.Yuzey(v, f)
    v, f, S, nn = P.yama(Yc, o + [0, .026, 0] + d * .05, u, [0, 1, 0], (.092, .050), .0045, bombe=.002, d=d, nu=14, nv=8, kose=.016, uzak=.2, yum=1.5, pay=.0012); T.ekle("kapak%d" % g, v, f, boya(v, f, DERI * .86, .8, .06, olcek=.04, gloss=.05), tur=30); Yc = K.Yuzey(v, f); c = S[7, 1] + nn[7, 1] * .008; v, f = P.dondur([(0, .006), (.006, .0052), (.0078, .002), (.008, -.004)], c, d, n=12); T.ekle("cdug%d" % g, v, f, boya(v, f, MET, .3, 0, gloss=.8), tur=2)
Yo = K.Yuzey(Yb.v, Yb.f)
for i, y in enumerate((1.335, 1.235, 1.135)):
    x = 0.062 - 0.55 * (1.40 - y); c = np.array([x, y, .22]); dg = nrm(np.array([.48, .88, 0])); t, fi, w = Yy.isin(c[None], np.array([[0, 0, -1.]]), .4); c = c + [0, 0, -t[0]]; n = nrm(Yy.al(Yy.n, fi, w))[0]; dg = nrm(dg - n * (dg @ n)); yn = np.cross(n, dg)
    v, f = P.boru(np.stack([c + dg * a + n * (.0105 + .0 * a) for a in np.linspace(-.019, .019, 9)]), .0052 * np.array([.55, .85, 1, .92, .78, .92, 1, .85, .55]), 10); T.ekle("cubuk%d" % i, v, f, boya(v, f, AHS, .4, .10, olcek=.015), tur=2)
    lp = np.stack([c + yn * a - dg * b * 0 + n * h for a, h in ((-.040, .002), (-.030, .005), (-.015, .0125), (0, .0162), (.015, .0125), (.030, .005), (.040, .002)) for b in (0,)]); v, f = P.boru(P.egri(lp, 16), .0026, 7, burgu=90, dis=.10); T.ekle("ilmek%d" % i, v, f, boya(v, f, OKR * .9, .5, .05), tur=2)
    for sg in (-1, 1): v, f, _, _ = P.yama(Yy, c + yn * .042 * sg, dg, yn, (.020, .016), .003, d=n, nu=5, nv=5, kose=.005, uzak=.1); T.ekle("bt%d%d" % (i, sg), v, f, boya(v, f, DERI, .6, .04), tur=20)
T.bitir()
