"""Fukasaku ve Shima (omuza oturan iki yaşlı kurbağa). Kaynak: refs/yasli_kurbaga, refs/fx/senpo_goemon.
10 birimlik uzay, çıkışta 0.046 ile metre. Başlangıç noktası oturduğu yer (omuz üstü), ön +Y (glTF -Z).
Fukasaku: zeytin yeşili, kama gibi sivri çene, dışa uçuşan ak kaş, ak ibik, keçi sakal, göz çevresi koyu, omza atılmış boz pelerin.
Shima: soluk sarı yüz, yuvarlak kafa, kat kat mor saç, geniş mor dudak, altın iri göz, mor sırtlı kol bacak, boğazına kadar dik yakalı kara pelerin.
blender -b --python yasli_kurbaga.py -- fukasaku|shima"""
import sys, os
BD_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BD_)
import kit
kit.ROOT = os.path.normpath(os.path.join(BD_, '../../../_tmp/katon/kurbaga'))
from ortak import *
from y_uv import finish2
AD = sys.argv[-1]; F_ = AD == 'fukasaku'; OL = .046
BZ = [.6, 1.6, 2.6, 3.6, 4.6, 5.6, 6.6]
BX = [1.9, 2.3, 2.3, 2.1, 1.95, 1.85, 1.8] if F_ else [2.1, 2.6, 2.65, 2.5, 2.3, 2.1, 1.95]
BD = [1.6, 1.9, 1.9, 1.75, 1.65, 1.6, 1.6] if F_ else [1.8, 2.15, 2.2, 2.05, 1.9, 1.75, 1.65]
BY = [-.6, -.6, -.5, -.35, -.2, 0., .2]
EYE = A(1.72, 2.62, 8.45) if F_ else A(1.62, 2.75, 8.2); EYE_R = .50 if F_ else .66; LOOK = unit(A(.46, .89, .0))
SHD = A(1.95, -.05, 5.2); ELB = A(3.05, .75, 3.1); WR = A(1.25, 2.75, 1.0); HND = A(1.05, 3.35, .35); KNE = A(3.35, .9, 3.1); ANK = A(2.75, .9, .15); TOE = A(2.95, 2.2, -.25)
CHK = A(2.25, 1.75, 6.55)


def mz(x, y=0):
    x = np.asarray(x); return 6.95 - .13 * x ** 2 + .02 * np.abs(x) if F_ else 6.72 + .035 * x ** 2 - .05 * np.cos(x * 3)


def bones():
    B = [("root", (0, 0, 0), (0, 2, 0), None), ("hips", (0, -.6, .8), (0, -.6, 2), "root"), ("spine_01", (0, -.6, 2), (0, -.4, 3.4), "hips"), ("chest", (0, -.4, 3.4), (0, 0, 5.8), "spine_01"),
         ("neck_01", (0, 0, 5.8), (0, .1, 6.5), "chest"), ("head", (0, .1, 6.5), (0, .5, 9.6), "neck_01"), ("jaw", (0, .5, 6.6), (0, 3.4, 6.2), "head"), ("mouth", (0, 4., 6.8), (0, 5, 6.8), "head"), ("head_top", (0, .4, 10), (0, .4, 10.8), "head"),
         ("belly", (0, 0, 2.2), (0, 1.5, 2.2), "hips"), ("girtlak", (0, 1.3, 5.5), (0, 2.6, 5.5), "neck_01"), ("pel_1", (0, -2.2, 4.4), (0, -2.8, 2.9), "chest"), ("pel_2", (0, -2.8, 2.9), (0, -3.2, 1.2), "pel_1"), ("sac", (0, 0, 9.6), (0, -.4, 10.8), "head")]
    R = [("upper_arm.R", tuple(SHD), tuple(ELB), "chest"), ("forearm.R", tuple(ELB), tuple(WR), "upper_arm.R"), ("hand.R", tuple(WR), tuple(HND), "forearm.R"), ("thigh.R", (1.3, -.6, 1.3), tuple(KNE), "hips"), ("shin.R", tuple(KNE), tuple(ANK), "thigh.R"),
         ("foot.R", tuple(ANK), tuple(TOE), "shin.R"), ("lid.R", tuple(EYE), tuple(EYE + A(0, 1, 0)), "head"), ("yanak.R", tuple(CHK), tuple(CHK + A(0, 1, 0)), "head"), ("kas.R", (.8, 2.9, 8.95), (2.4, 2.3, 9.5), "head")]
    m = lambda v: (-v[0], v[1], v[2])
    return B + R + [(n.replace(".R", ".L"), m(h), m(t), p.replace(".R", ".L")) for n, h, t, p in R]


