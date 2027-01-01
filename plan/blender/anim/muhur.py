"""El mühürleri (2026-12-25 kullanıcı: "eller iç içe geçiyor, parmaklarla ne yaptığı belli değil"): 12 mühür + klon haçı + tek el mührü.
Kaynak: refs/muhur/Hand.png (serinin resmi mühür tablosu, karşıdan görünüş) + kullanıcının videosu (dirsek yanda, el göğsün bir karış önünde).
Her el: bilek yeri (göğüs önündeki merkeze göre, m), parmak yönü d, avuç yönü n; parmaklar [kök, orta, uç bükülme, yana açılma] derece;
başparmak üç boğumun yönü el çerçevesinde (d, başparmak yanı s, avuç n). Ölçü: iki elin birbirine girme derinliği (mm).
Kullanım: blender -b --python muhur.py -- [ad,...] [--export]      X = ninjanın sağı, Y = önü, Z = yukarı"""
import bpy, sys, os, math, json
from mathutils import Quaternion, Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loco
V = Vector; rad = math.radians
ROOT = loco.ROOT; OUT = os.path.join(ROOT, "_tmp", "muhur")
B = "J_Bip_%s_%s"
PAR = ["Index", "Middle", "Ring", "Little"]
MERKEZ = V((0.0, 0.285, 1.335))       # ellerin buluştuğu yer (gövdeden bir karış önde, göğüs üstü)
DUZ = [4, 3, 2, 0]; YUM = [82, 92, 50, 0]
BD = [(.62, .78, .0), (.8, .6, .0), (.9, .43, .0)]          # başparmak yana açık
BY = [(.75, .62, .22), (.97, .2, .1), (1, .05, .05)]        # başparmak işaret parmağına yatık, düz
BI = [(.62, .45, .64), (.55, -.35, .75), (.25, -.9, .35)]   # başparmak yumruğun üstünde
BU = [(.35, .92, .1), (.2, .98, .0), (.15, .99, .0)]        # başparmak dik
def ay(h):   # sağ el tarifini sola aynala
    f = lambda v: V((-v[0], v[1], v[2])); return dict(h, W=f(h["W"]), d=f(h["d"]), n=f(h["n"]))
def el(W, d, n, p, b, dir=None): return dict(W=V(W), d=V(d), n=V(n), p=p, b=b, dir=dir)
M = {}
# değme çiftleri: (el, parmak, boğum, el, parmak, boğum): yüzeyler tam değsin; boğum 1-3, "Palm" 1-4 (işaret..serçe tarağı)
D2 = [2, 3, 2, 0]
BP = [(.75, .15, .65), (.60, -.75, .28), (.25, -.95, -.15)]     # başparmak kapalı yüzük parmağının üstünde (iki parmak dikken)
BK = [(.80, .45, .40), (.97, .15, .20), (1, .02, .06)]         # başparmak ele bitişik dik
BS = [(.72, .20, .66), (.70, -.60, .35), (.30, -.92, .05)]     # başparmak işaretin yanından yumruğa sarılı
# Tora: işaret + orta dik ve bitişik, yüzük + serçe kenetli, başparmaklar dik
_ = el((.034, -.005, -.082), (-.17, 0, 1), (-1, .0, -.17), [[0, 3, 2, 1], [0, 3, 2, 0], [54, 70, 28, -6], [54, 70, 28, -14]], BK)
M["Tora"] = dict(R=_, L=dict(ay(_), W=V((-.034, .006, -.082))), ez=.0045, t=[("R", "Index", 3, "L", "Index", 3), ("R", "Middle", 3, "L", "Middle", 3), ("R", "Index", 2, "L", "Index", 2), ("R", "Thumb", 3, "L", "Thumb", 3)])
_ = el((.034, -.004, -.066), (-.10, 0, 1), (-1, 0, -.10), [[46, 66, 26, 12], [48, 66, 26, 4], [50, 66, 26, -5], [52, 66, 26, -14]], BK)
M["Mi"] = dict(R=_, L=dict(ay(_), W=V((-.034, .006, -.066))), ez=.0025, t=[("R", "Thumb", 3, "L", "Thumb", 3), ("R", "Palm", 4, "L", "Palm", 4)])
_ = el((.036, -.055, .000), (-.12, 1, 0), (-1, -.12, 0), [[50, 68, 26, 10], [50, 68, 26, 0], [50, 68, 26, -8], [6, 8, 6, -46]], [(.40, .80, .42), (.10, .90, .40), (.0, .97, .25)])
M["Tatsu"] = dict(R=_, L=dict(ay(_), W=V((-.036, -.055, .009))), ez=.0035, t=[("R", "Thumb", 3, "L", "Thumb", 3), ("R", "Little", 3, "L", "Little", 3)])
M["Ne"] = dict(ez=-.003, L=el((-.020, .010, -.108), (.06, 0, 1), (1, 0, -.06), [D2, D2, YUM, YUM], BP),
               R=el((.056, -.046, .012), (-.38, .92, .10), (-.92, -.38, 0), [[48, 62, 35, 0], [52, 64, 36, 0], [55, 66, 36, 0], [58, 68, 36, 0]], [(.60, .62, .50), (.75, .25, .60), (.85, -.10, .50)]),
               t=[("L", "Index", 2, "R", "Palm", 2), ("L", "Middle", 2, "R", "Middle", 2), ("L", "Thumb", 3, "L", "Ring", 2), ("R", "Thumb", 3, "R", "Index", 2)])
