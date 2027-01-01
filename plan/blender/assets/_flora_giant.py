"""Ölüm Ormanı dev ağacı (kartlı, _flora_cards kuralları: topak / küre taç yok).
Kaynak: refs/cw04/flora/Forest_of_Death__* (kalın yosunlu kökler, yosunlu gövde, yüksek ve koyu taç, sarkan sarmaşık).
Yapı (tek sürekli iskelet; her çocuk dal ebeveyninin merkez çizgisinden başlar, FLORA_CHECK ile ölçülür):
  gövde (taban genişlemesi + hafif eğim, yumuşak eğri) -> payanda kanatları (gövdeye gömülü, dışa iç bükey iner)
  -> açıkta kökler (gövdeden çıkıp yerden yüksekte kemer yapar, uçta toprağa girer: üstünden tırmanılır)
  -> ana ninja dalları (neredeyse yatay, üstü basık = üstünde durulur) -> ikincil dallar -> sürgünler -> yaprak kartları.
Çarpışma: gövde + payanda + kök + ana dallar tek '-col' nesne (görselin kendisi). İkincil dal / kart / sarmaşık çarpışmasız.
Hareket: yalnız yaprak grupları (ana dal kökünde pivot, çok küçük açı) ve sarmaşık / sarkan yosun; basılan dallar sabittir.
Yosun: kabuk köşe renginde yukarı bakan yüzeyler yeşil + dal / kök üstünde yatay yosun kartları + sarkan yosun saçakları."""
import math, random
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _nature as N
import _flora_cards as FC

UP = Vector((0, 0, 1))
BARK = (0.50, 0.44, 0.38)
MOSS = (0.34, 0.50, 0.18)
LEAF_T = [(0.50, 0.66, 0.40), (0.42, 0.58, 0.34), (0.58, 0.72, 0.44), (0.38, 0.52, 0.32), (0.46, 0.60, 0.30)]


def _lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class _Tubes:
    """MB + her borunun halka merkezleri (köşe -> merkez: yosun rengi ve basıklık için)."""

    def __init__(self):
        self.mb = N.MB()

    def tube(self, pts, radii, segs, mat=0, flat=0.0, moss=0.6, rnd=None, v_len=3.0, u_rep=3.0, cap=True, mfn=None):
        b0 = len(self.mb.v)
        N.tube(self.mb, pts, radii, mat, segs=segs, u_rep=u_rep, v_len=v_len, cap_end=cap)
        n = len(pts)
        for i in range(n):
            c = Vector(pts[i])
            for k in range(segs):
                vi = b0 + i * segs + k
                v = self.mb.v[vi]
                dz = v.z - c.z
                if flat and dz > 0:                    # üst yüz basık: üstünde durulabilir geniş sırt
                    v.z = c.z + dz * (1.0 - flat)
                nr = (v - c)
                nz = nr.z / max(1e-4, nr.length)
                j = rnd.uniform(-0.12, 0.12) if rnd else 0.0
                mo = max(0.0, min(1.0, (nz + 0.15) * 1.6 + j)) * moss
                if mfn:
                    mo = max(mo, mfn(v, nr))
                tone = rnd.uniform(0.85, 1.1) if rnd else 1.0
                self.mb.col[vi] = tuple(min(1.0, c_ * tone) for c_ in _lerp3(BARK, MOSS, mo))
        for vi in range(b0 + n * segs, len(self.mb.v)):
            self.mb.col[vi] = BARK
        return b0


