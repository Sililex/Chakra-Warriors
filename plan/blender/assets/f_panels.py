"""CW03 mobilya: panel grubu (door window screen divider rail seal board map stone).
Ön = +Y (oda içi). door: ray (f_door_mesh) ve kanat ("leaf", kendi -colonly kutusu kanadın çocuğu) AYRI nesne;
oyun kodu yalnız "leaf"i X boyunca kaydırır. window: alt eşik z=0,9 (kök zeminde), dış yüz -Y.
Renk varyantları ayrı glb: door (M_door_v1..3), screen (M_screen_v1..3).
  blender -b --python f_panels.py -- [id ...]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def start(id_):
    K.reset()
    return K.root("f_" + id_), F.M()


def b_door():
    r, m = start("door")
    W, D, H = 1.5, 0.12, 2.45
    pv = [K.mat("M_door_v1", (0.91, 0.87, 0.76)), K.mat("M_door_v2", (0.62, 0.68, 0.74)), K.mat("M_door_v3", (0.70, 0.62, 0.48))]
    # ray: üst kızak (iki oluklu) + alt eşik rayı (zemine gömülü, 1,5 cm)
    F.B(r, "head", (0, 0, H - 0.035), (W, D, 0.07), m["wd"], 0.004)
    for y in (-0.025, 0.025):
        F.B(r, "head_groove%.3f" % y, (0, y, H - 0.0705), (W - 0.02, 0.012, 0.002), m["ct"])
    F.B(r, "sill", (0, 0, 0.0075), (W, D, 0.015), m["wd"])
    for y in (-0.025, 0.025):
        F.B(r, "sill_groove%.3f" % y, (0, y, 0.0152), (W - 0.02, 0.012, 0.0012), m["ct"])
    # kanat (ön oluk y=+0,025): çerçeve + opak panel + orta kayıt + iki yüzde gömülü kol
    LW, LH, LT = 1.38, H - 0.07 - 0.015 - 0.01, 0.035
    z0 = 0.015 + 0.004
    y = 0.025
    parts = []
    parts.append(F.B(r, "leaf_frame", (0, y, z0 + LH / 2), (LW, LT, LH), m["wm"], 0.004))
    for s in (-1, 1):
        parts.append(F.B(r, "leaf_panel%d" % s, (0, y + s * 0.0035, z0 + LH / 2 + 0.05), (LW - 0.12, LT - 0.004, LH - 0.36), pv[0]))
        parts.append(F.B(r, "leaf_rail%d" % s, (0, y + s * 0.0045, z0 + 0.95), (LW - 0.12, LT - 0.004, 0.03), m["wd"]))
        parts.append(F.B(r, "leaf_kick%d" % s, (0, y + s * 0.0035, z0 + 0.13), (LW - 0.12, LT - 0.004, 0.16), m["wd"]))
        # gömülü kol: yüzeyden taşmayan koyu oval çukur + pirinç iç halka
        px = LW / 2 - 0.09
        parts.append(K.cyl(r, "leaf_pull%d" % s, (px, y + s * (LT / 2 - 0.001), z0 + 1.0), 0.035, 0.004, m["ct"], segs=12, axis='Y'))
        parts.append(K.cyl(r, "leaf_pullr%d" % s, (px, y + s * (LT / 2 - 0.0005), z0 + 1.0), 0.026, 0.004, m["brass"], segs=12, axis='Y'))
    leaf = A.merge(r, "leaf", parts)
    c = F.colonly(r, "leaf_col", (0, y, z0 + LH / 2), (LW, LT, LH))
    c.parent = leaf
    F.fin(r, "f_door", keep=("leaf",), variants={"v2": {"M_door_v1": pv[1]}, "v3": {"M_door_v1": pv[2]}})


def b_window():
    r, m = start("window")
    W, D, H = 1.8, 0.17, 1.35
    Z0 = 0.9
    glass = K.mat("M_fglass", (0.36, 0.50, 0.56), rough=0.25)
    fz = lambda z: Z0 + z
    T = 0.07
    F.B(r, "head", (0, 0, fz(H - T / 2)), (W, D, T), m["wl"], 0.004)
    F.B(r, "sill_in", (0, 0.02, fz(0.025)), (W, D - 0.04, 0.05), m["wl"], 0.004)
    F.B(r, "sill_board", (0, D / 2 - 0.02, fz(0.04)), (W, 0.04, 0.025), m["wm"], 0.004)             # iç (+Y) denizlik
    F.B(r, "sill_out", (0, -D / 2 + 0.02, fz(0.015)), (W, 0.04, 0.03), m["wd"], 0.004)               # dış damlalık
    for s in (-1, 1):
        F.B(r, "jamb%d" % s, (s * (W / 2 - T / 2), 0, fz(H / 2)), (T, D, H - 0.1), m["wl"], 0.004)
    # iki kanat, iki ray (dış/iç), her kanatta 2x2 kayıt (köy cepheleriyle aynı ızgara)
    sw = (W - 2 * T) / 2 + 0.03
    sh = H - T - 0.05
    for i, (x, y) in enumerate(((-(W - 2 * T) / 4 - 0.015, -0.025), ((W - 2 * T) / 4 + 0.015, 0.025))):
        zc = fz(0.05 + sh / 2)
        F.B(r, "sash%d" % i, (x, y, zc), (sw, 0.04, sh), m["wd"], 0.003)
        F.B(r, "glass%d" % i, (x, y, zc), (sw - 0.08, 0.044, sh - 0.08), glass)
        F.B(r, "mv%d" % i, (x, y, zc), (0.03, 0.05, sh - 0.08), m["wd"])
        F.B(r, "mh%d" % i, (x, y, zc + 0.05), (sw - 0.08, 0.05, 0.03), m["wd"])
    F.colonly(r, "window_col", (0, 0, fz(H / 2)), (W, D, H))
    F.fin(r, "f_window")


def _xf(objs, mat):
    for o in objs:
        o.matrix_world = mat @ o.matrix_world


def b_screen():
    r, m = start("screen")
    W, D, H = 1.6, 0.22, 1.95
    pv = [K.mat("M_screen_v1", (0.90, 0.86, 0.74)), K.mat("M_screen_v2", (0.66, 0.56, 0.46)), K.mat("M_screen_v3", (0.56, 0.62, 0.66))]
    T = 0.035
    th = math.asin(0.185 / 0.811)
    Lp = 0.811
    for s in (-1, 1):
        # panel yerel: menteşeden dışa s*x (0..Lp), y=0, z 0..H
        objs = []
        X = lambda x: s * x
        objs.append(F.B(r, "st_in%d" % s, (X(0.02), 0, 0.03 + (H - 0.03) / 2), (0.04, T, H - 0.03), m["wd"], 0.003))
        objs.append(F.B(r, "st_out%d" % s, (X(Lp - 0.02), 0, 0.03 + (H - 0.03) / 2), (0.04, T, H - 0.03), m["wd"], 0.003))
        objs.append(F.B(r, "top%d" % s, (X(Lp / 2), 0, H - 0.02), (Lp, T, 0.04), m["wd"], 0.003))
        objs.append(F.B(r, "rail%d" % s, (X(Lp / 2), 0, 0.36), (Lp - 0.08, T, 0.03), m["wd"]))
        objs.append(F.B(r, "kick%d" % s, (X(Lp / 2), 0, 0.21), (Lp - 0.08, T - 0.01, 0.27), m["wm"]))
        objs.append(F.B(r, "panel%d" % s, (X(Lp / 2), 0, (0.375 + H - 0.04) / 2), (Lp - 0.08, T - 0.008, H - 0.04 - 0.375), pv[0]))
        for k, xx in enumerate((0.06, Lp - 0.06)):
            objs.append(F.B(r, "foot%d_%d" % (s, k), (X(xx), 0, 0.0225), (0.07, 0.034, 0.03), m["wd"]))
            objs.append(F.B(r, "foot_ct%d_%d" % (s, k), (X(xx), 0, 0.0075), (0.068, 0.032, 0.015), m["ct"]))
        # menteşe -Y kenarında; iki kanat +Y'ye doğru açılı (V, iç yüz +Y)
        _xf(objs, Matrix.Translation((0, -D / 2 + T / 2, 0)) @ Matrix.Rotation(s * th, 4, 'Z'))
    for s in (-1, 1):
        K.cyl(r, "hinge%d" % s, (0, -D / 2 + T / 2, 0.5 if s < 0 else 1.5), 0.012, 0.08, m["brass"], segs=8)
    F.colonly(r, "screen_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_screen", variants={"v2": {"M_screen_v1": pv[1]}, "v3": {"M_screen_v1": pv[2]}})


def b_divider():
    r, m = start("divider")
    W, D, H = 2.2, 0.16, 1.6
    pap = K.mat("M_fpaper_translucent", (0.95, 0.92, 0.84), rough=0.95)
    pap.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.72
    pap.surface_render_method = 'BLENDED'
    pap.use_backface_culling = False
    for s in (-1, 1):
        F.B(r, "foot%d" % s, (s * (W / 2 - 0.04), 0, 0.015 + 0.0225), (0.08, D, 0.045), m["wl"], 0.015)
        F.B(r, "foot_ct%d" % s, (s * (W / 2 - 0.05), 0, 0.0075), (0.08, D - 0.02, 0.015), m["ct"])
        F.B(r, "post%d" % s, (s * (W / 2 - 0.05), 0, (0.06 + H) / 2), (0.06, 0.06, H - 0.06), m["wl"], 0.018)
    F.B(r, "top", (0, 0, H - 0.03), (W - 0.04, 0.06, 0.06), m["wl"], 0.018)
    F.B(r, "bottom", (0, 0, 0.2), (W - 0.1, 0.05, 0.05), m["wl"], 0.012)
    F.B(r, "paper", (0, 0, (0.225 + H - 0.06) / 2), (W - 0.16, 0.004, H - 0.06 - 0.225), pap)
    # kumiko kafes (paper'ın iki yüzünde ince çıtalar)
    iw = W - 0.16
    for k in range(1, 6):
        F.B(r, "kv%d" % k, (-iw / 2 + k * iw / 6, 0, (0.225 + H - 0.06) / 2), (0.018, 0.024, H - 0.06 - 0.225), m["wm"])
    for k in range(1, 5):
        F.B(r, "kh%d" % k, (0, 0, 0.225 + k * (H - 0.285) / 5), (iw, 0.024, 0.018), m["wm"])
    F.colonly(r, "divider_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_divider")


def b_rail():
    r, m = start("rail")
    W, D, H = 1.9, 0.18, 1.1
    F.B(r, "base", (0, 0, 0.0075 + 0.0225), (W, D, 0.045), m["wd"], 0.004)
    F.B(r, "base_ct", (0, 0, 0.0075), (W - 0.01, D - 0.01, 0.015), m["ct"])
    for x in (-(W / 2 - 0.045), 0.0, W / 2 - 0.045):
        F.B(r, "post%.2f" % x, (x, 0, 0.06 + (H - 0.06 - 0.06) / 2), (0.08, 0.08, H - 0.12), m["wm"], 0.005)
    F.B(r, "handrail", (0, 0, H - 0.035), (W - 0.04, 0.10, 0.05), m["wl"], 0.012)
    for s in (-1, 1):   # kapalı uç başlıkları
        F.B(r, "cap%d" % s, (s * (W / 2 - 0.03), 0, H - 0.03), (0.06, 0.12, 0.06), m["wd"], 0.01)
    F.B(r, "midrail", (0, 0, 0.12), (W - 0.1, 0.05, 0.04), m["wm"])
    for k in range(12):
        x = -0.84 + k * (1.68 / 11)
        if abs(x) < 0.06:
            continue
        F.B(r, "bal%d" % k, (x, 0, (0.14 + H - 0.06) / 2), (0.025, 0.025, H - 0.06 - 0.14), m["wm"])
    F.colonly(r, "rail_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_rail")


def b_seal():
    r, m = start("seal")
    W, D, H = 1.75, 0.24, 1.8
    for s in (-1, 1):
        F.B(r, "foot%d" % s, (s * 0.7, 0, 0.015 + 0.03), (0.12, D, 0.06), m["wd"], 0.006)
        F.B(r, "foot_ct%d" % s, (s * 0.7, 0, 0.0075), (0.12, D - 0.02, 0.015), m["ct"])
    PZ0 = 0.06
    F.B(r, "panel", (0, 0, (PZ0 + H) / 2), (W, 0.06, H - PZ0), m["wm"], 0.008)
    F.B(r, "face", (0, 0.031, (PZ0 + H) / 2), (W - 0.1, 0.004, H - PZ0 - 0.1), m["wl"])
    # oyma katmanı (+Y yüzü): çerçeve bandı + halka + 45° kare + dört kol + sekiz nokta (özgün geometrik arma)
    cz = (PZ0 + H) / 2
    yy = 0.036
    for s in (-1, 1):
        F.B(r, "band_v%d" % s, (s * (W / 2 - 0.11), yy, cz), (0.03, 0.012, H - PZ0 - 0.18), m["wd"])
        F.B(r, "band_h%d" % s, (0, yy, cz + s * ((H - PZ0) / 2 - 0.09)), (W - 0.19, 0.012, 0.03), m["wd"])
    ring = A.lathe(r, "ring", [(0.42, 0.0), (0.50, 0.0), (0.50, 0.014), (0.42, 0.014)], m["wd"], segs=32, smooth=False)
    ring.rotation_euler = (-math.pi / 2, 0, 0); ring.location = (0, yy - 0.006, cz)
    F.B(r, "diamond", (0, yy, cz), (0.42, 0.012, 0.42), m["wd"], rot=(0, math.pi / 4, 0))
    F.B(r, "diamond_in", (0, yy + 0.004, cz), (0.30, 0.012, 0.30), m["wl"], rot=(0, math.pi / 4, 0))
    for k in range(4):
        a = k * math.pi / 2
        F.B(r, "arm%d" % k, (math.cos(a) * 0.62, yy, cz + math.sin(a) * 0.62), (0.18 if k % 2 == 0 else 0.03, 0.012, 0.03 if k % 2 == 0 else 0.18), m["wd"])
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        K.cyl(r, "dot%d" % k, (math.cos(a) * 0.46, yy + 0.002, cz + math.sin(a) * 0.46), 0.025, 0.012, m["wl"], segs=8, axis='Y')
    F.colonly(r, "seal_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_seal")


def b_board():
    r, m = start("board")
    W, D, H = 1.9, 0.22, 1.4
    for s in (-1, 1):
        F.leg(r, "leg%d" % s, s * (W / 2 - 0.04), 0, 0.07, 0.07, H - 0.06, m["wd"], m["ct"])
        F.B(r, "foot%d" % s, (s * (W / 2 - 0.04), 0, 0.03), (0.08, D, 0.04), m["wd"], 0.006)
    F.B(r, "cap", (0, 0, H - 0.03), (W, D, 0.06), m["wd"], 0.008)               # üst saçak başlık
    F.B(r, "board", (0, 0, 0.88), (W - 0.15, 0.03, 0.88), m["wm"])
    F.B(r, "frame_t", (0, 0.017, 1.32), (W - 0.15, 0.012, 0.03), m["wd"])
    F.B(r, "frame_b", (0, 0.017, 0.44), (W - 0.15, 0.012, 0.03), m["wd"])
    rnd = random.Random(3)
    # sol üst köşede üst üste kâğıtlar + dağınık birkaç tane (yazı yok, düz ton)
    spots = [(-0.6, 1.08), (-0.52, 1.12), (-0.66, 1.0), (-0.45, 1.02), (-0.58, 0.94), (0.15, 1.0), (0.55, 0.78), (0.3, 0.68)]
    for i, (x, z) in enumerate(spots):
        w, h = rnd.uniform(0.18, 0.26), rnd.uniform(0.22, 0.32)
        F.B(r, "paper%d" % i, (x, 0.018 + i * 0.0012, z), (w, 0.002, h), [m["paper"], m["linen"], m["paper"], m["white"]][i % 4], rot=(0, rnd.uniform(-0.12, 0.12), 0))
        K.cyl(r, "pin%d" % i, (x, 0.021 + i * 0.0012, z + h / 2 - 0.03), 0.008, 0.006, m["red"], segs=6, axis='Y')
    F.colonly(r, "board_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_board")


def b_map():
    r, m = start("map")
    W, D, H = 1.8, 0.25, 1.42
    sea = K.mat("M_fmap_sea", (0.64, 0.75, 0.76))
    land = K.mat("M_fmap_land", (0.82, 0.76, 0.58))
    ridge = K.mat("M_fmap_ridge", (0.58, 0.54, 0.40))
    for s in (-1, 1):
        F.leg(r, "leg%d" % s, s * (W / 2 - 0.035), 0, 0.06, 0.06, H, m["wd"], m["ct"])
        F.B(r, "foot%d" % s, (s * (W / 2 - 0.035), 0, 0.025), (0.07, D, 0.035), m["wd"], 0.006)
    F.B(r, "frame", (0, 0, 0.9), (W - 0.12, 0.035, 1.0), m["wd"], 0.004)
    F.B(r, "sea", (0, 0.016, 0.9), (W - 0.2, 0.006, 0.92), sea)
    # CW02 kıyı taslağı (genel kıta + körfez + ada); yer adı yok
    coast = [(-0.80, 0.46), (-0.80, 1.34), (0.10, 1.34), (0.22, 1.22), (0.12, 1.08), (0.26, 0.98), (0.42, 1.02),
             (0.38, 0.86), (0.18, 0.80), (0.06, 0.66), (-0.10, 0.62), (-0.18, 0.50), (-0.30, 0.46)]
    F.prism_xz(r, "land", coast, 0.019, 0.023, land)
    F.prism_xz(r, "isle", [(0.52, 0.62), (0.64, 0.66), (0.70, 0.58), (0.60, 0.52)], 0.019, 0.023, land)
    F.prism_xz(r, "ridge", [(-0.62, 1.20), (-0.30, 1.16), (-0.12, 1.00), (-0.20, 0.96), (-0.40, 1.08), (-0.66, 1.12)], 0.023, 0.026, ridge)
    for i, (x, z) in enumerate(((-0.45, 0.82), (0.0, 1.16), (-0.6, 0.6), (0.6, 0.6))):
        K.cyl(r, "pin%d" % i, (x, 0.028, z), 0.012, 0.01, m["red"] if i < 3 else m["indigo"], segs=6, axis='Y')
    F.colonly(r, "map_col", (0, 0, H / 2), (W, D, H))
    F.fin(r, "f_map")


def b_stone():
    r, m = start("stone")
    W, D, H = 1.35, 0.63, 0.8
    x0, x1 = -W / 2, W / 2
    # taş çekirdek: sol uç düz, sağ uç kırık (önden bakışta kırık profil)
    prof = [(x0, 0.0), (x1, 0.0), (x1, 0.22), (x1 - 0.06, 0.34), (x1 - 0.02, 0.44), (x1 - 0.12, 0.52), (x1 - 0.2, 0.50),
            (x1 - 0.26, 0.62), (x1 - 0.36, 0.66), (x1 - 0.42, 0.80), (x0, 0.80)]
    F.prism_xz(r, "core", prof, -D / 2 + 0.02, D / 2 - 0.02, m["stone"])
    # sıva: ön (+Y), arka ve sol yüzlerde; ön yüzde sağ tarafta kopuk (taş görünüyor)
    plaster = [(x0, 0.06), (x1 - 0.55, 0.06), (x1 - 0.48, 0.16), (x1 - 0.58, 0.30), (x1 - 0.50, 0.44), (x1 - 0.62, 0.58),
               (x1 - 0.52, 0.70), (x1 - 0.46, 0.78), (x0, 0.78)]
    F.prism_xz(r, "plaster_f", plaster, D / 2 - 0.02, D / 2, m["plaster"])
    back = [(x0, 0.06), (x1 - 0.04, 0.06), (x1 - 0.04, 0.2), (x1 - 0.1, 0.34), (x1 - 0.06, 0.42), (x1 - 0.2, 0.48),
            (x1 - 0.3, 0.6), (x1 - 0.44, 0.78), (x0, 0.78)]
    F.prism_xz(r, "plaster_b", back, -D / 2, -D / 2 + 0.02, m["plaster"])
    F.B(r, "plaster_l", (x0 + 0.01, 0, 0.42), (0.02, D, 0.72), m["plaster"])
    F.B(r, "plinth", (0, 0, 0.03), (W, D, 0.06), m["stone_d"], 0.008)            # koyu taş taban + temas
    # açıkta kalan taşta derzler
    for i, (x, z, w) in enumerate(((x1 - 0.25, 0.30, 0.36), (x1 - 0.30, 0.52, 0.22))):
        F.B(r, "joint%d" % i, (x, D / 2 - 0.018, z), (w, 0.004, 0.012), m["stone_d"])
    F.B(r, "jointv", (x1 - 0.32, D / 2 - 0.018, 0.2), (0.012, 0.004, 0.2), m["stone_d"])
    # dökülmüş sıva / taş parçaları (yerde, kırık tarafta)
    for i, (x, y, s) in enumerate(((x1 - 0.1, D / 2 - 0.08, 0.07), (x1 - 0.22, D / 2 - 0.04, 0.05), (x1 - 0.05, D / 2 - 0.18, 0.06))):
        F.B(r, "chunk%d" % i, (x, y, 0.06 + s / 2), (s * 1.3, s, s), [m["stone"], m["plaster"], m["stone_d"]][i], 0.01, rot=(0.2, 0.1, 0.5 * i))
    F.colonly(r, "stone_hi", ((x0 + x1 - 0.36) / 2, 0, 0.4), (W - 0.36, D, 0.8))
    F.colonly(r, "stone_lo", (x1 - 0.18, 0, 0.25), (0.36, D, 0.5))
    F.fin(r, "f_stone")


F.run({"door": b_door, "window": b_window, "screen": b_screen, "divider": b_divider, "rail": b_rail,
       "seal": b_seal, "board": b_board, "map": b_map, "stone": b_stone}, argv)
