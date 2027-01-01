"""Temel hareketler, 2. kuşak (2026-12-22): ağırlıklı duruş, yürüme, koşu, fren, dönüş, zıplama, atılma, kaçış, takla, çömelme.
Pozlar insan ölçüsüyle tarif edilir (kalça, bel, ayak tabanı, kol açıları), 60 kare/sn çözülür: basan ayak yerde kilitlidir (iki kemik IK),
kol gövdeden ayrı durur, diz / dirsek menteşesi doğru yöne kırılır. Yürüyüş gerçek kayıttan (CMU) gelir, ayağı ve kolu düzeltilir.
Kullanım: blender -b --python hareket.py -- [klip,...] [--sayfa] [--video] [--export]"""
import bpy, sys, os, math, json, subprocess
import numpy as np
from mathutils import Quaternion, Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loco, dusme
FPS = 60
V = Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
rad = math.radians
OUT = os.path.join(loco.ROOT, "_tmp", "loco2")
B = "J_Bip_%s_%s"
C = "J_Bip_C_%s"


def R(ax, dg):
    return Quaternion(ax, rad(dg))


def govde(lean, yaw, roll):
    """öne eğilme +, sola dönüş +, sağa yatma +"""
    return R(Z, yaw) @ R(X, -lean) @ R(Y, roll)


def cerceve(d0, r0, d1, r1):
    """(yön, dayanak) çiftini (yön, dayanak) çiftine taşıyan dönüş: burulma belirsizliği kalmaz"""
    def m(d, r):
        d = d.normalized(); r = (r - d * r.dot(d)).normalized(); n = d.cross(r)
        return Matrix((d, r, n)).transposed()
    return (m(d1, r1) @ m(d0, r0).transposed()).to_quaternion()


class Beden:
    def __init__(s, tgt):
        s.t = tgt; tb = tgt.data.bones; s.tb = tb
        s.h = {b.name: b.head_local.copy() for b in tb}
        s.rq = {b.name: b.matrix_local.to_quaternion() for b in tb}
        s.L1 = (s.h[B % ("L", "LowerLeg")] - s.h[B % ("L", "UpperLeg")]).length
        s.L2 = (s.h[B % ("L", "Foot")] - s.h[B % ("L", "LowerLeg")]).length
        s.hipz = s.h[C % "Hips"].z
        s.ab = {S: s.h[B % (S, "Foot")] - V((s.h[B % (S, "ToeBase")].x, s.h[B % (S, "ToeBase")].y, 0)) for S in "LR"}   # tarak -> bilek
        s.fl = 0.13
        print("BEDEN bacak %.3f + %.3f kalca %.3f eklem x %.3f" % (s.L1, s.L2, s.hipz, abs(s.h[B % ("L", "UpperLeg")].x)))

    def coz(s, p):
        """parametre -> kemik dünya farkları D + kalça konumu"""
        D = {}
        kr = govde(*p["kr"]); D[C % "Hips"] = kr
        hip = s.h[C % "Hips"] + V(p["kal"])
        bl = p["bel"]; q = kr
        for n, w in (("Spine", .30), ("Chest", .40), ("UpperChest", .30)):
            q = q @ govde(bl[0] * w, bl[1] * w, bl[2] * w); D[C % n] = q
        bas = D[C % "UpperChest"] @ govde(*p["bas"]) if p["basg"][0] > .5 else govde(*p["bas"])
        D[C % "Neck"] = q.slerp(bas, .5); D[C % "Head"] = bas
        for S, sg in (("L", -1), ("R", 1)):
            # --- bacak
            sj = hip + kr @ (s.h[B % (S, "UpperLeg")] - s.h[C % "Hips"])
            u, v, k, fp = p["bc" + S]
            dd = R(Y, -v * sg) @ (R(X, u) @ V((0, 0, -1))); rf = R(Y, -v * sg) @ (R(X, u) @ Y)
            shin = dd * math.cos(rad(k)) - rf * math.sin(rad(k)); sr = rf * math.cos(rad(k)) + dd * math.sin(rad(k))
            a_fk = sj + kr @ (dd * s.L1 + shin * s.L2); pole_fk = kr @ rf
            qf_fk = kr @ cerceve(V((0, 0, -1)), Y, shin, sr) @ R(X, -fp)
            x, y, z, pt, yw = p["ay" + S]
            qf = R(Z, yw) @ R(X, -pt)
            ball = V((x, y, z + (math.sin(rad(-pt)) * s.fl if pt < 0 else 0)))
            a_ik = ball + qf @ s.ab[S]
            w = min(1, max(0, p["ik" + S][0]))
            tar = a_fk.lerp(a_ik, w)
            # ayak yere girmez: havadaki pozda da taban sıfırın altına inerse bacak kırılır
            qk = qf_fk.slerp(qf, w); alt = min((tar - qk @ s.ab[S]).z, (tar + qk @ V((0, -.045, -.106))).z)
            if alt < 0 and p["basg"][0] < .5: tar = tar - V((0, 0, alt))
            pole = pole_fk.lerp(R(Z, yw - p["diz" + S][0] * sg) @ Y, w).normalized()
            d = tar - sj; ln = min(max(d.length, .12), (s.L1 + s.L2) * .9985); dn = d.normalized()
            if (dn.cross(pole)).length < .05: pole = pole + dn.orthogonal() * .1
            pr = (pole - dn * pole.dot(dn)).normalized()
            ca = max(-1, min(1, (s.L1 ** 2 + ln ** 2 - s.L2 ** 2) / (2 * s.L1 * ln)))
            kn = (dn * ca + pr * math.sqrt(1 - ca * ca)) * s.L1
            sh = dn * ln - kn
            D[B % (S, "UpperLeg")] = cerceve(V((0, 0, -1)), Y, kn, pr)
            D[B % (S, "LowerLeg")] = cerceve(V((0, 0, -1)), Y, sh, pr if abs(sh.normalized().dot(pr)) < .98 else -dn)
            D[B % (S, "Foot")] = qf_fk.slerp(qf, w); D[B % (S, "ToeBase")] = D[B % (S, "Foot")]
            # --- kol (gövdeye göre): öne salınım, yana açılma, dirsek, içe dönme, bilek
            a, ab, e, ic, bi = p["kol" + S]
            uc = D[C % "UpperChest"]
            om = p["omuz" + S]
            sq = uc @ R(Y, -om[0] * sg) @ R(Z, om[1] * sg)
            D[B % (S, "Shoulder")] = sq
            M = R(Y, -ab * sg)
            d1 = M @ (R(X, a) @ V((0, 0, -1))); r1 = M @ (R(X, a) @ Y)
            r1 = Quaternion(d1, rad(-ic * sg)) @ r1
            f1 = d1 * math.cos(rad(e)) + r1 * math.sin(rad(e)); fr = r1 * math.cos(rad(e)) - d1 * math.sin(rad(e))
            h1 = f1 * math.cos(rad(bi)) + fr * math.sin(rad(bi)); hr = fr * math.cos(rad(bi)) - f1 * math.sin(rad(bi))
            d0 = V((sg, 0, 0))
            D[B % (S, "UpperArm")] = uc @ cerceve(d0, Y, d1, r1)
            D[B % (S, "LowerArm")] = uc @ cerceve(d0, Y, f1, fr)
            # el: avuç gövdeye baksın (dinlenmede avuç aşağı)
            D[B % (S, "Hand")] = uc @ cerceve(d0, Y, h1, hr)
        return D, hip, p["cur"][0]

    def yaz(s, name, frames):
        """frames: [(D, kalça konumu, yumruk)]"""
        old = bpy.data.actions.get(name)
        if old: bpy.data.actions.remove(old)
        act = bpy.data.actions.new(name); act.use_fake_user = True
        s.t.animation_data_create(); s.t.animation_data.action = act
        prev = {}
        for i, (D, hip, cur) in enumerate(frames):
            D = dict(D)
            for b in s.tb:
                n = b.name; Dp = D[b.parent.name] if b.parent else Quaternion()
                fk = loco.finger_rot(n, {})
                if fk is not None:
                    Dn = D[B % ("L" if "_L_" in n else "R", "Hand")] @ Quaternion().slerp(fk, cur)
                    D[n] = Dn
                elif n not in D:
                    D[n] = Dp
                    if not n.startswith("J_Bip"): continue
                q = s.rq[n].inverted() @ Dp.inverted() @ D[n] @ s.rq[n]
                if n in prev and prev[n].dot(q) < 0: q.negate()
                prev[n] = q
                pb = s.t.pose.bones[n]
                pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                if n == C % "Hips":
                    pb.location = s.rq[n].inverted() @ (hip - s.h[n]); pb.keyframe_insert("location", frame=i + 1)