def _fin(T, base, ang, r_in, r_out, hb, w0, rnd):
    """payanda kanadı: gövde içinden (r_in) dışa (r_out) iç bükey inen kalın levha."""
    mb = T.mb
    d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0))
    n = 9
    rows = []
    for i in range(n + 1):
        t = i / n
        r = r_in + (r_out - r_in) * t
        z = base.z + hb * (1 - t) ** 2.1 + 0.15 + 0.35 * math.sin(math.pi * t)
        w = w0 * (1 - 0.6 * t) * (1.25 if i == 0 else 1.0)
        c = base + d * r
        rows.append([c + s * (-w / 2) + UP * (-0.8), c + s * (-w / 2) + UP * (z - base.z),
                     c + s * (w / 2) + UP * (z - base.z), c + s * (w / 2) + UP * (-0.8)])
    ids = []
    for i, row in enumerate(rows):
        ids.append([mb.vert(Vector(q)) for q in row])
        for k, q in enumerate(row):
            top = k in (1, 2)
            mb.col[ids[-1][k]] = _lerp3(BARK, MOSS, (0.75 if top else 0.25) * rnd.uniform(0.7, 1.0))
    for i in range(n):
        a, b = ids[i], ids[i + 1]
        u0, u1 = i / n * 3, (i + 1) / n * 3
        for k in range(3):
            mb.face((a[k], b[k], b[k + 1], a[k + 1]), [(u0, k), (u1, k), (u1, k + 1), (u0, k + 1)], 0)
    e = ids[-1]
    mb.face((e[0], e[1], e[2], e[3]), [(0, 0), (0, 1), (1, 1), (1, 0)], 0)


