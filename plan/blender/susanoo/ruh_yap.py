"""ruh_yap.py -- modül(ruh_a|ruh_b|ruh_c) çözünürlük işler [süper örnek] [ek] : gün/gece, yakın çekim, tek silah, hareket karesi"""
import sys, os, time, importlib; sys.path.insert(0, os.path.dirname(__file__))
a = sys.argv[sys.argv.index("--") + 1:]; from ruh_ciz import *; import ruh_ciz; M = importlib.import_module(a[0]); globals().update({k: v for k, v in vars(M).items() if not k.startswith("__")})
DX = float(a[1]); isler = a[2].split(","); SS = int(a[3]) if len(a) > 3 else 1; son_ek = a[4] if len(a) > 4 else "_taslak"; ruh_ciz.KOR = getattr(M, "KOR", ruh_ciz.KOR)
RENK = getattr(M, "RENK", ((.08, .62, .6), (1.0, .8, .25))); T0 = time.time(); say = lambda *q: print("[%.0f]" % (time.time() - T0), *q, flush=True)
def kokler_kur(A, f, G):
    """alev kökleri: yüzeyden (yukarı / geri bakan yerler) + modülün kendi kökleri + ayrı ayrı yanan taban"""
    dx = A.dx; g = vdb.FloatGrid(1.5); g.copyFromArray(f); P, _, Q = g.convertToPolygons(isovalue=0.0); P = A.lo + P * dx; e = np.eye(3, dtype=np.float32) * dx; N = np.stack([ornek(A, f, P + e[i]) - ornek(A, f, P - e[i]) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; rg = np.random.default_rng(12); K = []
    yuz = np.linalg.norm(P - YUZ_SAKIN, axis=1); W = np.clip(N[:, 1] * 1.0 - N[:, 2] * .75 + np.abs(N[:, 0]) * .3, 0, 2) * (P[:, 1] > 3.2) * (yuz > 1.55); e_ = np.linalg.norm(P - G, axis=1)
    for q in EL_SAKIN: e_ = np.minimum(e_, np.linalg.norm(P - q, axis=1))
    W *= e_ > 1.45
    for say_, r0, r1, l0, l1, ara, kosul in YUZEY if "YUZEY" in globals() else ((20, .30, .46, 4.2, 7.0, .62, lambda P, N: (P[:, 1] > 7.0) & (N[:, 2] < .0)), (60, .14, .25, 2.0, 3.8, .5, lambda P, N: P[:, 1] > 5.2), (130, .07, .13, 1.0, 2.2, .3, lambda P, N: P[:, 1] > 4.2), (150, .04, .07, .5, 1.2, .2, lambda P, N: P[:, 1] > 4.2)):
        w = W * kosul(P, N); c = rg.choice(len(P), size=min(6000, int((w > 0).sum())), replace=False, p=w / w.sum()); sec_ = []
        for q in c:
            if len(sec_) >= say_: break
            if all(np.linalg.norm(P[q] - P[z]) > ara for z in sec_): sec_.append(q)
        for q in sec_: b = rg.uniform(0, 1) ** 1.6; K.append((P[q] - N[q] * r0 * .5, nrm(N[q] * .75 + V3(rg.normal() * .2, .8, -.2 + rg.normal() * .2)), r0 + (r1 - r0) * b, l0 * .7 + (l1 * 1.15 - l0 * .7) * b, int(rg.integers(1 << 30)), "b"))
    K += kokler(rg, G)
    for o, w in OBEK:   # bele doğru yükselen, aralarında boşluk olan ayrı alevler
        for i in range(6): an = o + rg.normal() * .13; r = rg.uniform(.7, 3.0); K.append((V3(math.cos(an) * r, rg.uniform(-1.2, -.5), math.sin(an) * r * .85), nrm((-math.cos(an) * .42 * r / 2 - math.sin(an) * .22, 1, -math.sin(an) * .42 * r / 2 + math.cos(an) * .22)), rg.uniform(.16, .40) * w, rg.uniform(4.2, 8.2) * w, int(rg.integers(1 << 30)), "s"))
    for i in range(15):
        o = rg.uniform(0, 6.28); r0 = rg.uniform(2.9, 5.8); w = rg.uniform(.3, 1.2)
        for _ in range(int(rg.integers(1, 5))): K.append((V3(math.cos(o) * r0 - .3 + rg.normal() * .22, -.85, math.sin(o) * r0 * .75 + rg.normal() * .2), nrm((rg.normal() * .25, 1, rg.normal() * .2)), rg.uniform(.08, .24) * w ** .5, rg.uniform(1.3, 3.4) * w, int(rg.integers(1 << 30)), "y"))
    return K
def silah_kur(G, sure, dx, yalniz=False):
    O = []; parca, sirt, YN, ob, adet = silah(G)
    for i, (P, Q, isi, *tr) in enumerate(parca):
        fn = np.zeros_like(P); np.add.at(fn, Q[:, 0], np.cross(P[Q[:, 1]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 0]])); fn = -fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9); O.append(blag("silah%d" % i, P, [Q], fn, {"isi": isi, "tur": tr[0] if tr else 2.0}, OL))
    lo, hi = np.min([q[0] for q in sirt], 0) - 2.4, np.max([q[0] for q in sirt], 0) + 2.8; S = Alan(lo, hi, dx * .8); S.yas = np.zeros_like(S.f); S.t0 = S.t1 = 0; rg0 = np.random.default_rng(5); n = len(sirt) - 1
    for i in range(int(ob[0][0] * n) - 4, n - 2): S.kon(sirt[i][0], sirt[i + 1][0], .05 * (1 - .6 * i / n), .05 * (1 - .6 * (i + 1) / n), .04)   # sırt boyunca kesintisiz kor
    for i in range(adet):
        o, w = ob[rg0.integers(len(ob))]; u = min(.985, max(ob[0][0] - .04, o + rg0.normal() * .028)) if rg0.uniform() < .72 else rg0.uniform(ob[0][0] - .04, .985); q0, q1 = sirt[int(u * n)]; geri = nrm(q0 - q1); th = int(rg0.integers(1 << 30)); b = rg0.uniform(0, 1) ** 2.0; rg = np.random.default_rng(th); per = .7 + b; oo = (sure / per + rg.uniform(0, 1)) % 1; bo = .7 + .35 * math.sin(oo * 6.283); L = (.35 + 3.3 * b * w) * bo; ks = max(0, (oo - .62) / .38) * .6 if b > .15 else 0; y1 = nrm(-YN * rg0.uniform(-.25, .9) + geri * rg0.uniform(.1, .7) + V3(.1 + rg0.normal() * .15, .9, -.2 + rg0.normal() * .2)); dil(S, q0 - geri * .04 + (y1 * L * .25 * ks), nrm(geri * .8 - YN * rg0.uniform(-.2, .9)), .035 + .13 * b * w ** .5, L, rg, y1, rg0.uniform(.1, .42), rg.uniform(0, 6), sure, ks, .16, cocuk=2, sivrikok=.3)
    O.append(agla(S, S.f, "silah_alev", OL, {"isi": S.yas, "tur": 0})); return O