M["Ushi"] = dict(R=el((.112, .026, .006), (-1, .02, .0), (0, -1, 0), [[4, 4, 2, 5], [4, 4, 2, 1], [6, 6, 4, -3], [58, 62, 30, -6]], BK),
                 L=el((-.020, -.032, -.064), (.02, .02, 1), (.98, .12, 0), [D2, [66, 84, 42, 0], [68, 84, 42, 0], [70, 84, 42, 0]], BP),
                 t=[("L", "Palm", 4, "R", "Middle", 2), ("L", "Thumb", 3, "L", "Middle", 2)])
M["U"] = dict(R=el((.090, .012, .034), (-1, .05, .0), (.0, -.92, -.38), [[42, 52, 25, 2], [44, 54, 26, 0], [46, 56, 28, -2], [6, 6, 4, -10]], [(.4, .9, .1), (.25, .95, -.1), (.2, .97, -.1)]),
              L=el((-.090, .012, -.040), (1, .05, .0), (.0, -.96, .28), [D2, YUM, YUM, YUM], BP), t=[("R", "Little", 2, "L", "Index", 2), ("L", "Thumb", 3, "L", "Middle", 2)])
# Uma: orta boğumlar uç uca, işaretler üçgen
_ = el((.116, .004, -.040), (-.92, .02, .38), (.0, -1, 0), [[0, 4, 3, 34], [12, 104, 55, 0], [14, 104, 55, 0], [16, 104, 55, 0]], [(.78, .52, .34), (.95, .20, .22), (.95, .05, .30)])
M["Uma"] = dict(R=_, L=ay(_), t=[("R", "Index", 3, "L", "Index", 3), ("R", "Middle", 1, "L", "Middle", 1), ("R", "Middle", 1, "L", "Middle", 1)])
M["Hitsuji"] = dict(R=el((.018, .014, -.112), (-.03, .02, 1), (-.98, -.16, -.03), [D2, D2, YUM, YUM], BP),   # sol, sağın yumruğunun hemen üstünde: iki çift parmak yan yana dik
                    ez=-.002, L=el((-.030, .000, -.066), (.08, .02, 1), (.98, .16, -.08), [D2, D2, YUM, YUM], [(.66, .52, .54), (.84, .10, .50), (.75, -.45, .45)]),
                    t=[("R", "Index", 3, "L", "Index", 2), ("R", "Middle", 3, "L", "Middle", 2), ("R", "Thumb", 3, "R", "Ring", 2)])
M["Saru"] = dict(R=el((.078, .008, .017), (-1, .10, .0), (.0, -.34, -.94), [D2, D2, D2, D2], [(.6, .75, .28), (.75, .45, .48), (.85, .1, .5)]),
                 ez=-.004, L=el((-.078, -.002, -.017), (1, .10, .0), (.0, .34, .94), [D2, D2, D2, D2], [(.6, .75, .28), (.75, .45, .48), (.85, .1, .5)]), t=[("R", "Palm", 2, "L", "Middle", 1), ("L", "Palm", 2, "R", "Middle", 1)])