def giant(root, name, seed, H=50.0, D=6.0, lean=0.05, n_limb=6, n_crown=4, n_roots=7, n_fins=6, dens=1.0, anim=True):
    rnd = random.Random(seed)
    tr = D / 2
    m_bark = FC.bark_mat("bark_broadleaf", (1.0, 1.0, 1.0))
    m_leaf = FC.leaf_mat("leaf_broadleaf")
    m_moss = FC.leaf_mat("fc_moss")
    joins = []

    # ---------------- gövde
    Ht = H * 0.74
    la = rnd.uniform(0, 2 * math.pi)
    ctrl = [Vector((0, 0, -1.5))]
    for i in range(1, 7):
        t = i / 6
        ctrl.append(Vector((math.cos(la) * lean * Ht * t ** 1.5 + rnd.uniform(-0.3, 0.3) * t,
                            math.sin(la) * lean * Ht * t ** 1.5 + rnd.uniform(-0.3, 0.3) * t, Ht * t)))
    tpts = FC._smooth(ctrl, 3)
    trad = []
    for p in tpts:
        z = max(0.0, p.z)
        trad.append(tr * (1.0 + 0.32 * math.exp(-z / 3.0)) * (1.0 - 0.5 * (z / Ht) ** 1.1))
    trad[-1] = trad[-2] * 0.7
    T = _Tubes()
    ph = rnd.uniform(0, 6.28)

    def trunk_moss(v, nr):                     # gövdede yosun: dipte geniş örtü, yukarı doğru akan şeritler (kuzey yüzü)
        a = math.atan2(nr.y, nr.x)
        low = max(0.0, 1.0 - v.z / 9.0)
        streak = 0.5 + 0.5 * math.sin(a * 3 + ph + v.z * 0.22) * math.sin(a * 5 - ph * 0.7 + v.z * 0.09)
        north = 0.5 + 0.5 * math.sin(a - ph)
        return max(0.0, min(0.9, low * 0.85 + streak * north * 0.75 * max(0.0, 1.0 - v.z / (Ht * 0.9))))
    T.tube(tpts, trad, 24, flat=0.0, moss=0.45, rnd=rnd, v_len=4.0, u_rep=4.0, mfn=trunk_moss)

    def trunk_at(z):
        z = max(0.0, min(Ht, z))
        for i in range(len(tpts) - 1):
            if tpts[i + 1].z >= z:
                f = (z - tpts[i].z) / max(1e-4, tpts[i + 1].z - tpts[i].z)
                return tpts[i].lerp(tpts[i + 1], f), trad[i] + (trad[i + 1] - trad[i]) * f
        return tpts[-1], trad[-1]

    # ---------------- payandalar + açık kökler
    a0 = rnd.uniform(0, 2 * math.pi)
    for k in range(n_fins):
        a = a0 + k * 2 * math.pi / n_fins + rnd.uniform(-0.2, 0.2)
        _fin(T, Vector((0, 0, 0)), a, tr * 0.6, tr + rnd.uniform(4.0, 7.0), rnd.uniform(8.0, 13.0), rnd.uniform(1.5, 2.2), rnd)
    for k in range(n_roots):
        a = a0 + (k + 0.5) * 2 * math.pi / n_roots + rnd.uniform(-0.25, 0.25)
        d = Vector((math.cos(a), math.sin(a), 0))
        z0 = rnd.uniform(1.6, 3.2)
        reach = tr + rnd.uniform(5.0, 12.0)
        arch = rnd.uniform(0.6, 2.4)
        c0, _ = trunk_at(z0)
        ctl = [c0, c0 + d * tr * 0.9 + UP * 0.3]
        for t in (0.35, 0.6, 0.82, 1.0):
            r = tr + (reach - tr) * t
            z = (z0 + 0.3) * (1 - t) ** 1.4 + arch * math.sin(math.pi * min(1.0, t * 1.1)) * 0.8 - (1.2 if t == 1.0 else 0.0)
            ctl.append(d * r + _side(d) * rnd.uniform(-0.8, 0.8) * t + UP * z)
        rp = FC._smooth(ctl, 2)
        r0 = rnd.uniform(1.1, 1.7)
        rr = [r0 * (1.0 - 0.78 * (i / (len(rp) - 1)) ** 0.8) * rnd.uniform(0.92, 1.08) for i in range(len(rp))]
        T.tube(rp, rr, 10, flat=0.3, moss=1.0, rnd=rnd)
        joins.append(("root%d" % k, rp[0], tpts, trad))

    # ---------------- ana dallar (üstünde durulur) + taç dalları
    limbs = []
    zs = sorted(rnd.uniform(0.28, 0.55) * H for _ in range(n_limb))
    for k, z in enumerate(zs):
        a = a0 + k * 2.39996 + rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), math.tan(math.radians(rnd.uniform(-3, 9))))).normalized()
        L = rnd.uniform(10.0, 17.0) * (1.1 - 0.35 * (z / H))
        c, rt = trunk_at(z)
        ctl = [c]
        dd = d.copy()
        for i in range(6):
            dd = (dd + FC._rv(rnd) * 0.07 + UP * (0.03 if i > 3 else 0.0)).normalized()
            dd.z = max(-0.12, min(0.22, dd.z))
            ctl.append(ctl[-1] + dd * (L / 6))
        lp = FC._smooth(ctl, 2)
        r0 = min(1.25, rt * 0.5)
        lr = [r0 * (1.0 - 0.7 * (i / (len(lp) - 1)) ** 0.9) for i in range(len(lp))]
        T.tube(lp, lr, 14, flat=0.55, moss=0.9, rnd=rnd)
        joins.append(("limb%d" % k, lp[0], tpts, trad))
        limbs.append((lp, lr, False))
    for k in range(n_crown):
        z = H * (0.58 + 0.27 * k / max(1, n_crown - 1)) + rnd.uniform(-1.0, 1.0)
        z = min(z, Ht - 0.5)
        a = a0 + 1.1 + k * 2.39996 + rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), math.tan(math.radians(rnd.uniform(12, 32))))).normalized()
        L = rnd.uniform(10.0, 15.0) * (1.0 - 0.3 * k / max(1, n_crown - 1))
        c, rt = trunk_at(z)
        lp = FC._smooth(FC._path(c, d, L, 5, rnd, 0.12, 0.04), 2)
        r0 = rt * 0.62
        lr = [r0 * (1.0 - 0.75 * (i / (len(lp) - 1))) for i in range(len(lp))]
        T.tube(lp, lr, 12, flat=0.0, moss=0.6, rnd=rnd)
        joins.append(("crown%d" % k, lp[0], tpts, trad))
        limbs.append((lp, lr, True))

    # ---------------- ikincil dallar (statik, çarpışmasız) + rüzgâr grupları (sürgün + kart)
    S2 = _Tubes()
    groups = []
    tips = []
    for li, (lp, lr, crown) in enumerate(limbs):
        g = FC._Group(lp[0])
        n2 = 3 if not crown else 3
        for j in range(n2):
            f = rnd.uniform(0.38, 0.95) if j else 0.97
            q, dl = FC._at(lp, f)
            rq = lr[int(f * (len(lr) - 1))]
            side = _side(dl) * rnd.choice((-1, 1))
            d2 = (dl * 0.5 + side * 0.5 + UP * rnd.uniform(0.5, 0.9)).normalized()
            L2 = rnd.uniform(5.0, 8.5)
            p2 = FC._smooth(FC._path(q, d2, L2, 4, rnd, 0.18, 0.05), 2)
            r2 = [max(0.08, rq * 0.6) * (1.0 - 0.75 * (i / (len(p2) - 1))) for i in range(len(p2))]
            S2.tube(p2, r2, 6, moss=0.5, rnd=rnd)
            joins.append(("sec%d_%d" % (li, j), p2[0], lp, lr))
            for t3 in range(3):
                f3 = rnd.uniform(0.45, 1.0) if t3 else 1.0
                q3, d3 = FC._at(p2, f3)
                r3 = r2[int(f3 * (len(r2) - 1))]
                d4 = (d3 + FC._rv(rnd) * 0.5 + UP * 0.25).normalized()
                p3 = FC._path(q3, d4, rnd.uniform(1.8, 3.4), 2, rnd, 0.2, 0.05)
                FC._tube(g.mb, p3, max(0.05, r3 * 0.7), 0.03, 3, 0, g.pivot, col=BARK, cap=False)
                joins.append(("twig%d_%d_%d" % (li, j, t3), p3[0], p2, r2))
                tips.append((p3[-1], d4, g))
        groups.append(g)
    # taç merkezi / yarıçapı (kart normali)
    lo = Vector((min(t[0].x for t in tips), min(t[0].y for t in tips), min(t[0].z for t in tips)))
    hi = Vector((max(t[0].x for t in tips), max(t[0].y for t in tips), max(t[0].z for t in tips)))
    center = (lo + hi) / 2
    rad = Vector((max(3.0, (hi.x - lo.x) / 2 + 3), max(3.0, (hi.y - lo.y) / 2 + 3), max(3.0, (hi.z - lo.z) / 2 + 3)))
    per_tip = max(8, int(28 * dens))
    cs0 = 2.6 * math.sqrt(28.0 / per_tip) ** 0.6
    for (tp, d, g) in tips:
        R = 1.9
        for k in range(per_tip):
            p = tp + Vector((rnd.gauss(0, R), rnd.gauss(0, R), rnd.gauss(0, R * 0.55) + R * 0.25))
            out = p - center
            out = Vector((out.x / rad.x, out.y / rad.y, out.z / rad.z * 0.7))
            out = out.normalized() if out.length > 1e-3 else UP.copy()
            pn = (out + FC._rv(rnd) * 0.45).normalized()
            up = d + UP * 0.4 + FC._rv(rnd) * 0.4
            up = up - pn * up.dot(pn)
            up = up.normalized() if up.length > 1e-3 else FC._perp(pn, rnd)
            wax = up.cross(pn).normalized()
            s = cs0 * rnd.uniform(0.75, 1.2)
            hz = (p.z - lo.z) / max(0.1, hi.z - lo.z)
            rr = math.sqrt(((p.x - center.x) / rad.x) ** 2 + ((p.y - center.y) / rad.y) ** 2)
            ao = (0.55 + 0.45 * hz) * (0.72 + 0.28 * min(1.0, rr))
            tone = tuple(min(1.0, c * ao * rnd.uniform(0.92, 1.06)) for c in rnd.choice(LEAF_T))
            g.cards.append((p - up * s * 0.5, up, wax, s, tone, 1))

    # ---------------- yosun kartları (ana dal / kök / payanda üstünde yatık) — statik
    MG = FC._Group(Vector((0, 0, 0)))
    for (lp, lr, crown) in limbs:
        if crown:
            continue
        for i in range(1, len(lp) - 1, 2):
            c = lp[i] + UP * lr[i] * 0.47
            for _ in range(2):
                pn = (UP + FC._rv(rnd) * 0.25).normalized()
                dl = (lp[i + 1] - lp[i]).normalized()
                up = dl - pn * dl.dot(pn); up.normalize()
                wax = up.cross(pn).normalized()
                s = rnd.uniform(1.2, 2.0) * lr[i] * 1.3
                MG.cards.append((c - up * s * 0.5 + wax * rnd.uniform(-0.3, 0.3) * lr[i] + UP * 0.03, up, wax, s,
                                 tuple(c_ * rnd.uniform(0.8, 1.05) for c_ in (0.85, 0.95, 0.75)), 1))
    # gövdede yosun lekeleri (dikey kart, yüzeye teğet)
    for _ in range(int(8 * dens) + 3):
        z = rnd.uniform(0.5, Ht * 0.6)
        c, r = trunk_at(z)
        a = rnd.uniform(0, 2 * math.pi)
        nrm = Vector((math.cos(a), math.sin(a), 0))
        up = UP.copy(); wax = up.cross(nrm).normalized()
        s = rnd.uniform(1.4, 2.6)
        MG.cards.append((c + nrm * (r + 0.06) - up * s * 0.5, up, wax, s, (0.55, 0.62, 0.48), 1))
    _emit_flat(MG)

    # ---------------- bağlantı denetimi
    worst = -1e9; maxd = 0.0; fails = []
    for (jn, q, ppts, prad) in joins:
        dd, rr = FC._dist_polyline(q, ppts, prad)
        worst = max(worst, dd - rr); maxd = max(maxd, dd)
        if dd > rr + 0.02:
            fails.append((jn, round(dd, 3), round(rr, 3)))
    print("FLORA_CHECK %s kind=giant branches=%d max_root_dist=%.4f m max(dist-parent_radius)=%.4f m (limit +0.02) fails=%d %s"
          % (name, len(joins), maxd, worst, len(fails), fails[:5]))
    if fails:
        raise RuntimeError("FLORA_CHECK_FAIL %s %s" % (name, fails[:5]))

    # ---------------- nesneler
    tris = {}
    T.mb.build(root, name + "_trunk-col", [m_bark], smooth=True); tris["trunk_roots_limbs(col)"] = T.mb.tris()
    S2.mb.build(root, name + "_branches", [m_bark], smooth=True); tris["branches"] = S2.mb.tris()
    MG.mb.build(root, name + "_moss", [m_bark, m_moss], smooth=True); tris["moss"] = MG.mb.tris()
    lt = 0
    for gi, g in enumerate(groups):
        FC._emit_cards(g, center, rad, rnd)
        pv = BK.pivot(root, "%s_lf%d" % (name, gi), g.pivot)
        g.mb.build(pv, "%s_lf%d_m" % (name, gi), [m_bark, m_leaf], smooth=True)
        lt += g.mb.tris()
        if anim:
            a = rnd.uniform(0.004, 0.007)
            P.swing(pv, ax=a, ay=a * 0.8, az=a * 0.2, phase=gi * 1.3 + rnd.uniform(0, 0.6), harm=1)
    tris["leaf_groups"] = lt
    # ---------------- sarmaşık + sarkan yosun (ana dalların altından)
    vt = 0
    for li, (lp, lr, crown) in enumerate(limbs):
        if crown:
            continue
        paths = []; mpaths = []
        for j in range(3):
            f = rnd.uniform(0.3, 0.95)
            q, dl = FC._at(lp, f)
            rq = lr[int(f * (len(lr) - 1))]
            top = q - UP * rq * 0.85
            Lh = rnd.uniform(5.0, min(16.0, top.z - 1.0))
            sw = FC._rv(rnd) * 0.25
            paths.append([top + sw * (i / 6) ** 2 * Lh * 0.2 - UP * Lh * i / 6 for i in range(7)])
        for j in range(2):
            f = rnd.uniform(0.25, 0.9)
            q, dl = FC._at(lp, f)
            rq = lr[int(f * (len(lr) - 1))]
            top = q - UP * rq * 0.8 + _side(dl) * rq * rnd.choice((-0.5, 0.5))
            Lh = rnd.uniform(2.0, 4.0)
            mpaths.append([top - UP * Lh * i / 3 for i in range(4)])
        dh = lp[-1] - lp[0]; dh.z = 0
        outw = tuple(dh.normalized())
        vt += hang(root, "%s_vine%d" % (name, li), lp[len(lp) // 2], paths, rnd, "fc_vine",
                   [(0.62, 0.78, 0.52), (0.52, 0.68, 0.44), (0.70, 0.84, 0.58)], seg=2.4, width=1.3, stem_r=0.07,
                   outward=Vector(outw), phase=li * 0.9, anim=anim)
        vt += hang(root, "%s_mosshang%d" % (name, li), lp[len(lp) // 2], mpaths, rnd, "fc_moss_hang",
                   [(0.85, 0.92, 0.78), (0.74, 0.82, 0.66)], seg=2.2, width=1.8, stem_r=0.0,
                   outward=Vector(outw), phase=li * 0.7 + 0.5, anim=anim)
    tris["vines_mosshang"] = vt
    print("GIANT_TRIS", name, tris, "total=%d" % sum(tris.values()))
    return tris


def _side(d):
    s = Vector((-d.y, d.x, 0))
    return s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))


