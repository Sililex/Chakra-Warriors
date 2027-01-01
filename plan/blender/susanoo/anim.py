"""Dev muhafız vuruş canlandırması: elle yazılmış ana pozlar -> ayak/kol IK -> 30 kare/sn adlı klip. Uzay = oyun (1.8 boy, ön +Z, sol +X).
Ana poz alanları (yazılmayan bir öncekinden taşınır):
 g,b,e  sağ el kabza yeri, namlu yönü, keskin kenar yönü     gl,bl,el  sol el (iki elde ayrı silah / boş el)
 h      kalça kayması (x,y,z)   hy hp hr  kalça dönüş/eğilme/yatma   ty tp tr  gövde (kalçaya göre)
 fl fr  ayak (x,z,yön)          ly lp  bakış
Kolay: 's' yumuşak  'i' hızlanan  'o' yavaşlayan  'l' düz"""
from silah import *
FPS = 30; UL, LL = .2198 * 1.32, .2498 * 1.32; HS = 1.716; GRIP = V((.066, -.024, -.004)); THI, SHI = .3888, .4561; ANK = .1064
def Ry(d): return Matrix.Rotation(math.radians(d), 3, Y)
def Rx(d): return Matrix.Rotation(math.radians(d), 3, X)
def Rz(d): return Matrix.Rotation(math.radians(d), 3, Z)
def cols(a, b, c): return Matrix((a, b, c)).transposed()
def ease(k, t): return {"s": t * t * (3 - 2 * t), "i": t ** 2.2, "o": 1 - (1 - t) ** 2.4, "l": t, "x": t * t * t * (t * (6 * t - 15) + 10)}[k]
BASE = dict(g=(-.3, 1.0, .3), b=(.1, .55, .8), e=(.05, -.8, .55), gl=(.36, .98, .16), bl=(-.25, .2, 1), el=(.1, -1, .1), h=(0, -.06, 0), hy=-14, hp=0, hr=0, ty=-6, tp=6, tr=0, fl=(.17, .15, 12), fr=(-.17, -.14, -34), ly=0, lp=4)
def fr_(b, e):
    b = V(b).normalized(); e = V(e); e = (e - b * e.dot(b)); e = e.normalized() if e.length > 1e-4 else b.orthogonal().normalized(); return cols(e.cross(b), e, b)   # x kalınlık, y kenar, z namlu
class Klip:
    def __init__(s, ad, iki=None, keys=(), sol="bos", base=None, uc=1.95, vur=None, zincir=None, ters=False, dal=.1, curl_l=.35, lead=.05):
        s.ad, s.iki, s.sol, s.uc, s.vur, s.zincir, s.ters, s.dal, s.curl_l, s.lead = ad, iki, sol, uc, vur, zincir, ters, dal, curl_l, lead
        b = dict(BASE); b.update(base or {}); s.K = [(0., "s", dict(b))]; s.b0 = dict(b)
        for t, ez, d in keys:
            q = dict(s.K[-1][2])
            if d == "bas": q = dict(b)
            else: q.update(d)
            s.K.append((t, ez, q))
        s.T = s.K[-1][0]
    def at(s, t, names):
        t = min(max(t, 0), s.T); i = 0
        while i < len(s.K) - 2 and t > s.K[i + 1][0]: i += 1
        t0, _, a = s.K[i]; t1, ez, b = s.K[i + 1]; u = (t - t0) / (t1 - t0); k = ease(ez, u); out = {}
        for n in names:
            if n in ("b", "bl"):
                en = {"b": "e", "bl": "el"}[n]; q0, q1 = fr_(a[n], a[en]).to_quaternion(), fr_(b[n], b[en]).to_quaternion(); M = q0.slerp(q1, k).to_matrix(); out[n] = M.col[2].copy(); out[en] = M.col[1].copy()
            elif n in ("e", "el"): pass
            elif n in ("g", "gl"):
                C = V((0, 1.36, 0)); p, q = V(a[n]) - C, V(b[n]) - C; d = p.normalized().slerp(q.normalized(), k, None) if p.angle(q) < 3.0 else p.lerp(q, k).normalized(); out[n] = C + d * lerp(p.length, q.length, k)
            elif n in ("fl", "fr"):
                p, q = V(a[n]), V(b[n]); mv_ = (p - q).xy.length; kk = ease("s", min(1, u * 1.15)) if mv_ > .01 else k; r = p.lerp(q, kk); out[n] = (r.x, r.y, r.z, min(.1, mv_ * .35) * sin(pi * min(1, u * 1.15)) if mv_ > .01 else 0)
            elif isinstance(a[n], tuple): out[n] = V(a[n]).lerp(V(b[n]), k)
            else: out[n] = lerp(a[n], b[n], k)
        return out
