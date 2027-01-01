"""Yıpranmış yüzey geçişi (KURAL 2026-12-15: temiz / dokusuz yüzey yok): her malzeme gerçek doku + yıpranma.
1) Dokular (numpy, döşenebilir, _tmp/assets/tex/cw_*.png):
   cw_rock_ochre : granit / okra kaya: periyodik fBm benek + dikey fay çatlakları (koyu ince çizgi + yanında açık kenar)
                   + soluk yatay katman + liken lekeleri
   cw_moss       : yosun: benekli sarı-yeşil / koyu yeşil
   (çimen / toprak / kabuk için var olan ground_grass, ground_dirt, bark_pine kullanılır)
2) Malzeme değişimi: düz renkli kayalık malzemeleri (M_cliff_*, M_grass_turf*, M_soil, M_bark_pine) -> doku x köşe rengi
   (Col) x eski renk (tex_vc_mat; glTF baseColorTexture + COLOR_0). Renk tonu korunur (doku ortalaması ~0,82 telafi edilir).
3) Köşe rengi yıpranması (dünya koordinatı, yüzey normali, varsa kayalık profili):
   - dipte kir / nem (zemine yakın koyu bant, gürültülü üst sınır)
   - raf / tepe dudağı / çatlak altlarında aşağı akan koyu ıslak yağmur izleri (x'e göre şeritli)
   - yukarı bakan yüzlerde ve çatlak içlerinde yosun (yeşile kayma), çıkıntılarda açık kenar aşınması
   - geniş leke / liken alanları
UV: yüz normaline göre kutu izdüşümü (6 m kaya döşemesi)."""
import os, math, random
import bpy
import numpy as np
from mathutils import Vector, noise
import asset_kit as K
import _flora_kit as F

TEX = K.TEX_DIR
CLIFF = [None]          # son kurulan Cliff (profil: raflar, çatlaklar)


# ------------------------------------------------------------------ dokular
def _fbm(n, seed, beta=1.9, lo=2):
    rs = np.random.RandomState(seed)
    w = rs.randn(n, n)
    f = np.fft.fft2(w)
    ky = np.fft.fftfreq(n)[:, None] * n; kx = np.fft.fftfreq(n)[None, :] * n
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    f = f / k ** (beta / 2 * 2) * (k >= lo)
    a = np.real(np.fft.ifft2(f))
    return (a - a.mean()) / (a.std() + 1e-9)


def _save(name, rgb, alpha=None):
    h, w, _ = rgb.shape
    o = np.dstack([np.clip(rgb, 0, 1), np.ones((h, w)) if alpha is None else alpha]).astype(np.float32)
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels = o[::-1].ravel()          # satır 0 = üst
    img.filepath_raw = os.path.join(TEX, name + ".png"); img.file_format = 'PNG'; img.save()


def make_rock_tex(name="cw_rock_ochre", n=1024, seed=7):
    if os.path.exists(os.path.join(TEX, name + ".png")):
        return name
    rs = np.random.RandomState(seed)
    big = _fbm(n, seed, 2.2, 1); mid = _fbm(n, seed + 1, 1.7, 6); fine = _fbm(n, seed + 2, 1.0, 40)
    v = 0.80 + 0.07 * big + 0.05 * mid + 0.035 * fine
    yy, xx = np.mgrid[0:n, 0:n] / n
    # dikey fay çatlakları (y'de periyodik dalgalı), koyu çizgi + sağında açık aşınmış kenar
    for k in range(11):
        x0 = rs.uniform(0, 1); amp = rs.uniform(0.004, 0.02); fr = rs.randint(1, 4); ph = rs.uniform(0, 6.28)
        xc = x0 + amp * np.sin(2 * np.pi * fr * yy + ph) + 0.004 * np.sin(2 * np.pi * 7 * yy + ph * 2)
        d = ((xx - xc + 0.5) % 1.0) - 0.5
        wd = rs.uniform(0.002, 0.006)
        seg = (np.sin(2 * np.pi * rs.randint(1, 3) * yy + rs.uniform(0, 6.28)) > rs.uniform(-0.6, 0.2))   # kesik kesik
        v -= 0.38 * np.exp(-(d / wd) ** 2) * seg
        v += 0.06 * np.exp(-((d - wd * 3) / (wd * 2)) ** 2) * seg
        v -= 0.07 * np.exp(-(d / (wd * 8)) ** 2) * seg           # çatlağın yanındaki koyu ıslak hale
    # yatay katman izleri (soluk)
    v -= 0.03 * (np.sin(2 * np.pi * 5 * yy + 2.0 * big * 0.1) > 0.92)
    # liken / leke
    lich = _fbm(n, seed + 5, 1.6, 8)
    v += 0.05 * (lich > 1.3)
    v -= 0.05 * (lich < -1.5)
    warm = 0.03 * _fbm(n, seed + 9, 2.0, 2)
    rgb = np.dstack([v + warm, v, v - warm * 0.8 - 0.015])
    _save(name, rgb)
    return name


