"""Aile 3: zincirli / esnek (zincirli_kunai + zk_ucu, johyo + johyo_dart, kamci, flail + flail_bas, kusari_fundo, kusari_fubo +
kusari_fubo_can, kusarigama zinciri). Zincir halkaları, ip / kamçı parçaları oyundaki gibi ayrı glb ve ayrı adlı nesne: oyun onları
fizikli zincir olarak tek tek dizer (ikincil hareket). Halka çerçevesi oyundaki TorusMesh ile aynı (eksen Y, halka XZ düzleminde)."""
import math
from mathutils import Vector, Matrix
import wkit as W
from wkit import (Part, Atlas, Proxy, V3, grid, lathe, torus, sweep, slab, catmull, cap, frame_fn, staff, ferrule, cone_at, ctube,
                  diamond_loft, look_mat)
from weapons_bl import finish_weapon, rotX, rotY, rotZ, tr, lerp, wrap_grip
from w_fam2 import bbox, dome

RB = "refs/weapons_bl/"
FLAIL_SRC = ["refs/flail/SuikoFlail.png"]
KAMCI_SRC = [RB + "kamci/Bullwhip.jpg"]


def torus_link(name, inner, outer, region, segs=16, tsegs=7, sx=1.0, sz=1.0):
    """Oyundaki TorusMesh(inner, outer) eşi: eksen Y, halka XZ düzleminde. Dövme tel: hafif oval kesit + kaynak izi."""
    p = Part(name); p.cur_role = "link"
    R = (inner + outer) / 2; r = (outer - inner) / 2
    torus(p, R, r, region, M=rotX(90), segs=segs, tsegs=tsegs, sx=sx, sy=sz)
    pr = Proxy(); pr.add("torus", (0, 0, 0), (outer * 2 * sx, r * 2 / 0.08, outer * 2 * sz), seg=12, role="link")
    return (name, p, pr)


def rope_seg(name, r, h, region, strands=3, twist=1.0):
    """Örgülü ip parçası (oyundaki CylinderMesh r, h eşi; eksen Y, merkezde): üç kordon birbirine sarılı."""
    p = Part(name); p.cur_role = "rope"
    rs = r * 0.52
    for s in range(strands):
        pts = []
        for k in range(13):
            t = k / 12
            a = 2 * math.pi * (s / strands + twist * t)
            pts.append(V3(math.cos(a) * (r - rs), -h / 2 + h * t, math.sin(a) * (r - rs)))
        sweep(p, pts, [rs] * len(pts), region, segs=6)
    pr = Proxy(); pr.add("cyl", (0, 0, 0), (r * 2, h, r * 2), seg=6, role="rope")
    return (name, p, pr)


