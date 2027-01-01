"""Yaratik betiklerinin ortak boya / bacak / cikis yardimcilari (kit.py ustune)."""
from kit import *


def C(h):
    """'#rrggbb' -> 0..1"""
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mix(a, b, t):
    t = np.asarray(t, float)
    return a + (b - a) * (t[:, None] if t.ndim == 1 else t)


def tones(v, cols, th, soft=0.02):
    """boyali kademeler: cols[0] en koyu; th esikleri"""
    out = np.repeat(np.asarray(cols[0])[None], len(v), 0)
    for c, t in zip(cols[1:], th):
        out = mix(out, np.asarray(c), sstep(t - soft, t + soft, v))
    return out


def light_val(t, nz=0.16, sc=1.0, seed=0):
    """boyaci isigi: oyukluk + yukari bakan yuz + kenar + el firca titresimi"""
    P = t["P"]; n = fbm(P, 0.8 * sc, 3, seed) * 0.6 + fbm(P * (1, 1, 2.5), 2.6 * sc, 2, seed + 5) * 0.4
    return 0.62 * t["ao"] + 0.20 * (t["N"][:, 2] * 0.5 + 0.5) + 0.35 * np.clip(t["curv"], -0.5, 0.5) + nz * (n - 0.5) * 2 + 0.1


def mirror_bones(B, names):
    """.R kemiklerinden .L uret"""
    out = list(B)
    for n, h, t, p in B:
        if n.endswith(".R") and n[:-2] in names:
            out.append((n[:-2] + ".L", (-h[0], h[1], h[2]), (-t[0], t[1], t[2]), p[:-2] + ".L" if p.endswith(".R") else p))
    return out


def sides():
    return (("R", 1), ("L", -1))


def leg(p, b1, b2, b3, pivot, off, pitch=0.0, yaw=0.0, pole=(0, 1, 0.3), roll=0.0):
    """ayak: pivot = parmak dibi (yerde); pitch < 0 topuk kalkar. Pivot dunyada off kadar otelenir."""
    q = qz(yaw) @ qx(pitch) @ qy(roll); r = p.r; pv = V(pivot)
    p.ik2(b1, b2, pv + V(off) + q @ (r.H[b3] - pv), pole); p.orient(b3, q)


def gait_foot(t, off, stance, a, lift, heel=25):
    """-> (dy, dz, pitch, basiyor). basan ayak sabit hizla geri gider = yerde kaymaz"""
    u = (t - off) % 1.0
    if u < stance:
        k = u / stance
        return a - 2 * a * k, 0.0, -heel * sstep(0.75, 1.0, k) * 0.0, True
    k = (u - stance) / (1 - stance); e = k * k * (3 - 2 * k)
    return -a + 2 * a * e, lift * math.sin(math.pi * k) ** 0.8, -heel * math.sin(math.pi * min(1, k * 1.3)) if k < 0.77 else 0.0, False


def grounded(pose0, o, ts, body, head, lever, margin=0.08, param="hp"):
    """govde / cene yere girmesin: kalcayi ve basi gereken kadar kaldirip pozu yeniden coz (ayaklar IK ile yerinde kalir)"""
    if o.get("under", 0) > 0.5:
        return pose0(o, ts)
    o = dict(o)
    for _ in range(4):
        p = pose0(o, ts)
        lo = min((p.X(b) @ V(q)).z for b, q in body) if body else 9
        lh = min((p.X(b) @ V(q)).z for b, q in head) if head else 9
        if lo > margin - 0.02 and lh > margin - 0.02:
            break
        if lo < margin:
            o["hz"] = o.get("hz", 0) + (margin - lo); lh += margin - lo
        if lh < margin:
            o[param] = o.get(param, 0) + math.degrees((margin - lh) / lever)
    return p


