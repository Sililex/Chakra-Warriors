"""Tür ağaçları: onaylı kartlı üretecin (_flora_cards) genişletilmiş kardeşi. KURAL aynı: küre / ikosfer / topak taç /
düz yeşil çekirdek YOK; gövde -> ana dal -> ikincil dal -> sürgün -> sürgün ucunda alfa yaprak kartı; her dal kökü
ebeveyninin merkez çizgisinde (FLORA_CHECK, aynı ölçüt: uzaklık <= ebeveyn yarıçapı + 2 cm).
_flora_cards.tree'ye göre eklenenler (o dosya DEĞİŞMEDİ, yardımcıları kullanılıyor):
  trunk      : gövde kontrol noktaları (tür biçimi: rüzgâr çamının yay gövdesi, huşun eğik sürgünü) [(x,y,z) tarif ölçeğinde]
  az_bias    : (açı, yayılım°) ana dallar yalnız bu yöne (rüzgâr bayrağı: kıyı çamında dallar rüzgâraltında)
  hang       : sarkan sürgün perdesi (salkım söğüt): ikincil / sürgün uçlarından yere doğru uzun ince kart şeritleri
  snow       : karlı çam: her dal yastığının üstüne yatık kar kartı (iğne kartının alfasından üretilen kar dokusu)
  prop_roots : mangrov: gövdenin alt kısmından çıkıp yay çizerek çamura giren payanda kökler (gövde çarpışmasına dahil)
  drop_roots : mangrov: ana dallardan yere sarkan hava kökleri
Kullanım: tree2(root, name, kind | dict, seed, base, h, yaw, **ek) -> dict(tris, joins_fail=0, ...)"""
import os, math, random
import bpy
import numpy as np
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _nature as N
import _flora_cards as FC

UP = Vector((0, 0, 1))