# ------------------------------------------------------------------ poz tarifi
TABAN = {"kal": (0, 0, -.012), "kr": (0, 0, 0), "bel": (0, 0, 0), "bas": (0, 0, 0), "basg": (0,),
         "ayL": (-.095, .10, 0, 0, 8), "ayR": (.095, .10, 0, 0, -8), "ikL": (1,), "ikR": (1,), "dizL": (4,), "dizR": (4,),
         "bcL": (10, 4, 15, 10), "bcR": (10, 4, 15, 10), "kolL": (0, 14, 18, 25, 4), "kolR": (0, 14, 18, 25, 4),
         "omuzL": (-4, 0), "omuzR": (-4, 0), "cur": (.45,)}


def P(**k):
    o = dict(TABAN)
    if "kol" in k: k["kolL"] = k["kolR"] = k.pop("kol")
    if "bc" in k: k["bcL"] = k["bcR"] = k.pop("bc")
    if "ik" in k: k["ikL"] = k["ikR"] = (k.pop("ik"),)
    if "omuz" in k: k["omuzL"] = k["omuzR"] = k.pop("omuz")
    if "cur" in k: k["cur"] = (k["cur"],)
    o.update(k); return o


def ayna(p):
    q = {}
    for k, v in p.items():
        k2 = k[:-1] + ("R" if k[-1] == "L" else "L") if k[-1] in "LR" else k
        if k in ("kr", "bel", "bas"): v = (v[0], -v[1], -v[2])
        elif k == "kal": v = (-v[0], v[1], v[2])
        elif k in ("ayL", "ayR"): v = (-v[0], v[1], v[2], v[3], -v[4])
        q[k2] = v
    return q


def egri(keys, dur, loop=False):
    """anahtarlar arası yumuşak eğri (monoton teğetli Hermite: anahtarı aşıp sallanmaz), 60 kare/sn"""
    ts = [t for t, _ in keys]; ks = list(keys[0][1].keys()); n = 1 + int(round(dur * FPS)); out = [dict() for _ in range(n)]
    for k in ks:
        A = np.array([p[k] for _, p in keys], float); T = np.array(ts, float)
        if loop:
            A = np.vstack([A[-2:-1], A, A[1:2]]); T = np.concatenate([[T[-2] - dur], T, [T[1] + dur]])
        h = np.diff(T)[:, None]; d = np.diff(A, axis=0) / h
        m = np.zeros_like(A)
        for i in range(1, len(T) - 1):
            a, b = d[i - 1], d[i]
            m[i] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
        for f in range(n):
            t = min(f / FPS, dur); i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2)
            u = (t - T[i]) / (T[i + 1] - T[i]); H = T[i + 1] - T[i]
            out[f][k] = tuple((2*u**3-3*u**2+1)*A[i] + (u**3-2*u**2+u)*H*m[i] + (-2*u**3+3*u**2)*A[i+1] + (u**3-u**2)*H*m[i+1])
    return out


# ------------------------------------------------------------------ koşu üreteci
def kosu(v, T, lean, kalk, topuk, kolf, sweep=1.0, bob=.05, cok=-.07, twist=1.0):
    """v m/sn hızda, T sn döngü. Ayak yerdeyken tam -v ile geri gider (kaymaz), sonra topuk kalçaya, diz öne, uzanıp basar."""
    c = sweep / v / T; a, b = sweep * .40, sweep * .60; n = int(round(T * FPS)); out = []
    sw = [(0, -b, .0, 48), (.16, -b - .16, .30 * topuk, 75), (.40, -.20, .56 * topuk, 60), (.66, .34, .42 * kalk, 18), (.86, a + .12, .15, -6), (1, a, 0, 0)]
    T_ = np.array([s[0] for s in sw]); A = np.array([s[1:] for s in sw], float)
    def ayak(ph):
        ph %= 1
        if ph < c:
            u = ph / c; return a - sweep * u, 0.0, 48 * max(0, (u - .45) / .55) ** 1.5
        u = (ph - c) / (1 - c); d = np.diff(A, axis=0) / np.diff(T_)[:, None]; m = np.zeros_like(A)
        for i in range(1, len(T_) - 1): m[i] = (d[i - 1] + d[i]) / 2
        hz = -v * T * (1 - c); m[0] = (hz * .55, 1.2, 60); m[-1] = (hz * .35, -.8, 0)
        i = min(max(np.searchsorted(T_, u, "right") - 1, 0), len(T_) - 2); H = T_[i+1] - T_[i]; q = (u - T_[i]) / H
        r = (2*q**3-3*q**2+1)*A[i] + (q**3-2*q**2+q)*H*m[i] + (-2*q**3+3*q**2)*A[i+1] + (q**3-q**2)*H*m[i+1]
        return r[0], max(0, r[1]), r[2]
    for f in range(n + 1):
        ph = f / n; yl = ayak(ph); yr = ayak(ph + .5)
        s2 = math.cos(math.tau * 2 * (ph - c / 2)); s1 = math.cos(math.tau * (ph - .03))   # s1: sol ayak önde
        p = P(kal=(-.012 * math.cos(math.tau * (ph - c / 2)), 0, cok - bob * s2),
              kr=(lean * .45 + 2 * s2, -9 * s1 * twist, 2.5 * math.cos(math.tau * (ph - c / 2))),
              bel=(lean * .55 + 2 * s2, 20 * s1 * twist, -3 * math.cos(math.tau * (ph - c / 2))), bas=(lean * .18, 0, 0),
              ayL=(-.055, yl[0], yl[1], yl[2], 3), ayR=(.055, yr[0], yr[1], yr[2], -3), cur=.75)
        p.update(kolf(ph, s1, s2)); out.append(p)
    return out


def kol_kosu(on, geri, yan):
    def f(ph, s1, s2):
        o = {}
        for S, s in (("L", -s1), ("R", s1)):
            a = (on - geri) / 2 + s * (on + geri) / 2
            o["kol" + S] = (a, yan + 5 * max(0, -s), 88 + 14 * s, 22 + 14 * max(0, s), 4); o["omuz" + S] = (-5 - 2 * s2, 10 * s)
        return o
    return f


def kol_ninja(ph, s1, s2):
    """kollar geride, gövdeden açık; adımla gecikmeli yaylanır (omuzdan elin ucuna dalga)"""
    o = {}
    for S, sg in (("L", -1), ("R", 1)):
        g = math.cos(math.tau * 2 * (ph - .10)); y = math.cos(math.tau * (ph - .08)) * sg
        o["kol" + S] = (-40 + 4 * g + 6 * y, 26 + 2.5 * g, 12 + 6 * math.cos(math.tau * 2 * (ph - .18)), 10, 8 - 8 * math.cos(math.tau * 2 * (ph - .24)))
        o["omuz" + S] = (-2, -12)
    o["cur"] = (.3,)
    return o