_ = el((.082, -.010, -.092), (-.50, .06, .86), (-.86, -.05, -.50), [[2, 3, 2, 2], [2, 3, 2, 0], [58, 82, 40, 0], [62, 84, 40, 0]], [(.70, .55, .45), (.80, .10, .60), (.80, -.05, .60)])
M["Tori"] = dict(R=_, L=ay(_), t=[("R", "Index", 3, "L", "Index", 3), ("R", "Middle", 3, "L", "Middle", 3), ("R", "Ring", 2, "L", "Ring", 2), ("R", "Thumb", 3, "L", "Thumb", 3)])
M["Inu"] = dict(R=el((.082, .004, -.030), (-1, .06, .02), (.0, -.5, -.87), [YUM, YUM, YUM, YUM], BS),
                L=el((-.082, .004, .014), (1, .10, -.02), (.0, -.05, -1), [DUZ, DUZ, DUZ, DUZ], BK), t=[("L", "Palm", 2, "R", "Palm", 2), ("L", "Middle", 1, "R", "Palm", 2), ("R", "Thumb", 3, "R", "Middle", 2)])
_ = el((.044, -.004, .078), (.02, .06, -1), (-.40, -.91, -.06), [[22, 100, 55, 0], [24, 100, 55, 0], [26, 100, 55, 0], [28, 100, 55, 0]], [(.80, .55, .20), (.97, .18, .10), (1, .05, .05)])
M["I"] = dict(R=_, L=ay(_), t=[("R", "Thumb", 3, "L", "Thumb", 3), ("R", "Thumb", 2, "L", "Thumb", 2)])
M["Bunshin"] = dict(R=el((.012, .000, -.105), (.0, .02, 1), (-.62, -.78, .0), [D2, D2, YUM, YUM], BP),
                    L=el((-.112, .026, .012), (1, .02, .02), (.0, -1, 0), [D2, D2, YUM, YUM], BP),
                    t=[("L", "Middle", 2, "R", "Middle", 2), ("L", "Index", 2, "R", "Index", 2), ("R", "Thumb", 3, "R", "Ring", 2), ("L", "Thumb", 3, "L", "Ring", 2)])
M["Tairitsu"] = dict(R=el((.030, .020, .02), (-.06, .05, 1), (-.80, -.60, .0), [D2, D2, YUM, YUM], BP), L=None, t=[("R", "Thumb", 3, "R", "Ring", 2)])


