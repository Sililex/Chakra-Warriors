import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
from ruh_ciz import *; from ruh_a import *
a = sys.argv[sys.argv.index("--") + 1:]; DX = float(a[0]); isler = a[1].split(","); SS = int(a[2]) if len(a) > 2 else 1; son_ek = a[3] if len(a) > 3 else "_taslak"
RENK = ((.08, .62, .6), (1.0, .8, .25)); T0 = time.time(); say = lambda *q: print("[%.0f]" % (time.time() - T0), *q, flush=True)
def kur(sure=0.0, dx=DX, sabit={}):
    A = Alan((-8.0, -1.3, -6.0), (7.0, 16.8, 6.2), dx)
    if "f" not in sabit:
        G = govde(A); sabit["f"] = A.f.copy(); sabit["G"] = G; c = A.f - bulanik(A.f, max(1, round(.13 / dx))); sabit["oy"] = bulanik(c, 1); Z = Alan((-7.5, 1.5, -3.5), (6, 12, 5.5), dx * .8); zirh(Z); sabit["Z"] = Z; say("yontu", A.n)
    f, G = sabit["f"], sabit["G"]; F_ = Alan(A.lo, A.lo + A.n * dx - dx * .5, dx); F_.f = f.copy(); F_.yas = np.zeros_like(f); F_.t0 = F_.t1 = 0
    if "kok" not in sabit:   # alev kökleri: yüzeyden; yukarı / geri bakan yerler, omuz, sırt, ön kol
        g = vdb.FloatGrid(1.5); g.copyFromArray(f); P, _, Q = g.convertToPolygons(isovalue=0.0); P = A.lo + P * dx; e = np.eye(3, dtype=np.float32) * dx; N = np.stack([ornek(A, f, P + e[i]) - ornek(A, f, P - e[i]) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; rg = np.random.default_rng(12); K = []
        yuz = np.linalg.norm(P - V3(HB[0], HB[1] - .4, HB[2] + .6), axis=1); W = np.clip(N[:, 1] * 1.0 - N[:, 2] * .75 + np.abs(N[:, 0]) * .3, 0, 2) * (P[:, 1] > 3.2) * (yuz > 1.55); el_ = np.minimum(np.linalg.norm(P - G, axis=1), np.linalg.norm(P - V3(*WL) - V3(-.2, -.2, 1), axis=1)); W *= el_ > 1.5
        for say_, r0, r1, l0, l1, ara, kosul in ((20, .30, .46, 4.2, 7.0, .62, (P[:, 1] > 7.0) & (N[:, 2] < .0)), (60, .14, .25, 2.0, 3.8, .5, P[:, 1] > 5.2), (130, .07, .13, 1.0, 2.2, .3, P[:, 1] > 4.2), (150, .04, .07, .5, 1.2, .2, P[:, 1] > 4.2)):
            w = W * kosul; c = rg.choice(len(P), size=min(6000, int((w > 0).sum())), replace=False, p=w / w.sum()); sec_ = []
            for q in c:
                if len(sec_) >= say_: break
                if all(np.linalg.norm(P[q] - P[z]) > ara for z in sec_): sec_.append(q)
            for q in sec_: K.append((P[q] - N[q] * r0 * .5, nrm(N[q] * .75 + V3(0, .8, -.2)), rg.uniform(r0, r1), rg.uniform(l0, l1), int(rg.integers(1 << 30)), "b"))
        for i in range(15): x_ = -3.1 + 6.2 * (i + rg.uniform(-.4, .4)) / 14; K.append((V3(x_, 8.35 - .09 * x_ * x_ + rg.uniform(-.5, .2), rg.uniform(-1.1, -.5)), nrm((x_ * .16, 1, -.25)), rg.uniform(.28, .58), rg.uniform(3.4, 9.5) * (1.1 - .09 * abs(x_)), int(rg.integers(1 << 30)), "y"))   # sırttaki yangın
        for i in range(14): K.append((V3(HB[0] + rg.uniform(-.7, .7), HB[1] + rg.uniform(.2, .8), HB[2] - rg.uniform(.5, 1.6)), nrm((rg.uniform(-.35, .35), .5, -.8)), rg.uniform(.14, .32), rg.uniform(2.4, 5.6), int(rg.integers(1 << 30)), "b"))   # baştan geriye yanan yele
        obk = [(0.35, 1.0), (1.25, .7), (2.1, 1.15), (3.05, .8), (3.9, 1.2), (4.75, .65), (5.5, 1.1)]
        for o, w in obk:   # bele doğru yükselen ayrı ayrı alevler
            for i in range(6): an = o + rg.normal() * .13; r = rg.uniform(.7, 3.0); K.append((V3(math.cos(an) * r, rg.uniform(-1.2, -.5), math.sin(an) * r * .85), nrm((-math.cos(an) * .42 * r / 2 - math.sin(an) * .22, 1, -math.sin(an) * .42 * r / 2 + math.cos(an) * .22)), rg.uniform(.16, .40) * w, rg.uniform(4.2, 8.2) * w, int(rg.integers(1 << 30)), "s"))
        for i in range(15):   # çevrede tek tek yanan küçük öbekler
            o = rg.uniform(0, 6.28); r0 = rg.uniform(2.9, 5.8); w = rg.uniform(.3, 1.2)
            for _ in range(int(rg.integers(1, 5))): K.append((V3(math.cos(o) * r0 - .3 + rg.normal() * .22, -.85, math.sin(o) * r0 * .75 + rg.normal() * .2), nrm((rg.normal() * .25, 1, rg.normal() * .2)), rg.uniform(.08, .24) * w ** .5, rg.uniform(1.3, 3.4) * w, int(rg.integers(1 << 30)), "y"))
        for sx, S0, E0, W0 in ((-1, SR, ER, WR), (1, SL, EL, WL)):   # dirsekten ve ön kolun arkasından kopan uzun diller
            S0, E0, W0 = V3(*S0), V3(*E0), V3(*W0)
            for u in np.linspace(-.05, .62, 9): p = E0 + (W0 - E0) * u + V3(sx * .15, .15 if sx > 0 else 0, -.35); K.append((p, nrm(nrm(E0 - W0) * .5 + V3(sx * .35, .7, -.5)), rg.uniform(.09, .22), rg.uniform(1.6, 3.2), int(rg.integers(1 << 30)), "b"))
        sabit["kok"] = K
    for p, y, r, L, th, yer in sabit["kok"]:
        rg = np.random.default_rng(th); faz = rg.uniform(0, 6.28); per = 1.1 + 1.6 * min(1, L / 4); o = ((sure / per + rg.uniform(0, 1)) % 1); bo = .72 + .34 * math.sin(o * 6.283); kes = max(0, (o - .72) / .28) * .55 if L > 1.2 and yer != 's' else 0; dil(F_, p + (V3(0, .5 * kes, 0) if kes else 0), y, r * (.9 + .15 * bo), L * bo * (1 + .3 * kes), rg, (.05, 1, -.5) if yer == "b" else (.0, 1, -.12), .2 if yer == "s" else .27 if L > 2.5 else .32, faz, sure, kes, k=.10 if yer == 's' else .3 if r > .3 else .16, cocuk=2 if r > .2 else 0)
    F, yas = F_.f, F_.yas; n1 = gurultu(A, (2.4, .7, 2.4), (0, -sure * 2.0, 0), 21); n2 = gurultu(A, (5.2, 1.5, 5.2), (0, -sure * 3.2, 0), 22); oy_ = (np.abs(n1 - .5) * 2 * .7 + np.abs(n2 - .5) * 2 * .3)   # alev yüzeyi: akış yönünde yarıklar, uçta kopuş
    F = np.where(f > dx * .5, np.minimum(F + yumusak(.10, .5, yas) * (.015 + .10 * yumusak(.30, .05, oy_)), f), F).astype(np.float32); say("alev")
    O = [agla(A, F, "govde", OL, {"isi": yas, "oyuk": sabit["oy"], "tur": 0})]; Z = sabit["Z"]; O.append(agla(Z, Z.f, "zirh", OL, {"tur": 1.0}))
    H = Alan((-1.7, -1.7, -2.6), (1.7, 3.3, 1.5), min(.026, dx * .45)); bas(H); hc = (H.f - bulanik(H.f, 4)) * 2.2 + bas_golge(H); eski = H.f.copy(); H.yas = np.zeros_like(H.f); H.t0 = H.t1 = 0; bas_alev(H, sure); ho = agla(H, H.f, "bas", 1.0, {"oyuk": np.where(H.f < eski - .004, 0, hc).astype(np.float32), "tur": np.where(H.yas > .03, 0, .3).astype(np.float32), "isi": H.yas}); yerlestir(ho, RB * 1.5, HB); O.append(ho)
    P, Q, B = kilic(G); isi = np.array([[.95, .60, .32, .1, .1, .32, .60][i % 7] if i >= 7 * 26 else (.5, .3, .1, .1, .1, .3, .5)[i % 7] for i in range(len(P))], np.float32); fn = np.zeros_like(P); np.add.at(fn, Q[:, 0], np.cross(P[Q[:, 1]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 0]])); fn = -fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9); O.append(blag("kilic", P, [Q], fn, {"isi": isi, "tur": 2.0}, OL))
    # kılıcın sırtından kopan alev
    sirt = [(P[k * 7 + 3], P[k * 7]) for k in range(0, 151)]; lo, hi = np.min([q[0] for q in sirt], 0) - 2.4, np.max([q[0] for q in sirt], 0) + 2.6; S = Alan(lo, hi, dx * .8); S.yas = np.zeros_like(S.f); rg0 = np.random.default_rng(5)
    ob = [(.20, .5), (.31, 1.2), (.37, .8), (.55, 1.5), (.60, .6), (.74, .9), (.90, 1.25), (.97, .6)]
    for i in range(80):
        o, w = ob[rg0.integers(len(ob))]; u = min(.985, max(.16, o + rg0.normal() * .028)) if rg0.uniform() < .72 else rg0.uniform(.16, .985); q0, q1 = sirt[int(u * 150)]; geri = nrm(q0 - q1); th = int(rg0.integers(1 << 30)); b = rg0.uniform(0, 1) ** 2.0; rg = np.random.default_rng(th); per = .7 + b; oo = (sure / per + rg.uniform(0, 1)) % 1; bo = .7 + .35 * math.sin(oo * 6.283); L = (.35 + 3.3 * b * w) * bo; ks = max(0, (oo - .62) / .38) * .6 if b > .15 else 0; y1 = nrm(-KD * rg0.uniform(-.25, .9) + geri * rg0.uniform(.1, .7) + V3(.1 + rg0.normal() * .15, .9, -.2 + rg0.normal() * .2)); dil(S, q0 - geri * .10 + (y1 * L * .25 * ks), nrm(geri * .8 - KD * rg0.uniform(-.2, .9)), .035 + .13 * b * w ** .5, L, rg, y1, rg0.uniform(.1, .42), rg.uniform(0, 6), sure, ks, .07, cocuk=2)
    O.append(agla(S, S.f, "kilic_alev", OL, {"isi": S.yas, "tur": 0}))
    ic = []
    if "kemik" not in sabit: B_ = Alan((-6, 1, -2.2), (5.2, 10.6, 4.4), max(dx * .75, .03)); kemik(B_); sabit["kemik"] = B_
    B_ = sabit["kemik"]; ic.append(agla(B_, B_.f, "kemik", OL, {"isi": 0.0})); K_ = Alan((-.5, 6.1, .5), (.5, 7.3, 1.2), .012); y0 = 6.35   # çağıran kişi: 1.8 m
    for sx in (1, -1): K_.yol([(sx * .025, y0 + .2, .86), (sx * .04, y0 + .1, .87), (sx * .045, y0, .86)], [.028, .022, .016], .01); K_.yol([(sx * .045, y0 + .33, .86), (sx * .085, y0 + .25, .87), (sx * .06, y0 + .19, .92)], [.02, .015, .012], .01)
    K_.kon((0, y0 + .2, .86), (0, y0 + .325, .86), .036, .046, .02); K_.elp((0, y0 + .385, .865), (.026, .034, .03), .012); ic.append(agla(K_, K_.f, "kisi_ic", OL, {"isi": 1.0})); g = []
    E = Alan((-.8, -.4, 0), (.8, .4, 1.2), .016)
    for sx in (1, -1): E.elp((sx * .255, -.03, .52), (.125, .022, .07), .01, x=(1, sx * .48, -.5 * sx))
    eo = agla(E, E.f, "goz", 1.0, {}); yerlestir(eo, RB * 1.5, HB); M = Alan((-.5, -1.0, .1), (.5, -.3, 1.0), .02); M.elp((0, -.68, .42), (.24, .07, .16), .02); mo = agla(M, M.f, "agiz", 1.0, {}); yerlestir(mo, RB * 1.5, HB); say("ag", [len(o.data.vertices) for o in O]); return O, ic, [eo], [mo]
