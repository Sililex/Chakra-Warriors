"""ss_ganseki: Ganseki (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/kaya.png (kullanıcının ürettirdiği tasarım; köy işareti alınmadı)
  - önü açık, bele varmayan kiremit ceket: dik açık yaka, dirsekte biten bol kollar, etek ve kol ağzında kırık kaya katmanı şeritleri
  - koyu dar içlik, ön kolda altıgen taş plakalar (aralarından kor sızar), sağ pazıda işaretsiz levha
  - çift kemer + iki toka, sağ kalçada tozlu kaya çantası, dizleri yamalı bol pantolon, kiremit baldır sargısı
python y_ss_ganseki.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
KIR, KIR_A, KIR_G = H("9A452F"), H("B05A3E"), H("6E3022"); SER = H("5E231C"); KOY, KOY_A = H("2C292E"), H("3B373D"); PAN, PAN_A = H("37333A"), H("4A454D"); KEM, KEM_G = H("4A4238"), H("2E2923"); MET = H("A9ABB0"); TAS, TAS_A = H("35323A"), H("4B4852"); KOR = H("E0752A"); BEZ, BEZ_A = H("8C8168"), H("CFC8B6")


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY + .062 * o; B = T.govde_boru(alt - .05, G.belY + .20 * o, lambda y, A: .020 * o, sark=.05)
    def sdf(p): t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0185 + .021 * ss(.15, .85, t) * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.55, alt - .05, -.32], [.55, 1.46 * o, .36], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, v[:, 1] - alt); v, f = K.kes(v, f, ny + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); h = np.clip((v[:, 1] - alt) / (ny - alt), 0, 1); v, f = K.kes(v, f, np.where(v[:, 2] > nz, np.abs(v[:, 0]) - (.052 + .022 * (1 - h)) * o, .05))
    _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); v, f = K.kes(v, f, np.where(kw > .35, (.90 - t) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f); k = np.sin(v[:, 1] / o * 34 + 20 * np.abs(v[:, 0]) / o) * ss(ny, alt, v[:, 1]); v = v + n * (k * .0024 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); dok = .5 + .5 * np.sin(v[:, 0] * 240 + v[:, 1] * 90) * np.sin(v[:, 1] * 240); s = np.clip(k * .5, -1, 1)[:, None]; c = np.where(s > 0, KIR + (KIR_A - KIR) * s, KIR + (KIR_G - KIR) * -s) * (1 - .08 * dok)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.3); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], KOY, c[src]), W[src]); G.hedef["ceket"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    basamak = lambda q: np.clip(np.abs(np.mod(q, 2) - 1) * 4 - 1.5, 0, 1)                                                     # kaya katmanı gibi kırık çizgi
    dg = np.radians(np.linspace(0, 360, 400)); D = np.stack([np.sin(dg), 0 * dg, np.cos(dg)], 1)
    for y0, en in ((.018, .0105), (.043, .0065)):
        y = alt + (y0 + .016 * basamak(np.degrees(dg) / 34)) * o; O = np.c_[0 * dg, y, np.full(400, nz)]; tt = Yt.isin(O + D * .34, -D, .34)[0]; P = O + D * (.34 - tt)[:, None]; ok = np.isfinite(tt) & (np.where(np.isfinite(tt), .34 - tt, 9) < .20) & ~((P[:, 2] > nz) & (np.abs(P[:, 0]) < .085 * o)); ix = np.where(ok)[0]
        for g in np.split(ix, np.where(np.diff(ix) > 1)[0] + 1):
            if len(g) > 14: G.giy("biye", *Y.serit(Yt, P[g], en * o, .0026, False, yum=.8)[:2], SER)
    for sd in Y.YON:
        a, e = j[sd + "UpperArm"], j[sd + "LowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); u = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; w_ = np.cross(ek, u); q = np.linspace(0, 2 * np.pi, 120, endpoint=False); Dk = np.cos(q)[:, None] * u + np.sin(q)[:, None] * w_
        for t0, en in ((.80, .0100), (.69, .0060)):
            O = a + ek * ((t0 - .05 * basamak(q / np.pi * 4)) * L_)[:, None]; tt = Yt.isin(O + Dk * .13, -Dk, .13)[0]; ok = np.isfinite(tt); r = np.interp(np.arange(120), np.where(ok)[0], .13 - tt[ok]) if ok.sum() > 30 else np.full(120, .06); G.giy("biye", *Y.serit(Yt, O + Dk * r[:, None], en * o, .0026, True, yum=.8)[:2], SER)
    G.hedef["biye"] = 4200; return v, f, W


def levha_r(G, ad, P, D, kal, dis, ic, ken, wf):
    m = P.shape[0] * P.shape[1]; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; A, B_ = np.tile(dis, (m, 1)), np.tile(ic, (m, 1)); G.T.ekle(ad, vv, ff, np.r_[A if s else B_, B_ if s else A, np.tile(ken, (len(vv) - 2 * m, 1))], wf(vv))


def yaka(G, v, W):
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 96, 12; a = np.radians(np.linspace(34, 326, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 6, mode="nearest"); s = np.linspace(0, 1, nr); r = r0[:, None] + (.020 + .040 * s ** 1.3) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.026 - .030 * on[:, None] + s * (.086 + .012 * on[:, None])) * o
    levha_r(G, "yaka", P, np.repeat(D, nr, 0), .0052 * o, KIR, KOY, SER, lambda x: Y.agirlik_kop(T, x, v, W)); G.hedef["yaka"] = 1800


def kollar(G):
    """çıplak ön kol + kor sızan altıgen taş plakalar"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - .60) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n)); G.kolluk(KOR, 1.24, 1.90, (), pay=.0065); G.kolluk(TAS, 1.88, 1.95, (), pay=.0120); th = np.radians(np.arange(6) * 60 + 30)
    for sd, y_ in Y.YON.items():
        b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((c - b)[None])[0]; L_ = np.linalg.norm(c - b); u = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; w_ = np.cross(ek, u); V = T.v[(T.kolW > .5) & (T.v[:, 0] * y_ > 0)]; h = (V - b) @ ek / L_; l_ = np.linalg.norm(V - b - ((V - b) @ ek)[:, None] * ek, axis=1); N = 7; Yk = K.Yuzey(T.v, T.f[((T.kolW > .5) & (T.v[:, 0] * y_ > 0))[T.f].all(1)])
        for k in range(5):
            t0 = .30 + .135 * k; m = (np.abs(h - t0) < .10) & (l_ < .065); r = (np.percentile(l_[m & (l_ < .048)], 60) if m.sum() > 8 else .032 * o) + .0085 * o; R_ = min(np.pi * r / N * 1.10, .0215 * o)
            for i in range(N):
                a = 2 * np.pi * (i + .5 * (k % 2)) / N; d = np.cos(a) * u + np.sin(a) * w_; x = np.cross(ek, d); q_ = Yk.isin((b + ek * t0 * L_ + d * .09)[None], -d[None], .09)[0][0]; C = b + ek * t0 * L_ + d * (min(.09 - q_, .05) + .0068 * o if np.isfinite(q_) else .036 * o); kal = (.0085 + .0030 * ((i * 5 + k * 3) % 4) / 3) * o; hx = np.cos(th)[:, None] * x * R_ * 1.02 + np.sin(th)[:, None] * ek * R_ * 1.12; P0, P1, P2 = C + hx, C + hx * .97 + d * kal * .7, C + hx * .74 + d * kal; vv = np.r_[P0, P1, P2, (C + d * kal * 1.06)[None]]; ff = []
                for g in range(2):
                    for q in range(6): p, s = g * 6 + q, g * 6 + (q + 1) % 6; ff += [[p, s, s + 6], [p, s + 6, p + 6]]
                ff += [[12 + q, 12 + (q + 1) % 6, 18] for q in range(6)]; ff = np.array(ff); e = np.cross(vv[ff[-1][1]] - vv[ff[-1][0]], vv[ff[-1][2]] - vv[ff[-1][0]]) @ d; ff = ff if e > 0 else ff[:, ::-1]; to = .85 + .3 * ((i * 7 + k * 11) % 5) / 4; w0 = Y.agirlik_kop(T, (b + ek * t0 * L_)[None], T.v, T.W)[0]; T.ekle("tas", vv, ff, np.r_[np.tile(TAS * .7, (6, 1)), np.tile(TAS * to, (6, 1)), np.tile(TAS_A * to, (7, 1))], np.repeat(w0[None], 19, 0))
    G.hedef["tas"] = 9000