# ---------------------------------------------------------------- çözücü: iki el birbirine yalnız DEĞER
import numpy as np
class Coz:
    """Eller kapsül (gerçek modelden ölçülen kalınlık); tasarıma en yakın, girmeyen, istenen yerde değen poz (Levenberg-Marquardt).
    El çerçevesi: d parmak yönü, s başparmak yanı, n avuç; iki el bu çerçevede aynıdır."""
    def __init__(s, b, govde):
        s.b = b; h = b.h; s.of = {}; s.r = {}; s.uc = {}; s.palm = {}
        S = "R"; H = h[B % (S, "Hand")]; Q = np.array([[1, 0, 0], [0, 1, 0], [0, 0, -1]], float)   # satırlar d, s, n (sağ el)
        yer = lambda n: Q @ np.array(h[B % (S, n)] - H)
        ad = {g.index: g.name for g in govde.vertex_groups}; gr = {}
        for v in govde.data.vertices:
            if v.groups:
                g = ad[max(v.groups, key=lambda x: x.weight).group]
                if g.startswith("J_Bip_R_"): gr.setdefault(g[8:], []).append(Q @ np.array(govde.matrix_world @ v.co - H))
        gr = {k: np.array(v) for k, v in gr.items()}
        for f in PAR + ["Thumb"]:
            p = [yer(f + str(i)) for i in (1, 2, 3)]; e = (p[2] - p[1]) / np.linalg.norm(p[2] - p[1])
            uz = max((gr[f + "3"] - p[2]) @ e) - .0035; p.append(p[2] + e * uz); s.of[f] = np.array(p); s.r[f] = []
            for i in (1, 2, 3):
                a, c = p[i - 1], p[i]; e2 = (c - a) / np.linalg.norm(c - a); q = gr[f + str(i)] - a; t = q @ e2; L = np.linalg.norm(c - a)
                m = (t > L * .25) & (t < L * .8); q = q[m] if m.sum() > 5 else q
                s.r[f].append(float(np.median(np.linalg.norm(q - np.outer(q @ e2, e2), axis=1))))
            if f != "Thumb": s.r[f][0] = min(s.r[f][0], s.r[f][1] + .0008)   # kök boğum ölçüsüne parmak arası perde de giriyor
        hv = gr["Hand"]
        for k, f in enumerate(PAR):
            y = s.of[f][0]; m = (abs(hv[:, 1] - y[1]) < .012) & (hv[:, 0] > .02); nn = hv[m][:, 2]; s.palm[f] = (float((nn.min() + nn.max()) / 2), float((nn.max() - nn.min()) / 2) * .92)
        print("MH kalınlık (mm):", {f: [round(x * 1000, 1) for x in r] for f, r in s.r.items()}, "avuç", {f: [round(x * 1000, 1) for x in v] for f, v in s.palm.items()})
    @staticmethod
    def cur(a):
        c, z = np.cos(a), np.sin(a); o = np.zeros_like(a); i = np.ones_like(a); return np.stack([np.stack([c, o, -z], -1), np.stack([o, i, o], -1), np.stack([z, o, c], -1)], -2)
    @staticmethod
    def abd(a):
        c, z = np.cos(a), np.sin(a); o = np.zeros_like(a); i = np.ones_like(a); return np.stack([np.stack([c, -z, o], -1), np.stack([z, c, o], -1), np.stack([o, o, i], -1)], -2)
    @staticmethod
    def don(v):
        a = np.linalg.norm(v, axis=-1)[:, None, None] + 1e-12; k = v[:, :, None] / a; K = np.zeros((len(v), 3, 3))
        K[:, 0, 1] = -k[:, 2, 0]; K[:, 0, 2] = k[:, 1, 0]; K[:, 1, 0] = k[:, 2, 0]; K[:, 1, 2] = -k[:, 0, 0]; K[:, 2, 0] = -k[:, 1, 0]; K[:, 2, 1] = k[:, 0, 0]
        return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)
    def el(s, x, e, sg):
        """x [N,31]: W3 (cm), dönüş3 (x10 derece), parmak 16 (x10 derece), başparmak 9 -> kapsüller (a, b) [N,19,3]"""
        N = len(x); d = np.array(e["d"].normalized()); n = np.array(e["n"]); n = n - d * (n @ d); n /= np.linalg.norm(n); yan = np.cross(d, n) * sg
        F = s.don(x[:, 3:6] * rad(10)) @ np.stack([d, yan, n], -1); W = np.array(e["W"]) + x[:, 0:3] * .01
        A, Bn = [], []; g = lambda p: W + np.einsum("nij,nj->ni", F, p)
        for k, f in enumerate(PAR):
            a = rad(1) * (np.array(e["p"][k], float) + x[:, 6 + k * 4:10 + k * 4] * 10); o = s.of[f]; R = s.abd(a[:, 3]) @ s.cur(a[:, 0]); p = np.repeat(o[0][None], N, 0)
            for i in range(3):
                if i: R = R @ s.cur(a[:, i])
                q = p + np.einsum("nij,j->ni", R, o[i + 1] - o[i]); A.append(g(p)); Bn.append(g(q)); p = q
        for k, f in enumerate(PAR):
            m = s.of[f][0].copy(); m[2] = s.palm[f][0]; a = np.array([.018, m[1] * .75, m[2]]); m[0] -= .004; A.append(g(np.repeat(a[None], N, 0))); Bn.append(g(np.repeat(m[None], N, 0)))
        o = s.of["Thumb"]; p = np.repeat(o[0][None], N, 0)
        for i in range(3):
            c = np.array(e["b"][i], float) + x[:, 22 + i * 3:25 + i * 3]; c /= np.linalg.norm(c, axis=1)[:, None]; q = p + c * np.linalg.norm(o[i + 1] - o[i]); A.append(g(p)); Bn.append(g(q)); p = q
        return np.stack(A, 1), np.stack(Bn, 1)
    def rr(s): return np.array([r for f in PAR for r in s.r[f]] + [s.palm[f][1] for f in PAR] + s.r["Thumb"])
    @staticmethod
    def mes(p1, q1, p2, q2):
        d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a = (d1 * d1).sum(-1); e = (d2 * d2).sum(-1); f = (d2 * r).sum(-1); c = (d1 * r).sum(-1); b = (d1 * d2).sum(-1)
        dn = a * e - b * b; u = np.where(dn > 1e-12, np.clip((b * f - c * e) / np.maximum(dn, 1e-12), 0, 1), 0); t = (b * u + f) / e
        u = np.where(t < 0, np.clip(-c / a, 0, 1), np.where(t > 1, np.clip((b - c) / a, 0, 1), u)); t = np.clip(t, 0, 1)
        return np.linalg.norm(p1 + d1 * u[..., None] - p2 - d2 * t[..., None], axis=-1)
    def no(s, f, i): return PAR.index(f) * 3 + i - 1 if f in PAR else (11 + i if f == "Palm" else 15 + i)
    def coz(s, m, ad):
        r = s.rr(); iki = m["L"] is not None; tek = 31; K = [("R", 0)] + ([("L", 31)] if iki else [])
        ozI = [(16 + i, j) for i in (1, 2) for j in range(12)] + [(17 + 1, 12), (18, 13)] + [(k * 3 + i, k * 3 + 3 + j) for k in range(3) for i in (1, 2) for j in (1, 2)]
        ozI = [(a, c) for a, c in ozI if a < 19]; oa, oc = np.array([a for a, c in ozI]), np.array([c for a, c in ozI])
        ca, cb = [x.ravel() for x in np.meshgrid(range(19), range(19), indexing="ij")]; EZ = .0008
        ez = np.where((ca < 12) & (cb < 12) & (ca % 3 < 2) & (cb % 3 < 2) | (ca > 11) | (cb > 11), m.get("ez", EZ), EZ)   # kenetli mühürde yalnız kök / orta boğum ve avuç birbirine biraz bastırır
        def res(x):
            P = {S: s.el(x[:, o:o + 31], m[S], 1 if S == "R" else -1) for S, o in K}; out = []
            for S, o in K:
                a, c = P[S]; ds = s.mes(a[:, oa], c[:, oa], a[:, oc], c[:, oc]); out.append(np.maximum(0, (r[oa] + r[oc]) * .97 - ds) * 700)
            if iki:
                a, c = P["R"]; a2, c2 = P["L"]; ds = s.mes(a[:, ca], c[:, ca], a2[:, cb], c2[:, cb]); out.append(np.maximum(0, r[ca] + r[cb] - ez - ds) * 1000)
            for S1, f1, i1, S2, f2, i2 in m["t"]:
                u, v = s.no(f1, i1), s.no(f2, i2); a, c = P[S1]; a2, c2 = P[S2]; ds = s.mes(a[:, u], c[:, u], a2[:, v], c2[:, v]); out.append((ds - (r[u] + r[v] - EZ))[:, None] * 500)
            w = np.concatenate([np.r_[[.8] * 3, [.9] * 3, [.9, .8, .6, 2.6] * 4, [3.0] * 9] for _ in K]); out.append(x * w)
            for S, o in K:   # eklem sınırı
                for k in range(4):
                    a = np.array(m[S]["p"][k], float) + x[:, o + 6 + k * 4:o + 10 + k * 4] * 10; lo = np.array([-18, -2, -4, -48 if k == 3 else -20]); hi = np.array([95, 112, 72, 42 if k == 0 else 20]); out.append((np.maximum(0, lo - a) + np.maximum(0, a - hi)) * .8)
            return np.concatenate(out, 1)
        n = 31 * len(K); x = np.zeros(n); lam = 1.0; f0 = res(x[None])[0]; e0 = f0 @ f0
        for it in range(160):
            h = 1e-4; J = (res(np.concatenate([x[None] + np.eye(n) * h])) - f0).T / h; A = J.T @ J; g = J.T @ f0; ok = False
            for _ in range(8):
                dx = -np.linalg.solve(A + lam * np.eye(n), g); f1 = res((x + dx)[None])[0]; e1 = f1 @ f1
                if e1 < e0: ok = True; break
                lam *= 3
            if not ok or e0 - e1 < 1e-5 * e0: break
            x, f0, e0, lam = x + dx, f1, e1, max(lam * .4, 1e-3)
        cik = dict(L=None)
        for S, o in K:
            e, sg = m[S], 1 if S == "R" else -1; y = x[o:o + 31]; q = y[3:6] * rad(10); an = np.linalg.norm(q); R = Quaternion(V(q / (an + 1e-12)), an)
            cik[S] = dict(W=e["W"] + V(y[:3] * .01), d=(R @ e["d"].normalized()), n=(R @ e["n"]), dir=e["dir"], p=[[float(v) for v in np.array(e["p"][k], float) + y[6 + k * 4:10 + k * 4] * 10] for k in range(4)],
                          b=[tuple(float(v) for v in np.array(e["b"][i], float) + y[22 + i * 3:25 + i * 3]) for i in range(3)])
        print("MH %-9s çözüldü: %d adım, el kayması %s cm" % (ad, it, [round(float(v), 1) for S, o in K for v in x[o:o + 3]])); return cik


