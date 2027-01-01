"""Küçük köy (Kusa / Taki / Oto / Yu / Shimo) asset yardımcıları. asset_kit / _pass_helpers / _prop_anim / _kiri_kit /
_rural_kit üstüne kurulur; onların imzalarını DEĞİŞTİRMEZ.

Kaynak: _tmp/cw02/x/cities2.txt son sütun (mimari tarif) + plan/DUNYA_PLANI.md §8 + refs/villages_small/<koy>.
Yerel çerçeve: orijin = ön kapı önündeki zemin noktası, Z yukarı, -Y = ön (yola bakan yüz).
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK

N = KK.N
CLIM = {'kusa': 'orman', 'taki': 'orman', 'oto': 'orman', 'yu': 'sicak', 'shimo': 'kar'}


# ------------------------------------------------------------------ palet (köye özgü malzemeler RK.pal üstüne)
def pal(village):
    P = RK.pal(CLIM[village])
    P['village'] = village
    if village == 'kusa':
        P['kil'] = K.mat("M_clay_yellow", (0.88, 0.71, 0.36), rough=0.95)
        P['thatch'] = K.mat("M_thatch_kusa", (0.70, 0.60, 0.38), rough=0.98)
        P['thatch_dk'] = K.mat("M_thatch_kusa_dark", (0.50, 0.42, 0.26), rough=0.98)
        P['plaster'] = K.mat("M_plaster_kusa", (0.90, 0.87, 0.74), rough=0.95)
        P['bamboo'] = K.mat("M_bamboo", (0.66, 0.68, 0.36), rough=0.7)
        P['herb'] = K.mat("M_herb_dry", (0.55, 0.58, 0.30), rough=0.95)
        P['herb2'] = K.mat("M_herb_dry_red", (0.62, 0.36, 0.26), rough=0.95)
        P['roof'] = K.mat("M_roof_kusa_redbrown", (0.58, 0.30, 0.24), rough=0.8)
        P['roof_rib'] = K.mat("M_roof_kusa_rib", (0.44, 0.22, 0.18), rough=0.8)
    elif village == 'taki':
        P['roof'] = K.mat("M_roof_rose", (0.88, 0.52, 0.54), rough=0.75)
        P['roof_rib'] = K.mat("M_roof_rose_rib", (0.72, 0.38, 0.42), rough=0.75)
        P['bark'] = K.mat("M_bark_root", (0.40, 0.30, 0.22), rough=0.95)
        P['rope_g'] = K.mat("M_rope_green", (0.30, 0.44, 0.32), rough=0.95)
        P['wood'] = K.mat("M_wood_taki", (0.62, 0.44, 0.28), rough=0.85)
    elif village == 'oto':
        P['adobe'] = K.mat("M_adobe_pale", (0.86, 0.81, 0.70), rough=0.98)
        P['adobe_dk'] = K.mat("M_adobe_pale_dark", (0.72, 0.66, 0.55), rough=0.98)
        P['basalt'] = K.mat("M_basalt", (0.21, 0.21, 0.24), rough=0.85)
        P['basalt_lt'] = K.mat("M_basalt_light", (0.32, 0.32, 0.36), rough=0.85)
        P['purple'] = K.mat("M_cloth_purple", (0.42, 0.24, 0.54), rough=0.95)
        P['copper'] = K.mat("M_copper", (0.74, 0.44, 0.26), rough=0.35, metal=0.8)
        P['glow_low'] = K.mat("M_emissive_strip", (0.92, 0.84, 1.0), emit=(0.80, 0.66, 1.0))
        P['earth'] = K.mat("M_earth_ceiling", (0.40, 0.31, 0.22), rough=1.0)
        P['paddy'] = K.mat("M_paddy_mud", (0.36, 0.30, 0.22), rough=0.9)
    elif village == 'yu':
        P['cedar'] = K.mat("M_cedar_dark", (0.30, 0.19, 0.13), rough=0.8)
        P['cedar_lt'] = K.mat("M_cedar", (0.48, 0.32, 0.22), rough=0.8)
        P['curtain'] = K.mat("M_cloth_red_noren", (0.76, 0.16, 0.14), rough=0.95)
        P['hotw'] = K.mat("M_water_hot", (0.48, 0.82, 0.82), rough=0.05)
        b = P['hotw'].node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = 0.8
        P['hotw'].surface_render_method = 'BLENDED'
        P['green_roof'] = K.mat("M_roof_green", (0.38, 0.56, 0.34), rough=0.75)
        P['green_rib'] = K.mat("M_roof_green_rib", (0.28, 0.42, 0.26), rough=0.75)
        P['vermil'] = K.mat("M_lacquer_vermilion", (0.80, 0.22, 0.14), rough=0.5)
        P['stone'] = K.mat("M_stone_yu", (0.50, 0.48, 0.45), rough=0.9)
        P['stone_dk'] = K.mat("M_stone_yu_dark", (0.34, 0.33, 0.32), rough=0.9)
    elif village == 'shimo':
        P['tar'] = K.mat("M_wood_tarred", (0.14, 0.12, 0.11), rough=0.6)
        P['tar_lt'] = K.mat("M_wood_tarred_worn", (0.26, 0.22, 0.19), rough=0.7)
        P['amber'] = K.mat("M_window_amber", (1.0, 0.74, 0.36), emit=(1.0, 0.62, 0.22))
        P['ice'] = K.mat("M_ice", (0.78, 0.89, 0.96), rough=0.1)
        P['roof'] = K.mat("M_roof_shimo", (0.24, 0.24, 0.27), rough=0.7)
    return P


# ------------------------------------------------------------------ çatılar
def hip_roof(parent, name, x0, x1, y0, y1, z_wall, pitch, ov, m, th=0.3, col=True, ridge_axis='X', inset_top=None):
    """Kırma çatı: duvar dış hattı (x0..y1) z_wall kotunda; saçak ov taşar. Dört yüz eşit eğimli; mahya uzun eksende.
    Kapalı kalın kabuk (th). Döndürür: (mahya kotu, saçak kotu)."""
    t = math.tan(math.radians(pitch))
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    ze = z_wall - ov * t
    hx = (X1 - X0) / 2; hy = (Y1 - Y0) / 2
    h = min(hx, hy)
    zr = ze + h * t
    xc = (X0 + X1) / 2; yc = (Y0 + Y1) / 2
    if ridge_axis == 'X':
        r0 = Vector((X0 + h, yc, zr)); r1 = Vector((X1 - h, yc, zr))
    else:
        r0 = Vector((xc, Y0 + h, zr)); r1 = Vector((xc, Y1 - h, zr))
    bm = bmesh.new()
    E = [Vector((X0, Y0, ze)), Vector((X1, Y0, ze)), Vector((X1, Y1, ze)), Vector((X0, Y1, ze))]
    top = [bm.verts.new(p) for p in E]
    ra = bm.verts.new(r0); rb = bm.verts.new(r1) if (r1 - r0).length > 1e-3 else ra
    if ra is rb:
        faces = [(0, 1), (1, 2), (2, 3), (3, 0)]
        for a, b in faces:
            bm.faces.new([top[a], top[b], ra])
    elif ridge_axis == 'X':
        bm.faces.new([top[0], top[1], rb, ra]); bm.faces.new([top[2], top[3], ra, rb])
        bm.faces.new([top[1], top[2], rb]); bm.faces.new([top[3], top[0], ra])
    else:
        bm.faces.new([top[1], top[2], rb, ra]); bm.faces.new([top[3], top[0], ra, rb])
        bm.faces.new([top[0], top[1], ra]); bm.faces.new([top[2], top[3], rb])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.mesh_obj(parent, name, bm, m, col=col)
    return zr, ze


def tile_rows(parent, name, x0, x1, y0, y1, z_wall, pitch, ov, m, th=0.3, step=0.42, w=0.08, ridge_axis='X'):
    """Kırma çatının uzun iki yüzüne kiremit sırası (mahyaya dik oluklar). Kalın kabuğun üstüne oturur."""
    t = math.tan(math.radians(pitch))
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    ze = z_wall - ov * t
    h = min((X1 - X0) / 2, (Y1 - Y0) / 2)
    zr = ze + h * t
    cos = math.cos(math.radians(pitch))
    lift = 0.035
    if ridge_axis == 'X':
        n = int((X1 - X0) / step)
        for s in (-1, 1):
            ye = Y0 if s < 0 else Y1
            yr = (Y0 + Y1) / 2
            for i in range(n + 1):
                x = X0 + 0.1 + (X1 - X0 - 0.2) * i / n
                # hip bölgesinde mahyaya ulaşmadan kes
                dx = min(x - X0, X1 - x)
                frac = min(1.0, dx / h)
                if frac < 0.08:
                    continue
                ya = ye; yb = ye + (yr - ye) * frac
                za = ze + lift; zb = ze + (abs(yb - ye)) * t + lift
                PH.beam(parent, "%s_%d_%d" % (name, s, i), (x, ya, za), (x, yb - s * 0.05 * 0, zb), w, 0.06, m)
    else:
        n = int((Y1 - Y0) / step)
        for s in (-1, 1):
            xe = X0 if s < 0 else X1
            xr = (X0 + X1) / 2
            for i in range(n + 1):
                y = Y0 + 0.1 + (Y1 - Y0 - 0.2) * i / n
                dy = min(y - Y0, Y1 - y)
                frac = min(1.0, dy / h)
                if frac < 0.08:
                    continue
                xa = xe; xb = xe + (xr - xe) * frac
                za = ze + lift; zb = ze + abs(xb - xe) * t + lift
                PH.beam(parent, "%s_%d_%d" % (name, s, i), (xa, y, za), (xb, y, zb), w, 0.06, m)


def hip_ridges(parent, name, x0, x1, y0, y1, z_wall, pitch, ov, m, th=0.3, w=0.22, ridge_axis='X'):
    """Kırma çatının mahya + 4 köşe (hip) sırtı: kalın yuvarlak kapak (kil / kiremit sırtı)."""
    t = math.tan(math.radians(pitch))
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    ze = z_wall - ov * t
    h = min((X1 - X0) / 2, (Y1 - Y0) / 2)
    zr = ze + h * t
    xc = (X0 + X1) / 2; yc = (Y0 + Y1) / 2
    up = w * 0.3
    if ridge_axis == 'X':
        r0 = Vector((X0 + h, yc, zr + up)); r1 = Vector((X1 - h, yc, zr + up))
    else:
        r0 = Vector((xc, Y0 + h, zr + up)); r1 = Vector((xc, Y1 - h, zr + up))
    if (r1 - r0).length > 0.05:
        PH.pipe(parent, name + "_ridge", r0 - (r1 - r0).normalized() * 0.15, r1 + (r1 - r0).normalized() * 0.15, w * 0.7, m, segs=8)
    cs = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    for i, (cx_, cy_) in enumerate(cs):
        if ridge_axis == 'X':
            tgt = r0 if cx_ == X0 else r1
        else:
            tgt = r0 if cy_ == Y0 else r1
        PH.pipe(parent, "%s_hip%d" % (name, i), (cx_, cy_, ze + up * 0.7), tgt, w * 0.45, m, segs=6)
    return zr + up


def thatch_courses(parent, name, x0, x1, y0, y1, z_wall, pitch, ov, m, n=3, w=0.16, h=0.1, d0=0.35):
    """Saz katman basamakları: çatı yüzeyinde eş yükselti çizgilerinde (dikdörtgen kontur) kabarık şerit -> katmanlı saz görünüşü.
    İlk şerit saçak kenarından d0 içeride; n şerit mahyaya doğru eşit aralıkla."""
    t = math.tan(math.radians(pitch))
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    ze = z_wall - ov * t
    hmax = min((X1 - X0) / 2, (Y1 - Y0) / 2)
    for i in range(n):
        d = d0 + (hmax * 0.85 - d0) * i / max(1, n)
        z = ze + d * t + h * 0.3
        a0, a1, b0, b1 = X0 + d, X1 - d, Y0 + d, Y1 - d
        if a1 - a0 < 0.3 or b1 - b0 < 0.3:
            break
        for j, (p, q) in enumerate((((a0, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0)))):
            PH.beam(parent, "%s_%d_%d" % (name, i, j), (p[0], p[1], z), (q[0], q[1], z), w, h, m)


# ------------------------------------------------------------------ açıklıklar
def window(parent, name, axis, u, face, z0, w, h, P, glass=None, bars=3, out=-1, frame=None, depth=0.1, hbars=0):
    """Duvar boşluğuna pencere: kasa + içte cam / kâğıt (glass) + çıtalar. axis: duvarın uzandığı eksen ('X' / 'Y');
    u = boşluk merkezi (o eksende), face = duvar dış yüz koordinatı, out = dış yön işareti."""
    fm = frame or P['wood_dk']
    gm = glass or P['paper']
    def at(du, dn, dz):
        return (u + du, face + out * dn, z0 + dz) if axis == 'X' else (face + out * dn, u + du, z0 + dz)
    def sz(a, n, c):
        return (a, n, c) if axis == 'X' else (n, a, c)
    K.box(parent, name + "_g", at(0, -depth, h / 2), sz(w, 0.03, h), gm)
    for s in (-1, 1):
        K.box(parent, "%s_j%d" % (name, s), at(s * (w / 2 + 0.04), 0.02, h / 2), sz(0.08, 0.14, h + 0.16), fm)
    K.box(parent, name + "_sill", at(0, 0.05, -0.05), sz(w + 0.3, 0.2, 0.08), fm)
    K.box(parent, name + "_lin", at(0, 0.03, h + 0.05), sz(w + 0.24, 0.16, 0.1), fm)
    for i in range(bars):
        K.box(parent, "%s_b%d" % (name, i), at(-w / 2 + w * (i + 1) / (bars + 1), -depth + 0.05, h / 2), sz(0.035, 0.04, h), fm)
    for i in range(hbars):
        K.box(parent, "%s_hb%d" % (name, i), at(0, -depth + 0.05, h * (i + 1) / (hbars + 1)), sz(w, 0.04, 0.035), fm)


def threshold(parent, name, x, y, z_sill, w, P, axis='X', out=-1, step_depth=0.6, ground=0.0, m=None):
    """Kapı eşiği (ahşap sille) + kapı önünde basamak taş(lar)ı: rıht <= 0,16, basış >= 0,34. Katı."""
    m = m or P['stone']
    if axis == 'X':
        K.box(parent, name + "_sill", (x, y, z_sill - 0.04), (w + 0.2, 0.28, 0.1), P['wood_dk'], col=True)
    else:
        K.box(parent, name + "_sill", (x, y, z_sill - 0.04), (0.28, w + 0.2, 0.1), P['wood_dk'], col=True)
    dz = z_sill - ground
    n = max(0, int(math.ceil(dz / 0.16 - 1e-6)) - 1)
    if n <= 0:
        return
    R = dz / (n + 1)
    for i in range(n):
        top = z_sill - R * (i + 1)
        d = 0.14 + step_depth * 0.5 + i * 0.36
        if axis == 'X':
            K.box(parent, "%s_st%d" % (name, i), (x, y + out * d, (top + ground) / 2), (w + 0.5 + i * 0.2, 0.36 + 0.02, top - ground), m, col=True)
        else:
            K.box(parent, "%s_st%d" % (name, i), (x + out * d, y, (top + ground) / 2), (0.38, w + 0.5 + i * 0.2, top - ground), m, col=True)


def hearth_chimney(parent, name, x, y, z_floor, z_top, P, m_stack=None, r=0.28, square=True):
    """İç ocak (taş çerçeve + kor) ve tam üstünde çatıdan çıkan baca. Mantık: baca altında ocak."""
    K.box(parent, name + "_frame", (x, y, z_floor + 0.12), (1.0, 1.0, 0.24), P['stone_dk'])
    K.box(parent, name + "_ash", (x, y, z_floor + 0.2), (0.7, 0.7, 0.1), P['ash'])
    K.box(parent, name + "_ember", (x, y, z_floor + 0.27), (0.36, 0.3, 0.08), P['ember'])
    ms = m_stack or P['stone']
    if square:
        K.box(parent, name + "_stack", (x, y, (z_floor + 2.2 + z_top) / 2), (r * 2, r * 2, z_top - z_floor - 2.2), ms, col=True)
        K.box(parent, name + "_hood", (x, y, z_floor + 2.1), (1.1, 1.1, 0.25), ms)
        K.box(parent, name + "_cap", (x, y, z_top + 0.1), (r * 2 + 0.24, r * 2 + 0.24, 0.12), P['stone_dk'])
    else:
        K.cyl(parent, name + "_stack", (x, y, (z_floor + 2.2 + z_top) / 2), r, z_top - z_floor - 2.2, ms, segs=10, col=True)


def walk_col(parent, name, x0, x1, y0, y1, z, thick=0.12):
    """Katlı yerlerde üst yürüme yüzeyi: ayrı görünmez çarpışma levhası (üstü z)."""
    return RK.colonly_box(parent, name + "_walk", ((x0 + x1) / 2, (y0 + y1) / 2, z - thick / 2), (x1 - x0, y1 - y0, thick))


# ------------------------------------------------------------------ akan su (köpük çizgileri KK.Anim kemiklerinde)
def flow(an, name, pts, P, w=0.3, lanes=(-0.55, 0.0, 0.55), per_lane=3, k=2, length=0.24, sw=0.035, lift=0.012,
         body=True, th=0.04, side=(1, 0, 0), m_body=None, fade=0.2):
    """pts boyunca akan su: (isteğe bağlı) yassı su gövdesi + akış yönünde kayan beyaz köpük çizgileri.
    Döngü: s(t) = s0 + k*P*t/T (mod P), uçlarda ölçek -> 0 (görünmez sarma) -> kare 0 = kare N."""
    path = A.Path(pts)
    sv = Vector(side)
    if body:
        A.ribbon(an.root, name + "_body", pts, w, th, m_body or P['water'], side=sv)
    margin = 0.25
    Pp = path.L + 2 * margin
    rnd = random.Random(hash(name) & 0xffff)
    items = []
    for j, lx in enumerate(lanes):
        for i in range(per_lane):
            s0 = ((i + 0.41 * j + rnd.uniform(-0.15, 0.15)) / per_lane) * Pp
            bn = "%s_%d_%d" % (name, j, i)
            pos, tan = path.at(0)
            o = A.streak_mesh(an.root, "fx_" + bn, length * rnd.uniform(0.8, 1.2), sw, 0.006, P['foam'])
            o.location = pos
            an.rigid(bn, pos, [o], tail=pos + Vector((0, 0.05, 0)), roll=(0, 0, 1))
            items.append((bn, s0 % Pp, lx * w / 2))

    def pose(f, ph, out):
        for bn, s0, lx in items:
            s = (s0 + k * Pp * f / N) % Pp
            u = s - margin
            pos, tan = path.at(u)
            m = A._frame(pos, tan, sv)
            m.translation = pos + m.to_3x3() @ Vector((lx, 0, th / 2 + lift))
            if u <= 0 or u >= path.L:
                sc = 0.001
            else:
                a = min(1.0, min(u, path.L - u) / fade)
                sc = max(0.001, a * a * (3 - 2 * a))
            out[bn] = {'mat': m, 'scale': sc}
    an.pose(pose)
    return path


def channel(parent, name, pts, P, w=0.36, d=0.22, m=None, wall=0.1):
    """Açık taş oluk: pts (su yüzü merkez çizgisi) boyunca U kesitli taş kanal (taban + iki yan)."""
    m = m or P['stone']
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        a = Vector(a); b = Vector(b)
        dv = b - a
        hz = Vector((dv.x, dv.y, 0)).normalized()
        nrm = Vector((-hz.y, hz.x, 0))
        PH.beam(parent, "%s_bed%d" % (name, i), a - Vector((0, 0, d * 0.5 + 0.03)), b - Vector((0, 0, d * 0.5 + 0.03)), w + 2 * wall, 0.1, m)
        for s in (-1, 1):
            o = nrm * s * (w / 2 + wall / 2)
            PH.beam(parent, "%s_w%d_%d" % (name, i, s), a + o + Vector((0, 0, -0.02)), b + o + Vector((0, 0, -0.02)), wall, d + 0.08, m)


# ------------------------------------------------------------------ asılı / esnek
def herb_bundle(parent, name, top, P, m=None, L=0.45, r=0.09):
    """Kurutulan ot demeti: ip + bağ + ters koni demet (gerçek 3B)."""
    x, y, z = top
    objs = [PH.pipe(parent, name + "_cord", (x, y, z), (x, y, z - 0.14), 0.008, P['rope'], segs=4)]
    objs.append(K.cyl(parent, name + "_tie", (x, y, z - 0.16), r * 0.45, 0.05, P['rope'], segs=6))
    objs.append(K.cyl(parent, name + "_b", (x, y, z - 0.18 - L / 2), r * 0.35, L, m or P['herb'], segs=7, r2=r))
    o = A.merge(parent, name, objs)
    return o


def sudare(an, parent, name, p0, p1, h, P, m=None, slats=None, amp=5.0, phase=0.0):
    """Bambu / saz perde (sudare): üst çıtadan sarkan yatay çubuk dizisi (gerçek 3B şerit) - sheet ile salınır."""
    p0 = Vector(p0); p1 = Vector(p1)
    L = (p1 - p0).length
    u = (p1 - p0).normalized()
    m = m or P['bamboo']
    n = slats or max(6, int(h / 0.07))
    objs = []
    for i in range(n):
        z = -0.06 - (h - 0.08) * i / (n - 1)
        a = p0 + Vector((0, 0, z)); b = p1 + Vector((0, 0, z))
        objs.append(PH.beam(parent, "%s_s%d" % (name, i), a, b, 0.02, 0.05, m))
    for t in (0.2, 0.8):
        q = p0 + u * L * t
        objs.append(PH.beam(parent, "%s_tie%d" % (name, int(t * 10)), q + Vector((0, 0, 0.0)), q + Vector((0, 0, -h)), 0.012, 0.022, P['rope']))
    o = A.merge(parent, name, objs)
    PH.beam(parent, name + "_bar", p0 + Vector((0, 0, 0.02)), p1 + Vector((0, 0, 0.02)), 0.05, 0.05, P['wood_dk'])
    an.sheet(name, o, tuple(p0), tuple(p1), h, cols=2, nseg=3, amp=amp, k=1, lag=0.5, col_lag=0.4 + phase, side=0.15)
    return o


def shide_rope(an, parent, name, p0, p1, sag, P, n_shide=4, m_rope=None, r=0.05, phase=0.0):
    """Shimenawa: sarkık kalın halat + zikzak kâğıt (shide) — kâğıtlar ayrı ayrı salınır."""
    m_rope = m_rope or P['rope']
    rope, pts = A.sag_rope(parent, name + "_rope", p0, p1, sag, r, m_rope, n=12, segs=8)
    for i in range(n_shide):
        t = (i + 0.5) / n_shide
        idx = int(t * (len(pts) - 1))
        q = pts[idx] - Vector((0, 0, r))
        d = (Vector(p1) - Vector(p0)).normalized()
        objs = []
        zz = 0.0
        for j in range(4):
            off = d * (0.05 if j % 2 else -0.05)
            objs.append(K.box(parent, "%s_sh%d_%d" % (name, i, j), q + off + Vector((0, 0, -0.07 - zz)), (0.11, 0.006, 0.12), P['paper'],
                              rot=(0, 0, math.atan2(d.y, d.x))))
            zz += 0.11
        o = A.merge(parent, "%s_shide%d" % (name, i), objs)
        an.sway("%s_sw%d" % (name, i), tuple(q), [o], amp=(9.0, 5.0), k=(1, 2), phase=(phase + i * 1.3, i * 0.7), length=0.25)
    return rope


# ------------------------------------------------------------------ kar / buz
def snow_drift(parent, name, c, lx, ly, h, m, yaw=0.0, seed=1, col=True, skew=0.0):
    """Kar birikintisi: yassı, alt yarısı kesik, rüzgârın arkasında (yerel +Y) uzayan yumuşak tümsek.
    skew > 0: rüzgâr tarafı dik, arkası uzun kuyruk."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        if z < 0:
            v.co.z = 0.0
        else:
            v.co.z = z * h
        y = v.co.y
        v.co.x *= lx / 2 * rnd.uniform(0.92, 1.08)
        v.co.y = (y * ly / 2) * (1 + skew * y)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(yaw, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return K.mesh_obj(parent, name, bm, m, col=col, smooth=True)


def icicles(parent, name, p0, p1, n, m, seed=3, lmax=0.45):
    rnd = random.Random(seed)
    p0 = Vector(p0); p1 = Vector(p1)
    objs = []
    for i in range(n):
        q = p0.lerp(p1, (i + rnd.uniform(0.2, 0.8)) / n)
        L = rnd.uniform(0.15, lmax)
        # koni: alt uç sivri (yarıçap ~0), üst saçağa yapışık
        objs.append(K.cyl(parent, "%s_%d" % (name, i), q + Vector((0, 0, -L / 2)), 0.002, L, m, segs=5, r2=0.035, cap=True))
    return A.merge(parent, name, objs)


# ------------------------------------------------------------------ bitki (içe aktarılan glb; kendi ağacım yok)
def plant(root, asset, prop, loc, rot=0.0, scale=1.0):
    return RK.import_prop(root, asset, prop, loc, rot_z=rot, scale=scale)


def ray_down(objs, x, y, z_from=50.0):
    """İçe aktarılan mesh (kök) üstünde (x, y) noktasındaki en yüksek yüzey kotu; yoksa None."""
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    for o in objs:
        if o.type != 'MESH':
            continue
        mi = o.matrix_world.inverted()
        org = mi @ Vector((x, y, z_from)); dr = (mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        ok, loc, nrm, idx = o.evaluated_get(dg).ray_cast(org, dr)
        if ok:
            zw = (o.matrix_world @ loc).z
            best = zw if best is None else max(best, zw)
    return best


def ray_up(objs, x, y, z_from=0.0):
    """(x, y) noktasında z_from'dan yukarı ilk yüzey kotu (kök kemerinin alt yüzü); yoksa None."""
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    for o in objs:
        if o.type != 'MESH':
            continue
        mi = o.matrix_world.inverted()
        org = mi @ Vector((x, y, z_from)); dr = (mi.to_3x3() @ Vector((0, 0, 1))).normalized()
        ok, loc, nrm, idx = o.evaluated_get(dg).ray_cast(org, dr)
        if ok:
            zw = (o.matrix_world @ loc).z
            best = zw if best is None else min(best, zw)
    return best


def ctx_ground(cx, x0, x1, y0, y1, holes, z=0.0, rgb=(0.45, 0.55, 0.32)):
    """Yalnız görüntü bağlamı (glb'ye girmez): batık avlu / yarma / merdiven ağzı açık bırakılmış zemin. holes = [(x0,x1,y0,y1)].
    Görüntünün kendi yeşil zemini PH.ground_at ile aşağı indirilmeli."""
    m = K.mat("_ctx_ground", rgb)
    xs = sorted(set([x0, x1] + [h[0] for h in holes] + [h[1] for h in holes]))
    ys = sorted(set([y0, y1] + [h[2] for h in holes] + [h[3] for h in holes]))
    xs = [x for x in xs if x0 <= x <= x1]; ys = [y for y in ys if y0 <= y <= y1]
    k = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            mx = (xs[i] + xs[i + 1]) / 2; my = (ys[j] + ys[j + 1]) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes):
                continue
            K.box(cx, "_ctx_g%d" % k, (mx, my, z - 0.05), (xs[i + 1] - xs[i], ys[j + 1] - ys[j], 0.1), m)
            k += 1


def pent_roof(parent, name, x0, x1, y0, y1, ix0, ix1, iy0, iy1, z_wall, pitch, ov, m, th=0.16, col=True, open_front=False):
    """Kat arası saçak (geri çekilmiş üst katı çevreleyen halka çatı): dış duvar hattı x0..y1 z_wall kotunda, ov taşar;
    iç kenar üst kat duvarına (ix0..iy1) dayanır. open_front: ön (-Y) yüz yok (orada balkon var), yan yüzler y0'da kesilir.
    Döndürür: iç kenar kotu."""
    t = math.tan(math.radians(pitch))
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    ze = z_wall - ov * t
    d = min(ix0 - X0, X1 - ix1, Y1 - iy1, (iy0 - Y0) if not open_front else 99.0)
    zi = ze + d * t
    bm = bmesh.new()
    if open_front:
        Y0 = y0
        o = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
        i = [(ix0, Y0), (ix1, Y0), (ix1, iy1), (ix0, iy1)]
        quads = [(1, 2), (2, 3), (3, 0)]
    else:
        o = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
        i = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
        quads = [(0, 1), (1, 2), (2, 3), (3, 0)]
    vo = [bm.verts.new((p[0], p[1], ze)) for p in o]
    vi = [bm.verts.new((p[0], p[1], zi)) for p in i]
    for a, b in quads:
        f = bm.faces.new([vo[a], vo[b], vi[b], vi[a]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.mesh_obj(parent, name, bm, m, col=col)
    return zi
