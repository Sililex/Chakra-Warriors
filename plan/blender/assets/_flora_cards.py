"""Kartlı ağaç / çalı / çit üreteci (Konoha peyzajı). KURAL (kullanıcı 2026-12-15): küre / ikosfer / topak taç YASAK.
Yapı: gövde -> ana dallar -> ikincil dallar -> ince sürgünler; yaprak = alfa dokulu dal-ucu kartları (yaprak kümesi
resmi, sap kartın alt ortasında), sürgün uçlarında sık. Kartlar İKİ YÜZLÜ geometri (ön + ters sarımlı arka dörtgen, ikisi de
dışa bakan özel normal) -> hangi yönden bakılırsa bakılsın ışıklı; malzeme arka yüz kırpmalı (Godot'ta çift taraf
ayarına bağımlı değil). Ton: köşe rengi (tür tonları arasında rastgele + tacın içi / altı koyu, üstü açık).
Kaynak fotoğraflar: refs/flora_real (Acer palmatum, Somei-yoshino, Zelkova serrata sokak ağacı, kuromatsu, azalea).

Rüzgâr: her ana dal (altındakilerle birlikte) kendi dönme noktasında (dal dibinde) 2 sn kusursuz döngü (P.swing),
çalılarda her gövde. Çarpışma: gövde (+ kök şişkinliği) '-col' (görselin kendi şekli); dal / yaprakta fizik yok.

Kullanım: tree(root, name, kind, seed, base=(x,y,z), h=None) -> üçgen sayısı ; hedge(root, name, a, b, h, t, seed)
Türler: maple_green, maple_red, sakura, broadleaf, pine_jp, shrub_box, shrub_azalea, shrub_maple."""
import os, math, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _nature as N

UP = Vector((0, 0, 1))
_M = {}
DENS = 1.0          # sahne içi kullanımda kart yoğunluğu (bütçe): kart sayısı x DENS, kart boyu / sqrt(DENS)


# ------------------------------------------------------------------ dokular / malzemeler
def _tex_path(n):
    return os.path.join(K.TEX_DIR, n + ".png")


def _make_green_maple():
    """flora_leaf_maple (turuncu) -> yeşil yaz momijisi: parlaklığı yeşil rampaya eşle, alfa aynı."""
    out = _tex_path("fc_leaf_maple_green")
    if os.path.exists(out):
        return
    im = bpy.data.images.load(_tex_path("flora_leaf_maple"), check_existing=True)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lum = np.clip((a[..., 0] * 0.5 + a[..., 1] * 0.4 + a[..., 2] * 0.1 - 0.15) / 0.75, 0, 1)
    dark = np.array([0.10, 0.26, 0.05]); light = np.array([0.52, 0.80, 0.22])
    stem = (a[..., 0] < 0.35) & (a[..., 1] < 0.3)          # koyu kahve sap / damar
    rgb = dark[None, None, :] * (1 - lum[..., None]) + light[None, None, :] * lum[..., None]
    rgb[stem] = a[stem][:, :3] * 0.9
    a[..., :3] = rgb
    o = bpy.data.images.new("fc_leaf_maple_green", w, h, alpha=True)
    o.pixels = a.ravel()
    o.filepath_raw = out; o.file_format = 'PNG'; o.save()