def cerceve(d0, r0, d1, r1):
    def m(d, r):
        d = d.normalized(); r = (r - d * r.dot(d)).normalized(); return Matrix((d, r, d.cross(r))).transposed()
    return (m(d1, r1) @ m(d0, r0).transposed()).to_quaternion()


class Beden:
    def __init__(s, t):
        s.t = t; tb = t.data.bones
        s.h = {b.name: b.head_local.copy() for b in tb}; s.rq = {b.name: b.matrix_local.to_quaternion() for b in tb}; s.tb = tb
    def coz(s, m):
        D = {}
        for S, sg in (("R", 1), ("L", -1)):
            e = m[S]
            if e is None: continue
            d0, n0, s0 = V((sg, 0, 0)), V((0, 0, -1)), V((0, 1, 0))
            H = cerceve(d0, n0, e["d"], e["n"]); D[B % (S, "Hand")] = H
            # kol: iki kemik, dirsek yana ve biraz aşağı
            w = MERKEZ + e["W"]; o = s.h[B % (S, "UpperArm")]
            a0 = s.h[B % (S, "LowerArm")] - o; b0 = s.h[B % (S, "Hand")] - s.h[B % (S, "LowerArm")]
            v = w - o; L = min(v.length, (a0.length + b0.length) * .995); v.normalize()
            pole = V((sg * .80, -.10, -.55 if e.get("dir") is None else e["dir"])); pole = (pole - v * pole.dot(v)).normalized()
            ca = (a0.length_squared + L * L - b0.length_squared) / (2 * a0.length * L); ca = max(-1, min(1, ca)); sa = math.sqrt(1 - ca * ca)
            el_ = o + (v * ca + pole * sa) * a0.length; w = o + v * L
            up = (el_ - o).normalized(); lo = (w - el_).normalized(); eks = up.cross(lo).normalized()
            z0 = V((0, 0, 1)) if sg > 0 else V((0, 0, -1))   # dirsek menteşesi (dinlenmede ön kol öne kırılır)
            D[B % (S, "UpperArm")] = cerceve(a0, z0, up, eks); D[B % (S, "LowerArm")] = cerceve(b0, z0, lo, eks)
            # ön kol burulması elin yarısı kadar (bilek kumaşı burulmasın)
            ax = lo; q = H @ cerceve(d0, n0, d0, n0).inverted(); fr = D[B % (S, "LowerArm")]
            nb = (fr @ n0); nh = e["n"] - ax * e["n"].dot(ax); nb = nb - ax * nb.dot(ax)
            if nh.length > .2 and nb.length > .2:
                aci = nb.angle(nh) * (1 if nb.cross(nh).dot(ax) > 0 else -1); D[B % (S, "LowerArm")] = Quaternion(ax, aci * .6) @ fr
            yb = d0.cross(n0); yb = yb if True else yb          # bükülme ekseni: parmak avuca kapanır
            aci_ek = d0.cross(s0)                               # yana açılma: + başparmak yanına
            for f, p in zip(PAR, e["p"]):
                q = H @ Quaternion(aci_ek, rad(p[3])) @ Quaternion(yb, rad(p[0])); D[B % (S, f + "1")] = q
                q = q @ Quaternion(yb, rad(p[1])); D[B % (S, f + "2")] = q
                q = q @ Quaternion(yb, rad(p[2])); D[B % (S, f + "3")] = q
            q = H
            for i in (1, 2, 3):
                bn = B % (S, "Thumb%d" % i); son = s.h[B % (S, "Thumb%d" % (i + 1))] if i < 3 else s.h[bn] + (s.h[bn] - s.h[B % (S, "Thumb2")])
                r0 = (son - s.h[bn]).normalized(); c = e["b"][i - 1]; hedef = (H @ (d0 * c[0] + s0 * c[1] + n0 * c[2])).normalized()
                q = (q @ r0).rotation_difference(hedef) @ q; D[bn] = q
        return D
    def uygula(s, D):
        for pb in s.t.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
        def git(b, pd):
            d = D.get(b.name, pd); r = s.rq[b.name]
            if b.name in D or d != pd:
                s.t.pose.bones[b.name].rotation_quaternion = r.inverted() @ pd.inverted() @ d @ r
            for c in b.children: git(c, d)
        for b in s.tb:
            if b.parent is None: git(b, Quaternion())
        bpy.context.view_layer.update()