def kur(sure=0.0, dx=DX, sabit={}):
    A = Alan(*KUTU, dx)
    if "f" not in sabit:
        G = govde(A); sabit["f"] = A.f.copy(); sabit["G"] = G; c = A.f - bulanik(A.f, max(1, round(.13 / dx))); sabit["oy"] = bulanik(c, 1); Z = Alan(ZKUTU[0], ZKUTU[1], dx * .8) if "ZKUTU" in globals() else Alan((-7.5, 1.5, -3.5), (6, 12, 5.5), dx * .8); zirh(Z); sabit["Z"] = Z; sabit["kok"] = kokler_kur(A, sabit["f"], G); x, y, z = A.xyz((slice(None),) * 3); u = np.minimum.reduce([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in [G] + EL_SAKIN]) + .7 * gurultu(A, (1.6, .8, 1.6), (0, 0, 0), 3); sabit["el"] = np.where(u < 1.75, .3, 0).astype(np.float32)   # eller yoğun
        say("yontu", A.n)
    f, G = sabit["f"], sabit["G"]; A.f = f.copy(); A.yas = np.zeros_like(f); A.t0 = A.t1 = 0
    for p, y, r, L, th, yer in sabit["kok"]:
        rg = np.random.default_rng(th); faz = rg.uniform(0, 6.28); per = 1.1 + 1.6 * min(1, L / 4); o = ((sure / per + rg.uniform(0, 1)) % 1); bo = .72 + .34 * math.sin(o * 6.283); kes = max(0, (o - .72) / .28) * .55 if L > 1.2 and yer != "s" else 0; dil(A, p + (V3(0, .5 * kes, 0) if kes else 0), y, r * (.9 + .15 * bo), L * bo * (1 + .3 * kes), rg, (.05, 1, -.5) if yer == "b" else (.0, 1, -.12), .2 if yer == "s" else .27 if L > 2.5 else .32, faz, sure, kes, k=.10 if yer == "s" else .3 if r > .3 else .16, cocuk=2 if r > .2 else 0)
    F, yas = A.f, A.yas; n1 = gurultu(A, (2.4, .7, 2.4), (0, -sure * 2.0, 0), 21); n2 = gurultu(A, (5.2, 1.5, 5.2), (0, -sure * 3.2, 0), 22); oy_ = (np.abs(n1 - .5) * 2 * .7 + np.abs(n2 - .5) * 2 * .3)   # akış yönünde yarıklar
    F = np.where(f > dx * .5, np.minimum(F + yumusak(.10, .5, yas) * (.015 + .10 * yumusak(.30, .05, oy_)), f), F).astype(np.float32); say("alev")
    Z = sabit["Z"]; O = [agla(A, F, "govde", OL, {"isi": yas, "oyuk": sabit["oy"], "tur": sabit["el"]}), agla(Z, Z.f, "zirh", OL, {"tur": 1.0})]
    H = Alan((-1.7, -1.8, -2.6), (1.7, 3.3, 1.5), min(.026, dx * .45)); bas(H); hc = (H.f - bulanik(H.f, 4)) * 2.2 + bas_golge(H); eski = H.f.copy(); H.yas = np.zeros_like(H.f); H.t0 = H.t1 = 0; bas_alev(H, sure); us = np.broadcast_to(ust(*H.xyz((slice(None),) * 3)), H.n); hy = np.where(us, np.maximum(H.yas, .12), H.yas).astype(np.float32)
    ho = agla(H, H.f, "bas", 1.0, {"oyuk": np.where((H.f < eski - .004) | us, 0, hc).astype(np.float32), "tur": np.where(hy > .03, 0, .3).astype(np.float32), "isi": hy}); yerlestir(ho, RB * BOLCEK, HB); O.append(ho); O += silah_kur(G, sure, dx)
    ic = []
    if "kemik" not in sabit: B_ = Alan((-6, 1, -2.2), (5.2, 10.6, 4.4), max(dx * .75, .03)); kemik(B_); sabit["kemik"] = B_
    B_ = sabit["kemik"]; ic.append(agla(B_, B_.f, "kemik", OL, {"isi": 0.0})); kx, y0, kz = KISI; K_ = Alan((kx - .5, y0 - .2, kz - .4), (kx + .5, y0 + .7, kz + .4), .012)   # çağıran kişi: 1.8 m
    for sx in (1, -1): K_.yol([(kx + sx * .025, y0 + .2, kz), (kx + sx * .04, y0 + .1, kz + .01), (kx + sx * .045, y0, kz)], [.028, .022, .016], .01); K_.yol([(kx + sx * .045, y0 + .33, kz), (kx + sx * .085, y0 + .25, kz + .01), (kx + sx * .06, y0 + .19, kz + .06)], [.02, .015, .012], .01)
    K_.kon((kx, y0 + .2, kz), (kx, y0 + .325, kz), .036, .046, .02); K_.elp((kx, y0 + .385, kz), (.026, .034, .03), .012); ic.append(agla(K_, K_.f, "kisi_ic", OL, {"isi": 1.0}))
    E = Alan((-1, -1, -.5), (1, 1, 1.4), .016)
    for c, r, x in GOZ: E.elp(c, r, .01, x=x)
    eo = agla(E, E.f, "goz", 1.0, {}); yerlestir(eo, RB * BOLCEK, HB); Mz = Alan((-1, -1.6, -.4), (1, .2, 1.4), .02); Mz.elp(*AGIZ, .02); mo = agla(Mz, Mz.f, "agiz", 1.0, {}); yerlestir(mo, RB * BOLCEK, HB); say("ag", [len(o.data.vertices) for o in O]); return O, ic, [eo], [mo]