# ------------------------------------------------------------------ klipler
def durus():
    """rahat ninja bekleyişi: bacaklar kapalı, ağırlık sağ bacakta, sol diz gevşek; nefes, yavaş ağırlık kayması"""
    ks = []; dur = 4.8
    for i in range(9):
        t = i / 8; n = math.sin(math.tau * 2 * t); g = math.sin(math.tau * t)
        ks.append((t * dur, P(kal=(.026 + .008 * g, -.012, -.016 + .003 * n), kr=(-2, 5, -2.6 - .6 * g), bel=(1.5 - 1.8 * n, -3, 3.6 + .8 * g), bas=(1.0 + .5 * n, 1.5 * g, 0),
              ayL=(-.092, .150, 0, 0, 17), ayR=(.082, .085, 0, 0, -9), dizL=(9,), dizR=(2,),
              kolL=(2 + 1.2 * n, 15 + .8 * n, 21, 30, 5), kolR=(-3 + 1.2 * n, 13 + .8 * n, 17, 28, 5), omuzL=(-6 + 1.5 * n, 2), omuzR=(-6 + 1.5 * n, 2), cur=.42)))
    return ks, dur, True


HAZIR = dict(kal=(0, 0, -.07), kr=(6, 0, 0), bel=(6, 0, 0), kol=(12, 24, 48, 28, 0), cur=.6)


def fren():
    """koşudan duruş: öndeki ayak yere kazınır, kalça çöker ve geride kalır, gövde ataletle öne gelir, sonra doğrulur"""
    s = durus()[0][0][1]
    return [(0, P(kal=(0, -.05, -.10), kr=(4, -8, 0), bel=(6, 8, 0), bas=(4, 0, 0), ayL=(-.08, .42, .02, -14, 6), ayR=(.09, -.28, 0, 40, -12), kolL=(-28, 26, 70, 20, 0), kolR=(34, 26, 70, 20, 0), cur=.6)),
            (.10, P(kal=(0, -.17, -.20), kr=(-10, -14, 0), bel=(20, 10, 0), bas=(6, 0, 0), ayL=(-.10, .46, 0, 0, 10), ayR=(.13, -.05, 0, 22, -26), dizR=(18,), kolL=(18, 44, 42, 10, 0), kolR=(26, 46, 40, 10, 0), cur=.25)),
            (.24, P(kal=(0, -.03, -.17), kr=(6, -10, 0), bel=(20, 6, 0), bas=(8, 0, 0), ayL=(-.10, .34, 0, 0, 12), ayR=(.12, .02, 0, 8, -22), dizR=(14,), kolL=(-8, 30, 38, 18, 0), kolR=(-14, 30, 36, 18, 0), cur=.35)),
            (.42, P(kal=(.02, .015, -.05), kr=(1, 2, -1), bel=(5, 0, 1), ayL=(-.095, .20, 0, 0, 16), ayR=(.085, .07, 0, 2, -12), kolL=(5, 18, 26, 28, 4), kolR=(1, 17, 24, 28, 4))),
            (.58, s)], .58, False


def geri_don():
    """koşarken ters yöne: dış ayağı uzağa basıp çöker, gövde yeni yöne önden döner, itip çıkar (yön dönüşünü oyun verir)"""
    return [(0, P(kal=(0, -.06, -.13), kr=(0, 0, 0), bel=(10, 14, 0), bas=(4, 20, 0), ayL=(-.10, .10, .10, 30, 6), ayR=(.12, .44, 0, -6, -18), kolL=(-20, 30, 70, 20, 0), kolR=(30, 32, 60, 20, 0), cur=.6)),
            (.11, P(kal=(.02, -.10, -.27), kr=(8, 16, -10), bel=(22, 26, -6), bas=(6, 34, 0), ayL=(-.24, .02, 0, 4, 34), ayR=(.26, .20, 0, 0, -22), dizL=(12,), dizR=(16,), kolL=(-40, 40, 50, 16, 0), kolR=(44, 44, 44, 20, 0), cur=.3)),
            (.22, P(kal=(-.02, .06, -.21), kr=(22, 8, -6), bel=(16, 8, 0), bas=(6, 8, 0), ayL=(-.12, .24, 0, 0, 10), ayR=(.16, -.26, 0, 30, -20), kolL=(30, 24, 84, 24, 0), kolR=(-44, 28, 70, 16, 0), cur=.6)),
            (.32, P(kal=(0, .06, -.09), kr=(18, -6, 0), bel=(12, 8, 0), bas=(5, 0, 0), ayL=(-.07, -.22, 0, 34, 4), ayR=(.07, .22, .24, 20, -4), kolL=(40, 20, 90, 24, 0), kolR=(-46, 22, 76, 18, 0), cur=.75))], .32, False


def zipla():
    """kısa çömelip iki kol savrularak itiş; bir bacak önde kırılır, öteki uzun kalır"""
    return [(0, P(kal=(0, .0, -.20), kr=(18, 0, 0), bel=(16, 0, 0), bas=(-4, 0, 0), ayL=(-.10, .16, 0, 6, 8), ayR=(.10, .02, 0, 14, -8), kol=(-48, 24, 22, 8, 0), bcL=(60, 6, 85, 10), bcR=(40, 6, 80, 10), cur=.35)),
            (.07, P(kal=(0, .03, .03), kr=(6, 0, 0), bel=(0, 0, 0), bas=(-10, 0, 0), ayL=(-.10, .10, 0, 52, 6), ayR=(.10, .0, 0, 58, -6), kol=(70, 30, 40, 10, 0), bcL=(6, 4, 8, 50), bcR=(-6, 4, 6, 55), cur=.4)),
            (.20, P(ik=0, kal=(0, 0, .03), kr=(8, -6, 0), bel=(6, 8, 0), bas=(-4, 0, 0), bcL=(72, 8, 92, 30), bcR=(-14, 5, 26, 45), kolL=(24, 42, 52, 12, 0), kolR=(62, 38, 46, 12, 0), cur=.4)),
            (.40, P(ik=0, kal=(0, 0, .02), kr=(8, -4, 0), bel=(8, 6, 0), bas=(0, 0, 0), bcL=(62, 9, 88, 26), bcR=(-6, 6, 42, 38), kolL=(6, 48, 48, 12, 0), kolR=(34, 48, 46, 12, 0), cur=.35))], .40, False


def _hava(g):
    return P(ik=0, kal=(0, 0, .02), kr=(7, -4, 1.5 * g), bel=(8, 6, -2 * g), bas=(5, 0, 0), bcL=(50 + 4 * g, 10, 74 - 5 * g, 22), bcR=(4 - 5 * g, 8, 46 + 6 * g, 30),
             kolL=(4 + 6 * g, 56 + 5 * g, 42, 10, 6), kolR=(22 - 6 * g, 56 - 5 * g, 42, 10, 6), omuz=(4, 0), cur=.25)


def hava():
    return [(i * .2, _hava(math.sin(math.tau * i / 4))) for i in range(5)], .8, True


def dusus():
    """düşerken inişe hazırlık: bacaklar altta uzanır, kollar açılıp yukarı süzülür"""
    def p(g): return P(ik=0, kal=(0, 0, .02), kr=(4, 0, 1.5 * g), bel=(8, 3, -1.5 * g), bas=(16, 0, 0), bcL=(30 + 4 * g, 10, 42, 6), bcR=(14 - 4 * g, 9, 34, 8),
                       kolL=(14 + 5 * g, 80 + 6 * g, 34, 0, -8), kolR=(14 - 5 * g, 80 - 6 * g, 34, 0, -8), omuz=(10, 0), cur=.15)
    return [(i * .15, p(math.sin(math.tau * i / 4))) for i in range(5)], .6, True


