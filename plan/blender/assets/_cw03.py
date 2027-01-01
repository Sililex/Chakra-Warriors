"""CW03 iç mekân paketi -> Blender oda kabuğu (veri güdümlü). Paket: _tmp/cw03/x (CLAUDE-CW03.md, planlar.json, alanlar /
mobilya / koltuk / aktor / isik / merdiven .csv).

Koordinat: oyun L(x, y, d) = origin + (x, y, -d) -> Blender (x, d, y); glTF Y-up aktarımında yine (x, y, -d). Eşik ortası (0, 0).
Bu dosya oda KABUĞUNU kurar: dış duvarlar (pencere boşlukları gerçek delik, dışı açık ışık), döşeme / tavan, kat döşemesi ve
U merdiven kuyusu (korkuluk 1,05, fizik rampası), özel alanlarda 12 cm bölme + 1,35 m sürgü boşluğu, kamusal alanlarda renkle
ayrılmış döşeme, isik.csv yuvalarında emissive armatür. Mobilya modellenmez: _tmp/assets/glb/f_<id>.glb varsa içe aktarılır,
yoksa aynı ölçüde gri yer tutucu "ph_<id>" (ön yüz = yerel +Y şeridi) konur. Yön: CSV 'yon' kuzeyden saat yönü (0 = +d, 90 = +x)
-> Blender Z dönüşü = -yon.
"""
import os, csv, json, math
import _int_kit as I
from _int_kit import K, A
import bpy

CW = r"D:\Naruto 3D Game\_tmp\cw03\x"
PRIVATE = {"bath", "futon", "med"}          # 12 cm bölme + 1,35 m sürgü (konut banyosu / yatak / muayene)
SOLID_PH = {"low", "table", "desk", "counter", "kitchen", "bath", "case", "chest", "jar", "cab", "scroll", "shelf", "cloth", "screen",
            "seal", "board", "school", "med", "bed", "map", "office", "ramen", "trunk", "divider", "nightstand", "plant", "rail", "bench",
            "chair", "stool", "crock"}


def _rows(fn, plan):
    with open(os.path.join(CW, fn), encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r["plan"] == plan]


def load(plan):
    meta = json.load(open(os.path.join(CW, "planlar.json"), encoding="utf-8"))[plan]
    fl = lambda r, ks: {k: (float(r[k]) if k not in ("plan", "alan", "oda", "kit", "model", "rol", "tur", "olay", "seat_id", "saat") else r[k]) for k in ks}
    z = [dict(kat=int(r["kat"]), alan=r["alan"], oda=r["oda"], kit=r["kit"], x0=float(r["x_min"]), x1=float(r["x_max"]), d0=float(r["d_min"]),
              d1=float(r["d_max"]), y=float(r["y"]), kx=float(r["kapi_x"]), kd=float(r["kapi_d"])) for r in _rows("alanlar.csv", plan)]
    f = [dict(kat=int(r["kat"]), alan=r["alan"], model=r["model"], x=float(r["x"]), d=float(r["d"]), y=float(r["taban_y"]), yon=float(r["yon"]),
              en=float(r["en"]), dep=float(r["derinlik"]), h=float(r["yukseklik"])) for r in _rows("mobilya.csv", plan)]
    l = [dict(kat=int(r["kat"]), alan=r["alan"], x=float(r["x"]), d=float(r["d"]), y=float(r["y"]), tur=r["tur"]) for r in _rows("isik.csv", plan)]
    s = [dict(kat=int(r["kat"]), alan=r["alan"], x0=float(r["x0"]), d0=float(r["d0"]), x1=float(r["x1"]), d1=float(r["d1"]), n=int(r["riht_sayisi"]),
              ry=float(r["riht_y"]), kw=float(r["kol_genislik"]), land=float(r["sahanlik"])) for r in _rows("merdiven.csv", plan)]
    seats = _rows("koltuk.csv", plan)
    actors = _rows("aktor.csv", plan)
    return dict(meta=meta, zones=z, furn=f, lights=l, stairs=s, seats=seats, actors=actors)


# ------------------------------------------------------------------ mobilya (içe aktar / yer tutucu)
_imported = {}
REPORT = {"imported": [], "placeholder": []}
FAMILY = ("adult", "child", "elder", "student")   # yaşa bağlı aile yuvası: dört varyant aynı noktada, oyun yaşa göre birini açar