def leaf_mat(tex):
    key = "leaf:" + tex
    if key in _M:
        return _M[key]
    if tex == "fc_leaf_maple_green":
        _make_green_maple()
    m = bpy.data.materials.new("M_fc_leafcard_" + tex)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(_tex_path(tex), check_existing=True)
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(ti.outputs["Color"], mx.inputs[6]); nt.links.new(va.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
    nt.links.new(ti.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
    try:
        m.blend_method = 'CLIP'
    except Exception:
        pass
    m.use_backface_culling = False      # glTF doubleSided: true (Godot'ta kart arkadan kaybolmasın; 2026-12-15 düzeltme)
    _M[key] = m
    return m


def bark_mat(tex, tint):
    key = "bark:%s:%s" % (tex, tint)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new("M_fc_barkcard_%s_%d" % (tex, len(_M)))
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(_tex_path(tex), check_existing=True)
    va = nt.nodes.new("ShaderNodeVertexColor"); va.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    nt.links.new(ti.outputs["Color"], mx.inputs[6]); nt.links.new(va.outputs["Color"], mx.inputs[7])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs[0].default_value = 1.0
    nt.links.new(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (*tuple(K._lin(c) for c in tint), 1)
    nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    npath = _tex_path(tex + "_n")
    if os.path.exists(npath):
        im = bpy.data.images.load(npath, check_existing=True); im.colorspace_settings.name = "Non-Color"
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.7
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    _M[key] = m
    return m


def core_mat(rgb):
    key = "core:%s" % (rgb,)
    if key not in _M:
        _M[key] = K.mat("M_fc_hedge_core_%d" % len(_M), rgb, rough=0.95)
    return _M[key]


# ------------------------------------------------------------------ tür tarifleri
# kind: trunk_h (gövde bölünme yüksekliği m), n_main, elev (ana dal yükselme açısı derece aralığı), main_len (m aralığı),
# from (ana dalın gövdede çıktığı yükseklik oranı), curl (dal kıvrımı), up (dal ucunun göğe dönüşü, eksi = sarkma),
# n2/len2 (ikincil dal sayısı / boy oranı), n3/len3 (sürgün), card (kart boyu m), per_tip (sürgün ucu kart sayısı),
# along (ikincil dal boyunca ek kart), tints (köşe rengi tonları), tex, bark, flat (kart düzlemi yataya yatma 0-1)
KINDS = {
    "broadleaf": dict(h=13.0, trunk_h=3.4, trunk_r=0.38, n_main=7, elev=(36, 58), main_len=(7.0, 9.5), frm=(0.78, 1.0),
                      curl=0.16, up=0.05, up2=-0.04, n2=6, len2=0.55, n3=5, len3=0.42, card=1.5, per_tip=3, along=1,
                      tints=[(0.78, 0.95, 0.62), (0.62, 0.84, 0.50), (0.90, 1.0, 0.70), (0.56, 0.78, 0.46)],
                      tex="leaf_broadleaf", bark="bark_broadleaf", bark_tint=(0.80, 0.76, 0.70), flat=0.15, roots=5, lean=0.04),
    "maple_green": dict(h=6.0, trunk_h=1.1, trunk_r=0.17, n_main=5, elev=(28, 50), main_len=(2.8, 3.8), frm=(0.7, 1.0),
                        curl=0.30, up=0.02, n2=5, len2=0.55, n3=4, len3=0.45, card=0.62, per_tip=4, along=1,
                        tints=[(0.95, 1.0, 0.9), (0.80, 0.92, 0.75), (1.0, 1.0, 0.82), (0.72, 0.84, 0.66)],
                        tex="fc_leaf_maple_green", bark="bark_broadleaf", bark_tint=(0.58, 0.50, 0.46), flat=0.55, roots=4, lean=0.08),
    "maple_young": dict(h=3.0, trunk_h=0.9, trunk_r=0.08, n_main=4, elev=(50, 72), main_len=(1.3, 1.8), frm=(0.7, 1.0),
                        curl=0.25, up=0.05, n2=5, len2=0.55, n3=4, len3=0.45, card=0.5, per_tip=4, along=1,
                        tints=[(0.95, 1.0, 0.9), (0.80, 0.92, 0.75), (1.0, 1.0, 0.82), (0.72, 0.84, 0.66)],
                        tex="fc_leaf_maple_green", bark="bark_broadleaf", bark_tint=(0.58, 0.50, 0.46), flat=0.55, roots=3, lean=0.05),
    "maple_red": dict(h=5.5, trunk_h=0.9, trunk_r=0.16, n_main=5, elev=(26, 48), main_len=(2.6, 3.6), frm=(0.6, 1.0),
                      curl=0.32, up=0.0, n2=5, len2=0.55, n3=4, len3=0.45, card=0.6, per_tip=3, along=1,
                      tints=[(1.0, 0.92, 0.88), (0.92, 0.80, 0.78), (1.0, 1.0, 0.92), (0.84, 0.70, 0.70)],
                      tex="bio_leaf_momiji", bark="bark_broadleaf", bark_tint=(0.55, 0.48, 0.45), flat=0.55, roots=4, lean=0.10),
    "sakura": dict(h=7.5, trunk_h=1.9, trunk_r=0.30, n_main=5, elev=(20, 40), main_len=(4.0, 5.6), frm=(0.75, 1.0),
                   curl=0.22, up=0.02, up2=0.0, n2=5, len2=0.52, n3=4, len3=0.45, card=1.25, per_tip=4, along=2,
                   tints=[(1.0, 0.97, 0.98), (1.0, 0.92, 0.95), (0.95, 0.90, 0.93), (1.0, 1.0, 1.0)],
                   tex="fc_leaf_sakura_bloom", bark="bark_broadleaf", bark_tint=(0.42, 0.34, 0.34), flat=0.35, roots=5, lean=0.06),
    "pine_jp": dict(h=8.0, trunk_h=7.4, trunk_r=0.26, n_main=9, elev=(-14, 8), main_len=(1.4, 2.9), frm=(0.42, 0.95),
                    curl=0.24, up=0.06, n2=3, len2=0.5, n3=1, len3=0.45, card=0.85, per_tip=9, along=0,
                    tints=[(0.80, 0.88, 0.78), (0.66, 0.76, 0.66), (0.92, 0.98, 0.86), (0.60, 0.70, 0.62)],
                    tex="leaf_pine", bark="bark_pine", bark_tint=(0.62, 0.55, 0.52), flat=0.78, roots=4, lean=0.22,
                    trunk_curl=0.22, pad=True),
    "cypress": dict(h=7.0, trunk_h=6.9, trunk_r=0.17, n_main=11, elev=(25, 55), main_len=(0.9, 1.6), frm=(0.12, 0.98),
                    curl=0.2, up=0.18, n2=2, len2=0.55, n3=2, len3=0.5, card=0.85, per_tip=3, along=1,
                    tints=[(0.80, 0.88, 0.80), (0.68, 0.78, 0.70), (0.90, 0.96, 0.86)],
                    tex="flora_leaf_cypress", bark="bark_broadleaf", bark_tint=(0.55, 0.42, 0.36), flat=0.0, roots=3, lean=0.02,
                    cone=True),
    "shrub_box": dict(h=1.2, trunk_h=0.05, trunk_r=0.035, n_main=7, elev=(45, 78), main_len=(0.6, 0.95), frm=(0.0, 1.0),
                      curl=0.25, up=0.05, n2=3, len2=0.5, n3=2, len3=0.5, card=0.34, per_tip=3, along=2,
                      tints=[(0.70, 0.86, 0.58), (0.56, 0.74, 0.48), (0.80, 0.94, 0.64)],
                      tex="leaf_broadleaf", bark="bark_broadleaf", bark_tint=(0.5, 0.45, 0.4), flat=0.2, roots=0, lean=0.0, stems=True),
    "shrub_azalea": dict(h=1.0, trunk_h=0.05, trunk_r=0.03, n_main=8, elev=(30, 65), main_len=(0.55, 0.85), frm=(0.0, 1.0),
                         curl=0.25, up=0.04, n2=3, len2=0.5, n3=2, len3=0.5, card=0.32, per_tip=3, along=2,
                         tints=[(0.62, 0.78, 0.52), (0.50, 0.66, 0.44), (0.72, 0.86, 0.58)],
                         tex="leaf_broadleaf", bark="bark_broadleaf", bark_tint=(0.5, 0.45, 0.4), flat=0.25, roots=0, lean=0.0,
                         stems=True, bloom=("fc_leaf_azalea", [(1.0, 1.0, 1.0), (0.92, 0.9, 0.92), (1.0, 0.95, 1.0)], 0.32)),
    "shrub_maple": dict(h=1.6, trunk_h=0.1, trunk_r=0.045, n_main=6, elev=(30, 60), main_len=(0.9, 1.3), frm=(0.0, 1.0),
                        curl=0.3, up=0.02, n2=3, len2=0.5, n3=2, len3=0.5, card=0.4, per_tip=3, along=1,
                        tints=[(1.0, 0.92, 0.88), (0.90, 0.80, 0.78), (1.0, 1.0, 0.9)],
                        tex="bio_leaf_momiji", bark="bark_broadleaf", bark_tint=(0.5, 0.42, 0.4), flat=0.45, roots=0, lean=0.0, stems=True),
}


def _rv(rnd):
    return Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))


def _path(p0, d, L, n, rnd, curl, up):
    pts = [Vector(p0)]
    dd = Vector(d).normalized()
    for i in range(n):
        dd = (dd + _rv(rnd) * curl + UP * up).normalized()
        pts.append(pts[-1] + dd * (L / n))
    return pts


def _smooth(pts, sub):
    """Catmull-Rom alt bölme: kontrol noktalarından geçen yumuşak eğri (dirsek kırığı yok); ilk nokta aynen kalır."""
    if sub <= 1 or len(pts) < 3:
        return [Vector(p) for p in pts]
    P_ = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(sub):
            t = k / sub
            t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(Vector(pts[-1]))
    return out


def _dist_polyline(q, pts, radii):
    """q'nun çizgi merkezine uzaklığı ve o noktadaki yarıçap."""
    best = (1e9, 0.0)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ab = b - a
        L2 = ab.length_squared
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, (q - a).dot(ab) / L2))
        d = (q - (a + ab * t)).length
        if d < best[0]:
            best = (d, radii[i] + (radii[i + 1] - radii[i]) * t)
    return best