def inis(ag):
    """yere değer, dizler kütleyi emer (ağır inişte bir el yere iner), doğrulur"""
    s = durus()[0][0][1]; dur = .62 if ag else .40
    if ag:
        dip = P(kal=(0, -.06, -.50), kr=(26, 0, 0), bel=(28, -8, 4), bas=(-6, 0, 0), ayL=(-.15, .24, 0, 0, 16), ayR=(.17, -.10, 0, 34, -18), dizL=(16,), dizR=(22,), kolL=(-36, 40, 24, 0, 0), kolR=(52, 14, 14, 10, -30), cur=.15)
        return [(0, P(kal=(0, 0, -.08), kr=(6, 0, 0), bel=(8, 0, 0), bas=(8, 0, 0), ayL=(-.12, .16, 0, 10, 10), ayR=(.13, -.02, 0, 24, -12), kol=(16, 66, 30, 0, 0), cur=.15)), (.09, dip), (.22, dict(dip, kal=(0, -.05, -.47))),
                (.42, P(kal=(0, 0, -.18), kr=(12, 0, 0), bel=(14, 0, 0), bas=(2, 0, 0), ayL=(-.12, .20, 0, 0, 14), ayR=(.12, .02, 0, 8, -14), dizL=(10,), dizR=(12,), kol=(6, 24, 30, 24, 0))), (dur, s)], dur, False
    return [(0, P(kal=(0, 0, -.06), kr=(4, 0, 0), bel=(8, 0, 0), bas=(6, 0, 0), ayL=(-.11, .16, 0, 14, 8), ayR=(.11, .02, 0, 22, -8), kol=(12, 58, 30, 6, 0), cur=.2)),
            (.08, P(kal=(0, -.05, -.27), kr=(16, 0, 0), bel=(20, 0, 0), bas=(2, 0, 0), ayL=(-.12, .18, 0, 0, 12), ayR=(.13, .0, 0, 10, -14), dizL=(12,), dizR=(14,), kol=(-14, 34, 34, 14, 0), cur=.3)),
            (.20, P(kal=(0, -.01, -.13), kr=(8, 0, 0), bel=(12, 0, 0), bas=(2, 0, 0), ayL=(-.11, .17, 0, 0, 14), ayR=(.11, .04, 0, 4, -12), dizL=(8,), dizR=(8,), kol=(10, 20, 30, 24, 0))), (dur, s)], dur, False


def atil():
    """ileri atılma: çök-it, sonra uzun alçak uçuş: ön diz toplu, arka bacak ok gibi, kollar geride açık"""
    u = P(ik=0, kal=(0, .04, -.10), kr=(44, -5, 0), bel=(16, 8, 0), bas=(16, 0, 0), bcL=(98, 6, 104, 30), bcR=(-4, 5, 12, 55), kolL=(-52, 30, 16, 6, 0), kolR=(-62, 26, 12, 6, 0), omuz=(0, -10), cur=.2)
    return [(0, P(kal=(0, .08, -.24), kr=(34, 6, 0), bel=(18, -10, 0), bas=(12, 0, 0), ayL=(-.08, .30, .06, 4, 4), ayR=(.10, -.30, 0, 46, -8), bcL=(80, 6, 90, 20), bcR=(-14, 5, 20, 50), kolL=(-20, 30, 50, 10, 0), kolR=(30, 26, 80, 20, 0), cur=.6)),
            (.08, u), (.26, dict(u, kr=(40, -7, 0), bcL=(92, 7, 96, 26), bcR=(2, 6, 20, 52))), (.45, dict(u, kr=(26, -4, 0), bcL=(66, 7, 60, 8), bcR=(-2, 6, 46, 40), kolL=(-24, 44, 34, 6, 0), kolR=(-18, 44, 34, 6, 0)))], .45, False


def super_ileri():
    """Ctrl süper zıplama, çıkış (oyuncu isteği 2026-12-24, refs/super_ziplama_pozlari.png alttaki): gövde öne yatık fırlar, ön diz kırık, arka bacak uzanmış, kollar geride açık"""
    u = P(ik=0, kal=(0, .03, 0), kr=(36, -6, 0), bel=(14, 8, 0), bas=(6, 0, 0), bcL=(120, 10, 118, 30), bcR=(-26, 6, 18, 58), kolL=(-54, 40, 20, 0, 0), kolR=(-40, 52, 26, 0, 0), omuz=(2, -10), cur=.2)
    return [(0, P(kal=(0, .05, -.24), kr=(30, 0, 0), bel=(20, 0, 0), bas=(2, 0, 0), ayL=(-.10, .20, 0, 4, 8), ayR=(.10, -.06, 0, 26, -8), kol=(-46, 28, 20, 4, 0), bcL=(70, 6, 88, 10), bcR=(10, 6, 70, 30), cur=.4)),
            (.08, P(ik=0, kal=(0, .04, .02), kr=(30, 0, 0), bel=(4, 0, 0), bas=(-2, 0, 0), bcL=(40, 6, 60, 40), bcR=(-20, 5, 8, 60), kolL=(20, 40, 34, 6, 0), kolR=(-10, 40, 30, 6, 0), cur=.3)),
            (.22, u), (.55, dict(u, kr=(33, -5, 1), bcL=(116, 11, 112, 28), bcR=(-21, 7, 26, 54), kolL=(-50, 44, 22, 0, 0), kolR=(-44, 48, 24, 0, 0))), (1.0, dict(u, kr=(30, -4, 0), bcL=(118, 13, 118, 26), bcR=(-12, 9, 38, 50), kolL=(-46, 50, 24, 0, 0), kolR=(-40, 54, 26, 0, 0)))], 1.0, False


def super_tepe():
    """tepe noktası (aynı görüntüde üstteki): dizler yanlara açık karna çekik çömelik, gövde dik, kollar iki yana kanat gibi; kollar dengeyi arar"""
    def p(g): return P(ik=1, kal=(0, 0, .0), kr=(12, 0, 2.5 * g), bel=(16, 0, -3 * g), bas=(12, 0, 0), ayL=(-.10, .20, .50 + .012 * g, 38, 26), ayR=(.10, .16, .47 - .012 * g, 42, -26), dizL=(30,), dizR=(30,),
                       kolL=(6 + 6 * g, 90 + 7 * g, 16, 0, -6), kolR=(6 - 6 * g, 90 - 7 * g, 16, 0, -6), omuz=(8, 0), cur=.12)
    return [(i * .25, p(math.sin(math.tau * i / 4))) for i in range(5)], 1.0, True


def yana():
    """sağa atılma: sol bacakla iter, gövde gidilen yana yatar, alçaktan kayar; sağ ayak dışarı basar, kütle üstüne biner, el dengeler"""
    return [(0, P(kal=(-.04, 0, -.24), kr=(12, 0, 10), bel=(14, 0, -4), bas=(4, 0, 0), ayL=(-.20, .06, 0, 4, 14), ayR=(.12, .12, .03, 8, -14), dizL=(12,), bcL=(16, 34, 30, 30), bcR=(56, 18, 80, 10), kolL=(16, 34, 64, 24, 0), kolR=(-10, 40, 60, 10, 0), cur=.6)),
            (.08, P(ikL=(.35,), ikR=(0,), kal=(.06, 0, -.10), kr=(10, 0, 26), bel=(12, 0, -8), bas=(4, 0, 4), ayL=(-.42, .02, 0, 48, 20), ayR=(.2, .1, .1, 0, -10), bcL=(-4, 40, 12, 50), bcR=(66, 20, 88, 16), kolL=(20, 78, 34, 0, 0), kolR=(34, 30, 70, 20, 0), cur=.4)),
            (.20, P(ik=0, kal=(.05, 0, -.14), kr=(12, 0, 20), bel=(14, 0, -10), bas=(4, 0, 3), bcL=(10, 34, 40, 40), bcR=(48, 30, 50, 4), kolL=(26, 84, 30, 0, 0), kolR=(12, 58, 40, 6, 0), cur=.3)),
            (.31, P(kal=(.03, -.06, -.42), kr=(20, 0, -6), bel=(24, 0, -4), bas=(-2, 0, 0), ayL=(-.42, .06, 0, 10, 22), ayR=(.24, .16, 0, 0, -30), dizL=(20,), dizR=(20,), kolL=(-24, 62, 26, 0, 0), kolR=(46, 26, 16, 0, -24), cur=.2)),
            (.44, P(kal=(.0, -.03, -.26), kr=(14, 0, -2), bel=(16, 0, 0), bas=(2, 0, 0), ayL=(-.24, .10, 0, 2, 18), ayR=(.17, .12, 0, 0, -20), dizL=(14,), dizR=(14,), kol=(14, 32, 54, 24, 0), cur=.5)),
            (.60, P(ayL=(-.12, .15, 0, 0, 14), ayR=(.11, .06, 0, 0, -12), **HAZIR))], .60, False