OFF = {n: jp(n) - jp(J[n][0]) if J[n][0] else jp(n) for n in J}
class Cozer:
    def __init__(s): s.prev = {}
    def arm(s, sd, UC, Rc, G, b, e, nat, slack=40):
        sx = 1 if sd == "Left" else -1; b = V(b).normalized(); e = V(e).normalized(); h = cols(e * sx, b.cross(e * sx), b); gl = V((GRIP.x * sx, GRIP.y, GRIP.z)) * HS
        S = UC + Rc @ OFF[sd + "Shoulder"]
        d0 = Rc.transposed() @ (G - S); cy = max(-28, min(28, math.degrees(math.atan2(d0.z, abs(d0.x) + .25)) * .45)); cz = max(-8, min(26, math.degrees(math.atan2(d0.y, .45)) * .4))
        Rs = Rc @ Ry(-sx * cy) @ Rz(sx * cz); U = S + Rs @ (OFF[sd + "UpperArm"] * 1.32)
        # kabzanın avuçta kayma payı: bileğin kırılmaması için el, namluya göre en çok slack derece yatar
        best = None
        for sl in range(-slack, slack + 1, 10):
            hh = Matrix.Rotation(math.radians(sl), 3, h.col[1]) @ h; W = G - hh @ gl; D = W - U; L = max(.12, min(D.length, (UL + LL) * .998)); d = D.normalized(); a = (UL ** 2 - LL ** 2 + L * L) / (2 * L); r = math.sqrt(max(0, UL ** 2 - a * a))
            u = (nat - d * nat.dot(d)).normalized(); w = d.cross(u)
            for k in range(20):
                an = TAU * k / 20; p = u * cos(an) + w * sin(an); E = U + d * a + p * r; f = (U + d * L - E).normalized(); n = -d.cross(p); hx = hh.col[0] * sx
                bend = f.angle(hx); ue = (E - U).normalized(); Rf0 = cols(f * sx, n * -sx, (f * sx).cross(n * -sx)); q = hx.rotation_difference(f).to_matrix() @ hh; tw = math.atan2(q.col[1].dot(Rf0.col[2]), q.col[1].dot(Rf0.col[1]))
                cst = (abs(tw) / 1.7) ** 4 + 1.3 * (1 - cos(an)) * (.3 + r / UL) + (bend / .9) ** 4 + abs(sl) * .004
                lo = Rc.transposed() @ (E - UC); cst += 6 * max(0, .2 - sx * lo.x) if lo.z < .16 else 0
                pv = s.prev.get(sd)
                if pv: cst += 5 * (1 - p.dot(pv[0])) * (.25 + r / UL) + ((sl - pv[1]) / 22) ** 2
                if best is None or cst < best[0]: best = (cst, sl, p, E, f, n, hh, bend, tw, W, D.length - L, ue, Rf0, q, U, Rs)
        c, sl, p, E, f, n, hh, bend, tw, W, short, ue, Rf0, q, U, Rs = best; s.prev[sd] = (p, sl)
        Ru = cols(ue * sx, n * -sx, (ue * sx).cross(n * -sx)); Rf = Matrix.Rotation(tw * .72, 3, f) @ Rf0; Ru = Matrix.Rotation(tw * .2, 3, ue) @ Ru
        return dict(S=Rs, U=Ru, F=Rf, H=hh, bend=math.degrees(bend), tw=math.degrees(tw) * .28, short=short, sl=sl, up=U, el=E, wr=W)