def _at(pts, t):
    t = max(0.0, min(1.0, t)) * (len(pts) - 1)
    i = min(int(t), len(pts) - 2)
    f = t - i
    return pts[i].lerp(pts[i + 1], f), (pts[i + 1] - pts[i]).normalized()


def _perp(d, rnd):
    a = d.cross(UP if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    b = d.cross(a).normalized()
    ang = rnd.uniform(0, 2 * math.pi)
    return a * math.cos(ang) + b * math.sin(ang)


class _Group:
    """bir rüzgâr grubu: kendi MB'si (dal tüpleri + kartlar), dönme noktası."""

    def __init__(self, pivot):
        self.pivot = Vector(pivot)
        self.mb = N.MB()
        self.cards = []      # (taban, yukarı, genişlik ekseni, boy, ton, malzeme 1|2)


def _tube(mb, pts, r0, r1, segs, mat, pivot, col=(1, 1, 1), cap=True, radii=None):
    n = len(pts)
    radii = radii or [r0 + (r1 - r0) * (i / (n - 1)) for i in range(n)]
    base = len(mb.v)
    N.tube(mb, [p - pivot for p in pts], radii, mat, segs=segs, u_rep=1.0 if segs < 6 else 2.0, v_len=1.5, cap_end=cap)
    for i in range(base, len(mb.v)):
        mb.col[i] = col


def _emit_cards(g, center, rad, rnd):
    """kartları iki yüzlü dörtgen olarak MB'ye yaz; normal = tacın merkezinden dışa (elipsoid) + kart normali."""
    mb = g.mb
    for (base, up, wax, s, tone, mi) in g.cards:
        q = base - g.pivot
        p0 = q - wax * (s / 2); p1 = q + wax * (s / 2)
        p2 = p1 + up * s; p3 = p0 + up * s
        mid = base + up * (s / 2)
        d = mid - center
        nout = Vector((d.x / rad.x, d.y / rad.y, d.z / rad.z))
        if nout.length < 1e-4:
            nout = UP.copy()
        nout.normalize()
        pn = wax.cross(up).normalized()
        if pn.dot(nout) < 0:
            pn = -pn
        cn = (nout * 0.7 + pn * 0.3 + UP * 0.15).normalized()
        quad = [p0, p1, p2, p3]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        ids = [mb.vert(v, None, cn=cn, col=tone) for v in quad]
        mb.face(ids, uvs, mi)
        ids2 = [mb.vert(v, None, cn=cn, col=tone) for v in quad]
        mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)