def geri():
    """geriye atılma: öndeki ayakla iter, gövde geriye açılır, tek ayak geriden basar, öteki yeri sıyırarak fren yapar"""
    return [(0, P(kal=(0, -.05, -.26), kr=(14, 0, 0), bel=(18, 0, 0), bas=(2, 0, 0), ayL=(-.10, .28, 0, -4, 10), ayR=(.12, -.06, 0, 18, -14), bcL=(50, 6, 30, 0), bcR=(30, 8, 60, 20), kolL=(40, 30, 50, 20, 0), kolR=(30, 32, 56, 20, 0), cur=.6)),
            (.09, P(ik=0, kal=(0, -.02, -.06), kr=(-20, 0, 0), bel=(12, 0, 0), bas=(2, 0, 0), bcL=(58, 7, 26, 20), bcR=(34, 9, 58, 24), kolL=(58, 52, 30, 8, 0), kolR=(50, 56, 30, 8, 0), cur=.3)),
            (.20, P(ik=0, kal=(0, -.02, -.10), kr=(-10, 0, 0), bel=(18, 0, 0), bas=(4, 0, 0), bcL=(60, 9, 38, 6), bcR=(6, 9, 44, 26), kolL=(44, 64, 30, 6, 0), kolR=(34, 64, 30, 6, 0), cur=.25)),
            (.31, P(kal=(0, -.04, -.40), kr=(26, 8, 0), bel=(24, -8, 0), bas=(-4, 0, 0), ayL=(-.13, .42, 0, 0, 12), ayR=(.16, -.34, 0, 32, -22), dizL=(10,), dizR=(16,), kolL=(34, 20, 18, 6, -24), kolR=(-34, 56, 24, 0, 0), cur=.2)),
            (.46, P(kal=(0, -.02, -.24), kr=(14, 4, 0), bel=(14, -4, 0), bas=(0, 0, 0), ayL=(-.12, .28, 0, 0, 12), ayR=(.13, -.14, 0, 16, -18), dizL=(8,), dizR=(12,), kol=(14, 28, 52, 24, 0), cur=.5)),
            (.62, P(ayL=(-.11, .17, 0, 0, 12), ayR=(.11, .03, 0, 0, -12), **HAZIR))], .62, False


def dal_git():
    """daldan dala sıçrama (1 sn'lik klip, oyunda uçuş süresine yayılır): çök-it -> gerilip uzan -> havada toplan -> bacakları dala uzat.
    Sağ ayak iter, sol ayak iner; zincirde aynası sırayla gelir."""
    return [(0, P(kal=(0, .05, -.30), kr=(30, 0, 0), bel=(22, 0, 0), bas=(-2, 0, 0), ayL=(-.09, .22, 0, 0, 6), ayR=(.10, -.10, 0, 26, -8), dizL=(8,), dizR=(10,), kol=(-58, 26, 20, 6, 0), bcL=(78, 6, 98, 10), bcR=(34, 6, 84, 24), cur=.3)),
            (.09, P(ikL=(0,), ikR=(1,), kal=(0, .14, .02), kr=(30, 7, 0), bel=(0, -8, 0), bas=(2, 0, 0), ayR=(.10, -.30, 0, 62, -4), bcL=(86, 6, 92, 30), bcR=(-24, 4, 6, 58), kolL=(-30, 34, 30, 8, 0), kolR=(78, 26, 34, 10, 0), cur=.3)),
            (.24, P(ik=0, kal=(0, 0, .02), kr=(38, 5, 0), bel=(-6, -6, 0), bas=(-2, 0, 0), bcL=(104, 8, 112, 34), bcR=(-20, 5, 22, 60), kolL=(-58, 36, 14, 4, 0), kolR=(-34, 40, 20, 6, 0), omuz=(0, -8), cur=.2)),
            (.48, P(ik=0, kal=(0, 0, .02), kr=(26, 0, 3), bel=(12, 0, -3), bas=(4, 0, 0), bcL=(96, 12, 104, 24), bcR=(46, 10, 96, 40), kolL=(-24, 58, 34, 6, 0), kolR=(-10, 60, 36, 6, 0), omuz=(4, 0), cur=.2)),
            (.74, P(ik=0, kal=(0, 0, .0), kr=(2, -8, 0), bel=(14, 6, 0), bas=(14, 0, 0), bcL=(66, 8, 34, -4), bcR=(50, 12, 88, 20), kolL=(10, 74, 30, 0, -6), kolR=(26, 82, 30, 0, -8), omuz=(8, 0), cur=.12)),
            (1.0, P(ik=0, kal=(0, 0, -.06), kr=(8, -4, 0), bel=(14, 2, 0), bas=(8, 0, 0), bcL=(44, 6, 40, 4), bcR=(24, 9, 74, 26), kolL=(2, 62, 34, 4, 0), kolR=(18, 68, 34, 4, 0), omuz=(6, 0), cur=.15))], 1.0, False


def dal_in():
    """dala iniş: sol taban değer, diz kütleyi emer, sağ el dala iner (alçak ninja inişi), sonra doğrulur"""
    s = durus()[0][0][1]
    dip = P(kal=(0, .02, -.46), kr=(24, -4, 0), bel=(26, -10, 3), bas=(-14, 0, 0), ayL=(-.07, .24, 0, 0, 6), ayR=(.09, -.14, 0, 40, -10), dizL=(10,), dizR=(26,), kolL=(-40, 44, 24, 0, 0), kolR=(54, 10, 10, 10, -26), cur=.15)
    return [(0, P(ikL=(1,), ikR=(.4,), kal=(0, .0, -.12), kr=(10, -4, 0), bel=(14, 2, 0), bas=(6, 0, 0), ayL=(-.08, .20, 0, 6, 6), ayR=(.09, -.08, .05, 30, -8), bcR=(24, 9, 74, 26), kolL=(2, 60, 34, 4, 0), kolR=(20, 64, 34, 4, 0), omuz=(6, 0), cur=.15)),
            (.08, dip), (.18, dict(dip, kal=(0, .02, -.43))),
            (.34, P(kal=(0, .01, -.16), kr=(10, 0, 0), bel=(12, 0, 0), bas=(0, 0, 0), ayL=(-.08, .18, 0, 0, 8), ayR=(.09, .0, 0, 8, -10), dizL=(8,), dizR=(10,), kol=(8, 24, 30, 20, 0))), (.50, s)], .50, False


def _ayna_klip(f):
    ks, dur, lp = f()
    return [(t, ayna(p)) for t, p in ks], dur, lp