def _import_once(model, parent, k):
    """f_<model>.glb ilk kez içe aktarılır; sonraki kopyalar AYNI mesh verisini paylaşır (glTF'te tek mesh, çok düğüm)."""
    path = os.path.join(K.OUT_GLB, "f_%s.glb" % model)
    if not os.path.exists(path):
        return None
    import re
    col = parent.users_collection[0]
    if model not in _imported:
        before = set(bpy.data.objects)
        acts_before = set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        # kendi iskeleti / animasyonu olan mobilya (ör. saksı yaprakları): odada tek aksiyon kuralı -> dinlenme pozunda sabitle,
        # iskeleti ve aksiyonunu sil (yaprak salınımı oda animasyonuna katılmaz)
        for o in [o for o in new if o.type == 'MESH' and o.name.startswith("Icosphere") and not o.material_slots]:
            new.remove(o)     # glTF içe aktarıcının kemik gösterim şekli (2 m beyaz küre): render'a girer, sil
            bpy.data.objects.remove(o, do_unlink=True)
        arms = [o for o in new if o.type == 'ARMATURE']
        if arms:
            for a in arms:
                a.data.pose_position = 'REST'
                if a.animation_data:
                    a.animation_data.action = None
            bpy.context.view_layer.update()
            for o in new:
                if o.type == 'MESH':
                    for md in list(o.modifiers):
                        if md.type == 'ARMATURE':
                            bpy.context.view_layer.objects.active = o
                            with bpy.context.temp_override(object=o, active_object=o):
                                bpy.ops.object.modifier_apply(modifier=md.name)
                    o.vertex_groups.clear()
            for a in arms:
                for ch in list(a.children):
                    mw = ch.matrix_world.copy()
                    ch.parent = a.parent
                    ch.matrix_world = mw
                new.remove(a)
                bpy.data.objects.remove(a, do_unlink=True)
            for act in set(bpy.data.actions) - acts_before:
                bpy.data.actions.remove(act)
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o["cw_import"] = 1
        tops = [o for o in new if o.parent is None]
        for o in tops:
            o.parent = parent
        for o in new:   # içe aktarmada çoğalan ad ekini (.001) temizle: Godot -col / -colonly son ekini tanısın; adı eşsiz yap
            base = re.sub(r"\.\d+$", "", o.name)
            mm = re.match(r"^(.*?)(-colonly|-col|-convcolonly|-convcol)$", base)
            o["cw_base"] = base
            o.name = ("%s_%d%s" % (mm.group(1), k, mm.group(2))) if mm else ("%s_%d" % (base, k))
        _imported[model] = tops
        return tops
    mp = {}

    def dup(o, par):
        c = o.copy()          # veri paylaşılır (linked duplicate)
        col.objects.link(c)
        c.parent = par
        base = o.get("cw_base", o.name)
        mm = re.match(r"^(.*?)(-colonly|-col|-convcolonly|-convcol)$", base)
        c.name = ("%s_%d%s" % (mm.group(1), k, mm.group(2))) if mm else ("%s_%d" % (base, k))
        for ch in o.children:
            dup(ch, c)
        return c
    return [dup(o, parent) for o in _imported[model]]


def place_model(root, m, k):
    g = I.group(root, "fm_%s_%d" % (m["model"], k), (m["x"], m["d"], m["y"]), -m["yon"])
    if m["model"] == "family":
        ok = False
        for v in FAMILY:
            sg = I.group(g, "family_%s_%d" % (v, k), (0, 0, 0), 0)
            objs = _import_once("family_" + v, sg, k)
            if objs:
                ok = True
                if v != "adult":      # görüntüde yalnız yetişkin varyantı; glb'de dördü de var
                    for o in [sg] + list(sg.children_recursive):
                        o.hide_render = True
        if ok:
            REPORT["imported"].append("family")
            return g
    elif _import_once(m["model"], g, k) is not None:
        REPORT["imported"].append(m["model"])
        return g
    # yer tutucu: doğru ölçü, mobilya rengine yakın (ahşap), ön yüzü koyu şerit
    mp = K.mat("M_placeholder_wood", (0.50, 0.36, 0.23), rough=0.85)
    mf = K.mat("M_placeholder_front", (0.34, 0.24, 0.15), rough=0.85)
    K.box(g, "ph_%s" % m["model"], (0, 0, m["h"] / 2), (m["en"], m["dep"], m["h"]), mp)
    K.box(g, "ph_%s_front" % m["model"], (0, m["dep"] / 2 + 0.004, m["h"] * 0.5), (m["en"] * 0.8, 0.008, max(0.04, m["h"] * 0.25)), mf)
    if m["model"] in SOLID_PH and m["h"] > 0.15:
        I.colonly(g, "ph_%s" % m["model"], (0, 0, m["h"] / 2), (m["en"], m["dep"], m["h"]))
    REPORT["placeholder"].append(m["model"])
    return g