# ------------------------------------------------------------------ zincirli kunai (+ zk_ucu)
def zincirli_kunai_variant(kind):
    A = Atlas(512)
    A.add("dk", "iron", {"color": (0.2, 0.2, 0.23), "rust": 0.5, "rough": 0.42, "scratches": 50}, 300, 200)
    A.add("edge", "edge", {"color": (0.78, 0.79, 0.82)}, 300, 50)
    A.add("wrap", "tape", {"color": (0.63, 0.64, 0.68), "dirt": 0.6, "period": 3.0}, 200, 120)
    A.add("chain", "iron", {"color": (0.22, 0.21, 0.24), "rust": 0.8, "rough": 0.45}, 200, 80)
    b = Part(kind); b.cur_role = "grip"
    lathe(b, [(0.0, -0.07), (0.015, -0.07), (0.015, 0.05), (0.0, 0.05)], 10, "dk")
    wrap_grip(b, -0.066, 0.044, 0.0158, 0.0018, 0.022, "wrap", cols=10, rows=60)
    b.cur_role = "fitting"
    torus(b, 0.024, 0.0045, "dk", M=tr(0, 0, -0.105) @ rotX(90), segs=18, tsegs=6, sx=0.854, sy=1.27)   # x yarı 0,025 / z yarı 0,035
    ferrule(b, 0.045, 0.065, 0.018, "dk")
    b.cur_role = "blade"
    z0 = 0.04; L = 0.34
    st = [(z0, 0.016, 0.012), (z0 + L * 0.12, 0.05, 0.022), (z0 + L * 0.3, 0.075, 0.028), (z0 + L * 0.5, 0.058, 0.022),
          (z0 + L * 0.7, 0.036, 0.014), (z0 + L * 0.88, 0.014, 0.006)]
    diamond_loft(b, st, "dk", "edge", wide="x", tip=z0 + L)
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.01), (0.03, 0.12, 0.03), (90, 0, 0), 8, "grip")
    for k in range(5):
        pr.add("cyl", (0, 0, -0.055 + k * 0.022), (0.034, 0.012, 0.034), (90, 0, 0), 8, "grip")
    pr.add("torus", (0, 0, -0.105), (0.07, 0.07, 0.05), (0, 90, 0), 10, "fitting")
    pr.add("cyl", (0, 0, 0.055), (0.036, 0.02, 0.036), (90, 0, 0), 8, "fitting")
    for p in ((0.075, 0, z0 + L * 0.3), (-0.075, 0, z0 + L * 0.3), (0, 0.028, z0 + L * 0.3), (0, -0.028, z0 + L * 0.3), (0, 0, z0 + L),
              (0.016, 0, z0), (-0.016, 0, z0)):
        pr.add("box", p, (0.001, 0.001, 0.001), role="blade")
    ex = [torus_link("zincirli_kunai_halka", 0.012, 0.022, "chain")] if kind == "zincirli_kunai" else []
    finish_weapon(kind, b, A, pr, grip_roles=("grip",), extra_glbs=ex,
                  notes="zincirli kunai (%s): baklava kesitli geniş ağız, gri sargılı sap, dip halkası; zincir halkası ayrı glb "
                        "zincirli_kunai_halka (oyundaki halka ölçüsü)" % kind,
                  sources=[RB + "kunai/Kunai.jpg", "refs/kusarigama_bel/Bukijutsu.png"])


# ------------------------------------------------------------------ johyo (+ johyo_dart)
def johyo():
    A = Atlas(512)
    A.add("bam", "wood", {"color": (0.68, 0.62, 0.3), "period": 18.0}, 300, 160)
    A.add("bam_d", "wood", {"color": (0.38, 0.34, 0.17), "period": 10.0}, 200, 80)
    A.add("cloth", "tape", {"color": (0.55, 0.45, 0.36), "dirt": 0.6, "period": 3.0}, 300, 160)
    A.add("cord", "cord", {"color": (0.45, 0.36, 0.28), "period": 3.0}, 200, 80)
    A.add("rope", "cord", {"color": (0.72, 0.62, 0.42), "period": 3.0}, 200, 80)
    b = Part("johyo"); b.cur_role = "grip"
    # bambu: düğüm kabarıklıkları, ağız tarafı açık (içi koyu)
    prof = [(0.0, -0.07), (0.0175, -0.07), (0.019, -0.066), (0.0185, -0.06), (0.0185, 0.12), (0.0195, 0.124), (0.0188, 0.128),
            (0.0188, 0.19), (0.0175, 0.19)]
    lathe(b, prof, 14, "bam")
    lathe(b, [(0.0175, 0.19), (0.013, 0.188), (0.012, 0.16), (0.0, 0.16)], 14, "bam_d")
    wrap_grip(b, -0.01, 0.11, 0.0205, 0.002, 0.03, "cloth", cols=12, rows=60)
    for k in range(3):
        zc = k * 0.04
        lathe(b, [(0.0205, zc - 0.004), (0.0222, zc - 0.002), (0.0222, zc + 0.002), (0.0205, zc + 0.004)], 12, "cord")
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.06), (0.038, 0.26, 0.038), (90, 0, 0), 10, "grip")
    pr.add("cyl", (0, 0, 0.19), (0.03, 0.005, 0.03), (90, 0, 0), 10, "grip")
    pr.add("cyl", (0, 0, 0.05), (0.042, 0.12, 0.042), (90, 0, 0), 10, "grip")
    for k in range(3):
        pr.add("cyl", (0, 0, k * 0.04), (0.044, 0.006, 0.044), (90, 0, 0), 10, "grip")
    finish_weapon("johyo", b, A, pr, blade_roles=("grip",), grip_roles=("grip",),
                  extra_glbs=[rope_seg("johyo_ip", 0.011, 0.13, "rope")],
                  notes="jōhyō: bambu tüp (düğümlü, ağzı açık), kahve bez sargı + üç bağ; ip parçası ayrı glb johyo_ip (oyundaki ip parçası ölçüsü)",
                  sources=["refs/tenten_w/Johyo__Johyo2.png"])