def _takla(yon, dur, top, yuk=.42, burgu=0.0, gergin=False):
    """yon -1 geri, +1 ileri. Açıkken yavaş, toplanınca hızlı döner; açılıp frenler ve ayağa iner (dönüş klibin kendi kalçasında)"""
    A = 360 * yon; to = (P(bc=(118, 10, 128, 24)) if not gergin else P(bc=(34, 6, 30, 45)))["bcL"]
    kt = (72, 16, 92, 50, 0) if not gergin else (22, 26, 40, 30, 0); bl = 34 if not gergin else (-10 if yon < 0 else 14)
    al = P(kal=(0, -.02 * yon, -.28), kr=(20 if yon < 0 else 28, 0, 0), bel=(16, 0, 0), bas=(-20, 0, 0), basg=(1,), ayL=(-.10, .10, 0, 2, 8), ayR=(.10, .08, 0, 2, -8), kol=(-46, 22, 24, 8, 0), bc=(56, 5, 90, 10), cur=.4)
    it = P(ik=.5, kal=(0, .03 * yon, .06), kr=((-16 if yon < 0 else 30), 0, 0), bel=(-14 if yon < 0 else 4, 0, 0), bas=(-12 if yon < 0 else 10, 0, 0), basg=(1,), ayL=(-.10, .06, .02, 55, 6), ayR=(.10, .06, .02, 55, -6), kol=(150, 18, 24, 6, 0), bc=(-6, 4, 10, 55), cur=.35)
    def h(t, d, **k): return (t * dur, P(ik=0, basg=(1,), **dict(dict(kal=(0, 0, yuk), kr=(A * d, burgu * min(1, max(0, (d - .1) / .75)), 0), cur=.7), **k)))
    in_ = P(kal=(0, 0, -.30), kr=(A + 18, burgu, 0), bel=(20, 0, 0), bas=(-20, 0, 0), basg=(1,), ayL=(-.12, .16, 0, 0, 10), ayR=(.12, .06, 0, 6, -12), dizL=(12,), dizR=(12,), kol=(24, 52, 30, 6, 0), bc=(60, 8, 80, 0), cur=.25)
    so = P(ayL=(-.11, .15, 0, 0, 12), ayR=(.11, .05, 0, 0, -12), **HAZIR); so = dict(so, basg=(1,), bas=(-10, 0, 0), kr=(A + 6, burgu, 0))
    ks = [(0, al), (.12 * dur, it), h(.26, .20, bc=((to[0] * .75, 8, to[2] * .8, 34)), kol=(110, 18, 60, 30, 0), bel=(bl * .5, 0, 0), bas=(18, 0, 0), kal=(0, 0, yuk * .75)),
          h(.42, .50, bc=to, kol=kt, bel=(bl, 0, 0), bas=(24, 0, 0)), h(.57, .78, bc=(to[0] * .9, 9, to[2] * .85, 24), kol=kt, bel=(bl * .8, 0, 0), bas=(10, 0, 0), kal=(0, 0, yuk * .8)),
          h(.70, .95, bc=(38, 8, 34, 6), kol=(40, 60, 30, 4, 0), bel=(12, 0, 0), bas=(-16, 0, 0), kal=(0, 0, yuk * .25), cur=.3), (.80 * dur, in_), (dur, so)]
    if burgu:   # yer ayakları dönüşün sonunda yine öne baksın (burgu tam tur)
        pass
    return ks, dur, False


def cift():
    """çift zıplama: havada ikinci itiş, öne sıkı takla, açılıp süzülmeye bağlanır"""
    f, dur, _ = _takla(1, .62, .4, yuk=.10)
    ks = [(0, P(ik=0, kr=(4, 0, 0), bel=(-4, 0, 0), bas=(-6, 0, 0), basg=(1,), kal=(0, 0, .04), bc=(-4, 5, 16, 50), kol=(140, 24, 24, 6, 0), cur=.35))]
    ks += [(.14 * dur + (t - .26 * dur) * 1.05, p) for t, p in f[2:6]]
    son = _hava(0); ks.append((dur, dict(son, kr=(360 + son["kr"][0], son["kr"][1], 0), basg=(1,), bas=(-10, 0, 0)))); return ks, dur, False


def omuz_takla():
    """yerde ileri yuvarlanma: el-omuz-sırt sırayla yere değer, top gibi dönüp ayağa kalkar"""
    def h(t, d, z, y=0, **k): return (t, P(ik=0, basg=(1,), **dict(dict(kr=(360 * d, 10 * math.sin(math.pi * d), 8 * math.sin(math.pi * d)), kal=(0, y, z), bel=(44, 0, 0), bas=(34, 0, 0), bc=(122, 12, 132, 26), kol=(78, 20, 80, 44, 0), cur=.6), **k)))
    return [(0, P(kal=(0, .05, -.26), kr=(34, 0, 0), bel=(28, 0, 0), bas=(10, 0, 0), basg=(1,), ayL=(-.10, .24, 0, 0, 6), ayR=(.11, -.20, 0, 38, -10), bcL=(80, 6, 80, 0), bcR=(20, 6, 50, 40), kol=(70, 20, 30, 20, 0), cur=.2)),
            h(.10, .27, -.38, .06, bcL=(84, 8, 70, 30), bcR=(40, 8, 40, 45), kol=(104, 26, 50, 20, 0), bel=(40, 0, 0), cur=.15), h(.20, .50, -.60, .04), h(.30, .74, -.68, 0), h(.39, .92, -.55, -.03, bc=(116, 12, 124, 6), kol=(60, 26, 40, 20, 0)),
            (.48, P(kal=(0, -.02, -.44), kr=(384, 0, 0), bel=(26, 0, 0), bas=(-24, 0, 0), basg=(1,), ayL=(-.11, .20, 0, 0, 10), ayR=(.12, -.06, 0, 24, -14), dizL=(10,), dizR=(12,), bc=(100, 10, 120, 10), kol=(20, 34, 40, 20, 0), cur=.4)),
            (.64, dict(P(ayL=(-.11, .17, 0, 0, 12), ayR=(.11, .03, 0, 0, -12), **HAZIR), kr=(366, 0, 0), basg=(1,), bas=(-10, 0, 0)))], .64, False


def savrul(geri):
    """darbeyle havaya savrulma: önce karın çekilir, beden darbe yönünde yatar, kol ve bacak geride kalıp sonra açılır. geri: sırtüstü gider"""
    y = 1 if geri else -1
    def h(t, kr, yan, z, **k): return (t, P(ik=0, basg=(0,), **dict(dict(kr=(kr, yan * .4, yan), kal=(0, 0, z), cur=.3), **k)))
    if geri:
        return [h(0, -8, 0, .0, bel=(34, 6, 0), bas=(-18, 0, 0), bcL=(34, 6, 40, 20), bcR=(16, 6, 30, 30), kolL=(64, 24, 30, 10, 0), kolR=(58, 28, 34, 10, 0)),
                h(.14, -38, 5, -.08, bel=(40, 10, 4), bas=(6, 8, 0), bcL=(62, 9, 34, 30), bcR=(40, 8, 46, 34), kolL=(96, 26, 16, 8, 0), kolR=(82, 34, 22, 8, 0)),
                h(.36, -66, 9, -.30, bel=(10, 8, 6), bas=(16, 10, 4), bcL=(48, 12, 40, 34), bcR=(20, 12, 56, 36), kolL=(112, 48, 24, 6, 10), kolR=(70, 66, 30, 6, 10)),
                h(.62, -82, 5, -.56, bel=(-4, 4, 3), bas=(24, 4, 2), bcL=(30, 13, 44, 30), bcR=(8, 12, 30, 34), kolL=(70, 70, 28, 6, 8), kolR=(44, 74, 30, 6, 8))], .62, False
    return [h(0, 8, 0, .0, bel=(-24, -6, 0), bas=(-24, 0, 0), bcL=(-10, 6, 34, 30), bcR=(6, 6, 24, 30), kolL=(-34, 34, 30, 6, 0), kolR=(-28, 38, 34, 6, 0)),
            h(.16, 36, -5, -.08, bel=(-20, -8, -4), bas=(-22, -6, 0), bcL=(-18, 8, 50, 40), bcR=(-4, 8, 36, 40), kolL=(20, 54, 34, 6, 0), kolR=(34, 50, 30, 6, 0)),
            h(.38, 66, -6, -.30, bel=(-12, -5, -4), bas=(-24, -8, 0), bcL=(-8, 10, 44, 44), bcR=(2, 9, 60, 44), kolL=(88, 34, 44, 6, -10), kolR=(104, 30, 36, 6, -10)),
            h(.62, 82, -2, -.56, bel=(-6, -3, 0), bas=(-20, -10, 0), bcL=(0, 10, 22, 44), bcR=(4, 10, 34, 44), kolL=(118, 34, 70, 6, -14), kolR=(126, 32, 60, 6, -14))], .62, False