def yerlestir(o, R, c):
    n = len(o.data.vertices); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], np.float32); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", v); w = (C.T @ v.reshape(-1, 3).T); w = (C @ (R @ w + np.array(c, np.float32)[:, None]) * OL).T; o.data.vertices.foreach_set("co", w.astype(np.float32).ravel()); a = o.data.attributes["nn"]; a.data.foreach_get("vector", v); w = (C @ R @ C.T @ v.reshape(-1, 3).T).T; w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; a.data.foreach_set("vector", w.astype(np.float32).ravel()); o.data.update()
ADAM = ((-17.5, -62), 170); EV = ("k2_ev_a", [((25, -20), 25), ((40, -8), -10)]); AG = [(-36, -16, 0, 0, 1.1), (-46, 4, 1, 40, 1.0), (31, 8, 1, 70, 1.1), (46, -6, 0, 10, 1.2), (-60, 22, 0, 20, 1.3), (58, 26, 1, 30, 1.2), (22, 38, 1, 50, 1.2), (-26, 46, 1, 0, 1.1), (75, 60, 1, 0, 1.4), (-80, 60, 0, 0, 1.4), (0, 75, 1, 0, 1.3), (-52, -20, 0, 200, .8)]
ISIK = [((-4, -14, 9), 50000), ((8, -26, 13), 20000), ((-26, -8, 40), 30000), ((4, -30, 24), 22000), ((-10, -50, 5), 2200), ((18, -36, 9), 9000)]