def sculpt():
    s = Sculpt(); SP = ["hips", "spine_01", "chest"]
    s.tube([(0, y, z) for y, z in zip(BY, BZ)], list(zip(BX, BD)), "govde", SP, k=.5, n=18, up=(0, 1, 0))
    s.ell((0, -.7, 1.2), (2.2, 1.9, 1.35), "govde", ["hips"], k=.6); s.ell((0, .25, 2.1), (2.05, 1.75, 1.6) if F_ else (2.4, 1.95, 1.75), "govde", ["belly", "hips"], k=.6)
    s.ell((0, .75, 5.65), (1.7, 1.6, 1.0), "girt", ["girtlak", "neck_01"], k=.5)
    if F_:      # kama: alın dar, ağız hizasında geniş, burun öne sivri
        s.ell((0, .6, 7.45), (2.65, 2.7, 1.6), "kafa", ["head"], k=.5); s.ell((0, .2, 8.65), (2.0, 2.2, 1.35), "kafa", ["head"], k=.7); s.ell((0, 2.1, 7.45), (1.75, 2.1, .95), "kafa", ["head"], k=.55)
        s.ell((0, .8, 6.15), (2.35, 2.6, .95), "cene", ["jaw"], k=.45); s.ell((0, 2.3, 6.25), (1.25, 1.6, .6), "cene", ["jaw"], k=.5)
        UX = [(2.45, 1.3, 6.55), (1.8, 2.75, 6.75), (.9, 3.75, 7.08), (0, 4.1, 7.14)]
    else:       # yuvarlak, dolgun yanaklı
        s.ell((0, .7, 7.2), (2.95, 2.8, 1.75), "kafa", ["head"], k=.5); s.ell((0, .4, 8.5), (2.5, 2.35, 1.5), "kafa", ["head"], k=.7); s.ell((0, 1.9, 7.2), (2.3, 1.9, 1.05), "kafa", ["head"], k=.55)
        s.ell((0, .8, 6.1), (2.65, 2.55, 1.0), "cene", ["jaw"], k=.45)
        UX = [(2.6, 1.6, 6.95), (1.85, 3.0, 6.90), (.9, 3.65, 6.84), (0, 3.85, 6.82)]
    mir = lambda L, dz: [(-x, y, z + dz) for x, y, z in L[:-1]] + [(x, y - (.12 if dz else 0), z + dz) for x, y, z in L[::-1]]
    rr = [.18, .26, .28, .28, .28, .26, .18] if F_ else [.26, .36, .38, .38, .38, .36, .26]
    s.tube(mir(UX, 0.0), rr, "kafa", ["head"], k=.25, n=20); s.tube(mir(UX, -.52 if F_ else -.62), rr, "cene", ["jaw"], k=.25, n=20)
    for q, S in ((1, ".R"), (-1, ".L")):
        X = lambda v: (v[0] * q, v[1], v[2])
        s.ell(X(EYE - LOOK * .45), (.92, .80, .80) if F_ else (.98, .85, .92), "goz", ["head"], k=.35)
        s.ell(X(CHK), (.75, 1.0, .75) if F_ else (1.0, 1.1, .9), "kafa", ["head"], k=.45)
        s.ell(X((.32, 3.75 if F_ else 3.45, 7.65 if F_ else 7.6)), (.15, .2, .11), "kafa", ["head"], k=.18)
        s.ell(X(SHD), (.85, .85, .85), "govde", ["upper_arm" + S, "chest"], k=.5)
        s.tube([X(SHD), X((SHD + ELB) / 2 + A(.2, 0, .1)), X(ELB)], [.72, .68, .62], "kol", ["upper_arm" + S], k=.35); s.tube([X(ELB), X((ELB + WR) / 2 + A(.1, .05, .05)), X(WR)], [.64, .66, .46], "kol", ["forearm" + S], k=.25)
        s.tube([X(WR), X((WR + HND) / 2), X(HND)], [(.48, .40), (.62, .34), (.60, .26)], "kol", ["hand" + S], k=.2, up=(0, .6, 1))
        for a, L in ((-34, 1.05), (0, 1.35), (34, 1.25)):
            r = math.radians(a); d = A(math.sin(r), math.cos(r), -.42); o = HND + A(math.sin(r) * .35, 0, 0); s.tube([X(o), X(o + d * L * .55), X(o + d * L)], [.25, .17, .15], "kol", ["hand" + S], k=.10); s.ell(X(o + d * L), (.21, .22, .16), "kol", ["hand" + S], k=.08)
        s.tube([X((1.2, -.8, 1.2)), X((2.5, .1, 2.35)), X(KNE)], [(1.15, 1.1), (1.0, 1.0), (.72, .72)], "bacak", ["thigh" + S, "hips"], k=.4)
        s.tube([X(KNE + A(.05, 0, 0)), X((KNE + ANK) / 2 + A(.15, -.25, 0)), X(ANK)], [.72, .66, .44], "bacak", ["shin" + S], k=.10)
        s.tube([X(ANK), X((ANK + TOE) / 2), X(TOE)], [(.5, .45), (.62, .36), (.74, .26)], "bacak", ["foot" + S], k=.25)
        for a, L in ((-14, 1.35), (14, 1.75), (42, 1.5)):
            r = math.radians(a); d = A(math.sin(r), math.cos(r), -.22); o = TOE + d * .2; s.tube([X(o), X(o + d * L * .5), X(o + d * L)], [.30, .2, .16], "bacak", ["foot" + S], k=.12); s.ell(X(o + d * L), (.24, .26, .17), "bacak", ["foot" + S], k=.08)
    s.custom(lambda P: np.maximum(np.abs(P[..., 2] - mz(P[..., 0])) - .02 - .05 * sstep(.8, 2.2, P[..., 1]), .9 + .06 * P[..., 0] ** 2 - P[..., 1]), (-4, .5, 5.4), (4, 5, 7.6), "", [], k=.03, op="sub")
    s.ell((0, 1.8, mz(0) - .1), (1.95, 1.7, .42), "", [], k=.06, op="sub")
    return s