# ------------------------------------------------------------------ duvar parçası (deliklerle)
def wall_run(root, name, axis, fixed, u0, u1, z0, z1, t, mat, holes, out_sign, m_frame, m_out, col=True, hide=None, frame=True):
    """axis 'X': duvar X boyunca (sabit y=fixed); 'Y': Y boyunca (sabit x=fixed). holes [(uc, w, zb, zt, kind)] kind 'win'/'door'/'open'.
    Duvar kalınlığı t, iç yüz = fixed, dış = fixed + out_sign*t."""
    hs = sorted(holes)
    cuts = [u0]
    segs = []
    u = u0
    objs = []

    def B(nm, uc, w, zc, h, th=t, off=0.5, m=mat, c=col):
        cy = fixed + out_sign * th * off
        if axis == 'X':
            o = K.box(root, nm, (uc, cy, zc), (w, th, h), m, col=c)
        else:
            o = K.box(root, nm, (cy, uc, zc), (th, w, h), m, col=c)
        objs.append(o)
        return o
    for i, (uc, w, zb, zt, kind) in enumerate(hs):
        a, b = uc - w / 2, uc + w / 2
        if a > u + 1e-3:
            B("%s_p%d" % (name, i), (u + a) / 2, a - u, (z0 + z1) / 2, z1 - z0)
        if zb > z0 + 1e-3:
            B("%s_lo%d" % (name, i), uc, w, (z0 + zb) / 2, zb - z0)
        if zt < z1 - 1e-3:
            B("%s_hi%d" % (name, i), uc, w, (zt + z1) / 2, z1 - zt)
        if kind == "win" and frame:
            # kasa (iç yüzde, 6 cm) + orta kayıt + eşik; dışta açık gün ışığı düzlemi
            for s in (-1, 1):
                B("%s_wj%d_%d" % (name, i, s), uc + s * (w / 2 - 0.03), 0.06, (zb + zt) / 2, zt - zb, th=t + 0.04, off=0.4, m=m_frame, c=False)
            B("%s_wt%d" % (name, i), uc, w, zt - 0.03, 0.06, th=t + 0.04, off=0.4, m=m_frame, c=False)
            B("%s_ws%d" % (name, i), uc, w + 0.12, zb - 0.02, 0.05, th=t + 0.1, off=0.2, m=m_frame, c=False)
            B("%s_wm%d" % (name, i), uc, 0.04, (zb + zt) / 2, zt - zb, th=0.04, off=0.5, m=m_frame, c=False)
            B("%s_wx%d" % (name, i), uc, w, (zb + zt) / 2, 0.035, th=0.04, off=0.5, m=m_frame, c=False)
            B("%s_wout%d" % (name, i), uc, w + 0.6, (zb + zt) / 2, zt - zb + 0.6, th=0.02, off=(t + 0.35) / 0.02, m=m_out, c=False)
            # pencere de katı (görünmez duvar değil: camın yerinde)
            I.colonly(root, "%s_wc%d" % (name, i), (uc, fixed + out_sign * t / 2, (zb + zt) / 2) if axis == 'X' else (fixed + out_sign * t / 2, uc, (zb + zt) / 2),
                      (w, t, zt - zb) if axis == 'X' else (t, w, zt - zb))
        u = b
    if u1 > u + 1e-3:
        B("%s_pe" % name, (u + u1) / 2, u1 - u, (z0 + z1) / 2, z1 - z0)
    if hide is not None:
        hide.extend(objs)
    return objs