def ciz(O, ic, gz, ag, C, yer, bak, fov, res, gece, sure, dosya, SS=SS):
    tum = O + ic + gz + ag; kamera(yer, bak, fov, (res[0] * SS, res[1] * SS)); bg = arka(tum, C); dis = veri(O, tum); bn = veri(ic, tum); gd = [veri(gz, tum), veri(ag, tum)]; gd[1]["pay"] = .02; gd[1]["ic"] = .75; im, _ = boya(bg, dis, bn, gd, RENK, yer, OL, sure, gece, kal=max(1, round(1.6 * SS))); yaz(kucult(im, SS) if SS > 1 else im, os.path.join(YON, dosya))
if __name__ == "__main__":
    sc = temizle(); I = ISIK if "ISIK" in vars(M) else ISIK
    if "silah" in isler:   # tek başına silah: sade zemin
        parca, sirt, YN, *_ = silah(V3(0, 0, 0)); O = silah_kur(V3(0, 0, 0), 0.0, DX * .7); bos = blag("bos", np.array([(0, -900, 0), (1, -900, 0), (1, -901, 0), (0, -901, 0)], np.float32), [np.array([(0, 1, 2, 3)])], None, {}, 1.0); tum = O + [bos]; ort, yer, up = SILAH_KAM; kamera(yer, ort, 40, (2000 * SS, 1200 * SS))
        sc.camera.rotation_euler = (sc.camera.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(up), 3, "Z")).to_euler(); d = veri(O, tum); b = veri([bos], tum); h, w = d["m"].shape; bg = np.empty((h, w, 3), np.float32); bg[:] = lin((.72, .77, .82)); im, _ = boya(bg, d, b, [], RENK, yer, OL, 0, False, kal=max(1, round(1.6 * SS)), taban=-999); yaz(kucult(im, SS) if SS > 1 else im, os.path.join(YON, AD + "_silah%s.png" % son_ek)); say("silah")
        for o in tum: bpy.data.objects.remove(o)
    if any(i != "silah" for i in isler):
        S_ = {}; O, ic, gz, ag = kur(0.0, DX, S_)
        for gece in (False, True):
            ad = "gece" if gece else "gunduz"
            if not any(i.endswith(ad) for i in isler): continue
            C, L = cevre(gece, ISIK, (.35, .95, .85) if RENK[0][1] > .5 else tuple(min(1, x * 1.3 + .1) for x in RENK[0]), EV, AG, ADAM)
            for k, (yer, bak, fov, res) in KAM.items():
                if k + "_" + ad in isler: ciz(O, ic, gz, ag, C, yer, bak, fov, res, gece, 0.0, "%s_%s_%s%s.png" % (AD, k, ad, son_ek)); say(k, ad)
            if "film_" + ad in isler:
                n = 24; yer, bak, fov, res = KAM["tam"]
                for i in range(n):
                    if i:
                        for o in O + ic + gz + ag: bpy.data.objects.remove(o)
                        O, ic, gz, ag = kur(i / 12, DX, S_)
                    ciz(O, ic, gz, ag, C, yer, bak, fov, (1280, 800), gece, i / 12, "film/%s_%s_%03d.png" % (AD, ad, i), 1)
            for o in C + L: bpy.data.objects.remove(o)