EAR = (-.15, 7.55, .50, .58) if F_ else (-.15, 7.35, .52, .62)


def ear_e(P):
    e = np.hypot((P[:, 1] - EAR[0]) / EAR[2], (P[:, 2] - EAR[1]) / EAR[3]); return np.where(np.abs(P[:, 0]) > 1.7, e, 9.)


def disp(P, N):
    e = ear_e(P); return .09 * np.exp(-((e - 1.08) / .16) ** 2) - .04 * sstep(1., .8, e)


def pelerin(Pp):
    """sırttan inen pelerin: önü açık, dizlerin üstünden kalkar; yaka kalın kıvrım"""
    NU, NT = 56, 16; P = []; loc = []
    ac = .74 if F_ else .90                                  # Fukasaku önü daha açık
    for s in (0, 1):
        for j in range(NT + 1):
            t = j / NT
            for i in range(NU + 1):
                u = -1 + 2 * i / NU; a = u * math.pi * ac * (1 - .10 * (1 - t)); c = math.cos(a); yan = math.sin(a) ** 2
                etek = .15 + 2.9 * yan * (c < .55) + (1.9 if c >= 0 else 1.9 * yan) * 0 + 1.6 * float(sstep(0, .8, -c * -1)) ; z = etek + (6.0 - etek) * t
                rx = np.interp(z, BZ, BX); ry = np.interp(z, BZ, BD); yc = np.interp(z, BZ, BY); r = 1 / math.sqrt((math.sin(a) / rx) ** 2 + (math.cos(a) / ry) ** 2)
                omz = 1.05 * math.exp(-((z - 4.9) / 1.1) ** 2) * yan; fl = (1 - t) ** 1.3
                r += .20 + omz + fl * (.75 + .25 * -c) + .13 * fl * math.sin(a * 8 + 1) + .05 * math.sin(a * 5) - .11 * s
                P.append((math.sin(a) * r, yc - c * r, z)); loc.append((u, t, s))
    P = np.array(P); loc = np.array(loc); M = (NU + 1) * (NT + 1); F = []
    for s in (0, 1):
        for j in range(NT):
            for i in range(NU): a = s * M + j * (NU + 1) + i; q = [(a, a + 1, a + NU + 2), (a, a + NU + 2, a + NU + 1)]; F += q if s == 0 else [x[::-1] for x in q]
    rim = [((j + 1) * (NU + 1), j * (NU + 1)) for j in range(NT)] + [(j * (NU + 1) + NU, (j + 1) * (NU + 1) + NU) for j in range(NT)] + [(i, i + 1) for i in range(NU)]
    for a, b in rim: F += [(a, M + a, M + b), (a, M + b, b)]
    F = np.array(F); n = np.cross(P[F[:400, 1]] - P[F[:400, 0]], P[F[:400, 2]] - P[F[:400, 0]]); c = P[F[:400]].mean(1)
    if (n[:, :2] * c[:, :2]).sum() < 0: F = F[:, ::-1]
    z = P[:, 2]; arka = sstep(.4, -1.2, P[:, 1]); f = sstep(4.6, 3.0, z) * arka; g = sstep(3.2, 1.6, z)
    w = {"chest": sstep(2.2, 4.2, z) * (1 - f) + 1e-3, "spine_01": sstep(4.2, 2.2, z) * (1 - f), "pel_1": f * (1 - g), "pel_2": f * g}
    for S, q in (("R", 1), ("L", -1)): w["upper_arm." + S] = .35 * np.exp(-((z - 4.7) / .8) ** 2) * sstep(1.6, 2.8, P[:, 0] * q)
    Pp.add(P, F, "pelerin", w, loc)
    # yaka: Fukasaku'da omza yatık tek kıvrım, Shima'da çeneye kadar iki katlı dik boyunluk
    for zz, rx, ry, rt, eg, ya in (((5.75, 2.25, 2.0, (.62, .42), .25, .78),) if F_ else ((5.25, 2.75, 2.35, (.62, .55), .12, .97), (5.95, 2.75, 2.45, (.50, .60), .10, .95))):
        pts = []
        for i in range(25): a = (-1 + 2 * i / 24) * math.pi * ya; pts.append((math.sin(a) * rx, .05 - math.cos(a) * ry, zz - eg * math.cos(a) * -1 * -.6 - .25 * max(0, -math.cos(a))))
        ps, ts, lo = tube_mesh(pts, [(rt[0] * (.35 + .65 * math.sin(math.pi * (.08 + .84 * i / 24)) ** .5), rt[1] * (.4 + .6 * math.sin(math.pi * (.08 + .84 * i / 24)) ** .5)) for i in range(25)], 10, 48, up=(0, 0, 1)); Pp.add(ps, ts, "yaka", {"chest": .6, "neck_01": .4}, lo)