COM = dict(dizL=(20,), dizR=(22,), cur=.35)
def comel():
    """sinme: ağırlık iki ayakta, kalça alçak, sırt uzun, bir el dizin önünde, baş ileride; nefes ve tarayan bakış"""
    ks = []; dur = 3.6
    for i in range(9):
        t = i / 8; n = math.sin(math.tau * 2 * t); g = math.sin(math.tau * t)
        ks.append((t * dur, P(kal=(.01 * g, -.10, -.43 + .006 * n), kr=(28 - n, 8, 0), bel=(22 - 1.5 * n, -6, 0), bas=(2, 9 * g, 0), ayL=(-.14, .24, 0, 0, 14), ayR=(.15, -.12, 0, 26, -20),
                  kolL=(34 + n, 18, 66, 34, 0), kolR=(8 + n, 30, 60, 26, 0), **COM)))
    return ks, dur, True


def comel_yuru(T=.96, v=2.6):
    """sinerek yürüme: kalça alçak ve sabit, ayak yumuşak basar (önce tarak), adım uzun"""
    out = []; n = int(round(T * FPS)); c = .60; sw = v * T * c; sw = min(sw, .92); a, b = sw * .5, sw * .5
    def ayak(ph):
        ph %= 1
        if ph < c: u = ph / c; return a - sw * u, 0, 6 * (1 - min(1, u / .2)) + 34 * max(0, (u - .6) / .4) ** 1.4
        u = (ph - c) / (1 - c); e = u * u * (3 - 2 * u); return -b + sw * e, .15 * math.sin(math.pi * u) ** .9, 34 * (1 - u) ** 1.5 + 6 * u + 12 * math.sin(math.pi * u)
    for f in range(n + 1):
        ph = f / n; l = ayak(ph); r = ayak(ph + .5); s1 = math.cos(math.tau * ph); s2 = math.cos(math.tau * 2 * (ph - .30)); y = math.cos(math.tau * (ph - .30))
        out.append(P(kal=(-.03 * y, -.06, -.37 - .012 * s2), kr=(30, -8 * s1, 2 * y), bel=(20, 13 * s1, -3 * y), bas=(2, 0, 0), ayL=(-.10, l[0], l[1], l[2], 8), ayR=(.10, r[0], r[1], r[2], -8),
                     kolL=(20 - 16 * s1, 24, 62, 28, 0), kolR=(20 + 16 * s1, 24, 62, 28, 0), **COM))
    return out


def yuru(b, rec, t0, t1, kol_ac, v_hedef=None):
    """CMU kaydı: gövde / kol dönüşü kayıttan; ayak tabanı yere kalibre edilir ve basarken kilitlenir; kollar gövdeden açılır"""
    n, hiz = loco.retarget(b.t, "_ham", rec, t0, t1, "loop", {})
    act = bpy.data.actions["_ham"]; b.t.animation_data.action = act; fr = []
    for f in range(1, n + 1):
        bpy.context.scene.frame_set(f); D = {}
        for k in loco.MAP: D[k] = b.t.pose.bones[k].matrix.to_quaternion() @ b.rq[k].inverted()
        fr.append((D, b.t.pose.bones[C % "Hips"].head.copy()))
    bpy.data.actions.remove(act)
    egim = {}
    F = {}
    for S in "LR":
        fn = B % (S, "Foot"); dz = b.h[B % (S, "ToeBase")] - b.h[fn]; F[S] = []
        for D, hip in fr:
            sj = hip + D[C % "Hips"] @ (b.h[B % (S, "UpperLeg")] - b.h[C % "Hips"])
            an = sj + D[B % (S, "UpperLeg")] @ (b.h[B % (S, "LowerLeg")] - b.h[B % (S, "UpperLeg")]) + D[B % (S, "LowerLeg")] @ (b.h[fn] - b.h[B % (S, "LowerLeg")])
            F[S].append([an, D[fn].copy()])
        tab = [min((a + q @ dz).z - .028, a.z - .106) for a, q in F[S]]
        al = sorted(range(n), key=lambda i: tab[i])[:max(4, int(n * .3))]
        def pit(q):
            d = q @ Y; return math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y)))
        e = sorted(pit(F[S][i][1]) for i in al)[len(al) // 2]; egim[S] = e
        for x in F[S]: x[1] = x[1] @ R(X, e)
        F[S] = [(a, q, a - q @ b.ab[S]) for a, q in F[S]]     # bilek, dönüş, tarak tabanı
    def alt(S, i):
        a, q, bl = F[S][i]; heel = a + q @ V((0, -.045, -.106)); return min(bl.z, heel.z)
    low = [min(alt("L", i), alt("R", i)) for i in range(n)]
    ker = np.array([1, 2, 3, 2, 1]) / 9; per = np.array(low[:-1]); sm = np.array([sum(ker[j] * per[(i + j - 2) % (n - 1)] for j in range(5)) for i in range(n)])
    # basma aralıkları + kilit
    hz = (v_hedef or hiz) / FPS; out = []
    kil = {}
    for S in "LR":
        z = [alt(S, i) - sm[i] for i in range(n)]; bas = [z[i % (n - 1)] < .022 for i in range(n)]; N = n - 1; off = [None] * n; i0 = next(i for i in range(N) if not bas[i]); i = 0
        while i < N:
            if bas[(i0 + i) % N]:
                j = i
                while j < N and bas[(i0 + j) % N]: j += 1
                m = (i + j - 1) / 2; yy = [F[S][(i0 + k) % N][2].y + hz * (k - m) for k in range(i, j)]; xx = [F[S][(i0 + k) % N][2].x for k in range(i, j)]
                for k in range(i, j): off[(i0 + k) % N] = (sum(xx) / len(xx), sum(yy) / len(yy) - hz * (k - m), min(1, (k - i + 1) / 3, (j - k) / 3))
                i = j
            else: i += 1
        off[N] = off[0]; kil[S] = off
    print("YURU %s hiz %.2f ayak egim duzeltme %s basan kare L %d R %d / %d" % (rec, hiz, {k: round(v) for k, v in egim.items()}, sum(x is not None for x in kil["L"]), sum(x is not None for x in kil["R"]), n))
    for i, (D, hip) in enumerate(fr):
        D = dict(D); hip = hip - V((0, 0, sm[i])); kr = D[C % "Hips"]
        for S, sg in (("L", -1), ("R", 1)):
            a, q, bl = F[S][i]; bl = bl - V((0, 0, sm[i])); o = kil[S][i]
            if o:
                w = o[2]; bl = V((bl.x + (o[0] - bl.x) * w, bl.y + (o[1] - bl.y) * w, bl.z))
            a = bl + q @ b.ab[S]; al = min(bl.z, (a + q @ V((0, -.045, -.106))).z)
            if al < 0 or (o and al > 0): a = a - V((0, 0, al if al < 0 else al * o[2]))
            sj = hip + kr @ (b.h[B % (S, "UpperLeg")] - b.h[C % "Hips"]); d = a - sj; ln = min(d.length, (b.L1 + b.L2) * .9985); dn = d.normalized()
            pole = (D[B % (S, "UpperLeg")] @ Y).lerp(q @ Y, .4); pr = (pole - dn * pole.dot(dn)).normalized()
            ca = max(-1, min(1, (b.L1 ** 2 + ln ** 2 - b.L2 ** 2) / (2 * b.L1 * ln))); kn = (dn * ca + pr * math.sqrt(1 - ca * ca)) * b.L1
            D[B % (S, "UpperLeg")] = cerceve(V((0, 0, -1)), Y, kn, pr); D[B % (S, "LowerLeg")] = cerceve(V((0, 0, -1)), Y, dn * ln - kn, pr)
            D[B % (S, "Foot")] = q; D[B % (S, "ToeBase")] = q
            M = D[C % "UpperChest"] @ R(Y, -kol_ac * sg) @ D[C % "UpperChest"].inverted()
            for bn in ("UpperArm", "LowerArm", "Hand"): D[B % (S, bn)] = M @ D[B % (S, bn)]
        out.append((D, hip, .45))
    return out, (v_hedef or hiz)


KLIP = {
    "SavrulSirt": lambda: savrul(True), "SavrulYuz": lambda: savrul(False),
    "Idle": durus, "RunStop": fren, "Turn": geri_don, "JumpStart": zipla, "JumpAir": hava, "JumpFall": dusus, "JumpLand": lambda: inis(0), "LandHard": lambda: inis(1),
    "SuperIleri": super_ileri, "SuperTepe": super_tepe,
    "Dash": atil, "DodgeR": yana, "DodgeL": lambda: ([(t, ayna(p)) for t, p in yana()[0]], yana()[1], False), "DodgeB": geri,
    "FlipB": lambda: _takla(-1, .66, 1), "FlipBLay": lambda: _takla(-1, .72, 1, .50, gergin=True), "FlipTwist": lambda: _takla(-1, .74, 1, .50, burgu=360, gergin=True), "Jump2": cift, "Roll": omuz_takla,
    "CrouchIdle": comel,
    "LeapGoL": dal_git, "LeapGoR": lambda: _ayna_klip(dal_git), "LeapInL": dal_in, "LeapInR": lambda: _ayna_klip(dal_in),
}
KARE = {"Jog": (6.0, lambda: kosu(6.0, .60, 13, .85, .80, kol_kosu(38, 42, 17), .95, .040, -.075, .8)),
        "Run": (11.0, lambda: kosu(11.0, .467, 21, 1.05, 1.0, kol_kosu(52, 58, 18), 1.10, .045, -.095)),
        "NinjaRun": (17.0, lambda: kosu(17.0, .40, 40, 1.05, 1.0, kol_ninja, 1.25, .035, -.15, .7)),
        "CrouchWalk": (.92 / (.96 * .60), comel_yuru)}
KAYIT = {"Walk": ("07_02", .25, 1.3333, 13), "WalkSlow": ("08_04", .8667, 2.1833, 12)}
SIRA = ["Idle", "WalkSlow", "Walk", "Jog", "Run", "NinjaRun", "RunStop", "Turn", "CrouchIdle", "CrouchWalk", "JumpStart", "JumpAir", "JumpFall", "JumpLand", "LandHard", "Jump2", "SuperIleri", "SuperTepe", "Dash", "DodgeL", "DodgeR", "DodgeB", "FlipB", "FlipBLay", "FlipTwist", "Roll", "LeapGoL", "LeapGoR", "LeapInL", "LeapInR", "SavrulSirt", "SavrulYuz"] + list(dusme.KALK)


def sahne():
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True
    sc.render.film_transparent = False; sc.world = bpy.data.worlds.new("w"); sc.world.color = (.62, .66, .7)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=17, y_subdivisions=17, size=8); g = bpy.context.active_object
    m = bpy.data.materials.new("g"); m.diffuse_color = (.3, .34, .28, 1); g.data.materials.append(m); bpy.ops.object.modifier_add(type='WIREFRAME'); g.modifiers[-1].thickness = .012
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -.004)); p = bpy.context.active_object; m = bpy.data.materials.new("p"); m.diffuse_color = (.72, .72, .66, 1); p.data.materials.append(m)
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = 50
    return cam