def bl_dal(K): return K.sol != 'bos' and K.uc > .3 and K.iki is None
def solve(K, t, cz):
    A = K.at(t + K.lead, ("h", "hy", "hp", "hr", "fl", "fr")); B = K.at(t + K.lead * .5, ("ty", "tp", "tr", "ly", "lp")); C = K.at(t, ("g", "b", "gl", "bl")); r = {}
    F = K.at(t, ("fl", "fr"))
    Rh = Ry(A["hy"]) @ Rx(A["hp"]) @ Rz(A["hr"]); hip = V(OFF["Hips"]) + A["h"]
    for sd, q in (("Left", "fl"), ("Right", "fr")):   # bacak yetişmezse kalça iner
        x, z, yw, lf = F[q]; U = hip + Rh @ OFF[sd + "UpperLeg"]; an = V((x, ANK + lf, z)); hd = V((U.x - x, 0, U.z - z)).length; mx = math.sqrt(max(.05, ((THI + SHI) * .985) ** 2 - hd * hd)) + ANK + lf
        if U.y > mx: hip.y -= U.y - mx
    P_ = {"Hips": hip}; W = {"Hips": Rh}; Rt = Rh
    for n, k in (("Spine", .25), ("Chest", .35), ("UpperChest", .4)):
        par = J[n][0]; P_[n] = P_[par] + W[par] @ OFF[n]; Rt = Rt @ Ry(B["ty"] * k) @ Rx(B["tp"] * k) @ Rz(B["tr"] * k); W[n] = Rt.copy()
    UC = P_["UpperChest"]; Rl = Ry(B["ly"]) @ Rx(B["lp"]); qn = W["UpperChest"].to_quaternion(); ql = Rl.to_quaternion(); an = qn.rotation_difference(ql).angle; ql = qn.slerp(ql, min(1, 1.15 / max(an, .01)))
    W["Neck"] = qn.slerp(ql, .4).to_matrix(); W["Head"] = ql.to_matrix(); P_["Neck"] = UC + W["UpperChest"] @ OFF["Neck"]; P_["Head"] = P_["Neck"] + W["Neck"] @ OFF["Head"]
    Rc = W["UpperChest"]; G, b, e = C["g"], C["b"], C["e"]; G0 = G.copy(); hands = [("Right", 0)] + ([("Left", K.iki if not callable(K.iki) else K.iki(t))] if K.iki is not None else [])
    S = {sd: UC + Rc @ (OFF[sd + "Shoulder"] + OFF[sd + "UpperArm"] * 1.32) for sd in ("Left", "Right")}
    def pull(G, b, e, hs):
        for _ in range(14):
            for sd, off in hs:
                sx = 1 if sd == "Left" else -1; bb = -b if (K.ters and sd == "Left" and K.iki is not None) else b; wr = G + b * off - e * GRIP.x * HS - bb.cross(e * sx) * GRIP.y * HS; D = wr - S[sd]; m = (UL + LL) * 1.02
                if D.length > m: G = G - D.normalized() * (D.length - m)
        return G
    G = pull(G, b, e, hands)
    lo = -K.dal - G.y   # namlu ucu yere en çok K.dal kadar girer
    if b.y * K.uc < lo and K.uc > .3: hz = V((b.x, 0, b.z)).normalized(); sy = max(-.98, lo / K.uc); b = hz * math.sqrt(1 - sy * sy) + V((0, sy, 0)); e = (e - b * e.dot(b)).normalized()
    if bl_dal(K): 
        g2, b2 = C["gl"], C["bl"]; l2 = -K.dal - g2.y
        if b2.y * K.uc < l2: hz = V((b2.x, 0, b2.z)).normalized(); sy = max(-.98, l2 / K.uc); C["bl"] = hz * math.sqrt(1 - sy * sy) + V((0, sy, 0)); C["el"] = (C["el"] - C["bl"] * C["el"].dot(C["bl"])).normalized()
    def kac(G, b, e):   # namlu gövdeye / başa girmez: en derin nokta dışarı itilir (yön yumuşak döner)
        if K.uc < .8: return b, e
        hc = P_["Head"] + W["Head"] @ V((0, .13, 0)); b0 = b.copy()
        for _ in range(14):
            best = None
            for k in range(3, 20):
                s_ = K.uc * k / 19; p = G + b * s_; lo_ = Rc.transposed() @ (p - UC); q = V((lo_.x / .26, 0, lo_.z / .19))
                if -.3 < lo_.y < .16 and q.length < 1.12 and q.length > 1e-3: dp = (1.12 - q.length) * .22; n = Rc @ V((q.x / .26, 0, q.z / .19)).normalized()
                elif (p - hc).length < .17: dp = .17 - (p - hc).length; n = (p - hc).normalized()
                else: continue
                if best is None or dp > best[0]: best = (dp, n, s_)
            if best is None: break
            b = (b + best[1] * best[0] * .9 / max(best[2], .25)).normalized()
        return b, (e - b * e.dot(b)).normalized()
    b, e = kac(G, b, e)
    nat = lambda sx: (Rc @ V((sx * .55, -.8, -.35))).normalized()
    ar = {"Right": cz.arm("Right", UC, Rc, G, b, e, nat(-1))}
    if K.iki is not None: ar["Left"] = cz.arm("Left", UC, Rc, G + b * hands[1][1], -b if K.ters else b, e, nat(1)); GL = G + b * hands[1][1]; bl, el = b, e
    else: bl, el = C["bl"], C["el"]; GL = pull(C["gl"], bl, el, [("Left", 0)]); ar["Left"] = cz.arm("Left", UC, Rc, GL, bl, el, nat(1))
    for sd in ("Left", "Right"):
        a = ar[sd]; W[sd + "Shoulder"], W[sd + "UpperArm"], W[sd + "LowerArm"], W[sd + "Hand"] = a["S"], a["U"], a["F"], a["H"]
        x, z, yw, lf = F["fl" if sd == "Left" else "fr"]; U = hip + Rh @ OFF[sd + "UpperLeg"]; an = V((x, ANK + lf, z)); D = an - U; L = min(D.length, (THI + SHI) * .999); d = D.normalized(); Rf = Ry(yw); fw = Rf @ V((0, .15, 1)); p = (fw - d * fw.dot(d)).normalized()
        c = (THI ** 2 - SHI ** 2 + L * L) / (2 * L); kn = U + d * c + p * math.sqrt(max(0, THI ** 2 - c * c)); th = (kn - U).normalized(); sh = (an - kn).normalized()
        for n, dr in (("UpperLeg", th), ("LowerLeg", sh)): yy = -dr; xx = yy.cross(fw).normalized(); W[sd + n] = cols(xx, yy, xx.cross(yy))
        W[sd + "Foot"] = Rf; W[sd + "Toes"] = Rf; P_[sd + "Foot"] = an; P_[sd + "LowerLeg"] = kn; P_[sd + "UpperLeg"] = U
    for n in W: r[n] = (W[J[n][0]].transposed() @ W[n]).to_quaternion() if J[n][0] else W[n].to_quaternion()
    # silah kemiği: elde dönme payı (namlu yönü korunur)
    wf = fr_(b, e); r["SilahSag"] = (W["RightHand"].transposed() @ wf).to_quaternion(); r["SilahSol"] = (W["LeftHand"].transposed() @ fr_(bl, el)).to_quaternion()
    return r, hip - V(OFF["Hips"]), dict(G=G, b=b, e=e, GL=GL, bl=bl, el=el, ar=ar, P=P_, W=W, pull=(G - G0).length, foot=(F["fl"], F["fr"]))
