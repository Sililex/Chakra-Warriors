"""Silahlar Blender'da (KURAL: oyundaki her 3B şey Blender). Sözleşme: kabza (0,0,0), namlu Godot +Z; boyutlar
character_model.gd weapon_mesh(id) ile aynı (vekil AABB ile ölçülür).

Kullanım: blender -b --python plan/blender/weapons/weapons_bl.py -- <id ...>
Çıktı: _tmp/assets/glb/weapons/<id>.glb, _tmp/wbl/render/<id>_*.png, _tmp/wbl/meta/<id>.json
(sayfaları _tmp/wbl/post.py birleştirir -> Ekran görüntüleri/2026-12-15/assets/weapons/)."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import wkit as W
from wkit import Part, Atlas, Proxy, V3, grid, lathe, torus, sweep, slab, catmull, cap, frame_fn, stadium_link

META = os.path.join(W.ROOT, "_tmp", "wbl", "meta")
os.makedirs(META, exist_ok=True)

DARK = (0.12, 0.12, 0.14)
STEEL = (0.72, 0.75, 0.8)


def lerp(a, b, t):
    return a + (b - a) * t


def rotX(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'X')


def rotY(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Y')


def rotZ(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Z')


def tr(x, y, z):
    return Matrix.Translation((x, y, z))


# ====================================================================== ortak parçalar
def wrap_grip(part, z0, z1, r0, amp, pitch, region, cols=16, rows=None, sx=1.0, sy=1.0, layers=1.0, hand=1.0):
    """Sarmal bez / şerit sargılı sap: her tur bir öncekinin üstüne biner (kenarda basamak). Yüzey yarıçapı
    r(θ, z) = r0 + amp * (f + 0.35 sin(πf)), f = kesir((z - z0)/pitch - θ/2π). UV: s = boy, t = açı."""
    rows = rows or max(8, int((z1 - z0) / 0.0022))
    P = []
    for i in range(rows + 1):
        z = lerp(z0, z1, i / rows)
        row = []
        for j in range(cols):
            a = 2 * math.pi * j / cols
            f = ((z - z0) / pitch - hand * a / (2 * math.pi)) % 1.0
            r = r0 + amp * (0.75 * f + 0.35 * math.sin(math.pi * f))
            row.append(V3(math.sin(a) * r * sx, math.cos(a) * r * sy, z))
        P.append(row)
    rws = grid(part, P, region, lambda i, j, reg: (i / rows, j / cols), closed=True)
    return rws


def finish_weapon(wid, body, atlas, proxy, extra_parts=(), blade_roles=("blade",), grip_roles=("grip",),
                  notes="", sources=(), extra_glbs=(), plate_y=False, face_z=False):
    """glb aktar, ölç, dört görüntü üret, meta yaz."""
    if wid in getattr(W, "NO_TARGET", ()):      # kaynaktan yeniden kurulanlar: renkler kaynak + oyun paletinden elle seçildi
        pass
    else:
      try:        # oyundaki renk hedefleri (renk denetimi): yalnız belirgin farkta bölge oyun rengine çekilir
        import w_proc
        w_proc.color_targets(wid, [body] + [pt for _, pt in extra_parts], atlas)
      except Exception as ex:
        print("COLOR_TARGET_FAIL", wid, ex)
    atlas.color_log = []
    paths = atlas.paint(wid, seed=sum(map(ord, wid)))
    mat = W.make_material("M_W_" + wid, paths)
    coll = bpy.data.collections.new(wid)
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects.new(wid, None)
    coll.objects.link(root)
    obs = [W.to_object(body, atlas, mat, coll, wid + "_body")]
    for nm, pt in extra_parts:                    # sarkan / esnek parçalar ayrı adlı nesne
        obs.append(W.to_object(pt, atlas, mat, coll, nm))
    for o in obs:
        o.parent = root
    gap_log, gap_after = W.fix_gaps(obs[0])      # parça arası boşluk: > 2 mm boşta duran ada komşusuna oturtulur
    for _pass in range(2):                        # kaydırma yeni aralık açabilir: en çok iki tur daha
        if not gap_after:
            break
        l2, gap_after = W.fix_gaps(obs[0])
        if not any(g.get("moved") for g in l2):
            break
        gap_log += [dict(g, tur=_pass + 2) for g in l2]
    glb = os.path.join(W.OUT_GLB, wid + ".glb")
    W.export_glb(wid, glb)
    tris = W.tri_count(obs)
    # ölçüm (Godot ekseni)
    allp = Part("all"); allp.merge(body)
    for _, pt in extra_parts:
        allp.merge(pt)
    def rng(aabb):
        return None if aabb is None else [list(map(float, aabb[0])), list(map(float, aabb[1]))]
    meta = {"id": wid, "glb": glb, "tris": tris, "tex": atlas.S, "textures": paths, "notes": notes, "sources": list(sources),
            "model": {"all": rng(allp.aabb()), "blade": rng(body.aabb(set(blade_roles))), "grip": rng(body.aabb(set(grip_roles)))},
            "proc": {"all": rng(proxy.aabb()), "blade": rng(proxy.aabb(set(blade_roles))), "grip": rng(proxy.aabb(set(grip_roles)))},
            "extra_glbs": [], "colors": getattr(atlas, "color_log", []), "gaps": gap_log, "gaps_after": gap_after}
    for eg in extra_glbs:       # ayrı glb (zincir halkası, ağırlık ...): (ad, Part, proxy)
        en, ep, eprox = eg
        c2 = bpy.data.collections.new(en); bpy.context.scene.collection.children.link(c2)
        o2 = W.to_object(ep, atlas, mat, c2, en)
        g2 = os.path.join(W.OUT_GLB, en + ".glb")
        W.export_glb(en, g2)
        meta["extra_glbs"].append({"id": en, "glb": g2, "tris": W.tri_count([o2]), "model": rng(ep.aabb()),
                                   "proc": rng(eprox.aabb()) if eprox else None})
        c2.hide_render = True
    # ---------------------------------------------------------------- görüntüler
    sc = W.setup_render()
    lo, hi = allp.aabb()
    zlen = hi[2] - lo[2]; yh = hi[1] - lo[1]
    gap = max(0.03, yh * 0.35)
    pmat = W._flat_mat("proxy", (0.30, 0.30, 0.33), emit=0.25)
    plo, phi = proxy.aabb()
    if plate_y:   # plaka Godot x-z düzleminde: yandan bakış Godot +y'den, vekil Godot -x yönünde
        gap = max(0.03, (hi[0] - lo[0]) * 0.25)
        off = Vector(((lo[0] - phi[0]) - gap, 0, 0))
    else:
        off = Vector((0, 0, (lo[1] - phi[1]) - gap))          # vekil modelin altında
    prox_ob = proxy.to_object(coll, pmat, off)
    gm_red = W._flat_mat("g_red", (0.9, 0.1, 0.1), emit=2.0)
    gm_grn = W._flat_mat("g_grn", (0.1, 0.8, 0.2), emit=2.0)
    gm_tick = W._flat_mat("g_tick", (0.95, 0.85, 0.2), emit=1.5)
    top_b = hi[1] + 0.01; bot_b = off.z + plo[1] - 0.01
    if plate_y:
        top_b = hi[0] + 0.01; bot_b = off.x + plo[0] - 0.01
    lw = max(0.0012, zlen * 0.0015)
    def gb(m_, c_, sz, nm):     # c_ = (boy Blender y, dik eksen değeri); plate_y'de dik eksen Blender x
        if plate_y:
            return W.guide_box(coll, m_, (c_[1], c_[0], 0.05), (sz[2], sz[1], sz[0]), nm)
        return W.guide_box(coll, m_, (0, c_[0], c_[1]), sz, nm)
    guides = [gb(gm_red, (0, (top_b + bot_b) / 2), (lw * 0.5, lw, top_b - bot_b), "g_origin")]
    for z in (plo[2], phi[2]):
        guides.append(gb(gm_grn, (-z, (top_b + bot_b) / 2), (lw * 0.5, lw * 0.7, top_b - bot_b), "g_proc_end"))
    rz = bot_b - 0.012
    k = 0
    zz = math.floor(lo[2] * 10) / 10
    while zz <= hi[2] + 0.1:          # 10 cm cetvel
        guides.append(gb(gm_tick if k % 2 == 0 else pmat, (-(zz + 0.05), rz), (lw * 0.5, 0.1, 0.006), "g_rule"))
        zz += 0.1; k += 1
    for o in [prox_ob] + guides:
        o.hide_set(False)
    cy = -(lo[2] + hi[2]) / 2
    cz = (top_b + rz - 0.006) / 2
    H = top_b - rz + 0.02
    res = (1800, 760)
    osc = max(zlen * 1.12, H * 1.12 * res[0] / res[1])
    shots = {}
    if plate_y:
        c = W.cam(sc, (cz, cy, 3.0), (cz, cy, 0), ortho=osc, name="side")
        c.rotation_euler = (0, 0, -math.pi / 2)
    else:
        c = W.cam(sc, (-3.0, cy, cz), (0, cy, cz), ortho=osc, name="side")
    shots["side"] = W.render(sc, os.path.join(W.OUT_REN, wid + "_side.png"), res)
    for o in [prox_ob] + guides:
        o.hide_render = True
    # üstten (Godot +Y = ağız yönünden bakış): kalınlık
    xw = hi[0] - lo[0]
    c = W.cam(sc, (0, cy, 3.0), (0, cy, 0), ortho=max(zlen * 1.12, xw * 1.2 * 1800 / 400), name="top")
    c.rotation_euler = (0, 0, -math.pi / 2)
    if face_z:      # yassı parça Godot x-y düzleminde: "üst" görüntü yerine Godot +z'den yüz görünüşü
        yw = hi[1] - lo[1]
        c = W.cam(sc, ((lo[0] + hi[0]) / 2, -3.0, (lo[1] + hi[1]) / 2), ((lo[0] + hi[0]) / 2, 0, (lo[1] + hi[1]) / 2),
                  ortho=max(xw, yw * 1800 / 400) * 1.1, name="top")
    shots["top"] = W.render(sc, os.path.join(W.OUT_REN, wid + "_top.png"), (1800, 400))
    # ağız yakın çekim ve kabza yakın çekim (perspektif, 3/4)
    blo, bhi = body.aabb(set(blade_roles)) or (lo, hi)
    glo, ghi = body.aabb(set(grip_roles)) or (lo, hi)
    def closeup(name, zc, span, yc):
        tgt = Vector((0, -zc, yc))
        d = span * 2.4 + 0.06
        loc = tgt + (Vector((-0.75, -0.3, 0.45)) if name == 'blade' else Vector((-0.6, -0.62, 0.45))).normalized() * d
        W.cam(sc, loc, tgt, lens=50, name=name)
        return W.render(sc, os.path.join(W.OUT_REN, "%s_%s.png" % (wid, name)), (900, 700))
    bz = blo[2] + (bhi[2] - blo[2]) * 0.72
    shots["blade"] = closeup("blade", bz, max(0.06, (bhi[2] - blo[2]) * 0.45, (bhi[0] - blo[0]) * 0.5, (bhi[1] - blo[1]) * 0.5), (blo[1] + bhi[1]) / 2)
    shots["grip"] = closeup("grip", (glo[2] + ghi[2]) / 2, max(0.06, (ghi[2] - glo[2]) * 0.75), (glo[1] + ghi[1]) / 2)
    meta["shots"] = shots
    json.dump(meta, open(os.path.join(META, wid + ".json"), "w", encoding="utf-8"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W.OUT_GLB, wid + ".blend"))
    print("WEAPON_OK", wid, "tris=%d" % tris, glb)


# ====================================================================== KUNAI
def kunai():
    """Kaynak: refs/weapons_bl/kunai (anime Kunai.png: dört yüzlü baklava ağız, açık/koyu yüzler, gri bez sargılı sap,
    büyük halka ağızla aynı düzlemde; gerçek Kunai.jpg / Tetsubunsai: dövme kararmış çelik, ip sargı)."""
    A = Atlas(512)
    A.add("blade", "metal", {"color": (0.52, 0.54, 0.58), "rough": 0.3, "scratches": 70, "rust": 8, "metal": 0.95}, 300, 150)
    A.add("edge", "edge", {"color": (0.88, 0.89, 0.91)}, 190, 40)
    A.add("tape", "tape", {"color": (0.36, 0.36, 0.38), "dirt": 0.55, "grime": (0.13, 0.12, 0.11), "period": 3.0, "nstr": 1.0}, 300, 150)
    A.add("ring", "iron", {"color": (0.28, 0.28, 0.30), "rough": 0.42, "rust": 0.5}, 190, 100)
    b = Part("kunai")
    # ---- ağız: baklava kesitli uçurtma, ince ikincil ağız pahı
    zb, zw, zt = 0.0735, 0.125, 0.285
    Wm, Tm = 0.046, 0.011
    st = []
    for k in range(9):
        u = k / 8
        z = lerp(zb, zw, u)
        st.append((z, lerp(0.0085, Wm, u ** 0.85), lerp(0.0072, Tm, u)))
    for k in range(1, 16):
        u = k / 16
        z = lerp(zw, zt, u)
        st.append((z, Wm * (1 - u) * (1 + 0.16 * u), Tm * (1 - u) * (1 + 0.08 * u) + 0.0004 * (1 - u)))
    P = []; S = []
    for z, w, t in st:
        eb = min(0.0035, w * 0.28)
        te = max(0.00035, t * eb / w * 1.7)
        P.append([V3(0, w, z), V3(te, w - eb, z), V3(t, 0, z), V3(te, -w + eb, z), V3(0, -w, z), V3(-te, -w + eb, z),
                  V3(-t, 0, z), V3(-te, w - eb, z)])
        S.append((z, w))
    P.append(V3(0, 0, zt)); S.append((zt, 0.0))
    regs = ["edge", "blade", "blade", "edge", "edge", "blade", "blade", "edge"]
    def uvf(i, j, reg):
        z, w = S[i]
        s = (z - zb) / (zt - zb)
        if i == len(P) - 1:
            return (1.0, 0.5 if reg == "blade" else 0.0)
        p = P[i][j % 8]
        if reg == "edge":
            return (s, 0.0 if (j % 8) in (0, 4) else 1.0)
        return (s, (p.y + Wm) / (2 * Wm))
    b.cur_role = "blade"
    rows = grid(b, P, lambda j: regs[j], uvf, closed=True, sharp_cols=range(8))
    # ---- boyun (sapın ucundaki yuvarlak bilezik, ağız kökü buna oturur)
    b.cur_role = "neck"
    lathe(b, [(0.0, 0.0555), (0.0098, 0.0555), (0.0116, 0.0585), (0.0116, 0.0735), (0.0094, 0.0775), (0.006, 0.0785)], 16, "ring",
          sharp_rows=(1, 4))
    # ---- sap: üst üste binen gri bez sargı (7 tur, adım 16 mm)
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.0625), (0.0118, -0.0625), (0.0127, -0.061)], 16, "tape")
    wrap_grip(b, -0.061, 0.0555, 0.0127, 0.0021, 0.0166, "tape", cols=16, rows=52)
    lathe(b, [(0.0127, 0.0555), (0.0148, 0.0555), (0.0135, 0.057), (0.0, 0.057)], 16, "tape")
    # ---- halka (anime: ağızla aynı düzlemde, kalın dövme), dış çap 62 mm (prosedürel ile aynı)
    b.cur_role = "ring"
    torus(b, 0.0266, 0.0046, "ring", M=tr(0, 0, -0.088) @ rotY(90), segs=28, tsegs=8, sx=1.0, sy=1.0)
    lathe(b, [(0.0, -0.0565), (0.0058, -0.0605), (0.0072, -0.0625), (0.0, -0.0625)], 10, "ring")   # halka boynu
    # ---- vekil (character_model.gd _kunai_mesh)
    pr = Proxy()
    z0, zwp, z1 = 0.075, 0.125, 0.285; w, t = 0.046, 0.011
    Pt = {"b": (0, 0, z0), "tip": (0, 0, z1), "u": (0, w, zwp), "d": (0, -w, zwp), "l": (t, 0, zwp), "r": (-t, 0, zwp)}
    for sd in ("l", "r"):
        for a_, b_, c_ in (("tip", "u", sd), ("tip", sd, "d"), ("b", "u", sd), ("b", sd, "d")):
            pr.tri(Pt[a_], Pt[b_], Pt[c_], role="blade")
    pr.add("cyl", (0, 0, 0.068), (0.022, 0.018, 0.022), (90, 0, 0), 8, role="neck")
    pr.add("cyl", (0, 0, 0.0), (0.024, 0.12, 0.024), (90, 0, 0), 8, role="grip")
    for k in range(7):
        pr.add("torus", (0, 0, -0.05 + k * 0.016), (0.03, 0.022, 0.03), (90, 0, 0), 8, role="grip")
    pr.add("torus", (0, 0, -0.088), (0.062, 0.05, 0.062), (0, 90, 0), 12, role="ring")
    finish_weapon("kunai", b, A, pr, notes="halka anime kaynağına göre ağızla aynı düzlemde (prosedürelde dik düzlemdeydi)",
                  sources=["refs/weapons_bl/kunai/Kunai.png", "refs/weapons_bl/kunai/Kunai.jpg",
                           "refs/weapons_bl/kunai/Kunai_by_Tetsubunsai.jpg"])


# ====================================================================== JAPON KILIÇLARI (tantō / wakizashi / katana / nodachi)
def px_tsuka(pr, z0, z1, r):
    pr.add("cyl", (0, 0, (z0 + z1) * 0.5), (r * 2, z1 - z0, r * 2), (90, 0, 0), 10, "grip")
    nb = int((z1 - z0) / 0.035)
    for k in range(nb):
        z = z0 + 0.02 + k * 0.035
        for sg in (1.0, -1.0):
            pr.add("box", (0, 0, z), (r * 2.25, r * 2.25, 0.012), (sg * 35.0, 0, 0), role="grip")
    pr.add("cyl", (0, 0, z0 - 0.01), (r * 2.3, 0.025, r * 2.3), (90, 0, 0), 10, "grip")


def px_tsuba(pr, z, r):
    pr.add("cyl", (0, 0, z), (r * 2, 0.008, r * 1.6), (90, 0, 0), 16, "guard")
    pr.add("torus", (0, 0, z), (r * 2.05, 0.01, r * 1.65), (90, 0, 0), 16, "guard")


def px_blade(pr, z0, L, w, curve):
    m = -1.0; n = 14; back = []; edge = []
    for k in range(n + 1):
        t = k / n; z = z0 + t * L; bow = curve * t * t; ww = w * (1 - t * 0.28)
        if t > 0.9:
            ww *= lerp(1.0, 0.0, (t - 0.9) / 0.1)
        back.append(((bow + ww * 0.5) * m, z)); edge.append(((bow - ww * 0.5) * m, z))
    pr.slab(back + edge[::-1], 0.009, role="blade", thick_fn=lambda a, b: 0.009 if b < z0 + L * 0.95 else 0.004)
    pr.add("box", (0, 0, z0 + 0.012), (0.014, w * 1.05, 0.03), role="habaki")


def tsuba_outline(style, r, n=64):
    rx, ry = r * 0.9, r
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        if style == "mokko":       # dört loblu (mokkō-gata): köşegenlerde içe çentik
            f = 1 - 0.09 * abs(math.sin(2 * a)) ** 4
        elif style == "aoi":       # aoi-gata: dört yürek lob
            f = 0.93 + 0.07 * math.cos(4 * a) - 0.04 * abs(math.sin(2 * a)) ** 8
        else:
            f = 1.0
        pts.append((math.sin(a) * rx * f, math.cos(a) * ry * f))
    return pts


def ellipse(cx, cy, rx, ry, n=16, a0=0.0):
    return [(cx + math.sin(a0 + 2 * math.pi * k / n) * rx, cy + math.cos(a0 + 2 * math.pi * k / n) * ry) for k in range(n)]


def jp_sword(wid, c):
    """Ortak Japon kılıcı kurucusu; her kılıç kendi ölçü / tsuba biçimi / renk / hamon ile (kalıp renk değişimi değil:
    tsuba biçimi, sukashi delikleri, hamon türü, sori, ito rengi, fitting malzemesi ayrı)."""
    S = c.get("atlas", 512)
    A = Atlas(S)
    k = S / 512
    A.add("blade", "blade", c["steel"], int(504 * k), int(124 * k))
    A.add("ito", "ito", {"color": c["ito"], "period": 5.0 * k, "nstr": 1.2}, int(504 * k), int(42 * k))
    A.add("same", "same", {"color": c.get("same", (0.90, 0.87, 0.78))}, int(196 * k), int(120 * k))
    A.add("tsuba", c["tsuba_paint"], c["tsuba_p"], int(156 * k), int(156 * k))
    A.add("gold", "gold", {"color": c.get("habaki", (0.80, 0.62, 0.30))}, int(122 * k), int(80 * k))
    A.add("fitting", c.get("fit_paint", "iron"), c.get("fit_p", {"color": (0.13, 0.13, 0.14), "rough": 0.35, "rust": 0.3}), int(120 * k), int(80 * k))
    A.add("tsuba_e", "edge", {"color": (0.55, 0.54, 0.52), "worn": c["tsuba_p"].get("color", (0.2, 0.2, 0.2)), "rough": 0.3}, int(260 * k), int(36 * k))
    b = Part(wid)
    tz0, tz1, r = c["tsuka"]
    bz0, L, w, curve = c["blade"]
    zt, tr_ = c["tsuba"]
    thick = c.get("thick", 0.009)
    # ------------------------------------------------ ağız
    b.cur_role = "blade"
    tk = 1.0 - min(0.16, 1.55 * w / L)        # kissaki başlangıcı (yokote)
    ts = [tk * (i / 34.0) ** 1.0 for i in range(35)] + [tk + (1 - tk) * (i / 10.0) for i in range(1, 10)]
    P = []; RW = []
    def sec(t):
        z = bz0 + t * L; bow = curve * t * t
        ww = w * (1 - 0.28 * t)
        th = thick * (1 - 0.42 * t)
        if t <= tk:
            yb = -bow - ww * 0.5; wd = ww
        else:
            u = (t - tk) / (1 - tk)
            yb = -bow - ww * 0.5 * (1 - 0.85 * u * u)
            wd = ww * math.sqrt(max(0.0, 1 - u ** 2.2)) * (1 - 0.2 * u)
            th *= (1 - 0.65 * u)
        return z, yb, wd, th
    for t in ts:
        z, yb, wd, th = sec(t)
        ye = yb + wd; ys = yb + 0.28 * wd; h = th * 0.5
        pts = [(0, ye), (h * 0.16, ye - 0.045 * wd), (h * 0.80, ys + 0.5 * (ye - ys)), (h, ys), (h * 0.72, yb + 0.07 * wd), (0, yb)]
        pts = pts + [(-x, y) for x, y in pts[4:0:-1]]
        P.append([V3(x, y, z) for x, y in pts]); RW.append((t, yb, wd))
    zt_, ybt, _, _ = sec(1.0)
    P.append(V3(0, ybt, zt_)); RW.append((1.0, ybt, 0.0))
    def buv(i, j, reg):
        t, yb, wd = RW[i]
        if wd <= 0:
            return (1.0, 0.5)
        p = P[i][j % 10]
        return (t, (p.y - yb) / wd)
    rows = grid(b, P, "blade", buv, closed=True, sharp_cols=(0, 1, 3, 4, 5, 6, 7, 9), sharp_rows=(len(ts) - 10,))
    cap(b, rows[0], "blade")
    # ------------------------------------------------ habaki (bakır-altın bilezik, eğe çizgili)
    b.cur_role = "habaki"
    z, yb, wd, th = sec(0.0)
    ye = yb + wd; ys = yb + 0.28 * wd
    hz0 = zt + 0.0055; hz1 = bz0 + 0.027
    HP = []
    for zz, sc_ in ((hz0, 1.12), (hz0 + 0.004, 1.12), (hz1, 1.0)):
        hb = th * 0.5 + 0.0024 * sc_
        pts = [(0, ye + 0.0016 * sc_), (hb * 0.55, ye - 0.08 * wd), (hb, ys), (hb * 0.9, yb + 0.05 * wd), (0, yb - 0.0016 * sc_)]
        pts = pts + [(-x, y) for x, y in pts[3:0:-1]]
        HP.append([V3(x, y, zz) for x, y in pts])
    hr = grid(b, HP, "gold", lambda i, j, reg: (i / 2.0, j / 8.0), closed=True, sharp_rows=(1,))
    cap(b, hr[0], "gold"); cap(b, hr[-1], "gold")
    # ------------------------------------------------ seppa (iki ince bakır pul) + tsuba
    b.cur_role = "guard"
    tt = c.get("tsuba_t", 0.006)
    srx, sry = th * 0.5 + 0.006, wd * 0.5 + 0.007
    for zz in (zt - tt * 0.5 - 0.0008, zt + tt * 0.5 + 0.0008):
        lathe(b, [(0.0, zz - 0.0008), (1.0, zz - 0.0008), (1.0, zz + 0.0008), (0.0, zz + 0.0008)], 20, "gold", sx=srx, sy=sry,
              sharp_rows=(1, 2))
    outer = tsuba_outline(c.get("tsuba_style", "maru"), tr_)
    holes = [[(x, y) for x, y in [(0, ye + 0.001), (th * 0.5 + 0.0008, ys), (th * 0.5, yb), (-th * 0.5, yb), (-th * 0.5 - 0.0008, ys)]]]
    for hx, hy, hrx, hry, n_ in c.get("tsuba_holes", []):
        holes.append(ellipse(hx * tr_, hy * tr_, hrx * tr_, hry * tr_, n_))
    slab(b, outer, holes, tt, frame_fn((0, 0, zt), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "tsuba", "tsuba_e", bevel=0.0009)
    if c.get("mimi", True):      # yükseltilmiş kenar (mimi)
        rim = [(x * 0.985, y * 0.985) for x, y in outer]
        path = [V3(x, y, zt) for x, y in rim]
        sweep(b, path, [tt * 0.62] * len(path), "tsuba_e", segs=6, closed_path=True, flat=(0.55, 1.0))
    # ------------------------------------------------ tsuka: same öz + çift sarmal ito (hishigami pencereleri) + fuchi + kashira
    b.cur_role = "grip"
    sx = 0.80
    def rad(z):
        u = (z - tz0) / (tz1 - tz0)
        return r * (1 - 0.045 * math.sin(math.pi * u) - 0.04 * (1 - u))
    prof = [(rad(lerp(tz0, tz1, i / 12)), lerp(tz0, tz1, i / 12)) for i in range(13)]
    lathe(b, prof, 18, "same", sx=sx)
    p_ = c.get("pitch", 0.035)
    za, zb_ = tz0 + 0.004, tz1 - 0.004
    nst = int((zb_ - za) / p_ * c.get("ito_n", 26))
    bw = p_ * 0.46
    for sgn in (1.0, -1.0):
        BP = []; BU = []
        for i in range(nst + 1):
            zc = lerp(za + bw * 0.5, zb_ - bw * 0.5, i / nst)
            th_ = math.pi * 0.5 + sgn * 2 * math.pi * (zc - za) / p_
            lift = 0.0016 + 0.0005 * sgn * math.sin(th_)
            row = []
            for dz, dr in ((-0.5, 0.0), (-0.42, 1.0), (0.0, 1.25), (0.42, 1.0), (0.5, 0.0)):
                zz = zc + dz * bw
                rr = rad(zz) + 0.0002 + lift * dr
                row.append(V3(math.sin(th_) * rr * (sx + (1 - sx) * 0.0) , math.cos(th_) * rr, zz))
            BP.append(row)
        grid(b, BP, "ito", lambda i, j, reg: (i / nst, j / 5.0), closed=True)
    # menuki (altın süs, ito altından görünür)
    b.cur_role = "grip"
    mz = lerp(tz0, tz1, c.get("menuki_u", 0.55))
    for sg in (1, -1):
        prof_m = [(0.0, -0.008), (0.0025, -0.0065), (0.0034, 0.0), (0.0025, 0.0065), (0.0, 0.008)]
        lathe(b, prof_m, 8, "fitting", M=tr(sg * (rad(mz) * sx + 0.0004), 0.003 * sg, mz) @ Matrix.Diagonal((0.5, 1, 1, 1)))   # menuki: sap koyu tonunda (kullanıcı: altın batıyor)
    # fuchi (tsuka ağzı bileziği) tsubaya kadar
    b.cur_role = "fitting"
    fz0, fz1 = tz1 - 0.012, zt - tt * 0.5 - 0.0016
    fr = rad(tz1) + 0.0012
    lathe(b, [(fr * 0.96, fz0), (fr, fz0 + 0.0015), (fr, fz1 - 0.001), (fr * 0.97, fz1), (fr * 0.6, fz1)], 18, "fitting", sx=sx,
          sharp_rows=(1, 2))
    # kashira (dip başlığı)
    b.cur_role = "grip"
    ke = r * 1.15; kz = tz0 - 0.0225
    lathe(b, [(0.0, kz), (ke * 0.55, kz + 0.0006), (ke * 0.9, kz + 0.0035), (ke, kz + 0.009), (ke * 0.99, tz0 + 0.004),
              (rad(tz0) * 0.98, tz0 + 0.004)], 18, "fitting", sx=sx, sharp_rows=(4,))
    # ------------------------------------------------ vekil
    pr = Proxy()
    px_tsuka(pr, tz0, tz1, r); px_tsuba(pr, zt, tr_); px_blade(pr, bz0, L, w, curve)
    finish_weapon(wid, b, A, pr, notes=c.get("notes", ""), sources=c["sources"])


def tanto():
    # character_model.gd: _w_tsuka(-0.13, 0.02, 0.015, koyu kırmızı) _w_tsuba(0.03, 0.028, siyah) _w_blade(0.035, 0.3, 0.026, 0.003)
    jp_sword("tanto", {"tsuka": (-0.13, 0.02, 0.015), "blade": (0.035, 0.3, 0.026, 0.003), "tsuba": (0.03, 0.028),
                       "ito": (0.30, 0.07, 0.08), "same": (0.16, 0.13, 0.12), "tsuba_style": "maru", "tsuba_t": 0.005,
                       "tsuba_paint": "lacquer", "tsuba_p": {"color": (0.07, 0.07, 0.08), "rough": 0.35, "metal": 0.6},
                       "fit_paint": "lacquer", "fit_p": {"color": (0.09, 0.09, 0.1), "rough": 0.3, "metal": 0.7},
                       "steel": {"hamon": "suguha", "hamon_v": 0.74, "scratches": 50, "rust": 6}, "thick": 0.009,
                       "notes": "ANBU tantō: düz ağız, suguha hamon, kara same (anime sapı koyu), küçük siyah yuvarlak tsuba",
                       "sources": ["refs/weapons_bl/tanto/Tanto.png", "refs/weapons_bl/tanto/Blade_and_Mounting_for_a_Dagger_(Tantō)_MET_DP371747.jpg",
                                   "refs/weapons_bl/tanto/Hilt_of_tantō.jpg"]})


def wakizashi():
    jp_sword("wakizashi", {"tsuka": (-0.17, 0.04, 0.016), "blade": (0.062, 0.52, 0.03, 0.022), "tsuba": (0.052, 0.036),
                           "ito": (0.10, 0.12, 0.24), "tsuba_style": "mokko",
                           "tsuba_holes": [(0.5, 0.05, 0.1, 0.22, 12), (-0.5, 0.05, 0.1, 0.22, 12),
                                           (0.0, 0.72, 0.16, 0.08, 10), (0.0, -0.72, 0.16, 0.08, 10)],
                           "tsuba_paint": "gold", "tsuba_p": {"color": (0.50, 0.37, 0.20), "period": 6.0},
                           "fit_paint": "gold", "fit_p": {"color": (0.42, 0.30, 0.17), "period": 4.0},
                           "steel": {"hamon": "notare", "hamon_v": 0.70, "hamon_amp": 0.08, "hamon_freq": 7.0},
                           "notes": "lacivert ito, bronz mokkō tsuba (dört lob + sukashi pencereleri), notare hamon",
                           "sources": ["refs/weapons_bl/wakizashi/Wakizashi_1.JPG", "refs/weapons_bl/wakizashi/Wakizashi_and_koshirae.jpg"]})


def katana():
    jp_sword("katana", {"tsuka": (-0.2, 0.05, 0.017), "blade": (0.075, 0.72, 0.032, 0.035), "tsuba": (0.065, 0.045),
                        "ito": (0.11, 0.11, 0.13), "tsuba_style": "maru",
                        "tsuba_holes": [(0.52, 0.0, 0.11, 0.26, 12), (-0.52, 0.0, 0.11, 0.26, 12)],
                        "tsuba_paint": "iron", "tsuba_p": {"color": (0.21, 0.19, 0.17), "rust": 0.9},
                        "steel": {"hamon": "gunome", "hamon_v": 0.72, "hamon_amp": 0.07, "hamon_freq": 26.0},
                        "notes": "siyah ito, beyaz same, demir yuvarlak tsuba (iki hitsu-ana), gunome hamon",
                        "sources": ["refs/weapons_bl/katana/Antique_Japanese_(samurai)_katana_met_museum.jpg",
                                    "refs/weapons_bl/katana/Antique_Japanese_(samurai)_katana_1.JPG",
                                    "refs/weapons_bl/katana/Japanese_-_Tsuka_with_Menuki_of_Mounted_Riders_-_Walters_5112153B.jpg"]})


def nodachi():
    jp_sword("nodachi", {"tsuka": (-0.32, 0.06, 0.019), "blade": (0.085, 1.22, 0.042, 0.055), "tsuba": (0.075, 0.055),
                         "atlas": 1024, "ito_n": 20, "ito": (0.12, 0.11, 0.10), "tsuba_style": "aoi", "tsuba_t": 0.007, "pitch": 0.038,
                         "tsuba_holes": [(0.5, 0.0, 0.12, 0.24, 12), (-0.5, 0.0, 0.12, 0.24, 12)],
                         "tsuba_paint": "gold", "tsuba_p": {"color": (0.50, 0.40, 0.22), "period": 5.0},
                         "fit_paint": "iron", "fit_p": {"color": (0.16, 0.14, 0.12), "rough": 0.4},
                         "steel": {"hamon": "notare", "hamon_v": 0.66, "hamon_amp": 0.10, "hamon_freq": 5.0},
                         "thick": 0.009, "notes": "uzun sap (iki el), pirinç aoi-gata tsuba, geniş notare hamon, güçlü sori",
                         "sources": ["refs/weapons_bl/nodachi/Nodachi.jpg", "refs/weapons_bl/nodachi/Otachi_by_Osafune_Tomomitsu.jpg",
                                     "refs/weapons_bl/nodachi/Samurai_wearing_a_nodachi_(field_sword).png"]})



# ====================================================================== KUNAI-TŌ
def kunai_to():
    """Kaynak refs/weapons_bl/kunai_to/Kunai_blades.png (+ eski refs/kunai_to): koyu kavisli geniş kunai ağzı, tek açık renk
    ağız (+Y), sapa yakın delik, beyaz bez sargılı uzun sap, büyük koyu halka; halkadan zincir + ağırlık (ayrı glb)."""
    A = Atlas(512)
    A.add("body", "metal", {"color": (0.30, 0.30, 0.33), "rough": 0.42, "scratches": 90, "rust": 10, "metal": 0.85}, 250, 260)
    A.add("edge", "edge", {"color": (0.84, 0.85, 0.87)}, 240, 60)
    A.add("chamfer", "edge", {"color": (0.6, 0.6, 0.62), "worn": (0.30, 0.30, 0.33)}, 240, 40)
    A.add("tape", "tape", {"color": (0.88, 0.87, 0.83), "dirt": 0.7, "period": 3.0}, 240, 110)
    A.add("ring", "iron", {"color": (0.22, 0.22, 0.24), "rough": 0.45, "rust": 0.7}, 240, 80)
    b = Part("kunai_to")
    b.cur_role = "blade"
    o = [(-0.055, 0.04), (-0.085, 0.2), (-0.09, 0.45), (-0.07, 0.72), (-0.02, 0.93), (0.04, 1.05),
         (0.045, 0.86), (0.075, 0.62), (0.095, 0.38), (0.085, 0.16), (0.05, 0.04)]
    left = catmull(o[:6], 5); right = catmull(o[5:], 5)
    outline = left[:-1] + right
    ew = []
    for (y, z) in outline:
        if y > 0 and z > 0.12 or z > 1.0:
            ew.append(1.0 if z < 0.9 else lerp(1.0, 0.35, (z - 0.9) / 0.15))
        else:
            ew.append(0.0)
    hole = ellipse(-0.02, 0.14, 0.018, 0.018, 14)
    fr = frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    slab(b, outline, [hole], 0.016, fr, "body", "chamfer", "edge", bevel=0.0014, edge_w=ew, grind=0.014,
         th_fn=lambda y, z: 0.016 * (1 - 0.45 * max(0.0, z - 0.04) / 1.01))
    # ağız kökü bileziği (sapın ağzı)
    b.cur_role = "grip"
    lathe(b, [(0.0185, 0.03), (0.0225, 0.033), (0.0225, 0.052), (0.019, 0.058), (0.012, 0.06)], 16, "ring", sx=0.62, sharp_rows=(1, 2))
    lathe(b, [(0.0, -0.252), (0.017, -0.252), (0.0195, -0.247)], 16, "tape")
    wrap_grip(b, -0.247, 0.032, 0.0193, 0.0019, 0.021, "tape", cols=16, rows=100)
    lathe(b, [(0.0193, 0.032), (0.0212, 0.032), (0.02, 0.034), (0.0, 0.034)], 16, "tape")
    # dip başlığı + halka gözü + halka (dış çap 0,17, YZ düzlemi: prosedürel ile aynı)
    b.cur_role = "ring"
    lathe(b, [(0.0, -0.262), (0.012, -0.262), (0.019, -0.255), (0.0205, -0.247), (0.0, -0.247)], 16, "ring")
    torus(b, 0.0775, 0.0072, "ring", M=tr(0, 0, -0.34) @ rotY(90), segs=40, tsegs=8)
    pr = Proxy()
    pr.slab(o, 0.016, role="blade")
    pr.add("cyl", (0, 0, -0.1), (0.042, 0.3, 0.042), (90, 0, 0), 8, "grip")
    for k in range(6):
        pr.add("box", (0, 0, -0.22 + k * 0.05), (0.05, 0.05, 0.01), (0, 0, 45.0 * (1 - 2 * (k % 2))), role="grip")
    pr.add("torus", (0, 0, -0.34), (0.17, 0.17, 0.17), (0, 0, 90), 14, "ring")
    # zincir halkası ve ağırlık: oyunda fizikli zincir (kunai_to_fx.gd _link/_weight) -> ayrı glb
    lk = Part("kunai_to_halka"); lk.cur_role = "link"
    stadium_link(lk, 0.085, 0.05, 0.0045, "ring", M=rotX(90), segs=20, tsegs=8)
    plk = Proxy(); plk.add("torus", (0, 0, 0), (0.05, 0.05, 0.085), (0, 0, 0), 8, "link")
    wt = Part("kunai_to_agirlik"); wt.cur_role = "weight"
    lathe(wt, [(0.0, -0.125), (0.012, -0.112), (0.034, -0.066), (0.04, -0.055), (0.04, 0.045), (0.035, 0.055), (0.012, 0.057),
               (0.0, 0.057)], 8, "ring", M=rotX(-90), sharp_rows=(2, 3, 4, 5))
    torus(wt, 0.009, 0.0035, "ring", M=tr(0, 0.064, 0) @ rotY(90), segs=12, tsegs=6)
    pwt = Proxy(); pwt.add("cyl", (0, 0, 0), (0.08, 0.11, 0.08), seg=8, role="weight")
    pwt.add("cone", (0, -0.09, 0), (0.08, 0.07, 0.08), (180, 0, 0), 8, "weight")
    finish_weapon("kunai_to", b, A, pr, notes="zincir ve ağırlık oyunda fizikli olduğu için ayrı glb (kunai_to_halka, kunai_to_agirlik)",
                  sources=["refs/weapons_bl/kunai_to/Kunai_blades.png", "refs/kunai_to/kunai_blades.png"],
                  extra_glbs=[("kunai_to_halka", lk, plk), ("kunai_to_agirlik", wt, pwt)])


# ====================================================================== CHAKRA BIÇAĞI (Asuma'nın muşta bıçağı)
def _trench_outline():
    arc = [(0.036, -0.066), (0.015, -0.105), (-0.02, -0.15), (-0.075, -0.2), (-0.16, -0.245)]
    inner = [(-0.16, -0.245), (-0.11, -0.19), (-0.07, -0.145), (-0.045, -0.105), (-0.04, -0.086), (-0.034, -0.08), (-0.028, -0.075),
             (-0.028, -0.066)]
    arc_s = catmull(arc, 5); inner_s = catmull(inner[:5], 4)[:-1] + inner[4:]
    pts = []; ew = []
    top = [(0.036, -0.052), (0.047, -0.046), (0.047, -0.036), (0.036, -0.03), (0.036, 0.012), (0.047, 0.018), (0.047, 0.034),
           (0.036, 0.04), (0.036, 0.072), (0.004, 0.09), (-0.028, 0.072)]
    for p in [(-0.028, -0.066)] + inner_s[::-1][1:]:     # iç kenar sapın altından uca
        pts.append(p); ew.append(0.0)
    # inner_s ters: (-0.028,-0.066) ... (-0.16,-0.245)
    pts = [(-0.028, 0.072)] + [p for p in inner_s[::-1]]
    ew = [0.0] * len(pts)
    ew[-1] = 0.6
    for k, p in enumerate(arc_s[::-1][1:]):           # uçtan dış ağız boyunca köke
        pts.append(p); ew.append(1.0 if p[1] < -0.075 else 0.0)
    for p in top:
        pts.append(p); ew.append(0.0)
    return pts[:-1], ew[:-1]


def chakra_bicak(mirror=False):
    """Kaynak refs/weapons_bl/chakra_bicak (Asuma, anime): parmak delikli lacivert çelik plaka, basamaklı vuruş kenarı,
    serçe parmak ucundan yumruğun altına inen uzun hilal ağız (dış kenar keskin, açık renk). Tutuş çerçevesi prosedürel ile aynı
    (+x parmak yönü, plaka x-z düzleminde, kalınlık y; sol elde y kayması ters)."""
    wid = "chakra_bicak_sol" if mirror else "chakra_bicak"
    A = Atlas(512)
    A.add("body", "metal", {"color": (0.24, 0.28, 0.46), "rough": 0.4, "scratches": 70, "bare": (0.6, 0.62, 0.66), "metal": 0.75}, 300, 300)
    A.add("edge", "edge", {"color": (0.86, 0.88, 0.92)}, 190, 60)
    A.add("chamfer", "edge", {"color": (0.55, 0.57, 0.62), "worn": (0.24, 0.28, 0.46)}, 190, 60)
    b = Part(wid)
    pts, ew = _trench_outline()
    holes = [ellipse(0.004, hz, 0.0115, 0.0115, 16) for hz in (-0.046, -0.013, 0.014, 0.046)]
    yo = 0.015 if mirror else -0.015
    fr = frame_fn((0, yo, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    slab(b, pts, holes, 0.012, fr, "body", "chamfer", "edge", bevel=0.0013, edge_w=ew, grind=0.009)
    for i, p in enumerate(b.v):
        b.role[i] = "blade" if p[2] < -0.07 else "grip"
    pr = Proxy()
    xf = Matrix(((0, 1, 0, 0), (-1, 0, 0, yo), (0, 0, 1, 0), (0, 0, 0, 1)))
    cuts = [-0.066, -0.0265, 0.0005, 0.0275, 0.072]
    for k in range(4):
        pr.slab([(-0.028, cuts[k]), (0.036, cuts[k]), (0.036, cuts[k + 1]), (-0.028, cuts[k + 1])], 0.012, xf, "grip")
    for bz in ((-0.052, -0.03), (0.012, 0.04)):
        pr.slab([(0.036, bz[0]), (0.047, bz[0] + 0.006), (0.047, bz[1] - 0.006), (0.036, bz[1])], 0.012, xf, "grip")
    pr.slab([(-0.028, 0.072), (0.036, 0.072), (0.004, 0.09)], 0.012, xf, "grip")
    blade = [(0.036, -0.066), (0.015, -0.105), (-0.02, -0.15), (-0.075, -0.2), (-0.16, -0.245), (-0.11, -0.19), (-0.07, -0.145),
             (-0.045, -0.105), (-0.04, -0.086), (-0.034, -0.08), (-0.028, -0.075), (-0.028, -0.066)]
    pr.slab(blade, 0.012, xf, "blade")
    finish_weapon(wid, b, A, pr, notes="tek parça pahlı plaka (prosedürelde ayrı dilimler), dış hilal ağız taşlanmış",
                  sources=["refs/weapons_bl/chakra_bicak/Asuma_With_His_Chakra_Blades.PNG", "refs/weapons_bl/chakra_bicak/Asuma_vs_Kisame.png",
                           "refs/weapons_bl/chakra_bicak/Asuma_beheads_Hidan.png"], plate_y=True)


# ====================================================================== MUŞTA (M1918 tipi muştalı hançer)
def musta():
    """Kaynak refs/weapons_bl/musta (ABD M1918 siper bıçağı): dökme pirinç muşta (dört parmak halkası, eklemlerde sivri
    çıkıntı), ahşap sap, sivri 'kafatası kırıcı' topuz, çift ağızlı sivri ağız. Ölçüler character_model.gd _musta."""
    A = Atlas(512)
    A.add("blade", "metal", {"color": (0.62, 0.64, 0.68), "rough": 0.3, "scratches": 60, "rust": 6, "metal": 0.95}, 250, 150)
    A.add("edge", "edge", {"color": (0.88, 0.89, 0.91)}, 230, 50)
    A.add("brass", "gold", {"color": (0.62, 0.50, 0.28), "period": 7.0}, 250, 200)
    A.add("brass_e", "edge", {"color": (0.82, 0.70, 0.45), "worn": (0.55, 0.44, 0.24), "rough": 0.25}, 230, 50)
    A.add("wood", "wood", {"color": (0.30, 0.19, 0.11), "period": 6.0}, 230, 120)
    b = Part("musta")
    # ağız: çift ağızlı baklava kesit
    b.cur_role = "blade"
    prof = catmull([(0.04, 0.012), (0.08, 0.022), (0.15, 0.024), (0.21, 0.016)], 6)
    P = []; S = []
    for z, w in prof:
        t = 0.0045 * (1 - 0.35 * (z - 0.04) / 0.21)
        eb = min(0.004, w * 0.3); te = max(0.0004, t * eb / w * 1.6)
        P.append([V3(0, w, z), V3(te, w - eb, z), V3(t, 0, z), V3(te, -w + eb, z), V3(0, -w, z), V3(-te, -w + eb, z), V3(-t, 0, z),
                  V3(-te, w - eb, z)])
        S.append(z)
    for z in (0.225, 0.24):
        u = (z - 0.21) / 0.04; w = 0.016 * (1 - u) ** 0.9; t = 0.0033 * (1 - u)
        eb = w * 0.3; te = max(0.0003, t * 0.4)
        P.append([V3(0, w, z), V3(te, w - eb, z), V3(t, 0, z), V3(te, -w + eb, z), V3(0, -w, z), V3(-te, -w + eb, z), V3(-t, 0, z),
                  V3(-te, w - eb, z)]); S.append(z)
    P.append(V3(0, 0, 0.25)); S.append(0.25)
    regs = ["edge", "blade", "blade", "edge", "edge", "blade", "blade", "edge"]
    def uvf(i, j, reg):
        s = (S[i] - 0.04) / 0.21
        if i == len(P) - 1:
            return (1.0, 0.5)
        p = P[i][j % 8]
        if reg == "edge":
            return (s, 0.0 if (j % 8) in (0, 4) else 1.0)
        return (s, (p.y + 0.024) / 0.048)
    rows = grid(b, P, lambda j: regs[j], uvf, closed=True, sharp_cols=range(8))
    cap(b, rows[0], "blade")
    # çapraz koruma (plaka, alt ucu kısa kıllon)
    b.cur_role = "guard"
    cg = catmull([(-0.012, 0.06), (-0.012, -0.012), (-0.008, -0.026), (0.0, -0.029), (0.008, -0.026), (0.012, -0.012), (0.012, 0.06)], 3)
    cg = cg + [(0.011, 0.072), (-0.011, 0.072)]
    slab(b, cg, [], 0.016, frame_fn((0, 0, 0.035), (1, 0, 0), (0, 1, 0), (0, 0, 1)), "brass", "brass_e", bevel=0.0015)
    # muşta: dört parmak halkalı dökme plaka (y-z düzlemi, kalınlık x)
    out = [(0.01, 0.03)]
    for k in range(13):
        t = k / 12.0
        out.append((0.068 + math.sin(t * math.pi) * 0.01, lerp(0.035, -0.1, t)))
    out += [(0.05, -0.106), (0.028, -0.104), (0.012, -0.094), (0.01, -0.08)]
    holes = [ellipse(0.032, -0.072 + k * 0.032, 0.0118, 0.0128, 16) for k in range(4)]
    slab(b, out, holes, 0.018, frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), "brass", "brass_e", bevel=0.0022)
    for k in range(4):      # eklem çıkıntıları
        z = -0.072 + k * 0.032
        yt = 0.068 + math.sin((0.035 - z) / 0.135 * math.pi) * 0.01
        lathe(b, [(0.0, yt - 0.004), (0.0065, yt - 0.002), (0.0, yt + 0.0055)], 4, "brass", M=tr(0, 0, z) @ rotX(-90), a0=math.pi / 4)
    # ahşap sap (dört boğum) + altıgen sivri topuz
    b.cur_role = "grip"
    gp = [(0.0, -0.092)]
    for i in range(25):
        z = lerp(-0.09, 0.027, i / 24)
        d = min(abs(z - (-0.075 + k * 0.03)) for k in range(4))
        gp.append((0.0162 - 0.0016 * max(0.0, 1 - d / 0.004), z))
    lathe(b, gp, 14, "wood")
    b.cur_role = "pommel"
    lathe(b, [(0.0, -0.115), (0.004, -0.1135), (0.012, -0.104), (0.0175, -0.0975), (0.0168, -0.0905), (0.0135, -0.0885), (0.0, -0.0885)],
          6, "brass", sharp_rows=(2, 3, 4))
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.03), (0.03, 0.12, 0.03), seg=10, rot=(90, 0, 0), role="grip")
    for k in range(4):
        pr.add("cyl", (0, 0, -0.075 + k * 0.03), (0.033, 0.006, 0.033), (90, 0, 0), 10, "grip")
    pr.add("sphere", (0, 0, -0.1), (0.035, 0.035, 0.03), seg=8, role="pommel")
    pr.add("box", (0, 0.022, 0.035), (0.024, 0.1, 0.016), role="guard")
    pr.add("box", (0, 0.03, -0.1), (0.02, 0.06, 0.014), role="guard")
    arc = []; inn = []
    for k in range(13):
        t = k / 12.0; z = lerp(-0.1, 0.035, t); y = 0.056 + math.sin(t * math.pi) * 0.01
        arc.append((y + 0.012, z)); inn.append((y - 0.004, z))
    pr.slab(arc + inn[::-1], 0.022, role="guard")
    for k in range(4):
        z = -0.072 + k * 0.032
        pr.add("torus", (0, 0.036, z), (0.017, 0.017, 0.017), (0, 0, 90), 10, "guard")
        pr.add("sphere", (0, 0.072, z), (0.011, 0.011, 0.011), seg=6, role="guard")
    bl = [(0.012, 0.04), (0.022, 0.08), (0.024, 0.15), (0.016, 0.21), (0.0, 0.25), (-0.016, 0.21), (-0.024, 0.15), (-0.022, 0.08), (-0.012, 0.04)]
    pr.slab(bl, 0.009, role="blade", thick_fn=lambda a, b_: 0.009 if abs(a) < 0.01 else 0.003)
    finish_weapon("musta", b, A, pr, notes="dört parmak halkası tek dökme plaka (M1918), eklem çıkıntıları sivri",
                  sources=["refs/weapons_bl/musta/M1918_Trench_Knife.jpg", "refs/weapons_bl/musta/Knife,_trench_(AM_1993.69-1).jpg"])


# ====================================================================== SAI
def sai():
    """Kaynak refs/weapons_bl/sai (Okinawa sai fotoğrafları): sekizgen dövme çelik gövde (monouchi), göbekten (moto) çıkıp
    ileri kıvrılan iki yan diş (yoku, uçları sivri), ip sargılı sap, yuvarlak metal topuz. Renkler prosedürel (siyah sap + altın ip)."""
    A = Atlas(512)
    A.add("steel", "metal", {"color": (0.60, 0.62, 0.66), "rough": 0.3, "scratches": 80, "rust": 14, "sang": (-0.2, 0.2)}, 400, 120)
    A.add("lacq", "lacquer", {"color": (0.06, 0.06, 0.07), "rough": 0.35}, 200, 100)
    A.add("cord", "cord", {"color": (0.82, 0.64, 0.28), "period": 3.0}, 280, 40)
    A.add("knob", "iron", {"color": (0.45, 0.46, 0.5), "rough": 0.35, "metal": 0.95, "rust": 0.4}, 160, 100)
    b = Part("sai")
    b.cur_role = "blade"
    zs = [0.085 + (0.56 - 0.085) * i / 14 for i in range(15)] + [0.572, 0.582]
    P = []
    for z in zs:
        u = (z - 0.085) / 0.475
        r = 0.0098 * (1 - 0.18 * u)
        if z > 0.56:
            r *= 1 - (z - 0.56) / 0.03 * 0.85
        P.append([V3(math.sin(math.pi / 8 + k * math.pi / 4) * r, math.cos(math.pi / 8 + k * math.pi / 4) * r, z) for k in range(8)])
    P.append(V3(0, 0, 0.59))
    grid(b, P, "steel", lambda i, j, reg: (min(1.0, i / (len(P) - 1)), j / 8.0), closed=True, sharp_cols=range(8))
    # moto (göbek)
    b.cur_role = "hub"
    lathe(b, [(0.0, 0.053), (0.011, 0.054), (0.019, 0.062), (0.022, 0.077), (0.018, 0.092), (0.0105, 0.102), (0.0095, 0.108)], 12, "knob",
          sx=0.84)
    # yoku (yan dişler)
    for sy in (-1.0, 1.0):
        pts = [(0, sy * 0.012, 0.075), (0, sy * 0.035, 0.07), (0, sy * 0.065, 0.075), (0, sy * 0.078, 0.1), (0, sy * 0.078, 0.15),
               (0, sy * 0.082, 0.18), (0, sy * 0.093, 0.2)]
        path = catmull(pts, 5)
        n = len(path)
        radii = [0.0068 - 0.0022 * (i / (n - 1)) for i in range(n)]
        radii[-1] = 0.0012; radii[-2] *= 0.75
        sweep(b, path, radii, "steel", segs=8, cap0=True, tip1=False, cap1=True)
    # sap: siyah lake öz + sarmal altın ip
    b.cur_role = "grip"
    lathe(b, [(0.0142, -0.075), (0.015, -0.07), (0.015, 0.058), (0.012, 0.062), (0.0105, 0.065)], 14, "lacq")
    turns = 14; nst = turns * 12
    path = []
    for i in range(nst + 1):
        a = 2 * math.pi * turns * i / nst
        z = lerp(-0.068, 0.058, i / nst)
        path.append(V3(math.sin(a) * 0.0168, math.cos(a) * 0.0168, z))
    sweep(b, path, [0.0024] * len(path), "cord", segs=6, cap0=True, cap1=True)
    # topuz
    b.cur_role = "pommel"
    lathe(b, [(0.0, -0.104), (0.016, -0.104), (0.024, -0.1), (0.025, -0.094), (0.02, -0.09), (0.0, -0.09)], 16, "knob", sy=0.68)
    lathe(b, [(0.0185, -0.091), (0.02, -0.088), (0.02, -0.077), (0.016, -0.0735), (0.0, -0.0735)], 14, "knob", sharp_rows=(1, 2))
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.005), (0.036, 0.14, 0.036), (90, 0, 0), 10, "grip")
    for k in range(7):
        pr.add("cyl", (0, 0, -0.065 + k * 0.019), (0.039, 0.004, 0.039), (112, 0, 0), 10, "grip")
    pr.add("cyl", (0, 0, -0.082), (0.04, 0.02, 0.04), (90, 0, 0), 10, "pommel")
    pr.add("cyl", (0, 0, -0.097), (0.05, 0.014, 0.034), (90, 0, 0), 10, "pommel")
    pr.add("sphere", (0, 0, 0.078), (0.042, 0.05, 0.05), seg=10, role="hub")
    pr.add("cyl", (0, 0, 0.32), (0.018, 0.48, 0.018), (90, 0, 0), 8, "blade")
    pr.add("cone", (0, 0, 0.575), (0.018, 0.03, 0.018), (90, 0, 0), 8, "blade")
    for sy in (-1.0, 1.0):
        pts = [(0, 0, 0.075), (0, sy * 0.035, 0.07), (0, sy * 0.065, 0.075), (0, sy * 0.078, 0.1), (0, sy * 0.078, 0.15), (0, sy * 0.082, 0.18),
               (0, sy * 0.095, 0.2)]
        for k in range(len(pts) - 1):
            r = 0.012 if k < 4 else 0.009
            pr.add("sphere", pts[k + 1], (r, r, r), seg=6, role="hub")
    finish_weapon("sai", b, A, pr, notes="sai_sol aynı model (oyunda da aynı mesh)",
                  sources=["refs/weapons_bl/sai/Sai_1.jpg", "refs/weapons_bl/sai/Antique_Okinawan_sai.jpg", "refs/weapons_bl/sai/2_sai.JPG"])


BUILDERS = {"kunai": kunai, "tanto": tanto, "wakizashi": wakizashi, "katana": katana, "nodachi": nodachi, "kunai_to": kunai_to,
            "chakra_bicak": chakra_bicak, "chakra_bicak_sol": lambda: chakra_bicak(True), "musta": musta, "sai": sai}



def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = argv or list(BUILDERS)
    for wid in ids:
        W.reset()
        BUILDERS[wid]()



def _load_families():
    import importlib
    for m in ("w_fam1", "w_fam2", "w_fam3", "w_fam4", "w_fam5", "w_fam6", "w_fam7", "w_redo"):
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + ".py")):
            mod = importlib.import_module(m)
            BUILDERS.update(mod.BUILDERS)


if __name__ == "__main__":
    _load_families()
    main()