def kil(Pp, pts, r0, tag, bone, yas=.55):
    ps, ts, lo = tube_mesh(pts, [(r0 * .55, r0 * .55 * yas), (r0, r0 * yas), (r0 * .72, r0 * .72 * yas), (.03, .03)], 8, 8, up=(0, .3, 1)); Pp.add(ps, ts, tag, bone, lo)


def build():
    reset(); d = outdir(AD); B = bones(); sc = sculpt()
    P, T = sculpt_to_mesh(sc, .055, 11000, disp, dens=lambda P: .25 + .75 * sstep(5.9, 6.4, P[:, 2]) * sstep(0, 1, P[:, 1]) + .25 * (P[:, 2] < .9) * (P[:, 1] > 1.5))
    W, tags = skin_sculpt(sc, P, T, B, it=5); ix = {b[0]: i for i, b in enumerate(B)}
    oy, _ = oyma_alani(sc, P); oy = np.where((P[:, 1] > 0) & (P[:, 2] > 5.) & (P[:, 2] < 8.), oy, 2.)
    P, W, ic, dz = split_mouth(P, T, W, ix, mz, .9, 1.6, 4.9, 7.9, (0, 3.2, 8.0), (0, 3.0, 5.95), 3.4, close=.11, r0=1.2, r1=2.4)
    for S, q in sides():                                     # yanak: ağız içi hariç şişer
        e = np.sqrt((((P - CHK * A(q, 1, 1)) / A(1.5, 1.6, 1.35)) ** 2).sum(1)); w = .92 * sstep(1.0, .25, e) * (oy > .05); W = W * (1 - w)[:, None]; W[:, ix["yanak." + S]] += w
    Pp = Parts(); pelerin(Pp)
    for S, q in sides():
        X = lambda v: A(v[0] * q, v[1], v[2]); eye_part(Pp, X(EYE), EYE_R, X(LOOK), "head", seg=18, rings=10); lid_part(Pp, X(EYE), EYE_R + .02, X(LOOK), "lid." + S, "kapak", a0=math.radians(26 if F_ else 34), th=.06)
        if F_:                                               # ak kaş: burun kökünden dışa-yukarı uçuşan beş diken
            for k, (y_, b, r) in enumerate(((.10, 1.2, .24), (.35, 1.8, .30), (.60, 2.3, .32), (.80, 2.1, .28), (.95, 1.5, .22))):
                o = A(.75 + 1.45 * y_, 3.05 - .75 * y_, 8.95 + .25 * y_); dr = unit(A(.75 + .55 * y_, .05 - .55 * y_, .95 - .75 * y_)); kil(Pp, [X(o - dr * .3), X(o + dr * b * .3 + A(0, .15, .05)), X(o + dr * b * .65), X(o + dr * b + A(.1, -.1, -.10))], r, "ak", "kas." + S)
    if F_:
        for x, y, dx, b, r in ((0, .75, 0, 1.75, .40), (-.40, .45, -.35, 1.45, .34), (.40, .45, .35, 1.45, .34), (-.15, -.15, -.2, 1.7, .40), (.2, -.2, .25, 1.6, .38), (0, -.9, 0, 1.3, .36)):      # ibik
            o = A(x, y, 9.75 - .10 * abs(y)); dr = unit(A(dx, -.25 - .15 * (y < 0), 1)); kil(Pp, [o - dr * .35, o + dr * b * .35, o + dr * b * .7, o + dr * b + A(0, -.15, 0)], r, "ak", {"head": .5, "sac": .5}, .8)
        for x, b in ((-.28, .8), (0, 1.25), (.28, .8)):      # keçi sakal
            o = A(x, 3.2, 5.85); dr = unit(A(x * .5, .25, -1)); kil(Pp, [o - dr * .2, o + dr * b * .3, o + dr * b * .7, o + dr * b], .26, "ak", "jaw", .8)
    else:                                                    # kat kat bulut saç: alında tarak dişi gibi yuvarlaklar, tepede ve enseden dolgun
        H = []
        for i in range(9): a = (-1 + 2 * i / 8) * 1.75; H.append((math.sin(a) * 2.45, .45 + math.cos(a) * 1.75, 9.35 - .95 * (a / 1.75) ** 2, .82))
        for i in range(7): a = (-1 + 2 * i / 6) * 1.9; H.append((math.sin(a) * 1.75, -.1 + math.cos(a) * 1.35, 10.25 - .45 * (a / 1.9) ** 2, .90))
        for i in range(6): a = (-1 + 2 * i / 5) * 1.0; H.append((math.sin(a) * 2.45, -.55 - math.cos(a) * 1.75, 9.0 - .2 * (i % 2), 1.0)); H.append((math.sin(a) * 2.2, -.4 - math.cos(a) * 1.75, 7.7, .85))
        H += [(0, -.6, 10.3, 1.0), (-.9, -.9, 10.0, .95), (.9, -.9, 10.0, .95), (2.55, -.5, 8.5, .75), (-2.55, -.5, 8.5, .75)]
        h = Sculpt(); h.ell((0, -.35, 9.2), (2.3, 1.75, 1.35), "sac", ["head"], k=.3)
        for x, y, z, r in H: h.ell((x, y, z), (r, r, r * .92), "sac", ["head"], k=.07)
        hp, ht = sculpt_to_mesh(h, .075, 3400); c = np.array(H); q = np.sqrt(((hp[:, None] - c[None, :, :3]) ** 2).sum(2)) / c[:, 3]; s2 = np.sort(q, 1); sw = .45 * sstep(9.4, 10.6, hp[:, 2]); Pp.add(hp, ht, "sac", {"head": 1 - sw, "sac": sw}, np.c_[s2[:, 1] - s2[:, 0], hp[:, 2], s2[:, 0]])
    pp, tt, lo = tube_mesh([(0, 1.5, mz(0) - .26), (0, 2.2, mz(0) - .22), (0, 3.1, mz(0) - .24)], [(.5, .1), (.48, .13), (.2, .08)], 10, 10, up=(0, 0, 1)); Pp.add(pp, tt, "dil", "jaw", lo)
    M = Model(AD, B); M.add(P, T, W, tags); n0 = len(P); M.add_parts(Pp); M.ic = np.zeros(len(M.P)); M.ic[:n0] = oy < .015; M.dz = np.full(len(M.P), 9.); M.dz[:n0] = dz
    finish2(M, 2048, [((0, 2.4, 7.9), 2.5, .6)], M.ic); paint(M, d); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig)
    finalize(AD, M, rig, arm, d, None, {"olcek": OL, "yukseklik_m": 11 * OL})