def armature_silah():
    """ortak iskelet + ellerin ucunda silah kemikleri"""
    for s_, n in (("Right", "SilahSag"), ("Left", "SilahSol")): h = jp(s_ + "Hand"); sx = 1 if s_ == "Left" else -1; J[n] = (s_ + "Hand", h.x + GRIP.x * sx, h.y + GRIP.y, h.z + GRIP.z); OFF[n] = V((GRIP.x * sx, GRIP.y, GRIP.z))
    return armature()
def yumruk(side, k=1.0):   # kabzayı saran parmaklar
    sx = 1 if side == "Left" else -1; d = {}
    for f in FINGERS[1:]:
        for sg, a in (("Proximal", 66), ("Intermediate", 86), ("Distal", 62)): d[side + f + sg] = [(Z, -sx * a * k)]
    d[side + "ThumbMetacarpal"] = [(Z, -sx * 34 * k), (Y, sx * -8 * k)]; d[side + "ThumbProximal"] = [(Y, sx * 52 * k), (Z, -sx * 8 * k)]; d[side + "ThumbDistal"] = [(Y, sx * 40 * k)]; return d
def iyilestir(K):
    """keskin kenar yönü: vuruş DIŞI ana pozlarda namlu ekseni çevresinde serbest -> bilek kırılmayacak dönüşü seçer; vuruşta en çok 20 derece"""
    if K.uc < .3 or K.sol == "pence": return
    bz = K.K[0][2]; T0 = K.T
    def coz(q, serbest, ref, key, w=.35, pay=20):
        gb, ge = ("b", "e") if key == "Right" else ("bl", "el"); b0, e0 = V(q[gb]).normalized(), V(q[ge]); e0 = fr_(b0, e0).col[1]; best = None
        for dg in (range(-180, 180, 12) if serbest else range(-pay, pay + 1, 10)):
            e = Matrix.Rotation(math.radians(dg), 3, b0) @ e0; q2 = dict(q); q2[ge] = tuple(e); k = Klip("x", K.iki, [(1, "l", q2)], K.sol, q2, K.uc, ters=K.ters, dal=K.dal, lead=0); _, _, inf = solve(k, 0, Cozer()); c = .5 * (dg / 90) ** 2
            for sd, a in inf["ar"].items():
                if key == sd or K.iki is not None: c += (a["bend"] / 48) ** 4 + (a["tw"] / 22) ** 4
            if ref is not None: r_ = b0.to_track_quat("Z", "Y"); c += w * (1 - e.dot(fr_(b0, ref).col[1]))
            if best is None or c < best[0]: best = (c, tuple(e))
        return best[1]
    ks = [("Right", "e")] + ([("Left", "el")] if K.sol != "bos" and K.iki is None else [])
    for key, ge in ks:
        eb = coz(bz, True, None, key); old = bz[ge]
        for i, (t, ez, q) in enumerate(K.K):
            if q[ge] == old and q["b"] == bz["b"] and i in (0, len(K.K) - 1): q[ge] = eb
        for i, (t, ez, q) in enumerate(K.K[1:-1], 1):   # vuruştan sonra kenar yönü korunur (silah elde dönmez)
            pq = K.K[i - 1][2]; dq = fr_(pq[key == "Right" and "b" or "bl"], pq[ge]).to_quaternion(); bb = V(q[key == "Right" and "b" or "bl"]).normalized(); tas = (V(pq[key == "Right" and "b" or "bl"]).normalized().rotation_difference(bb)) @ dq.to_matrix().col[1]
            q[ge] = coz(q, ez not in ("i", "l") and not (K.K[i - 1][1] in ("i", "l") and dq.to_matrix().col[2].angle(bb) < .8), tuple(tas), key, 1.2 if K.K[i - 1][1] in ("i", "l") else .4, 20 if ez in ("i", "l") else 50)
