"""Yerden kalkış klipleri: gerçek düşüp kalkma kayıtlarından (30 kare/sn, T duruşuyla başlar) bizim iskelete.
Dönüş = kaydın T duruşuna göre dünya farkı; uzuvlarda iki iskeletin dinlenme yönü farkı düzeltilir. Yatay ilerleme çıkarılır (kapsül yerinde),
yönü kalkarken yavaşça karakterin önüne döner, beden her karede yere değecek yükseklikte tutulur."""
import os, math
import numpy as np
from mathutils import Quaternion, Vector, Matrix
import loco
FPS = 60
V = Vector
DIR = os.path.join(loco.ROOT, "_tmp", "mocap", "lafan")
# ad: (kayıt, yerde yatarken sn, ayakta sn, yatış yönü: baş -1 geride (sırtüstü) / +1 önde (yüzükoyun), yerde kalma sn, kalkış hızı)
KALK = {"KalkSirt": ("fallAndGetUp2_subject2", 152.0, 153.55, -1, .42, 1.45), "KalkSirt2": ("fallAndGetUp1_subject1", 116.35, 117.6, -1, .42, 1.25),
        "KalkYuz": ("fallAndGetUp1_subject1", 152.2, 153.45, 1, .42, 1.25), "KalkYan": ("fallAndGetUp3_subject1", 67.7, 69.1, 1, .30, 1.40)}
UZUV = {"UpperLeg": ("UpLeg", "Leg"), "LowerLeg": ("Leg", "Foot"), "UpperArm": ("Arm", "ForeArm"), "LowerArm": ("ForeArm", "Hand")}
UC = {"UpperLeg": "LowerLeg", "LowerLeg": "Foot", "UpperArm": "LowerArm", "LowerArm": "Hand"}
_oku = {}


def oku(p):
    if p in _oku: return _oku[p]
    ad, of, ust, kan, yig, i = [], [], [], [], [], 0
    L = open(os.path.join(DIR, p + ".bvh")).read().split("\n")
    while not L[i].startswith("MOTION"):
        s = L[i].split()
        if s and s[0] in ("ROOT", "JOINT"): yig.append(len(ad)); ad.append(s[1]); ust.append(yig[-2] if len(yig) > 1 else -1); of.append(0); kan.append([])
        elif s and s[0] == "End": yig.append(-1)
        elif s and s[0] == "OFFSET" and yig[-1] >= 0: of[yig[-1]] = np.array([float(x) for x in s[1:]])
        elif s and s[0] == "CHANNELS": kan[yig[-1]] = s[2:]
        elif s and s[0] == "}": yig.pop()
        i += 1
    M = [x for x in L[i + 3:] if x.strip()]
    _oku[p] = (ad, of, ust, kan, M); return _oku[p]


def kare(k, f):
    """kayıt karesi -> {eklem: (dünya dönüşü, konum)}; Y yukarı -> Z yukarı, +Y ileri, -X sol"""
    ad, of, ust, kan, M = k; m = [float(x) for x in M[f].split()]; c = 0; P = []; Q = []
    for j in range(len(ad)):
        t = V(of[j]); q = Quaternion()
        for n in kan[j]:
            if n.endswith("position"): t["XYZ".index(n[0])] = m[c]
            else: q = q @ Quaternion([V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))]["XYZ".index(n[0])], math.radians(m[c]))
            c += 1
        if ust[j] < 0: P.append(t); Q.append(q)
        else: P.append(P[ust[j]] + Q[ust[j]] @ t); Q.append(Q[ust[j]] @ q)
    e = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_quaternion()
    return {a: (e @ Q[j] @ e.inverted(), e @ P[j]) for j, a in enumerate(ad)}


def ara(k, t):
    s = t * 30; i = int(s); u = s - i; a, b = kare(k, i), kare(k, i + 1)
    return {n: (a[n][0].slerp(b[n][0], u), a[n][1].lerp(b[n][1], u)) for n in a}


