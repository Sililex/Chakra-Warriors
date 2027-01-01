"""Köy dışı ağaç türleri (CW04 kume.csv): meşe, kestane, incir, akçaağaç, söğüt, ladin, servi, rüzgâr çamı, kuru çam, eğik çam,
bambu, dev kök. Her tür 3 varyant: A tam, B eğik/asimetrik, C kırık/yaşlı. ("geniş yaprak" = doğa ajanının tree_broadleaf'i.)

Kaynak: refs/cw04/flora/_sheet.jpg (Ölüm Ormanı, Ateş ülkesi orman örtüsü, Kar ülkesi iğne yapraklıları, Son Vadi yosunlu kaya,
Bambu köyü) + refs/konoha_kat/forest: anime ağacı = belirgin gri-kahve gövde, yayılan kökler, taç birkaç yuvarlak küme
(üst açık / alt koyu, kümeler arası dallar görünür); karlı bölge iğne yapraklısı koyu mavi-yeşil, katlı.

Yapı (paket kuralı §7): dipte 3 payanda kök zeminin altına iner; gövde 3 doğru parçası = iki kırılma; 3 ana dal gövdeden
çıkar; 4-8 taç kütlesi, her biri bir dalın ucunda (dal ucu kümenin içinde biter). İç dolgu kabuğu yok (_flora_kit.clump).
Çarpışma: gövde parçaları boyunca yön verilmiş silindir (-colonly); yerden 4,5 m altında başlayan kalın ana dal kendi
silindiriyle; yaprak ve ince dalda fizik yok. LOD1 = aynı kemiklere bağlı ikinci mesh "<ad>_lod1" (<=1,2k üçgen).
Hareket: kümeler / dallar kemikle 3 sn kusursuz döngü (aksiyon <ad>_loop). Dev kök yapraksız -> sabit.

Kullanım: blender -b --python flora_agac.py -- <tur> [tur...]   (tur: mese kestane incir akcaagac sogut ladin servi
ruzgar_cami kuru_cam egik_cam bambu dev_kok | all)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F

V = Vector
BUDGET = 6000; BUDGET_LOD = 1200


def polyline(pts, per):
    """doğru parçalarından nokta dizisi (kırılmalar keskin kalsın): her parçaya per ara nokta."""
    out = [V(pts[0])]
    for a, b in zip(pts[:-1], pts[1:]):
        for i in range(1, per + 1):
            out.append(V(a).lerp(V(b), i / per))
    return out


def along(pts, z):
    """polyline üzerinde z yüksekliğindeki nokta"""
    for a, b in zip(pts[:-1], pts[1:]):
        if a.z <= z <= b.z:
            t = (z - a.z) / max(1e-6, b.z - a.z)
            return a.lerp(b, t)
    return pts[-1].copy()


def finish_tree(name, root, rig, duo, mats, cols, wind_amp, extra_report=""):
    rig.done()
    duo.build(root, name, mats, rig)
    for (cn, p0, p1, r) in cols:
        F.col_cyl(root, name + "_" + cn, p0, p1, r)
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
    rnd2 = random.Random(hash(name) & 0xffff)
    ph = {b: rnd2.uniform(0, 6.28) for b in names}

    def pose(f, p):
        out = {}
        for b in names:
            out[b] = N.wind_rot(p, wind_amp.get(b[:2], wind_amp.get("*", 2.0)), ph[b], 1, 2, 0.3)
        return out
    rig.animate(F.LOOP, pose)
    return F.report(name, root, rig, F.LOOP)


# =====================================================================================================================
def broad(name, var, sp, scale=1.0):
    """Geniş taçlı ağaç. sp: H, tr (gövde yarıçapı), cw (taç genişliği), nc (küme), bark, btint, leaf, ltint, cr (küme yarıçap
    oranı), branch_up, low (ilk dal yüksekliği oranı), flat (küme basıklığı), roots (yüzey kök sayısı), aerial, weep."""
    rnd = random.Random(sp["seed"] + ord(var))
    K.reset()
    root = K.root(name)
    H = sp["H"]; tr = sp["tr"]; cw = sp["cw"]
    nc = sp["nc"] - (2 if var == "C" else 0)
    btint = sp["btint"] if var != "C" else tuple(c * 0.85 for c in sp["btint"])
    m_bark = F.tex_vc_mat("M_bark_" + sp["key"], sp["bark"], btint)
    ltint = sp["ltint"] if var != "C" else tuple(c * 0.9 for c in sp["ltint"])
    m_leaf = F.leaf_mat("M_leaf_" + sp["key"], sp["leaf"], ltint)
    duo = F.Duo()
    lean = V((0, 0, 0))
    lean_dir = V((1, 0, 0)).normalized()
    if var == "B":
        ang = rnd.uniform(0, 6.28); lean_dir = V((math.cos(ang), math.sin(ang), 0))
        lean = lean_dir * H * 0.18
    # gövde: iki kırılma
    k_off1 = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * tr * 0.9
    k1 = V((0, 0, H * 0.30)) + k_off1 + lean * 0.25
    k2 = V((0, 0, H * 0.55)) - k_off1 * 0.6 + lean * 0.6 + V((-k_off1.y, k_off1.x, 0)) * 0.7
    top_z = H * sp.get("top", 0.78)
    top = V((0, 0, top_z)) + lean
    broken = var == "C"
    if broken:     # tepe kırılmış: üçüncü parça kısa, dişli uç
        top = k2.lerp(top, 0.45)
    tp = [V((0, 0, -0.6)), V((0, 0, 0.0)) + lean * 0.0, k1, k2, top]
    pts = polyline([tp[0], tp[2], tp[3], tp[4]], 3)
    radii = []
    for p in pts:
        z = p.z
        f = 1.0 - 0.55 * max(0.0, z) / H
        if z < 0.05:
            f *= 1.55
        elif z < 0.8:
            f *= 1.55 - 0.4 * z / 0.8
        radii.append(tr * f * (1.12 if var == "C" else 1.0))
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.6), (0, 0, 0.4))
    rig.bone("trunk", (0, 0, 0.4), tuple(top), "root")
    v_len = 2 * math.pi * tr / 2.0
    moss = sp.get("moss", (0.42, 0.55, 0.28))
    colf = F.bark_col(0.6, moss, 0.55 if var == "C" else 0.28)

    def w_trunk(i, t, p):
        a = max(0.0, min(1.0, (p.z - 0.4) / max(0.1, top.z - 0.4))) ** 1.3
        return {"trunk": a, "root": 1 - a}
    duo.tube(pts, radii, 0, 10, 6, w_trunk, colf, v_len, 2)
    if broken:
        F.broken_cap(duo.m0, top, top - k2, radii[-1], 0, {"trunk": 1.0}, rnd)
        F.broken_cap(duo.m1, top, top - k2, radii[-1], 0, {"trunk": 1.0}, rnd, segs=5)
    cols = [("trunk0", tp[0] + V((0, 0, 0.6)), k1, radii[1] * 0.92), ("trunk1", k1, k2, radii[len(pts) // 2] * 0.95),
            ("trunk2", k2, top, radii[-2] * 0.95)]
    # payanda kökler (3) + yüzey kökleri
    nroots = 3 + sp.get("roots", 0)
    a0 = rnd.uniform(0, 6.28)
    for i in range(nroots):
        main = i < 3
        ang = a0 + (2 * math.pi * i / 3 if main else rnd.uniform(0, 6.28))
        d = V((math.cos(ang), math.sin(ang), 0))
        L = tr * (rnd.uniform(2.0, 2.6) if main else rnd.uniform(3.5, 6.0))
        hb = tr * (1.9 if main else 0.5)
        p0 = d * tr * 0.4 + V((0, 0, hb))
        p1 = d * (tr + L * 0.35) + V((0, 0, tr * (0.55 if main else 0.12)))
        p2 = d * (tr + L) + V((0, 0, -0.55))
        rp = N.curve(p0, p2, bend=(p1 - (p0 + p2) / 2) * 1.5 + V((-d.y, d.x, 0)) * rnd.uniform(-0.3, 0.3), n=5)
        rr = [tr * k for k in ((0.85, 0.72, 0.55, 0.36, 0.2) if main else (0.32, 0.28, 0.22, 0.15, 0.06))]
        side = V((-d.y, d.x, 0))
        duo.tube(rp, rr, 0, 6, 4, lambda i_, t, p: {"root": 1.0}, colf, v_len, 1, squash=(side, 0.55 if main else 1.0),
                 lod1=main or i < 5)
    # ana dallar (3)
    centers = []
    br_cols = []
    azs = []
    for i in range(3):
        if var == "B":
            az = math.atan2(lean_dir.y, lean_dir.x) + (i - 1) * 0.95 + rnd.uniform(-0.2, 0.2)
        else:
            az = a0 + math.pi / 3 + 2 * math.pi * i / 3 + rnd.uniform(-0.25, 0.25)
        azs.append(az)
    dead = 1 if broken else -1        # C: bir ana dal ölü (çıplak, kırık uçlu)
    low = sp.get("low", 0.45)
    R = cw / 2
    merged = not sp.get("weep")          # 3. tur: birleşik taç (çekirdek + bindiren kümeler), söğüt hariç
    flat = sp.get("flat", 0.8)
    crown_base = H * low
    crown_top = (top.z + R * 0.35) if broken else H
    cz = (crown_base + crown_top) / 2 + R * 0.05
    bones_main = []
    for i, az in enumerate(azs):
        z0 = H * (low + 0.08 * i) if not broken else min(top.z - 0.5, H * (low + 0.06 * i))
        s = along(pts, z0)
        d = V((math.cos(az), math.sin(az), 0))
        up = sp.get("branch_up", 0.55)
        L = R * rnd.uniform(0.72, 0.88) * (1.15 if var == "B" else 1.0)
        e = s + d * L + V((0, 0, L * up))
        if merged:      # ana dal ucu = orta halka kümesinin merkezi (çekirdeğe bindirir)
            e = V((lean.x * 0.8, lean.y * 0.8, 0)) + d * R * rnd.uniform(0.46, 0.52) * (1.15 if var == "B" else 1.0)
            e.z = max(s.z + 0.8, cz + H * 0.03 + rnd.uniform(-0.3, 0.4))
            L = (e - s).length
        bn = "b%d" % i
        rig.bone(bn, tuple(s), tuple(e), "trunk")
        bones_main.append(bn)
        bp = N.curve(s, e, bend=V((0, 0, -0.18 * L)) + d * 0.1, n=6)
        br = tr * sp.get("br", 0.5) * rnd.uniform(0.9, 1.05)
        rr = [br * (1 - 0.72 * k / 5) for k in range(6)]
        if i == dead:
            bp = bp[:5]; rr = rr[:5]
        duo.tube(bp, rr, 0, 7, 4, lambda i_, t, p, bn=bn: {bn: t ** 1.2, "trunk": 1 - t ** 1.2}, colf, v_len, 1)
        if i == dead:
            F.broken_cap(duo.m0, bp[-1], bp[-1] - bp[-2], rr[-1], 0, {bn: 1.0}, rnd)
            # kuru çatal (yapraksız)
            for j in range(2):
                q0 = bp[2 + j]; q1 = q0 + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.3, 1.0))).normalized() * L * 0.3
                duo.tube([q0, q0.lerp(q1, 0.5), q1], [br * 0.35, br * 0.22, br * 0.08], 0, 5, 3, lambda i_, t, p, bn=bn: {bn: 1.0}, colf, v_len, 1, lod1=False)
        if s.z < 4.5 and br > 0.11:
            br_cols.append(("branch%d" % i, s, bp[3], br * 0.85))
        if i != dead:
            centers.append((bp[-1], bn, bp))
    if merged:
        return _merged_crown(name, root, rig, duo, m_bark, m_leaf, cols + br_cols, sp, var, rnd, centers, pts, top, k2, lean,
                             R, H, tr, nc, cz, crown_base, flat, broken, colf, v_len, scale)
    # alt dallar: ek kümeler (toplam nc, tepe kümesi dahil)
    extra = nc - len(centers) - (0 if broken else 1)
    k = 0
    mains = list(centers)
    while extra > 0 and mains:
        tip, bn, bp = mains[k % len(mains)]
        s = bp[3]
        az = math.atan2((tip - bp[0]).y, (tip - bp[0]).x) + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.0)
        L = R * rnd.uniform(0.38, 0.5)
        e = s + V((math.cos(az), math.sin(az), 0)) * L + V((0, 0, L * rnd.uniform(0.2, 0.6)))
        centers.append((e, bn, [s, e]))
        extra -= 1; k += 1
    if not broken:
        centers.insert(0, (top + V((0, 0, 0.3)), "trunk", None))
    # kümeler
    clumps = []
    total_cards = sp.get("cards", 1900) * scale
    tot_vol = 0
    for ci, (c, pbn, bp) in enumerate(centers):
        cr = R * sp.get("cr", 0.42) * (1.15 if ci == 0 and not broken else rnd.uniform(0.85, 1.05))
        clumps.append((c, cr, pbn, bp))
        tot_vol += cr * cr
    for ci, (c, cr, pbn, bp) in enumerate(clumps):
        cb = "c%d" % ci
        cc = c + V((0, 0, cr * 0.25))
        head = bp[-2] if (bp is not None and len(bp) > 2) else (bp[0] if bp is not None else k2)
        rig.bone(cb, tuple(head), tuple(cc), pbn)
        if bp is not None and len(bp) == 2:     # alt dal tüpü
            sb = N.curve(bp[0], bp[1], bend=(0, 0, -0.1), n=4)
            sr0 = tr * sp.get("br", 0.5) * 0.45
            duo.tube(sb, [sr0, sr0 * 0.7, sr0 * 0.45, sr0 * 0.2], 0, 5, 3, lambda i_, t, p, cb=cb, pbn=pbn: {cb: t, pbn: 1 - t}, colf, v_len, 1)
        # küme içi çatallar (dal ucu kümenin içinde biter)
        for j in range(2):
            e2 = cc + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))) * cr * 0.55
            duo.tube([c, c.lerp(e2, 0.5), e2], [tr * 0.12, tr * 0.08, tr * 0.03], 0, 4, 3, lambda i_, t, p, cb=cb: {cb: 1.0}, colf, v_len, 1, lod1=False)
        n = int(total_cards * cr * cr / tot_vol)
        rr = (cr, cr, cr * sp.get("flat", 0.8))
        dk = 0.88 if c.z < H * 0.5 else 1.0
        duo.clump(cc, rr, n, cr * sp.get("card", 0.62), 1, {cb: 1.0}, rnd, dark=dk, n1=max(14, int(n * 0.14)))
        if sp.get("weep"):
            _weep(duo, rig, cb, cc, rr, rnd, sp, n)
        if sp.get("aerial") and ci in (1, 2) and bp is not None:
            p0 = bp[2] if len(bp) > 2 else bp[0]
            for ak in range(3):     # hava kökleri: daldan sarkıp toprağa giren, dipte kalınlaşan kıvrık iplikler
                q0 = p0 + V((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), -0.1))
                qe = V((q0.x + rnd.uniform(-0.5, 0.5), q0.y + rnd.uniform(-0.5, 0.5), -0.35))
                ap = [q0.lerp(qe, k / 5) + V((0.15 * math.sin(k * 1.9 + ak), 0.12 * math.cos(k * 1.4 + ak), 0)) for k in range(6)]
                duo.tube(ap, [tr * 0.07, tr * 0.08, tr * 0.08, tr * 0.1, tr * 0.14, tr * 0.2], 0, 5, 3,
                         lambda i_, t, p: {"root": 1.0}, colf, v_len, 1, lod1=(ak == 0))
    amp = {"tr": 0.4, "b0": 0.9, "b1": 0.9, "b2": 0.9, "c0": 1.8, "*": 2.0, "h_": 3.5}
    return finish_tree(name, root, rig, duo, [m_bark, m_leaf], cols + br_cols, amp)


def _merged_crown(name, root, rig, duo, m_bark, m_leaf, cols, sp, var, rnd, mains, pts, top, k2, lean, R, H, tr, nc, cz,
                  crown_base, flat, broken, colf, v_len, scale):
    """Birleşik geniş taç (diğer ajanın _trees.py yöntemiyle aynı kural): ortada büyük ÇEKİRDEK küme, üstte tepe,
    ana dal uçlarında 3-4 orta küme, altta 2-3 küme; hepsi çekirdeğe %25-40 bindirir, komşu kümenin içine düşen kart yok.
    Her küme bir dala bağlı (çekirdek / tepe gövdeye, orta = ana dal ucu, alt = ana dalın ortasından çıkan yan dal)."""
    cl = []                                             # (merkez, yarıçap, ebeveyn kemik, dal başı, dal tüpü gerekli mi)
    core_c = V((lean.x * 0.7, lean.y * 0.7, cz))
    cl.append((core_c, R * 0.62, "trunk", along(pts, min(cz - R * 0.3, top.z - 0.2)), False))
    if not broken:
        tc = V((lean.x, lean.y, H - R * 0.5 * flat * 0.9))
        cl.append((tc, R * 0.52, "trunk", top, True))
    n_mid = max(3, (nc - 2 + 1) // 2 + 1)
    n_low = max(2 if not broken else 1, nc - 2 - n_mid)
    for (tip, bn, bp) in mains:                        # ana dal uçları = orta kümeler
        cl.append((tip, R * rnd.uniform(0.48, 0.54), bn, bp[-2], False))
    k = 0
    while sum(1 for c_ in cl if c_[2].startswith("b")) < n_mid and mains:
        tip, bn, bp = mains[k % len(mains)]; k += 1
        az = math.atan2(tip.y, tip.x) + rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.2)
        c = V((lean.x * 0.8, lean.y * 0.8, 0)) + V((math.cos(az), math.sin(az), 0)) * R * 0.48
        c.z = cz + H * 0.03 + rnd.uniform(-0.3, 0.4)
        cl.append((c, R * rnd.uniform(0.46, 0.52), bn, bp[3], True))
    for i in range(n_low):
        tip, bn, bp = mains[i % len(mains)]
        az = math.atan2(tip.y, tip.x) + math.pi / 3 * (1 if i % 2 else -1) + rnd.uniform(-0.25, 0.25)
        c = V((lean.x * 0.6, lean.y * 0.6, 0)) + V((math.cos(az), math.sin(az), 0)) * R * 0.42
        c.z = crown_base + R * 0.38 * flat + rnd.uniform(-0.1, 0.3)
        cl.append((c, R * rnd.uniform(0.42, 0.46), bn, bp[2], True))
    ells = [(c, (cr, cr, cr * flat)) for (c, cr, _, _, _) in cl]
    total_cards = sp.get("cards", 1900) * scale * 1.25          # bindirmede düşen kartları karşıla
    tot = sum(cr * cr for (_, cr, _, _, _) in cl)
    for ci, (c, cr, pbn, head, need_tube) in enumerate(cl):
        cb = "c%d" % ci
        rig.bone(cb, tuple(head), tuple(c), pbn)
        if need_tube:          # kümeye giden dal (ucu kütlenin içinde biter)
            sb = N.curve(head, c - V((0, 0, cr * 0.2)), bend=(0, 0, -0.12), n=4)
            r0 = tr * sp.get("br", 0.5) * (0.6 if pbn == "trunk" else 0.45)
            duo.tube(sb, [r0, r0 * 0.7, r0 * 0.45, r0 * 0.2], 0, 5, 3,
                     lambda i_, t, p, cb=cb, pbn=pbn: {cb: t, pbn: 1 - t}, colf, v_len, 1)
        for j in range(2):     # küme içi çatallar
            e2 = c + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))) * cr * 0.5
            duo.tube([c - V((0, 0, cr * 0.2)), c.lerp(e2, 0.5), e2], [tr * 0.12, tr * 0.08, tr * 0.03], 0, 4, 3,
                     lambda i_, t, p, cb=cb: {cb: 1.0}, colf, v_len, 1, lod1=False)
        n = int(total_cards * cr * cr / tot)
        rr = (cr, cr, cr * flat)
        dk = 0.86 if c.z < crown_base + R * 0.5 else 1.0      # alt kümeler gölgede
        duo.clump(c, rr, n, cr * sp.get("card", 0.62), 1, {cb: 1.0}, rnd, dark=dk, n1=max(14, int(n * 0.14)),
                  exclude=[e for kk, e in enumerate(ells) if kk != ci])
        if sp.get("aerial") and pbn.startswith("b") and ci < 6:
            p0 = head
            for ak in range(2):      # hava kökleri: daldan sarkıp toprağa giren, dipte kalınlaşan kıvrık iplikler
                q0 = p0 + V((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), -0.1))
                qe = V((q0.x + rnd.uniform(-0.5, 0.5), q0.y + rnd.uniform(-0.5, 0.5), -0.35))
                ap = [q0.lerp(qe, kk / 5) + V((0.15 * math.sin(kk * 1.9 + ak), 0.12 * math.cos(kk * 1.4 + ak), 0)) for kk in range(6)]
                duo.tube(ap, [tr * 0.07, tr * 0.08, tr * 0.08, tr * 0.1, tr * 0.14, tr * 0.2], 0, 5, 3,
                         lambda i_, t, p: {"root": 1.0}, colf, v_len, 1, lod1=(ak == 0))
    # bindiren kümeler ayrışmasın: küme genliği küçük (diğer ajanla aynı ders)
    amp = {"tr": 0.4, "b0": 0.7, "b1": 0.7, "b2": 0.7, "c0": 0.6, "*": 1.0}
    return finish_tree(name, root, rig, duo, [m_bark, m_leaf], cols, amp)


def _weep(duo, rig, cb, cc, rr, rnd, sp, n):
    """söğüt: kümenin alt-dış yüzünden sarkan sürgün şeritleri (dikey kartlar, kemiğe bağlı, dışa bakar)."""
    hb = "h_" + cb
    rig.bone(hb, tuple(cc), tuple(cc - V((0, 0, rr[2] * 2.2))), cb)
    for i in range(int(sp["weep"])):
        a = rnd.uniform(0, 6.28)
        d = V((math.cos(a), math.sin(a), 0))
        top = cc + V((d.x * rr[0], d.y * rr[1], 0)) * rnd.uniform(0.55, 0.9) + V((0, 0, -rr[2] * 0.15))
        L = rnd.uniform(2.2, 3.6)
        if top.z - L < 0.6:
            L = top.z - 0.6
        w = rnd.uniform(0.7, 1.0)
        side = V((-d.y, d.x, 0))
        segs = 3
        for mb, ss in ((duo.m0, segs), (duo.m1, 1)):
            prev = None
            for k in range(ss + 1):
                t = k / ss
                p = top + d * (0.25 * t * t) + V((0, 0, -L * t))
                wd = {cb: 1 - t, hb: t}
                tone = 1.0 - 0.3 * t
                cl = (tone, tone, tone)
                a_ = mb.vert(p - side * w / 2, wd, cn=d, col=cl); b_ = mb.vert(p + side * w / 2, wd, cn=d, col=cl)
                if prev:
                    mb.face((prev[0], prev[1], b_, a_), [(0, 1 - (k - 1) / ss), (1, 1 - (k - 1) / ss), (1, 1 - t), (0, 1 - t)], 1)
                prev = (a_, b_)


# =====================================================================================================================
def conifer(name, var, sp, scale=1.0):
    """İğne yapraklı. form: 'cone' (ladin: katlı koni, sarkık dallar), 'column' (servi: dar sütun), 'pad' (çam: yassı yastıklar,
    rüzgâr/eğik/kuru)."""
    rnd = random.Random(sp["seed"] + ord(var))
    K.reset()
    root = K.root(name)
    H = sp["H"]; tr = sp["tr"]; form = sp["form"]
    m_bark = F.tex_vc_mat("M_bark_" + sp["key"], sp["bark"], sp["btint"])
    leaf = sp["leaf"]
    if var == "C" and sp.get("leafC"):
        leaf = sp["leafC"]
    m_leaf = F.leaf_mat("M_leaf_" + sp["key"] + ("_C" if leaf != sp["leaf"] else ""), leaf, sp["ltint"])
    duo = F.Duo()
    wind = V((1, 0, 0))
    lean = V((0, 0, 0))
    if sp.get("lean"):
        lean = wind * H * sp["lean"]
    if var == "B":
        lean += V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * H * 0.12
    side = V((-0.0, 1, 0))
    o1 = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * tr * 0.8
    if sp.get("lean"):       # eğik / rüzgâr çamı: dip rüzgâra karşı, üst rüzgâraltına (iki kırılma)
        k1 = V((0, 0, H * 0.32)) + lean * 0.2 + o1 * 0.5
        k2 = V((0, 0, H * 0.58)) + lean * 0.65 - o1 * 0.5
    else:
        k1 = V((0, 0, H * 0.33)) + o1 + lean * 0.3
        k2 = V((0, 0, H * 0.62)) - o1 * 0.7 + lean * 0.7
    top = V((0, 0, H)) + lean
    broken = var == "C"
    if broken:
        top = k2.lerp(top, 0.55)
    pts = polyline([V((0, 0, -0.6)), k1, k2, top], 3)
    radii = [tr * ((1.5 if p.z < 0.05 else (1.5 - 0.45 * p.z / 0.8 if p.z < 0.8 else 1.0)) * (1 - 0.82 * max(0.0, p.z) / (H * 1.02))) for p in pts]
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.6), (0, 0, 0.4))
    rig.bone("trunk", (0, 0, 0.4), tuple(top), "root")
    v_len = 2 * math.pi * tr / 2.0
    colf = F.bark_col(0.6, (0.44, 0.52, 0.30), 0.5 if broken else 0.2)
    duo.tube(pts, radii, 0, 9, 6, lambda i, t, p: {"trunk": max(0.0, min(1.0, (p.z - 0.4) / max(0.1, top.z - 0.4))) ** 1.2,
                                                    "root": 1 - max(0.0, min(1.0, (p.z - 0.4) / max(0.1, top.z - 0.4))) ** 1.2}, colf, v_len, 2)
    if broken:
        F.broken_cap(duo.m0, top, top - k2, radii[-1] * 1.6, 0, {"trunk": 1.0}, rnd)
        F.broken_cap(duo.m1, top, top - k2, radii[-1] * 1.6, 0, {"trunk": 1.0}, rnd, segs=5)
    cols = [("trunk0", V((0, 0, 0)), k1, radii[2] * 0.95), ("trunk1", k1, k2, radii[5] * 0.95), ("trunk2", k2, top, max(0.08, radii[-2]))]
    a0 = rnd.uniform(0, 6.28)
    for i in range(3):
        ang = a0 + 2 * math.pi * i / 3 + rnd.uniform(-0.3, 0.3)
        d = V((math.cos(ang), math.sin(ang), 0))
        L = tr * rnd.uniform(2.6, 3.4)
        p0 = d * tr * 0.4 + V((0, 0, tr * 1.3)); p1 = d * (tr + L * 0.4) + V((0, 0, tr * 0.2)); p2 = d * (tr + L) + V((0, 0, -0.4))
        rp = N.curve(p0, p2, bend=(p1 - (p0 + p2) / 2) * 1.5, n=5)
        duo.tube(rp, [tr * k for k in (0.7, 0.55, 0.4, 0.24, 0.1)], 0, 6, 4, lambda i_, t, p: {"root": 1.0}, colf, v_len, 1,
                 squash=(V((-d.y, d.x, 0)), 0.55))
    br_cols = []
    cards = sp.get("cards", 1900) * scale
    if form == "column":
        # 3. tur: servi = TEK birleşik alev/sütun kütlesi. Gövde boyunca %50 bindiren elipsoidler; komşunun içindeki kart
        # üretilmez -> yalnız dış yüzey kalır (yüzeyde hafif lob). Her kesit gövdeye bağlı kısa dal çatallarıyla.
        z0 = H * sp.get("z0", 0.14)
        zt = (top.z - 0.2) if broken else H * 0.97
        k = 7
        Rm = sp["R"]
        ells = []
        for ti in range(k):
            f = ti / (k - 1)
            z = z0 + (zt - z0) * f
            prof = 0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.25 + f * 0.95)) if f < 0.9 else 0.45 - (f - 0.9) * 2.5
            Lt = Rm * max(0.28, prof) * (1.0 + 0.06 * rnd.uniform(-1, 1))
            hz = (zt - z0) / (k - 1) * 1.6   # katlar birbirine gömülür: bant yok, tek sütun
            c = along(pts, min(z, top.z - 0.1)) + V((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), 0))
            if var == "B":
                c += V((-0.18, 0, 0)) * f * Rm         # B: rüzgârla hafif kıvrık sütun
            ells.append((c, (Lt, Lt * (0.92 if var == "B" else 1.0), hz)))
        for ti, (c, rr) in enumerate(ells):
            tb = "t%d" % ti
            s = along(pts, max(0.5, c.z - rr[2] * 0.5))
            rig.bone(tb, tuple(s), tuple(c + V((0, 0, rr[2] * 0.5))), "trunk")
            for j in range(3):          # gövdeden kütlenin içine kısa çatallar (yapraklar dala bağlı)
                a = rnd.uniform(0, 6.28)
                e = c + V((math.cos(a), math.sin(a), 0.3)) * rr[0] * 0.6
                duo.tube([s, s.lerp(e, 0.5), e], [tr * 0.16, tr * 0.1, tr * 0.04], 0, 4, 3, lambda i_, t, p, tb=tb: {tb: t, "trunk": 1 - t},
                         colf, v_len, 1, lod1=False)
            n = int(cards * (rr[0] * rr[2]) / sum(e_[1][0] * e_[1][2] for e_ in ells) * 1.35)
            duo.clump(c, rr, n, max(0.7, rr[0] * 0.75), 1, {tb: 1.0}, rnd, n1=max(10, n // 6), up_tilt=0.12, flat_bottom=0.98,
                      dark=0.86 if ti < 2 else 1.0, tint=sp.get("ctint", (1, 1, 1)),
                      tones=(1.0, 0.80, 0.62) if ti == len(ells) - 1 else (0.84, 0.80, 0.66),   # kesit omzunda açık halka olmasın
                      exclude=[e_ for kk, e_ in enumerate(ells) if kk != ti])
        if broken:
            for j in range(3):
                q0 = along(pts, top.z - 0.3 - j * 0.6)
                q1 = q0 + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.2)).normalized() * 0.9
                duo.tube([q0, q1], [tr * 0.12, tr * 0.03], 0, 4, 3, lambda i_, t, p: {"trunk": 1.0}, colf, v_len, 1, lod1=False)
    elif form == "cone":
        tiers = sp["tiers"]
        z0 = H * sp.get("z0", 0.22)
        zt = top.z - (0.0 if not broken else 0.0)
        tb_list = []
        for ti in range(tiers):
            f = ti / (tiers - 1)
            z = z0 + (min(zt, H * 0.92) - z0) * f
            if z > top.z - 0.4:
                break
            s = along(pts, z)
            tb = "t%d" % ti
            rig.bone(tb, tuple(s), tuple(s + V((0, 0, 1.0))), "trunk")
            tb_list.append(tb)
            if form == "cone":
                Lt = sp["R"] * (1 - f) ** 0.95 + 0.5
            else:
                Lt = sp["R"] * (0.75 + 0.35 * math.sin(math.pi * min(1.0, f * 1.15)))
            nb = 3 if ti == 0 else (4 if form == "cone" else 3)
            dead_tier = broken and ti < 2
            asym = var == "B"
            for j in range(nb):
                ang = rnd.uniform(0, 6.28) if j == 0 else ang + 2 * math.pi / nb + rnd.uniform(-0.35, 0.35)
                d = V((math.cos(ang), math.sin(ang), 0))
                if asym and d.dot(V((-1, 0, 0))) > 0.4:      # B: rüzgâr/gölge tarafında dal yok
                    continue
                L = Lt * rnd.uniform(0.85, 1.1)
                droop = sp.get("droop", 0.25)
                e = s + d * L + V((0, 0, -L * droop))
                br = tr * (0.36 if ti == 0 else 0.22) * (1 - 0.4 * f)
                bp = N.curve(s, e, bend=V((0, 0, L * 0.12)), n=4)
                duo.tube(bp, [br, br * 0.7, br * 0.42, br * 0.15], 0, 5, 3, lambda i_, t, p, tb=tb: {tb: t ** 1.1, "trunk": 1 - t ** 1.1}, colf, v_len, 1,
                         lod1=(j % 2 == 0))
                if ti == 0 and s.z < 4.5 and br > 0.1:
                    br_cols.append(("branch%d" % j, s, bp[2], br * 0.8))
                if dead_tier:
                    F.broken_cap(duo.m0, bp[-1], bp[-1] - bp[-2], br * 0.2, 0, {tb: 1.0}, rnd, segs=4)
                    continue
                if form == "cone":
                    c = s.lerp(e, 0.6) + V((0, 0, 0.18))
                    rr = (L * 0.55, L * 0.55, 0.55 + 0.16 * L)
                    n = int(cards * (L * L) / (sp["R"] ** 2 * tiers * nb * 0.45))
                    duo.clump(c, rr, max(8, n), max(0.9, L * 0.5), 1, {tb: 1.0}, rnd, n1=max(5, n // 7), up_tilt=0.3, flat_bottom=0.8,
                              dark=0.82 if ti < 2 else 1.0, tint=sp.get("ctint", (1, 1, 1)))
                else:
                    c = s.lerp(e, 0.5)
                    rr = (L * 0.75, L * 0.75, H * 0.11)
                    n = int(cards / (tiers * nb) * 1.2)
                    duo.clump(c, rr, n, max(0.8, L * 0.55), 1, {tb: 1.0}, rnd, n1=max(6, n // 6), up_tilt=0.15, flat_bottom=0.9,
                              dark=0.9 if ti < 2 else 1.0, tint=sp.get("ctint", (1, 1, 1)))
        if not broken:
            rig.bone("tip", tuple(along(pts, top.z * 0.88)), tuple(top + V((0, 0, 0.8))), "trunk")
            for i in range(2):
                c = top + V((0, 0, -0.9 + 0.7 * i))
                rr = (0.75 - 0.25 * i, 0.75 - 0.25 * i, 0.9)
                duo.clump(c, rr, int(cards * 0.03), 0.8, 1, {"tip": 1.0}, rnd, n1=6, up_tilt=0.3, tint=sp.get("ctint", (1, 1, 1)))
        else:
            # kuru sivri tepe dalları
            for j in range(3):
                q0 = along(pts, top.z - 0.3 - j * 0.6)
                q1 = q0 + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.2)).normalized() * 1.0
                duo.tube([q0, q1], [tr * 0.12, tr * 0.03], 0, 4, 3, lambda i_, t, p: {"trunk": 1.0}, colf, v_len, 1, lod1=False)
    else:   # pad: çam yastıkları
        R = sp["R"]
        npads = sp["nc"] - (2 if broken else 0)
        main = []
        dirs = []
        for i in range(3):
            if sp.get("windswept"):
                az = rnd.uniform(-0.7, 0.7)          # tüm dallar rüzgâraltına (+X)
            elif var == "B":
                az = rnd.uniform(-1.2, 1.2) + math.atan2(lean.y, lean.x)
            else:
                az = a0 + 2 * math.pi * i / 3 + rnd.uniform(-0.3, 0.3)
            dirs.append(az)
        zs = sp.get("pad_z", (0.55, 0.68, 0.8))
        for i, az in enumerate(dirs):
            z = min(top.z - 0.6, H * zs[i])
            s = along(pts, z)
            d = V((math.cos(az), math.sin(az), 0))
            L = R * rnd.uniform(0.75, 1.0) * (1.3 if sp.get("windswept") else 1.0)
            e = s + d * L + V((0, 0, L * sp.get("branch_up", 0.15)))
            bn = "b%d" % i
            rig.bone(bn, tuple(s), tuple(e), "trunk")
            bp = N.curve(s, e, bend=V((0, 0, L * 0.18)), n=6)
            br = tr * 0.42 * rnd.uniform(0.9, 1.05)
            duo.tube(bp, [br * (1 - 0.75 * k / 5) for k in range(6)], 0, 6, 4, lambda i_, t, p, bn=bn: {bn: t ** 1.2, "trunk": 1 - t ** 1.2}, colf, v_len, 1)
            if s.z < 4.5 and br > 0.11:
                br_cols.append(("branch%d" % i, s, bp[3], br * 0.85))
            main.append((bn, bp, d, L))
        pads = []
        for i in range(npads):
            if i < 3:
                bn, bp, d, L = main[i]
                c = bp[-1]; src = None
            elif i == 3 and not broken:
                bn = "trunk"; c = top + V((0, 0, 0.2)); src = None; d = V((0, 0, 0)); L = R
            else:
                bn, bp, d, L = main[i % 3]
                s = bp[2 + (i % 2)]
                az = math.atan2(d.y, d.x) + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1)
                if sp.get("windswept"):
                    az = rnd.uniform(-0.5, 0.5)
                c = s + V((math.cos(az), math.sin(az), 0)) * L * 0.42 + V((0, 0, rnd.uniform(0.2, 0.6)))
                src = s
            pads.append((c, bn, src))
        totw = 0
        rl = []
        for ci, (c, bn, src) in enumerate(pads):
            pr = R * sp.get("cr", 0.5) * 1.22 * (rnd.uniform(0.8, 0.95) if src is not None else 1.0)   # 3. tur: büyük, bindiren
            rl.append(pr); totw += pr * pr
        el_ = 1.45 if sp.get("windswept") else 1.0
        pells = [(c + V((0, 0, rl[ci] * sp.get("flat", 0.36) * sp.get("pad_lift", 0.4))), (rl[ci] * el_, rl[ci], rl[ci] * sp.get("flat", 0.36)))
                 for ci, (c, bn, src) in enumerate(pads)]
        for ci, (c, bn, src) in enumerate(pads):
            pr = rl[ci]
            cb = "c%d" % ci
            rig.bone(cb, tuple(c - V((0, 0, 0.6))), tuple(c + V((0, 0, 0.4))), bn)
            if src is not None:
                sb = N.curve(src, c, bend=(0, 0, 0.3), n=4)
                r0 = tr * 0.2
                duo.tube(sb, [r0, r0 * 0.7, r0 * 0.45, r0 * 0.2], 0, 5, 3, lambda i_, t, p, cb=cb, bn=bn: {cb: t, bn: 1 - t}, colf, v_len, 1)
            el = 1.45 if sp.get("windswept") else 1.0
            rr = (pr * el, pr, pr * sp.get("flat", 0.36))
            n = int(cards * pr * pr / totw * 1.2)
            lift = sp.get("pad_lift", 0.4)
            if sp.get("twigs"):              # yastığın içinde dal iskeleti: dal ucundan yelpaze gibi açılan ince dallar, altta görünür
                base_az = rnd.uniform(0, 6.28)
                for t_ in range(sp["twigs"]):
                    az = base_az + 2 * math.pi * t_ / sp["twigs"] + rnd.uniform(-0.3, 0.3)
                    q1 = c + V((math.cos(az) * el, math.sin(az), 0)) * pr * rnd.uniform(0.6, 0.85) + V((0, 0, rr[2] * 0.15))
                    tw = N.curve(c, q1, bend=(0, 0, 0.15), n=3)
                    r0 = tr * 0.11
                    duo.tube(tw, [r0, r0 * 0.6, r0 * 0.25], 0, 4, 3, lambda i_, t, p, cb=cb: {cb: 1.0}, colf, v_len, 1, lod1=False)
            duo.clump(c + V((0, 0, rr[2] * lift)), rr, n, pr * 0.55, 1, {cb: 1.0}, rnd, n1=max(12, n // 7), up_tilt=0.15, flat_bottom=0.95,
                      tint=sp.get("ctint", (1, 1, 1)), tones=sp.get("ptones", (1.0, 0.80, 0.62)),
                      exclude=[e_ for kk, e_ in enumerate(pells) if kk != ci])
        if broken or sp.get("stubs"):
            for j in range(sp.get("stubs", 4)):
                z = rnd.uniform(H * 0.25, H * 0.5)
                q0 = along(pts, z)
                a = rnd.uniform(0, 6.28)
                q1 = q0 + V((math.cos(a), math.sin(a), rnd.uniform(-0.1, 0.4))) * rnd.uniform(0.6, 1.4)
                duo.tube([q0, q0.lerp(q1, 0.5), q1], [tr * 0.16, tr * 0.1, tr * 0.04], 0, 4, 3, lambda i_, t, p: {"trunk": 1.0}, colf, v_len, 1, lod1=False)
    amp = {"tr": 0.35, "t0": 1.0, "ti": 2.2, "*": 1.6, "c0": 1.8, "b0": 0.8, "b1": 0.8, "b2": 0.8}
    return finish_tree(name, root, rig, duo, [m_bark, m_leaf], cols + br_cols, amp)


# =====================================================================================================================
def bamboo(name, var, scale=1.0):
    """bambu kümesi (<=4k): A 11 sap; B tek yana yatık; C yaşlı (sararmış, 3 kırık sap, seyrek yaprak).
    Bambu ot olduğu için payanda / kırılma kuralı yok: saplar zeminin 0,3 m altından çıkar, yapraklar yan dallarda."""
    rnd = random.Random(70 + ord(var))
    K.reset()
    root = K.root(name)
    st_tint = (1, 1, 1) if var != "C" else (1.05, 0.92, 0.62)
    m_st = F.tex_vc_mat("M_bamboo_stalk_f", "bamboo_stalk", st_tint, normal=False)
    m_lf = N.vc_mat("M_bamboo_leaf_f", (0.50, 0.70, 0.30) if var != "C" else (0.62, 0.66, 0.32))
    duo = F.Duo()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.5), (0, 0, 0.2))
    ns = {"A": 11, "B": 9, "C": 8}[var]
    lean_dir = V((1, 0.3, 0)).normalized()
    cols = []
    for si in range(ns):
        a = rnd.uniform(0, 6.28); rr = 1.0 * math.sqrt(rnd.random())
        base = V((math.cos(a) * rr, math.sin(a) * rr, -0.3))
        Hs = rnd.uniform(6.0, 9.0)
        out = V((math.cos(a), math.sin(a), 0))
        lean = out * (0.25 + rr * 0.5) + V((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0))
        if var == "B":
            lean = lean_dir * rnd.uniform(1.6, 2.4) + out * 0.2
        tip = base + V((0, 0, Hs)) + lean * Hs * 0.12
        broken = var == "C" and si < 3
        if broken:
            tip = base.lerp(tip, rnd.uniform(0.35, 0.55))
        r = rnd.uniform(0.045, 0.065)
        pts = N.curve(base, tip, bend=-V(((tip - base).x * (0.25 if var != "B" else -0.35), (tip - base).y * (0.25 if var != "B" else -0.35), 0)), n=11)
        bones = []
        for b in range(3):
            nm = "s%d_%d" % (si, b)
            rig.bone(nm, tuple(pts[int(b * 10 / 3)]), tuple(pts[int((b + 1) * 10 / 3)]), bones[-1] if bones else "root")
            bones.append(nm)

        def wfn(t, bones=bones):
            u = t * 3 - 0.5
            k0 = int(math.floor(max(0.0, min(u, 2.0)))); k1 = min(k0 + 1, 2); fr = max(0.0, min(1.0, u - k0))
            if t < 0.08:
                return {"root": 1.0}
            return {bones[k0]: 1 - fr, bones[k1]: fr} if k0 != k1 else {bones[k0]: 1.0}
        tone = 1.0 if not broken else 0.85
        duo.tube(pts, [r * (1.0 - 0.35 * i / 10) for i in range(11)], 0, 7, 4, lambda i, t, p, wfn=wfn: wfn(t),
                 lambda q, o, t, tone=tone: (tone, tone, tone), 0.8, 1, step1=2)
        if broken:
            F.broken_cap(duo.m0, pts[-1], pts[-1] - pts[-2], r * 0.65, 0, wfn(1.0), rnd, col=(0.85, 0.78, 0.5), segs=6)
            F.broken_cap(duo.m1, pts[-1], pts[-1] - pts[-2], r * 0.65, 0, wfn(1.0), rnd, col=(0.85, 0.78, 0.5), segs=4)
            continue
        cols.append(("stalk%d" % si, base + V((0, 0, 0.3)), base.lerp(tip, 3.3 / Hs), r * 1.1))
        nbr = {"A": 9, "B": 9, "C": 5}[var]
        for j in range(nbr):
            t = rnd.uniform(0.42, 0.97)
            s = pts[min(10, int(t * 10))].lerp(pts[min(10, int(t * 10) + 1)], (t * 10) % 1)
            ang = rnd.uniform(0, 6.28)
            d = V((math.cos(ang), math.sin(ang), 0.7)).normalized()
            e = s + d * rnd.uniform(0.45, 0.8)
            wd = wfn(t)
            F.tube(duo.m0, [s, e], [0.008, 0.004], 0, 3, 1, 1, lambda i, tt, p, wd=wd: wd, cap_end=False)
            nl = 7
            for k in range(nl):
                la = ang + rnd.uniform(-1.3, 1.3)
                ld = V((math.cos(la), math.sin(la), rnd.uniform(-0.9, -0.2))).normalized()
                p0 = e.lerp(s, rnd.uniform(0, 0.35))
                Lf = rnd.uniform(0.30, 0.45); wf = Lf * 0.17
                sd = ld.cross(V((0, 0, 1))).normalized(); up = sd.cross(ld).normalized()
                if up.z < 0:
                    up = -up
                tn = rnd.choice((1.0, 0.86, 0.72)) * (0.85 if t < 0.65 else 1.0)
                q = [p0, p0 + ld * Lf * 0.35 + sd * wf / 2, p0 + ld * Lf, p0 + ld * Lf * 0.35 - sd * wf / 2]
                ids = [duo.m0.vert(x, wd, cn=up, col=(tn, tn, tn)) for x in q]
                duo.m0.face(ids, [(0, 0), (1, 0.3), (0.5, 1), (0, 0.3)], 1)
            if j % 3 == 0:    # LOD1: daha az, daha iri yaprak demeti (aynı yer, aynı kemik)
                for k in range(3):
                    la = ang + (k - 1) * 0.9
                    ld = V((math.cos(la), math.sin(la), -0.5)).normalized()
                    Lf = 0.8; wf = 0.25
                    sd = ld.cross(V((0, 0, 1))).normalized(); up = sd.cross(ld).normalized()
                    if up.z < 0:
                        up = -up
                    q = [e, e + ld * Lf * 0.35 + sd * wf / 2, e + ld * Lf, e + ld * Lf * 0.35 - sd * wf / 2]
                    ids = [duo.m1.vert(x, wd, cn=up, col=(0.9, 0.9, 0.9)) for x in q]
                    duo.m1.face(ids, [(0, 0), (1, 0.3), (0.5, 1), (0, 0.3)], 1)
    rig.done()
    duo.build(root, name, [m_st, m_lf], rig)
    for (cn, p0, p1, r) in cols:
        F.col_cyl(root, name + "_" + cn, p0, p1, r, segs=6)
    names = [b.name for b in rig.obj.pose.bones if b.name != "root"]

    def pose(f, p):
        return {b: N.wind_rot(p, 0.9 + 0.8 * int(b.split("_")[1]), (int(b.split("_")[0][1:]) * 0.9) % 6.28 + int(b.split("_")[1]) * 0.5, 1, 2, 0.3) for b in names}
    rig.animate(F.LOOP, pose)
    return F.report(name, root, rig, F.LOOP)


# =====================================================================================================================
def dev_kok(name, var):
    """Dev kök (Şelale bölgesi 'Kök altı'): dev ağacın topraktan çıkıp kemer yapan kökü. Altından geçilir (net açıklık
    >= 3,4 m), üstünde yürünür. Uçları toprağa dalar, uçta 2-3 ince kök çatallanır. Üst ve kuzey yüzü yosunlu.
    A tam kemer, B burgulu / yana kıvrık + yan kök, C kırık-çürük (kemer kopuk, oyuk uç). Yapraksız -> sabit."""
    rnd = random.Random(500 + ord(var))
    K.reset()
    root = K.root(name)
    m_bark = F.tex_vc_mat("M_bark_devkok", "bark_broadleaf", (0.82, 0.74, 0.66))
    duo = F.Duo()
    moss = (0.40, 0.56, 0.26)
    colf = F.bark_col(0.65, moss, 1.5)
    span = 14.0
    p_in = V((-span / 2, 0, -1.2)); p_out = V((span / 2, 0, -1.2))
    lift = 5.4
    ctrl = []
    n = 13
    for i in range(n):
        t = i / (n - 1)
        x = -span / 2 + span * t
        z = -1.2 + (lift + 1.2) * math.sin(math.pi * t) ** 0.8
        y = 0.0
        if var == "B":
            y = 2.2 * math.sin(math.pi * t * 1.0) * (t - 0.3)
            z = -1.2 + (lift + 0.6 + 1.2) * math.sin(math.pi * t) ** 0.7
        ctrl.append(V((x, y, z)))
    radii = [(1.25 - 0.45 * (i / (n - 1))) * (1 + 0.45 * max(0.0, 1 - min(i, n - 1 - i) / 2.5)) for i in range(n)]
    if var == "C":     # kopuk: iki parça, ortada boşluk
        a_end = 5
        parts = [(ctrl[:a_end + 1], radii[:a_end + 1]), (ctrl[a_end + 3:], radii[a_end + 3:])]
    else:
        parts = [(ctrl, radii)]
    cols = []
    v_len = 2 * math.pi * 1.0 / 3.0
    for pi_, (pp, rr) in enumerate(parts):
        rr2 = [r * (1 + 0.08 * math.sin(i * 1.7)) for i, r in enumerate(rr)]
        duo.tube(pp, rr2, 0, 14, 7, None, colf, v_len, 3, step1=2, flute=(5, 0.13))
        for a, b, r in zip(pp[:-1:2], pp[2::2], rr2[::2]):
            cols.append(("seg%d_%d" % (pi_, len(cols)), a, b, r * 0.95))
        if var == "C":
            end = pp[-1] if pi_ == 0 else pp[0]
            d = (pp[-1] - pp[-2]) if pi_ == 0 else (pp[0] - pp[1])
            rr_e = rr2[-1] if pi_ == 0 else rr2[0]
            # oyuk kırık uç: dişli kenar + içe çöken koyu oyuk
            F.broken_cap(duo.m0, end, d, rr_e, 0, None, rnd, col=(0.58, 0.44, 0.30), segs=12, jag=0.55)
            F.broken_cap(duo.m1, end, d, rr_e, 0, None, rnd, col=(0.58, 0.44, 0.30), segs=6, jag=0.55)
    # uçta toprağa dalan çatal kökler
    ends = [(ctrl[-1], ctrl[-1] - ctrl[-3], radii[-1])]
    if var != "C":
        ends.append((ctrl[0] + V((0, 0, 0.6)), ctrl[0] - ctrl[2], radii[0]))
    for (e, d, r) in ends:
        d = V((d.x, d.y, 0)).normalized()
        for j in range(3):
            a = math.atan2(d.y, d.x) + (j - 1) * 0.7
            dd = V((math.cos(a), math.sin(a), 0))
            s = e + V((0, 0, 1.0))
            q2 = s + dd * rnd.uniform(2.0, 3.2) + V((0, 0, -1.6))
            pts = N.curve(s, q2, bend=V((0, 0, 0.8)), n=5)
            duo.tube(pts, [r * 0.55, r * 0.45, r * 0.34, r * 0.22, r * 0.1], 0, 8, 4, None, colf, v_len, 1, flute=(3, 0.1))
    if var == "B":   # yan kök kolu
        s = ctrl[4]
        q = s + V((1.0, 4.0, -s.z - 0.6))
        pts = N.curve(s, q, bend=V((0, 0, 1.5)), n=7)
        duo.tube(pts, [0.55 * (1 - 0.8 * k / 6) for k in range(7)], 0, 8, 5, None, colf, v_len, 2)
        cols.append(("side", pts[0], pts[3], 0.45))
    duo.build(root, name, [m_bark], None)
    for (cn, p0, p1, r) in cols:
        F.col_cyl(root, name + "_" + cn, p0, p1, r)
    # net açıklık ölçümü (kemer altı, yol ekseninde x=0 civarı)
    clear = min((p.z - r) for p, r in zip(ctrl, radii) if abs(p.x) < 1.5)
    print("CLEARANCE", name, "%.2f" % clear)
    return F.report(name, root)


# =====================================================================================================================
SP = {
    "mese": dict(key="mese", kind="broad", seed=101, H=12.0, tr=0.55, cw=13.0, nc=8, bark="bark_broadleaf", btint=(0.78, 0.72, 0.66),
                 leaf="flora_leaf_oak", ltint=(1, 1, 1), cr=0.47, branch_up=0.38, low=0.30, flat=0.66, br=0.55, roots=2, cards=1900),
    "kestane": dict(key="kestane", kind="broad", seed=111, H=15.0, tr=0.5, cw=9.0, nc=7, bark="bark_pine", btint=(0.72, 0.66, 0.6),
                    leaf="flora_leaf_chest", ltint=(1, 1, 1), cr=0.42, branch_up=0.95, low=0.40, flat=0.95, top=0.82, br=0.45, cards=1900),
    "incir": dict(key="incir", kind="broad", seed=121, H=9.0, tr=0.6, cw=13.0, nc=7, bark="flora_bark_smooth", btint=(0.78, 0.74, 0.68),
                  leaf="flora_leaf_fig", ltint=(1, 1, 1), cr=0.36, branch_up=0.22, low=0.36, flat=0.62, br=0.5, roots=5, aerial=True, cards=1500),
    "akcaagac": dict(key="akcaagac", kind="broad", seed=131, H=9.0, tr=0.3, cw=8.0, nc=6, bark="bark_broadleaf", btint=(0.7, 0.66, 0.64),
                     leaf="flora_leaf_maple", ltint=(1, 1, 1), cr=0.44, branch_up=0.7, low=0.42, flat=0.78, br=0.5, cards=1900),
    "sogut": dict(key="sogut", kind="broad", seed=141, H=9.0, tr=0.5, cw=10.0, nc=6, bark="bark_pine", btint=(0.66, 0.62, 0.56),
                  leaf="flora_leaf_willow", ltint=(1, 1, 1), cr=0.36, branch_up=0.75, low=0.38, flat=0.6, br=0.5, roots=1, weep=24, cards=900,
                  card=0.5),
    "ladin": dict(key="ladin", kind="conifer", form="cone", seed=151, H=17.0, tr=0.42, R=3.6, tiers=10, z0=0.14, droop=0.38, bark="bark_pine",
                  btint=(0.62, 0.56, 0.52), leaf="flora_leaf_spruce", ltint=(1, 1, 1), cards=1900),
    "servi": dict(key="servi", kind="conifer", form="column", seed=161, H=12.0, tr=0.3, R=1.25, tiers=6, z0=0.14, bark="bark_pine",
                  btint=(0.7, 0.58, 0.5), leaf="flora_leaf_pine2", ltint=(0.78, 0.86, 0.78), cards=2000),
    "ruzgar_cami": dict(key="ruzgarcami", kind="conifer", form="pad", seed=171, H=8.0, tr=0.32, R=3.6, nc=7, lean=0.12, windswept=True,
                        bark="bark_pine", btint=(0.8, 0.7, 0.62), leaf="flora_leaf_pine2", ltint=(1, 1, 1), cr=0.42, flat=0.4,
                        pad_z=(0.5, 0.66, 0.82), cards=1800),
    "kuru_cam": dict(key="kurucam", kind="conifer", form="pad", seed=181, H=14.0, tr=0.36, R=2.6, nc=5, bark="bark_pine",
                     btint=(0.68, 0.62, 0.56), leaf="flora_leaf_pinedry", leafC="flora_leaf_pinedry", ltint=(0.66, 0.64, 0.42), cr=0.5, flat=0.62,
                     pad_z=(0.62, 0.74, 0.86), stubs=5, cards=1500, branch_up=0.25, twigs=4, pad_lift=0.12,
                     ptones=(1.0, 0.74, 0.48)),
    "egik_cam": dict(key="egikcam", kind="conifer", form="pad", seed=191, H=10.0, tr=0.34, R=3.2, nc=6, lean=0.45, bark="bark_pine",
                     btint=(0.75, 0.66, 0.6), leaf="flora_leaf_pine2", ltint=(1, 1, 1), cr=0.48, flat=0.6, pad_z=(0.62, 0.74, 0.84),
                     cards=1800, branch_up=0.1, twigs=4, pad_lift=0.12, ptones=(1.0, 0.74, 0.48)),
}
ASCII = ["mese", "kestane", "incir", "akcaagac", "sogut", "ladin", "servi", "ruzgar_cami", "kuru_cam", "egik_cam", "bambu", "dev_kok"]


def build_type(t):
    glbs = []
    for var in "ABC":
        name = "flora_%s_%s" % (t, var)
        sc = 1.0
        for attempt in range(4):
            if t == "bambu":
                tri, lod, an = bamboo(name, var, sc); lim = 4000
            elif t == "dev_kok":
                tri, lod, an = dev_kok(name, var); lim = BUDGET
            elif SP[t]["kind"] == "broad":
                tri, lod, an = broad(name, var, SP[t], sc); lim = BUDGET
            else:
                tri, lod, an = conifer(name, var, SP[t], sc); lim = BUDGET
            if tri <= lim and lod <= BUDGET_LOD:
                break
            sc *= 0.95 * min(1.0, lim / max(tri, 1), BUDGET_LOD / max(lod, 1))
            print("REBUILD", name, tri, lod, "scale", sc)
        glbs.append(os.path.join(K.OUT_GLB, name + ".glb"))
    ground = (0.45, 0.55, 0.32)
    if t in ("ladin",):
        ground = (0.86, 0.89, 0.94)
    F.catalog("flora_" + t, glbs, ["A", "B", "C"], ground=ground, lod_of=glbs[0], frame=0)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    types = ASCII if (not argv or argv == ["all"]) else argv
    for t in types:
        build_type(t)