def pazi(G, v, f, W):
    """sağ pazıda bant + işaretsiz perçinli levha"""
    o, T, j = G.o, G.T, G.j; a, e = j["RightUpperArm"], j["RightLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(-.75, .15, .62); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); Yt = K.Yuzey(v, f); q = np.linspace(0, 2 * np.pi, 61)
    def r_(t, D): tt = Yt.isin(a + ek * t * L_ + D * .13, -D, .13)[0]; ok = np.isfinite(tt); return gaussian_filter1d(np.interp(np.arange(len(D)), np.where(ok)[0], .13 - tt[ok]), 3, mode="nearest")
    w0 = Y.agirlik_kop(T, (a + ek * .45 * L_)[None], v, W)[0]; wf = lambda vv: np.repeat(w0[None], len(vv), 0); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.33, .56, 7); P = np.stack([a + ek * s * L_ + D * (r_(s, D) + .004 * o)[:, None] for s in t], 1); levha_r(G, "pazibant", P, np.repeat(D, 7, 0), .0045 * o, KOY, KOY, KOY_A, wf)
    q = np.linspace(-.50, .50, 21); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.355, .535, 5); rr = np.mean([r_(s, D).mean() for s in t])+ .004 * o; P = np.stack([a + ek * s * L_ + D * (rr + .0095 * o) for s in t], 1); levha_r(G, "levha", P, np.repeat(D, 5, 0), .0045 * o, MET, MET * .6, MET * .8, wf)
    for i in (2, 18):
        for s in (1, 3): n = D[i]; b = Y.kutu(P[i, s] + n * .0045 * o, np.cross(ek, n), ek, n, .0026 * o, .0026 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, wf(b[0]))
    G.hedef.update(pazibant=500, levha=420)