# ------------------------------------------------------------------ tür tarifleri (FC.KINDS biçiminde)
SPECIES = {
    # Acer palmatum, büyük bahçe / dağ momijisi: kısa gövde, alçakta çatallanan çok kol, yatay kat kat yayılan ince dallar
    "momiji_big": dict(h=12.0, trunk_h=2.6, trunk_r=0.36, n_main=8, elev=(26, 50), main_len=(3.6, 4.8), frm=(0.55, 1.0),
                       curl=0.26, up=0.03, up2=-0.02, n2=5, len2=0.6, n3=5, len3=0.45, card=1.2, per_tip=3, along=1,
                       tints=[(1.0, 1.0, 1.0), (1.0, 0.92, 0.90), (1.0, 1.0, 0.92), (0.94, 0.84, 0.84)],
                       tex="bio_leaf_momiji", bark="bark_broadleaf", bark_tint=(0.52, 0.46, 0.44), flat=0.6, roots=5, lean=0.06),
    # Zelkova / kafur benzeri mahalle ağacı = onaylı "broadleaf"
    # Salix babylonica: kalın kısa gövde, yukarı-dışa kavisli kalın kollar, uçlardan yere kadar sarkan ince sürgün perdesi
    "willow": dict(h=16.0, trunk_h=3.2, trunk_r=0.55, n_main=7, elev=(52, 74), main_len=(5.0, 6.6), frm=(0.6, 1.0),
                   curl=0.16, up=-0.08, up2=-0.14, n2=5, len2=0.55, n3=3, len3=0.4, card=1.45, per_tip=2, along=1,
                   tints=[(0.86, 0.96, 0.66), (0.74, 0.88, 0.56), (0.94, 1.0, 0.72), (0.68, 0.82, 0.52)],
                   tex="flora_leaf_willow", bark="bark_broadleaf", bark_tint=(0.48, 0.42, 0.36), flat=0.2, roots=5, lean=0.08),
    # Betula pendula / pubescens (Sibirya tundrası): ince beyaz gövde, seyrek dik kollar, sarkık ince sürgünler, küçük sarı-yeşil yaprak
    "birch": dict(h=7.5, trunk_h=6.9, trunk_r=0.13, n_main=8, elev=(40, 64), main_len=(1.6, 2.8), frm=(0.38, 0.97),
                  curl=0.18, up=0.02, up2=-0.10, n2=3, len2=0.6, n3=3, len3=0.5, card=0.7, per_tip=2, along=1,
                  tints=[(1.0, 1.0, 0.86), (0.90, 0.92, 0.74), (1.0, 1.0, 0.95), (0.84, 0.88, 0.66)],
                  tex="bio_leaf_birch", bark="bio_bark_birch", bark_tint=(0.95, 0.95, 0.93), flat=0.1, roots=3, lean=0.03),
    # Pinus thunbergii, kıyı rüzgârı: yay gibi eğilmiş gövde, dallar rüzgâraltında, yatay iğne yastıkları (kuromatsu yöntemi)
    "pine_coast": dict(h=15.0, trunk_h=14.0, trunk_r=0.34, n_main=9, elev=(-12, 10), main_len=(2.2, 4.4), frm=(0.42, 0.97),
                       curl=0.22, up=0.06, n2=3, len2=0.5, n3=2, len3=0.45, card=1.15, per_tip=8, along=0,
                       tints=[(0.80, 0.90, 0.82), (0.66, 0.78, 0.70), (0.92, 1.0, 0.90), (0.60, 0.72, 0.64)],
                       tex="bio_leaf_pine_coast", bark="bark_pine", bark_tint=(0.66, 0.50, 0.44), flat=0.78, roots=4, lean=0.0,
                       pad=True),
    # Picea (karlı ladin): dar koni, alttan üste kısalan sarkık dal katları, uçlar hafif kalkık; üstlerinde kar
    "spruce_snow": dict(h=12.0, trunk_h=11.6, trunk_r=0.22, n_main=30, elev=(-30, -10), main_len=(2.6, 3.4), frm=(0.06, 0.98),
                        curl=0.10, up=0.07, up2=0.03, n2=2, len2=0.55, n3=2, len3=0.55, card=1.35, per_tip=3, along=1,
                        tints=[(0.74, 0.86, 0.82), (0.62, 0.76, 0.72), (0.84, 0.94, 0.90), (0.56, 0.70, 0.66)],
                        tex="flora_leaf_spruce", bark="bark_pine", bark_tint=(0.55, 0.45, 0.40), flat=0.72, roots=3, lean=0.01,
                        cone=True, main_segs=4, main_smooth=2),
    # Rhizophora: gövde payanda kökler üstünde, geniş düzensiz taç, koyu parlak elips yaprak
    "mangrove": dict(h=10.0, trunk_h=3.4, trunk_r=0.28, n_main=7, elev=(26, 50), main_len=(4.0, 5.6), frm=(0.6, 1.0),
                     curl=0.24, up=0.03, up2=-0.02, n2=5, len2=0.55, n3=4, len3=0.45, card=1.05, per_tip=3, along=1,
                     tints=[(0.82, 0.92, 0.78), (0.66, 0.78, 0.64), (0.92, 1.0, 0.86), (0.58, 0.70, 0.58)],
                     tex="bio_leaf_mangrove", bark="bark_broadleaf", bark_tint=(0.52, 0.48, 0.42), flat=0.25, roots=0, lean=0.04),
    # çit dibi yabani çalı (Ölüm Ormanı kıyısı): koyu, gevşek, düzensiz
    "shrub_wild": dict(h=1.0, trunk_h=0.05, trunk_r=0.03, n_main=6, elev=(35, 75), main_len=(0.55, 0.95), frm=(0.0, 1.0),
                       curl=0.32, up=0.04, n2=2, len2=0.55, n3=2, len3=0.5, card=0.42, per_tip=3, along=1,
                       tints=[(0.56, 0.72, 0.46), (0.44, 0.60, 0.38), (0.66, 0.80, 0.52), (0.50, 0.64, 0.36)],
                       tex="leaf_broadleaf", bark="bark_broadleaf", bark_tint=(0.45, 0.40, 0.36), flat=0.2, roots=0, lean=0.0,
                       stems=True),
}


def spec(kind):
    if isinstance(kind, dict):
        return dict(kind)
    if kind in SPECIES:
        return dict(SPECIES[kind])
    return dict(FC.KINDS[kind])