def bake(arm, K, curl_r=1.0):
    iyilestir(K)
    act = bpy.data.actions.new(K.ad); arm.animation_data_create(); arm.animation_data.action = act; act.use_fake_user = True
    if hasattr(act, "slots") and False: pass
    fing = {}; fing.update(yumruk("Right", curl_r)); fing.update(yumruk("Left", 1.0 if K.iki is not None or K.sol != "bos" else K.curl_l)); fing_q = {}
    for n, l in fing.items():
        q = Quaternion()
        for ax, dg in l: q = Quaternion(V(ax), math.radians(dg)) @ q
        fing_q[n] = q
    N = round(K.T * FPS); cz = Cozer(); pose(arm, {}); L = []; pq = {}
    for b in arm.pose.bones:
        if b.name in GROW: b.keyframe_insert("scale", frame=0)
    solve(K, 0, cz)
    for f in range(N + 1):
        r, hp, inf = solve(K, f / FPS, cz); L.append(inf)
        for n, q in list(r.items()) + (list(fing_q.items()) if f in (0, N) else []):
            if n in pq and pq[n].dot(q) < 0: q = -q
            pq[n] = q; pb = arm.pose.bones[n]; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
            if n.startswith("Silah"): pb.scale = (1 / HS,) * 3; pb.keyframe_insert("scale", frame=0) if f == 0 else None
        pb = arm.pose.bones["Hips"]; pb.location = hp; pb.keyframe_insert("location", frame=f)
    for fc in act.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    return L