def johyo_dart():
    A = Atlas(512)
    A.add("st", "metal", {"color": (0.7, 0.72, 0.77), "rough": 0.26, "scratches": 50}, 300, 160)
    A.add("st_d", "iron", {"color": (0.45, 0.46, 0.5), "rust": 0.4}, 200, 100)
    A.add("red", "cord", {"color": (0.8, 0.11, 0.11), "period": 2.5}, 200, 120)
    b = Part("johyo_dart"); b.cur_role = "blade"
    st = [(0.035, 0.011, 0.011), (0.07, 0.0095, 0.0095), (0.11, 0.0068, 0.0068), (0.145, 0.0035, 0.0035)]
    diamond_loft(b, st, "st", "st", wide="x", tip=0.165, sharp=True)
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.005), (0.006, -0.003), (0.008, 0.0), (0.008, 0.042), (0.0105, 0.035), (0.0, 0.036)], 10, "st_d")
    lathe(b, [(0.0, -0.02), (0.006, -0.018), (0.01, -0.01), (0.006, -0.002), (0.0, 0.0)], 10, "st_d")
    torus(b, 0.004, 0.0013, "st_d", M=tr(0, 0, -0.024) @ rotY(90), segs=10, tsegs=5)
    t = Part("dangle_puskul"); t.cur_role = "tassel"
    for k in range(9):
        a = (k - 4) * 0.15
        pts = [V3(0, 0, -0.026), V3(math.sin(a) * 0.006, math.cos(a) * 0.003, -0.05), V3(math.sin(a) * 0.028, math.cos(a) * 0.006, -0.08)]
        ctube(t, pts, [0.0022, 0.002, 0.0012], "red", segs=4, sub=3)
    pr = Proxy()
    pr.add("cone", (0, 0, 0.1), (0.022, 0.13, 0.022), (90, 0, 0), 8, "blade")
    pr.add("cyl", (0, 0, 0.02), (0.016, 0.05, 0.016), (90, 0, 0), 8, "grip")
    pr.add("sphere", (0, 0, -0.01), (0.02, 0.02, 0.02), seg=6, role="grip")
    for k in range(3):
        pr.add("box", ((k - 1) * 0.012, 0.0, -0.05), (0.01, 0.006, 0.06), ((k - 1) * 18, 0, 0), role="tassel")
    finish_weapon("johyo_dart", b, A, pr, extra_parts=[("dangle_puskul", t)], grip_roles=("grip",),
                  notes="jōhyō ucu: dört yüzlü çelik dart, boğum, ip halkası; kırmızı püskül ayrı nesne dangle_puskul",
                  sources=["refs/tenten_w/Johyo__Johyo2.png"])