# ------------------------------------------------------------------ oda
def build(name, P, W, D, H, nfl=None, style=None, lamp="pendant", door=(1.8, 2.4), extra=None, cams=None, video=None,
          window_w=1.8, skip_windows=(), N=240, private=PRIVATE, front_windows=True, xr=None, window_sides="LRBF"):
    st = dict(wall=(0.93, 0.88, 0.76), floor=(0.60, 0.45, 0.30), ceil=(0.62, 0.48, 0.33), wood=(0.40, 0.27, 0.16), part=(0.90, 0.85, 0.72))
    st.update(style or {})
    I.reset()
    REPORT["imported"].clear(); REPORT["placeholder"].clear(); _imported.clear()
    root = K.root(name)
    mv = I.Mover(root, name)
    M = dict(wall=K.mat("M_plaster", st["wall"]), floor=K.mat("M_wood_floor", st["floor"]), floor2=K.mat("M_wood_floor_b", tuple(c * 0.93 for c in st["floor"])),
             ceil=K.mat("M_wood_ceiling", st["ceil"]), wood=K.mat("M_wood_dark", st["wood"]), part=K.mat("M_partition", st["part"]),
             out=K.mat("M_outside_glow", (0.92, 0.94, 0.90), emit=(0.92, 0.94, 0.90)), slab=K.mat("M_slab_edge", tuple(c * 0.8 for c in st["wood"])))
    nfl = nfl or (1 + max([z["kat"] for z in P["zones"]] + [0]))
    XL, XR = xr or (-W / 2, W / 2)
    XC = (XL + XR) / 2
    T = 0.2
    hide_up = []
    tops_z = []
    # döşeme
    K.box(root, "floor_slab", (XC, D / 2, -0.1), (W + 2 * T, D + 2 * T, 0.2), M["floor"], col=True)
    nb = int(W / 0.3)
    for i in range(nb):
        K.box(root, "board_%d" % i, (XL + (i + 0.5) * W / nb, D / 2, 0.004), (W / nb - 0.012, D, 0.008), M["floor2"] if i % 2 else M["floor"])
    # pencere adayları: dış duvara değen her alan için bir pencere (önünde yüksek eşya yoksa)
    def tall_near(kat, axis, fixed, uc, w):
        for m in P["furn"]:
            if m["kat"] != kat or m["h"] < 0.95 or m["model"] in ("stair",):
                continue
            ex = max(m["en"], m["dep"]) / 2 + 0.1
            if axis == 'X' and abs(m["d"] - fixed) < 0.9 and abs(m["x"] - uc) < w / 2 + ex:
                return True
            if axis == 'Y' and abs(m["x"] - fixed) < 0.9 and abs(m["d"] - uc) < w / 2 + ex:
                return True
        return False
    stair = [s for s in P["stairs"] if s["kat"] == 0]
    for kat in range(nfl):
        zb = kat * H
        z1 = (kat + 1) * H
        holes = {"L": [], "R": [], "B": [], "F": []}
        if kat == 0:
            holes["F"].append((0.0, door[0], 0.0, door[1], "door"))
        for z in [z for z in P["zones"] if z["kat"] == kat]:
            if z["kit"] == "stair" or (z["alan"] in skip_windows):
                continue
            for side, axis, fixed, a, b in (("L", 'Y', XL, z["d0"], z["d1"]), ("R", 'Y', XR, z["d0"], z["d1"]), ("B", 'X', D, z["x0"], z["x1"]),
                                            ("F", 'X', 0.0, z["x0"], z["x1"])):
                touches = (side == "L" and abs(z["x0"] - XL) < 0.05) or (side == "R" and abs(z["x1"] - XR) < 0.05) or \
                          (side == "B" and abs(z["d1"] - D) < 0.05) or (side == "F" and abs(z["d0"]) < 0.05 and front_windows)
                if not touches or side not in window_sides:
                    continue
                w = min(window_w, (b - a) - 0.8)
                if w < 0.8:
                    continue
                uc = (a + b) / 2
                if side == "F" and abs(uc) - w / 2 < door[0] / 2 + 0.5:
                    continue
                if tall_near(kat, axis, fixed, uc, w):
                    # yüksek eşyanın yanına kaydırmayı dene
                    ok = False
                    for du in (-(b - a) * 0.25, (b - a) * 0.25):
                        if not tall_near(kat, axis, fixed, uc + du, w * 0.8) and a + 0.3 < uc + du - w * 0.4 and uc + du + w * 0.4 < b - 0.3:
                            uc += du; w *= 0.8; ok = True; break
                    if not ok:
                        continue
                holes[side].append((uc, w, zb + 0.9, min(zb + 0.9 + 1.35, z1 - 0.3), "win"))
        hl = hide_up if kat > 0 else None
        hf = I.HIDE_TOP
        wall_run(root, "wL%d" % kat, 'Y', XL, -T, D + T, zb, z1, T, M["wall"], holes["L"], -1, M["wood"], M["out"], hide=hl)
        wall_run(root, "wR%d" % kat, 'Y', XR, -T, D + T, zb, z1, T, M["wall"], holes["R"], 1, M["wood"], M["out"], hide=hl)
        wall_run(root, "wB%d" % kat, 'X', D, XL, XR, zb, z1, T, M["wall"], holes["B"], 1, M["wood"], M["out"], hide=hl)
        wall_run(root, "wF%d" % kat, 'X', 0.0, XL, XR, zb, z1, T, M["wall"], holes["F"], -1, M["wood"], M["out"], hide=hf)
        # süpürgelik + pervaz (iç yüz)
        for s in (-1, 1):
            o = K.box(root, "base_%d_%d" % (kat, s), ((XR - 0.015) if s > 0 else (XL + 0.015), D / 2, zb + 0.06), (0.03, D, 0.12), M["wood"])
            if hl is not None: hl.append(o)
        o = K.box(root, "base_B_%d" % kat, (XC, D - 0.015, zb + 0.06), (W, 0.03, 0.12), M["wood"])
        if hl is not None: hl.append(o)
        tops_z.append(zb)
    # kapı kasası + dışarı ışığı
    dw, dh = door
    for s in (-1, 1):
        I.HIDE_TOP.append(K.box(root, "door_post_%d" % s, (s * (dw / 2 + 0.05), 0.0, dh / 2), (0.1, 0.28, dh), M["wood"]))
    I.HIDE_TOP.append(K.box(root, "door_head", (0, 0.0, dh + 0.05), (dw + 0.2, 0.28, 0.1), M["wood"]))
    I.HIDE_TOP.append(K.box(root, "door_outside", (0, -0.5, dh / 2), (dw + 0.6, 0.02, dh + 0.3), M["out"]))
    I.colonly(root, "door_gap", (0, -0.1, dh / 2), (dw, 0.2, dh))   # oyundaki gibi: kapı boşluğu geçilmez, çıkış [F]
    # tavan + ara kat döşemesi (merdiven kuyusu açık)
    I.HIDE_TOP.append(K.box(root, "ceiling", (XC, D / 2, nfl * H + 0.1), (W + 2 * T, D + 2 * T, 0.2), M["ceil"], col=True))
    wells = [(s["x0"], s["x1"], s["d0"], s["d1"]) for s in P["stairs"] if s["kat"] == 0]
    for kat in range(1, nfl):
        zt = kat * H
        pieces = []
        if wells:
            x0, x1, d0, d1 = wells[0]
            pieces = [(XL, x0, 0, D), (x1, XR, 0, D), (x0, x1, 0, d0), (x0, x1, d1, D)]
        else:
            pieces = [(XL, XR, 0, D)]
        for i, (a, b, c, d) in enumerate(pieces):
            if b - a < 0.01 or d - c < 0.01:
                continue
            hide_up.append(K.box(root, "slab%d_%d" % (kat, i), ((a + b) / 2, (c + d) / 2, zt - 0.1), (b - a, d - c, 0.2), M["floor"], col=True))
            nbp = max(1, int((b - a) / 0.3))
            for j in range(nbp):
                hide_up.append(K.box(root, "slab%d_%d_b%d" % (kat, i, j), (a + (j + 0.5) * (b - a) / nbp, (c + d) / 2, zt + 0.004), ((b - a) / nbp - 0.012, d - c, 0.008),
                                     M["floor2"] if j % 2 else M["floor"]))
        if wells:   # kuyu korkuluğu 1,05 (varış kolu ağzı açık)
            x0, x1, d0, d1 = wells[0]
            s = P["stairs"][0]
            arr0, arr1 = x1 - s["kw"], x1
            mr = M["wood"]
            for nm, p0, p1 in (("rl_x0", (x0, d0), (x0, d1)), ("rl_d1", (x0, d1), (x1, d1)), ("rl_x1", (x1, d1), (x1, d0)), ("rl_d0", (x0, d0), (arr0, d0))):
                (ax, ad), (bx, bd) = p0, p1
                L = math.hypot(bx - ax, bd - ad)
                hide_up.append(K.box(root, nm + "_top", ((ax + bx) / 2, (ad + bd) / 2, zt + 1.05), (abs(bx - ax) + 0.07, abs(bd - ad) + 0.07, 0.07), mr))
                hide_up.append(K.box(root, nm + "_mid", ((ax + bx) / 2, (ad + bd) / 2, zt + 0.55), (abs(bx - ax) + 0.03, abs(bd - ad) + 0.03, 0.04), mr))
                n = max(2, int(L / 0.9) + 1)
                for k in range(n):
                    t = k / (n - 1)
                    hide_up.append(K.box(root, "%s_p%d" % (nm, k), (ax + (bx - ax) * t, ad + (bd - ad) * t, zt + 0.52), (0.06, 0.06, 1.04), mr))
                hide_up.append(I.colonly(root, nm, ((ax + bx) / 2, (ad + bd) / 2, zt + 0.55), (abs(bx - ax) + 0.06, abs(bd - ad) + 0.06, 1.1)))
    # merdiven: alt katta model (yer tutucu basamaklar) + kesintisiz fizik rampası; sahanlık düz
    for s in stair:
        n1 = (s["n"] + 1) // 2; n2 = s["n"] - n1
        ry, tr = s["ry"], 0.28
        xa0, xa1 = s["x0"], s["x0"] + s["kw"]
        xb0, xb1 = s["x1"] - s["kw"], s["x1"]
        L1 = (n1 - 1) * tr
        lz = n1 * ry
        dl0 = s["d0"] + L1
        has = os.path.exists(os.path.join(K.OUT_GLB, "f_stair.glb"))
        mp = K.mat("M_placeholder", (0.55, 0.55, 0.57), rough=0.9)
        if not has:
            for i in range(n1 - 1):
                K.box(root, "ph_stair_a%d" % i, ((xa0 + xa1) / 2, s["d0"] + i * tr + tr / 2, (i + 1) * ry / 2), (s["kw"], tr, (i + 1) * ry), mp)
            K.box(root, "ph_stair_land", ((s["x0"] + s["x1"]) / 2, (dl0 + s["d1"]) / 2, lz / 2), (s["x1"] - s["x0"], s["d1"] - dl0, lz), mp)
            for i in range(n2 - 1):
                K.box(root, "ph_stair_b%d" % i, ((xb0 + xb1) / 2, dl0 - i * tr - tr / 2, (lz + (i + 1) * ry + 0) / 1.0 - ((lz + (i + 1) * ry) / 2)),
                      (s["kw"], tr, lz + (i + 1) * ry), mp)
            REPORT["placeholder"].append("stair")
        K.ramp_col(root, "ramp_a", xa0, xa1, s["d0"], dl0, 0.0, lz)
        I.colonly(root, "landing", ((s["x0"] + s["x1"]) / 2, (dl0 + s["d1"]) / 2, lz / 2), (s["x1"] - s["x0"], s["d1"] - dl0, lz))
        _ramp_neg(root, "ramp_b", xb0, xb1, dl0, s["d0"], lz, H)
    # bölmeler (özel alanlar): kat yüksekliğinde 12 cm duvar, kapı noktasında 1,35 m sürgü boşluğu + yana kaymış sürgü kanadı
    done = set()
    for z in P["zones"]:
        if z["kit"] not in private:
            continue
        zb = z["kat"] * H
        ztop = (z["kat"] + 1) * H - (0.2 if z["kat"] < nfl - 1 else 0.0)
        edges = [('Y', z["x0"], z["d0"], z["d1"]), ('Y', z["x1"], z["d0"], z["d1"]), ('X', z["d0"], z["x0"], z["x1"]), ('X', z["d1"], z["x0"], z["x1"])]
        for axis, fixed, a, b in edges:
            if (axis == 'Y' and (abs(fixed - XL) < 0.05 or abs(fixed - XR) < 0.05)) or (axis == 'X' and (abs(fixed) < 0.05 or abs(fixed - D) < 0.05)):
                continue
            key = (z["kat"], axis, round(fixed, 2), round(a, 2), round(b, 2))
            if key in done:
                continue
            done.add(key)
            holes = []
            on = (axis == 'Y' and abs(z["kx"] - fixed) < 0.05 and a <= z["kd"] <= b) or (axis == 'X' and abs(z["kd"] - fixed) < 0.05 and a <= z["kx"] <= b)
            if on:
                uc = z["kd"] if axis == 'Y' else z["kx"]
                holes.append((uc, 1.35, zb, zb + 2.35, "open"))
            objs = wall_run(root, "part_%s_%s" % (z["alan"], axis + str(round(fixed, 1))), axis, fixed - (0.06 if True else 0), a, b, zb, ztop, 0.12, M["part"], holes, 1,
                            M["wood"], M["out"], hide=hide_up if z["kat"] > 0 else None)
            if on:   # sürgü rayı + açık duran kanat (koridor tarafında, bölmeye paralel)
                uc = z["kd"] if axis == 'Y' else z["kx"]
                side = 1 if (uc + 2.15) < b else -1
                pc = uc + side * 1.4
                zc = (z["x0"] + z["x1"]) / 2 if axis == 'Y' else (z["d0"] + z["d1"]) / 2
                sg = 1 if fixed > zc else -1      # koridor tarafı = alanın dışı
                cen = (fixed + sg * 0.1, pc) if axis == 'Y' else (pc, fixed + sg * 0.1)
                has = os.path.exists(os.path.join(K.OUT_GLB, "f_door.glb"))
                dm = dict(model="door", x=cen[0], d=cen[1], y=zb, yon=90 if axis == 'Y' else 0, en=1.5, dep=0.12, h=2.45, kat=z["kat"], alan=z["alan"])
                g = place_model(root, dm, len(done))
                if z["kat"] > 0:
                    hide_up.extend([g] + list(g.children_recursive))
    # kamusal alanlarda döşeme rengi (açık bölüm, renkle ayrılır)
    tint = {"low": K.mat("M_tatami", (0.78, 0.74, 0.50), rough=0.95), "futon": K.mat("M_tatami", (0.78, 0.74, 0.50)),
            "kitchen": K.mat("M_floor_stone", (0.55, 0.53, 0.50)), "bath": K.mat("M_floor_tile", (0.62, 0.66, 0.66), rough=0.4),
            "counter": K.mat("M_floor_dark", (0.44, 0.32, 0.22)), "bench": K.mat("M_floor_rug", (0.55, 0.30, 0.25), rough=1.0)}
    heri = K.mat("M_tatami_edge", (0.18, 0.24, 0.20))
    for z in P["zones"]:
        m = tint.get(z["kit"])
        if m is None:
            continue
        zy = z["kat"] * H
        inset = 0.06 if z["kit"] in private else 0.25
        x0, x1, d0, d1 = z["x0"] + inset, z["x1"] - inset, z["d0"] + inset, z["d1"] - inset
        if z["kat"] == 0 and x0 < 0.9 and x1 > -0.9 and d0 < 1.8:   # giriş aksı (x±0,9, d 0..1,8) boş kalır
            d0 = max(d0, 1.8)
        o = K.box(root, "zone_%s" % z["alan"], ((x0 + x1) / 2, (d0 + d1) / 2, zy + 0.012), (x1 - x0, d1 - d0, 0.016), m)
        if z["kat"] > 0: hide_up.append(o)
        if z["kit"] in ("low", "futon"):   # tatami kenar şeritleri (0,9 m aralık)
            n = int((x1 - x0) / 0.9)
            for k in range(1, n + 1):
                xx = x0 + k * (x1 - x0) / (n + 1) if n else x0
                o = K.box(root, "zone_%s_heri%d" % (z["alan"], k), (x0 + k * 0.9, (d0 + d1) / 2, zy + 0.021), (0.035, d1 - d0, 0.004), heri)
                if z["kat"] > 0: hide_up.append(o)
    # mobilya
    for k, m in enumerate(P["furn"]):
        if m["model"] == "stair":
            continue
        g = place_model(root, m, k)
        if m["kat"] > 0:
            hide_up.extend([g] + list(g.children_recursive))
    # ışık yuvaları (isik.csv): sarkan kâğıt armatür (konut / çay) ya da tavan paneli
    m_paper = K.mat("M_paper_lamp_glow", (1.0, 0.90, 0.70), emit=(1.0, 0.82, 0.55))
    m_panel = K.mat("M_ceiling_panel_glow", (0.98, 0.98, 0.94), emit=(0.98, 0.98, 0.94))
    m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
    m_cord = K.mat("M_rope", (0.30, 0.22, 0.15))
    rl = []
    for i, l in enumerate(P["lights"]):
        ceil = (l["kat"] + 1) * H - (0.2 if l["kat"] < nfl - 1 else 0.0)
        main = l["tur"].startswith("ana")
        if lamp == "pendant":
            hgt = 0.42 if main else 0.34
            drop = max(0.06, ceil - (l["y"] + hgt / 2))
            o = I.hang_lantern(root, mv, "lamp%d" % i, l["x"], l["d"], ceil, drop, hgt, 0.2 if main else 0.16, m_paper, m_cap, m_cord, amp=2.5, phase=i * 1.3)
        else:
            o = K.box(root, "lamp%d" % i, (l["x"], l["d"], ceil - 0.03), (1.2, 0.3, 0.05), m_panel)
            K.box(root, "lamp%d_rim" % i, (l["x"], l["d"], ceil - 0.02), (1.28, 0.38, 0.04), m_cap)
        if l["kat"] > 0:
            hide_up.append(o)
        rl.append(((l["x"], l["d"], l["y"]), 90 if main else 45, (1.0, 0.85, 0.62)))
    if extra:
        extra(root, mv, M, hide_up)
    I.bevel_static(root, 0.01)
    # görüntü: zemin katta kapıdan + arka köşeden; üst katta bir; kuş bakışı her kat
    cams = cams or [((0.0, 0.5, 1.6), (0.0, D * 0.75, 0.9), 16), ((-W / 2 + 0.8, D - 0.8, 1.7), (W / 4, D * 0.3, 0.8), 16)]
    if nfl > 1 and len(cams) < 3:
        cams = list(cams) + [((-W / 2 + 0.8, 0.8, H + 1.6), (W / 4, D * 0.7, H + 0.7), 16)]
    video = video or ((0.0, 0.6, 1.6), (-W * 0.15, D * 0.55, 1.6), (0.0, D * 0.8, 0.9), (W * 0.35, D * 0.6, 0.9), 16)
    top_sets = [hide_up] + ([[]] if nfl > 1 else [])
    I.finish_interior(root, name, W, D, H * nfl, mv if (mv.rigids or mv.cloths) else None, N, cams=cams, video=video, lights=rl,
                      top_sets=top_sets, top_z=[0.3] + ([H + 0.3] if nfl > 1 else []))
    print("CW03_MODELS", name, "imported=%s" % sorted(set(REPORT["imported"])), "placeholder=%s" % sorted(set(REPORT["placeholder"])))