def split_mouth(P, T, W, ix, mz, y0, y1, zlo, zhi, up_pt, dn_pt, xw, close=0.15, rng=0.9, r0=None, r1=None, half=None):
    """agiz yarigi: bagli bilesenle ust (head) / alt (jaw) ayir, dudaklari kapat. -> P, W, ic maskesi"""
    dz = P[:, 2] - mz(P[:, 0], P[:, 1]); cm = components(P, T, (P[:, 1] > y1) & (np.abs(P[:, 0]) < xw)); cu = cm[near(P, up_pt)]; cd = cm[near(P, dn_pt)]; assert cu != cd and cu >= 0 and cd >= 0, ("agiz bagli", cu, cd)
    fr = (P[:, 1] > y0) & (np.abs(P[:, 0]) < xw); up = np.where(cm >= 0, cm == cu, fr & (dz > 0)) & (P[:, 2] < zhi); dn = np.where(cm >= 0, cm == cd, fr & (dz <= 0)) & (P[:, 2] > zlo)
    k = sstep(y0, y1 + 0.2, P[:, 1])[:, None]; ks = k * sstep(zlo, zlo + (mz(0, 99.0) - zlo) * 0.55, P[:, 2])[:, None]; H = np.zeros(W.shape[1]); H[ix["head"]] = 1; J = np.zeros(W.shape[1]); J[ix["jaw"]] = 1
    W = np.where(up[:, None], W * (1 - k) + H * k, W); W = np.where(dn[:, None], W * (1 - ks) + J * ks, W); P = P.copy(); s = np.where(up, 1.0, np.where(dn, -1.0, 0)); nr = vnormals(P, T)
    ic = ((cm == cu) | (cm == cd)) & (np.abs(dz) < rng) & (nr[:, 2] * s < -0.25)
    if half is not None:          # yarik yari yuksekligi bilinen agiz: dudaklar tam ortada bulusur
        h = half(P); P[:, 2] -= s * (h + 0.03) * np.exp(-np.maximum(0, np.abs(dz) - h) / 0.4) * sstep(0.45, 0.75, P[:, 1]); return P, W, ic.astype(float), dz
    P[:, 2] -= s * close * np.exp(-np.abs(dz) / 0.35) * sstep(y0 if r0 is None else r0, y1 + 0.6 if r1 is None else r1, P[:, 1]); return P, W, ic.astype(float), dz


def oyma_alani(sc, P):
    """negatif = agiz oymasinin yuzeyi (ic), pozitif = dis kabuk. Kapatma oncesi koselerle cagrilir."""
    h = np.full(len(P), 1e3); c = np.full(len(P), 1e3)
    for q in sc.pr:
        if q["op"] == "add":
            h = smin(h, q["fn"](P), q["k"])
        else:
            c = np.minimum(c, q["fn"](P))
    return np.clip(np.abs(c) - np.abs(h), -2, 2), h


def slip_test(rig, name, bones, speed, stance, offs, n):
    """basan ayak (kemik basi) geri hizi = yer hizi mi: en buyuk fark (m/kare)"""
    fr = rig.frames[name]; w = 0.0
    for b, off in zip(bones, offs):
        pr = None
        for f in range(n):
            u = (f / n - off) % 1.0; u2 = ((f + 1) / n - off) % 1.0; x = fr[f].head(b)
            if pr is not None:
                w = max(w, abs((x.y - pr.y) + speed / FPS), abs(x.x - pr.x), abs(x.z - pr.z))
            pr = x if (u < stance and u2 < stance and u2 > u) else None
    rig.info[name]["ayak_kaymasi_m_kare"] = round(w, 4)
    return w


def olcekle(M, rig, arm, s):
    """birim uzayinda kurulan yaratigi metreye indirir (ag, kemik, konum egrileri, hizlar)"""
    M.P = M.P * s; M.obj.data.vertices.foreach_set("co", M.P.ravel()); M.obj.data.update(); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for b in arm.data.edit_bones:
        b.use_connect = False
    for b, (h, t) in {b.name: (b.head.copy(), b.tail.copy()) for b in arm.data.edit_bones}.items():
        arm.data.edit_bones[b].head = h * s; arm.data.edit_bones[b].tail = t * s
    bpy.ops.object.mode_set(mode='OBJECT')
    for a in bpy.data.actions:
        for fc in a.fcurves:
            if fc.data_path.endswith("location"):
                n = len(fc.keyframe_points); c = np.zeros(n * 2, np.float32); fc.keyframe_points.foreach_get("co", c); c[1::2] *= s; fc.keyframe_points.foreach_set("co", c); fc.update()
    for k in rig.info.values():
        for q in ("ground_speed_mps", "min_z_m", "ik_uzama_m", "ayak_kaymasi_m_kare"):
            if q in k:
                k[q] = round(k[q] * s, 4)