def cek(cam, aci, yol, w, h, uz=5.2, z=.88):
    sc = bpy.context.scene; a = rad(aci); cam.location = (math.sin(a) * uz, math.cos(a) * uz, z + .5)
    cam.rotation_euler = (V((0, 0, z)) - V(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.filepath = yol; bpy.ops.render.render(write_still=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    w = [x for x in a if not x.startswith("--")]; adlar = w[0].split(",") if w else SIRA
    tgt = loco.load_rig()
    # glb'nin kök kemiği pozda 180° dönük gelir: çalışırken sıfırlanır (iskelet +Y'ye bakar), dışa aktarmadan önce geri konur
    kok = {x.name: x.matrix_basis.copy() for x in tgt.pose.bones if not x.name.startswith("J_")}
    for x in kok: tgt.pose.bones[x].matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    b = Beden(tgt); bil = {}
    for ad in adlar:
        hiz = 0.0
        if ad in KLIP:
            ks, dur, lp = KLIP[ad](); fr = [b.coz(p) for p in egri(ks, dur, lp)]
        elif ad in dusme.KALK:
            fr = dusme.kalk(b, ad)
        elif ad in KARE:
            hiz, f = KARE[ad]; fr = [b.coz(p) for p in f()]
        else:
            fr, hiz = yuru(b, *KAYIT[ad])
        b.yaz(ad, fr); n = len(fr)
        # ölçüm: basan ayak kayması, yer altı, kol açıklığı
        tgt.animation_data.action = bpy.data.actions[ad]; T = []
        for f in range(1, n + 1):
            bpy.context.scene.frame_set(f); g = {}
            for S in "LR":
                m = tgt.pose.bones[B % (S, "Foot")]; q = m.matrix.to_quaternion() @ b.rq[B % (S, "Foot")].inverted(); bl = m.head - q @ b.ab[S]; he = m.head + q @ V((0, -.045, -.106))
                g[S] = (bl.copy(), min(bl.z, he.z))
            T.append(g)
        kay = [abs((T[i+1][S][0].y - T[i][S][0].y) * FPS + hiz) for i in range(n - 1) for S in "LR" if hiz and T[i][S][1] < .012 and T[i+1][S][1] < .012]
        ph = []
        for S in "LR":
            for i in range(n - 1):
                if T[i][S][1] < .012 and T[(i - 1) % (n - 1)][S][1] >= .012: ph.append(round(i / (n - 1), 2))
        bil[ad] = {"kare": n, "sure": round((n - 1) / FPS, 3), "hiz": round(hiz, 2), "basma": sorted(ph)}
        print("HAREKET %-10s sure %.2f hiz %5.2f | yerden en alcak %.3f | basan ayak kaymasi ort %.2f m/sn | basma %s" % (ad, (n - 1) / FPS, hiz, min(min(t["L"][1], t["R"][1]) for t in T), sum(kay) / len(kay) if kay else 0, sorted(ph)))
    os.makedirs(OUT, exist_ok=True)
    if len(adlar) == len(SIRA): json.dump(bil, open(os.path.join(OUT, "bilgi.json"), "w"), indent=1)
    if "--sayfa" in a or "--video" in a:
        cam = sahne()
        for ad in adlar:
            tgt.animation_data.action = bpy.data.actions[ad]; n = bil[ad]["kare"]; d = os.path.join(OUT, ad); os.makedirs(d, exist_ok=True)
            for x in os.listdir(d): os.remove(os.path.join(d, x))
            fs = range(1, n + 1) if "--video" in a else [1 + round(i * (n - 1) / 7) for i in range(8)]
            for i, f in enumerate(fs):
                bpy.context.scene.frame_set(f)
                for j, ac in enumerate((90, 28)): cek(cam, ac, os.path.join(d, "%d_%03d.png" % (j, i)), 300, 330)
    if "--export" in a:
        sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = 300
        for x in kok: tgt.pose.bones[x].matrix_basis = kok[x]
        loco.CLIPS = {k: 0 for k in SIRA}; loco.EL = {}; loco.export(tgt)


if __name__ == "__main__":
    main()