def _emit_flat(g):
    mb = g.mb
    for (bp, up, wax, s, tone, mi) in g.cards:
        p0 = bp - wax * (s / 2); p1 = bp + wax * (s / 2); p2 = p1 + up * s; p3 = p0 + up * s
        pn = wax.cross(up).normalized()
        if pn.z < -0.1 or (abs(pn.z) < 0.1 and False):
            pn = -pn
        cn = (pn * 0.7 + UP * 0.3).normalized()
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        ids = [mb.vert(q, None, cn=cn, col=tone) for q in (p0, p1, p2, p3)]
        mb.face(ids, uvs, mi)
        ids2 = [mb.vert(q, None, cn=cn, col=tone) for q in (p0, p1, p2, p3)]
        mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)


def hang(root, name, pivot, paths, rnd, tex, tints, seg=2.4, width=1.3, stem_r=0.06, outward=Vector((0, -1, 0)), phase=0.0,
         anim=True):
    """Sarkan sarmaşık / yosun saçağı: yol boyunca üst üste binen, yola hizalı (aşağı sarkan) çapraz kart çiftleri;
    sarmaşıkta kalın lif sap. Tek pivotta yavaş sallanır."""
    m_stem = FC.bark_mat("bark_broadleaf", (0.45, 0.42, 0.30))
    m_leaf = FC.leaf_mat(tex)
    pv = Vector(pivot)
    g = FC._Group(pv)
    ow = Vector(outward); ow.z = 0
    ow = ow.normalized() if ow.length > 1e-3 else Vector((0, -1, 0))
    for path in paths:
        pts = [Vector(p) for p in path]
        if stem_r > 0:
            FC._tube(g.mb, pts, stem_r, stem_r * 0.6, 4, 0, pv, col=(0.8, 0.78, 0.7), cap=False)
        Lp = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
        n = max(1, int(math.ceil(Lp / (seg * 0.8))))
        for k in range(n):
            t0 = k / n
            q, d = FC._at(pts, min(1.0, t0 + 1.0 / n))
            up = -d
            for rot in (0.0, 1.5708):
                a = rot + rnd.uniform(-0.35, 0.35)
                side = ow.cross(UP).normalized()
                pn = (ow * math.cos(a) + side * math.sin(a))
                wax = up.cross(pn).normalized()
                s = seg * rnd.uniform(0.9, 1.15)
                tone = tuple(min(1.0, c * rnd.uniform(0.9, 1.06)) for c in rnd.choice(tints))
                g.cards.append((q - up * s * 0.05, up, wax * (width / s), s, tone, 1))
    mb = g.mb
    for (bp, up, wax, s, tone, mi) in g.cards:
        q = bp - pv
        w = wax.length * s
        wx = wax.normalized()
        p0 = q - wx * (w / 2); p1 = q + wx * (w / 2); p2 = p1 + up * s; p3 = p0 + up * s
        cn = (ow * 0.7 + UP * 0.3).normalized()
        uvs = [(0, 1), (1, 1), (1, 0), (0, 0)]
        ids = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
        mb.face(ids, uvs, mi)
        ids2 = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
        mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)
    o_pv = BK.pivot(root, name, pv)
    mb.build(o_pv, name + "_m", [m_stem, m_leaf], smooth=True)
    if anim:
        P.swing(o_pv, ax=0.012, ay=0.02, az=0.004, phase=phase, harm=1)
    return mb.tris()
