"""Iwahibiki - dag kurbagasi (14 m). Ozgun tasarim: sirti yosunlu kaya levhalari, kehribar davul kese, basik dort ayak durusu.
blender -b --python iwahibiki.py            tum uretim (model + hareket + glb)
Referans: gercek kurbaga anatomisi (sacrum kamburu, ayak bilegi uzun arka ayak, yatay bebek, bogaz kesesi)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
AD = "iwahibiki"

EYE = A(4.55, 8.9, 9.95); EYE_R = 1.35; LOOK = A(0.66, 0.72, 0.10)
F_PIV = A(8.3, 8.0, 0.0); H_PIV = A(11.2, -4.6, 0.0)
ROWS = [(6.3, 5), (3.6, 5), (0.7, 5), (-2.4, 5), (-5.4, 5), (-8.0, 3)]        # (y, levha sayisi)


def bones():
    B = [("root", (0, 0, 0), (0, 3, 0), None), ("hips", (0, -6.5, 5.4), (0, -4, 6.2), "root"), ("spine_01", (0, -4, 6.2), (0, -1, 6.8), "hips"),
         ("spine_02", (0, -1, 6.8), (0, 2.5, 7.0), "spine_01"), ("chest", (0, 2.5, 7.0), (0, 5.2, 7.0), "spine_02"), ("neck_01", (0, 5.2, 7.0), (0, 6.6, 7.0), "chest"),
         ("head", (0, 6.6, 7.0), (0, 13, 7.2), "neck_01"), ("jaw", (0, 6.0, 5.6), (0, 13, 5.0), "head"), ("mouth", (0, 14.2, 5.9), (0, 16.2, 5.9), "head"),
         ("head_top", (0, 7.5, 10.6), (0, 7.5, 12), "head"), ("sac", (0, 6.6, 4.4), (0, 10.5, 3.2), "chest"), ("saddle", (0, 2.2, 13.2), (0, 4, 13.2), "spine_02")]
    R = [("upper_arm.R", (6.0, 4.6, 5.8), (9.7, 2.8, 3.8), "chest"), ("forearm.R", (9.7, 2.8, 3.8), (8.6, 6.3, 1.0), "upper_arm.R"),
         ("hand.R", (8.6, 6.3, 1.0), (8.3, 8.0, 0.6), "forearm.R"), ("fingers.R", (8.3, 8.0, 0.6), (8.0, 10.4, 0.35), "hand.R"),
         ("thigh.R", (4.4, -6.2, 5.6), (10.2, -2.4, 6.6), "hips"), ("shin.R", (10.2, -2.4, 6.6), (9.2, -9.0, 1.7), "thigh.R"),
         ("foot.R", (9.2, -9.0, 1.7), (11.2, -4.6, 0.7), "shin.R"), ("toes.R", (11.2, -4.6, 0.7), (12.4, -1.2, 0.35), "foot.R"),
         ("lid.R", tuple(EYE), tuple(EYE + A(0, 1, 0)), "head")]
    sp = ["neck_01", "chest", "spine_02", "spine_01", "hips", "hips"]
    for i, (y, n) in enumerate(ROWS):
        B.append(("lev%d_C" % (i + 1), (0, y + 1.8, 10.5), (0, y - 1.5, 11), sp[i]))
        R.append(("lev%d.R" % (i + 1), (4.6, y + 1.8, 9.0), (4.8, y - 1.5, 9.4), sp[i]))
    allb = B + R
    return mirror_bones(allb, [b[0][:-2] for b in R])


def mouth_z(x):
    return 5.75 - 0.35 * np.cos(np.clip(x / 6.4, -1, 1) * math.pi) * 0.9 + 0.25


def sculpt():
    s = Sculpt(); SP = ["hips", "spine_01", "spine_02", "chest"]
    s.tube([(0, -8.0, 4.6), (0, -5, 6.0), (0, -1, 6.7), (0, 3, 6.6), (0, 6, 6.5)], [(4.4, 3.2), (6.6, 4.7), (7.5, 5.2), (7.3, 4.9), (6.4, 4.0)], "deri", SP, k=1.2, n=16)
    s.ell((0, -0.5, 4.0), (7.0, 7.0, 3.0), "karin", SP, k=1.5)
    for q in (1, -1):
        s.tube([(1.6 * q, -7, 8.0), (2.0 * q, -2, 10.6), (2.0 * q, 3, 10.4)], [0.7, 1.0, 0.8], "deri", SP, k=1.6)          # sirt kasi
    s.ell((0, 9.2, 7.1), (6.7, 5.5, 2.9), "kafa", ["head"], k=1.0)
    s.ell((0, 12.4, 6.6), (4.4, 2.6, 1.7), "kafa", ["head"], k=1.2)
    s.ell((0, 9.4, 5.0), (6.5, 5.5, 1.7), "cene", ["jaw"], k=0.5)
    s.ell((0, 8.2, 3.6), (4.8, 4.7, 2.1), "kese", ["sac"], k=0.5)
    for q, S in ((1, ".R"), (-1, ".L")):
        X = lambda v: (v[0] * q, v[1], v[2])
        s.ell(X(EYE + A(-0.35, -0.5, -0.35)), (2.0, 2.15, 1.75), "kafa", ["head"], k=1.0)
        s.tube([X((6.6, 6.6, 6.2)), X((6.6, 9.0, 6.3)), X((4.9, 12.2, 6.3)), X((2.2, 14.1, 6.35))], [0.45, 0.55, 0.5, 0.4], "kafa", ["head"], k=0.7)    # ust dudak bogumu
        s.ell(X((1.2, 14.2, 7.5)), (0.6, 0.6, 0.45), "kafa", ["head"], k=0.6)                      # burun
        s.ell(X((5.6, 5.6, 7.8)), (1.5, 1.7, 1.6), "kafa", ["head", "neck_01"], k=1.0)         # kulak bezi
        # on bacak
        s.ell(X((6.0, 4.2, 5.8)), (2.5, 2.6, 2.6), "deri", ["upper_arm" + S, "chest"], k=1.2)
        s.tube([X((6.2, 4.5, 5.7)), X((8.4, 3.4, 4.8)), X((9.7, 2.9, 3.8))], [2.1, 2.0, 1.75], "deri", ["upper_arm" + S], k=0.8)
        s.tube([X((9.7, 2.9, 3.8)), X((9.5, 4.4, 2.5)), X((8.6, 6.3, 1.1))], [1.7, 1.65, 1.2], "deri", ["forearm" + S], k=0.6)
        s.ell(X((8.4, 7.3, 0.75)), (1.6, 1.6, 0.75), "deri", ["hand" + S], k=0.6)
        for i, (dx, L) in enumerate(((-1.7, 2.3), (-0.6, 3.0), (0.7, 3.0), (1.8, 2.3))):
            a = X((8.35 + dx * 0.55, 7.8, 0.6)); b = X((8.3 + dx * 1.05, 7.9 + L * 0.6, 0.6)); c = X((8.3 + dx * 1.35, 7.9 + L, 0.45))
            s.tube([a, b, c], [0.62, 0.5, 0.48], "deri", ["fingers" + S, "hand" + S], k=0.25); s.ell(c, (0.62, 0.68, 0.45), "uc", ["fingers" + S], k=0.2)
        # arka bacak
        s.tube([X((4.6, -6.2, 5.4)), X((7.6, -4.6, 6.0)), X((10.1, -2.6, 6.4))], [(2.9, 3.0), (2.7, 2.7), (1.8, 1.8)], "deri", ["thigh" + S, "hips"], k=1.0)
        s.tube([X((10.2, -2.6, 6.4)), X((10.3, -5.8, 4.6)), X((9.3, -8.9, 1.9))], [1.75, 1.65, 1.05], "deri", ["shin" + S], k=0.5)
        s.tube([X((9.2, -9.0, 1.6)), X((10.2, -6.8, 1.15)), X((11.2, -4.6, 0.8))], [(1.15, 1.1), (1.1, 0.9), (1.35, 0.75)], "deri", ["foot" + S], k=0.5)
        tips = []
        for i, (dx, L) in enumerate(((-2.6, 2.4), (-1.5, 3.9), (-0.1, 4.9), (1.3, 4.3), (2.6, 3.0))):
            a = X((11.2 + dx * 0.4, -4.9, 0.65)); b = X((11.35 + dx * 0.8, -4.6 + L * 0.5, 0.6)); c = X((11.5 + dx * 1.15, -4.6 + L, 0.45)); tips.append((a, b, c))
            s.tube([a, b, c], [0.62, 0.46, 0.44], "deri", ["toes" + S, "foot" + S], k=0.25); s.ell(c, (0.55, 0.62, 0.42), "uc", ["toes" + S], k=0.2)
        for (a, b, c), (a2, b2, c2) in zip(tips[:-1], tips[1:]):                                       # perde
            m = lambda u, v, w=0.5: tuple((np.array(u) * (1 - w) + np.array(v) * w))
            s.tube([m(a, a2), m(m(a, a2), m(b, b2), 0.9), m(b, m(b2, c2, 0.4))], [(0.9, 0.22), (0.85, 0.16), (0.5, 0.12)], "perde", ["toes" + S], k=0.2)
    # agiz yarigi + ic bosluk
    def slit(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        back = 5.6 + 0.10 * x * x * 0.2
        return np.maximum(np.abs(z - mouth_z(x)) - 0.11, (back - y))
    s.custom(slit, (-9, 5, 4.5), (9, 16, 7.5), "", [], k=0.06, op="sub")
    s.ell((0, 9.0, 5.75), (5.0, 4.2, 0.75), "", [], k=0.1, op="sub")
    return s


def disp(P, N):
    """deri kivrimi + kaya gibi sigiller (kabuk degil, deri kabartisi)"""
    x, y, z = P.T
    d1, d2, c = worley(P, 0.75, 4)
    w = np.where(c > 0.45, np.clip(0.42 - d1, 0, 1) * 0.55, 0) * sstep(3.0, 6.0, z) * sstep(14, 11, y)
    fold = -0.10 * np.clip(1 - np.abs(np.sin(y * 1.35 + 0.5 * np.sin(np.abs(x) * 0.8))) * 5, 0, 1) * sstep(5.5, 4.5, z) * sstep(7.0, 5.0, y) * (np.abs(x) < 7.5)
    vk = -0.09 * np.clip(1 - np.abs(np.sin(x * 1.15)) * 4, 0, 1) * ((y > 4.5) & (z < 4.6) & (np.abs(x) < 4.8)) * sstep(13.2, 10, y)       # kese pilileri
    return w + fold + vk + 0.05 * (fbm(P, 0.6, 3, 2) - 0.5)


def plates(Pp, bvh):
    rnd = random.Random(5); info = []
    for i, (y, n) in enumerate(ROWS):
        ang = {5: (-74, -38, 0, 38, 74), 3: (-46, 0, 46)}[n]
        for a in ang:
            r = math.radians(a + rnd.uniform(-3, 3)); o = Vector((0, y + rnd.uniform(-0.2, 0.2), 5.6)); d = Vector((math.sin(r), 0, math.cos(r)))
            h = bvh.ray_cast(o + d * 30, -d, 40)
            if h[0] is None:
                h = bvh.find_nearest(o + d * 5)
            p, nn = np.array(h[0]), np.array(h[1]); nn = unit(nn * 0.5 + np.array(d) * 0.5)
            mid = a == 0; W = rnd.uniform(2.5, 2.9) * (1.12 if mid else 1); L = rnd.uniform(4.6, 5.4) * (1.1 if mid else 1.0) * (0.85 if abs(a) > 60 else 1) * (0.8 if n == 3 else 1); th = rnd.uniform(0.75, 1.05)
            m = 16; out = []
            for k in range(m):
                t = 2 * math.pi * k / m; sx, sy = math.cos(t), math.sin(t); e = 0.55
                q = A(math.copysign(abs(sx) ** e, sx) * W, math.copysign(abs(sy) ** e, sy) * L * 0.5 + L * 0.28) * (1 + rnd.uniform(-0.09, 0.07))
                if sy > 0.3:
                    q[1] += rnd.uniform(-0.35, 0.5)               # kirik arka kenar
                out.append(q)
            out = np.array(out); sd = rnd.random() * 99

            def top(q, th=th, sd=sd, L=L, W=W):
                g = fbm(np.c_[q, np.full(len(q), sd)], 0.45, 2, 3); st = np.floor(g * 5) / 5
                return th * (0.55 + 1.1 * st) - 0.10 * q[:, 0] ** 2 * 0.9 + 0.10 * np.clip(q[:, 1], 0, 9)
            bot = lambda q: -0.35 - 0.10 * q[:, 0] ** 2 * 0.9 + 0.04 * np.clip(q[:, 1], 0, 9)
            P, T, loc = slab(out, th, top, bot)
            loc = np.c_[P[:, 0] / W, (P[:, 1] + L * 0.22) / L, loc[:, 2]]
            tilt = math.radians((24 if mid else 16) + (4 if i in (2, 3) else 0)); back = unit(A(0, -1, 0) - nn * (-nn[1])); yv = back * math.cos(tilt) + nn * math.sin(tilt)
            base = p - back * 1.4 + nn * 0.02
            b = "lev%d_C" % (i + 1) if mid else "lev%d.%s" % (i + 1, "R" if a > 0 else "L")
            Pp.add(place(P, base, yv, nn), T, "levha", b, loc)
            # yosun puskulleri: levhanin arka kenarindan sarkar
            for k in range(13 if mid else 10):
                u = rnd.uniform(-0.85, 0.85); e0 = base + np.cross(yv, unit(nn - yv * (nn @ yv))) * (u * W * 0.95)
                zt = float(top(A(u * W, L * 0.70)[None])[0]); nz = unit(nn - yv * (nn @ yv)); o2 = e0 + yv * (L * 0.69 - rnd.uniform(0, 0.5)) + nz * (zt - 0.30)
                dr = unit(yv * 0.75 + A(rnd.uniform(-.35, .35), -0.1, -0.75)); q, tt, l2 = blade(rnd.uniform(0.8, 1.7), rnd.uniform(0.17, 0.30), 3, curve=-0.25, cup=0.3, thick=0.04)
                Pp.add(place(q, o2, dr, nz), tt, "yosun", b, l2)
            info.append((b, base, yv, nn))
    return info


def build():
    reset(); d = outdir(AD); B = bones(); sc = sculpt()
    P, T = sculpt_to_mesh(sc, 0.11, 21500, disp, dens=lambda P: 0.25 + 0.75 * sstep(6.5, 8, P[:, 1]) * sstep(4.6, 5.4, P[:, 2]) + 0.4 * (P[:, 2] < 1.5))
    W, tags = skin_sculpt(sc, P, T, B, it=5); ix = {b[0]: i for i, b in enumerate(B)}
    # agiz: yarigin ustu bas, alti cene (yumusatma dudaklari yapistirmasin)
    fr = (P[:, 1] > 5.7) & (np.abs(P[:, 0]) < 7.6); dz = P[:, 2] - mouth_z(P[:, 0]); cmp_ = components(P, T, P[:, 1] > 7.2)
    cu = cmp_[near(P, (0, 10, 10))]; cd_ = cmp_[near(P, (0, 13.5, 4.6))]; assert cu != cd_ and cu >= 0 and cd_ >= 0
    up = np.where(cmp_ >= 0, cmp_ == cu, fr & (dz > 0) & (P[:, 2] < 8)); dn = np.where(cmp_ >= 0, (cmp_ == cd_) & (P[:, 2] > 4.2), fr & (dz <= 0) & (P[:, 2] > 4.2))
    J = np.zeros(len(B)); J[ix["jaw"]] = 1; Hh = np.zeros(len(B)); Hh[ix["head"]] = 1
    k = sstep(5.7, 7.4, P[:, 1])[:, None]; ks = k * sstep(4.2, 5.0, P[:, 2])[:, None]
    W = np.where(up[:, None], W * (1 - k) + Hh * k, W); W = np.where(dn[:, None], W * (1 - ks) + J * ks, W)
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(a) for a in t) for t in T]); Pp = Parts(); plates(Pp, bvh)
    rnd = random.Random(8)
    for S, q in sides():
        X = lambda v: A(v[0] * q, v[1], v[2])
        eye_part(Pp, X(EYE), EYE_R, X(LOOK), "head")
        lid_part(Pp, X(EYE), EYE_R + 0.03, X(LOOK), "lid." + S, "kapak", a0=math.radians(40), th=0.16)
        # kas kayasi + diz / dirsek taslari
        for c, n_, y_, w_, l_, b in ((EYE + A(-0.30, 0.95, 1.50), (0.25, 0.2, 1), (0.35, -1, 0.10), 1.25, 2.9, "head"), ((10.5, -2.2, 8.1), (0.5, 0.5, 1), (0.1, -1, -0.5), 1.3, 2.2, "thigh"), ((10.9, 2.0, 4.9), (1, -0.5, 0.7), (0.2, 0.8, 0.3), 1.0, 1.9, "upper_arm")):
            o = [A(math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)) * w_, l_ * 0.5 * (1 + math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t)))) * rnd.uniform(0.9, 1.08) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
            pp, tt, loc = slab(o, 0.5, lambda z: 0.45 - 0.16 * z[:, 0] ** 2 + 0.2 * np.floor(fbm(np.c_[z, z[:, :1]], 0.9, 2, 4) * 4) / 4, lambda z: -0.35 - 0.16 * z[:, 0] ** 2)
            Pp.add(place(pp, X(c), X(y_), X(n_)), tt, "levha", b if b == "head" else b + "." + S, np.c_[pp[:, 0] / w_, pp[:, 1] / l_, loc[:, 2]])
    M = Model(AD, B); M.add(P, T, W, tags); M.add_parts(Pp)
    M.agiz = np.zeros(len(M.P)); M.agiz[:len(P)] = 1.0 * ((cmp_ == cu) | (cmp_ == cd_)) * (np.abs(dz) < 1.1)
    M.finish(2048, uvboost=[((0, 10.5, 7.5), 5.5, 0.45)])
    paint(M, d)
    arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); actions(rig)
    finalize(AD, M, rig, arm, d, None, {"yukseklik_m": 14.0, "kamera_boy": 14, "kamera_boyu": 18, "kamera_merkez": [0, 1.5, 5.5], "yuz_merkez": [0, 9.5, 7.2], "yuz_uzaklik": 32,
             "noktalar": {"agiz": "mouth", "sirt": "spine_02", "binme": "saddle", "bas_ustu": "head_top", "kese": "sac"}})


def paint(M, d):
    t = M.t; P, N, loc, tag, curv = t["P"], t["N"], t["loc"], t["tag"], t["curv"]; x, y, z = P.T; n = len(P); col = np.zeros((n, 3)); v = light_val(t, 0.15)
    sk = np.isin(tag, ["deri", "kafa", "cene", "karin", "uc", "perde", "kese", "kapak"])
    c = tones(v, [C("#3a3138"), C("#6a5648"), C("#8f7757"), C("#ab9468")], (0.42, 0.62, 0.86), 0.045)
    # kil serit / benek (genis firca)
    st = fbm(P * (1, 1, 1.6), 0.42, 2, 7); pt = sstep(0.585, 0.62, st) * sstep(3.5, 6, z); c = mix(c, tones(v, [C("#2f2a33"), C("#4d4540"), C("#64583f")], (0.42, 0.66), 0.05), pt * 0.85)
    d1, d2, cid = worley(P, 0.75, 4); wart = (cid > 0.45) & (d1 < 0.33) & (z > 4.5); c = np.where(wart[:, None], mix(c, C("#c2b184"), np.full(n, 0.18)), c)
    for q in (tag == "deri",):                                     # bacak kusaklari
        legm = q & ((np.abs(x) > 7.2)); b = np.sin((y * 0.8 + z * 1.25 + 0.6 * np.sin(x * 1.3)) * 1.35); c = np.where(legm[:, None], mix(c, C("#4a3d3a"), sstep(0.45, 0.62, b) * 0.65), c)
    bel = sstep(0.0, -0.55, N[:, 2] - 0.25 * (fbm(P, 0.7, 2, 3) - 0.5)) * sstep(6.2, 4.6, z) * (np.abs(x) < 8.4); bel = np.maximum(bel, (tag == "karin") * sstep(5.2, 3.8, z) * 0.9)
    c = mix(c, tones(v, [C("#8d7766"), C("#c3ab84"), C("#e0cfa3")], (0.36, 0.60), 0.05), bel)
    jb = (tag == "cene"); c = np.where(jb[:, None], mix(c, tones(v, [C("#7c6657"), C("#b89f78"), C("#d6c394")], (0.36, 0.60), 0.05), sstep(5.6, 4.8, z) * 0.85), c)
    ke = M.vm("kese") * (z < 5.2) > 0.5
    kc = tones(v + 0.05, [C("#9c4a18"), C("#d8801f"), C("#f2a93a"), C("#ffd27a")], (0.34, 0.55, 0.86), 0.05); vein = np.abs(np.sin(x * 1.15)) < 0.10; kc = np.where(vein[:, None], mix(kc, C("#8f3f17"), np.full(n, 0.6)), kc)
    rim = sstep(4.3, 4.75, z); kc = mix(kc, C("#7d4a2a"), rim * 0.7); c = np.where(ke[:, None], kc, c)
    c = np.where((tag == "uc")[:, None], mix(c, tones(v, [C("#4d4a52"), C("#7f7c78"), C("#a5a293")], (0.42, 0.65), 0.05), sstep(0.2, 0.9, z) * 0 + 0.9), c)
    c = np.where((M.vm("perde") > 0.55)[:, None], tones(v, [C("#5c3a2c"), C("#a4683f"), C("#c58a52")], (0.40, 0.66), 0.05), c)
    # agiz ici + dudak cizgisi
    mz = mouth_z(x); fr = (y > 5.6) & (np.abs(x) < 7.4); ins = M.texel(M.agiz * ((M.ao < 0.64) * (np.abs(M.N[:, 2]) > 0.3) | (M.ao < 0.85) * (M.P[:, 1] < 11.5) * (np.abs(M.P[:, 0]) < 5) * (np.abs(M.P[:, 2] - 5.75) < 0.9))) > 0.5
    c = np.where(ins[:, None], tones(0.5 + (12.5 - y) * 0.09 + 0.2 * (fbm(P, 0.9, 2, 6) - 0.5), [C("#c9655c"), C("#9c3f48"), C("#5b2233")], (0.62, 0.92), 0.06), c)
    lip = fr & (np.abs(z - mz - 0.0) < 0.24) & sk & ~ins; c = np.where(lip[:, None], mix(c, C("#3a2429"), np.full(n, 0.75)), c)
    nos = (np.hypot(np.abs(x) - 1.35, (z - 7.55)) < 0.22) & (y > 13.8); c = np.where(nos[:, None], C("#2a1c20"), c)
    kap = tag == "kapak"; c = np.where(kap[:, None], tones(v, [C("#3a3138"), C("#5d4b41"), C("#7d684e")], (0.40, 0.66), 0.05), c); c = np.where((kap & (loc[:, 0] < 0.13))[:, None], C("#2a2027"), c)
    # kas cizgisi: goz cevresi koyu halka (ifade)
    e = np.linalg.norm(np.c_[np.abs(x), y, z] - EYE, axis=1); c = np.where((sk & ~kap)[:, None], mix(c, C("#2e252c"), sstep(1.75, 1.40, e) * 0.85), c)
    col = np.where(sk[:, None], c, col)
    # kaya levhalari: tabakali boya + yosun
    lv = tag == "levha"; Lh = P + fbm(P, 0.5, 2, 12)[:, None] * 0.8; strat = fbm(np.c_[Lh[:, 2] * 2.2 + loc[:, 1] * 2.5, Lh[:, 0] * 0.25, Lh[:, 1] * 0.25], 1.0, 2, 21)
    lvv = v + 0.16 * (strat - 0.5) * 2 + 0.10 * sstep(0.5, 1.0, loc[:, 1])
    s = tones(lvv, [C("#2c3140"), C("#4b5566"), C("#6f7c88"), C("#98a5a6")], (0.40, 0.62, 0.88), 0.035)
    cr1, cr2, _ = worley(P * (1, 1, 1), 0.42, 33); s = mix(s, C("#262a38"), sstep(0.055, 0.02, cr2 - cr1) * (N[:, 2] > 0) * 0.8)
    s = mix(s, C("#bac4ba"), sstep(0.07, 0.16, curv) * 0.6)
    ms = sstep(0.50, 0.56, fbm(P, 0.55, 3, 40) + 0.16 * (N[:, 2] - 0.55) + 0.14 * (loc[:, 1] - 0.75)) * (loc[:, 2] < 1.2)
    mcol = tones(v + 0.14 * (fbm(P, 3.2, 2, 41) - 0.5) * 2, [C("#2a3d2a"), C("#445f30"), C("#67803a"), C("#8fa351")], (0.45, 0.66, 0.90), 0.05); s = mix(s, mcol, ms)
    s = np.where((loc[:, 2] > 1.6)[:, None], mix(s, C("#2c2b36"), np.full(n, 0.7)), s)
    col = np.where(lv[:, None], s, col)
    ys = tag == "yosun"; yc = tones(loc[:, 0] + 0.25 * (noise(P, 1.2, 3) - 0.5), [C("#34502a"), C("#557434"), C("#7f9842")], (0.28, 0.62), 0.12); yc = np.where((np.abs(loc[:, 1]) < 0.13)[:, None], yc * 0.8, yc); col = np.where(ys[:, None], yc, col)
    # goz: yesim iris, yatay bebek
    ey = tag == "eye"; a, ex, ez = loc.T; ic = tones(0.5 + 0.5 * ez + 0.25 * np.sin(np.arctan2(ez, ex) * 15) * 0.3, [C("#2f7a63"), C("#58b586"), C("#bfe6a0")], (0.36, 0.72), 0.06)
    ec = np.where((a < 0.95)[:, None], ic, C("#e8dcae")); ec = np.where(((a > 0.88) & (a < 1.02))[:, None], C("#1d2a28"), ec)
    pup = (np.abs(ex) / 0.58) ** 2.4 + (np.abs(ez + 0.02) / 0.20) ** 2.4 < 1; ec = np.where(pup[:, None], C("#14131a"), ec)
    hl = np.hypot(ex - 0.26, ez - 0.36) < 0.12; ec = np.where(hl[:, None], C("#ffffff"), ec); ec = np.where((ez > 0.62)[:, None], ec * 0.6, ec); col = np.where(ey[:, None], ec, col)
    img = M.save_tex(AD + "_renk", col, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))


# ================================================================== hareket
def actions(rig):
    LV = [("lev%d" % (i + 1)) for i in range(6)]; REST = {"R": 1, "L": -1}

    def pose(o, ts=0.0):
        return grounded(pose0, o, ts, body=[("chest", (0, 1, 1.2)), ("hips", (0, -7.5, 1.5))] + ([("sac", (0, 8.6, 1.6))] if o.get("sac", 0) >= -0.05 else []), head=[("jaw", (0, 13.6, 3.9)), ("jaw", (4.2, 11.5, 3.7)), ("jaw", (-4.2, 11.5, 3.7))], lever=8)

    def pose0(o, ts=0.0):
        p = Pose(rig); g = lambda k, d=0.0: o.get(k, d)
        p.Tr["hips"] = V(g("hx"), g("hy"), g("hz"))
        p.D["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll"))
        for b, w in (("spine_01", 0.3), ("spine_02", 0.35), ("chest", 0.35)):
            p.D[b] = qz(g("twist") * w) @ qx(g("bend") * w) @ qy(g("sroll") * w)
        br = g("breath"); p.S["chest"] = (1, 1, 1)
        p.D["neck_01"] = qz(g("hyaw") * 0.4) @ qx(g("hp") * 0.4); p.D["head"] = qz(g("hyaw") * 0.6) @ qx(g("hp") * 0.6) @ qy(g("hroll")); p.Tr["head"] = V(0, g("tuck"), 0)
        p.D["jaw"] = qx(-g("jaw"))
        s = g("sac") + 0.10 * br; p.S["sac"] = (1 + 0.62 * s, 1 + 0.75 * s, (1 + 0.55 * s) * (1 - 0.6 * g("yig"))); p.Tr["sac"] = V(0, 0.3 * s, 0)
        for i, b in enumerate(LV):
            f = g("flare") * (0.8 + 0.12 * i) + 2.0 * br + g("rat") * math.sin(ts * 46 + i * 1.7); cl = g("close")
            fr_ = max(0.0, 1 - i); sc_ = 1 + 0.22 * cl
            p.D[b + "_C"] = qx(-f + cl * (12 - 8 * fr_)); p.Tr[b + "_C"] = V(0, 2.6 * cl * fr_, -0.4 * cl); p.S[b + "_C"] = (sc_, sc_, 1 + 0.1 * cl)
            for S, q in sides():
                p.D[b + "." + S] = qx(-f * 0.8 + cl * 10) @ qy(-q * (f * 0.5 - cl * 16)); p.Tr[b + "." + S] = V(q * 0.9 * cl, 2.0 * cl * fr_, -1.0 * cl); p.S[b + "." + S] = (sc_, sc_, 1 + 0.3 * cl)
        for S, q in sides():
            p.D["lid." + S] = qx(-g("lid", 0.0) * 62)
            leg(p, "upper_arm." + S, "forearm." + S, "hand." + S, (F_PIV[0] * q, F_PIV[1], 0), (q * g("ax") + g("ax_" + S), g("ay") + g("ay_" + S), g("az") + g("az_" + S)),
                g("ap") + g("ap_" + S), q * g("aw") + q * g("aw_" + S), (q * 0.8, -1.0, 0.5 - 1.3 * g("yig")))
            p.D["fingers." + S] = qx(g("fc") + g("fc_" + S))
            leg(p, "thigh." + S, "shin." + S, "foot." + S, (H_PIV[0] * q, H_PIV[1], 0), (q * g("lx") + g("lx_" + S), g("ly") + g("ly_" + S), g("lz") + g("lz_" + S)),
                g("lp") + g("lp_" + S), q * g("lw") + q * g("lw_" + S), (q * (0.75 + 0.6 * max(0, g("close")) + 0.8 * g("yig")), 1.0, 0.75 - 0.75 * max(0, g("close")) - 1.25 * g("yig")))
            p.D["toes." + S] = qx(g("tc") + g("tc_" + S) - (g("lp") + g("lp_" + S)) * g("toeflat", 1.0))
        return p
    S = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t) + ph)

    def idle(n, amp=1.0, k=1):
        def fn(f):
            t = f / n; b = S(t, 2 * k); bl = max(0, 1 - abs(f - n * 0.62) / 3.0)
            return {"breath": amp * b, "hz": 0.16 * amp * b, "sac": 0.12 + 0.12 * max(0, S(t, 6 * k)) * amp, "hp": 0.8 * S(t, 2 * k, -0.8), "hyaw": 3 * S(t) * amp, "pitch": 0.5 * S(t, 2 * k, 0.4), "lid": 1.0 * bl, "hx": 0.12 * S(t)}
        return fn
    rig.clip("idle", 120, lambda f: pose(idle(120)(f), f / FPS), True)

    def aggro(f):
        o = idle(60, 1.6)(f); t = f / 60
        o.update(pitch=-5 + 0.8 * S(t, 2), hz=-0.9 + 0.25 * S(t, 2), hy=0.5, hp=6 + S(t, 2), jaw=5 + 3 * S(t, 2), flare=13, lid=0.28, sac=0.35 + 0.15 * S(t, 2), ay=0.4, ax=0.5, fc=0); return o
    rig.clip("idle_aggro", 60, lambda f: pose(aggro(f), f / FPS), True)

    OFF = {"aR": 0.5, "lR": 0.25, "aL": 0.0, "lL": 0.75}

    def walk(f, n=48, a=2.1, st=0.66, lf=1.5):
        t = f / n; o = {}
        for S_ in ("R", "L"):
            for k in ("a", "l"):
                y, z, pt, _ = gait_foot(t, OFF[k + S_], st, a, lf * (1 if k == "a" else 0.85), 22); o[k + "y_" + S_] = y; o[k + "z_" + S_] = z; o[k + "p_" + S_] = pt
        o.update(hz=0.25 + 0.22 * S(t, 2, 0.4), roll=3.2 * S(t, 1, 0.6), hx=-0.45 * S(t, 1, 0.6), yaw=3.0 * S(t, 1, 2.0), twist=-5.5 * S(t, 1, 2.0), hyaw=2.5 * S(t, 1, 2.0), hp=1.5 * S(t, 2, 1.0), breath=0.6 * S(t, 2), sac=0.12, flare=2.5 * S(t, 2, 0.2), jaw=1)
        return o
    sp = 2 * 2.1 / (0.66 * 48 / 30); rig.clip("walk", 48, lambda f: pose(walk(f), f / FPS), True, speed=sp)
    slip_test(rig, "walk", ["hand.R", "hand.L", "foot.R", "foot.L"], sp, 0.66, [OFF[k] for k in ("aR", "aL", "lR", "lL")], 48)

    # kosu: kurbaga sekmesi (arka cift iter, on cift karsilar)
    RN = 30; RA = 2.3; RS = 0.30; ROFF = {"l": 0.0, "a": 0.52}; RV = 2 * RA / (RS * RN / 30)

    def run(f):
        t = f / RN; o = {}
        for k in ("a", "l"):
            y, z, pt, stn = gait_foot(t, ROFF[k], RS, RA, 3.6 if k == "l" else 3.0, 48 if k == "l" else 30)
            o[k + "y"] = y; o[k + "z"] = z; o[k + "p"] = pt
        air = max(0.0, math.sin(math.pi * ((t - 0.16) % 1.0) / 0.60)) if ((t - 0.16) % 1.0) < 0.60 else 0
        o.update(hz=-0.6 + 3.0 * air, pitch=8 * S(t, 1, 0.35), bend=-8 * S(t, 1, 1.1), hp=-6 * S(t, 1, 0.5), jaw=3 + 3 * air, flare=10 * S(t, 1, 2.4) + 6, sac=0.1, lid=0.15, toeflat=0.6)
        return o
    rig.clip("run", RN, lambda f: pose(run(f), f / FPS), True, speed=RV); slip_test(rig, "run", ["hand.R", "foot.R"], RV, RS, [ROFF["a"], ROFF["l"]], RN)
    B0 = idle(120); KY = lambda nm, n, keys, rel=None, nt="", loop=False: rig.keyed(pose, nm, n, keys, rel, nt, (lambda f: {k: v * 0.5 for k, v in B0(f).items() if k in ("breath", "sac")}) if not loop else None, loop)

    KY("hit", 24, {"hy": [(0, 0), (4, -1.7), (10, -1.2), (24, 0)], "hz": [(0, 0), (4, 0.7), (9, -0.7), (24, 0)], "pitch": [(0, 0), (4, 9), (10, -3), (24, 0)], "hyaw": [(0, 0), (4, -16), (12, -6), (24, 0)], "hroll": [(0, 0), (4, 12), (24, 0)],
                   "lid": [(0, 0), (3, 1), (12, 0.9), (20, 0)], "jaw": [(0, 0), (4, 16), (14, 4), (24, 0)], "flare": [(0, 0), (4, 22), (9, -4), (24, 0)], "az_R": [(0, 0), (4, 1.3), (9, 0), (24, 0)], "ap_R": [(0, 0), (4, -15), (9, 0)]})
    n = 72

    def stun(f):
        t = f / n; return {"hz": -2.0 + 0.2 * S(t, 2), "pitch": -3 + 1.5 * S(t), "roll": 5 * S(t), "hp": -9 + 4 * S(t, 2, 0.5), "hyaw": 15 * S(t), "hroll": 14 * S(t, 1, 1.4), "jaw": 11 + 4 * S(t, 2), "lid": 0.62 + 0.2 * S(t, 2), "sac": 0.1 + 0.15 * max(0, S(t, 2)), "ax": 1.2, "lx": 0.5, "flare": -3, "hx": 0.5 * S(t)}
    rig.clip("stun", n, lambda f: pose(stun(f), f / FPS), True, notes="dongulu sersemleme")
    KY("death", 84, {"pitch": [(0, 0), (8, 10), (20, 6), (29, -6), (36, -2), (84, -2)], "hz": [(0, 0), (8, 1.3), (20, 1.0), (30, -3.0), (84, -3.0)], "hy": [(0, 0), (8, -1.4), (30, 0.8), (84, 0.8)], "roll": [(0, 0), (12, -7), (22, 6), (31, 17), (36, 13), (44, 16), (84, 16)],
                     "hp": [(0, 0), (8, 18), (20, 10), (31, -10), (36, -4), (46, -8), (84, -8)], "hroll": [(22, 0), (36, 8), (50, 16), (84, 17)], "hyaw": [(22, 0), (36, -12), (54, -22), (84, -22)], "jaw": [(0, 0), (8, 24), (20, 12), (31, 18), (50, 9), (84, 8)], "lid": [(0, 0), (8, 0.3), (30, 0.7), (58, 1.05), (84, 1.05)],
                     "sac": [(0, 0), (8, 0.8), (34, 0.3), (60, -0.3), (84, -0.35)], "flare": [(0, 0), (8, 20), (30, 2), (33, 15), (40, -4), (84, -6)], "yig": [(16, 0), (32, 1), (84, 1)], "ax": [(14, 0), (32, 4.0), (84, 4.2)], "ay_R": [(14, 0), (32, 2.2), (84, 2.2)], "ay_L": [(14, 0), (32, -2.6), (84, -2.6)], "aw_R": [(14, 0), (32, -30), (84, -30)], "aw_L": [(14, 0), (32, -70), (84, -70)],
                     "az": [(14, 0), (22, 0.9), (31, 0)], "ap": [(14, 0), (22, -16), (31, 0)], "lx": [(16, 0), (34, 3.0), (84, 3.2)], "ly_L": [(16, 0), (36, -6.0), (84, -6.2)], "lw_L": [(16, 0), (36, -95), (84, -95)], "ly_R": [(16, 0), (34, -1.0), (84, -1.0)], "lw_R": [(16, 0), (34, -45), (84, -45)], "lz": [(16, 0), (25, 0.8), (33, 0)]}, nt="son kare yerde kalir")
    KY("summon", 66, {"hz": [(0, 20), (12, 5), (15, -3.0), (18, -3.3), (30, 0.5), (40, 0), (66, 0)], "pitch": [(0, 7), (12, 4), (16, -6), (30, 3), (48, 2), (66, 0)], "az": [(0, 20.5), (12, 4.6), (15, 0)], "lz": [(0, 19), (11, 4.6), (14, 0)], "lp": [(0, -55), (11, -25), (14, 0)], "ap": [(0, -45), (12, -18), (15, 0)], "lx": [(0, 1), (14, 0.5), (40, 0)], "ax": [(0, 1.2), (15, 0.9), (40, 0)],
                      "flare": [(0, 32), (12, 36), (16, -5), (22, 15), (30, 0), (42, 14), (66, 0)], "hp": [(0, -6), (15, -12), (22, 4), (34, 14), (50, 12), (66, 0)], "jaw": [(0, 3), (28, 2), (36, 22), (50, 18), (66, 0)], "sac": [(0, 0), (20, 0.1), (32, 1.0), (40, 0.5), (48, 0.8), (66, 0)], "lid": [(0, 0.5), (15, 1), (24, 0.8), (30, 0)], "tc": [(0, -20), (14, 0)]}, rel=15, nt="gokten iner; yere degis karesi = release")
    KY("attack_a", 42, {"pitch": [(0, 0), (10, 12), (14, 13), (19, -7), (26, -5), (42, 0)], "hz": [(0, 0), (6, -0.5), (12, 1.6), (15, 1.7), (19, -1.2), (26, -1.0), (42, 0)], "hy": [(0, 0), (12, -1.2), (19, 1.8), (28, 1.4), (42, 0)], "twist": [(0, 0), (12, -15), (19, 14), (28, 9), (42, 0)], "roll": [(0, 0), (12, -5), (19, 4), (42, 0)],
                        "az_R": [(0, 0), (6, 1.5), (12, 6.4), (15, 6.5), (19, 0), (30, 0), (36, 0.9), (42, 0)], "ay_R": [(0, 0), (12, -0.5), (15, 0), (19, 4.6), (30, 4.6), (42, 0)], "ax_R": [(0, 0), (12, 1.5), (19, -2.8), (30, -2.8), (42, 0)], "ap_R": [(0, 0), (12, 28), (16, 20), (19, 0)], "fc_R": [(0, 0), (12, 18), (19, 0)], "hyaw": [(0, 0), (12, 10), (19, -8), (42, 0)], "hp": [(0, 0), (12, -6), (19, 5), (42, 0)],
                        "jaw": [(0, 0), (14, 4), (19, 13), (42, 0)], "flare": [(0, 0), (13, 12), (19, -3), (23, 12), (42, 0)], "lid": [(0, 0), (12, 0.3), (42, 0)]}, rel=19, nt="sag on ayak tokadi")
    KY("attack_b", 48, {"hz": [(0, 0), (9, -1.8), (12, -1.8), (17, 5.4), (20, 5.2), (25, -2.8), (30, -2.4), (48, 0)], "hy": [(0, 0), (10, -1.8), (17, 1.6), (25, 4.2), (34, 3.0), (48, 0)], "pitch": [(0, 0), (10, -5), (16, 22), (20, 12), (25, -9), (32, -5), (48, 0)], "az": [(0, 0), (12, 0), (17, 8.2), (21, 6.4), (25, 0)], "ay": [(0, 0), (12, 0), (18, 3.0), (25, 3.8), (36, 3.8), (42, 1.6), (48, 0)], "ap": [(12, 0), (17, 25), (25, 0)], "ax": [(12, 0), (18, 1.2), (25, 1.0), (48, 0)],
                        "lp": [(10, 0), (16, -38), (20, -30), (25, 0)], "lz": [(14, 0), (18, 1.6), (21, 1.4), (25, 0)], "ly": [(14, 0), (25, 2.0), (36, 2.0), (48, 0)], "hp": [(0, 0), (10, 5), (18, -10), (25, 6), (48, 0)], "jaw": [(0, 0), (16, 9), (25, 22), (34, 7), (48, 0)], "flare": [(0, 0), (17, 16), (25, -5), (29, 15), (48, 0)], "sac": [(0, 0), (12, 0.5), (25, 0), (48, 0)]}, rel=25, nt="govde baskisi")
    KY("roar", 60, {"sac": [(0, 0), (14, 1.0), (17, 1.05), (21, 0.35), (44, 0.3), (60, 0)], "pitch": [(0, 0), (14, 3), (20, 11), (44, 10), (60, 0)], "hz": [(0, 0), (14, 0.5), (20, 1.3), (44, 1.2), (60, 0)], "hp": [(0, 0), (14, -6), (20, 14), (44, 12), (60, 0)], "jaw": [(0, 0), (16, 2), (21, 30), (44, 27), (54, 4), (60, 0)], "hyaw": [(20, 0), (27, 5), (34, -5), (41, 3), (48, 0)], "flare": [(0, 0), (14, -3), (20, 28), (44, 24), (60, 0)], "rat": [(18, 0), (22, 2.2), (42, 2.0), (48, 0)], "lid": [(0, 0), (12, 0.6), (20, 0.35), (44, 0.3), (60, 0)], "ax": [(0, 0), (20, 0.9), (44, 0.9), (60, 0)], "ap": [(0, 0)]}, rel=21)
    # ---- teknikler
    KY("sk_davul", 72, {"sac": [(0, 0), (8, 0.45), (12, 0.35), (22, 1.35), (24, 1.4), (27, 0.35), (33, 1.15), (35, 1.2), (38, 0.35), (46, 1.3), (48, 1.4), (51, 0.2), (72, 0)], "pitch": [(0, 0), (22, 14), (24, 14), (27, 4), (34, 12), (38, 4), (47, 15), (51, 1), (58, 1), (72, 0)], "hz": [(0, 0), (22, 2.0), (24, 2.1), (27, 0.8), (35, 1.8), (38, 0.8), (48, 2.2), (51, -0.4), (60, 0), (72, 0)],
                        "hp": [(0, 0), (22, 10), (27, -4), (35, 7), (38, -4), (48, 12), (51, -9), (72, 0)], "jaw": [(0, 0), (24, 0), (27, 15), (34, 3), (38, 15), (47, 3), (51, 26), (60, 10), (72, 0)], "flare": [(0, 0), (22, 4), (27, 20), (34, 5), (38, 20), (47, 5), (51, 30), (72, 0)], "lid": [(0, 0), (20, 0.85), (50, 0.8), (56, 0.2), (72, 0)], "ax": [(0, 0), (14, 1.0), (58, 1.0), (72, 0)], "hy": [(0, 0), (24, -0.8), (27, 0.2), (36, -0.6), (38, 0.2), (48, -0.9), (51, 0.8), (72, 0)]}, rel=27, nt="uc vurus: 27, 38, 51 (sonuncu en guclu)")
    KY("sk_tas_yagmuru", 72, {"hz": [(0, 0), (12, -1.6), (30, -1.2), (35, 1.9), (40, 1.2), (52, -0.4), (72, 0)], "flare": [(0, 0), (10, 26), (30, 34), (35, 64), (40, 50), (52, 6), (58, 11), (72, 0)], "rat": [(6, 0), (12, 7), (30, 9), (35, 0)], "roll": [(8, 0), (12, 7), (16, -8), (20, 9), (24, -9), (28, 7), (33, 0)], "sroll": [(8, 0), (13, -9), (17, 10), (21, -11), (25, 11), (29, -8), (33, 0)],
                             "pitch": [(0, 0), (12, 4), (30, 7), (35, -11), (42, -8), (60, 0), (72, 0)], "hy": [(0, 0), (30, -1.4), (35, 1.0), (60, 0)], "hp": [(0, 0), (12, -7), (30, -7), (35, 8), (60, 0)], "lid": [(0, 0), (12, 0.8), (30, 0.8), (35, 0.1), (72, 0)], "jaw": [(0, 0), (30, 4), (35, 20), (48, 5), (72, 0)], "ax": [(0, 0), (10, 1.0), (56, 1.0), (72, 0)], "lx": [(0, 0)]}, rel=35, nt="levhalar 35'te firlatir")
    KY("sk_gomul", 84, {"hz": [(0, 0), (8, -1.6), (13, 2.0), (18, -4), (25, -20), (34, -26), (44, -24), (50, 1.0), (54, 5.2), (58, 4.0), (64, -2.2), (72, -0.3), (84, 0)], "pitch": [(0, 0), (8, 4), (13, -14), (19, -44), (25, -48), (30, 0), (43, 40), (50, 34), (58, 10), (64, -6), (84, 0)], "hy": [(0, 0), (8, -1), (18, 3), (26, 2), (40, 0), (84, 0)],
                        "az": [(0, 0), (9, 0), (13, 2.5), (18, -5), (25, -20), (34, -26), (44, -22), (50, 8), (55, 9.5), (60, 5.5), (64, 0)], "ay": [(0, 0), (13, 3.2), (25, 3.0), (44, 2.0), (54, 1.5), (64, 0.6), (74, 0)], "ap": [(9, 0), (14, -55), (25, -70), (42, 45), (54, 25), (64, 0)], "lz": [(0, 0), (13, 0.0), (17, 2.6), (21, -2.0), (27, -19), (34, -26), (44, -24), (51, -1.5), (55, 2.6), (60, 2.2), (64, 0)], "ly": [(12, 0), (18, -2.4), (27, 0), (46, -1), (56, -1.0), (64, 0)], "lp": [(8, 0), (13, -30), (18, -75), (27, -40), (50, -70), (57, -45), (64, 0)],
                        "hp": [(0, 0), (12, -6), (25, -8), (44, 10), (50, 16), (60, -4), (84, 0)], "jaw": [(42, 0), (49, 34), (56, 24), (66, 3), (84, 0)], "flare": [(0, 0), (13, 10), (19, -5), (44, -5), (51, 34), (60, 10), (64, -4), (70, 10), (84, 0)], "lid": [(8, 0), (13, 0.9), (44, 0.9), (49, 0.1)], "sac": [(44, 0), (50, 0.2), (84, 0)], "under": [(14, 0), (15, 1), (51, 1), (52, 0)]}, rel=50, nt="13-25 topraga dalar, 26-43 yeraltinda (oyun bu arada hedefin altina tasir), 50'de alttan cikar")
    KY("sk_kabuk", 84, {"hz": [(0, 0), (6, 0.5), (14, -3.3), (17, -3.0), (62, -3.1), (66, -3.3), (74, 0.4), (84, 0)], "close": [(0, 0), (5, -0.15), (13, 1.06), (16, 1), (62, 1), (70, -0.1), (84, 0)], "flare": [(0, 0), (6, 22), (13, -2), (20, 0), (60, 0), (70, 16), (84, 0)], "tuck": [(0, 0), (6, 0.3), (14, -2.6), (62, -2.6), (72, 0.2), (84, 0)], "hp": [(0, 0), (6, 8), (14, -9), (62, -9), (72, 6), (84, 0)], "lid": [(0, 0), (12, 1), (62, 1), (70, 0)],
                        "ax": [(0, 0), (4, 0), (13, -1.2), (62, -1.2), (74, 0)], "ay": [(4, 0), (13, -1.6), (62, -1.6), (74, 0)], "az": [(4, 0), (9, 1.0), (13, 0), (62, 0), (67, 0.9), (72, 0)], "lx": [(4, 0), (13, -1.0), (62, -1.0), (74, 0)], "jaw": [(68, 0), (73, 11), (84, 0)], "breath": [(16, 0), (26, 0.7), (36, 0), (46, 0.7), (56, 0)]}, rel=14, nt="levhalar 14'te kilitlenir, 62'de acilir (oyun 16-62 arasini tutabilir)")


if __name__ == "__main__":
    build()