def olc(t, govde):
    """iki elin birbirine en derin girişi (mm) ve değme aralığı"""
    dg = bpy.context.evaluated_depsgraph_get(); me = govde.evaluated_get(dg).to_mesh(); mw = govde.matrix_world
    ad = {g.index: g.name for g in govde.vertex_groups}; yan = {}
    for v in govde.data.vertices:
        if not v.groups: continue
        g = ad[max(v.groups, key=lambda x: x.weight).group]
        for S in "LR":
            if g.startswith("J_Bip_%s_" % S) and any(k in g for k in ("Hand", "Thumb") + tuple(PAR)): yan[v.index] = S
    co = [mw @ v.co for v in me.vertices]; T = {}; C = np.array(co)
    for S in "LR":
        fs = [tuple(p.vertices) for p in me.polygons if all(yan.get(i) == S for i in p.vertices)]
        T[S] = (BVHTree.FromPolygons(co, fs), [i for i, x in yan.items() if x == S], np.array([(f[0], f[k], f[k + 1]) for f in fs for k in range(1, len(f) - 1)]))
    der = 0.0; yakin = 9.0; say = 0; top = 0; kem = {}; govde_g = {v.index: ad[max(v.groups, key=lambda x: x.weight).group][6:] for v in govde.data.vertices if v.groups}
    for a, b in (("L", "R"), ("R", "L")):
        ix = np.array(T[a][1]); P = C[ix]; top += len(ix)
        A, Bb, Cc = (C[T[b][2][:, k]][None] - P[:, None] for k in range(3))   # sarma sayısı: açık bilek kenarı yanıltmaz
        la, lb, lc = (np.linalg.norm(x, axis=-1) for x in (A, Bb, Cc))
        w = 2 * np.arctan2((A * np.cross(Bb, Cc)).sum(-1), la * lb * lc + (A * Bb).sum(-1) * lc + (Bb * Cc).sum(-1) * la + (Cc * A).sum(-1) * lb); w = abs(w.sum(1)) / (4 * math.pi)
        for k, i in enumerate(ix):
            c, n, _, dd = T[b][0].find_nearest(co[i])
            if c is None: continue
            if w[k] > .5:
                der = max(der, dd); say += dd > .003
                if dd > .005: kem[govde_g[i]] = kem.get(govde_g[i], 0) + 1
            else: yakin = min(yakin, dd)
    if kem: print('MH    derin yerler', kem)
    govde.evaluated_get(dg).to_mesh_clear(); return der * 1000, say * 100.0 / top, yakin * 1000


