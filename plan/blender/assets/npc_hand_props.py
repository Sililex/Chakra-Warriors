"""CW05 NPC elde / sırtta taşınan iş aletleri (A grubu). Her eşya ayrı glb: _tmp/assets/glb/npc_<ad>.glb.

Kullanım:  blender -b --python npc_hand_props.py -- [ad ad ...]     (ad verilmezse hepsi)

Kurallar (_npc_kit.py başı): kişi +Y'ye bakar, sağ el +X; eşya TAŞIMA duruşunda; glb kökü = ana tutma noktası
(grip_R, sol elde taşınanlarda grip_L, sırt / kalça eşyasında anchor_back / anchor_hip). Tutma boşu: yerel +Z sap ekseni,
yerel +Y avuç içi. Çarpışma yok. ≤600 üçgen. Asılı / esnek parça: tek aksiyon "<asset>_loop" (240 kare, 60 FPS).
Biçimler gerçek Japon köy aletlerinden (hōki, chiritori, seoi-kago, biku, tamo-ami, te-oke, hishaku, chōchin, kama,
nigiri-basami, kanazuchi, toishi, tenbin, kusuri-bako, matsuba-zue, dobin, donburi); kaynak sahneler refs/npc_items.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _npc_kit as NK
from _npc_kit import K, A, Vector, Matrix
import bpy

B = {}


def item(fn):
    B["npc_" + fn.__name__] = fn
    return fn


def done(root, name, main, rig=None, **meta):
    """Kökü ana tutma noktasına taşı (main = boş adı), döngü denetimi, aktar."""
    e = bpy.data.objects[main]
    loc = e.matrix_world.translation.copy()
    for c in list(root.children):
        c.location -= loc
    bpy.context.view_layer.update()
    if rig is not None:
        NK.loop_check(root)
    NK.export(root, name, main=main, origin_was=[round(v, 3) for v in loc], **meta)


def blob(parent, name, c, r, mat, scale=(1, 1, 1), segs=6, rings=4):
    """Alçak çokgen yuvarlak (sebze, meyve, düğüm)."""
    prof = [(0, -r)]
    for i in range(1, rings):
        a = -math.pi / 2 + math.pi * i / rings
        prof.append((r * math.cos(a), r * math.sin(a)))
    prof.append((0, r))
    o = NK.lathe(parent, name, prof, mat, segs=segs, center=(0, 0, 0))
    o.scale = scale
    o.location = c
    return o


def sway(ax, az, kx=1, kz=1, p=0.0):
    return lambda ph: (math.radians(ax) * math.sin(kx * ph + p), 0.0, math.radians(az) * math.sin(kz * ph + p + 1.1))


# ====================================================================== süpürme (sweep: Konoha / Ame / Shimo)
@item
def broom():
    """Hōki: bambu sap (3 boğum) + saman demeti (iki ip bağı + ortada dikiş bandı), tepede asma ipi.
    Sağ elle japon süpürme tutuşu: sol el sapın ucunda (grip_L), sağ el ortada (grip_R). Boy 1,32 m."""
    n = "npc_broom"; r = NK.new(n); m = NK.P()
    NK.loft(r, "head", [NK.ell((0, 0, 0), 0.165, 0.035, 10, jag=0.03), NK.ell((0, 0, 0.17), 0.125, 0.045, 10),
                        NK.ell((0, 0, 0.32), 0.055, 0.036, 10), NK.ell((0, 0, 0.40), 0.03, 0.028, 10)], m["straw"])
    NK.loft(r, "tie_mid", [NK.ell((0, 0, 0.165), 0.13, 0.05, 10), NK.ell((0, 0, 0.19), 0.122, 0.049, 10)], m["cord"], cap0=False, cap1=False)
    NK.loft(r, "tie_top", [NK.ell((0, 0, 0.30), 0.064, 0.042, 8), NK.ell((0, 0, 0.345), 0.052, 0.04, 8)], m["cord"], cap0=False, cap1=False)
    NK.rod(r, "shaft", (0, 0, 0.36), (0, 0, 1.32), 0.015, m["bamboo"], segs=6, r1=0.013)
    for i, z in enumerate((0.62, 0.92, 1.18)):
        NK.rod(r, "node%d" % i, (0, 0, z - 0.006), (0, 0, z + 0.006), 0.0175, m["bamboo_d"], segs=6)
    NK.tube(r, "hang", [(0, 0, 1.30), (0.015, 0, 1.34), (0.0, 0, 1.38), (-0.015, 0, 1.34), (0, 0, 1.30)], 0.003, m["cord"], 3)
    NK.grip(r, "grip_R", (0, 0, 0.80), (0, 0, 1), (-1, 0, 0))
    NK.grip(r, "grip_L", (0, 0, 1.22), (0, 0, 1), (1, 0, 0))
    done(r, n, "grip_R", role="sweep (Konoha / Ame / Shimo eşik süpürme)")


@item
def dustpan():
    """Chiritori: ince sac kürek (taban + arka duvar + üçgen yan duvarlar, ön ağız yere sıfır) + arkadan çıkan ahşap sap."""
    n = "npc_dustpan"; r = NK.new(n); m = NK.P()
    W, D, H = 0.26, 0.24, 0.09
    K.box(r, "base", (0, 0, 0.003), (W, D, 0.006), m["tin"])
    K.box(r, "back", (0, -D / 2, H / 2), (W, 0.008, H), m["tin"])
    for s in (-1, 1):
        K.side_prism(r, "side%d" % s, [(-D / 2, 0), (D / 2, 0), (-D / 2, H)], s * W / 2 - 0.004, s * W / 2 + 0.004, m["tin"])
    K.box(r, "lip", (0, D / 2 - 0.01, 0.004), (W, 0.02, 0.004), m["iron"])
    NK.rod(r, "handle", (0, -D / 2, 0.06), (0, -D / 2 - 0.17, 0.20), 0.013, m["wood"], segs=6)
    NK.rod(r, "ferrule", (0, -D / 2 - 0.005, 0.064), (0, -D / 2 - 0.035, 0.088), 0.017, m["iron"], segs=6)
    hd = (Vector((0, -0.17, 0.14))).normalized()
    NK.grip(r, "grip_R", Vector((0, -D / 2, 0.06)) + hd * 0.15, hd, (-1, 0, 0))
    done(r, n, "grip_R", role="sweep (süpürgeyle birlikte)")


# ====================================================================== sepet taşıma (basket: Suna / Iwa / Taki / Tani)
@item
def backbasket():
    """Seoi-kago: bambu örgü sırt sepeti (altı dar, 4 köşe bambu ayak dibe iner, iki koyu örgü bandı), iki halat
    omuz askısı (sepet ağzından omuza, göğüsten koltuk altına, sepet dibine), ağzı bez örtülü; örtünün arka sarkan
    ucu yürürken sallanır. Kök = anchor_back (sırtın sepete değdiği nokta). Eller askıda (grip_R / grip_L)."""
    n = "npc_backbasket"; r = NK.new(n); m = NK.P()
    cy = -0.33
    rings = [NK.ell((0, cy, 0.80), 0.14, 0.11, 10), NK.ell((0, cy, 0.83), 0.155, 0.12, 10),
             NK.ell((0, cy, 1.02), 0.185, 0.145, 10), NK.ell((0, cy, 1.06), 0.19, 0.148, 10),
             NK.ell((0, cy, 1.33), 0.215, 0.168, 10), NK.ell((0, cy, 1.38), 0.222, 0.172, 10)]
    NK.loft(r, "body", rings, None, mats=[m["bamboo"], m["bamboo_d"]], ring_mats=[1, 0, 1, 0, 1], cap1=False)
    c45 = math.cos(math.pi / 4) * 1.05
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):   # 4 köşe çıtası: gövdenin dış yüzüne yaslı, dipte 4 cm ayak
        NK.rod(r, "leg%d%d" % (sx, sy), (sx * 0.14 * c45, cy + sy * 0.11 * c45, 0.76), (sx * 0.222 * c45, cy + sy * 0.172 * c45, 1.40), 0.009, m["bamboo_d"], segs=4)
    # örtü: ağzın üstünde kubbe bez (ip bağlı)
    NK.loft(r, "cover", [NK.ell((0, cy, 1.37), 0.232, 0.180, 10), NK.ell((0, cy, 1.43), 0.20, 0.15, 10),
                         NK.ell((0, cy, 1.46), 0.11, 0.08, 10)], m["indigo"], cap0=False)
    NK.loft(r, "cover_tie", [NK.ell((0, cy, 1.35), 0.228, 0.177, 10), NK.ell((0, cy, 1.375), 0.228, 0.177, 10)], m["rope"], cap0=False, cap1=False)
    # askılar
    for s in (1, -1):
        NK.tube(r, "strap%d" % s, [(s * 0.12, -0.17, 1.38), (s * 0.13, -0.08, 1.47), (s * 0.15, 0.04, 1.46),
                                   (s * 0.15, 0.12, 1.30), (s * 0.17, 0.10, 1.14), (s * 0.18, 0.0, 1.05),
                                   (s * 0.13, -0.16, 0.92)], 0.012, m["rope"], 4)
    # arkadan sarkan örtü ucu: 2 kemikli zincir
    flap = A.cloth(r, "flap", 0.20, 0.24, 2, 3, [m["indigo"]], thick=0.006, origin=(0, cy - 0.176, 1.40))
    NK.grip(r, "anchor_back", (0, -0.15, 1.15), (0, 0, 1), (0, 1, 0))
    NK.grip(r, "grip_R", (0.15, 0.125, 1.28), (0, -0.1, -1), (0, -1, 0))
    NK.grip(r, "grip_L", (-0.15, 0.125, 1.28), (0, -0.1, -1), (0, -1, 0))
    rig = A.Rig(r, n)
    top = Vector((0, cy - 0.176, 1.40))
    rig.bone("flap0", top, top + Vector((0, 0, -0.12)))
    rig.bone("flap1", top + Vector((0, 0, -0.12)), top + Vector((0, 0, -0.24)), "flap0")
    rig.done()
    rig.bind_weights(flap, lambda p: {"flap0": max(0.0, min(1.0, 1 - (top.z - p.z) / 0.24)) ** 1.0,
                                      "flap1": max(0.0, min(1.0, (top.z - p.z) / 0.24))})
    rig.animate(NK.N, lambda f, ph: {"flap0": (math.radians(-6 - 5 * math.sin(2 * ph)), 0, math.radians(3) * math.sin(ph)),
                                     "flap1": (math.radians(-6 * math.sin(2 * ph - 0.9)), 0, math.radians(5) * math.sin(ph - 0.8))})
    done(r, n, "anchor_back", rig, role="basket / harvest / supply (sırt taşıma)")


@item
def handbasket():
    """Te-kago: yuvarlak hasır el sepeti, kalın ağız bandı, öne-arkaya kemerli sap (sap uçları gövde bandına geçer),
    içinde patlıcan, hurma ve yapraklı daikon. Yan tarafta elde sallanarak taşınır."""
    n = "npc_handbasket"; r = NK.new(n); m = NK.P()
    NK.lathe(r, "body", [(0.0, 0.0), (0.11, 0.0), (0.13, 0.02), (0.16, 0.15), (0.168, 0.18)], m["straw"], segs=10, cap=False)
    NK.lathe(r, "fill", [(0.0, 0.13), (0.155, 0.13)], m["straw_d"], segs=10, cap=False)   # sepet içi: ürünler yarı yüksekliğe kadar
    NK.loft(r, "rim", [NK.ell((0, 0, 0.165), 0.172, 0.172, 10), NK.ell((0, 0, 0.19), 0.172, 0.172, 10)], m["straw_d"], cap0=False, cap1=False)
    NK.loft(r, "band", [NK.ell((0, 0, 0.06), 0.143, 0.143, 10), NK.ell((0, 0, 0.08), 0.149, 0.149, 10)], m["straw_d"], cap0=False, cap1=False)
    NK.tube(r, "handle", NK.arc((0, 0, 0.17), 0.17, 0, 180, 7, 'YZ'), 0.011, m["bamboo_d"], 4)
    blob(r, "egg1", (0.05, 0.04, 0.16), 0.04, m["veg_p"], (1, 2.0, 1))
    blob(r, "egg2", (-0.06, 0.02, 0.155), 0.038, m["veg_p"], (2.0, 1, 1))
    blob(r, "kaki", (0.02, -0.07, 0.165), 0.04, m["veg_o"], (1, 1, 0.8))
    NK.rod(r, "daikon", (-0.08, -0.10, 0.15), (-0.04, 0.12, 0.21), 0.028, m["veg_w"], segs=6, r1=0.018)
    for k, (dx, dy, dz) in enumerate(((0.2, 0.7, 0.6), (-0.4, 0.6, 0.6), (0.0, 0.5, 0.9))):
        NK.leaf_blade(r, "dleaf%d" % k, (-0.04, 0.12, 0.21), (dx, dy, dz), 0.17, 0.06, m["leaf"] if k % 2 == 0 else m["leaf_d"], twist=0.6)
    NK.grip(r, "grip_R", (0, 0, 0.34), (0, 1, 0), (-1, 0, 0))
    done(r, n, "grip_R", role="basket / harvest / plant (elde)")


# ====================================================================== balık (fish: Kiri / Nami)
@item
def fish_creel():
    """Biku: dar boyunlu bambu balık sepeti, iki koyu örgü bandı, boyundan çıkan iki balık kuyruğu, iki uçtan ağza
    bağlı taşıma ipi. Elde ipinden ya da bele bağlı taşınır (anchor_hip: bel ipine değen arka yüz)."""
    n = "npc_fish_creel"; r = NK.new(n); m = NK.P()
    prof = [(0.0, 0.0), (0.07, 0.0), (0.105, 0.035), (0.12, 0.13), (0.095, 0.215), (0.05, 0.255), (0.056, 0.285)]
    NK.lathe(r, "body", prof, m["bamboo"], segs=8, cap=True)
    NK.loft(r, "band1", [NK.ell((0, 0, 0.07), 0.113, 0.113, 8), NK.ell((0, 0, 0.09), 0.117, 0.117, 8)], m["bamboo_d"], cap0=False, cap1=False)
    NK.loft(r, "band2", [NK.ell((0, 0, 0.262), 0.058, 0.058, 8), NK.ell((0, 0, 0.29), 0.062, 0.062, 8)], m["bamboo_d"], cap0=False, cap1=False)
    for i, (x, a) in enumerate(((0.012, 0.4), (-0.018, -0.5))):
        NK.leaf_blade(r, "tail%d" % i, (x, 0, 0.27), (a, 0.0, 1.0), 0.09, 0.07, m["fish_d"])
    NK.tube(r, "cord", [(0.055, 0, 0.27), (0.07, 0, 0.36), (0.03, 0, 0.42), (0, 0, 0.43), (-0.03, 0, 0.42), (-0.07, 0, 0.36), (-0.055, 0, 0.27)], 0.004, m["rope"], 3)
    NK.grip(r, "grip_R", (0, 0, 0.42), (0, 1, 0), (-1, 0, 0))
    NK.grip(r, "anchor_hip", (0, -0.12, 0.15), (0, 0, 1), (0, 1, 0))
    done(r, n, "grip_R", role="fish (Kiri / Nami)")


@item
def fishing_rod():
    """Bambu olta (3 boğumlu, sivrilen, 2,7 m) + iple sarılı kabza; uçtan sarkan misina, kırmızı-beyaz şamandıra (uki),
    kurşun, iğne. Tutuş: oyunun olta duruşu (dip kalçada, ileri-yukarı ~35°); sağ el dipte, sol el önde.
    Misina + şamandıra + iğne uçta asılı, sallanır (oyun misinayı suya kadar kendisi uzatıyorsa bu parça gizlenir)."""
    n = "npc_fishing_rod"; r = NK.new(n); m = NK.P()
    b = Vector((0.10, 0.10, 0.90)); d = Vector((0, math.cos(math.radians(35)), math.sin(math.radians(35))))
    L = 2.7
    rads = [(0.0, 0.019), (0.9, 0.013), (1.8, 0.008), (L, 0.003)]
    for i in range(3):
        NK.rod(r, "seg%d" % i, b + d * rads[i][0], b + d * rads[i + 1][0], rads[i][1], m["bamboo"], segs=6, r1=rads[i + 1][1] * 1.05)
        NK.rod(r, "joint%d" % i, b + d * (rads[i + 1][0] - 0.015), b + d * (rads[i + 1][0] + 0.015), rads[i + 1][1] * 1.35, m["bamboo_d"], segs=6)
    NK.rod(r, "wrap", b - d * 0.01, b + d * 0.42, 0.022, m["cord"], segs=6)
    tip = b + d * L
    ln_bot = tip + Vector((0, 0, -1.15))
    line = [NK.rod(r, "line", tip, ln_bot, 0.0018, m["white"], segs=3)]
    line.append(NK.lathe(r, "uki", [(0, -0.05), (0.012, -0.02), (0.014, 0.0), (0.012, 0.02), (0, 0.05)], m["crimson"], segs=6, center=ln_bot + Vector((0, 0, 0.05))))
    line.append(NK.rod(r, "uki_top", ln_bot + Vector((0, 0, 0.07)), ln_bot + Vector((0, 0, 0.11)), 0.003, m["white"], segs=4))
    line.append(NK.rod(r, "line2", ln_bot, ln_bot + Vector((0, 0, -0.30)), 0.0015, m["white"], segs=3))
    sk = ln_bot + Vector((0, 0, -0.18))
    line.append(NK.lathe(r, "sinker", [(0, -0.01), (0.006, 0), (0, 0.01)], m["iron"], segs=6, center=sk))
    hk = ln_bot + Vector((0, 0, -0.30))
    line.append(NK.tube(r, "hook", [hk, hk + Vector((0, 0, -0.025)), hk + Vector((0.008, 0, -0.033)), hk + Vector((0.014, 0, -0.022))], 0.0015, m["steel"], 3))
    NK.grip(r, "grip_R", b + d * 0.08, d, (-1, 0, 0))
    NK.grip(r, "grip_L", b + d * 0.40, d, (1, 0, 0))
    NK.grip(r, "rod_tip", tip, (0, 0, -1), (0, 1, 0))
    rig = NK.swing_rig(r, n, [dict(bone="line", pivot=tip, tail=(0, 0, -0.3), objs=line,
                                   fn=lambda ph: (math.radians(5) * math.sin(ph) + math.radians(1.5) * math.sin(3 * ph), 0,
                                                  math.radians(4) * math.sin(2 * ph + 0.6)))])
    done(r, n, "grip_R", rig, role="fish (gerçek su kenarı varsa)")


@item
def scoop_net():
    """Tamo-ami: ahşap sap (1,1 m) + bambu çember (r 0,2) + gözleri açık ip ağ torba (6 uzun ip, 2 halka, dip düğümü).
    Ağ torba çemberden sarkar ve sallanır. Sap dik taşınır, çember üstte."""
    n = "npc_scoop_net"; r = NK.new(n); m = NK.P()
    H = 1.15; R = 0.2
    NK.rod(r, "handle", (0, 0, 0), (0, 0, H), 0.016, m["wood"], segs=6, r1=0.014)
    c = Vector((R + 0.01, 0, H + 0.01))   # çember sapın dış yanında (+X), göğsün önünde değil
    hoop = [(c.x + R * math.cos(2 * math.pi * k / 12), c.y + R * math.sin(2 * math.pi * k / 12), c.z) for k in range(13)]
    NK.tube(r, "hoop", hoop, 0.008, m["bamboo_d"], 4)
    NK.rod(r, "lash", (0, 0, H - 0.08), (0, 0, H + 0.01), 0.02, m["cord"], segs=6)
    net = []
    bot = c + Vector((0, 0, -0.36))
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        p0 = c + Vector((R * math.cos(a), R * math.sin(a), 0))
        p1 = c + Vector((R * 0.72 * math.cos(a), R * 0.72 * math.sin(a), -0.15))
        p2 = c + Vector((R * 0.35 * math.cos(a), R * 0.35 * math.sin(a), -0.29))
        net.append(NK.tube(r, "mer%d" % k, [p0, p1, p2, bot], 0.0025, m["white"], 3))
    for j, (rr, dz) in enumerate(((0.72, -0.15), (0.35, -0.29))):
        pts = [c + Vector((R * rr * math.cos(2 * math.pi * k / 10), R * rr * math.sin(2 * math.pi * k / 10), dz)) for k in range(11)]
        net.append(NK.tube(r, "ring%d" % j, pts, 0.0025, m["white"], 3))
    net.append(blob(r, "knot", bot, 0.01, m["white"], segs=4, rings=2))
    NK.grip(r, "grip_R", (0, 0, 0.55), (0, 0, 1), (-1, 0, 0))
    rig = NK.swing_rig(r, n, [dict(bone="net", pivot=c, tail=(0, 0, -0.3), objs=net, fn=sway(5, 4, 1, 2))])
    done(r, n, "grip_R", rig, role="fish (ağ toplama, Kiri / Nami)")


# ====================================================================== erzak (supply: Kumo / Yu)
@item
def supply_crate():
    """Erzak sandığı: çıtalı ahşap kasa (köşe dikmeleri, üst kuşak), iki yanda halat tutamak, kapağın üstünde
    çaprazlama bağlı halat. İki elle önde taşınır (eller yan tutamaklarda)."""
    n = "npc_supply_crate"; r = NK.new(n); m = NK.P()
    W, D, H = 0.48, 0.34, 0.30
    K.box(r, "body", (0, 0, H / 2), (W, D, H), m["wood_l"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(r, "post%d%d" % (sx, sy), (sx * (W / 2 - 0.012), sy * (D / 2 - 0.012), H / 2), (0.03, 0.03, H + 0.004), m["wood"])
    K.box(r, "belt", (0, 0, H * 0.55), (W + 0.012, D + 0.012, 0.04), m["wood"])
    K.box(r, "lid", (0, 0, H + 0.01), (W + 0.01, D + 0.01, 0.02), m["wood"])
    NK.tube(r, "tieX", [(-W / 2 - 0.004, 0, H * 0.6), (-W / 2 - 0.004, 0, H + 0.024), (W / 2 + 0.004, 0, H + 0.024), (W / 2 + 0.004, 0, H * 0.6)], 0.006, m["rope"], 3)
    NK.tube(r, "tieY", [(0, -D / 2 - 0.004, H * 0.6), (0, -D / 2 - 0.004, H + 0.026), (0, D / 2 + 0.004, H + 0.026), (0, D / 2 + 0.004, H * 0.6)], 0.006, m["rope"], 3)
    for s in (-1, 1):
        NK.tube(r, "handle%d" % s, [(s * W / 2, -0.08, 0.24), (s * (W / 2 + 0.035), -0.07, 0.215), (s * (W / 2 + 0.045), 0, 0.205),
                                     (s * (W / 2 + 0.035), 0.07, 0.215), (s * W / 2, 0.08, 0.24)], 0.009, m["rope"], 4)
        NK.grip(r, "grip_R" if s > 0 else "grip_L", (s * (W / 2 + 0.04), 0, 0.21), (0, 1, 0), (-s, 0, 0))
    done(r, n, "grip_R", role="supply (Kumo halatçı istasyonu, kasa)")


@item
def towel_tray():
    """Katlı havlu tablası (Yu hamamı): alçak kenarlı ahşap tabla, içinde 4 katlı havlu (beyaz, bej, iki çizgili lacivert).
    İki elle önde taşınır."""
    n = "npc_towel_tray"; r = NK.new(n); m = NK.P()
    W, D = 0.46, 0.30
    K.box(r, "floor", (0, 0, 0.01), (W, D, 0.02), m["wood_l"])
    for s in (-1, 1):
        K.box(r, "sx%d" % s, (s * (W / 2 - 0.008), 0, 0.04), (0.016, D, 0.06), m["wood"])
        K.box(r, "sy%d" % s, (0, s * (D / 2 - 0.008), 0.035), (W - 0.03, 0.016, 0.05), m["wood"])
    cols = [m["white"], m["beige"], m["indigo"], m["white"]]
    for i, cm in enumerate(cols):
        x = -0.1 + (i % 2) * 0.2
        z = 0.02 + 0.035 * (i // 2) + 0.0175
        o = K.box(r, "towel%d" % i, (x + 0.004 * i, 0.003 * i, z), (0.19, 0.25, 0.034), cm)
        if i == 2:
            K.box(r, "stripe", (x + 0.008, 0.006, z + 0.0005), (0.192, 0.03, 0.035), m["white"])
    for s in (-1, 1):
        NK.grip(r, "grip_R" if s > 0 else "grip_L", (s * (W / 2 - 0.008), 0, 0.05), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="supply (Yu: hamama havlu)")


@item
def furoshiki():
    """Furoshiki bohçası: lacivert bez (beyaz kenar bandı) içinde kutu; tepede çift düğüm ve iki kulak — düğümden
    elde taşınır. Kulaklar yürürken titrer."""
    n = "npc_furoshiki"; r = NK.new(n); m = NK.P()
    rings = [NK.ell((0, 0, 0.0), 0.12, 0.10, 8, rot=math.pi / 8), NK.ell((0, 0, 0.03), 0.17, 0.145, 8, rot=math.pi / 8),
             NK.ell((0, 0, 0.17), 0.175, 0.15, 8, rot=math.pi / 8), NK.ell((0, 0, 0.19), 0.17, 0.145, 8, rot=math.pi / 8),
             NK.ell((0, 0, 0.23), 0.11, 0.09, 8, rot=math.pi / 8), NK.ell((0, 0, 0.255), 0.04, 0.035, 8, rot=math.pi / 8)]
    NK.loft(r, "bundle", rings, None, mats=[m["indigo"], m["white"]], ring_mats=[0, 0, 1, 0, 0])
    blob(r, "knot", (0, 0, 0.27), 0.035, m["indigo"], (1.4, 1, 0.8))
    ears = [NK.leaf_blade(r, "ear1", (0.03, 0, 0.28), (0.8, 0.2, 0.6), 0.09, 0.07, m["indigo"]),
            NK.leaf_blade(r, "ear2", (-0.03, 0, 0.28), (-0.8, -0.2, 0.6), 0.09, 0.07, m["indigo"])]
    NK.grip(r, "grip_R", (0, 0, 0.29), (1, 0, 0), (0, 0, -1))
    rig = NK.swing_rig(r, n, [dict(bone="ear1", pivot=(0.03, 0, 0.28), tail=(0.05, 0, 0.05), objs=[ears[0]], fn=sway(8, 6, 2, 1)),
                              dict(bone="ear2", pivot=(-0.03, 0, 0.28), tail=(-0.05, 0, 0.05), objs=[ears[1]], fn=sway(8, 6, 2, 1, 1.3))])
    done(r, n, "grip_R", rig, role="supply / messenger (bohça taşıma)")


# ====================================================================== hasat / ekim (harvest / plant: Kusa / Oto)
@item
def sickle():
    """Kama: ahşap sap (0,3 m) + demir yüksük + sapa dik takılı, içe kavisli ince ağız (kesen kenar içte, parlak)."""
    n = "npc_sickle"; r = NK.new(n); m = NK.P()
    NK.rod(r, "handle", (0, 0, 0), (0, 0, 0.30), 0.016, m["wood"], segs=6, r1=0.014)
    NK.rod(r, "ferrule", (0, 0, 0.27), (0, 0, 0.31), 0.017, m["iron"], segs=6)
    sp, ed = [], []
    for i in range(7):
        t = i / 6
        y = 0.19 * t
        zs = 0.312 + 0.02 * math.sin(math.pi * t) - 0.06 * t * t
        sp.append((y, zs))
        ed.append((y, zs - 0.038 * (1 - t) ** 0.8))
    K.side_prism(r, "blade", sp + ed[::-1][1:], -0.002, 0.002, m["iron"])
    NK.tube(r, "edge", [(0, y, z - 0.001) for y, z in ed[:-1]] + [(0, sp[-1][0], sp[-1][1])], 0.0022, m["steel"], 3)
    NK.grip(r, "grip_R", (0, 0, 0.12), (0, 0, 1), (-1, 0, 0))
    done(r, n, "grip_R", role="harvest (Kusa / Oto)")


@item
def harvest_basket():
    """Hasat sepeti (koshi-kago): yayvan oval hasır sepet, iki yanda ip kulak, içinde bağlı pirinç demeti (sarı başaklar)
    ve yeşillik. Sağ kalçaya dayalı (uzun ekseni öne-arkaya), sağ el dış ağız kenarında."""
    n = "npc_harvest_basket"; r = NK.new(n); m = NK.P()
    NK.loft(r, "body", [NK.ell((0, 0, 0), 0.12, 0.17, 10), NK.ell((0, 0, 0.02), 0.145, 0.20, 10),
                        NK.ell((0, 0, 0.12), 0.18, 0.25, 10), NK.ell((0, 0, 0.14), 0.185, 0.255, 10)],
            None, mats=[m["straw"], m["straw_d"]], ring_mats=[0, 0, 1], cap1=False)
    NK.loft(r, "inner", [NK.ell((0, 0, 0.135), 0.17, 0.24, 10), NK.ell((0, 0, 0.04), 0.12, 0.18, 10)], m["straw_d"], cap0=False)
    for i in range(3):
        x = -0.06 + 0.06 * i
        NK.rod(r, "sheaf%d" % i, (x, -0.20, 0.10), (x + 0.01, 0.12, 0.16), 0.022, m["straw"], segs=5)
        NK.rod(r, "grain%d" % i, (x + 0.01, 0.12, 0.16), (x + 0.03, 0.25, 0.12), 0.026, K.mat("M_npc_rice_ear", (0.88, 0.74, 0.34), rough=0.9), segs=5, r1=0.01)
    NK.rod(r, "tie", (-0.09, -0.03, 0.14), (0.09, -0.03, 0.15), 0.03, m["rope"], segs=5)
    NK.leaf_blade(r, "green1", (0.08, -0.12, 0.12), (0.5, -0.4, 0.7), 0.14, 0.05, m["leaf"])
    NK.leaf_blade(r, "green2", (0.05, -0.16, 0.12), (0.2, -0.7, 0.6), 0.12, 0.04, m["leaf_d"])
    for s_ in (-1, 1):
        NK.tube(r, "ear%d" % s_, [(-0.04, s_ * 0.24, 0.13), (0, s_ * 0.285, 0.15), (0.04, s_ * 0.24, 0.13)], 0.006, m["rope"], 3)
    NK.grip(r, "grip_R", (0.19, 0, 0.15), (0, 1, 0), (-1, 0, 0))
    done(r, n, "grip_R", role="harvest (Kusa kurutma rafı)")


@item
def seed_tray():
    """Fide tablası: çıtalı ahşap kasa (dipte su delikli çıtalar), içinde toprak, 3 x 4 fide öbeği (ikişer yaprak).
    İki elle önde taşınır; yapraklar hafifçe titrer."""
    n = "npc_seed_tray"; r = NK.new(n); m = NK.P()
    W, D = 0.50, 0.32
    for s in (-1, 1):
        K.box(r, "ex%d" % s, (s * (W / 2 - 0.009), 0, 0.035), (0.018, D, 0.07), m["wood"])
        K.box(r, "ey%d" % s, (0, s * (D / 2 - 0.009), 0.035), (W - 0.036, 0.018, 0.07), m["wood"])
    for i in range(3):
        K.box(r, "slat%d" % i, (0, -0.1 + 0.1 * i, 0.006), (W - 0.03, 0.08, 0.012), m["wood_l"])
    K.box(r, "soil", (0, 0, 0.04), (W - 0.036, D - 0.036, 0.05), m["soil"])
    rows = []
    for j in range(3):
        objs = []
        for i in range(4):
            x = -0.18 + 0.12 * i; y = -0.09 + 0.09 * j
            for k, (dx, dy) in enumerate(((0.5, 0.2), (-0.4, -0.3))):
                objs.append(NK.leaf_blade(r, "s%d%d%d" % (j, i, k), (x, y, 0.065), (dx, dy, 1.0), 0.08, 0.03, m["leaf"] if k else m["leaf_d"]))
        rows.append(objs)
    for s in (-1, 1):
        NK.grip(r, "grip_R" if s > 0 else "grip_L", (s * (W / 2 - 0.009), 0, 0.05), (0, 1, 0), (0, 0, 1))
    rig = NK.swing_rig(r, n, [dict(bone="row%d" % j, pivot=(0, -0.09 + 0.09 * j, 0.065), tail=(0, 0, 0.08), objs=rows[j],
                                   fn=sway(3, 3, 2, 1, j * 0.9)) for j in range(3)])
    done(r, n, "grip_R", rig, role="plant (Oto kuzey seti, kayıtlı tarla)")


@item
def bucket():
    """Te-oke: ahşap kova (12 tahta, iki bambu çember), iki karşı tahta yukarı uzar, aralarından geçen sap çubuğu;
    içinde su. Yan tarafta sap çubuğundan taşınır (sap öne-arkaya)."""
    n = "npc_bucket"; r = NK.new(n); m = NK.P()
    NK.lathe(r, "body", [(0.0, 0.0), (0.125, 0.0), (0.14, 0.26), (0.128, 0.26), (0.114, 0.025), (0.0, 0.025)], m["wood_l"], segs=12, cap=False, smooth=False)
    for i, z in enumerate((0.05, 0.21)):
        NK.loft(r, "hoop%d" % i, [NK.ell((0, 0, z), 0.131 + 0.05 * z, 0.131 + 0.05 * z, 12), NK.ell((0, 0, z + 0.022), 0.132 + 0.05 * z, 0.132 + 0.05 * z, 12)],
                m["bamboo_d"], cap0=False, cap1=False)
    NK.lathe(r, "water", [(0.0, 0.18), (0.124, 0.18)], m["water"], segs=12, cap=False)
    for s in (-1, 1):
        K.box(r, "ear%d" % s, (0, s * 0.137, 0.33), (0.07, 0.022, 0.16), m["wood_l"])
    NK.rod(r, "bar", (0, -0.165, 0.38), (0, 0.165, 0.38), 0.014, m["wood"], segs=6)
    NK.grip(r, "grip_R", (0, 0, 0.38), (0, 1, 0), (-1, 0, 0))
    done(r, n, "grip_R", role="plant / water (fide sulama, su taşıma)")


@item
def hishaku():
    """Hishaku: ince ahşap su kabı (dibi kapalı, içi oyuk) + kabın yanına geçen uzun ince sap, sapta bambu boğumu."""
    n = "npc_hishaku"; r = NK.new(n); m = NK.P()
    cy = 0.40
    NK.lathe(r, "cup", [(0, 0), (0.04, 0), (0.042, 0.075), (0.036, 0.075), (0.034, 0.008), (0, 0.008)], m["wood_l"], segs=8, center=(0, cy, -0.05), cap=False)
    NK.loft(r, "cup_hoop", [NK.ell((0, cy, -0.03), 0.042, 0.042, 8), NK.ell((0, cy, -0.018), 0.043, 0.043, 8)], m["bamboo_d"], cap0=False, cap1=False)
    NK.rod(r, "handle", (0, -0.06, 0.0), (0, cy - 0.04, -0.01), 0.008, m["bamboo"], segs=5)
    NK.rod(r, "node", (0, 0.15, -0.004), (0, 0.162, -0.004), 0.01, m["bamboo_d"], segs=5)
    NK.grip(r, "grip_R", (0, 0, 0), (0, 1, 0), (0, 0, -1))
    done(r, n, "grip_R", role="plant / water (fide sulama, çeşme)")


# ====================================================================== ulak (messenger: Tetsu)
def _satchel(r, m, w, d, h, body_m, flap_m, hip, strap_r=0.01, open_front=0.0):
    """Çapraz askılı çanta: sol kalçanın dışında, geniş yüzü dışa (-X) bakar; askı sağ omuzdan geçer.
    open_front: kapağın öndeki açık bıraktığı pay (m) — kitap / tomar oradan çıkar. Döndürür: (çanta nesneleri, asılma noktası)."""
    hx, hy, hz = hip
    objs = [K.box(r, "bag", (hx, hy, hz), (d, w, h), body_m)]
    fw = w + 0.01 - open_front
    fy = hy - open_front / 2
    objs.append(K.box(r, "flap", (hx - d / 2 - 0.004, fy, hz + h * 0.18), (0.008, fw, h * 0.66), flap_m))
    objs.append(K.box(r, "flap_top", (hx, fy, hz + h / 2 + 0.004), (d + 0.008, fw, 0.008), flap_m))
    objs.append(NK.rod(r, "toggle", (hx - d / 2 - 0.012, fy - 0.015, hz - 0.01), (hx - d / 2 - 0.012, fy + 0.015, hz - 0.01), 0.006, m["wood_d"], segs=4))
    top = Vector((hx, hy, hz + h / 2))
    NK.tube(r, "strap", [(hx, hy + w / 2 - 0.01, hz + h / 2), (-0.17, 0.11, 1.12), (-0.02, 0.155, 1.27), (0.12, 0.08, 1.45),
                         (0.14, -0.02, 1.48), (0.06, -0.135, 1.32), (-0.15, -0.115, 1.12), (hx, hy - w / 2 + 0.01, hz + h / 2)],
            strap_r, m["leather"], 4)
    return objs, top


@item
def messenger_pouch():
    """Ulak kesesi: çapraz askılı deri kese (kapaklı, ahşap düğmeli) — kapağın altından mühürlü parşömen ucu görünür.
    Sol kalçada asılı, yürürken askıdan sallanır. Kök = anchor_hip. Sağ el kapakta (parşömeni çıkarma)."""
    n = "npc_messenger_pouch"; r = NK.new(n); m = NK.P()
    hip = (-0.225, 0.0, 0.97)
    objs, top = _satchel(r, m, 0.22, 0.08, 0.17, m["leather"], m["wood_d"], hip, open_front=0.05)
    objs.append(NK.rod(r, "scroll", (hip[0], hip[1] + 0.085, hip[2] + 0.0), (hip[0], hip[1] + 0.095, hip[2] + 0.13), 0.022, m["paper"], segs=6))
    objs.append(NK.rod(r, "scroll_seal", (hip[0], hip[1] + 0.094, hip[2] + 0.12), (hip[0], hip[1] + 0.0955, hip[2] + 0.135), 0.024, m["crimson"], segs=6))
    NK.grip(r, "anchor_hip", (hip[0] + 0.04, hip[1], hip[2]), (0, 0, 1), (1, 0, 0))
    NK.grip(r, "grip_R", (hip[0] - 0.05, hip[1] - 0.02, hip[2] + 0.03), (0, 1, 0), (1, 0, 0))
    rig = NK.swing_rig(r, n, [dict(bone="bag", pivot=top, tail=(0, 0, -0.15), objs=objs, fn=sway(4, 3, 2, 2))])
    done(r, n, "anchor_hip", rig, role="messenger (Tetsu heyet evrakı)")


# ====================================================================== gece feneri
@item
def lantern_pole():
    """Chōchin sopası (bura-chōchin): ahşap taşıma sopası (iple sarılı kabza), ucunda demir kanca, kancadan iple
    sarkan kaburgalı kâğıt fener (siyah üst / alt kapak, içte mum = ışık saçan çekirdek; kâğıt öz-ışıklı).
    Fener ipinden sallanır. Sopa elden ileri-yukarı uzanır."""
    n = "npc_lantern_pole"; r = NK.new(n); m = NK.P()
    g = Vector((0.0, 0.0, 0.0)); d = Vector((0, math.cos(math.radians(28)), math.sin(math.radians(28))))
    NK.rod(r, "stick", g - d * 0.08, g + d * 0.56, 0.012, m["wood_d"], segs=6, r1=0.010)
    NK.rod(r, "wrap", g - d * 0.06, g + d * 0.10, 0.015, m["cord"], segs=6)
    tip = g + d * 0.56
    hook = NK.tube(r, "hook", [tip - d * 0.02, tip + d * 0.01 + Vector((0, 0, -0.01)), tip + Vector((0, 0.01, -0.035))], 0.003, m["iron"], 3)
    hp = tip + Vector((0, 0.01, -0.035))
    parts = [NK.rod(r, "cord", hp, hp + Vector((0, 0, -0.06)), 0.0025, m["cord"], segs=3)]
    top = hp.z - 0.06
    H, R = 0.30, 0.11
    prof = []
    for i in range(9):
        t = i / 8
        rr = R * (0.6 + 0.4 * math.sin(math.pi * t) ** 0.7) * (0.97 if i % 2 else 1.0)
        prof.append((rr, -H + 0.04 + t * (H - 0.08)))
    c = Vector((hp.x, hp.y, top))
    parts.append(NK.lathe(r, "paper", prof, m["paper_red_glow"], segs=10, center=c, cap=False))
    parts.append(NK.lathe(r, "capT", [(R * 0.62, -0.045), (R * 0.64, -0.0), (R * 0.4, 0.008), (0, 0.008)], m["black"], segs=10, center=c, cap=True))
    parts.append(NK.lathe(r, "capB", [(0, -H), (R * 0.64, -H), (R * 0.64, -H + 0.045), (R * 0.5, -H + 0.045)], m["black"], segs=10, center=c, cap=False))
    parts.append(NK.rod(r, "candle", c + Vector((0, 0, -H + 0.045)), c + Vector((0, 0, -H + 0.12)), 0.012, m["glow"], segs=5))
    NK.grip(r, "grip_R", g, d, (-1, 0, 0))
    rig = NK.swing_rig(r, n, [dict(bone="lamp", pivot=hp, tail=(0, 0, -0.2), objs=parts,
                                   fn=lambda ph: (math.radians(5) * math.sin(ph) + math.radians(1.5) * math.sin(3 * ph + 0.7),
                                                  math.radians(6) * math.sin(ph + 0.4), math.radians(3) * math.sin(2 * ph + 1.1)))])
    done(r, n, "grip_R", rig, role="Fenerli sokak yürüyüşü (gece)")


# ====================================================================== kapı nöbeti
@item
def guard_staff():
    """Nöbet sopası (rokushaku-bō): 1,82 m sekiz köşeli meşe sopa, iki ucu demir halkalı; dik, ucu yerde tutulur."""
    n = "npc_guard_staff"; r = NK.new(n); m = NK.P()
    NK.rod(r, "staff", (0, 0, 0.0), (0, 0, 1.82), 0.017, m["wood_d"], segs=8)
    for i, z in enumerate((0.0, 1.76)):
        NK.rod(r, "cap%d" % i, (0, 0, z), (0, 0, z + 0.06), 0.0195, m["iron"], segs=8)
    NK.rod(r, "wrap", (0, 0, 0.98), (0, 0, 1.16), 0.019, m["white"], segs=8)
    NK.grip(r, "grip_R", (0, 0, 1.05), (0, 0, 1), (-1, 0, 0))
    done(r, n, "grip_R", role="Kapı nöbeti")


@item
def ledger():
    """Kayıt defteri (daifukuchō): kalın dikişli defter — mukavva kapak (lacivert), içte kâğıt blok, sırtta 4 ip dikişi,
    kapakta beyaz başlık şeridi, köşede asma ipi. Sol elde açık avuçta tutulur (grip_L)."""
    n = "npc_ledger"; r = NK.new(n); m = NK.P()
    W, D, T = 0.17, 0.25, 0.04
    K.box(r, "block", (0.004, 0, T / 2), (W - 0.008, D - 0.008, T - 0.006), m["paper"])
    K.box(r, "coverT", (0, 0, T - 0.002), (W, D, 0.004), m["indigo"])
    K.box(r, "coverB", (0, 0, 0.002), (W, D, 0.004), m["indigo"])
    for i in range(4):
        y = -0.09 + 0.06 * i
        K.box(r, "stitch%d" % i, (-W / 2 + 0.012, y, T / 2), (0.004, 0.006, T + 0.004), m["white"])
        K.box(r, "stitchT%d" % i, (-W / 2 + 0.006, y, T + 0.0005), (0.014, 0.006, 0.002), m["white"])
    K.box(r, "title", (0.035, 0.02, T + 0.0005), (0.035, 0.15, 0.002), m["white"])
    NK.tube(r, "hang", [(-W / 2 + 0.01, D / 2 - 0.005, T / 2), (-W / 2 - 0.01, D / 2 + 0.04, T / 2), (-W / 2 + 0.02, D / 2 + 0.05, T / 2), (-W / 2 + 0.02, D / 2 - 0.005, T / 2)], 0.002, m["cord"], 3)
    NK.grip(r, "grip_L", (0, 0, -0.01), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_L", role="Kapı nöbeti / Görev kâtibi")


@item
def book():
    """Wa-toji ders kitabı: ince, sırtı 4 delik ip dikişli, lacivert kapak + beyaz başlık şeridi. Elde (grip_R)."""
    n = "npc_book"; r = NK.new(n); m = NK.P()
    W, D, T = 0.15, 0.21, 0.016
    K.box(r, "block", (0.003, 0, T / 2), (W - 0.006, D - 0.006, T - 0.004), m["paper"])
    K.box(r, "coverT", (0, 0, T - 0.0015), (W, D, 0.003), m["green"])
    K.box(r, "coverB", (0, 0, 0.0015), (W, D, 0.003), m["green"])
    for i in range(4):
        K.box(r, "stitch%d" % i, (-W / 2 + 0.008, -0.075 + 0.05 * i, T / 2), (0.003, 0.005, T + 0.003), m["white"])
    K.box(r, "title", (0.035, 0.03, T + 0.0005), (0.028, 0.11, 0.002), m["white"])
    NK.grip(r, "grip_R", (0.02, 0, -0.008), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="Öğrenci / Öğretmen")


@item
def student_bag():
    """Öğrenci çantası: çapraz askılı kanvas çanta (deri kapak, ahşap düğme), kapağın yanından ders kitabı ve tomar
    çıkar. Sol kalçada asılı, yürürken sallanır. Kök = anchor_hip."""
    n = "npc_student_bag"; r = NK.new(n); m = NK.P()
    hip = (-0.235, -0.02, 0.95)
    objs, top = _satchel(r, m, 0.30, 0.10, 0.24, m["beige"], m["leather"], hip, 0.012, open_front=0.08)
    objs.append(K.box(r, "book_in", (hip[0] - 0.015, hip[1] + 0.11, hip[2] + 0.1), (0.016, 0.06, 0.12), m["green"], rot=(math.radians(-12), 0, 0)))
    objs.append(NK.rod(r, "scroll_in", (hip[0] + 0.02, hip[1] + 0.12, hip[2] + 0.05), (hip[0] + 0.02, hip[1] + 0.14, hip[2] + 0.19), 0.018, m["paper"], segs=6))
    NK.grip(r, "anchor_hip", (hip[0] + 0.05, hip[1], hip[2]), (0, 0, 1), (1, 0, 0))
    NK.grip(r, "grip_R", (hip[0] - 0.06, hip[1] - 0.03, hip[2] + 0.05), (0, 1, 0), (1, 0, 0))
    rig = NK.swing_rig(r, n, [dict(bone="bag", pivot=top, tail=(0, 0, -0.2), objs=objs, fn=sway(3, 3, 2, 2))])
    done(r, n, "anchor_hip", rig, role="Öğrenci")


# ====================================================================== kâtip
@item
def paper_stack():
    """Evrak destesi: 6 katlı belge (hafif kaymış), kırmızı iple çaprazlama bağlı, üstte mühürlü kapak kâğıdı.
    Sol kol göğse dayalı, sol elde alttan (grip_L)."""
    n = "npc_paper_stack"; r = NK.new(n); m = NK.P()
    W, D = 0.24, 0.33
    for i in range(6):
        K.box(r, "sheet%d" % i, (0.004 * ((i * 7) % 3 - 1), 0.005 * ((i * 5) % 3 - 1), 0.004 + 0.008 * i), (W, D, 0.008), m["paper"] if i % 2 else m["white"])
    K.box(r, "cover", (0, 0, 0.052), (W + 0.004, D + 0.004, 0.004), m["beige"])
    K.box(r, "seal", (0.05, 0.08, 0.0555), (0.03, 0.03, 0.003), m["crimson"])
    K.box(r, "tieX", (0, 0, 0.028), (W + 0.012, 0.012, 0.064), m["crimson"])
    K.box(r, "tieY", (0, 0, 0.0285), (0.012, D + 0.012, 0.065), m["crimson"])
    NK.grip(r, "grip_L", (0, 0, -0.01), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_L", role="Görev kâtibi / Parşömenci / Sözleşme ustası")


@item
def brush():
    """Fude (yazı fırçası): bambu sap, siyah lake uç halkası, mürekkepli kıl ucu (koyu sivri), arka uçta asma ipi.
    Yazı tutuşu: sağ elde uca yakın, dik."""
    n = "npc_brush"; r = NK.new(n); m = NK.P()
    NK.rod(r, "shaft", (0, 0, 0.03), (0, 0, 0.21), 0.0055, m["bamboo"], segs=6)
    NK.rod(r, "ferrule", (0, 0, 0.025), (0, 0, 0.04), 0.0065, m["black"], segs=6)
    NK.lathe(r, "hair", [(0, -0.03), (0.0045, -0.012), (0.0062, 0.0), (0.0055, 0.005)], m["beige"], segs=6, center=(0, 0, 0.03))
    NK.lathe(r, "ink", [(0, -0.031), (0.0035, -0.02), (0.0049, -0.012)], m["ink"], segs=6, center=(0, 0, 0.03), cap=False)
    NK.tube(r, "loop", [(0, 0, 0.21), (0.006, 0, 0.225), (0, 0, 0.235), (-0.006, 0, 0.225), (0, 0, 0.21)], 0.0012, m["crimson"], 3)
    NK.grip(r, "grip_R", (0, 0, 0.07), (0, 0, 1), (0, 1, 0))
    done(r, n, "grip_R", role="Görev kâtibi / Öğretmen / Parşömenci")


# ====================================================================== eczacı / sağlık
@item
def medicine_box():
    """Kusuri-bako: ahşap ilaç kutusu, önde 2 x 3 çekmece (pirinç halka tutamaklar), demir köşe sacları, üstte
    katlanır demir sap. Sağ elde sapından."""
    n = "npc_medicine_box"; r = NK.new(n); m = NK.P()
    W, D, H = 0.30, 0.20, 0.28
    K.box(r, "body", (0, 0, H / 2), (W, D, H), m["wood"])
    for i in range(2):
        for j in range(3):
            x = -0.07 + 0.14 * i; z = 0.05 + 0.09 * j
            K.box(r, "drw%d%d" % (i, j), (x, D / 2 + 0.003, z), (0.125, 0.008, 0.078), m["wood_l"])
            NK.tube(r, "pull%d%d" % (i, j), [(x - 0.012, D / 2 + 0.008, z + 0.01), (x - 0.012, D / 2 + 0.014, z - 0.008), (x + 0.012, D / 2 + 0.014, z - 0.008), (x + 0.012, D / 2 + 0.008, z + 0.01)], 0.0025, m["brass"], 3)
    for sx in (-1, 1):
        K.box(r, "corner%d" % sx, (sx * (W / 2 - 0.01), D / 2 + 0.002, H - 0.012), (0.03, 0.006, 0.03), m["iron"])
        K.box(r, "lug%d" % sx, (sx * 0.08, 0, H + 0.008), (0.02, 0.04, 0.016), m["iron"])
    NK.tube(r, "handle", [(-0.08, 0, H + 0.012), (-0.075, 0, H + 0.06), (-0.04, 0, H + 0.08), (0.04, 0, H + 0.08), (0.075, 0, H + 0.06), (0.08, 0, H + 0.012)], 0.005, m["iron"], 4)
    NK.grip(r, "grip_R", (0, 0, H + 0.08), (1, 0, 0), (0, 0, -1))
    done(r, n, "grip_R", role="Eczacı")


@item
def stretcher():
    """Sedye (iki kişilik): iki ahşap sırık (2,3 m), aralarına gerilmiş bez (hafif sarkık, kenarları sırığa sarılı),
    iki ara traversi, traverslerin altında 4 kısa ayak (yere konunca bez yere değmez), baş ucunda katlı battaniye.
    Öndeki taşıyıcı (grip_R / grip_L) sırıkların arasında, sırtı sedyeye dönük; arkadaki (grip_R_b / grip_L_b) yüzü sedyeye."""
    n = "npc_stretcher"; r = NK.new(n); m = NK.P()
    Z = 0.78; X = 0.28; L = 2.3
    for s in (-1, 1):
        NK.rod(r, "pole%d" % s, (s * X, -L / 2, Z), (s * X, L / 2, Z), 0.022, m["wood"], segs=6)
        NK.rod(r, "wrapA%d" % s, (s * X, -0.92, Z), (s * X, 0.92, Z), 0.027, m["beige"], segs=6)
    bm_pts = []
    rows = []
    for j in range(7):
        y = -0.9 + 0.3 * j
        sag = 0.06 * math.sin(math.pi * j / 6)
        rows.append([Vector((-X + 0.02, y, Z + 0.01)), Vector((-0.1, y, Z - 0.04 - sag)), Vector((0.1, y, Z - 0.04 - sag)), Vector((X - 0.02, y, Z + 0.01))])
    import bmesh
    bmx = bmesh.new()
    vv = [[bmx.verts.new(p) for p in row] for row in rows]
    for j in range(6):
        for k in range(3):
            bmx.faces.new([vv[j][k], vv[j][k + 1], vv[j + 1][k + 1], vv[j + 1][k]])
    bmesh.ops.solidify(bmx, geom=bmx.faces[:], thickness=0.006)
    K.mesh_obj(r, "canvas", bmx, m["beige"])
    for s in (-1, 1):
        y = s * 0.85
        NK.rod(r, "bar%d" % s, (-X, y, Z - 0.03), (X, y, Z - 0.03), 0.016, m["wood_d"], segs=6)
        for sx in (-1, 1):
            K.box(r, "foot%d%d" % (s, sx), (sx * X, y, Z - 0.10), (0.03, 0.03, 0.14), m["wood_d"])
    K.box(r, "blanket", (0, 0.72, Z - 0.005), (0.44, 0.22, 0.06), m["indigo"])
    NK.grip(r, "grip_R", (X, L / 2 - 0.12, Z), (0, 1, 0), (-1, 0, 0))
    NK.grip(r, "grip_L", (-X, L / 2 - 0.12, Z), (0, 1, 0), (1, 0, 0))
    NK.grip(r, "grip_R_b", (X, -L / 2 + 0.12, Z), (0, 1, 0), (-1, 0, 0))
    NK.grip(r, "grip_L_b", (-X, -L / 2 + 0.12, Z), (0, 1, 0), (1, 0, 0))
    done(r, n, "grip_R", role="Sağlık görevlisi (iki kişi)")


@item
def firstaid_bag():
    """İlk yardım çantası: beyaz kanvas kutu çanta, kapağı deri kayışlı, kapakta kırmızı artı, üstte deri sap."""
    n = "npc_firstaid_bag"; r = NK.new(n); m = NK.P()
    W, D, H = 0.28, 0.13, 0.19
    K.box(r, "body", (0, 0, H / 2), (W, D, H), m["white"])
    K.box(r, "lid", (0, 0, H + 0.008), (W + 0.012, D + 0.012, 0.016), m["white"])
    K.box(r, "crossA", (0, D / 2 + 0.002, H * 0.55), (0.07, 0.004, 0.022), m["crimson"])
    K.box(r, "crossB", (0, D / 2 + 0.002, H * 0.55), (0.022, 0.004, 0.07), m["crimson"])
    for sx in (-1, 1):
        K.box(r, "strap%d" % sx, (sx * 0.09, D / 2 + 0.003, H * 0.75), (0.02, 0.004, 0.11), m["leather"])
        K.box(r, "buckle%d" % sx, (sx * 0.09, D / 2 + 0.006, H * 0.62), (0.026, 0.004, 0.02), m["brass"])
    NK.tube(r, "handle", [(-0.06, 0, H + 0.016), (-0.05, 0, H + 0.06), (0.05, 0, H + 0.06), (0.06, 0, H + 0.016)], 0.008, m["leather"], 4)
    NK.grip(r, "grip_R", (0, 0, H + 0.06), (1, 0, 0), (0, 0, -1))
    done(r, n, "grip_R", role="Sağlık görevlisi / Hasta kabul")


@item
def crutch():
    """Koltuk değneği (matsuba-zue): yastıklı koltuk altı başlığı, iki yan ray aşağıda tek ayağa birleşir, raylar
    arası el tutamağı, dipte siyah kauçuk uç. Sağ koltuk altında, sağ el tutamakta (tutamak öne-arkaya)."""
    n = "npc_crutch"; r = NK.new(n); m = NK.P()
    x = 0.0
    top = 1.28; join = 0.42; hz = 0.80
    K.box(r, "pad", (x, 0, top + 0.02), (0.05, 0.20, 0.04), m["beige"])
    for s in (-1, 1):
        NK.tube(r, "rail%d" % s, [(x, s * 0.085, top), (x, s * 0.07, hz), (x, s * 0.03, join + 0.06), (x, 0, join)], 0.011, m["wood_l"], 4)
    NK.rod(r, "leg", (x, 0, join + 0.01), (x, 0, 0.04), 0.014, m["wood_l"], segs=6)
    NK.rod(r, "tip", (x, 0, 0.0), (x, 0, 0.05), 0.018, m["black"], segs=6)
    NK.rod(r, "handgrip", (x, -0.075, hz), (x, 0.075, hz), 0.014, m["wood_d"], segs=6)
    NK.grip(r, "grip_R", (x, 0, hz), (0, 1, 0), (0, 0, -1))
    NK.grip(r, "anchor_armpit", (x, 0, top + 0.04), (0, 0, 1), (0, 1, 0))
    done(r, n, "grip_R", role="Bekleyen hasta / Hasta")


# ====================================================================== çaycı
@item
def tea_tray():
    """Çay tepsisi: kenarlı siyah lake tepsi (içi kırmızı), üstünde dobin (toprak demlik, bambu kemer sap, emzik, kapak
    düğmesi), içi yeşil çaylı iki yunomi fincan. İki elle önde, avuçlar alttan."""
    n = "npc_tea_tray"; r = NK.new(n); m = NK.P()
    W, D = 0.42, 0.28
    o = [Vector(p) for p in NK.rect((0, 0, 0), W, D)]
    i_ = [Vector(p) for p in NK.rect((0, 0, 0), W - 0.03, D - 0.03)]
    rings = [[p + Vector((0, 0, 0.0)) for p in o], [p + Vector((0, 0, 0.03)) for p in o], [p + Vector((0, 0, 0.03)) for p in i_], [p + Vector((0, 0, 0.012)) for p in i_]]
    NK.loft(r, "tray", rings, None, mats=[m["black"], m["red"]], ring_mats=[0, 0, 1])
    px, py = -0.08, 0.0
    NK.lathe(r, "pot", [(0.03, 0.012), (0.075, 0.03), (0.085, 0.07), (0.07, 0.11), (0.045, 0.125), (0.04, 0.125)], m["clay"], segs=10, center=(px, py, 0), cap=True)
    NK.lathe(r, "lid", [(0.045, 0.125), (0.04, 0.135), (0.012, 0.14), (0.01, 0.152), (0, 0.155)], m["clay"], segs=8, center=(px, py, 0), cap=False)
    NK.rod(r, "spout", (px + 0.07, py, 0.06), (px + 0.13, py, 0.11), 0.014, m["clay"], segs=6, r1=0.008)
    NK.tube(r, "handle", [(px, py - 0.055, 0.115), (px, py - 0.05, 0.19), (px, py, 0.215), (px, py + 0.05, 0.19), (px, py + 0.055, 0.115)], 0.0055, m["bamboo_d"], 4)
    for k, y in enumerate((-0.06, 0.06)):
        cx = 0.10
        NK.lathe(r, "cup%d" % k, [(0.022, 0.012), (0.03, 0.02), (0.033, 0.085), (0.029, 0.085), (0.027, 0.03)], m["ceramic_b"], segs=8, center=(cx, y, 0), cap=True)
        NK.lathe(r, "teaS%d" % k, [(0, 0.07), (0.029, 0.07)], m["tea"], segs=8, center=(cx, y, 0), cap=False)
    for s in (-1, 1):
        NK.grip(r, "grip_R" if s > 0 else "grip_L", (s * (W / 2 - 0.02), 0, -0.005), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="Çaycı (MUH avlu çayı)")


# ====================================================================== terzi
@item
def cloth_bolt():
    """Tanmono kumaş topu: sarılı kumaş silindiri (desenli lacivert, uçlarda katman halkaları), ortada kâğıt kuşak
    (kırmızı çizgili). Avuçta yatay, ileri doğru taşınır."""
    n = "npc_cloth_bolt"; r = NK.new(n); m = NK.P()
    L, R = 0.38, 0.055
    NK.rod(r, "roll", (0, -L / 2, R), (0, L / 2, R), R, m["indigo"], segs=10)
    for s in (-1, 1):
        NK.rod(r, "core%d" % s, (0, s * (L / 2), R), (0, s * (L / 2 + 0.004), R), 0.032, m["beige"], segs=8)
        NK.rod(r, "stripe%d" % s, (0, s * 0.12 - 0.006, R), (0, s * 0.12 + 0.006, R), R + 0.002, m["white"], segs=10)
    NK.rod(r, "band", (0, -0.04, R), (0, 0.04, R), R + 0.003, m["paper"], segs=10)
    NK.rod(r, "band_r", (0, -0.008, R), (0, 0.008, R), R + 0.004, m["crimson"], segs=10)
    NK.grip(r, "grip_R", (0, 0, -0.01), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="Terzi")


@item
def shears():
    """Nigiri-basami (terzi makası): tek parça çelik — arkada U yay, iki bıçak önde üst üste kapanır (kesen kenar parlak)."""
    n = "npc_shears"; r = NK.new(n); m = NK.P()
    path_r = [(0.016, 0.03, 0), (0.018, -0.02, 0)] + [(0.022 * math.cos(math.radians(a)), -0.045 + 0.022 * math.sin(math.radians(a)), 0) for a in (-30, -90, -150)] + [(-0.018, -0.02, 0), (-0.016, 0.03, 0)]
    NK.tube(r, "spring", path_r, 0.005, m["iron"], 4)
    for s in (-1, 1):
        K.poly_prism(r, "blade%d" % s, [(s * 0.019, 0.025), (s * 0.002, 0.16), (-s * 0.006, 0.025)][::s], s * 0.0025 - 0.002, s * 0.0025 + 0.002, m["steel"])
        K.box(r, "neck%d" % s, (s * 0.016, 0.03, s * 0.0025), (0.01, 0.014, 0.004), m["iron"])
    NK.grip(r, "grip_R", (0, 0, 0), (0, 1, 0), (-1, 0, 0))
    done(r, n, "grip_R", role="Terzi")


# ====================================================================== silahçı
@item
def hammer():
    """Kanazuchi (demirci çekici): oval ahşap sap (0,34 m, uca doğru kalınlaşır), sapa geçen demir kafa — bir yüzü
    düz vuruş yüzü, öbürü sivrilen ağız; kafa altında demir kama."""
    n = "npc_hammer"; r = NK.new(n); m = NK.P()
    NK.rod(r, "handle", (0, 0, 0), (0, 0, 0.34), 0.014, m["wood"], segs=6, r1=0.017)
    NK.rod(r, "face", (-0.01, 0, 0.345), (0.07, 0, 0.345), 0.024, m["iron"], segs=8)
    NK.rod(r, "peen", (-0.01, 0, 0.345), (-0.07, 0, 0.345), 0.022, m["iron"], segs=8, r1=0.008)
    NK.rod(r, "faceS", (0.07, 0, 0.345), (0.074, 0, 0.345), 0.022, m["steel"], segs=8)
    K.box(r, "wedge", (0, 0, 0.372), (0.012, 0.02, 0.006), m["steel"])
    NK.grip(r, "grip_R", (0, 0, 0.08), (0, 0, 1), (-1, 0, 0))
    done(r, n, "grip_R", role="Silahçı")


@item
def whetstone():
    """Toishi: iki katmanlı bileği taşı (kaba kahverengi alt, ince açık üst, ıslak parlak yüz) ahşap kızak tabana
    oturur. Elde alttan taşınır (bileme tezgâhına götürülür)."""
    n = "npc_whetstone"; r = NK.new(n); m = NK.P()
    K.box(r, "base", (0, 0, 0.012), (0.24, 0.085, 0.024), m["wood"])
    K.box(r, "stopA", (-0.115, 0, 0.03), (0.01, 0.085, 0.014), m["wood_d"])
    K.box(r, "stopB", (0.115, 0, 0.03), (0.01, 0.085, 0.014), m["wood_d"])
    K.box(r, "coarse", (0, 0, 0.038), (0.21, 0.07, 0.028), m["clay"])
    K.box(r, "fine", (0, 0, 0.0605), (0.21, 0.07, 0.017), m["stone"])
    NK.grip(r, "grip_R", (0, 0, -0.01), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="Silahçı")


# ====================================================================== ramen ustası
@item
def ramen_ladle():
    """Otama (et suyu kepçesi): derin paslanmaz çelik kap + kaba perçinli uzun sap, sap ucunda asma kancası."""
    n = "npc_ramen_ladle"; r = NK.new(n); m = NK.P()
    c = (0, 0.30, -0.06)
    NK.lathe(r, "cup", [(0, 0), (0.035, 0.004), (0.047, 0.03), (0.048, 0.045), (0.044, 0.045), (0.042, 0.03), (0.032, 0.008), (0, 0.006)], m["steel"], segs=10, center=c, cap=False)
    NK.rod(r, "handle", (0, -0.06, 0.02), (0, 0.26, -0.018), 0.006, m["steel"], segs=5)
    NK.rod(r, "neck", (0, 0.26, -0.018), (0, 0.30 - 0.044, -0.017), 0.006, m["steel"], segs=5)
    NK.tube(r, "hook", [(0, -0.06, 0.02), (0, -0.08, 0.035), (0, -0.075, 0.055)], 0.005, m["steel"], 4)
    NK.grip(r, "grip_R", (0, 0, 0.0), (0, 1, -0.12), (0, 0, -1))
    done(r, n, "grip_R", role="Ramen ustası")


@item
def ramen_bowl():
    """Ramen kâsesi (donburi): dışı kırmızı-siyah, içi beyaz seramik; et suyu, erişte yumağı ve kalkan erişte telleri,
    chāshū dilimi, naruto dilimi (pembe sarmal), yarım yumurta, nori yaprağı, yeşil soğan. Avuçta alttan taşınır."""
    n = "npc_ramen_bowl"; r = NK.new(n); m = NK.P()
    NK.lathe(r, "bowl_out", [(0.0, 0.0), (0.04, 0.0), (0.04, 0.012), (0.06, 0.02), (0.088, 0.065), (0.095, 0.09)], m["red"], segs=12, cap=False)
    NK.lathe(r, "bowl_in", [(0.095, 0.09), (0.088, 0.09), (0.082, 0.066), (0.056, 0.03), (0.0, 0.026)], m["ceramic"], segs=12, cap=False)
    NK.lathe(r, "broth", [(0, 0.075), (0.085, 0.075)], m["broth"], segs=12, cap=False)
    blob(r, "noodles", (-0.01, 0.0, 0.075), 0.05, m["noodle"], (1.0, 1.0, 0.22), segs=8, rings=3)
    for i in range(3):
        NK.tube(r, "strand%d" % i, [(-0.04 + 0.02 * i, -0.03, 0.08), (-0.03 + 0.02 * i, 0.0, 0.088), (-0.04 + 0.02 * i, 0.03, 0.08)], 0.003, m["noodle"], 3)
    NK.rod(r, "chashu", (0.035, -0.035, 0.078), (0.035, -0.035, 0.088), 0.03, m["pork"], segs=8)
    NK.rod(r, "naruto", (0.04, 0.035, 0.078), (0.04, 0.035, 0.086), 0.018, m["veg_w"], segs=8)
    NK.rod(r, "naruto_sw", (0.04, 0.035, 0.086), (0.04, 0.035, 0.0875), 0.009, m["pink"], segs=6)
    NK.lathe(r, "egg", [(0, 0.0), (0.016, 0.006), (0.02, 0.014)], m["veg_w"], segs=6, center=(-0.03, 0.045, 0.074), cap=True)
    NK.lathe(r, "yolk", [(0, 0.0141), (0.011, 0.0141)], m["egg"], segs=6, center=(-0.03, 0.045, 0.0), cap=False).location.z = 0.074
    K.box(r, "nori", (-0.06, -0.02, 0.10), (0.006, 0.06, 0.07), m["nori"], rot=(0, math.radians(-15), 0))
    for i in range(4):
        K.box(r, "negi%d" % i, (0.0 + 0.01 * i, -0.01 + 0.006 * (i % 2), 0.087), (0.008, 0.008, 0.004), m["leaf"])
    NK.grip(r, "grip_R", (0, 0, -0.01), (0, 1, 0), (0, 0, 1))
    done(r, n, "grip_R", role="Ramen ustası / Hancı")


# ====================================================================== pazar esnafı
@item
def scale():
    """Tenbin terazisi: ahşap kol (0,42 m) ortada demir mil ve yukarı ibre; milden çıkan tutma ipi; iki uçtan üçer iple
    asılı pirinç kefeler (birinde balık, diğerinde ağırlık). Kol hafifçe iner-kalkar, kefeler iplerinde sallanır."""
    n = "npc_scale"; r = NK.new(n); m = NK.P()
    Z = 0.0
    beam = [NK.rod(r, "beam", (-0.21, 0, Z), (0.21, 0, Z), 0.007, m["wood_d"], segs=6)]
    beam.append(K.box(r, "pivot", (0, 0, Z), (0.02, 0.02, 0.03), m["iron"]))
    beam.append(K.side_prism(r, "needle", [(-0.004, Z + 0.015), (0.004, Z + 0.015), (0.0, Z + 0.07)], -0.002, 0.002, m["iron"]))
    hold = [NK.rod(r, "cord_up", (0, 0, Z + 0.015), (0, 0, Z + 0.12), 0.002, m["cord"], segs=3)]
    hold.append(NK.tube(r, "loop", [(0, 0, Z + 0.12), (0.012, 0, Z + 0.135), (0, 0, Z + 0.15), (-0.012, 0, Z + 0.135), (0, 0, Z + 0.12)], 0.002, m["cord"], 3))
    pans = {}
    for s in (-1, 1):
        hx = s * 0.2
        objs = []
        pz = Z - 0.20
        objs.append(NK.lathe(r, "pan%d" % s, [(0, -0.012), (0.05, -0.008), (0.075, 0.0), (0.078, 0.004)], m["brass"], segs=10, center=(hx, 0, pz), cap=False))
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.3
            objs.append(NK.rod(r, "c%d%d" % (s, k), (hx, 0, Z - 0.01), (hx + 0.072 * math.cos(a), 0.072 * math.sin(a), pz + 0.004), 0.0012, m["cord"], segs=3))
        if s < 0:
            objs.append(blob(r, "fish", (hx, 0, pz + 0.008), 0.022, m["fish"], (2.6, 0.8, 0.6), segs=6, rings=3))
        else:
            objs.append(NK.rod(r, "weight", (hx, 0, pz - 0.004), (hx, 0, pz + 0.03), 0.015, m["iron"], segs=6))
        pans[s] = objs
    NK.grip(r, "grip_R", (0, 0, Z + 0.135), (1, 0, 0), (0, 0, -1))
    beam_fn = lambda ph: (0.0, 0.0, math.radians(4) * math.sin(ph))
    pan_fn = lambda s: (lambda ph: (math.radians(4) * math.sin(2 * ph + s), 0.0, -math.radians(4) * math.sin(ph) + math.radians(2) * math.sin(3 * ph + s)))
    rig = NK.swing_rig(r, n, [dict(bone="beam", pivot=(0, 0, Z), tail=(0, 0, -0.1), objs=beam, fn=beam_fn),
                              dict(bone="pan_L", pivot=(-0.2, 0, Z - 0.01), tail=(0, 0, -0.18), objs=pans[-1], fn=pan_fn(-1), parent="beam"),
                              dict(bone="pan_R", pivot=(0.2, 0, Z - 0.01), tail=(0, 0, -0.18), objs=pans[1], fn=pan_fn(1), parent="beam")])
    done(r, n, "grip_R", rig, role="Pazar esnafı / Eczacı (tartı)")


if __name__ == "__main__":
    NK.run(B)