def hareket(rig):
    rig.chains = [(["pel_1", "pel_2"], .32, .74, .015), (["sac"], .30, .70, .0)]; rig.floor = -9
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d); p.Tr["hips"] = V(0, g("hy"), g("hz")); p.D["hips"] = qx(g("pitch")) @ qy(g("roll"))
        p.D["spine_01"] = qz(g("tw") * .4) @ qx(g("bend") * .5); p.D["chest"] = qz(g("tw") * .6) @ qx(g("bend") * .5 + .8 * g("br")); be = 1 + .05 * g("br") + .16 * g("sis"); p.S["belly"] = (be, be, be)
        p.D["neck_01"] = qz(g("hy_") * .4) @ qx(g("hp") * .4); p.D["head"] = qz(g("hy_") * .6) @ qx(g("hp") * .6) @ qy(g("hr")); p.D["jaw"] = qx(-g("jaw")); gs = 1 + .55 * g("gir") + .04 * g("br"); p.S["girtlak"] = (gs, gs, gs)
        for S, q in sides():
            p.D["lid." + S] = qx(-g("lid") * 62); y = 1 + 1.15 * g("yan"); p.S["yanak." + S] = (y, y, y); p.Tr["yanak." + S] = V(q * .75 * g("yan"), .25 * g("yan"), 0); p.D["kas." + S] = qy(-q * g("kas"))
            H = p.X("hips").inverted() @ rig.H["thigh." + S]
            p.ik2("thigh." + S, "shin." + S, V(*(ANK * A(q, 1, 1))), (q * 1., .5, .8)); p.orient("foot." + S, Quaternion()); p.ik2("upper_arm." + S, "forearm." + S, V(*(WR * A(q, 1, 1))), (q * 1., -.35, .2)); p.orient("hand." + S, Quaternion())
        return p
    S = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph); k = 1 if F_ else -1
    def idle(f):
        t = f / 120; bl = sum(max(0, 1 - abs(f - x) / 2.5) for x in ((40, 47, 98) if F_ else (22, 75, 82)))
        return dict(br=1.2 * S(t, 2), hz=.06 * S(t, 2), hp=1.5 * S(t, 2, -.7), hy_=k * 10 * S(t) * (.6 + .4 * S(t, 2, 1)), hr=3 * S(t, 1, 1.) * k, lid=min(1, bl), gir=.18 * max(0, S(t, 4)), kas=3 * S(t, 1, 2))
    rig.clip("idle", 120, lambda f: pose(idle(f), f / FPS), True, notes="omuzda oturur, göz kırpar, etrafı süzer")
    E = lambda *L: list(L)
    rig.keyed(pose, "ufle", 66, dict(yan=E((0, 0), (9, .7), (14, 1), (17, .55), (24, .7), (34, .55), (44, .68), (55, .5), (62, 0), (66, 0)), gir=E((0, 0), (12, .8), (16, .2), (52, .2), (66, 0)), sis=E((0, 0), (13, 1), (17, .4), (55, .1), (66, 0)), bend=E((0, 0), (12, 10), (16, -13), (52, -11), (66, 0)), hp=E((0, 0), (12, 13), (16, -1), (52, 0), (66, 0)),
        jaw=E((0, 0), (13, 1), (16, 19), (30, 16), (52, 18), (58, 2), (66, 0)), lid=E((0, 0), (12, .75), (16, .25), (52, .3), (66, 0)), hy=E((0, 0), (12, -.3), (16, .35), (52, .3), (66, 0)), kas=E((0, 0), (12, -5), (16, 9), (52, 7), (66, 0))), None, "nefes alır, yanaklar şişer, 0.5 sn'de üfler, 1.75 sn'de biter", lambda f: {"br": .5 * math.sin(f * .16), "hz": .05 * math.sin(f * 1.9) * (16 < f < 54)})
    rig.clip("sarki", 48, lambda f: pose(dict(gir=.5 + .5 * S(f / 48, 2), jaw=11 + 9 * S(f / 48, 2, 2.2), hp=4 + 4 * S(f / 48, 2, 1), bend=4 * S(f / 48), lid=.55, hr=5 * k * S(f / 48), br=S(f / 48, 2)), f / FPS), True, notes="iki ses: gırtlak torbası şişip iner (Magen: Gamarinshō için)")