# ------------------------------------------------------------------ kamci (kamçı sapı + ip + uç)
def kamci():
    A = Atlas(512)
    A.add("leather", "tape", {"color": (0.24, 0.14, 0.08), "dirt": 0.5, "period": 2.5, "grime": (0.12, 0.07, 0.04)}, 300, 200)
    A.add("leather2", "tape", {"color": (0.36, 0.22, 0.12), "dirt": 0.4, "period": 3.0}, 200, 120)
    A.add("knob", "lacquer", {"color": (0.17, 0.1, 0.06), "rough": 0.45}, 150, 80)
    A.add("tail", "cord", {"color": (0.6, 0.5, 0.36), "period": 2.0}, 150, 80)
    b = Part("kamci"); b.cur_role = "grip"
    lathe(b, [(0.0, -0.04), (0.0125, -0.04), (0.012, 0.2), (0.0, 0.2)], 10, "leather")
    wrap_grip(b, -0.035, 0.18, 0.0133, 0.0016, 0.012, "leather", cols=10, rows=120, layers=1.0)
    for k in range(5):
        zc = -0.02 + k * 0.045
        lathe(b, [(0.013, zc - 0.005), (0.0145, zc - 0.003), (0.0145, zc + 0.003), (0.013, zc + 0.005)], 10, "leather2")
    lathe(b, [(0.0, -0.066), (0.009, -0.064), (0.0155, -0.055), (0.016, -0.045), (0.012, -0.036), (0.0, -0.034)], 10, "knob")
    lathe(b, [(0.0, 0.178), (0.012, 0.178), (0.0098, 0.192), (0.0088, 0.2), (0.0, 0.2)], 10, "leather2")
    uc = Part("kamci_uc"); uc.cur_role = "tip"
    lathe(uc, [(0.0, -0.011), (0.008, -0.008), (0.011, 0.0), (0.008, 0.008), (0.0, 0.011)], 10, "knob", M=tr(0, -0.01, 0) @ rotX(-90))
    sweep(uc, [V3(0, -0.02, 0), V3(0.002, -0.05, 0), V3(0.006, -0.085, 0.002), V3(0.012, -0.12, 0.004)], [0.006, 0.0045, 0.003, 0.0008],
          "tail", segs=6, cap0=True)
    pu = Proxy()
    pu.add("sphere", (0, -0.01, 0), (0.022, 0.022, 0.022), seg=6, role="tip")
    pu.add("cone", (0, -0.07, 0), (0.012, 0.1, 0.012), (180, 0, 0), 5, "tip")
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.08), (0.026, 0.24, 0.026), (90, 0, 0), 8, "grip")
    for k in range(5):
        pr.add("cyl", (0, 0, -0.02 + k * 0.045), (0.029, 0.01, 0.029), (90, 0, 0), 8, "grip")
    pr.add("sphere", (0, 0, -0.05), (0.032, 0.032, 0.032), seg=8, role="grip")
    finish_weapon("kamci", b, A, pr, blade_roles=("grip",), grip_roles=("grip",),
                  extra_glbs=[rope_seg("kamci_ip", 0.009, 0.13, "leather2", strands=4, twist=1.5), ("kamci_uc", uc, pu)],
                  notes="kamçı sapı: deri sarımlı, beş deri bilezik, topuz; örgü kamçı parçası kamci_ip ve uç (düğüm + incelen kuyruk) kamci_uc ayrı glb",
                  sources=KAMCI_SRC)