def _ramp_neg(root, name, x0, x1, d_hi, d_lo, z_lo, z_hi, thick=0.3):
    """-d yönünde yükselen rampa (U merdivenin ikinci kolu): d_hi'de z_lo, d_lo'da z_hi."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(x0, d_hi, z_lo), (x1, d_hi, z_lo), (x1, d_lo, z_hi), (x0, d_lo, z_hi),
                                   (x0, d_hi, z_lo - thick), (x1, d_hi, z_lo - thick), (x1, d_lo, z_hi - thick), (x0, d_lo, z_hi - thick)]]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return K._link(o, root)


def manual(zones, furn, lights, stairs=()):
    """Oyunun mevcut yerleşimini CW03 satır biçimiyle yazmak için (oda boyutu CW03'ten farklıysa).
    zones: (kat, alan, oda, kit, x0, x1, d0, d1, kx, kd); furn: (kat, alan, model, x, d, y, yon) — ölçü modeller.csv'den;
    lights: (kat, alan, x, d, y, tur)."""
    dims = {}
    with open(os.path.join(CW, "modeller.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            dims[r["id"]] = (float(r["en"]), float(r["derinlik"]), float(r["yukseklik"]))
    Z = [dict(kat=z[0], alan=z[1], oda=z[2], kit=z[3], x0=z[4], x1=z[5], d0=z[6], d1=z[7], y=0.0, kx=z[8], kd=z[9]) for z in zones]
    F = [dict(kat=m[0], alan=m[1], model=m[2], x=m[3], d=m[4], y=m[5], yon=m[6], en=dims[m[2]][0], dep=dims[m[2]][1], h=dims[m[2]][2]) for m in furn]
    L = [dict(kat=l[0], alan=l[1], x=l[2], d=l[3], y=l[4], tur=l[5]) for l in lights]
    return dict(meta={}, zones=Z, furn=F, lights=L, stairs=list(stairs), seats=[], actors=[])