def tree(root, name, kind, seed, base=(0, 0, 0), h=None, amp=None, phase=0.0, col=True, anim=True, yaw=None, _fix=1.0, dens=None):
    """Yapısal kartlı ağaç / çalı. Döndürür: üçgen sayısı."""
    S = dict(KINDS[kind])
    dn = DENS if dens is None else dens
    S_per0 = S["per_tip"]
    if dn < 0.999:
        S["per_tip"] = max(1, int(math.ceil(S["per_tip"] * dn - 0.15)))
        S["card"] = S["card"] * math.sqrt(S_per0 / (S["per_tip"] * 1.15))
        S["along"] = 0 if dn < 0.6 else S["along"]
        if dn < 0.6:
            S["n2"] = max(2, S["n2"] - 1)
            if S.get("stems"):
                S["n_main"] = max(4, int(round(S["n_main"] * 0.7)))
        if dn < 0.45:
            S["n3"] = max(2, S["n3"] - 2)
        if dn < 0.3:
            S["n2"] = max(2, S["n2"] - 1)
    lowpoly = dn < 0.5
    rnd = random.Random(seed)
    base = Vector(base)
    sc = ((h / S["h"]) if h else 1.0) * _fix
    m_bark = bark_mat(S["bark"], S["bark_tint"])
    m_leaf = leaf_mat(S["tex"])
    m_bloom = leaf_mat(S["bloom"][0]) if S.get("bloom") else None
    mats = [m_bark, m_leaf] + ([m_bloom] if m_bloom else [])
    yaw0 = rnd.uniform(0, 2 * math.pi) if yaw is None else yaw
    shrub = S.get("stems", False)
    amp = amp if amp is not None else (0.05 if shrub else 0.022)

    # ---- gövde
    trunk = _Group(base)
    lean_dir = Vector((math.cos(yaw0), math.sin(yaw0), 0))
    th = S["trunk_h"] * sc
    tr = S["trunk_r"] * sc
    if not shrub:
        tpts = [base.copy()]
        nseg = 7
        dd = (UP + lean_dir * S["lean"]).normalized()
        for i in range(nseg):
            if S.get("trunk_curl"):
                dd = (dd + _rv(rnd) * S["trunk_curl"] * 0.5 + lean_dir * 0.06 * (1 if i < 4 else -0.5)).normalized()
            else:
                dd = (dd + _rv(rnd) * 0.04).normalized()
            tpts.append(tpts[-1] + dd * (th / nseg))
        tpts[0] = base + Vector((0, 0, -0.25 * sc))
        tpts = _smooth(tpts, 2)
        nT = len(tpts)
        # yarıçap: dipte şişkin, çatala doğru incelir; tepe ucu dalların içinde kalacak kadar ince (düz kesik tepe yok)
        trad = [tr * (1.12 - 0.45 * (i / (nT - 1)) ** 1.2) for i in range(nT)]
        trad[-1] = tr * 0.38
        _tube(trunk.mb, tpts, 0, 0, 10, 0, base, col=(0.95, 0.95, 0.95), radii=trad)
        # kök payandaları (zemine gömülür)
        for k in range(S["roots"]):
            a = yaw0 + 2 * math.pi * k / S["roots"] + rnd.uniform(-0.3, 0.3)
            d = Vector((math.cos(a), math.sin(a), 0))
            rp = [base + UP * (tr * 1.6), base + d * tr * 1.3 + UP * (tr * 0.4), base + d * tr * 2.6 + UP * (-0.08 * sc)]
            _tube(trunk.mb, rp, tr * 0.55, tr * 0.12, 6, 0, base, col=(0.85, 0.85, 0.82))
    else:
        tpts = [base.copy(), base + UP * max(0.05, th)]
        trad = [0.0, 0.0]

    groups = []
    joins = []          # (ad, dal kökü, ebeveyn merkez çizgisi, ebeveyn yarıçapları) -> bağlantı denetimi
    tips = []
    floor_z = base.z + max(th * 0.55, S["h"] * sc * 0.22)
    # ---- ana dallar
    nm = S["n_main"]
    golden = 2.39996
    for i in range(nm):
        f = S["frm"][0] + (S["frm"][1] - S["frm"][0]) * ((i + 0.5) / nm if not shrub else rnd.random())
        if shrub:
            sp = base + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0)) * sc
            tdir = UP
        else:
            sp, tdir = _at(tpts, f)
        az = yaw0 + i * golden + rnd.uniform(-0.25, 0.25)
        el = math.radians(rnd.uniform(*S["elev"]))
        hd = Vector((math.cos(az), math.sin(az), 0))
        d = (hd * math.cos(el) + UP * math.sin(el)).normalized()
        L1 = rnd.uniform(*S["main_len"]) * sc
        if S.get("cone"):                  # servi / hinoki: alttan üste kısalan dallar (dar koni siluet)
            L1 *= (1.15 - 0.85 * f)
        if not shrub and f > 0.96:          # tepe lideri (geniş yapraklı): daha dik
            d = (d + UP * 0.6).normalized()
        if shrub:                          # çalı: tek nesne, dipten tek pivot (çizim çağrısı az)
            if not groups:
                groups.append(_Group(base))
            g = groups[0]
        elif len(groups) >= 6:             # en çok 6 rüzgâr grubu (nesne / çizim çağrısı sınırı): dal bir gruba katılır
            g = groups[i % 6]
        else:
            g = _Group(sp)
        p1 = _path(sp, d, L1, 6 if not (shrub or S.get("cone")) else 4, rnd, S["curl"], S["up"])
        if not shrub:                      # dal yere sarkmaz (kök noktası gövdede kalır, yalnız sonraki noktalar)
            for q_ in p1[2:]:
                q_.z = max(q_.z, floor_z)
        p1 = _smooth(p1, 1 if shrub else (2 if lowpoly else 3))
        r1 = (tr * (0.62 if not shrub else 1.0)) * (0.85 + 0.3 * rnd.random()) * (1.0 if S["n_main"] < 8 else 0.8)
        rad1 = [r1 + (r1 * 0.25 - r1) * (k / (len(p1) - 1)) for k in range(len(p1))]
        _tube(g.mb, p1, 0, 0, (5 if lowpoly else 7) if not shrub else 3, 0, g.pivot, col=(0.9, 0.9, 0.9), radii=rad1)
        if not shrub:
            joins.append(("main%d" % i, p1[0], tpts, trad))
        # ikincil dallar
        n2 = S["n2"]
        for j in range(n2):
            t = 0.22 + 0.78 * (j + rnd.uniform(0.2, 0.8)) / n2
            q, qd = _at(p1, t)
            side = _perp(qd, rnd)
            if S["flat"] > 0.5:          # katmanlı (çam / momiji): yan dallar yataya
                side = Vector((side.x, side.y, side.z * 0.3)).normalized()
            d2 = (qd * 0.55 + side * 0.75 + UP * 0.12).normalized()
            L2 = L1 * S["len2"] * rnd.uniform(0.7, 1.15) * (1.15 - 0.5 * t)
            p2 = _path(q, d2, L2, 4 if not shrub else 3, rnd, S["curl"] * 1.2, S.get("up2", S["up"]))
            if not shrub:
                for q_ in p2[2:]:
                    q_.z = max(q_.z, floor_z)
            if not lowpoly:
                p2 = _smooth(p2, 2)
            r2 = r1 * (1 - t * 0.6) * 0.55
            rad2 = [r2 + (r2 * 0.3 - r2) * (k / (len(p2) - 1)) for k in range(len(p2))]
            if not shrub or r2 > 0.012:
                _tube(g.mb, p2, 0, 0, 5 if (r2 > 0.03 and not lowpoly) else 3, 0, g.pivot, col=(0.85, 0.85, 0.85), radii=rad2)
            joins.append(("main%d.b%d" % (i, j), p2[0], p1, rad1))
            # sürgünler
            for k in range(S["n3"]):
                t3 = 0.35 + 0.65 * (k + rnd.random()) / S["n3"]
                q3, qd3 = _at(p2, t3)
                d3 = (qd3 * 0.6 + _perp(qd3, rnd) * 0.6 + UP * 0.15).normalized()
                if S["flat"] > 0.5:
                    d3 = Vector((d3.x, d3.y, d3.z * 0.4)).normalized()
                L3 = L2 * S["len3"] * rnd.uniform(0.7, 1.2)
                e3 = q3 + d3 * L3
                if not shrub:              # sürgün ucu yere sarkmaz
                    e3.z = max(e3.z, min(q3.z, floor_z))
                r3 = max(0.006, r2 * 0.35)
                joins.append(("main%d.b%d.t%d" % (i, j, k), q3, p2, rad2))
                if r3 > 0.012 and not lowpoly:
                    _tube(g.mb, [q3, (q3 + e3) / 2 + _rv(rnd) * L3 * 0.06, e3], r3, r3 * 0.4, 3, 0, g.pivot, col=(0.8, 0.8, 0.8), cap=False)
                tips.append((g, e3, d3, 1.0))
            tips.append((g, p2[-1], (p2[-1] - p2[-2]).normalized(), 1.1))
            for a_ in range(S["along"]):
                q4, qd4 = _at(p2, rnd.uniform(0.35, 0.85))
                tips.append((g, q4, (qd4 + _perp(qd4, rnd)).normalized(), 0.85))
        tips.append((g, p1[-1], (p1[-1] - p1[-2]).normalized(), 1.1))
        if shrub:
            for a_ in range(2):
                q4, qd4 = _at(p1, rnd.uniform(0.3, 0.8))
                tips.append((g, q4, (qd4 + _perp(qd4, rnd)).normalized(), 0.9))
        if not shrub and g not in groups:
            groups.append(g)

    # ---- kartlar
    tp = [t[1] for t in tips]
    lo = Vector((min(p.x for p in tp), min(p.y for p in tp), min(p.z for p in tp)))
    hi = Vector((max(p.x for p in tp), max(p.y for p in tp), max(p.z for p in tp)))
    center = (lo + hi) / 2
    rad = Vector((max(0.2, (hi.x - lo.x) / 2), max(0.2, (hi.y - lo.y) / 2), max(0.2, (hi.z - lo.z) / 2)))
    cs = S["card"] * sc ** 0.75
    if S.get("pad") and groups:        # çam: gövde tepesi de bir yastık taşır (çıplak kütük ucu kalmaz)
        tips.append((groups[-1], tpts[-1], UP.copy(), 1.2))
    for (g, p, d, w) in tips:
        for c in range(S["per_tip"]):
            dv = p - center
            out = Vector((dv.x / rad.x, dv.y / rad.y, dv.z / rad.z))
            out = out.normalized() if out.length > 1e-3 else UP.copy()
            bloom_card = bool(m_bloom) and rnd.random() < S["bloom"][2]
            if S.get("pad"):
                # kuromatsu yastığı: uçta yatay disk; kartlar ışınsal yatık (iğne demetleri dışa-yukarı), disk arası boşluk
                ang = rnd.uniform(0, 2 * math.pi)
                rad_d = Vector((math.cos(ang), math.sin(ang), 0))
                up = (rad_d + UP * rnd.uniform(0.15, 0.55)).normalized()
                wax = rad_d.cross(UP).normalized()
                pn = up.cross(wax).normalized() * -1
                s = cs * w * rnd.uniform(0.75, 1.15)
                bp = p + rad_d * rnd.uniform(0.0, 0.45) * s - up * s * 0.25 + UP * rnd.uniform(-0.08, 0.12) * s
            else:
                if S["flat"] > 0.5:           # katman: kart yüzü göğe ve yana (momiji katmanı)
                    out = (out * (1 - S["flat"]) + UP * S["flat"]).normalized()
                else:                         # tepe kartları da yana dönük (yerden bakışta kenar-çizgi değil yüz görünür)
                    kz = 0.35 if shrub else 0.6
                    out = Vector((out.x, out.y, out.z * kz)).normalized() if Vector((out.x, out.y, out.z * kz)).length > 0.1 else out
                # kart düzlemi normali ~ dışa (dışarıdan yüz yüze görünür), rastgele sapma; çiçek kartı daha az sapar
                pn = (out + _rv(rnd) * (0.18 if bloom_card else 0.45)).normalized()
                up = d + UP * 0.35 + _rv(rnd) * 0.4
                up = (up - pn * up.dot(pn))
                up = up.normalized() if up.length > 1e-3 else _perp(pn, rnd)
                wax = up.cross(pn).normalized()
                s = cs * w * rnd.uniform(0.75, 1.2) * (0.75 if bloom_card else 1.0)
                bp = p - up * s * 0.12 + _rv(rnd) * s * 0.12 + (out * s * 0.15 if bloom_card else Vector())
            hz = (p.z - lo.z) / max(0.1, hi.z - lo.z)
            rr = math.sqrt(((p.x - center.x) / rad.x) ** 2 + ((p.y - center.y) / rad.y) ** 2)
            ao = (0.62 + 0.38 * hz) * (0.78 + 0.22 * min(1.0, rr))
            tint = rnd.choice(S["tints"])
            jit = rnd.uniform(0.92, 1.06)
            mi = 1
            if bloom_card:
                mi = 2
                tint = rnd.choice(S["bloom"][1])
            tone = tuple(min(1.0, max(0.0, tc * ao * jit)) for tc in tint)
            g.cards.append((bp, up, wax, s, tone, mi))

    if h and _fix == 1.0:              # son boy = istenen boy (dallar tarif boyunu aşabilir): ölç, bir kez ölçekle
        top = max([v.z for v in trunk.mb.v] + [max((v + g.pivot - base).z for v in g.mb.v) for g in groups if g.mb.v] +
                  [(c[0] + c[1] * c[3] - base).z for g in groups for c in g.cards])
        if abs(top / h - 1) > 0.03:
            return tree(root, name, kind, seed, base, h, amp, phase, col, anim, yaw, _fix=h / top, dens=dens)
    # bağlantı denetimi: her dalın kökü ebeveyninin merkez çizgisine (ebeveyn yarıçapı + 2 cm) içinde olmalı
    worst = -1e9; maxd = 0.0; fails = []
    for (jn, q, ppts, prad) in joins:
        dd, rr = _dist_polyline(q, ppts, prad)
        gap = dd - (rr + 0.02)
        worst = max(worst, dd - rr); maxd = max(maxd, dd)
        if gap > 0:
            fails.append((jn, round(dd, 3), round(rr, 3)))
    print("FLORA_CHECK %s kind=%s branches=%d max_root_dist=%.4f m max(dist-parent_radius)=%.4f m (limit +0.02) fails=%d %s" % (name, kind, len(joins), maxd, worst, len(fails), fails[:5]))
    if fails:
        raise RuntimeError("FLORA_CHECK_FAIL %s %s" % (name, fails[:5]))
    tris = 0
    tname = name + "_trunk" + ("-col" if col and not shrub else "")
    if trunk.mb.f:
        o = trunk.mb.build(root, tname, mats, smooth=True)
        o.location = base
        tris += trunk.mb.tris()
    for gi, g in enumerate(groups):
        _emit_cards(g, center, rad, rnd)
        pv = BK.pivot(root, "%s_br%d" % (name, gi), g.pivot)
        o = g.mb.build(pv, "%s_br%d_m" % (name, gi), mats, smooth=True)
        tris += g.mb.tris()
        if anim:
            a = amp * (1.0 if not shrub else 1.0) * rnd.uniform(0.8, 1.2)
            P.swing(pv, ax=a, ay=a * 0.8, az=a * 0.3, phase=phase + gi * 1.3 + rnd.uniform(0, 0.6), harm=1 if not shrub else 2)
    return tris