# ------------------------------------------------------------------ flail (+ flail_bas)
def flail():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.33, 0.2, 0.12), "period": 6.0}, 300, 200)
    A.add("band", "tape", {"color": (0.13, 0.1, 0.08), "dirt": 0.3, "period": 3.0}, 200, 100)
    A.add("iron", "iron", {"color": (0.2, 0.2, 0.23), "rust": 0.9, "rough": 0.45}, 300, 160)
    b = Part("flail"); b.cur_role = "grip"
    staff(b, -0.2, 0.3, 0.018, 0.0175, "wood", segs=10, round_end=False)
    for z in (-0.19, -0.1, 0.0, 0.1):
        lathe(b, [(0.018, z - 0.006), (0.02, z - 0.004), (0.02, z + 0.004), (0.018, z + 0.006)], 10, "band")
    b.cur_role = "fitting"
    ferrule(b, 0.27, 0.31, 0.022, "iron")
    torus(b, 0.007, 0.0028, "iron", M=tr(0, 0, 0.318) @ rotY(90), segs=10, tsegs=5)
    lathe(b, [(0.0, -0.235), (0.012, -0.232), (0.022, -0.22), (0.025, -0.208), (0.02, -0.192), (0.0, -0.19)], 10, "iron")
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.05), (0.036, 0.5, 0.036), (90, 0, 0), 8, "grip")
    for z in (-0.19, -0.1, 0.0, 0.1):
        pr.add("cyl", (0, 0, z), (0.04, 0.012, 0.04), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, 0.29), (0.044, 0.04, 0.044), (90, 0, 0), 8, "fitting")
    pr.add("sphere", (0, 0, -0.21), (0.05, 0.05, 0.05), seg=8, role="fitting")
    finish_weapon("flail", b, A, pr, blade_roles=("fitting",), grip_roles=("grip",),
                  extra_glbs=[torus_link("flail_halka", 0.024, 0.05, "iron", segs=18, tsegs=8)],
                  notes="topuzlu gürz (flail) sapı: ağaç, deri bağlar, demir başlık + zincir kulağı, dip topuzu; halka ayrı glb flail_halka",
                  sources=FLAIL_SRC)


def flail_bas():
    A = Atlas(512)
    A.add("iron", "iron", {"color": (0.17, 0.17, 0.2), "rust": 1.0, "rough": 0.5, "scratches": 40}, 400, 300)
    A.add("spike", "metal", {"color": (0.34, 0.34, 0.38), "rough": 0.38, "scratches": 40}, 300, 160)
    b = Part("flail_bas"); b.cur_role = "head"
    lathe(b, [(0.0, -0.11)] + [(0.11 * math.sin(math.pi * k / 12), -0.11 * math.cos(math.pi * k / 12)) for k in range(1, 12)] + [(0.0, 0.11)],
          18, "iron", M=rotX(90))
    pr = Proxy(); pr.add("sphere", (0, 0, 0), (0.22, 0.22, 0.22), seg=12, role="head")
    for i in range(14):
        y = 1.0 - (i + 0.5) / 14.0 * 2.0
        r = math.sqrt(max(0.0, 1.0 - y * y)); a = i * 2.399
        d = Vector((math.cos(a) * r, y, math.sin(a) * r)).normalized()
        if d.z < -0.82:
            continue
        cone_at(b, tuple(d * 0.098), tuple(d), 0.09, 0.024, "spike", segs=6, base_back=0.0)
        xn = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
        pr.add_basis("cone", [tuple(xn * 0.052), tuple(d * 0.095), tuple(xn.cross(d) * 0.052)], tuple(d * 0.138), 5, "head")
    # zincir kulağı (-z yönünde, zincirin girdiği yer)
    torus(b, 0.014, 0.004, "spike", M=tr(0, 0, -0.118) @ rotY(90), segs=12, tsegs=6)
    finish_weapon("flail_bas", b, A, pr, blade_roles=("head",), grip_roles=("head",),
                  notes="gürz başı: dövme demir küre, 13 dört-altı yüzlü diken, zincir kulağı (-z)", sources=[])