def make_moss_tex(name="cw_moss", n=512, seed=21):
    if os.path.exists(os.path.join(TEX, name + ".png")):
        return name
    a = _fbm(n, seed, 1.4, 6); b = _fbm(n, seed + 1, 0.9, 30)
    t = np.clip(0.5 + 0.25 * a + 0.2 * b, 0, 1)
    dark = np.array([0.55, 0.66, 0.40]); light = np.array([0.95, 1.0, 0.72])
    rgb = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
    rgb *= (0.9 + 0.1 * (b[..., None] > 1.2))
    _save(name, rgb)
    return name


# ------------------------------------------------------------------ malzeme haritası
def _comp(rgb, k=0.82):
    return tuple(min(1.0, c / k) for c in rgb)


def material_map(extra=None):
    rock = make_rock_tex(); moss = make_moss_tex()
    spec = {
        "M_cliff_ochre": (rock, (0.80, 0.66, 0.47)), "M_cliff_ochre_b": (rock, (0.71, 0.56, 0.39)),
        "M_cliff_ochre_light": (rock, (0.89, 0.79, 0.61)), "M_cliff_crack": (rock, (0.42, 0.31, 0.22)),
        "M_cliff_moss": (moss, (0.44, 0.55, 0.29)), "M_cliff_carved": (rock, None), "M_cliff_streak": (rock, None),
        "M_grass_turf": ("ground_grass", (0.42, 0.60, 0.29)), "M_grass_turf_dark": ("ground_grass", (0.33, 0.50, 0.24)),
        "M_soil": ("ground_dirt", (0.50, 0.40, 0.28)), "M_bark_pine": ("bark_pine", (0.42, 0.31, 0.24)),
    }
    if extra:
        spec.update({k: (v[0], v[1]) for k, v in extra.items()})
    out = {}
    for mname, (tex, rgb) in spec.items():
        old = bpy.data.materials.get(mname)
        if old is None:
            continue
        if rgb is None:
            try:
                bc = old.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
                rgb = tuple(K._srgb(c) if hasattr(K, "_srgb") else c ** (1 / 2.2) for c in bc[:3])
            except Exception:
                rgb = (0.7, 0.6, 0.5)
        k = 0.82 if tex.startswith("cw_") else 0.75
        out[mname] = F.tex_vc_mat(mname + "_w", tex, _comp(rgb, k), rough=0.92)
    return out


# ------------------------------------------------------------------ köşe rengi yıpranması
def _streak_x(x, s):
    a = noise.noise(Vector((x * 0.9, 0.0, s))) + 0.6 * noise.noise(Vector((x * 2.7, 0.0, s + 3)))
    return max(0.0, min(1.0, (a + 0.15) * 1.6)) ** 1.5


def weather_col(p, n, kind="rock", s=3.0):
    """p dünya konumu, n normal -> çarpan rengi (r,g,b)."""
    C = CLIFF[0]
    c = [1.0, 1.0, 1.0]

    def mul(t, rgb):
        for i in range(3):
            c[i] *= (1 - t) + t * rgb[i]
    zb = C.zb if C else 0.0
    # dipte kir / nem
    gz = p.z - zb
    edge = 2.5 + 1.2 * noise.noise(Vector((p.x * 0.3, p.y * 0.3, s)))
    mul(max(0.0, min(1.0, 1 - gz / edge)) * 0.45, (0.55, 0.52, 0.48))
    # geniş leke / liken
    st = noise.noise(Vector((p.x * 0.08, p.y * 0.08, p.z * 0.05 + s + 11)))
    if st > 0.25:
        mul(min(1.0, (st - 0.25) * 2.5) * 0.25, (0.78, 0.76, 0.70))
    elif st < -0.35:
        mul(min(1.0, (-0.35 - st) * 2.5) * 0.18, (1.1, 1.06, 0.98))
    if kind == "rock":
        # yağmur izleri: raf / tepe dudağı / çatlak altında aşağı akan koyu şeritler
        tops = []
        if C is not None:
            tops = [zl for (zl, d, xa, xb) in getattr(C, "ledges", []) if xa - 1 <= p.x <= xb + 1] + [C.H]
        else:
            tops = [p.z + 6.0]
        wet = 0.0
        for zt in tops:
            if p.z < zt:
                L = 6.0 + 14.0 * (0.5 + 0.5 * noise.noise(Vector((p.x * 0.5, zt, s + 5))))
                wet = max(wet, math.exp(-(zt - p.z) / L))
        wet *= _streak_x(p.x + 0.2 * p.y, s + 1)
        if C is not None and hasattr(C, "crackf"):
            try:
                cf = C.crackf(p.x, p.z)
                wet = max(wet, min(1.0, cf * 1.4) * 0.8)
            except Exception:
                pass
        mul(min(0.8, wet * 0.9), (0.42, 0.42, 0.46))
        # yosun: yukarı bakan yüzler + çatlak içi
        up = max(0.0, n.z - 0.25) / 0.75
        mz = noise.noise(Vector((p.x * 0.35, p.y * 0.35, p.z * 0.35 + s + 7)))
        moss = up * max(0.0, min(1.0, 0.6 + mz))
        if C is not None and hasattr(C, "crackf"):
            try:
                moss = max(moss, min(1.0, C.crackf(p.x, p.z) * 1.2) * max(0.0, mz + 0.3))
            except Exception:
                pass
        mul(min(0.85, moss), (0.58, 0.74, 0.40))
        # kenar aşınması: kayalık profilinde öne çıkan sütun kenarı açık
        if C is not None and hasattr(C, "yf") and abs(n.z) < 0.5:
            try:
                d = C.yf(p.x, p.z) - 0.5 * (C.yf(p.x - 0.8, p.z) + C.yf(p.x + 0.8, p.z))
                if d < -0.05:
                    mul(min(1.0, -d * 1.5) * 0.35, (1.18, 1.14, 1.06))
            except Exception:
                pass
    elif kind == "ground":
        mz = noise.noise(Vector((p.x * 0.25, p.y * 0.25, s + 13)))
        mul(max(0.0, mz) * 0.3, (0.82, 0.86, 0.70))
    elif kind in ("metal", "concrete"):
        # pas / kir akıntısı: dikey şeritli, yukarıdan aşağı koyulaşan; zemin sıçrama kiri dipte
        rs = _streak_x(p.x * 3.0 + p.y * 2.0, s + 17)
        mul(rs * 0.35, (0.62, 0.50, 0.40) if kind == "metal" else (0.60, 0.60, 0.58))
        mul(max(0.0, min(1.0, 1 - gz / 0.6)) * 0.35, (0.55, 0.50, 0.42))
        if n.z > 0.5:
            mul(0.25, (0.75, 0.80, 0.62))
    elif kind == "bark":
        mul(max(0.0, min(1.0, 1 - gz / 1.2)) * 0.3, (0.6, 0.62, 0.5))
        if n.z > 0.3:
            mul(0.4, (0.70, 0.82, 0.55))
    return tuple(max(0.0, min(1.0, v)) for v in c)