# ------------------------------------------------------------------ budanmış çit (kartlardan)
def hedge(root, name, a, b, h, t, seed, tex="leaf_broadleaf", tints=None, card=0.38, dens=52.0, col=True, core_rgb=(0.16, 0.30, 0.12),
          anim=True, bloom=None):
    if DENS < 0.999:
        card = card / math.sqrt(max(0.25, DENS)) ** 0.8
        dens = dens * DENS
    """a->b (yer düzlemi, z=a.z) boyunca h yükseklik, t kalınlık. Budanmış yüzeyde dışa çıkıntılı kart halısı + koyu iç
    gövde (görünmez arayı kapatır, çarpışma = bu gövde). Üstte serbest uzamış sürgünler rüzgârda sallanır."""
    rnd = random.Random(seed)
    a = Vector(a); b = Vector(b)
    xa = (b - a); Ln = xa.length; xa.normalize()
    ya = UP.cross(xa).normalized()
    tints = tints or [(0.66, 0.84, 0.54), (0.54, 0.72, 0.46), (0.76, 0.92, 0.6), (0.6, 0.8, 0.5)]
    m_leaf = leaf_mat(tex)
    m_core = core_mat(core_rgb)
    m_bloom = leaf_mat(bloom[0]) if bloom else None
    mats = [m_core, m_leaf] + ([m_bloom] if m_bloom else [])
    mb = N.MB()
    mbc = N.MB()
    # iç gövde: hafif yuvarlatılmış kesit (7 noktalı profil) x boy
    prof = [(-t / 2 + 0.06, 0.0), (-t / 2 + 0.04, h * 0.6), (-t / 2 + 0.12, h - 0.06), (0, h - 0.02), (t / 2 - 0.12, h - 0.06),
            (t / 2 - 0.04, h * 0.6), (t / 2 - 0.06, 0.0)]
    rings = []
    nseg = max(1, int(Ln / 1.0))
    for i in range(nseg + 1):
        u = Ln * i / nseg
        rings.append([mbc.vert(a + xa * u + ya * (py * 0.92) + UP * (pz * 0.94), col=(1, 1, 1)) for (py, pz) in prof])
    for i in range(nseg):
        for k in range(len(prof) - 1):
            mbc.face((rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
    for r_, rev in ((rings[0], True), (rings[-1], False)):
        ids = list(reversed(r_)) if rev else list(r_)
        mbc.face(ids, [(0, 0)] * len(ids), 0)
    # kart halısı: üst + iki yan + uçlar
    cards = []

    def put(p, nrm, w=1.0, shade=1.0):
        s = card * rnd.uniform(0.8, 1.2) * w
        pn = (nrm + _rv(rnd) * 0.4).normalized()          # kart yüzü dışa bakar (kenar-çizgi kart yok)
        up = UP + _rv(rnd) * 0.6 + nrm * 0.3
        up = up - pn * up.dot(pn)
        up = up.normalized() if up.length > 1e-3 else _perp(pn, rnd)
        wax = up.cross(pn).normalized()
        bp = p - up * s * 0.45 + nrm * 0.02
        tint = rnd.choice(tints)
        mi = 1
        if m_bloom and shade > 0.99 and rnd.random() < bloom[2]:
            mi = 2; tint = rnd.choice(bloom[1])
        hz = max(0.0, min(1.0, (p.z - a.z) / h))
        ao = (0.66 + 0.34 * hz) * shade
        cards.append((bp, up, wax, s, tuple(min(1.0, c * ao * rnd.uniform(0.92, 1.06)) for c in tint), mi, nrm))
    area_top = Ln * t; area_side = Ln * h
    for _ in range(int(area_top * dens)):
        u = rnd.uniform(0.05, Ln - 0.05); v = rnd.uniform(-t / 2 + 0.05, t / 2 - 0.05)
        nrm = (UP + ya * (v / t) * 0.8).normalized()
        put(a + xa * u + ya * v + UP * (h - 0.06 + rnd.uniform(-0.04, 0.03)), nrm)
    for s_ in (-1, 1):
        for _ in range(int(area_side * dens * 0.8)):
            u = rnd.uniform(0.05, Ln - 0.05); z = rnd.uniform(0.08, h - 0.1)
            nrm = (ya * s_ + UP * 0.1).normalized()
            inset = 0.04 * (1 - z / h)
            put(a + xa * u + ya * s_ * (t / 2 - 0.08 - inset) + UP * z, nrm)
    for e_, uu in ((-1, 0.02), (1, Ln - 0.02)):
        for _ in range(int(t * h * dens)):
            v = rnd.uniform(-t / 2 + 0.06, t / 2 - 0.06); z = rnd.uniform(0.08, h - 0.1)
            put(a + xa * uu + xa * e_ * 0.02 + ya * v + UP * z, xa * e_)
    # iç katmanlar: düz gövde yerine içe doğru koyulaşan kart kabukları (derinlik + arkayı kapatır)
    for inset, shade, w_, dk in ((0.13, 0.55, 1.4, 0.3), (0.26, 0.34, 1.8, 0.17)):
        ti = max(0.08, t - 2 * inset); hi = max(0.2, h - inset)
        for _ in range(int(Ln * ti * dens * dk)):
            u = rnd.uniform(0.05, Ln - 0.05); v = rnd.uniform(-ti / 2, ti / 2)
            put(a + xa * u + ya * v + UP * (hi - 0.06), (UP + ya * (v / ti) * 0.8).normalized(), w_, shade)
        for s_ in (-1, 1):
            for _ in range(int(Ln * hi * dens * dk * 0.8)):
                u = rnd.uniform(0.05, Ln - 0.05); z = rnd.uniform(0.05, hi - 0.08)
                put(a + xa * u + ya * s_ * (ti / 2 - 0.04) + UP * z, (ya * s_ + UP * 0.1).normalized(), w_, shade)
        for e_, uu in ((-1, inset), (1, Ln - inset)):
            for _ in range(int(ti * hi * dens * dk)):
                put(a + xa * uu + ya * rnd.uniform(-ti / 2, ti / 2) + UP * rnd.uniform(0.05, hi - 0.08), xa * e_, w_, shade)
    g = _Group(Vector((0, 0, 0)))
    g.mb = mb
    for (bp, up, wax, s, tone, mi, nrm) in cards:
        g.cards.append((bp, up, wax, s, tone, mi))
    # normal: yüzey normali (kesit merkezine göre)
    _emit_hedge(g, a, xa, ya, h, t)
    if col:                                   # gövde yalnız çarpışma (görünmez): görünen her şey yaprak kartı
        mbc.build(root, name + "_core-colonly", [m_core], smooth=False)
    mb.build(root, name + "_leaves", [m_core] + mats[1:], smooth=True)
    tris = mb.tris()
    # üstten taşan serbest sürgünler (budamadan sonra uzamış), sallanır
    if anim:
        for k in range(max(2, int(Ln / 1.2))):
            u = rnd.uniform(0.3, Ln - 0.3); v = rnd.uniform(-t / 3, t / 3)
            p = a + xa * u + ya * v + UP * (h - 0.1)
            pv = BK.pivot(root, "%s_sprig%d" % (name, k), p)
            g2 = _Group(p)
            for c in range(3):
                d = (UP + _rv(rnd) * 0.35).normalized()
                s = card * rnd.uniform(0.8, 1.1)
                g2.cards.append((p + _rv(rnd) * 0.04, d, _perp(d, rnd), s, tuple(min(1.0, x * 1.05) for x in rnd.choice(tints)), 1))
            _emit_cards(g2, p - UP * 0.5, Vector((0.5, 0.5, 0.5)), rnd)
            g2.mb.build(pv, "%s_sprig%d_m" % (name, k), mats, smooth=True)
            tris += g2.mb.tris()
            P.swing(pv, ax=0.06, ay=0.05, phase=k * 1.1, harm=2)
    return tris


def _emit_hedge(g, a, xa, ya, h, t):
    mb = g.mb
    for (bp, up, wax, s, tone, mi) in g.cards:
        p0 = bp - wax * (s / 2); p1 = bp + wax * (s / 2); p2 = p1 + up * s; p3 = p0 + up * s
        mid = bp + up * (s / 2)
        rel = mid - a
        v = rel.dot(ya); z = rel.z
        nout = (ya * (v / (t / 2)) + UP * max(0.0, (z - h * 0.55) / (h * 0.45)) * 1.2)
        if nout.length < 1e-3:
            nout = UP.copy()
        cn = (nout.normalized() * 0.8 + UP * 0.2).normalized()
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        ids = [mb.vert(q, None, cn=cn, col=tone) for q in (p0, p1, p2, p3)]
        mb.face(ids, uvs, mi)
        ids2 = [mb.vert(q, None, cn=cn, col=tone) for q in (p0, p1, p2, p3)]
        mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)


# ------------------------------------------------------------------ sarkan sarmaşık / sürgün demeti (kartlı)
def strands(root, name, pivot, paths, seed, tex="leaf_broadleaf", tints=None, card=0.26, per_m=9.0, outward=(0, -1, 0),
            stem_r=0.008, amp=(0.015, 0.04), phase=0.0, bloom=None, anim=True):
    """paths: dünya koordinatında nokta dizileri (her biri bir sap). Sap ince tüp, boyunca yaprak kartları (dışa bakan).
    Hepsi tek pivotta sallanır (sarkan sarmaşık perdesi, vazodaki sakaki dalı, budamadan kaçan sürgün)."""
    rnd = random.Random(seed)
    tints = tints or [(0.62, 0.80, 0.50), (0.50, 0.68, 0.42), (0.72, 0.88, 0.56)]
    m_stem = bark_mat("bark_broadleaf", (0.45, 0.42, 0.30))
    m_leaf = leaf_mat(tex)
    m_bloom = leaf_mat(bloom[0]) if bloom else None
    mats = [m_stem, m_leaf] + ([m_bloom] if m_bloom else [])
    pv = Vector(pivot)
    g = _Group(pv)
    ow = Vector(outward).normalized()
    cs = card / math.sqrt(max(0.25, DENS)) ** 0.8 if DENS < 0.999 else card
    for path in paths:
        pts = [Vector(p) for p in path]
        L = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
        if stem_r > 0:
            _tube(g.mb, pts, stem_r, stem_r * 0.5, 3, 0, pv, col=(0.9, 0.9, 0.9), cap=False)
        n = max(2, int(L * per_m * min(1.0, DENS * 1.8)))
        for k in range(n):
            t = (k + rnd.uniform(0.2, 0.8)) / n
            q, d = _at(pts, t)
            pn = (ow + _rv(rnd) * 0.35).normalized()
            up = -d * 0.4 + _perp(pn, rnd) * 0.8 + ow * 0.2
            up = up - pn * up.dot(pn)
            up = up.normalized() if up.length > 1e-3 else _perp(pn, rnd)
            wax = up.cross(pn).normalized()
            s = cs * rnd.uniform(0.75, 1.2) * (1.15 - 0.3 * t)
            mi = 1; tint = rnd.choice(tints)
            if m_bloom and rnd.random() < bloom[2]:
                mi = 2; tint = rnd.choice(bloom[1])
            g.cards.append((q - up * s * 0.15, up, wax, s, tuple(min(1.0, c * rnd.uniform(0.9, 1.06)) for c in tint), mi))
    mb = g.mb
    for (bp, up, wax, s, tone, mi) in g.cards:
        q = bp - pv
        p0 = q - wax * (s / 2); p1 = q + wax * (s / 2); p2 = p1 + up * s; p3 = p0 + up * s
        pn = wax.cross(up).normalized()
        if pn.dot(ow) < 0:
            pn = -pn
        cn = (ow * 0.6 + pn * 0.4).normalized()
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        ids = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
        mb.face(ids, uvs, mi)
        ids2 = [mb.vert(v, None, cn=cn, col=tone) for v in (p0, p1, p2, p3)]
        mb.face((ids2[3], ids2[2], ids2[1], ids2[0]), [uvs[3], uvs[2], uvs[1], uvs[0]], mi)
    o_pv = BK.pivot(root, name, pv)
    mb.build(o_pv, name + "_m", mats, smooth=True)
    if anim:
        P.swing(o_pv, ax=amp[0], ay=amp[1], az=amp[0] * 0.3, phase=phase, harm=1)
    return mb.tris()


# ------------------------------------------------------------------ bahçe çiçeği öbeği (kartlı)
def flower_clump(root, name, center, rx, ry, colors, seed, h=0.42, n_herb=None, n_fl=None, anim=True, phase=0.0, amp=0.035):
    """Toprağı örten ot yaprağı kitlesi (fc_herb, tabanda koyu) + üstünde çeşitli boyda çiçek sapı kartları
    (fc_fl_<renk>: her kartta çok sayıda küçük çiçek). Düz pul / altıgen taban yok. Öbek tek pivotta hafif sallanır.
    colors: 'red' 'yellow' 'purple' 'pink' 'blue' 'white' adları."""
    rnd = random.Random(seed)
    c = Vector(center)
    area = math.pi * rx * ry
    dn = min(1.0, DENS * 2.2)
    n_herb = n_herb or max(6, int(area * 70 * dn))
    n_fl = n_fl or max(6, int(area * 80 * dn))
    mats = [leaf_mat("fc_herb")] + [leaf_mat("fc_fl_" + k) for k in colors]
    g = _Group(c)

    def card(base, s, tilt, tone, mi):
        yaw = rnd.uniform(0, 2 * math.pi)
        hor = Vector((math.cos(yaw), math.sin(yaw), 0))
        up = (UP * math.cos(tilt) + hor * math.sin(tilt)).normalized()
        wax = up.cross(Vector((-hor.y, hor.x, 0))).normalized()
        wax = Vector((-math.sin(yaw), math.cos(yaw), 0))
        g.cards.append((base, up, wax, s, tone, mi))

    def spot(edge=1.0):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.random()) * edge
        return Vector((c.x + math.cos(a) * rx * r, c.y + math.sin(a) * ry * r, c.z))
    for k in range(n_herb):                            # yaprak kitlesi: kenara doğru dışa yatık, alçak
        p = spot(1.08)
        d = (p - c); dl = Vector((d.x / rx, d.y / ry, 0)).length
        s = h * rnd.uniform(0.7, 1.1) * (1.1 - 0.35 * dl)
        sh = rnd.uniform(0.55, 0.85)
        card(p - UP * 0.02, s, rnd.uniform(0.15, 0.55) + dl * 0.35, (sh * 0.95, sh, sh * 0.9), 0)
    for k in range(n_fl):                              # çiçek sapları: ortada uzun, kenarda kısa; boylar karışık
        p = spot(0.85)
        d = (p - c); dl = Vector((d.x / rx, d.y / ry, 0)).length
        s = h * rnd.choice((0.55, 0.7, 0.85, 1.0, 1.2)) * (1.15 - 0.4 * dl)
        br = rnd.uniform(0.88, 1.05)
        card(p + UP * rnd.uniform(0.0, 0.06), s, rnd.uniform(0.0, 0.35), (br, br, br), 1 + rnd.randrange(len(colors)))
    if anim:
        pv = BK.pivot(root, name, c)
        _emit_cards(g, c + UP * h * 0.2, Vector((rx, ry, h)), rnd)
        g.mb.build(pv, name + "_m", mats, smooth=True)
        P.swing(pv, ax=amp, ay=amp * 0.8, phase=phase, harm=2)
    else:
        g.pivot = Vector((0, 0, 0))
        _emit_cards(g, c + UP * h * 0.2, Vector((rx, ry, h)), rnd)
        g.mb.build(root, name, mats, smooth=True)
    return g.mb.tris()