# ------------------------------------------------------------------ üretilen dokular
def make_snow_tex(src="flora_leaf_spruce", out="fc_snow_spruce"):
    """İğne kartının alfasını biraz genişletip beyaz-mavi kar yığını dokusu: kar iğnelerin üstünde, kenarı tırtıklı."""
    path = FC._tex_path(out)
    if os.path.exists(path):
        return out
    im = bpy.data.images.load(FC._tex_path(src), check_existing=True)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    al = a[..., 3]
    # genişletme (kaba): 6 piksel kaydırmaların en büyüğü -> iğneler arası dolu kar topakları
    d = al.copy()
    for dx, dy in ((6, 0), (-6, 0), (0, 6), (0, -6), (4, 4), (-4, 4), (4, -4), (-4, -4)):
        d = np.maximum(d, np.roll(np.roll(al, dy, 0), dx, 1))
    # alt yarıda kar incelir (kar dal üstünde birikir, kartın alt kenarı serbest iğne)
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    edge = 0.22 + 0.10 * np.sin(xx * 23.0) + 0.06 * np.sin(xx * 61.0 + 1.3)   # tırtıklı alt kenar (düz kesik yok)
    keep = np.clip((yy - edge) / 0.12, 0, 1)
    d = d * keep
    lum = 0.86 + 0.14 * np.clip(al, 0, 1)
    rgb = np.stack([lum * 0.93, lum * 0.96, lum * 1.0], -1)
    o = np.dstack([rgb, (d > 0.45).astype(np.float32)])
    img = bpy.data.images.new(out, w, h, alpha=True)
    img.pixels = o.ravel()
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    return out


# ------------------------------------------------------------------ yardımcılar
def _strip(mb, q, up, wx, w, s, tone, mi, cn):
    """uzun kart şeridi (sarkan sürgün / sarmaşık): q üst orta, up aşağı-yol yönü; iki yüzlü."""
    p0 = q - wx * (w / 2); p1 = q + wx * (w / 2); p2 = p1 + up * s; p3 = p0 + up * s
    uvs = [(0, 1), (1, 1), (1, 0), (0, 0)]
    ids = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
    mb.face(ids, uvs, mi)
    ids2 = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
    mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)


def check_joins(name, kind, joins):
    worst = -1e9; maxd = 0.0; fails = []
    for (jn, q, ppts, prad) in joins:
        dd, rr = FC._dist_polyline(q, ppts, prad)
        worst = max(worst, dd - rr); maxd = max(maxd, dd)
        if dd - (rr + 0.02) > 0:
            fails.append((jn, round(dd, 3), round(rr, 3)))
    print("FLORA_CHECK %s kind=%s branches=%d max_root_dist=%.4f m max(dist-parent_radius)=%.4f m (limit +0.02) fails=%d %s"
          % (name, kind, len(joins), maxd, worst, len(fails), fails[:5]))
    if fails:
        raise RuntimeError("FLORA_CHECK_FAIL %s %s" % (name, fails[:5]))
    return len(joins), worst