def olc(K, L):
    """sayılar: vuruş anı, menzil, yay, bilek, ayak kayması, gövdeye değme"""
    tip = [q["G"] + q["b"] * K.uc for q in L]; tipl = [q["GL"] + q["bl"] * K.uc for q in L] if K.sol != "bos" else None; n = len(L); v = [0] + [(tip[i] - tip[i - 1]).length * FPS for i in range(1, n)]
    vl = [0] + [(tipl[i] - tipl[i - 1]).length * FPS for i in range(1, n)] if tipl else v; m = max(max(v), max(vl)); hz = [i for i in range(n) if max(v[i], vl[i]) > .45 * m and (not K.vur or abs(i / FPS - K.vur) < .2)] or [round((K.vur or 0) * FPS)]; hit = round(K.vur * FPS) if K.vur else hz[len(hz) // 2]
    ya = [math.degrees(math.atan2(tip[i].x, tip[i].z)) for i in hz]; un = [ya[0]]
    for a in ya[1:]: un.append(un[-1] + (a - un[-1] + 180) % 360 - 180)
    ed = [L[i]["e"].dot((tip[i] - tip[i - 1]).normalized()) for i in hz if i]; slide = 0
    for k in (0, 1):
        for i in range(1, n):
            a, b = L[i]["foot"][k], L[i - 1]["foot"][k]
            if a[3] < .004 and b[3] < .004: slide = max(slide, (V(a[:2]) - V(b[:2])).length)
    clip = 9
    for q in L:
        for (g, b) in ((q["G"], q["b"]),) + (((q["GL"], q["bl"]),) if tipl else ()):
            for k in range(3, 20):
                p = g + b * K.uc * k / 19; Rc = q["W"]["UpperChest"]; lo = Rc.transposed() @ (p - q["P"]["UpperChest"]); clip = min(clip, (V((lo.x / .24, 0, lo.z / .17)).length - 1) * .2 if -.3 < lo.y < .16 else 9, (p - (q["P"]["Head"] + q["W"]["Head"] @ V((0, .13, 0)))).length - .14)
    A = [a for q in L for a in q["ar"].values()]
    sic = max(math.degrees(L[i]['b'].angle(L[i - 1]['b'])) for i in range(1, n))
    d = dict(sicrama=round(sic), ad=K.ad, sure=round(K.T, 2), vurus=round(hit / FPS, 2), pencere=[round(hz[0] / FPS, 2), round(hz[-1] / FPS, 2)], zincir=K.zincir or round(min(K.T, hit / FPS + .45), 2), menzil=round(max(V((q_.x, q_.z)).length for i in hz for q_ in ((tip[i],) if not tipl else (tip[i], tipl[i])) if K.uc < .8 or q_.z > 0 or K.sol == 'bos'), 2), yay=round(max(un) - min(un)), uc_y=round(min(t.y for t in tip), 2), kenar=round(sum(ed) / max(1, len(ed)), 2),
             bilek=round(max(max(a["bend"], abs(a["tw"])) for a in A)), bilek_vurus=round(max(max(a["bend"], abs(a["tw"])) for i in range(max(0, hit - 2), min(n, hit + 2)) for a in L[i]["ar"].values())), kisa=round(max(a["short"] for a in A), 3), cekme=round(max(q["pull"] for q in L), 2), ayak=round(slide, 4), govde=round(clip, 2))
    return d
