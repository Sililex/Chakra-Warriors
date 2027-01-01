"""Hayvan yolu icin OZGUN dort ayaklilar (kendi adi, silueti, rengi; hicbir animeden alinmadi).
kawara (arduvaz levhali, kurek boynuzlu), mikazuki (fildisi post, hilal boynuz), ishikata (tas omuzlu), konohagakure (yaprak sirtli), futamata (iki basli tilki yuzlu)
10 birim ~ omuz boyu; on +Y. blender -b --python hayvan4.py -- <ad>"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/kuchiyose/hayvan'))
from ortak import *
from y_uv import finish2
AD = sys.argv[-1]
# govde halkalari (y, z, yan, ust) arkadan one; bas (y, z); bacak: yan, ust z, r ust, r alt; adim
S_ = dict(
 kawara=dict(boy=5.0, gov=[(-5.2, 6.0, 1.5, 1.6), (-3.4, 6.4, 2.5, 2.4), (-.6, 6.3, 2.8, 2.5), (2.2, 6.8, 2.7, 2.6), (4.0, 6.6, 1.9, 1.9)], boyun=(4.0, 6.5), bas=(6.0, 5.7), bl=3.4, bk=(1.35, 1.25), by=2.0, r=(1.35, .85, .95), arka=-3.4, on=2.5, kuy=2.6, kr=.35, yur=(44, 1.5), kos=(22, 3.0), agir=1.0),
 mikazuki=dict(boy=5.5, gov=[(-4.8, 6.2, 1.3, 1.5), (-3.0, 6.6, 2.0, 2.1), (-.4, 6.6, 2.3, 2.3), (2.2, 7.5, 2.5, 2.9), (3.9, 7.4, 1.7, 2.0)], boyun=(3.9, 7.4), bas=(5.9, 6.6), bl=2.6, bk=(1.2, 1.3), by=1.7, r=(1.15, .62, .75), arka=-3.2, on=2.5, kuy=4.0, kr=.26, yur=(42, 1.7), kos=(20, 3.4), agir=.8),
 ishikata=dict(boy=5.0, gov=[(-3.9, 5.2, 1.9, 2.0), (-2.4, 5.7, 2.7, 2.7), (-.2, 6.0, 2.9, 2.8), (2.0, 6.5, 2.7, 2.6), (3.3, 6.8, 1.9, 1.9)], boyun=(3.3, 7.0), bas=(5.0, 7.5), bl=1.9, bk=(1.95, 1.75), by=2.0, r=(1.3, 1.0, 1.1), arka=-2.5, on=2.2, kuy=1.0, kr=.7, yur=(46, 1.4), kos=(22, 2.6), agir=1.0),
 konohagakure=dict(boy=3.0, gov=[(-5.6, 5.0, .9, 1.1), (-3.6, 5.6, 1.6, 2.2), (-.8, 6.0, 1.8, 2.7), (2.0, 5.7, 1.6, 2.2), (3.8, 5.6, 1.2, 1.5)], boyun=(3.8, 5.6), bas=(5.5, 5.8), bl=2.6, bk=(1.35, 1.35), by=2.2, r=(.75, .5, .7), arka=-3.2, on=2.3, kuy=7.0, kr=.7, yur=(60, 1.2), kos=(28, 2.2), agir=.4),
 futamata=dict(boy=5.5, gov=[(-4.2, 6.5, 1.0, 1.2), (-2.8, 6.8, 1.45, 1.6), (-.4, 6.9, 1.5, 1.7), (1.8, 7.2, 1.8, 2.1), (3.2, 7.4, 1.5, 1.6)], boyun=(3.2, 7.8), bas=(5.4, 9.4), bl=2.3, bk=(.95, .95), by=1.25, r=(.85, .42, .55), arka=-2.9, on=2.0, kuy=5.2, kr=.75, yur=(36, 1.9), kos=(18, 4.0), agir=.2))
s = S_[AD]; H2 = AD == 'futamata'; XO = 1.75 if H2 else 0.; OL = s['boy'] / 10.
BAS = A(0, *s['bas']); BOY = A(0, *s['boyun']); BLN = s['bl']; BK = s['bk']
BSL = [("", XO), ("_2", -XO)] if H2 else [("", 0.)]


def bones():
    g = s['gov']; m = lambda i: (0, g[i][0], g[i][1])
    B = [("root", (0, 0, 0), (0, 2, 0), None), ("hips", (0, g[2][0], g[2][1]), m(1), "root"), ("spine_01", m(2), (0, (g[2][0] + g[3][0]) / 2, g[3][1]), "hips"), ("chest", (0, (g[2][0] + g[3][0]) / 2, g[3][1]), m(4), "spine_01")]
    for e, x in BSL:
        H = BAS + A(x, 0, 0)
        B += [("neck_01" + e, tuple(BOY + A(x * .25, 0, 0)), tuple(BOY * .4 + H * .6), "chest"), ("head" + e, tuple(BOY * .4 + H * .6), tuple(H + A(0, BLN, 0)), "neck_01" + e), ("jaw" + e, tuple(H + A(0, .1, -BK[1] * .45)), tuple(H + A(0, BLN, -BK[1] * .6)), "head" + e),
              ("head_top" + e, tuple(H + A(0, 0, BK[1])), tuple(H + A(0, 0, BK[1] + 1)), "head" + e)]
        for S, q in sides(): B += [("ear" + e + "." + S, tuple(H + A(q * BK[0] * .75, -.3, BK[1] * .8)), tuple(H + A(q * BK[0] * 1.3, -.5, BK[1] * 1.5)), "head" + e)]
    K = KUY(); 
    for i in range(4): B.append(("tail_%d" % (i + 1), tuple(K[i]), tuple(K[i + 1]), "hips" if i == 0 else "tail_%d" % i))
    for S, q in sides():
        for nm, y, pb, d in (("f", s['on'], "chest", -.35), ("b", s['arka'], "hips", .45)):
            U = A(q * s['by'], y, 5.6); D = A(q * s['by'], y + (.5 if nm == "f" else .7) * (1 if nm == "b" else -1), 3.2); N = A(q * s['by'], y + (0 if nm == "f" else -.35), .95)
            B += [("ust_%s.%s" % (nm, S), tuple(U), tuple(D), pb), ("alt_%s.%s" % (nm, S), tuple(D), tuple(N), "ust_%s.%s" % (nm, S)), ("ayak_%s.%s" % (nm, S), tuple(N), tuple(N + A(0, .9, -.75)), "alt_%s.%s" % (nm, S))]
    return B


def KUY():
    g = s['gov'][0]; L = s['kuy']; p = A(0, g[0] - .5, g[1] + .3)
    if AD == 'konohagakure': return [p, p + A(0, -1.9, -.7), p + A(0, -3.9, -1.1), p + A(0, -5.9, -.8), p + A(0, -7.4, .5)]
    if AD == 'futamata': return [p, p + A(0, -1.3, .5), p + A(0, -2.6, 1.4), p + A(0, -3.6, 2.6), p + A(0, -4.0, 4.0)]
    return [p + A(0, -.25 * L * i * (.5 if i else 1) , -.2 * L * i * .9) for i in range(5)]


def sculpt():
    c = Sculpt(); g = s['gov']; SP = ["hips", "spine_01", "chest"]
    c.tube([(0, y, z) for y, z, a, b in g], [(a, b) for y, z, a, b in g], "govde", SP, k=.6, n=22)
    for e, x in BSL:
        H = BAS + A(x, 0, 0); nk = min(g[4][2], BK[0] * 1.25) * (.8 if H2 else 1)
        c.tube([BOY + A(x * .2, -.8, -.1), (BOY + H) / 2 + A(0, .0, .15), H], [(nk, nk * 1.15), (nk * .9, nk), (BK[0] * .85, BK[1] * .85)], "boyun", ["neck_01" + e, "chest"], k=.6)
        c.ell(H, (BK[0], BK[0] * 1.05, BK[1]), "kafa", ["head" + e], k=.5)
        q = {'kawara': (.82, .62, -.35), 'mikazuki': (.62, .55, -.45), 'ishikata': (.55, .42, -.3), 'konohagakure': (.62, .5, -.2), 'futamata': (.42, .36, -.25)}[AD]
        c.tube([H + A(0, .4, 0), H + A(0, BLN * .55, q[2] * BK[1] * .6), H + A(0, BLN, q[2] * BK[1])], [(BK[0] * .85, BK[1] * .75), (BK[0] * (q[0] + .12), BK[1] * (q[1] + .1)), (BK[0] * q[0], BK[1] * q[1])], "burun", ["head" + e], k=.4)
        for S, w in sides():
            c.ell(H + A(w * BK[0] * .62, .55 * BK[0], BK[1] * .38), ((.42 if AD != 'ishikata' else .30) * BK[0], .42 * BK[0], .34 * BK[1]), "kafa", ["head" + e], k=.3)
            if AD in ('ishikata', 'mikazuki'): c.ell(H + A(w * BK[0] * .7, .3, -.35 * BK[1]), (.5 * BK[0], .7 * BK[0], .5 * BK[1]), "kafa", ["head" + e], k=.4)
    for S, w in sides():
        for nm, y in (("f", s['on']), ("b", s['arka'])):
            a, b, ay = ["%s_%s.%s" % (t, nm, S) for t in ("ust", "alt", "ayak")]; x = w * s['by']; R = s['r']; kb = -.5 if nm == "f" else .7; ny = 0 if nm == "f" else -.35
            c.ell((x * .85, y, 5.9), (R[0] * 1.05, R[0] * 1.35, R[0] * 1.4), "govde", [a, "chest" if nm == "f" else "hips"], k=.7)
            c.tube([(x, y, 5.6), (x * 1.04, y + kb * .6, 4.3), (x, y + kb, 3.2)], [R[0] * 1.02, (R[0] + R[1]) * .52, R[1] * 1.08], "bacak", [a], k=.4); c.tube([(x, y + kb, 3.2), (x, y + (kb + ny) * .5, 2.0), (x, y + ny, .85)], [R[1] * 1.05, R[1] * .9, R[1] * .95], "bacak", [b], k=.3)
            c.ell((x, y + ny + .3, .45), (R[2] * 1.05, R[2] * 1.3, .5), "ayak", [ay], k=.3)
    K = KUY(); r = s['kr']; c.tube([K[0] + A(0, .8, 0)] + K, [(r * 1.1, r * 1.1)] + [(r * f, r * f) for f in {'futamata': (.7, 1.0, 1.35, 1.1, .15), 'konohagakure': (1.1, .95, .75, .55, .35)}.get(AD, (1, .85, .7, .6, .5))], "kuyruk", ["tail_%d" % i for i in (1, 2, 3, 4)], k=.35, n=18)
    return c


def konik(Pp, pts, rads, tag, b, ring=10, n=14, shape=None, up=(0, 0, 1)):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape); Pp.add(P, T, tag, b, l)


def sirtz(y):
    g = np.array(s['gov']); g = g[np.argsort(g[:, 0])]; return np.interp(y, g[:, 0], g[:, 1] + g[:, 3]), np.interp(y, g[:, 0], g[:, 2])


def kem(y): return "chest" if y > 1 else ("spine_01" if y > -.4 else "hips")


def parcalar(Pp):
    rg = np.random.default_rng(7)
    for e, x in BSL:
        H = BAS + A(x, 0, 0); hb = "head" + e; zb = {'kawara': -.35, 'mikazuki': -.45, 'ishikata': -.3, 'konohagakure': -.2, 'futamata': -.25}[AD] * BK[1]; bw = {'kawara': .72, 'mikazuki': .55, 'ishikata': .5, 'konohagakure': .58, 'futamata': .36}[AD] * BK[0]
        # alt cene ve agiz ici
        konik(Pp, [H + A(0, .2, -BK[1] * .62), H + A(0, BLN * .55, zb - BK[1] * .48), H + A(0, BLN * .97, zb - BK[1] * .42)], [(BK[0] * .62, BK[1] * .26), (bw * 1.02, BK[1] * .24), (bw * .8, BK[1] * .16)], "cene", "jaw" + e, 14, 12)
        konik(Pp, [H + A(0, .5, -BK[1] * .48), H + A(0, BLN * .55, zb - BK[1] * .30), H + A(0, BLN * .85, zb - BK[1] * .26)], [(BK[0] * .45, .07), (bw * .75, .07), (bw * .5, .05)], "dil", "jaw" + e, 8, 6)
        for S, w in sides():
            ey = H + A(w * BK[0] * .78, .72 * BK[0], BK[1] * .42); lk = unit(A(w * .8, .6, .1)); er = {'konohagakure': .52, 'futamata': .26, 'ishikata': .15}.get(AD, .27) * BK[0]
            eye_part(Pp, ey, er, lk, hb); lid_part(Pp, ey, er, lk, hb, "kapak", a0=.55)
            ek = "ear" + e + "." + S; E = H + A(w * BK[0] * .75, -.3, BK[1] * .72)
            if AD == 'futamata': uz, gen = 2.1, .55; yon = A(w * .25, -.15, 1)
            elif AD == 'ishikata': uz, gen = 1.0, .75; yon = A(w * .8, 0, .7)
            elif AD == 'konohagakure': uz = 0
            else: uz, gen = 1.6, .5; yon = A(w * 1, -.35, .15 if AD == 'kawara' else -.2)
            if uz:
                P, T, l = blade(uz, gen, 6, .1, .5, .12); Pp.add(place(P, E, yon, A(0, 1, .2)), T, "kulak", ek, l)
            if AD == 'mikazuki':      # one yatan hilal: kafatasindan disa, one, sonra ice doner
                konik(Pp, [H + A(w * .7, -.2, 1.0), H + A(w * 2.2, .0, 1.7), H + A(w * 3.2, 1.6, 1.9), H + A(w * 2.9, 3.4, 1.7), H + A(w * 1.7, 4.5, 1.9)], [.62, .58, .46, .28, .03], "boynuz", hb, 12, 22, lambda u, a: 1 + .05 * math.sin(u * 60) * (u < .6))
    if AD == 'kawara':
        P, T, l = slab([(-.35, 0), (-.5, 1.1), (-1.0, 2.3), (-.75, 3.0), (0, 3.25), (.75, 3.0), (1.0, 2.3), (.5, 1.1), (.35, 0)], .32); Pp.add(place(P, BAS + A(0, BLN * .86, .25), A(0, .42, .9), A(0, -.9, .42)), T, "boynuz", "head", l)
        for i in range(8):            # kiremit gibi arkaya binen levhalar
            y = 3.6 - i * 1.12; z, w = sirtz(y)
            for j in (-2, -1, 0, 1, 2):
                a = j * .52; n = A(math.sin(a), 0, math.cos(a)); o = A(math.sin(a) * (w + .05), y, z - (1 - math.cos(a)) * 2.4 + .02); L = 1.75 * (1 - .05 * abs(j))
                P, T, l = slab([(-.72, .05), (-.78, L * .6), (-.45, L), (0, L * 1.1), (.45, L), (.78, L * .6), (.72, .05)], .24); Pp.add(place(P, o, A(0, -1, .20) + n * .12, n), T, "levha", kem(y), l + A(0, 0, 0))
    if AD == 'mikazuki':
        for i in range(210):
            y = 4.6 - 4.4 * (i / 210) + rg.uniform(-.15, .15); a = rg.uniform(-1.75, 1.75); g = np.array(s['gov']); ky = min(y, 3.9); zc, rx, rz = [np.interp(ky, g[:, 0], g[:, q]) for q in (1, 2, 3)]; n = unit(A(math.sin(a) / rx, 0, math.cos(a) / rz)); o = A(math.sin(a) * rx * 1.0, y, zc + math.cos(a) * rz * 1.0)
            P, T, l = blade(rg.uniform(1.5, 2.3), .42, 5, -.10, .3, .06); Pp.add(place(P, o, A(n[0] * .4, -.8, -.45 * abs(n[0])) + n * .42, n), T, "yele", kem(y), l)
        K = KUY()
        for i in range(12): a = i * math.tau / 12; P, T, l = blade(1.5, .22, 4, .1, .2, .05); Pp.add(place(P, K[4] + A(0, 0, .15), A(math.cos(a) * .35, math.sin(a) * .35, -1), A(math.cos(a), math.sin(a), .1)), T, "yele", "tail_4", l)
    if AD == 'ishikata':
        for S, w in sides():          # omuzda ust uste taslar
            for k, (ox, oy, oz, r) in enumerate(((2.5, 1.7, 8.0, 1.35), (2.3, .0, 8.2, 1.05), (1.5, 2.6, 8.9, .95), (2.9, .9, 7.0, .95), (1.35, 1.0, 9.2, .85))):
                q = rg.normal(size=(9, 3)); q = unit(q); P, T, l = tube_mesh([(0, 0, -r), (0, 0, -r * .7), (0, 0, 0), (0, 0, r * .6), (0, 0, r * .8)], [r * .45, r * .85, r, r * .75, r * .35], 9, 8, up=(0, 1, 0)); d = unit(P + 1e-6); P = P * (1 + .0)
                for v in q: t_ = P @ v - r * .74; P = P - np.maximum(0, t_)[:, None] * v
                Pp.add(P + A(w * ox, oy, oz), T, "tas", "chest", l)
    if AD == 'konohagakure':
        for i in range(17):           # sirtta yaprak dizisi
            y = 4.2 - i * .62; z, w = sirtz(max(y, -5.4)); L = 1.1 + 1.5 * math.sin(math.pi * min(1, (i + 2) / 17)) ** .8
            for q in (-1, 1): P, T, l = blade(L, .55, 6, .12, .25, .06); Pp.add(place(P, A(q * .1, y, z - .25), A(q * .42, -.55, .8), A(q, .2, -.2)), T, "yaprak", kem(y), l)
        konik(Pp, [BAS + A(0, .6, 1.1), BAS + A(0, -.8, 2.3), BAS + A(0, -2.0, 2.9)], [(.85, .35), (.6, .28), (.05, .05)], "ibik", "head", 12, 12)
    if AD == 'futamata':
        for i in range(130):
            a = rg.uniform(-2.9, 2.9); y = 3.7 - 1.9 * i / 130; g = np.array(s['gov']); zc, rx, rz = [np.interp(min(y, 3.2), g[:, 0], g[:, q]) for q in (1, 2, 3)]; n = unit(A(math.sin(a) / rx, .05, math.cos(a) / rz)); P, T, l = blade(rg.uniform(1.0, 1.7), .34, 4, -.08, .3, .05); Pp.add(place(P, A(math.sin(a) * rx * 1.04, y, zc + math.cos(a) * rz * 1.04), A(n[0] * .3, -.75, -.3 * abs(n[0])) + n * .4, n), T, "yele", "chest", l)


def pose_fn(rig):
    F0 = {}
    for S, q in sides():
        for nm in "fb": F0[nm + S] = rig.Tl["ayak_%s.%s" % (nm, S)].copy()
    def pose(o, ts=0.):
        p = Pose(rig); g = lambda k, d=0.: o.get(k, d)
        p.Tr["hips"] = V(g("hx"), g("hy"), g("hz")); p.D["hips"] = qz(g("yaw")) @ qx(g("pitch")) @ qy(g("roll")); p.D["spine_01"] = qz(g("tw") * .5) @ qx(g("bend") * .5); p.D["chest"] = qz(g("tw") * .5) @ qx(g("bend") * .5); b = 1 + .018 * g("br"); p.S["chest"] = (b, 1, b)
        for i, (e, x) in enumerate(BSL):
            ph = (1 if i == 0 else -1); np_ = g("np") + (g("ayri") * ph); p.D["neck_01" + e] = qz(g("ny") + (g("cap") * ph)) @ qx(np_); p.D["head" + e] = qz(g("hyaw") + g("bak") * ph) @ qx(g("hp")) @ qy(g("hr") * ph); p.D["jaw" + e] = qx(-g("jaw") * (1 if i == 0 else g("j2", 1.)))
            for S, q in sides(): p.D["ear" + e + "." + S] = qy(q * g("kul")) @ qx(g("kul") * .6)
        for i in range(4): p.D["tail_%d" % (i + 1)] = qz(g("tz") * math.sin(ts * g("th", 2.) - i * .7)) @ qx(-g("tx"))
        for S, q in sides():
            for nm in "fb":
                d = g("f" + nm + S, (0, 0, 0, 0)); leg(p, "ust_%s.%s" % (nm, S), "alt_%s.%s" % (nm, S), "ayak_%s.%s" % (nm, S), F0[nm + S], d[:3], d[3], pole=(q * .1, -1 if nm == "f" else 1, .1))
        return p
    return pose


def hareket(rig):
    pose = pose_fn(rig); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph); ag = s['agir']; J = 1.15 if H2 else 1.; E = lambda *L: list(L)
    sty = dict(kawara=dict(np=-4), mikazuki=dict(np=-8, hp=4), ishikata=dict(np=2), konohagakure=dict(np=0), futamata=dict(np=4))[AD]
    R = lambda d: {**sty, **{k: v + sty.get(k, 0) if not isinstance(v, tuple) else v for k, v in d.items()}}
    idle = lambda f: R(dict(br=Sn(f / 120, 2), hz=.07 * Sn(f / 120, 2), np=2 * Sn(f / 120, 2, -.6), hyaw=9 * Sn(f / 120) * (1 if not H2 else .4), bak=10 * Sn(f / 120, 1, 1.2) if H2 else 0, kul=max(0, Sn(f / 120, 6)) * 14 * (f % 60 < 22), tz=10 * (1 - .5 * ag), th=math.pi))
    agg = lambda f: R(dict(br=1.6 * Sn(f / 60, 2), hz=-.45 + .06 * Sn(f / 60, 2), np=-9 + 2 * Sn(f / 60, 2), bend=-4, jaw=9 + 3 * Sn(f / 60, 2), kul=-16, tz=15, th=2 * math.pi, hyaw=3 * Sn(f / 60), ayri=5))
    rig.clip("idle", 120, lambda f: pose(idle(f), f / FPS), True); rig.clip("idle_aggro", 60, lambda f: pose(agg(f), f / FPS), True)
    for nm, (n, a), st, kos in (("walk", s['yur'], .64, 0), ("run", s['kos'], .36, 1)):
        of = {"fR": .0, "bL": .10, "fL": .5, "bR": .60} if kos and ag > .5 else ({"fR": .0, "fL": .14, "bR": .52, "bL": .66} if kos else {"fR": .25, "fL": .75, "bR": .0, "bL": .5})
        a = a * (1.0 if not kos else .72)
        def yur(f, n=n, a=a, st=st, kos=kos, of=of):
            t = f / n; o = dict(hz=(.10 if not kos else .42) * Sn(t, 2 if not kos or ag > .5 else 1, .6) - (.12 if not kos else .25), pitch=(0 if not kos else 4.5 * Sn(t, 1, 1.)), roll=(2.2 * Sn(t) if not kos else 0), np=(2 if not kos else 5) * Sn(t, 2 if not kos else 1, .9), bend=(0 if not kos else -5 * Sn(t)), tz=12, th=2 * math.pi * FPS / n, hyaw=0, jaw=0 if not kos else 6, kul=0 if not kos else -12)
            for k in of: dy, dz, pt, _ = gait_foot(t, of[k], st, a, .8 if not kos else 1.3); o["f" + k] = (0, dy, dz, pt)
            return pose(R(o), f / FPS)
        sp = 2 * a / (st * n / 30); rig.clip(nm, n, yur, True, speed=sp); slip_test(rig, nm, ["ayak_f.R", "ayak_f.L", "ayak_b.R", "ayak_b.L"], sp, st, [of["fR"], of["fL"], of["bR"], of["bL"]], n)
    bz = lambda f: R(dict(br=Sn(f / 60), tz=6, th=3.))
    K = lambda nm, n, rel=None, **k: rig.keyed(pose, nm, n, {a: v for a, v in k.items() if not a.startswith("f_")}, rel, base=lambda f: {**bz(f), **{"f" + a[2:]: tuple(curve(c, f) for c in v) for a, v in k.items() if a.startswith("f_")}})
    Z = E((0, 0), (1, 0))
    # bas vurusu / isirma: geri ceker, bekler, atilir, agirlikla toplar
    K("attack_a", 34, 13, hy=E((0, 0), (8, -.9), (10, -1.), (13, 1.5), (19, 1.2), (34, 0)), np=E((0, 0), (8, 13 * J), (10, 14), (13, -14), (19, -10), (34, 0)), hp=E((0, 0), (9, -8), (13, 10), (34, 0)), hz=E((0, 0), (9, -.5), (13, -.2), (20, -.35), (34, 0)), jaw=E((0, 0), (8, 8), (12, 24), (14, 3), (34, 0)), cap=E((0, 0), (9, 14 if H2 else 0), (13, -10 if H2 else 0), (34, 0)), tx=E((0, 0), (12, 12), (34, 0)))
    # on ayak darbesi
    K("attack_b", 40, 20, pitch=E((0, 0), (12, 15), (15, 16), (20, -5), (27, -3), (40, 0)), hz=E((0, 0), (13, .5), (20, -.55), (27, -.35), (40, 0)), np=E((0, 0), (13, 6), (20, -10), (40, 0)), jaw=E((0, 0), (14, 14), (21, 2), (40, 0)), f_fR=(Z, E((0, 0), (14, 1.2), (20, .9), (30, .9), (38, 0)), E((0, 0), (14, 3.4), (16, 3.5), (20, 0), (30, 0), (34, .5), (38, 0)), E((0, 0), (14, 25), (20, 0))), f_fL=(Z, E((0, 0), (14, 1.0), (20, .9), (34, .9), (39, 0)), E((0, 0), (14, 3.0), (16, 3.1), (20, 0), (34, 0), (37, .5), (39, 0)), E((0, 0), (14, 25), (20, 0))))
    K("hit", 18, hy=E((0, 0), (4, -.8), (18, 0)), np=E((0, 0), (4, 12), (9, -5), (18, 0)), hyaw=E((0, 0), (4, 14), (18, 0)), roll=E((0, 0), (4, 5), (18, 0)), jaw=E((0, 0), (4, 15), (18, 0)))
    K("roar", 48, 16, np=E((0, 0), (9, -10), (16, 14), (36, 12), (48, 0)), hz=E((0, 0), (9, -.5), (16, .15), (48, 0)), jaw=E((0, 0), (10, 3), (16, 30), (36, 26), (44, 2), (48, 0)), hyaw=E((16, 0), (21, 7), (26, -7), (31, 6), (36, 0)), tx=E((0, 0), (16, 10), (48, 0)), ayri=E((0, 0), (16, 8), (48, 0)))
    rig.clip("stun", 60, lambda f: pose(R(dict(hz=-.5 + .06 * Sn(f / 60, 2), hx=.2 * Sn(f / 60), roll=4 * Sn(f / 60), np=-15 + 4 * Sn(f / 60, 2), hyaw=16 * Sn(f / 60), jaw=8, kul=24)), f / FPS), True)
    K("summon", 36, hz=E((0, 2.6), (9, 0), (12, -1.1), (20, -.4), (36, 0)), np=E((0, 8), (11, -14), (22, 6), (36, 0)), jaw=E((0, 0), (20, 0), (25, 18), (34, 0)), **{"f_" + k: (Z, Z, E((0, 2.6), (8, 0), (9, 0)), Z) for k in ("fR", "fL", "bR", "bL")})
    dz_ = -(s['gov'][2][1] - s['gov'][2][2] * .95); yan = lambda q: (E((0, 0), (14, 0), (32, q * .9)), E((0, 0), (14, 0), (32, .9)), Z, Z)
    K("death", 60, hz=E((0, 0), (8, -.3), (16, -1.4), (32, dz_), (36, dz_ + .15), (40, dz_), (60, dz_)), roll=E((0, 0), (14, -4), (32, -24), (60, -26)), np=E((0, 0), (8, 14), (30, -8), (60, -12)), jaw=E((0, 0), (8, 20), (40, 9), (60, 9)), hx=Z, **{"f_" + a + b: yan(1 if b == "R" else -1) for a in "fb" for b in "RL"})
    # kendi teknigi
    if AD in ('kawara', 'mikazuki'):      # esinir, alcalir, atilir
        K("sk_ozel", 52, 20, hy=E((0, 0), (16, -1.6), (19, -1.7), (23, 2.0), (34, 1.6), (52, 0)), hz=E((0, 0), (15, -1.0), (22, -.5), (52, 0)), np=E((0, 0), (14, -16), (20, -20), (25, 4), (29, 14), (52, 0)), hp=E((0, 0), (15, -10), (52, 0)), f_fR=(Z, E((0, 0), (6, -1.3), (9, 0), (13, -1.3), (16, 0)), E((0, 0), (3, .7), (6, .0), (8, .6), (9, .0), (11, .7), (13, 0), (15, .5), (16, 0)), Z))
    elif AD == 'ishikata':                # arka ayaklari ustune kalkar, iki pence birden iner
        ka = (Z, E((0, 0), (16, .6), (24, 1.6), (44, 1.6), (54, 0)), E((0, 0), (14, 5.6), (19, 5.9), (24, 0), (44, 0), (49, .5), (54, 0)), E((0, 0), (14, 30), (24, 0)))
        K("sk_ozel", 56, 24, pitch=E((0, 0), (15, 32), (19, 34), (24, -7), (34, -5), (56, 0)), hz=E((0, 0), (15, .9), (24, -.9), (34, -.6), (56, 0)), hy=E((0, 0), (15, -1.0), (24, .6), (56, 0)), np=E((0, 0), (15, -12), (24, 4), (56, 0)), jaw=E((0, 0), (14, 20), (24, 4), (56, 0)), f_fR=ka, f_fL=ka)
    elif AD == 'konohagakure':            # kivrilir, yapraklarina gomulur
        K("sk_ozel", 60, 24, hz=E((0, 0), (20, -2.0), (44, -2.0), (60, 0)), np=E((0, 0), (20, -22), (44, -22), (60, 0)), hp=E((0, 0), (20, -14), (44, -14), (60, 0)), tx=E((0, 0), (22, 18), (44, 18), (60, 0)), hyaw=E((0, 0), (20, 18), (44, 18), (60, 0)))
    else: K("sk_ozel", 48, 16, np=E((0, 0), (9, -8), (16, 24), (38, 22), (48, 0)), hp=E((0, 0), (16, 14), (38, 12), (48, 0)), jaw=E((0, 0), (10, 2), (16, 20), (36, 17), (44, 0)), j2=E((0, 0), (20, 0), (24, .0)), cap=E((0, 0), (16, 16), (38, 16), (48, 0)))


def paint(M, d):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T; v = light_val(t, .07, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); TH = (.40, .60, .90); G = lambda a, th=TH, sf=.025, vv=None: tones(v if vv is None else vv, [C(h) for h in a], th, sf)
    nz = fbm(P, 1.1, 3, 4); ns = fbm(P * (1, 1, .35), 3., 2, 9); bel = -N[:, 2] + .5 * (ns - .5); go = M.vm("govde", "boyun") > .5
    if AD == 'kawara':
        c = G(("#5a2a22", "#8c4632", "#a95b40", "#c27a55")); c = w((bel > .35) & (z > 2.5), G(("#6d4a3c", "#a07a62", "#bd9a7e", "#d2b497")), c); ny, _, _ = worley(P, .9, 3) if isinstance(worley(P[:2], .9, 3), tuple) and len(worley(P[:2], .9, 3)) == 3 else (worley(P, .9, 3)[0], 0, 0); c = w((ny < .10) & go, C("#6e3528"), c); L1, L2 = ("#2c3642", "#4a5868", "#667688", "#8797a6"), ("#584834", "#8d7a5c", "#b5a27e", "#d8c9a4")
    elif AD == 'mikazuki':
        c = G(("#8f7f6c", "#c9bba2", "#e4d9c2", "#f4eedd")); c = w((z < 3.1 + .5 * ns) & np.isin(tag, ["bacak", "ayak"]), G(("#17332f", "#2a544c", "#3c6e62", "#54877a")), c); L1, L2 = ("#143430", "#235349", "#357063", "#559482"), ("#6b3d1e", "#a8692f", "#d59a48", "#f0c873")
        c = w(np.isin(tag, ["burun"]) & (y > BAS[1] + BLN * .72), G(("#6d5148", "#9a7768", "#b99384", "#cdaa9b")), c)
    elif AD == 'ishikata':
        c = G(("#8a6f4e", "#c2a57c", "#dcc49c", "#efdfc0")); civ = G(("#1d2340", "#303a66", "#434f82", "#5d6b9c")); c = w(np.isin(tag, ["bacak", "ayak"]) | (go & (np.abs(y - 1.6 - .5 * (nz - .5)) < 1.35)), civ, c)
        k = np.isin(tag, ["kafa", "burun"]); q = (np.abs(x) - BK[0] * .72) ** 2 / .55 + (z - BAS[2] - .45 - .25 * (np.abs(x) - 1)) ** 2 / .42; c = w(k & (q < 1) & (y > BAS[1]), civ, c); L1, L2 = ("#4e5450", "#747b74", "#959b91", "#b7bbae"), ("#1d2340", "#303a66", "#434f82", "#5d6b9c")
    elif AD == 'konohagakure':
        c = G(("#3c451c", "#667230", "#879343", "#a9b262")); c = w((np.sin(y * 2.1 + 2.2 * nz + .6 * z) > .62) & (z > 3.2), G(("#8a4214", "#c46a1e", "#e08d35", "#f0ad58")), c); c = w((bel > .4) & (z > 2.5), G(("#8c8a5a", "#bfbd86", "#d8d6a6", "#e9e7c4")), c); L1, L2 = ("#2f4a1c", "#4f7429", "#73973a", "#9cba58"), ("#8a4214", "#c46a1e", "#e08d35", "#f0ad58")
    else:
        c = G(("#6e2f17", "#a85427", "#c97038", "#e29355")); kr = G(("#9b8a78", "#d8c9b2", "#eee3d0", "#faf4e6")); c = w(((bel > .3) & (z > 3)) | (np.isin(tag, ["burun"]) & (z < BAS[2] - .12)) | ((tag == "kuyruk") & (P[:, 2] > KUY()[3][2] - .2 + .5 * ns)), kr, c); c = w((z < 3.0 + .6 * ns) & np.isin(tag, ["bacak", "ayak"]), G(("#22160f", "#3d281b", "#553827", "#6f4d37")), c); L1, L2 = ("#9b8a78", "#d8c9b2", "#eee3d0", "#faf4e6"), ("#22160f", "#3d281b", "#553827", "#6f4d37")
    c = w((tag == "ayak") & (z < .55 + .06 * ns), G(("#2b2522", "#463d38", "#5f554e", "#786d64")), c)
    for tg in ("levha", "yele", "tas", "yaprak"):
        m = tag == tg
        if m.any():
            vv = v + .10 * np.sin(loc[:, 1 if tg != "levha" else 0] * 9) + (.12 * loc[:, 0] - .05 if tg in ("yele", "yaprak") else 0); c = w(m, G(L1, vv=vv), c)
            if tg == "yaprak": c = w(m & ((np.abs(loc[:, 1]) < .07) | (loc[:, 0] > .86)), G(L2), c)
            if tg == "tas": c = w(m & (N[:, 2] + 1.1 * (nz - .5) > .62), G(("#3c4a1e", "#5c702c", "#7b8f3e", "#9aab58")), c)
            if tg == "levha": c = w(m & (loc[:, 2] > .4), C(L1[0]), c)
    c = w(tag == "boynuz", G(("#584834", "#8d7a5c", "#b5a27e", "#d8c9a4") if AD != 'mikazuki' else L2, vv=v + .25 * (loc[:, 0] - .4 if AD == 'mikazuki' else 0)), c); c = w(tag == "ibik", G(L2), c)
    c = w(tag == "kulak", np.where((loc[:, 2] > .5)[:, None], mix(c, C("#a8685a"), .0 * x + .55), c), c); c = w(tag == "dil", G(("#6c2530", "#a24a50", "#c9706f"), (.4, .65)), c); bur = np.isin(tag, ["burun"]) & (y > BAS[1] + BLN * .93)
    for e, xo in BSL:
        bz = {'kawara': -.35, 'mikazuki': -.45, 'ishikata': -.3, 'konohagakure': -.2, 'futamata': -.25}[AD] * BK[1]; c = w(bur & (np.hypot((np.abs(x - xo) - BK[0] * .22) / .16, (z - BAS[2] - bz - .12) / .11) < BK[0] * .9), C("#241a18"), c)
        if AD in ('futamata', 'ishikata'): c = w(np.isin(tag, ["burun"]) & (y > BAS[1] + BLN * .98) & (z > BAS[2] + bz - .02) & (np.abs(x - xo) < BK[0] * .3), C("#2a1d1c"), c)
    # ortak isaret: sol omuzda kirik ay bicimli altin boya
    my, mz_ = y - s['on'] + .1, z - 6.1; r1 = np.hypot(my, mz_); r2 = np.hypot(my - .38, mz_ - .18); c = w((x < -.4) & (N[:, 0] < .1) & np.isin(tag, ["govde", "bacak", "boyun"]) & (r1 < 1.0) & (r2 > .78) & (np.abs(mz_ + .25 * my) > .09), G(("#8a5a12", "#c98f22", "#eab940", "#f8dc7a")), c)
    c = w(tag == "kapak", np.where((loc[:, 0] < .12)[:, None], C("#1c1412"), mix(c, C("#000000"), .0 * x + .25)), c)
    a, ex, ez = loc.T; iris = {'kawara': ("#7d8f2a", "#c3d24e"), 'mikazuki': ("#1c6f86", "#58bfd0"), 'ishikata': ("#b4701c", "#f0b648"), 'konohagakure': ("#a8321e", "#ee7442"), 'futamata': ("#2c7a52", "#78cf95")}[AD]
    ec = w(a > 1.05, C("#f2ead8"), mix(np.repeat(C(iris[0])[None], len(x), 0), C(iris[1]), np.clip(.5 - ez, 0, 1))); ec = w(np.abs(a - 1.05) < .10, C("#1a1210"), ec); ec = w(np.hypot(ex / .32, ez / (.62 if AD == 'futamata' else .34)) < 1, C("#120c0c"), ec); ec = w(np.hypot(ex + .28, ez - .32) < .16, C("#ffffff"), ec); c = w(tag == "eye", ec, c)
    M.obj.data.materials.append(mat_tex("M_" + AD, M.save_tex(AD + "_renk", c, os.path.join(d, "tex"))))


def build():
    reset(); d = outdir(AD); B = bones(); c = sculpt(); P, T = sculpt_to_mesh(c, .13, 7000); W, tags = skin_sculpt(c, P, T, B, soft=.3, it=8)
    M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts(); parcalar(Pp); M.add_parts(Pp); M.ic = np.zeros(len(M.P)); finish2(M, 2048, [(tuple(BAS + A(x, 1, 0)), 2.6, .7) for e, x in BSL[:1]], M.ic, tur=2)
    paint(M, d); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig); finalize(AD, M, rig, arm, d, None, {"olcek": OL, "yukseklik_m": s['boy'], "ozgun_tasarim": True})


build()