# ------------------------------------------------------------------ ağaç
def tree2(root, name, kind, seed, base=(0, 0, 0), h=None, yaw=None, amp=None, phase=0.0, col=True, anim=True,
          trunk=None, az_bias=None, hang=None, snow=None, prop_roots=None, drop_roots=None, max_groups=6,
          extra_tubes=None, _fix=1.0, _it=0):
    S = spec(kind)
    kname = kind if isinstance(kind, str) else "custom"
    rnd = random.Random(seed)
    base = Vector(base)
    sc = ((h / S["h"]) if h else 1.0) * _fix
    m_bark = FC.bark_mat(S["bark"], S["bark_tint"])
    m_leaf = FC.leaf_mat(S["tex"])
    m_x = None
    if snow:
        m_x = FC.leaf_mat(make_snow_tex())
    elif hang:
        m_x = FC.leaf_mat(hang.get("tex", S["tex"]))
    mats = [m_bark, m_leaf] + ([m_x] if m_x else [])
    yaw0 = rnd.uniform(0, 2 * math.pi) if yaw is None else yaw
    shrub = S.get("stems", False)
    amp = amp if amp is not None else (0.05 if shrub else 0.022)

    # ---- gövde
    tg = FC._Group(base)
    lean_dir = Vector((math.cos(yaw0), math.sin(yaw0), 0))
    th = S["trunk_h"] * sc
    tr = S["trunk_r"] * sc
    joins = []
    if shrub:
        tpts = [base.copy(), base + UP * max(0.05, th)]
        trad = [0.0, 0.0]
    else:
        if trunk:
            ctrl = [base + Vector(c) * sc for c in trunk]
            ctrl[0] = base + Vector(trunk[0]) * sc + Vector((0, 0, -0.25 * sc))
            tpts = FC._smooth(ctrl, 3)
            th = max(p.z for p in tpts) - base.z
        else:
            tpts = [base.copy()]
            nseg = 7
            dd = (UP + lean_dir * S["lean"]).normalized()
            for i in range(nseg):
                if S.get("trunk_curl"):
                    dd = (dd + FC._rv(rnd) * S["trunk_curl"] * 0.5 + lean_dir * 0.06 * (1 if i < 4 else -0.5)).normalized()
                else:
                    dd = (dd + FC._rv(rnd) * 0.04).normalized()
                tpts.append(tpts[-1] + dd * (th / nseg))
            tpts[0] = base + Vector((0, 0, -0.25 * sc))
            tpts = FC._smooth(tpts, 2)
        nT = len(tpts)
        trad = [tr * (1.12 - 0.45 * (i / (nT - 1)) ** 1.2) for i in range(nT)]
        trad[-1] = tr * 0.38
        FC._tube(tg.mb, tpts, 0, 0, 10, 0, base, col=(0.95, 0.95, 0.95), radii=trad)
        for k in range(S["roots"]):
            a = yaw0 + 2 * math.pi * k / S["roots"] + rnd.uniform(-0.3, 0.3)
            d = Vector((math.cos(a), math.sin(a), 0))
            b0 = tpts[0] + Vector((0, 0, 0.25 * sc))
            rp = [b0 + UP * (tr * 1.6), b0 + d * tr * 1.3 + UP * (tr * 0.4), b0 + d * tr * 2.6 + UP * (-0.08 * sc)]
            FC._tube(tg.mb, rp, tr * 0.55, tr * 0.12, 6, 0, base, col=(0.85, 0.85, 0.82))
            joins.append(("root%d" % k, rp[0], tpts, trad))
        # mangrov payanda kökleri: gövdeden (z1..z2) çıkıp dışa yay çizerek yere girer; gövde -col'una dahil
        if prop_roots:
            n_pr = prop_roots["n"]
            for k in range(n_pr):
                f = rnd.uniform(*prop_roots["from"])
                q, _ = FC._at(tpts, f)
                a = yaw0 + 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / n_pr
                d = Vector((math.cos(a), math.sin(a), 0))
                reach = rnd.uniform(*prop_roots["reach"]) * sc
                zg = base.z + prop_roots.get("ground", -0.6) * sc
                ctl = [q.copy()]
                for t in (0.18, 0.45, 0.72, 1.0):
                    arch = math.sin(math.pi * min(1.0, t * 0.9)) * reach * 0.28
                    z = q.z + (zg - q.z) * t ** 1.6 + arch * (1 - t)
                    ctl.append(q + d * reach * t + Vector((0, 0, z - q.z)) + FC._rv(rnd) * 0.06 * sc * t)
                rp = FC._smooth(ctl, 2)
                r0 = rnd.uniform(*prop_roots["r"]) * sc
                rr = [r0 * (1.0 - 0.35 * i / (len(rp) - 1)) for i in range(len(rp))]
                FC._tube(tg.mb, rp, 0, 0, 6, 0, base, col=(0.80, 0.78, 0.72), radii=rr)
                joins.append(("prop%d" % k, rp[0], tpts, trad))
                # dalın ikinci kuşak kökü: payandanın ortasından ikinci kez yere
                if rnd.random() < prop_roots.get("split", 0.0):
                    q2, d2 = FC._at(rp, rnd.uniform(0.35, 0.55))
                    i2 = int(0.45 * (len(rr) - 1))
                    e2 = q2 + (d * 0.6 + _side(d) * rnd.choice((-0.7, 0.7))).normalized() * reach * 0.45
                    e2.z = zg
                    p2 = FC._smooth([q2, q2.lerp(e2, 0.5) + UP * reach * 0.08, e2], 3)
                    FC._tube(tg.mb, p2, rr[i2] * 0.7, rr[i2] * 0.5, 5, 0, base, col=(0.80, 0.78, 0.72))
                    joins.append(("prop%d.s" % k, p2[0], rp, rr))

    if not shrub and tg.mb.v:
        _weather_trunk(tg.mb, base, tpts, rnd, S.get("moss", 0.55), S.get("wet_line"))
    groups = []
    tips = []
    strips = []        # (grup, üst nokta, yol noktaları) sarkan perde
    floor_z = base.z + max(th * 0.55, S["h"] * sc * 0.22) if not trunk else base.z + S["h"] * sc * 0.22
    if S.get("floor_f") is not None:
        floor_z = base.z + S["floor_f"] * S["h"] * sc
    nm = S["n_main"]
    golden = 2.39996
    main_paths = []
    for i in range(nm):
        f = S["frm"][0] + (S["frm"][1] - S["frm"][0]) * ((i + 0.5) / nm if not shrub else rnd.random())
        if shrub:
            sp = base + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0)) * sc
        else:
            sp, _ = FC._at(tpts, f)
        if az_bias:
            az = az_bias[0] + math.radians(az_bias[1]) * ((i * 0.618) % 1.0 * 2 - 1) + rnd.uniform(-0.15, 0.15)
        else:
            az = yaw0 + i * golden + rnd.uniform(-0.25, 0.25)
        el = math.radians(rnd.uniform(*S["elev"]))
        hd = Vector((math.cos(az), math.sin(az), 0))
        d = (hd * math.cos(el) + UP * math.sin(el)).normalized()
        L1 = rnd.uniform(*S["main_len"]) * sc
        if S.get("cone"):
            L1 *= (1.2 - 1.0 * f)
        if az_bias and S.get("pad"):
            L1 *= (1.25 - 0.55 * f)
        if not shrub and f > 0.96 and not S.get("cone"):
            d = (d + UP * 0.6).normalized()
        if shrub:
            if not groups:
                groups.append(FC._Group(base))
            g = groups[0]
        elif len(groups) >= max_groups:
            g = groups[i % max_groups]
        else:
            g = FC._Group(sp)
        p1 = FC._path(sp, d, L1, 6 if not (shrub or S.get("cone")) else 4, rnd, S["curl"], S["up"])
        if not shrub:
            for q_ in p1[2:]:
                q_.z = max(q_.z, min(floor_z, sp.z - 0.3 * sc) if S.get("cone") else floor_z)
        p1 = FC._smooth(p1, 1 if shrub else S.get("main_smooth", 3))
        r1 = (tr * (0.62 if not shrub else 1.0)) * (0.85 + 0.3 * rnd.random()) * (1.0 if nm < 8 else 0.8)
        if not shrub and trunk is not None:
            r1 = min(r1, FC._dist_polyline(sp, tpts, trad)[1] * 0.8)
        if S.get("cone"):
            r1 *= (1.1 - 0.6 * f)
        rad1 = [r1 + (r1 * 0.25 - r1) * (k / (len(p1) - 1)) for k in range(len(p1))]
        msegs = 3 if shrub else (7 if r1 > 0.12 else (5 if r1 > 0.05 else 4))
        FC._tube(g.mb, p1, 0, 0, S.get("main_segs", msegs), 0, g.pivot, col=(0.9, 0.9, 0.9), radii=rad1)
        main_paths.append((p1, rad1, g))
        if not shrub:
            joins.append(("main%d" % i, p1[0], tpts, trad))
        n2 = S["n2"]
        for j in range(n2):
            t = 0.22 + 0.78 * (j + rnd.uniform(0.2, 0.8)) / n2
            q, qd = FC._at(p1, t)
            side = FC._perp(qd, rnd)
            if S["flat"] > 0.5:
                side = Vector((side.x, side.y, side.z * 0.3)).normalized()
            d2 = (qd * 0.55 + side * 0.75 + UP * 0.12).normalized()
            L2 = L1 * S["len2"] * rnd.uniform(0.7, 1.15) * (1.15 - 0.5 * t)
            p2 = FC._path(q, d2, L2, 4 if not shrub else 3, rnd, S["curl"] * 1.2, S.get("up2", S["up"]))
            if not shrub:
                for q_ in p2[2:]:
                    q_.z = max(q_.z, min(floor_z, q.z - 0.6 * sc) if S.get("cone") else floor_z)
            p2 = FC._smooth(p2, 2)
            r2 = r1 * (1 - t * 0.6) * 0.55
            rad2 = [r2 + (r2 * 0.3 - r2) * (k / (len(p2) - 1)) for k in range(len(p2))]
            if not shrub or r2 > 0.012:
                FC._tube(g.mb, p2, 0, 0, 5 if r2 > 0.06 else (4 if r2 > 0.025 else 3), 0, g.pivot, col=(0.85, 0.85, 0.85), radii=rad2)
            joins.append(("main%d.b%d" % (i, j), p2[0], p1, rad1))
            for k in range(S["n3"]):
                t3 = 0.35 + 0.65 * (k + rnd.random()) / S["n3"]
                q3, qd3 = FC._at(p2, t3)
                d3 = (qd3 * 0.6 + FC._perp(qd3, rnd) * 0.6 + UP * 0.15).normalized()
                if S["flat"] > 0.5:
                    d3 = Vector((d3.x, d3.y, d3.z * 0.4)).normalized()
                L3 = L2 * S["len3"] * rnd.uniform(0.7, 1.2)
                e3 = q3 + d3 * L3
                if not shrub:
                    e3.z = max(e3.z, min(q3.z, floor_z))
                r3 = max(0.006, r2 * 0.35)
                joins.append(("main%d.b%d.t%d" % (i, j, k), q3, p2, rad2))
                if r3 > 0.012:
                    FC._tube(g.mb, [q3, (q3 + e3) / 2 + FC._rv(rnd) * L3 * 0.06, e3], r3, r3 * 0.4, 3, 0, g.pivot,
                             col=(0.8, 0.8, 0.8), cap=False)
                tips.append((g, e3, d3, 1.0))
                if hang and rnd.random() < hang.get("p_twig", 0.6):
                    strips.append((g, e3))
            tips.append((g, p2[-1], (p2[-1] - p2[-2]).normalized(), 1.1))
            if hang:
                strips.append((g, p2[-1]))
                for _ in range(hang.get("along2", 0)):
                    qa, _d = FC._at(p2, rnd.uniform(0.3, 0.9))
                    strips.append((g, qa))
            for a_ in range(S["along"]):
                q4, qd4 = FC._at(p2, rnd.uniform(0.35, 0.85))
                tips.append((g, q4, (qd4 + FC._perp(qd4, rnd)).normalized(), 0.85))
        tips.append((g, p1[-1], (p1[-1] - p1[-2]).normalized(), 1.1))
        if hang:
            for _ in range(hang.get("along1", 0)):
                qa, _d = FC._at(p1, rnd.uniform(0.45, 0.95))
                strips.append((g, qa))
        if shrub:
            for a_ in range(2):
                q4, qd4 = FC._at(p1, rnd.uniform(0.3, 0.8))
                tips.append((g, q4, (qd4 + FC._perp(qd4, rnd)).normalized(), 0.9))
        if not shrub and g not in groups:
            groups.append(g)

    # mangrov hava kökleri: ana dalın orta / dış kısmından dikey yere iner (gövde nesnesinde, çarpışmasız grup değil)
    if drop_roots:
        for (p1, rad1, g) in main_paths:
            for _ in range(drop_roots.get("per", 1)):
                f = rnd.uniform(0.35, 0.8)
                q, _ = FC._at(p1, f)
                ri = rad1[int(f * (len(rad1) - 1))]
                zg = base.z + drop_roots.get("ground", -0.6) * sc
                if q.z - zg < 1.0:
                    continue
                n = 5
                pts = [q + Vector((math.sin(k * 1.3) * 0.08 * sc * (k / n), 0, 0)) - UP * (q.z - zg) * (k / n) for k in range(n + 1)]
                r0 = max(0.015 * sc, ri * 0.22)
                rr = [r0 * (1.0 + 0.25 * k / n) for k in range(n + 1)]
                FC._tube(tg.mb, pts, 0, 0, 4, 0, base, col=(1.0, 0.96, 0.88), radii=rr)
                joins.append(("drop%d" % len(joins), pts[0], p1, rad1))

    # ---- kartlar
    tp = [t[1] for t in tips]
    lo = Vector((min(p.x for p in tp), min(p.y for p in tp), min(p.z for p in tp)))
    hi = Vector((max(p.x for p in tp), max(p.y for p in tp), max(p.z for p in tp)))
    center = (lo + hi) / 2
    rad = Vector((max(0.2, (hi.x - lo.x) / 2), max(0.2, (hi.y - lo.y) / 2), max(0.2, (hi.z - lo.z) / 2)))
    cs = S["card"] * sc ** 0.75
    if S.get("pad") and groups:
        tips.append((groups[-1], tpts[-1], UP.copy(), 1.2))
    if S.get("cone") and groups:                       # ladin tepe sürgünü: gövde ucu çıplak kalmaz
        for c in range(3):
            tips.append((groups[-1], tpts[-1] - UP * (0.25 * c * sc), UP.copy(), 0.8))
    for (g, p, d, w) in tips:
        for c in range(S["per_tip"]):
            dv = p - center
            out = Vector((dv.x / rad.x, dv.y / rad.y, dv.z / rad.z))
            out = out.normalized() if out.length > 1e-3 else UP.copy()
            if S.get("pad"):
                ang = rnd.uniform(0, 2 * math.pi)
                rad_d = Vector((math.cos(ang), math.sin(ang), 0))
                up = (rad_d + UP * rnd.uniform(0.15, 0.55)).normalized()
                wax = rad_d.cross(UP).normalized()
                s = cs * w * rnd.uniform(0.75, 1.15)
                bp = p + rad_d * rnd.uniform(0.0, 0.45) * s - up * s * 0.25 + UP * rnd.uniform(-0.08, 0.12) * s
            else:
                if S["flat"] > 0.5:
                    out = (out * (1 - S["flat"]) + UP * S["flat"]).normalized()
                else:
                    kz = 0.35 if shrub else 0.6
                    o2 = Vector((out.x, out.y, out.z * kz))
                    out = o2.normalized() if o2.length > 0.1 else out
                pn = (out + FC._rv(rnd) * 0.45).normalized()
                up = d + UP * 0.35 + FC._rv(rnd) * 0.4
                up = (up - pn * up.dot(pn))
                up = up.normalized() if up.length > 1e-3 else FC._perp(pn, rnd)
                wax = up.cross(pn).normalized()
                s = cs * w * rnd.uniform(0.75, 1.2)
                bp = p - up * s * 0.12 + FC._rv(rnd) * s * 0.12
            hz = (p.z - lo.z) / max(0.1, hi.z - lo.z)
            if S.get("cone"):                  # koni: tepede küçük kartlar (dar sivri uç)
                s *= (1.15 - 0.6 * hz)
            rr = math.sqrt(((p.x - center.x) / rad.x) ** 2 + ((p.y - center.y) / rad.y) ** 2)
            ao = (0.62 + 0.38 * hz) * (0.78 + 0.22 * min(1.0, rr))
            tint = rnd.choice(S["tints"])
            tone = tuple(min(1.0, max(0.0, tc * ao * rnd.uniform(0.92, 1.06))) for tc in tint)
            g.cards.append((bp, up, wax, s, tone, 1))
        # kar: dal ucunun üstüne yatık kar kartı (üst yüz), alt dallarda daha çok kar
        if snow and rnd.random() < snow.get("p", 0.85):
            for c in range(snow.get("per", 1)):
                ang = rnd.uniform(0, 2 * math.pi)
                rad_d = Vector((math.cos(ang), math.sin(ang), 0))
                hdir = Vector((d.x, d.y, 0))
                hdir = hdir.normalized() if hdir.length > 1e-3 else rad_d
                up = (hdir + rad_d * 0.4 + UP * rnd.uniform(0.35, 0.7)).normalized()
                wax = up.cross(UP).normalized()
                if wax.length < 1e-3:
                    wax = FC._perp(up, rnd)
                s = cs * w * rnd.uniform(0.85, 1.15) * snow.get("size", 0.95)
                if S.get("cone"):
                    s *= (1.15 - 0.6 * (p.z - lo.z) / max(0.1, hi.z - lo.z))
                bp = p - up * s * 0.45 + UP * (0.06 * sc + s * 0.02)
                k_ = rnd.uniform(0.92, 1.0)
                g.cards.append((bp, up, wax, s, (k_, k_, k_), 2))

    # ---- sarkan perde (söğüt): uçtan aşağı, hafif dışa kıvrık; şerit boyu yere değmez
    hang_paths = []
    if hang:
        gz = base.z + hang.get("clear", 0.4) * sc
        for (g, top) in strips:
            dv = top - center
            ow = Vector((dv.x, dv.y, 0))
            ow = ow.normalized() if ow.length > 1e-3 else FC._perp(UP, rnd)
            Lh = min(top.z - gz, rnd.uniform(*hang["len"]) * sc)
            if Lh < 0.6 * sc:
                continue
            n = 4
            pts = [top + ow * (0.25 * sc * math.sin(math.pi * 0.5 * k / n)) + FC._rv(rnd) * 0.05 * sc * (k / n)
                   - UP * Lh * (k / n) for k in range(n + 1)]
            hang_paths.append((g, pts, ow))

    if h and _it < 4:
        zs = [max((v + g.pivot - base).z for v in g.mb.v) for g in groups if g.mb.v]
        zs += [(c[0] + c[1] * c[3] - base).z for g in groups for c in g.cards]
        zs += [v.z for v in tg.mb.v]
        top = max(zs)
        if abs(top / h - 1) > 0.03:
            return tree2(root, name, kind, seed, base, h, yaw, amp, phase, col, anim, trunk, az_bias, hang, snow, prop_roots,
                         drop_roots, max_groups, extra_tubes, _fix=_fix * h / top, _it=_it + 1)

    nj, worst = check_joins(name, kname, joins)

    tris = 0
    if tg.mb.f:
        o = tg.mb.build(root, name + "_trunk" + ("-col" if col and not shrub else ""), mats, smooth=True)
        o.location = base
        tris += tg.mb.tris()
    for gi, g in enumerate(groups):
        FC._emit_cards(g, center, rad, rnd)
        for (gg, pts, ow) in hang_paths:
            if gg is not g:
                continue
            Lp = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
            seg = hang.get("seg", 1.6) * sc ** 0.6
            nseg = max(1, int(math.ceil(Lp / seg)))
            tone0 = rnd.choice(S["tints"])
            for k in range(nseg):
                q, dpath = FC._at(pts, k / nseg)
                up_ = -UP if dpath.length < 1e-3 else dpath
                for rot in (0.0, 1.5708):
                    a = rot + rnd.uniform(-0.4, 0.4)
                    side = ow.cross(UP).normalized()
                    pn = ow * math.cos(a) + side * math.sin(a)
                    wx = up_.cross(pn).normalized()
                    s = Lp / nseg * rnd.uniform(1.05, 1.25)
                    hz = (q.z - base.z) / max(0.1, hi.z - base.z)
                    ao = 0.72 + 0.28 * hz
                    tone = tuple(min(1.0, c * ao * rnd.uniform(0.92, 1.06)) for c in tone0)
                    cn = (ow * 0.7 + UP * 0.3).normalized()
                    _strip(g.mb, q - g.pivot, up_, wx, hang.get("width", 0.7) * sc ** 0.6, s, tone, 2, cn)
        pv = BK.pivot(root, "%s_br%d" % (name, gi), g.pivot)
        g.mb.build(pv, "%s_br%d_m" % (name, gi), mats, smooth=True)
        tris += g.mb.tris()
        if anim:
            a = amp * rnd.uniform(0.8, 1.2)
            P.swing(pv, ax=a, ay=a * 0.8, az=a * 0.3, phase=phase + gi * 1.3 + rnd.uniform(0, 0.6), harm=1 if not shrub else 2)
    print("FLORA_TREE2 %s kind=%s tris=%d joints=%d" % (name, kname, tris, nj))
    return dict(tris=tris, joints=nj, worst=worst, tpts=tpts, trad=trad, groups=len(groups))