def bel(G):
    o, T = G.o, G.T; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); ic = [q for q in T.parca if q["ad"].startswith("ic")]; V = np.r_[pv, ic[0]["v"]] if ic else pv; F = np.r_[pf, ic[0]["f"] + len(pv)] if ic else pf; Wb = np.r_[Wp, ic[0]["W"]] if ic else Wp; G.yuzey(V, F, Wb); Yt = K.Yuzey(V, F); cz = G.j["Hips"][2]; q = np.radians(np.linspace(0, 360, 90, endpoint=False)); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1)
    def yer(dg, y): d = R(np.sin(np.radians(dg)), 0, np.cos(np.radians(dg))); t = Yt.isin((R(0, y, cz) + d * .5)[None], -d[None], .5)[0][0]; return R(0, y, cz) + d * ((.5 - t) if np.isfinite(t) else .13 * o), d
    for y0, eg, r_ in ((.004, .0, KEM), (-.032, .010, KEM * .86)):
        y = G.belY + (y0 + eg * np.sin(q)) * o; O = np.c_[0 * q, y, np.full(90, cz)]; t = Yt.isin(O + D * .5, -D, .5)[0]; r = gaussian_filter1d(np.where(np.isfinite(t), .5 - t, .12 * o), 3, mode="wrap") + .006 * o; r = np.r_[r, r[:1]]; D2, O2 = np.r_[D, D[:1]], np.r_[O, O[:1]]; P = np.stack([O2 + UP * s * o + D2 * r[:, None] for s in np.linspace(-.0125, .0125, 5)], 1); levha_r(G, "kemer", P, np.repeat(D2, 5, 0), .0055 * o, r_, KEM_G, KEM_G, lambda x: Y.agirlik_kop(T, x, V, Wb)); p, d = yer(6, G.belY + y0 * o); X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], V, Wb)[0]; c = p + d * .015 * o
        for ax, bx, cx, dx in ((0, .0165, .016, .0035), (0, -.0165, .016, .0035), (.0145, 0, .0035, .018), (-.0145, 0, .0035, .018), (.004, 0, .010, .0022)): b = Y.kutu(c + (X_ * ax + UP * bx) * o, X_, UP, d, cx * o, dx * o, .0030 * o, .0016); T.ekle("toka", b[0], b[1], MET, np.repeat(w0[None], len(b[0]), 0))
    p, d = yer(-50, G.belY - .085 * o); X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], V, Wb)[0]; c = p + d * .026 * o; rs = np.random.default_rng(2)
    for of, hx, hy, hz, rd, kk in ((R(0, 0, 0), .042, .050, .020, .012, BEZ), (UP * .046, .045, .009, .023, .007, BEZ * .82), (UP * .053, .036, .008, .015, .006, KEM_G)):
        b = Y.kutu(c + of * o, X_, UP, d, hx * o, hy * o, hz * o, rd); vb, fb = K.bol(b[0], b[1]) if kk is BEZ else (b[0], b[1]); vb, fb = K.bol(vb, fb) if kk is BEZ else (vb, fb); C = np.tile(kk, (len(vb), 1))
        if kk is BEZ: z = ((vb - c) @ UP) / o; le = np.sin(vb @ X_ * 190 + 2 * np.sin(vb[:, 1] * 130)) * np.sin(vb[:, 1] * 210); m = ss(.1, .5, le) * ss(.012, -.030, z); C = C + (BEZ_A - C) * m[:, None]
        T.ekle("canta", vb, fb, C, np.repeat(w0[None], len(vb), 0))
    for sx in (-.007, .007): b = Y.kutu(c + (X_ * sx + UP * .020 + d * .0215) * o, X_, UP, d, .0022 * o, .022 * o, .0022 * o, .0012); T.ekle("canta", b[0], b[1], KEM_G, np.repeat(w0[None], len(b[0]), 0)); b = Y.kutu(c + (X_ * sx - UP * .004 + d * .0225) * o, X_, UP, d, .0038 * o, .0055 * o, .0034 * o, .0020); T.ekle("canta", b[0], b[1], KEM_G, np.repeat(w0[None], len(b[0]), 0))
    b = Y.kutu(c + (UP * .072 - d * .008) * o, X_, UP, d, .010 * o, .028 * o, .0035 * o, .0020); T.ekle("canta", b[0], b[1], KEM, np.repeat(w0[None], len(b[0]), 0)); G.hedef.update(kemer=1400, toka=700, canta=3600)
    e = G.kv, G.kW, G.Yt; G.kv, G.kW = pv, Wp; bes = lambda u, w: np.max([np.abs(u) - .62, -w - .80, w - .95 + .55 * np.abs(u)], 0)                                # diz yaması + içinde kare parça
    for y_ in (1, -1):
        m = (pv[:, 0] * y_ > 0) & (np.abs(pv[:, 1] - G.diz) < .05 * o); r = pv[m]; p = R(r[:, 0].mean(), G.diz + .030 * o, r[:, 2].max()); G.desen(p, .092, bes, PAN_A, ad="yama", yuzey=(pv, pf), pay=.0030, kal=.0026, bol=2); G.desen(p + UP * .022 * o, .040, lambda u, w: np.maximum(np.abs(u), np.abs(w)) - .85, PAN * 1.05, ad="yama", yuzey=(pv, pf), pay=.0055, kal=.0016, bol=2)
    G.kv, G.kW, G.Yt = e; G.hedef["yama"] = 1500


def ss_ganseki(G):
    dar.tak(G, pay=(.0070, .0180, .0240, .0220, .0088)); G.alt(KOY, PAN, kol=.70, sargi=KIR_G, pa=.70, bol=.036, yaka=.034); kollar(G); bel(G); v, f, W = ceket(G); yaka(G, v, W); pazi(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_ganseki", g); ss_ganseki(G); G.yaz("ss_ganseki", "ozgun"); print("BITTI", g)