def paint(M, d):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T; ax = np.abs(x); n = len(P); v = light_val(t, .05, 1.7); LN = C("#23241a") if F_ else C("#2b2236")
    yes = [C(h) for h in (("#4c5a24", "#6d7d36", "#8c9b4a", "#a6b463") if F_ else ("#9fa278", "#c3c694", "#dfe1b4", "#eff0cd"))]; mor = [C("#37205a"), C("#4d2c7c"), C("#6b42a0"), C("#8258b8")]
    sk = lambda: tones(v, yes, (.40, .60, .92), .025); c = sk(); face = M.vm("kafa", "cene", "goz") > .5; dz = M.texel(M.dz); lip = face & (y > .9); w = lambda m, q, c: np.where(m[:, None], q, c)
    if F_:
        c = w((np.isin(tag, ['govde', 'girt', 'cene'])) & (y > .25) & (N[:, 1] > .1) & (ax < 1.75), tones(v, [C('#7b8650'), C('#a3ac6c'), C('#bcc484'), C('#cbd297')], (.40, .60, .92), .025), c)      # göğüs, karın açık
        ua = ax + np.maximum(0, 2.2 - y) * .7; m = face & (y > .2) & (np.hypot((ua - 1.75) / 1.05, (z - 8.25 + .18 * (ua - 1.7)) / .62) < 1); c = w(m, tones(v, [C("#23260f"), C("#34381a"), C("#474c26")], (.30, .62), .03), c)      # göz çevresi koyu
        c = w(face & (y > 1.5) & ((np.abs(ax - 1.15 - .28 * (7.6 - z)) < .05) & (z < 7.7) & (z > 7.0)), LN, c)                                            # burun-ağız çizgisi
        nz = worley(P, 1.6, 3)[0]; c = w((nz < .13) & (tag != "goz") & (N[:, 2] > -.2) & ~lip, yes[1], c)                                             # seyrek siğil
    else:
        k1 = np.isin(tag, ["kol", "bacak"]); dis = N[:, 2] * .75 + np.sign(x) * N[:, 0] * .45 - N[:, 1] * .25; c = w(k1 & (dis > .05), tones(v, mor, (.40, .60, .92), .025), c); c = w((tag == "govde") & (y < .1), tones(v, mor, (.40, .60, .92), .025), c)
        c = w(lip & (ax < 2.5) & (np.abs(dz) < .33 * np.sqrt(np.clip(1 - (ax / 2.5) ** 4, 0, 1))), tones(v, mor, (.40, .60, .92), .03), c)
        for a in (-.5, 0, .5): e = EYE + A(.35 * a, .1, -.85); c = w(face & (np.hypot(ax - (1.7 + a * 1.1), (z - 7.45 - .10 * abs(a)) * .6) < .065) & (y > 1.2), LN, c)      # alt kirpik
        c = w(face & (np.abs(np.hypot(ax - 2.5, z - 6.95) - .42) < .045) & (ax > 2.62) & (y > .6), LN, c)                                                 # ağız kenarı kırışığı
    c = w(lip & (np.abs(dz) < (.11 if F_ else .05) * sstep(2.75, 2.0, ax)), LN, c)
    kon = M.vm("govde", "girt"); uz = M.vm("kol", "bacak"); c = w((np.abs(kon - .5) < .10) & (kon + uz > .8) & (y > -1.2), LN, c); e = ear_e(P); gr = tones(v, [C("#5d5d55"), C("#8a8a7c"), C("#a9a898")], (.34, .62), .03); c = w(face & (e < .92), gr, c); c = w(face & (np.abs(e - .98) < .075), LN, c); c = w(face & (e < .72) & (np.abs(y - EAR[0]) < .05), LN, c)
    c = w(face & (y > 2.9) & (np.hypot((ax - .33) / .15, (z - 7.62) / .07) < 1), LN, c)
    fy = np.interp(ax, [0, .8, 1.6, 2.1, 2.4], [3.75, 3.5, 2.8, 1.9, .9]); ic = (M.texel(M.ic) > .5) & ((y < fy) | (np.abs(dz) > .3)); c = w(ic, tones(.5 + (y - 1) * .12, [C("#4a1626"), C("#7c2f3a"), C("#b5555f")], (.45, .70), .05), c)
    pv = [C(h) for h in (("#4a423c", "#665b52", "#82756a", "#9a8c7e") if F_ else ("#1d1a22", "#2e2933", "#423b48", "#575060"))]; h = np.isin(tag, ["pelerin", "yaka"]); ku = np.where(tag == "pelerin", .10 * np.sin(loc[:, 0] * 24 + 2 * np.sin(loc[:, 1] * 5)) * (1 - loc[:, 1]), .04 * np.sin(loc[:, 0] * 30))
    hc = tones(v + ku, pv, (.33, .50, .93), .02); hc = w((tag == "pelerin") & (loc[:, 2] > .5), pv[0], hc); hc = w((tag == "pelerin") & (loc[:, 2] < .5) & ((np.abs(loc[:, 0]) > .97) | (loc[:, 1] < .035)), pv[0], hc); c = w(h, hc, c)
    c = w(tag == "ak", tones(v + .10 * np.sin(loc[:, 1] * 12.566), [C("#9aa0a8"), C("#cdd0d2"), C("#f1f1ec")], (.22, .40), .03), c)
    sa = tag == "sac"; c = w(sa, tones(v, mor, (.26, .44, .93), .025), c); c = w(sa & (loc[:, 0] < .035), C("#2c1850"), c)
    c = w(tag == "dil", tones(v, [C("#7a2c3a"), C("#b04f5c"), C("#d97d80")], (.36, .60), .04), c)
    kp = tones(v, [C("#23260f"), C("#3f4521"), C("#59602f")], (.30, .62), .03) if F_ else tones(v, yes, (.28, .47, .96), .025); c = w(tag == "kapak", np.where((loc[:, 0] < .14)[:, None], LN, kp), c)
    a, ex, ez = loc.T; ec = tones(.5 + .5 * ez, ([C("#b8641c"), C("#e08a2a"), C("#f3aa4a")] if F_ else [C("#a8782c"), C("#c99a42"), C("#dfb55e")]), (.22, .62), .05); ec = w(a > 1.0, C("#3b3a20") if F_ else yes[1], ec); ec = w(np.abs(a - .98) < .07, LN, ec)
    pu = np.maximum(np.abs(ex) / .36, np.abs(ez) / .13); ec = w(pu < 1, C("#0d0a10"), ec); c = w(tag == "eye", ec, c)
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))


build()