# ------------------------------------------------------------------ kusari_fundo
def kusari_fundo():
    A = Atlas(512)
    A.add("iron", "iron", {"color": (0.24, 0.25, 0.28), "rust": 0.9, "rough": 0.45, "scratches": 40}, 300, 200)
    A.add("dark", "iron", {"color": (0.13, 0.13, 0.15), "rust": 0.5}, 200, 120)
    A.add("chain", "iron", {"color": (0.2, 0.2, 0.22), "rust": 0.8}, 200, 80)
    b = Part("kusari_fundo"); b.cur_role = "grip"
    lathe(b, [(0.0, -0.035), (0.024, -0.035), (0.029, -0.03), (0.029, 0.09), (0.024, 0.095), (0.0, 0.095)], 8, "iron",
          sharp_rows=(1, 4))
    for z in (-0.03, 0.09):
        lathe(b, [(0.0, z - 0.008), (0.031, z - 0.008), (0.033, z - 0.006), (0.033, z + 0.006), (0.031, z + 0.008), (0.0, z + 0.008)], 8,
              "dark", sharp_rows=(1, 2, 3, 4))
    torus(b, 0.023, 0.0025, "dark", M=tr(0, 0, -0.06), segs=16, tsegs=6, sx=1.0, sy=0.45)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.03), (0.058, 0.13, 0.058), (90, 0, 0), 8, "grip")
    for z in (-0.03, 0.09):
        pr.add("cyl", (0, 0, z), (0.066, 0.016, 0.066), (90, 0, 0), 8, "grip")
    pr.add("torus", (0, 0, -0.06), (0.05, 0.05, 0.05), (90, 0, 0), 8, "grip")
    finish_weapon("kusari_fundo", b, A, pr, blade_roles=("grip",), grip_roles=("grip",),
                  extra_glbs=[torus_link("kusari_fundo_halka", 0.014, 0.026, "chain")],
                  notes="kusari-fundo ağırlığı: sekizgen dövme demir çubuk, iki bilezik, zincir kulağı; halka ayrı glb kusari_fundo_halka",
                  sources=[RB + "kusari_fundo/Manriki.JPG"])


# ------------------------------------------------------------------ kusari_fubo (+ kusari_fubo_can)
def kusari_fubo():
    A = Atlas(512)
    A.add("red", "lacquer", {"color": (0.45, 0.16, 0.2), "rough": 0.28}, 300, 200)
    A.add("gold", "gold", {"color": (0.76, 0.66, 0.36), "period": 6.0}, 300, 160)
    A.add("chain", "iron", {"color": (0.1, 0.1, 0.12), "rust": 0.5}, 200, 80)
    b = Part("kusari_fubo"); b.cur_role = "grip"
    staff(b, -0.13, 0.23, 0.025, 0.0245, "red", segs=12, round_end=False)
    lathe(b, [(0.0, -0.2), (0.022, -0.2), (0.028, -0.19), (0.028, -0.125), (0.025, -0.12), (0.0, -0.12)], 12, "gold", sharp_rows=(2, 3))
    lathe(b, [(0.0, 0.225), (0.022, 0.225), (0.022, 0.23), (0.022, 0.29), (0.018, 0.295), (0.0, 0.295)], 12, "gold", sharp_rows=(3,))
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.05), (0.05, 0.36, 0.05), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, -0.16), (0.056, 0.08, 0.056), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, 0.26), (0.044, 0.07, 0.044), (90, 0, 0), 8, "grip")
    # oyundaki halka: torus (0.065, 0.09, 0.03) -> x yarı 0,0325, z yarı 0,015 oval, eksen Y
    lk = Part("kusari_fubo_halka"); lk.cur_role = "link"
    torus(lk, 0.0225, 0.0035, "chain", M=rotX(90), segs=16, tsegs=6, sx=1.29, sy=0.5)
    plk = Proxy(); plk.add("torus", (0, 0, 0), (0.065, 0.09, 0.03), seg=8, role="link")
    finish_weapon("kusari_fubo", b, A, pr, blade_roles=("grip",), grip_roles=("grip",),
                  extra_glbs=[("kusari_fubo_halka", lk, plk)],
                  notes="kusari-fūbō sapı: kızıl lake, pirinç başlıklar; oval zincir halkası ayrı glb kusari_fubo_halka",
                  sources=["refs/kusari_fubo/Chain_Wind_Staff.png"])