def sahne():
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (.93, .74, .60); sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.curvature_ridge_factor = 1.6; sh.curvature_valley_factor = 1.8; sh.show_shadows = True
    sc.render.resolution_x = sc.render.resolution_y = 380; sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (.25, .28, .33)
    c = bpy.data.cameras.new("k"); o = bpy.data.objects.new("k", c); sc.collection.objects.link(o); sc.camera = o; c.lens = 85; return o


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    adlar = [a for a in (arg[0].split(",") if arg and not arg[0].startswith("--") else M)]
    t = loco.load_rig(); b = Beden(t); g = bpy.data.objects["Body"]
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name.startswith("Ico"): bpy.data.objects.remove(o)
    k = sahne(); os.makedirs(OUT, exist_ok=True); cik = {}
    LEL = (b.h[B % ("R", "Middle1")] - b.h[B % ("R", "Hand")]).length
    cz = Coz(b, g); COZ = {}; DEG = {}; TAS = dict(M)
    for ad in adlar:
        M[ad] = COZ[ad] = cz.coz(M[ad], ad) if "--ham" not in arg else M[ad]
        D = b.coz(M[ad]); b.uygula(D)
        DEG[ad] = {S: {} for S in "LR"}   # değme yerleri (göğüs önündeki merkeze göre): oyunda ince / kalın kolda bile bu noktalar buluşur
        for S1, f1, i1, S2, f2, i2 in TAS[ad]["t"]:
            if S1 == S2: continue
            for S, f, i in ((S1, f1, i1), (S2, f2, i2)):
                bn = PAR[i - 1] + "1" if f == "Palm" else f + str(i); DEG[ad][S][bn] = t.pose.bones[B % (S, bn)].head.copy() - MERKEZ
        if M[ad]["L"]: print("MH %-9s giriş %.1f mm (3 mm'den derin nokta %%%.1f), en yakın %.1f mm" % ((ad,) + olc(t, g)))
        c = MERKEZ + V((0, 0, .015)) if M[ad]["L"] else MERKEZ + V((.03, .02, .11))
        for i, y in enumerate([V((0, 1, .08)), V((-.75, .7, .35)), V((.15, .55, .9))]):
            k.location = c + y.normalized() * .80; k.rotation_euler = (c - k.location).to_track_quat("-Z", "Y").to_euler()
            bpy.context.scene.render.filepath = os.path.join(OUT, "%s_%d.png" % (ad, i)); bpy.ops.render.render(write_still=True)
        cik[ad] = D
    if "--export" in arg:
        # oyunun model uzayı: +X sol, +Y yukarı, +Z ön  <-  Blender X sağ, Y ön, Z yukarı
        vv = lambda v: [round(-v[0], 4), round(v[2], 4), round(v[1], 4)]; qq = lambda x: [round(v, 5) for v in (-x.x, x.z, x.y, x.w)]
        PRM = {"Hand": "Hand", "Thumb1": "ThumbMetacarpal", "Thumb2": "ThumbProximal", "Thumb3": "ThumbDistal"}
        for f in PAR: PRM.update({f + "1": f + "Proximal", f + "2": f + "Intermediate", f + "3": f + "Distal"})
        o = b.h[B % ("R", "UpperArm")]; kol = (b.h[B % ("R", "LowerArm")] - o).length + (b.h[B % ("R", "Hand")] - b.h[B % ("R", "LowerArm")]).length
        m = {}
        for ad, D in cik.items():
            m[ad] = {}
            for S, uz in (("L", "Left"), ("R", "Right")):
                if COZ[ad][S] is None: continue
                m[ad][uz] = dict(T={PRM[k]: vv(v) for k, v in DEG[ad][S].items()}, W=vv(COZ[ad][S]["W"]), q={kk: qq(D[B % (S, k)]) for k, kk in PRM.items()})
        yol = os.path.join(ROOT, "godot", "data", "anim", "muhur.json")
        # eklemlerin gövde modelindeki gerçek yerleri (erkek + kadın): oyundaki kol kemikleri içe aktarmada 3 cm öne kaymış duruyor
        PRM.update({"UpperArm": "UpperArm", "LowerArm": "LowerArm"}); yer = {}
        for ci, dosya in (("m", "masc_vroid.glb"), ("f", "fem_vroid.glb")):
            loco.RIG = os.path.join(ROOT, "godot", "assets", "vrm", dosya); t2 = loco.load_rig()
            yer[ci] = {uz + kk: vv(t2.data.bones[B % (S, k)].head_local) for S, uz in (("L", "Left"), ("R", "Right")) for k, kk in PRM.items()}
        json.dump(dict(yer=yer, el=round(LEL, 5), kol=round(kol, 5), mer=vv(V((0, MERKEZ.y - o.y, MERKEZ.z - o.z))), m=m), open(yol, "w"), separators=(",", ":")); print("MH yazıldı", os.path.getsize(yol))


main()
