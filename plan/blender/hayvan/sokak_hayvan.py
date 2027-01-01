"""Sokak hayvanları: ev kedisi (6 tüy rengi), sokak köpeği (dik kulak, kıvrık kuyruk; 5 renk), yük öküzü (boyunduruklu).
10 birim ~ omuz boyu; ön +Y. blender -b --python plan/blender/hayvan/sokak_hayvan.py -- kedi | kopek | okuz     Çıktı: _tmp/hayvan/<ad>/ -> godot/assets/chars/hayvan/<ad>/"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/hayvan'))
from ortak import *
from y_uv import finish2
AD = sys.argv[-1]; KEDI = AD != 'okuz'; KOP = AD == 'kopek'      # KEDI: küçük hayvan (kedi + köpek)
S_ = dict(
 kopek=dict(boy=.52, gov=[(-4.2, 6.6, 1.15, 1.3), (-3.0, 6.8, 1.55, 1.7), (-.4, 6.6, 1.6, 1.75), (1.9, 6.7, 1.65, 2.0), (3.1, 7.4, 1.25, 1.6)], boyun=(2.8, 7.9), bas=(4.5, 9.9), bl=2.5, bk=(1.75, 1.5), by=1.0, r=(.86, .46, .58), arka=-3.0, on=2.1, kr=.52, yur=(26, 2.5), kos=(15, 4.4), agir=.1),
 kedi=dict(boy=.30, gov=[(-4.1, 6.1, .95, 1.1), (-2.9, 6.35, 1.5, 1.6), (-.4, 6.05, 1.55, 1.6), (1.9, 6.3, 1.4, 1.6), (3.0, 6.9, 1.05, 1.3)], boyun=(2.7, 7.3), bas=(4.3, 9.1), bl=1.95, bk=(2.15, 1.82), by=.88, r=(.72, .36, .47), arka=-3.0, on=2.1, kr=.44, yur=(24, 2.5), kos=(14, 4.4), agir=.1),
 okuz=dict(boy=1.45, gov=[(-4.9, 6.5, 1.6, 1.6), (-3.2, 6.8, 2.35, 2.2), (-.3, 6.5, 2.75, 2.6), (2.0, 7.0, 2.45, 2.7), (3.7, 7.0, 1.7, 2.1)], boyun=(3.6, 7.2), bas=(6.2, 7.0), bl=2.7, bk=(1.25, 1.35), by=1.5, r=(1.12, .50, .72), arka=-3.4, on=2.3, kr=.24, yur=(38, 2.2), kos=(28, 2.6), agir=1.))
s = S_[AD]; H2 = False; XO = 0.; OL = s['boy'] / 10.
BAS = A(0, *s['bas']); BOY = A(0, *s['boyun']); BLN = s['bl']; BK = s['bk']; ZB = (-.34 if KEDI else -.42) * BK[1]; BW = (.42 if KOP else .36 if KEDI else .60) * BK[0]
BSL = [("", 0.)]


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
    g = s['gov'][0]; p = A(0, g[0] - .4, g[1] + .5)
    if KOP: return [p, p + A(0, -.7, 1.3), p + A(0, -.3, 2.6), p + A(0, .9, 3.0), p + A(0, 1.7, 2.2)]      # sırta kıvrık
    return [p, p + A(0, -1.5, .5), p + A(0, -2.7, 1.9), p + A(0, -3.0, 3.8), p + A(0, -2.3, 5.5)] if KEDI else [p, p + A(0, -.6, -1.5), p + A(0, -.75, -2.9), p + A(0, -.7, -4.0), p + A(0, -.6, -4.9)]


def sculpt():
    c = Sculpt(); g = s['gov']; SP = ["hips", "spine_01", "chest"]; H = BAS
    c.tube([(0, y, z) for y, z, a, b in g], [(a, b) for y, z, a, b in g], "govde", SP, k=.6, n=22)
    if not KEDI: c.ell((0, 2.3, 9.0), (1.3, 1.9, 1.0), "govde", ["chest"], k=.9); c.ell((0, 3.4, 5.2), (.55, 1.5, 1.4), "govde", ["chest"], k=.7)      # omuz hörgücü + gerdan
    nk = min(g[4][2], BK[0] * 1.15); c.tube([BOY + A(0, -.8, -.1), (BOY + H) / 2 + A(0, 0, .1), H], [(nk, nk * 1.2), (nk * .92, nk * 1.05), (BK[0] * .82, BK[1] * .82)], "boyun", ["neck_01", "chest"], k=.6)
    c.ell(H, (BK[0], BK[0] * 1.03, BK[1]), "kafa", ["head"], k=.45)
    if KOP:
        c.tube([H + A(0, .4, -.2), H + A(0, BLN * .62, ZB * .8), H + A(0, BLN, ZB)], [(BK[0] * .66, BK[1] * .56), (BK[0] * .46, BK[1] * .42), (BK[0] * .36, BK[1] * .32)], "burun", ["head"], k=.35)
        for S, w in sides(): c.ell(H + A(w * 1.05, .1, -.5), (.75, .85, .75), "kafa", ["head"], k=.4)
    elif KEDI:
        c.tube([H + A(0, .5, -.25), H + A(0, BLN * .75, ZB * .9), H + A(0, BLN * 1.16, ZB)], [(BK[0] * .62, BK[1] * .5), (BK[0] * .46, BK[1] * .36), (BK[0] * .27, BK[1] * .22)], "burun", ["head"], k=.3)
        for S, w in sides(): c.ell(H + A(w * .40, BLN * 1.02, ZB - .16), (.50, .50, .40), "burun", ["head"], k=.2); c.ell(H + A(w * 1.28, .40, -.55), (.85, 1.0, .80), "kafa", ["head"], k=.35)      # bıyık yastığı + yanak
    else:
        c.tube([H + A(0, .3, 0), H + A(0, BLN * .6, ZB * .7), H + A(0, BLN, ZB * 1.35)], [(BK[0] * .88, BK[1] * .8), (BK[0] * .68, BK[1] * .62), (BK[0] * .62, BK[1] * .5)], "burun", ["head"], k=.4)
        for S, w in sides(): c.ell(H + A(w * BK[0] * .62, .5 * BK[0], BK[1] * .42), (.4 * BK[0], .45 * BK[0], .3 * BK[1]), "kafa", ["head"], k=.3)
    for S, w in sides():
        for nm, y in (("f", s['on']), ("b", s['arka'])):
            a, b, ay = ["%s_%s.%s" % (t, nm, S) for t in ("ust", "alt", "ayak")]; x = w * s['by']; R = s['r']; kb = -.5 if nm == "f" else .7; ny = 0 if nm == "f" else -.35; bu = 1.25 if nm == "b" else 1.
            c.ell((x * .82, y + (.2 if nm == "b" else 0), 5.9), (R[0] * 1.05, R[0] * 1.35 * bu, R[0] * 1.5 * bu), "govde", [a, "chest" if nm == "f" else "hips"], k=.7)
            c.tube([(x, y, 5.6), (x * 1.04, y + kb * .6, 4.3), (x, y + kb, 3.2)], [R[0] * 1.02, (R[0] + R[1]) * .5, R[1] * 1.08], "bacak", [a], k=.4); c.tube([(x, y + kb, 3.2), (x, y + (kb + ny) * .5, 2.0), (x, y + ny, .85)], [R[1] * 1.05, R[1] * .9, R[1] * .95], "bacak", [b], k=.3)
            if KEDI: c.ell((x, y + ny + .3, .42), (R[2] * 1.08, R[2] * 1.5, .46), "ayak", [ay], k=.22)
            else: c.tube([(x, y + ny, 1.1), (x, y + ny + .06, .55), (x, y + ny + .14, .12)], [(.40, .42), (.50, .56), (.58, .68)], "ayak", [ay], k=.10, up=(0, 1, 0))
    K = KUY(); r = s['kr']; c.tube([K[0] + A(0, .8, 0)] + K, [(r * 1.25, r * 1.25)] + [(r * f, r * f) for f in ((.9, 1.15, 1.35, 1.2, .5) if KOP else (1.1, 1., .95, .85, .55) if KEDI else (1.2, .9, .75, .65, .6))], "kuyruk", ["tail_%d" % i for i in (1, 2, 3, 4)], k=.3, n=18, up=(1, 0, 0))
    return c


def konik(Pp, pts, rads, tag, b, ring=10, n=14, shape=None, up=(0, 0, 1)):
    P, T, l = tube_mesh(pts, rads, ring, n, up=up, shape=shape); Pp.add(P, T, tag, b, l)


def sirtz(y):
    g = np.array(s['gov']); g = g[np.argsort(g[:, 0])]; return np.interp(y, g[:, 0], g[:, 1] + g[:, 3]), np.interp(y, g[:, 0], g[:, 2])


def kem(y): return "chest" if y > 1 else ("spine_01" if y > -.4 else "hips")

def halka(Pp, o, eksen, rx, rz, kal, tag, b, n=26):      # ip halkası
    e = unit(A(*eksen)); u = A(1, 0, 0); v = unit(np.cross(e, u)); konik(Pp, [A(*o) + u * rx * math.cos(q) + v * rz * math.sin(q) for q in np.linspace(0, math.tau, n + 1)], [kal] * (n + 1), tag, b, n, 7, None, tuple(e))


def parcalar(Pp):
    H = BAS; hb = "head"; rg = np.random.default_rng(5)
    konik(Pp, [H + A(0, .3, -BK[1] * .55), H + A(0, BLN * .6, ZB - BK[1] * .38), H + A(0, BLN * (1.02 if KEDI else .95), ZB * (1 if KEDI else 1.3) - BK[1] * .34)], [(BK[0] * .5, BK[1] * .22), (BW * .95, BK[1] * .18), (BW * .6, BK[1] * .12)], "cene", "jaw", 14, 12)
    konik(Pp, [H + A(0, .4, -BK[1] * .46), H + A(0, BLN * .9, ZB - BK[1] * .24)], [(BK[0] * .3, .06), (BW * .4, .05)], "dil", "jaw", 8, 6)
    for S, w in sides():
        if KOP: ey = H + A(w * .86, 1.10, .22); lk = unit(A(w * .62, .8, .06)); er = .36
        elif KEDI: ey = H + A(w * .98, 1.52, .10); lk = unit(A(w * .46, .9, .06)); er = .60
        else: ey = H + A(w * BK[0] * .80, .62 * BK[0], BK[1] * .36); lk = unit(A(w * .85, .5, .05)); er = .30
        eye_part(Pp, ey, er, lk, hb); lid_part(Pp, ey, er, lk, hb, "kapak", a0=.38 if KEDI else .5)
        ek = "ear." + S
        if KOP: P, T, l = blade(1.65, .85, 8, .06, .6, .28, lambda u: max(.01, (1 - u) ** .7 * (1 + .3 * u))); Pp.add(place(P, H + A(w * .98, -.25, .92), A(w * .26, .06, 1), A(w * .35, 1, .1)), T, "kulak", ek, l)
        elif KEDI: P, T, l = blade(2.15, 1.05, 8, .04, .55, .16, lambda u: max(.01, (1 - u) ** .85 * (1 + .25 * u))); Pp.add(place(P, H + A(w * 1.12, -.10, 1.05), A(w * .26, -.06, 1), A(w * .30, 1, .05)), T, "kulak", ek, l)
        else: P, T, l = blade(1.7, .62, 6, .1, .5, .12); Pp.add(place(P, H + A(w * BK[0] * .8, -.45, BK[1] * .55), A(w * 1, -.3, -.12), A(0, 1, .2)), T, "kulak", ek, l); konik(Pp, [H + A(w * .55, -.35, 1.05), H + A(w * 1.5, -.35, 1.35), H + A(w * 2.35, .05, 2.0), H + A(w * 2.55, .5, 3.1)], [.36, .32, .22, .03], "boynuz", hb, 12, 18, lambda u, a: 1 + .06 * math.sin(u * 46) * (u < .5))
        if KEDI and not KOP:
            for i in range(3): konik(Pp, [H + A(w * .75, BLN * 1.05, ZB - .1 - .14 * i), H + A(w * 1.9, BLN * .98, ZB + .02 - .28 * i), H + A(w * 2.9, BLN * .72, ZB - .02 - .5 * i)], [.022, .018, .006], "biyik", hb, 6, 4)
    if KOP: konik(Pp, [H + A(0, BLN * 1.02, ZB + .30), H + A(0, BLN * 1.16, ZB + .26), H + A(0, BLN * 1.22, ZB + .10)], [(.36, .24), (.34, .24), (.05, .05)], "burunucu", hb, 6, 10); halka(Pp, (0, 3.45, 8.55), (0, .75, .66), 1.42, 1.62, .13, "tasma", "neck_01"); return
    if KEDI: konik(Pp, [H + A(0, BLN * 1.12, ZB + .20), H + A(0, BLN * 1.30, ZB + .15), H + A(0, BLN * 1.36, ZB + .02)], [(.24, .15), (.21, .14), (.04, .04)], "burunucu", hb, 6, 10); return
    K = KUY()
    for i in range(12): a = i * math.tau / 12; P, T, l = blade(1.4, .24, 4, .1, .2, .05); Pp.add(place(P, K[4] + A(0, 0, .3), A(math.cos(a) * .3, math.sin(a) * .3, -1), A(math.cos(a), math.sin(a), .1)), T, "yele", "tail_4", l)
    for i in range(26): P, T, l = blade(rg.uniform(.7, 1.1), .26, 4, .1, .3, .05); a = rg.uniform(-1.2, 1.2); Pp.add(place(P, H + A(math.sin(a) * .62, .1 + .3 * math.cos(a), 1.12 + .15 * rg.random()), A(math.sin(a) * .7, 1, -.25), A(0, .2, 1)), T, "yele", hb, l)
    # boyunduruk: omuz önünde kavisli kalas, iki yan çubuk, boyun ipi; burun yuları
    konik(Pp, [A(-2.7, 3.35, 9.35), A(-1.5, 3.35, 9.75), A(0, 3.35, 9.5), A(1.5, 3.35, 9.75), A(2.7, 3.35, 9.35)], [.30, .34, .36, .34, .30], "tahta", "chest", 16, 10, None, (0, 1, 0))
    for w in (-1, 1): konik(Pp, [A(w * 1.95, 3.35, 9.75), A(w * 2.0, 3.4, 7.2), A(w * 1.7, 3.5, 5.6)], [.13, .13, .11], "tahta", "chest", 8, 8, None, (0, 1, 0)); konik(Pp, [A(w * 2.6, 3.3, 9.3), A(w * 2.95, .4, 8.2), A(w * 2.9, -3.6, 7.0)], [.09, .09, .09], "ip", "chest" if w < 0 else "chest", 8, 7)
    konik(Pp, [A(-1.7, 3.5, 5.7), A(-.9, 3.6, 5.0), A(0, 3.6, 4.8), A(.9, 3.6, 5.0), A(1.7, 3.5, 5.7)], [.12] * 5, "ip", "chest", 12, 7)
    halka(Pp, H + A(0, BLN * .72, ZB * .95), (0, 1, -.25), BK[0] * .80, BK[1] * .74, .075, "ip", hb); halka(Pp, H + A(0, -.1, .0), (0, 1, .1), BK[0] * 1.06, BK[1] * 1.05, .07, "ip", hb)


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
    pose = pose_fn(rig); Sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * k * t + ph); ag = s['agir']; E = lambda *L: list(L); Z = E((0, 0), (1, 0)); T0 = dict(tz=16 if KEDI else 9, th=math.pi)
    idle = lambda f: dict(T0, br=Sn(f / 120, 2), hz=.05 * Sn(f / 120, 2), np=(2 if KEDI else 3) * Sn(f / 120, 2, -.6), hyaw=(16 if KEDI else 7) * Sn(f / 120), kul=max(0, Sn(f / 120, 6)) * 14 * (f % 60 < 22), jaw=0 if KEDI else 4 * max(0, Sn(f / 120, 4)))
    rig.clip("idle", 120, lambda f: pose(idle(f), f / FPS), True)
    for nm, (n, a), st, kos in (("walk", s['yur'], .64, 0), ("run", s['kos'], .36, 1)):
        of = ({"fR": .0, "fL": .14, "bR": .52, "bL": .66} if KEDI else {"fR": .0, "bL": .10, "fL": .5, "bR": .60}) if kos else {"fR": .25, "fL": .75, "bR": .0, "bL": .5}; a = a * (1. if not kos else .72)
        def yur(f, n=n, a=a, st=st, kos=kos, of=of):
            t = f / n; o = dict(hz=(.10 if not kos else .42) * Sn(t, 2 if not kos or ag > .5 else 1, .6) - (.12 if not kos else .25), pitch=(0 if not kos else 4.5 * Sn(t, 1, 1.)), roll=(1.8 * Sn(t) if not kos else 0), np=(3 if not kos else 5) * Sn(t, 2 if not kos else 1, .9) - (0 if KEDI else 6), bend=(0 if not kos else -5 * Sn(t)), tz=9, th=2 * math.pi * FPS / n, kul=0 if not kos else -10, tx=0 if not kos or not KEDI else -16)
            for k in of: dy, dz, pt, _ = gait_foot(t, of[k], st, a, .8 if not kos else 1.3); o["f" + k] = (0, dy, dz, pt)
            return pose(o, f / FPS)
        sp = 2 * a / (st * n / 30); rig.clip(nm, n, yur, True, speed=sp); slip_test(rig, nm, ["ayak_f.R", "ayak_f.L", "ayak_b.R", "ayak_b.L"], sp, st, [of["fR"], of["fL"], of["bR"], of["bL"]], n)
    if KOP:      # yeri koklar + sevinçten zıplar (kuyruk çılgın)
        rig.clip("kokla", 60, lambda f: pose(dict(T0, np=-46 + 4 * Sn(f / 60, 4), hp=-16, hyaw=14 * Sn(f / 60), hz=-.3, bend=-5, tz=14, th=2 * math.pi), f / FPS), True)
        rig.clip("sev", 40, lambda f: pose(dict(hz=.1 + .35 * abs(Sn(f / 40, 1)), pitch=6 + 6 * Sn(f / 40, 2), roll=5 * Sn(f / 40), yaw=5 * Sn(f / 40, 1, 1.), np=6 + 6 * Sn(f / 40, 2, 1.), hr=8 * Sn(f / 40), jaw=14, tz=34, th=2 * math.pi * 3, ffR=(0, .2, .5 + .5 * Sn(f / 40, 2), 10), ffL=(0, .2, .5 - .5 * Sn(f / 40, 2), 10), kul=-14), f / FPS), True)
    if not KEDI:      # otlar: baş yere iner, ağız çiğner
        ot = lambda f: dict(T0, br=Sn(f / 120, 2), np=-34 + 3 * Sn(f / 120, 2), hp=-14, hyaw=8 * Sn(f / 120), jaw=6 + 6 * Sn(f / 120, 5), hz=-.15)
        rig.clip("otla", 120, lambda f: pose(ot(f), f / FPS), True); return
    # oturur: arka alçalır, göğüs dik; ön ayaklar yerinde, arka ayaklar gövdenin altına gelir
    ot = dict(hz=-2.05, hy=-.35, pitch=30, np=-14, hp=-12, fbR=(.25, 1.5, 0, 0), fbL=(-.25, 1.5, 0, 0), ffR=(0, -.55, 0, 0), ffL=(0, -.55, 0, 0), tx=30)
    rig.clip("otur", 120, lambda f: pose(dict(ot, br=Sn(f / 120, 2), hyaw=22 * Sn(f / 120), hr=6 * Sn(f / 120, 2, 1.), kul=max(0, Sn(f / 120, 6)) * 14 * (f % 60 < 22), tz=14, th=math.pi), f / FPS), True)
    def yala(f):      # oturur, sağ ön patisini yalar
        k = .5 + .5 * Sn(f / 60, 2); return pose(dict(ot, br=Sn(f / 60, 1), np=-26 + 7 * k, hp=-20 + 6 * k, hyaw=-10, jaw=7 * k, ffR=(-.35, .9, 3.3 + .3 * k, -50), tz=6, th=2 * math.pi), f / FPS)
    if not KOP: rig.clip("yala", 60, yala, True)
    yat = dict(hz=-4.45, np=-30, hp=-8, ffR=(-.25, 1.5, 0, 0), ffL=(.25, 1.5, 0, 0), fbR=(.35, 1.4, 0, 0), fbL=(-.35, 1.4, 0, 0), tx=-24)
    rig.clip("uyu", 120, lambda f: pose(dict(yat, br=1.8 * Sn(f / 120, 2), hr=8, tz=4, th=math.pi, kul=max(0, Sn(f / 120, 3)) * 10 * (f % 80 < 14)), f / FPS), True)
    # sevilir: sırtını kabartır, başını ele sürter, kuyruk dik
    if not KOP: rig.clip("sev", 90, lambda f: pose(dict(hz=.25 + .12 * Sn(f / 90, 3), bend=-9 + 3 * Sn(f / 90, 3), np=9 + 5 * Sn(f / 90, 2), hr=16 * Sn(f / 90, 2, .7), hyaw=10 * Sn(f / 90), tx=14, tz=8, th=2 * math.pi * 30 / 45, roll=3 * Sn(f / 90, 2)), f / FPS), True)
    rig.keyed(pose, "atla", 24, dict(hz=E((0, 0), (6, -1.6), (11, 1.6), (17, .6), (20, -.9), (24, 0)), pitch=E((0, 0), (6, 8), (11, 14), (18, -10), (24, 0)), np=E((0, 0), (8, 8), (18, -6), (24, 0))), 8, base=lambda f: {})


KURK = dict(sari=(("#8a3f16", "#c8702a", "#e29446", "#f2b872"), ("#c9b8a0", "#eadcc4", "#f6ecda", "#fffaf0"), ("#6e2d0e", "#a24e1a", "#bb6526", "#cf7c38"), 1), gri=(("#3a3d44", "#676c76", "#868c97", "#a7adb7"), ("#a5a8ae", "#cfd2d6", "#e4e6e9", "#f5f6f7"), ("#23252b", "#3f434c", "#525761", "#666c77"), 1),
    siyah=(("#101014", "#212128", "#31313b", "#464653"), ("#a9a6a6", "#dcd8d6", "#eeebe8", "#fbfaf8"), ("#101014", "#212128", "#31313b", "#464653"), 3), kaliko=(("#a59c90", "#ddd4c6", "#efe8dc", "#fcf9f2"), ("#a59c90", "#ddd4c6", "#efe8dc", "#fcf9f2"), ("#8a3f16", "#c8702a", "#e29446", "#f2b872"), 2),
    beyaz=(("#9a979b", "#d5d2d3", "#eae8e7", "#fbfaf9"), ("#9a979b", "#d5d2d3", "#eae8e7", "#fbfaf9"), ("#9a979b", "#d5d2d3", "#eae8e7", "#fbfaf9"), 0), kahve=(("#4a2f1e", "#7a5236", "#97694a", "#b58764"), ("#b8a388", "#ddccb2", "#ebdfca", "#f8f1e3"), ("#2e1c11", "#4e3321", "#64442e", "#7b573c"), 1))
KOPR = dict(kizil=("#7a3512", "#b9622a", "#d2803f", "#e8a263"), krem=("#7d5c36", "#b58d5a", "#cba674", "#e0c298"), karabas=("#121114", "#242226", "#343138", "#4a4650"), boz=("#35363c", "#5d6068", "#7a7e87", "#9a9fa9"), kahve=("#3a2114", "#643e27", "#805336", "#a0704c")); TASMA = dict(kizil=0, krem=("#5a1418", "#9c2326", "#c23a34"), karabas=("#7a5a18", "#b98c2e", "#d8b04c"), boz=0, kahve=("#1c3a5a", "#2f5f8e", "#4a80b2"))
GOZ = dict(sari=("#a8761a", "#f0c640"), gri=("#4e8a2e", "#a8d860"), siyah=("#b08a18", "#f6dc50"), kaliko=("#3f8a50", "#90d890"), beyaz=("#2c6ca8", "#7cc4f0"), kahve=("#a8761a", "#f0c640"))


def paint(M, d, renk):
    t = M.t; P, N, loc, tag = t["P"], t["N"], t["loc"], t["tag"]; x, y, z = P.T; v = light_val(t, .07, .8); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c); TH = (.40, .60, .90); G = lambda a, th=TH, sf=.03, vv=None: tones(v if vv is None else vv, [C(h) for h in a], th, sf)
    nz = fbm(P, 1.1, 3, 4); ns = fbm(P * (1, 1, .35), 3., 2, 9); bel = -N[:, 2] + .5 * (ns - .5); go = np.isin(tag, ["govde", "boyun"]); bc = np.isin(tag, ["bacak", "ayak"]); kf = np.isin(tag, ["kafa", "burun", "cene"])
    if KOP:
        c = G(KOPR[renk]); K2 = ("#a89884", "#ddd0bd", "#efe6d8", "#fdf9f1"); c = w(go & (N[:, 2] > .55) & (np.abs(x) < 1.1 + .3 * ns), G(KOPR[renk], vv=v - .16), c)
        ak = (go & (bel > .3) & (z > 2.5)) | (np.isin(tag, ["burun", "cene"]) & (z < BAS[2] + ZB + .28)) | ((tag == "kafa") & (z < BAS[2] - .30 + .3 * ns) & (y > BAS[1] - .3)) | (go & (y > 2.3) & (np.abs(x) < 1.0 + .3 * ns) & (z < 8.3) & (N[:, 1] > .05)) | (bc & (z < 1.7 + .5 * ns)) | ((tag == "kuyruk") & (N[:, 2] < -.1 + .3 * ns) & (y > KUY()[0][1] - .1)); c = w(ak, G(K2), c)
        kas = (tag == "kafa") & (np.hypot((np.abs(x) - .55) / .34, (z - BAS[2] - .82) / .2) < 1) & (y > BAS[1] + .5); c = w(kas, G(K2 if renk != "karabas" else ("#8a4a1c", "#c27a34", "#d8954c", "#eab271")), c)
        if renk == "karabas": c = w(ak & (bc | np.isin(tag, ["burun"])) & (ns > .1), G(("#8a4a1c", "#b8743a", "#d09556", "#e4b27a")), c)
        c = w((tag == "ayak") & (z < .16), C("#2c2422"), c); c = w(tag == "burunucu", G(("#0e0c0d", "#1e1b1d", "#2f2b2e", "#565058")), c); agiz = np.abs(z - (BAS[2] + ZB - .30 - .06 * (y - BAS[1]))) < .06; c = w((tag == "burun") & agiz & (y > BAS[1] + 1.0), C("#241816"), c)
        c = w((tag == "kulak") & (loc[:, 2] > .5) & (np.abs(loc[:, 1]) < .7), mix(c, C("#d8b0a0"), .0 * x + .6), c); tr = TASMA[renk]; c = w(tag == "tasma", G(tr or ("#241a14", "#3c2c20", "#574230"), (.35, .7), .03), c); G1 = ("#2a160c", "#5e3518")
    elif KEDI:
        K1, K2, K3, ds = KURK[renk]; c = G(K1)
        if ds == 1:      # tekir: gövde çizgileri, alında M, bacak / kuyruk halkaları
            m = go & (np.sin(y * 3.4 + 1.6 * nz + .5 * z) > .42) & (z > 4.9 + .6 * ns); m |= bc & (np.sin(z * 4.6 + nz) > .5) & (z > 1.0); KU = KUY(); m |= (tag == "kuyruk") & (np.sin((np.abs(y - KU[0][1]) + z) * 2.6) > .35); m |= (tag == "kafa") & (z > BAS[2] + .55) & (np.sin(np.abs(x) * 6.2 + .4) > .25); m |= (tag == "kafa") & (np.abs(x) > 1.0) & (np.sin(z * 6.5 + y) > .45) & (y > BAS[1] - .2); c = w(m, G(K3), c)
        if ds == 2: n2 = fbm(P, .42, 2, 11); c = w((n2 > .56) & ~bc, G(K3), c); c = w((n2 < .42) & ~bc & (z > 5.2), G(("#141216", "#2a262b", "#3b363d", "#544d57")), c)
        ak = (go & (bel > .35) & (z > 2.5)) | ((tag == "burun") & (z < BAS[2] - .15)) | (tag == "cene") | (go & (y > 2.4) & (np.abs(x) < .85 + .3 * ns) & (z < 7.6) & (N[:, 1] > .1)); c = w(ak, G(K2), c)
        if ds in (2, 3): c = w((tag == "ayak") | (bc & (z < 1.6 + .4 * ns)), G(K2), c)
        c = w((tag == "ayak") & (z < .16), C("#c98a86"), c); c = w(tag == "burunucu", G(("#8a4a4c", "#c97a7a", "#e09a98", "#f0b8b4")), c); c = w(tag == "biyik", C("#f4f0ea"), c)
        c = w((tag == "burun") & (np.abs(x) < .05) & (z < BAS[2] + ZB - .02) & (y > BAS[1] + 1.6), C("#4a2a28"), c); agiz = np.abs(z - (BAS[2] + ZB - .42 + .30 * np.abs(x))) < .055; c = w((tag == "burun") & agiz & (y > BAS[1] + 1.4) & (np.abs(x) < .80), C("#4a2a28"), c)
        c = w((tag == "kulak") & (loc[:, 2] > .5), mix(c, C("#e0a09a"), .0 * x + .7), c); G1 = GOZ[renk]
    else:
        c = G(("#2c1c12", "#513524", "#684731", "#835f45")); c = w((bel > .4) & (z > 2.5), G(("#5c4837", "#86705b", "#a08a73", "#bda88f")), c); c = w((tag == "burun") & (y > BAS[1] + BLN * .78), G(("#9a8a7c", "#cbbcab", "#ded2c2", "#efe6d8")), c); c = w((tag == "burun") & (y > BAS[1] + BLN * 1.02), G(("#241a18", "#3b2d2a", "#50403b", "#6a5750")), c)
        c = w(bc & (z < 2.6 + .5 * ns), G(("#2a1b13", "#4a3324", "#5e4431", "#76583f")), c); c = w((tag == "ayak") & (z < .95), G(("#1f1a17", "#35302c", "#4a433d", "#625a52")), c); c = w(go & (np.abs(x) < .5 + .2 * ns) & (N[:, 2] > .6), G(("#2e1d13", "#533826", "#694934", "#805d45")), c)
        c = w(tag == "boynuz", G(("#5a4a36", "#94805f", "#bfa983", "#e2d2ae"), vv=v + .3 * (.5 - loc[:, 0])), c); c = w((tag == "boynuz") & (loc[:, 0] > .84), C("#2c241c"), c); c = w(tag == "yele", G(("#1f130c", "#38241a", "#4d3426", "#654836"), vv=v + .1 * np.sin(loc[:, 1] * 9)), c)
        lif = .10 * np.sin(x * 22 + 3 * nz) if True else 0; c = w(tag == "tahta", G(("#3a2414", "#6e482b", "#8d6240", "#ad8058"), vv=v + lif), c); c = w(tag == "ip", G(("#6a5330", "#a88a56", "#c9ad78", "#e5cf9f"), vv=v + .16 * np.sin((x + y + z) * 26)), c); G1 = ("#2e1a10", "#6a4028")
    c = w(tag == "dil", G(("#6c2530", "#a24a50", "#c9706f"), (.4, .65)), c); c = w(tag == "kapak", np.where((loc[:, 0] < .16)[:, None], C("#1c1412"), mix(c, C("#000000"), .0 * x + .12)), c)
    a, ex, ez = loc.T; ec = mix(np.repeat(C(G1[0])[None], len(x), 0), C(G1[1]), np.clip(.5 - ez, 0, 1)); ec = w(np.abs(a - 1.12) < .12, C("#1a1210"), ec)
    ec = w(np.hypot(ex / (.55 if KOP else .17 if KEDI else .5), ez / (.55 if KOP else .62 if KEDI else .4)) < 1, C("#120c0c"), ec); ec = w(np.hypot(ex + .28, ez - .34) < .17, C("#ffffff"), ec); c = w(tag == "eye", ec, c)
    return M.save_tex("%s_%s" % (AD, renk), c, os.path.join(d, "tex"))


def build():
    reset(); d = outdir(AD); B = bones(); c = sculpt(); P, T = sculpt_to_mesh(c, .15 if KEDI else .15, 2600 if KEDI else 3800); W, tags = skin_sculpt(c, P, T, B, soft=.3, it=8)
    M = Model(AD, B); M.add(P, T, W, tags); Pp = Parts(); parcalar(Pp); M.add_parts(Pp); M.ic = np.zeros(len(M.P)); finish2(M, 1024, [(tuple(BAS + A(0, 1, 0)), 2.6, .7)], M.ic, tur=2)
    T_ = [paint(M, d, r) for r in (KOPR if KOP else KURK if KEDI else ('kahve',))]; M.obj.data.materials.append(mat_tex("M_" + AD, T_[0])); arm = build_arm(AD + "_rig", B); M.Wn = bind(M.obj, arm, M.W, M.bn); rig = Rig(arm, B); hareket(rig); finalize(AD, M, rig, arm, d, None, {"olcek": OL, "yukseklik_m": s['boy'], "ozgun_tasarim": True})


build()
