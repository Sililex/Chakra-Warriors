"""Kil kus (Kibaku Nendo: Tori, binek): kendi tasarimimiz. Iri yuvarlak govde, kisa kalin boyun; yuvarlak bas, kafanin arkasindan
geriye yatik iki tuy demeti, kas cikintisi altinda yuvarlak goz, kisa duz koni gaga, boyun dibinde kil halka; genis kanatlar, on kenar
kalin kemik, arka kenarda yuvarlak uclu bes iri tuy; yelpaze kuyruk (yuvarlak uclu bes tuy); iki kalin bacak, uc onde bir arkada
penceli parmak. Kullanan sirtta durur.
on +Y, sag +X, z yukari, metre. 60 kare/sn. blender -b --python kil_kus.py -- kil_kus"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/dei_bl'))
kit.FPS = 60
from ortak import *
from y_uv import finish2
AD = sys.argv[-1] if len(sys.argv) > 1 and not sys.argv[-1].endswith('.py') else 'kil_kus'
E = lambda *L: list(L); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph)

# ------------------------------------------------------------------ olculer
LE = [A(0.75, 0.75, 0.55), A(2.00, 0.88, 0.78), A(3.30, 0.62, 0.92), A(4.50, 0.15, 0.97), A(5.70, -0.50, 0.94)]
LR = [0.30, 0.26, 0.20, 0.13, 0.05]
TE = [A(0.75, -1.00, 0.38), A(1.90, -1.60, 0.55), A(3.00, -1.90, 0.70), A(4.00, -1.80, 0.80), A(4.95, -1.35, 0.88), A(5.70, -0.50, 0.94)]
HIP = A(0.45, -0.15, -0.40); KNE = A(0.56, 0.05, -1.10); ANK = A(0.50, 0.12, -1.70)
SEAT = A(0, 0.10, 0.82); MOUTH = A(0, 4.06, 0.92)


def bones():
    B = [("root", (0, 0, 0), (0, 1, 0), None), ("govde", (0, -1.4, 0), (0, 0.9, 0.1), "root"), ("gogus", (0, 0.9, 0.1), (0, 1.6, 0.4), "govde"),
         ("boyun", (0, 1.6, 0.4), (0, 2.45, 1.15), "gogus"), ("bas", (0, 2.45, 1.15), (0, 3.9, 1.2), "boyun"),
         ("binek", tuple(SEAT), tuple(SEAT + A(0, 0, .5)), "govde"), ("agiz", tuple(MOUTH), tuple(MOUTH + A(0, .5, -.05)), "bas"),
         ("k0", (0, -1.4, 0), (0, -2.6, 0.02), "govde"), ("k1", (0, -2.6, 0.02), (0, -3.95, 0.05), "k0")]
    for S, q in sides():
        X = lambda v: tuple(A(v[0] * q, v[1], v[2]))
        B += [("kan1." + S, X(LE[0]), X(LE[2]), "gogus"), ("kan2." + S, X(LE[2]), X(LE[3]), "kan1." + S), ("kan3." + S, X(LE[3]), X(LE[4]), "kan2." + S),
              ("bac1." + S, X(HIP), X(KNE), "govde"), ("bac2." + S, X(KNE), X(ANK), "bac1." + S), ("ayak." + S, X(ANK), X(ANK + A(0, .6, -.2)), "bac2." + S)]
    return B


def sculpt():
    s = Sculpt()
    s.ell((0, -0.10, 0.0), (0.92, 1.75, 0.80), "govde", ["govde"], k=.5)
    s.ell((0, 0.85, 0.05), (0.88, 0.95, 0.82), "govde", ["gogus", "govde"], k=.6)
    s.tube([(0, 1.35, 0.32), (0, 1.95, 0.78), (0, 2.45, 1.15)], [(.64, .62), (.52, .52), (.47, .47)], "boyun", ["boyun"], k=.35, up=(0, 0, 1))
    s.ell((0, 2.72, 1.38), (.60, .72, .60), "bas", ["bas"], k=.28)
    for q in (1, -1):                                                                                     # kafanin arkasindan iki tuy demeti
        s.tube([(q * .22, 2.55, 1.85), (q * .36, 2.15, 2.08), (q * .46, 1.72, 2.12)], [(.10, .07), (.08, .06), (.02, .02)], "tepe", ["bas"], k=.08)
    s.tube([(0, 3.10, 1.40), (0, 3.50, 1.31), (0, 3.86, 1.22)], [(.30, .26), (.18, .16), (.04, .04)], "gaga", ["bas"], k=.12)     # kisa duz koni gaga
    s.ell((0, 2.95, 1.72), (.50, .22, .10), "bas", ["bas"], k=.10)                                         # kas cikintisi
    s.tube([(-.62, 1.55, .48), (-.30, 1.78, .66), (0, 1.86, .72), (.30, 1.78, .66), (.62, 1.55, .48)], [.08, .08, .08, .08, .08], "yaka", ["boyun"], k=.04)   # boyun halkasi
    hd = [q for q in s.pr if q["tag"] == "bas"]

    def yuzey(p0, d):
        p0 = A(*p0); d = unit(A(*d))
        for k in range(300):
            q = p0 + d * k * .01; v = 1e3
            for h in hd:
                v = smin(np.array([v]), h["fn"](q[None])[:1], h["k"])[0]
            if v < 0:
                return q
        return p0
    for S, q in sides():
        e = yuzey((q * 1.5, 2.92, 1.52), (-q, 0, 0)); s.ell(tuple(e + A(q * .03, 0, 0)), (.12, .12, .12), "", [], k=.03, op="sub")   # goz deligi
        X = lambda v: tuple(A(v[0] * q, v[1], v[2]))
        s.tube([X(HIP + A(-.15, 0, .35)), X(HIP), X((HIP + KNE) / 2), X(KNE)], [.42, .36, .30, .25], "bacak", ["bac1." + S, "govde"], k=.25)
        s.tube([X(KNE), X((KNE + ANK) / 2), X(ANK)], [.25, .21, .18], "bacak", ["bac2." + S], k=.10)
        s.ell(X(ANK + A(0, .10, -.05)), (.24, .30, .17), "ayak", ["ayak." + S], k=.10)
        for a_, L in ((-30, .62), (0, .72), (30, .62), (180, .45)):                                         # uc on + bir arka parmak, kivrik penceli
            r = math.radians(a_); d = A(math.sin(r) * q, math.cos(r), -.15); o = ANK + A(0, .12, -.10); o = A(o[0] * q, o[1], o[2])
            tip = o + d * L; cl = tip + A(0, 0, -.22) + d * .10
            s.tube([tuple(o), tuple(o + d * L * .55), tuple(tip)], [.10, .09, .08], "ayak", ["ayak." + S], k=.05)
            s.tube([tuple(tip), tuple(tip + d * .10 + A(0, 0, -.06)), tuple(cl)], [.07, .05, .02], "pence", ["ayak." + S], k=.03, up=(-d[1], d[0], 0))   # up yana: asagi kivrilan pencede kesit ekseni sifirlanip ayak altina levha yapiyordu
    return s


def tup(Pp, pts, rads, tag, w, ring=10, n=14, up=(0, 0, 1), shape=None):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape); Pp.add(P, T, tag, w(P) if callable(w) else w, l)


def kanat_w(P, q):
    x = np.abs(P[:, 0]); b1 = sstep(3.6, 2.9, x); b3 = sstep(4.2, 5.0, x); b2 = 1 - b1 - b3; S = "R" if q > 0 else "L"
    kok = sstep(1.5, 0.85, x); on = sstep(-0.6, 0.6, P[:, 1])
    return {"kan1." + S: b1 * (1 - kok) + 1e-4, "kan2." + S: b2 * (1 - kok), "kan3." + S: b3 * (1 - kok), "gogus": kok * on, "govde": kok * (1 - on)}


def levha(Pp, lep, te, NU, NV, lobf, thf, sag, tag, wf):
    """on kenar (lep) ile arka kenar (te) arasi kapali levha; lobf(u) arka kenara eklenen tuy boyu (kare uc), thf(u, v) kalinlik"""
    G = []; loc = []
    for s_ in (0, 1):
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU; a = lep[i]; b = te[i] + lobf(u); m = a + (b - a) * v; m[2] -= sag * math.sin(math.pi * v) * (1 - u) ** .7
                th = thf(u, v); m[2] += th / 2 if s_ == 0 else -th / 2
                G.append(m); loc.append((u, v, s_))
    G = np.array(G); F = []; M = (NU + 1) * (NV + 1); idx = lambda s_, j, i: s_ * M + j * (NU + 1) + i
    for s_ in (0, 1):
        for j in range(NV):
            for i in range(NU):
                a, b, c, d = idx(s_, j, i), idx(s_, j, i + 1), idx(s_, j + 1, i + 1), idx(s_, j + 1, i); f2 = [(a, b, c), (a, c, d)]; F += f2 if s_ == 0 else [x[::-1] for x in f2]
    for i in range(NU):
        for j in (0, NV):
            a, b = idx(0, j, i), idx(0, j, i + 1); a2, b2 = idx(1, j, i), idx(1, j, i + 1); F += [(b, a, a2), (b, a2, b2)] if j == 0 else [(a, b, b2), (a, b2, a2)]
    for j in range(NV):
        for i in (0, NU):
            a, b = idx(0, j, i), idx(0, j + 1, i); a2, b2 = idx(1, j, i), idx(1, j + 1, i); F += [(a, b, b2), (a, b2, a2)] if i == 0 else [(b, a, a2), (b, a2, b2)]
    F = np.array(F); Pp.add(G, fix_wind(G, F), tag, wf(G), np.array(loc))


NL = 5                                                                                                     # kanat arka kenari yuvarlak uclu tuy sayisi


def kare(f, w=.10):
    """0..1 tuy dilimi icinde yuvarlak uc (yarim elips), dilim aralarinda kisa yarik"""
    return math.sqrt(max(0.0, 1 - (2 * f - 1) ** 2)) * sstep(w * .2, w * .6, f) * sstep(1 - w * .2, 1 - w * .6, f)


def kanat(Pp, S, q):
    X = lambda v: A(v[0] * q, v[1], v[2])
    NS = 50; le = spline(np.hstack([np.array([X(v) for v in LE]), np.array(LR)[:, None]]), NS)
    P, T, l = tube_mesh([tuple(v) for v in le[:, :3]], [(r, r * .80) for r in le[:, 3]], 12, NS, up=(0, 0, 1)); Pp.add(P, T, "kemik", kanat_w(P, q), l)
    NU, NV = 7 * NL * 2, 8
    te = spline(np.array([X(v) for v in TE]), NU); lep = spline(np.array([X(v) for v in LE]), NU)
    lep = lep + A(0, -.04, -.05)
    tf = lambda u: A(0, -(.55 * (1 - .45 * u)) * kare((u * NL) % 1.0) * (u < .97), 0)
    levha(Pp, lep, te, NU, NV, tf, lambda u, v: (.11 * (1 - u) + .045) * (1 - .45 * v), .16, "zar", lambda G: kanat_w(G, q))


def kuyruk(Pp):
    NU, NV = 36, 7
    lep = np.array([A(-.45 + .90 * i / NU, -1.45, .10) for i in range(NU + 1)])                          # kok: govdenin icinde
    te = np.array([A(-1.55 + 3.10 * i / NU, -3.75, .02 - .25 * (2 * i / NU - 1) ** 2) for i in range(NU + 1)])
    tf = lambda u: A(0, -.45 * kare((u * 5) % 1.0, .08), 0)
    wf = lambda G: {"k0": sstep(-3.1, -2.3, G[:, 1]) + 1e-4, "k1": sstep(-2.3, -3.1, G[:, 1])}
    levha(Pp, lep, te, NU, NV, tf, lambda u, v: .10 * (1 - .5 * v) + .03, -.06, "kuyruk", wf)


def pose_fn(rig):
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d)
        p.Tr["govde"] = V(0, g("hy"), g("hz")); p.D["govde"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll")); p.D["gogus"] = qx(g("gp"))
        p.D["boyun"] = qx(g("np")) @ qz(g("ny")); p.D["bas"] = qx(g("hp")) @ qz(g("hyaw"))
        p.D["k0"] = qx(g("k0x")) @ qz(g("kz")); p.D["k1"] = qx(g("k1x"))
        for S, q in sides():
            p.D["kan1." + S] = qz(-q * g("sup")) @ qy(-q * g("kan")); p.D["kan2." + S] = qz(-q * g("sup2")) @ qy(-q * g("kan2")); p.D["kan3." + S] = qz(-q * g("sup3")) @ qy(-q * g("kan3"))
            p.D["bac1." + S] = qx(g("b1x")); p.D["bac2." + S] = qx(g("b2x")); p.D["ayak." + S] = qx(g("ayx"))
        return p
    return pose


def ucus(t, a=1.0):
    """kanat cirpma (t 0..1): asagi vurusta govde kalkar, uc tuyler gecikir, kuyruk dengeler"""
    return dict(kan=12 + 36 * a * Sn(t), kan2=5 + 16 * a * Sn(t, 1, -.9), kan3=4 + 22 * a * Sn(t, 1, -1.5), sup=6, sup2=4 + 8 * a * Sn(t, 1, -1.2), sup3=4,
                hz=-.16 * a * Sn(t, 1, -.3), pitch=2 * Sn(t, 1, -1), np=-4 + 3 * Sn(t, 1, -1.6), hp=6 + 2 * Sn(t, 1, -2.2),
                k0x=-3 + 3 * a * Sn(t, 1, -1.8), k1x=-2 + 4 * a * Sn(t, 1, -2.4), b1x=-24, b2x=-8, ayx=26)


def hareket(rig):
    pose = pose_fn(rig); N = 72

    def K(nm, n, rel, base, notes="", **k):
        rig.keyed(pose, nm, n, k, rel, notes=notes, base=base)
    rig.clip("fly", N, lambda f: pose(ucus(f / N)), True, notes="kanat cirpma, 1.2 sn")
    rig.clip("glide", 120, lambda f: pose(dict(ucus(f / 120, .14), kan=8, roll=3 * Sn(f / 120), np=-3, hp=5)), True, notes="acik kanatla suzulme")
    rig.clip("dive", 30, lambda f: pose(dict(kan=0, kan2=-8, kan3=-4 + 3 * Sn(f / 30, 2), sup=46, sup2=26, sup3=18, np=-10, hp=8, k0x=4, k1x=2, b1x=-60, b2x=-20, ayx=40)), True,
             notes="kanatlar geriye yari katli pike")
    K("dogus", 60, None, lambda f: ucus(f / N), notes="kil topundan acilis: katli kanatlar acilir, boyun kalkar",
      sup=E((0, 70), (34, 0), (60, 0)), sup2=E((0, 60), (34, 0), (60, 0)), kan=E((0, -30), (30, 14), (60, 0)), np=E((0, -30), (30, 8), (60, 0)), hp=E((0, -24), (30, 12), (60, 0)),
      b1x=E((0, -80), (34, 0), (60, 0)), k0x=E((0, 24), (36, 0), (60, 0)))
    rig.clip("idle", 120, lambda f: pose(dict(ucus(f / 120, .45))), True, notes="yavas cirpma")


def paint(M, d, sc):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T
    v = light_val(t, .05, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c)
    BEYAZ = [C(h) for h in ("#959bab", "#bcc1cc", "#dfe1e4", "#f8f6f0")]
    c = tones(v, BEYAZ, (.40, .58, .78), .02)
    oy = M.texel(M.oy); c = w(oy < -.01, C("#1b1b21"), c); c = w((oy < .03) & (oy >= -.01), C("#5d616c"), c)
    cu = t["curv"]; c = w((cu < -.18) & np.isin(tag, ["govde", "bacak", "ayak", "boyun", "bas", "gaga", "yaka", "tepe"]), mix(c, C("#7c818c"), .75), c)
    gz = (tag == "gaga") & (np.abs(z - (1.34 - (y - 3.1) * .25)) < .02) & (y > 3.15) & (y < 3.8) & (np.abs(N[:, 2]) < .85); c = w(gz, C("#4a4e58"), c)   # gaga agiz cizgisi
    c = w(tag == "pence", C("#a9adb6"), c)
    zr = tag == "zar"; u, vv = loc[:, 0], loc[:, 1]; f = (u * NL) % 1.0
    c = w(zr & (vv > .45) & ((f < .025) | (f > .975)) & (u < .97), C("#8e939e"), c)                         # tuy yariklari
    c = w(zr & (np.abs(vv - .45) < .015), C("#8e939e"), c)                                                  # ust tuy sirasi
    c = w(zr & (np.abs(vv - .06) < .012), C("#8e939e"), c)
    ku = tag == "kuyruk"; f2 = (u * 5) % 1.0
    c = w(ku & (vv > .40) & ((f2 < .03) | (f2 > .97)), C("#8e939e"), c); c = w(ku & (np.abs(vv - .40) < .02), C("#8e939e"), c)
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))


def build():
    reset(); d = outdir(AD); B = bones(); sc = sculpt()
    P, T = sculpt_to_mesh(sc, .06, 7000, disp=lambda P, N: .010 * (fbm(P, 1.6, 2, 3) - .5), dens=lambda P: .35 + .65 * sstep(2.2, 2.9, P[:, 1]) + .4 * (P[:, 2] < -1.4))
    W, tags = skin_sculpt(sc, P, T, B, soft=.18, it=5); oy, _ = oyma_alani(sc, P)
    M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts()
    for S, q in sides():
        kanat(Pp, S, q)
    kuyruk(Pp); M.add_parts(Pp)
    M.oy = np.concatenate([oy, np.full(len(M.P) - len(oy), 2.0)])
    finish2(M, 2048, [((0, 2.9, 1.4), 1.2, .8)], np.zeros(len(M.P)), tur=2)
    paint(M, d, sc); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig)
    finalize(AD, M, rig, arm, d, None, {"ozgun_tasarim": True, "kaynak": "kendi tasarimimiz (kil kus)", "binek_m": [float(v) for v in SEAT], "agiz_m": [float(v) for v in MOUTH], "fps_gercek": 60})


build()