def yatay(v): return math.atan2(-v.x, v.y)   # +Y'ye göre Z dönüşü
def yum(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def kalk(b, ad):
    """-> [(D, kalça konumu, yumruk)]"""
    rec, t0, t1, bas, yer, hiz = KALK[ad]; k = oku(rec); ref = kare(k, 0)
    zr = Quaternion((0, 0, 1), -yatay((ref["LeftUpLeg"][1] - ref["RightUpLeg"][1]).cross(V((0, 0, -1))) * -1))
    hedef = loco.MAP; ters = {}
    for S, SS in (("L", "Left"), ("R", "Right")):
        for u, (s1, s2) in UZUV.items():
            n = "J_Bip_%s_%s" % (S, u); dt = (b.h["J_Bip_%s_%s" % (S, UC[u])] - b.h[n]).normalized()
            ters[n] = dt.rotation_difference((zr @ (ref[SS + s2][1] - ref[SS + s1][1])).normalized())
    ln = lambda K: (K["LeftUpLeg"][1] - K["LeftLeg"][1]).length + (K["LeftLeg"][1] - K["LeftFoot"][1]).length
    ol = (b.L1 + b.L2) / ln(ref); sure = yer + (t1 - t0) / hiz; n = 1 + round(sure * FPS); ham = []
    for i in range(n):
        s = i / FPS; t = t0 + (0.10 * yum(s / yer) if s < yer else 0.10 + (t1 - t0 - 0.10) * (s - yer) / (sure - yer))
        ham.append(ara(k, min(t, t1)))
    onu = lambda K: (K["RightUpLeg"][1] - K["LeftUpLeg"][1]).cross(V((0, 0, 1))) * -1
    g0 = ham[0]["Head"][1] - ham[0]["Hips"][1]; y0 = -yatay(g0 * bas); y1 = -yatay(onu(ham[-1]))
    d = (y1 - y0 + math.pi) % (2 * math.pi) - math.pi; h0, h1 = ham[0]["Hips"][1], ham[-1]["Hips"][1]; out = []; alt = []
    for i, K in enumerate(ham):
        u = yum((i / FPS - yer * .8) / (sure - yer) * 1.15); yw = Quaternion((0, 0, 1), y0 + d * u); D = {}
        for tn, sn in hedef.items():
            sn = [x.replace("ToeBase", "Toe") for x in (sn if isinstance(sn, tuple) else (sn,))]
            if tn.endswith("UpperChest"): sn = ["Spine2"]
            q = [yw @ K[x][0] @ ref[x][0].inverted() @ zr.inverted() for x in sn]
            q = q[0] if len(q) == 1 else q[0].slerp(q[1], .5)
            D[tn] = q @ ters[tn] if tn in ters else q
        p = K["Hips"][1] - h0.lerp(h1, i / (n - 1)); p = yw @ V((p.x, p.y, 0)) * ol
        hip = V((p.x, p.y, K["Hips"][1].z * ol)); out.append([D, hip]); alt.append(alcak(b, D, hip))
    a = np.array(alt); r = 5; a = np.convolve(np.pad(a, r, mode="edge"), np.ones(2 * r + 1) / (2 * r + 1), "valid")
    return [(D, h - V((0, 0, float(a[i]))), .35) for i, (D, h) in enumerate(out)]


KALIN = {"Hips": .115, "UpperChest": .115, "Head": .06, "LowerLeg": .055, "Foot": .075, "ToeBase": .02, "LowerArm": .04, "Hand": .025}


def alcak(b, D, hip):
    """bedenin en alçak noktası (kemik konumu - kalınlığı)"""
    P = {}; en = 9.0
    for x in b.tb:
        if not x.name.startswith("J_Bip"): continue
        P[x.name] = hip.copy() if x.name.endswith("Hips") else P[x.parent.name] + D.get(x.parent.name, Quaternion()) @ (b.h[x.name] - b.h[x.parent.name])
        if x.name not in D: D = dict(D); D[x.name] = D.get(x.parent.name, Quaternion())
        kk = x.name.split("_")[-1]
        if kk in KALIN: en = min(en, P[x.name].z - KALIN[kk])
    return en