def kusari_fubo_can():
    A = Atlas(512)
    A.add("blk", "iron", {"color": (0.08, 0.08, 0.1), "rust": 0.5, "rough": 0.45, "scratches": 40}, 300, 200)
    A.add("mark", "metal", {"color": (0.42, 0.42, 0.46), "rough": 0.35}, 150, 80)
    b = Part("kusari_fubo_can"); b.cur_role = "head"
    # frustum (alt r .5 üst r .36, h 1) x (0.11, 0.13, 0.11), rot -90 X: alt (geniş) uç -z... oyunda +Y -> +z? rot(-90) Y -> -z
    lathe(b, [(0.0, 0.0), (0.055, 0.0), (0.056, 0.006), (0.05, 0.04), (0.042, 0.1), (0.0396, 0.13)], 14, "blk", sharp_rows=(1,))
    lathe(b, [(0.0396, 0.13), (0.045, 0.135), (0.04, 0.148), (0.022, 0.153), (0.0, 0.155)], 14, "blk")
    bbox(b, (0.03, 0.03, 0.08), (0.008, 0.012, 0.07), "mark", "mark", bev=0.0015, axis="x")
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.065), (0.11, 0.13, 0.11), (-90, 0, 0), 10, "head")
    pr.add("sphere", (0, 0, 0.13), (0.11, 0.11, 0.05), seg=10, role="head")
    finish_weapon("kusari_fubo_can", b, A, pr, blade_roles=("head",), grip_roles=("head",),
                  notes="kusari-fūbō çanı: kara dökme demir, koni gövde + kubbe, yan işaret plakası", sources=[])


# ------------------------------------------------------------------ kusarigama zinciri (halka + çan ağırlık)
def kusarigama_agirlik():
    A = Atlas(512)
    A.add("dpur", "iron", {"color": (0.13, 0.11, 0.19), "rust": 0.4, "rough": 0.42, "metal": 0.8}, 300, 200)
    A.add("chain", "iron", {"color": (0.12, 0.11, 0.15), "rust": 0.6}, 200, 80)
    b = Part("kusarigama_agirlik"); b.cur_role = "head"
    # dört yüzlü çan (oyunda y ekseni, aşağı genişler): frustum (0.1, 0.085, 0.1) y=-0.045, 45° döndürülmüş
    M = tr(0, -0.045, 0) @ rotX(90) @ rotZ(45)
    lathe(b, [(0.0, 0.0425), (0.036, 0.0425), (0.05, -0.0425), (0.0, -0.0425)], 4, "dpur", M=M, sharp_rows=(1, 2))
    bbox(b, (0, 0, 0), (0.04, 0.016, 0.04), "dpur", "dpur", bev=0.002, axis="y")
    torus(b, 0.0085, 0.0025, "chain", M=tr(0, 0.018, 0), segs=12, tsegs=6)
    pr = Proxy()
    pr.add("cyl", (0, -0.045, 0), (0.1, 0.085, 0.1), (0, 45, 0), 4, "head")
    pr.add("box", (0, 0, 0), (0.04, 0.016, 0.04), role="head")
    pr.add("torus", (0, 0.018, 0), (0.022, 0.022, 0.022), (90, 0, 0), 8, "head")
    finish_weapon("kusarigama_agirlik", b, A, pr, blade_roles=("head",), grip_roles=("head",), plate_y=True,
                  extra_glbs=[torus_link("kusarigama_halka", 0.012, 0.022, "chain"), torus_link("nunchaku_halka", 0.005, 0.01, "chain")],
                  notes="kusarigama zinciri: zincir ucundaki dört yüzlü çan ağırlık (oyundaki çerçeve: y ekseni, aşağı); halkalar ayrı glb "
                        "kusarigama_halka ve nunchaku_halka (nunchaku / sansetsukon zinciri)",
                  sources=[RB + "kusarigama/Kusarigama-crop.jpg", "refs/kusarigama_bel/Kusarigama.png"])


BUILDERS = {"johyo": johyo, "johyo_dart": johyo_dart, "kamci": kamci, "flail": flail, "flail_bas": flail_bas,
            "kusari_fundo": kusari_fundo, "kusari_fubo": kusari_fubo, "kusari_fubo_can": kusari_fubo_can,
            "kusarigama_agirlik": kusarigama_agirlik}
for _k in ("zincirli_kunai", "zk_ucu"):
    BUILDERS[_k] = (lambda k=_k: zincirli_kunai_variant(k))