def finalize(ad, M, rig, arm, d, mats, extra):
    """malzeme ata, agirlik kontrolu, glb + blend + bilgi"""
    low = rig.check(M.P, M.Wn, M.bn); log("en alt nokta", {k: (v, rig.lowb[k]) for k, v in low.items()})
    s = extra.pop("olcek", 1.0)
    if s != 1.0:
        olcekle(M, rig, arm, s)
    glb = os.path.join(d, ad + ".glb"); export_glb(glb, [arm, M.obj])
    blend = os.path.join(d, ad + ".blend")
    if os.path.exists(blend + "1"):
        bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=blend)
    P = M.P
    info = {"ad": ad, "ucgen": int(len(M.T)), "kemik": len(M.bn), "malzeme": len(M.obj.data.materials), "en_yuksek_m": round(float(P[:, 2].max()), 2),
            "en_m": round(float(np.ptp(P[:, 0])), 2), "boy_uzunluk_m": round(float(np.ptp(P[:, 1])), 2), "eksen": "glTF +Y yukari, on -Z; 1 birim = 1 m", "fps": 30,
            "klipler": rig.info, "sk_kareleri": {k: v.get("release_frame") for k, v in rig.info.items() if k.startswith("sk_")}, "kemikler": M.bn}
    info.update(extra); write_info(d, info); log("BITTI", ad, len(M.T), "ucgen", len(M.bn), "kemik", round(os.path.getsize(glb) / 1e6, 1), "MB")


def eye_part(parts, c, r, look, bone, up=(0, 0, 1), seg=14, rings=10, tag="eye"):
    """goz kuresi; loc = (bakis eksenine aci/pi, yerel x, yerel z)"""
    look = unit(look); rt = unit(np.cross(look, np.asarray(up, float))); u = np.cross(rt, look); P = []; F = []; loc = []
    for i in range(rings + 1):
        a = math.pi * i / rings * 0.72
        for j in range(seg):
            b = 2 * math.pi * j / seg; d = look * math.cos(a) + (rt * math.cos(b) + u * math.sin(b)) * math.sin(a)
            P.append(np.asarray(c) + d * r); loc.append((a, math.sin(a) * math.cos(b), math.sin(a) * math.sin(b)))
    for i in range(rings):
        for j in range(seg):
            j2 = (j + 1) % seg; q = [i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j]
            if i:
                F.append((q[0], q[2], q[1]))
            F.append((q[0], q[3], q[2]))
    P = np.array(P); F = np.array(F); parts.add(P, fix_wind(P, F), tag, bone, loc)


def lid_part(parts, c, r, look, bone, tag, up=(0, 0, 1), a0=0.0, seg=12, th=0.08, span=1.0):
    """ust goz kapagi: bakis ekseninin ustunu orten kure dilimi (goz kuresiyle es merkezli). Kemik +X ekseninde doner."""
    look = unit(look); rt = unit(np.cross(look, np.asarray(up, float))); u = np.cross(rt, look); P = []; loc = []; n = 7; F = []
    for s, rr in ((0, r + th), (1, r - 0.02)):
        for i in range(n + 1):
            el = a0 + (math.radians(125) - a0) * i / n       # 0 = tam karsi, 90 = tepe
            for j in range(seg + 1):
                az = math.radians(-92 + 184 * j / seg) * span
                d = rt * math.sin(az) + (look * math.cos(el) + u * math.sin(el)) * math.cos(az)
                P.append(np.asarray(c) + d * rr); loc.append((i / n, j / seg, s))
    m = (n + 1) * (seg + 1)
    for s in (0, 1):
        for i in range(n):
            for j in range(seg):
                a = s * m + i * (seg + 1) + j; q = [(a, a + 1, a + seg + 2), (a, a + seg + 2, a + seg + 1)]; F += q if s == 0 else [x[::-1] for x in q]
    for j in range(seg):
        F += [(j, m + j, m + j + 1), (j, m + j + 1, j + 1)]
    P = np.array(P); F = np.array(F); ct = P[F].mean(1); nr = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    if (nr[:40] * (ct[:40] - np.asarray(c))).sum() < 0:
        F = F[:, ::-1]
    parts.add(P, F, tag, bone, loc)