def yerlestir(o, R, c):
    n = len(o.data.vertices); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], np.float32); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", v); w = (C.T @ v.reshape(-1, 3).T); w = (C @ (R @ w + np.array(c, np.float32)[:, None]) * OL).T; o.data.vertices.foreach_set("co", w.astype(np.float32).ravel()); a = o.data.attributes["nn"]; a.data.foreach_get("vector", v); w = (C @ R @ C.T @ v.reshape(-1, 3).T).T; w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; a.data.foreach_set("vector", w.astype(np.float32).ravel()); o.data.update()
KAM = {"tam": ((-20, -86, 3.0), (-8, 0, 32.5), 75, (1920, 1200)), "yuz": ((7, -46, 25), (0, -7, 36.0), 36, (1600, 1200)), "el": ((-40, -46, 40), (-24, -3, 47), 26, (1600, 1200)), "silah": ((-30, -95, 48), (-38, 0, 57), 46, (1600, 1200))}
ADAM = ((-17.5, -62), 170); EV = ("k2_ev_a", [((25, -20), 25), ((40, -8), -10)]); AG = [(-36, -16, 0, 0, 1.1), (-46, 4, 1, 40, 1.0), (31, 8, 1, 70, 1.1), (46, -6, 0, 10, 1.2), (-60, 22, 0, 20, 1.3), (58, 26, 1, 30, 1.2), (22, 38, 1, 50, 1.2), (-26, 46, 1, 0, 1.1), (75, 60, 1, 0, 1.4), (-80, 60, 0, 0, 1.4), (0, 75, 1, 0, 1.3), (-52, -20, 0, 200, .8)]
ISIK = [((-4, -14, 9), 50000), ((8, -26, 13), 20000), ((-26, -8, 40), 30000), ((4, -30, 24), 22000), ((-10, -50, 5), 2200), ((18, -36, 9), 9000)]
if __name__ == "__main__":
    sc = temizle(); O, ic, gz, ag = kur()
    for gece in (False, True):
        ad = "gece" if gece else "gunduz"
        if not any(i.endswith(ad) or i == "hepsi" for i in isler): continue
        C, L = cevre(gece, ISIK, (.35, .95, .85), EV, AG, ADAM); tum = O + ic + gz + ag
        for k, (yer, bak, fov, res) in KAM.items():
            if "hepsi" not in isler and k + "_" + ad not in isler: continue
            kamera(yer, bak, fov, (res[0] * SS, res[1] * SS)); bg = arka(tum, C); dis = veri(O, tum); bn = veri(ic, tum); gd = [veri(gz, tum), veri(ag, tum)]; gd[1]["pay"] = .02; gd[1]["ic"] = .75; im, _ = boya(bg, dis, bn, gd, RENK, yer, OL, 0, gece, kal=max(1, round(1.6 * SS))); yaz(kucult(im, SS) if SS > 1 else im, os.path.join(YON, "A_%s_%s%s.png" % (k, ad, son_ek))); say(k, ad)
        for o in C + L: bpy.data.objects.remove(o)