def apply(root, s=3.0, tile=6.0, extra=None):
    """root altındaki tüm meshler: düz renkli kayalık malzemelerini dokulu olanla değiştir, UV + Col yıpranması yaz."""
    mm = material_map(extra)
    xkind = {k: v[2] for k, v in (extra or {}).items()}
    rev = {}
    for k, v in mm.items():
        rev[v.name] = k
    n_obj = 0
    for o in root.children_recursive:
        if o.type != 'MESH':
            continue
        me = o.data
        hit = False
        kinds = {}
        for i, sl in enumerate(me.materials):
            if sl is not None and sl.name in mm:
                kinds[i] = xkind.get(sl.name) or ("ground" if ("grass" in sl.name or "soil" in sl.name) else
                                                  "bark" if "bark" in sl.name else "rock")
                me.materials[i] = mm[sl.name]
                hit = True
        if not hit:
            continue
        n_obj += 1
        mw = o.matrix_world
        nmw = mw.to_3x3().inverted().transposed()
        if not me.uv_layers:
            uvl = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                nn = poly.normal
                ax = max(range(3), key=lambda i: abs(nn[i]))
                for li in poly.loop_indices:
                    v = mw @ me.vertices[me.loops[li].vertex_index].co
                    if ax == 2:
                        uv = (v.x / tile, v.y / tile)
                    elif ax == 0:
                        uv = (v.y / tile, v.z / tile)
                    else:
                        uv = (v.x / tile, v.z / tile)
                    uvl.data[li].uv = uv
        ca = me.color_attributes.get("Col")
        if ca is None:
            ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'POINT')
            for d in ca.data:
                d.color_srgb = (1.0, 1.0, 1.0, 1.0)
        # köşenin malzeme türü: ona değen ilk yüzün türü
        vkind = {}
        for poly in me.polygons:
            kd = kinds.get(poly.material_index)
            if kd:
                for vi in poly.vertices:
                    vkind.setdefault(vi, kd)
        dom_point = ca.domain == 'POINT'
        if dom_point:
            for v in me.vertices:
                kd = vkind.get(v.index)
                if not kd:
                    continue
                p = mw @ v.co
                nn = (nmw @ v.normal).normalized()
                ca.data[v.index].color_srgb = (*weather_col(p, nn, kd, s), 1.0)
        else:
            for poly in me.polygons:
                kd = kinds.get(poly.material_index)
                if not kd:
                    continue
                for li in poly.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index]
                    p = mw @ v.co
                    nn = (nmw @ v.normal).normalized()
                    ca.data[li].color_srgb = (*weather_col(p, nn, kd, s), 1.0)
        try:
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = me.color_attributes.find("Col")
        except Exception:
            pass
    print("WEATHER_APPLIED objects=%d mats=%s" % (n_obj, sorted(mm.keys())))
    return n_obj