def _weather_trunk(mb, base, tpts, rnd, moss=0.55, wet_line=None):
    """Kabuk yıpranması (köşe rengi, doku ile çarpılır): dipte kir / nem bandı, kuzey (+Y) ve üst yüzde yosun,
    gövde boyunca aşağı akan koyu yağmur izleri, rastgele liken lekeleri; mangrovda gelgit çizgisi."""
    from mathutils import noise as _nz
    s0 = rnd.uniform(0, 50)
    for i, v in enumerate(mb.v):
        p = v + base
        z = p.z - base.z
        q = min(tpts, key=lambda t: (t - p).length_squared)
        rd = p - q
        rd = rd.normalized() if rd.length > 1e-5 else Vector((0, 1, 0))
        c = list(mb.col[i]) if mb.col[i] is not None else [1.0, 1.0, 1.0]

        def mul(t, rgb):
            for k in range(3):
                c[k] *= (1 - t) + t * rgb[k]
        edge = 0.7 + 0.5 * _nz.noise(Vector((p.x * 2.0, p.y * 2.0, s0)))
        mul(max(0.0, min(1.0, 1 - z / max(0.2, edge))) * 0.5, (0.50, 0.46, 0.40))        # dip kiri / sıçrama
        north = max(0.0, rd.y * 0.8 + rd.z * 0.6)
        mz = _nz.noise(Vector((p.x * 1.5, p.y * 1.5, p.z * 0.8 + s0 + 3)))
        mo = north * max(0.0, min(1.0, 0.55 + mz)) * max(0.0, 1.0 - z / 3.5) * moss
        mul(min(0.8, mo), (0.55, 0.72, 0.36))                                              # yosun
        ang = math.atan2(rd.y, rd.x)
        st = max(0.0, _nz.noise(Vector((math.cos(ang) * 3.0, math.sin(ang) * 3.0, s0 + 7))) * 1.8)
        mul(min(0.45, st * 0.35), (0.55, 0.55, 0.58))                                     # yağmur izi
        lk = _nz.noise(Vector((p.x * 3.0, p.y * 3.0, p.z * 3.0 + s0 + 11)))
        if lk > 0.45:
            mul(0.3, (1.1, 1.08, 0.95))                                                    # liken
        if wet_line is not None:
            wz = base.z + wet_line
            if p.z < wz:
                mul(0.45, (0.45, 0.45, 0.42))
            elif p.z < wz + 0.35:
                mul(0.35, (1.15, 1.12, 1.02))                                              # tuz bandı
        mb.col[i] = tuple(max(0.0, min(1.0, x)) for x in c)


def _side(d):
    s = Vector((-d.y, d.x, 0))
    return s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
