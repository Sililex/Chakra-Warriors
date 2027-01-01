"""CW03 mobilya: depolama grubu (cab case chest jar scroll shelf trunk family).
Ön = +Y (kapak / göz / çekmece yüzü). Raflar tek mesh. Varyantlar ayrı glb:
  cab: f_cab (_v1 krem), f_cab_v2 (çivit), f_cab_v3 (yosun) — kanat + tutacak malzemesi M_cab_v1 / M_cab_pull_v1 değişir
  shelf: f_shelf (orta doluluk), f_shelf_low (az), f_shelf_full (dolu) — aynı çerçeve / çarpışma
  family: f_family_child / _student / _adult / _elder — aynı 0,62 x 0,32 yuva tablası
  blender -b --python f_storage.py -- [id ...]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def start(id_):
    K.reset()
    return K.root("f_" + id_), F.M()


def plinth(r, m, w, d, h=0.08, y=0.0):
    F.B(r, "plinth", (0, y, 0.015 + (h - 0.015) / 2), (w, d, h - 0.015), m["wd"])
    F.B(r, "plinth_ct", (0, y, 0.0075), (w, d, 0.015), m["ct"])


def b_cab():
    r, m = start("cab")
    W, D, H = 1.45, 0.58, 1.95
    pv = [K.mat("M_cab_v1", (0.90, 0.85, 0.72)), K.mat("M_cab_v2", (0.50, 0.58, 0.70)), K.mat("M_cab_v3", (0.60, 0.66, 0.50))]
    hv = [K.mat("M_cab_pull_v1", (0.66, 0.20, 0.15)), K.mat("M_cab_pull_v2", (0.82, 0.62, 0.25)), K.mat("M_cab_pull_v3", (0.25, 0.32, 0.50))]
    PL = 0.08
    plinth(r, m, W - 0.04, D - 0.06, PL, y=-0.01)
    F.B(r, "body", (0, -0.03, PL + (H - PL - 0.04) / 2), (W - 0.02, D - 0.08, H - PL - 0.04), m["wm"])
    F.B(r, "back", (0, -D / 2 + 0.01, PL + (H - PL) / 2), (W, 0.02, H - PL), m["wd"])
    F.B(r, "top", (0, 0, H - 0.02), (W, D, 0.04), m["wl"], 0.006)
    for s in (-1, 1):
        F.B(r, "side%d" % s, (s * (W / 2 - 0.0125), 0, PL + (H - PL - 0.04) / 2), (0.025, D, H - PL - 0.04), m["wm"])
    # ray izleri: üst ve alt çift oluk (kanatlar oluk içinde kayar)
    z0, z1 = PL + 0.03, H - 0.07
    for z in (PL + 0.015, H - 0.055):
        F.B(r, "track%.2f" % z, (0, D / 2 - 0.035, z), (W - 0.05, 0.07, 0.03), m["wd"])
    dw = (W - 0.05) / 2 + 0.02
    for i, (x, y) in enumerate(((-(W - 0.05) / 4 - 0.005, D / 2 - 0.05), ((W - 0.05) / 4 + 0.005, D / 2 - 0.022))):
        F.B(r, "door%d_frame" % i, (x, y, (z0 + z1) / 2), (dw, 0.022, z1 - z0), m["wd"], 0.003)
        F.B(r, "door%d_panel" % i, (x, y + 0.004, (z0 + z1) / 2), (dw - 0.06, 0.018, z1 - z0 - 0.06), pv[0])
        F.B(r, "door%d_rail" % i, (x, y + 0.006, (z0 + z1) / 2 + 0.25), (dw - 0.06, 0.016, 0.025), m["wd"])
        # renkli gömme tutacak (hikite): kanadın dış kenarına yakın
        px = x + (-1 if i == 0 else 1) * (dw / 2 - 0.08)   # dış kenara yakın
        K.cyl(r, "pull%d_ring" % i, (px, y + 0.013, 1.0), 0.032, 0.004, m["ct"], segs=12, axis='Y')
        K.cyl(r, "pull%d" % i, (px, y + 0.0145, 1.0), 0.022, 0.004, hv[0], segs=12, axis='Y')
    F.col_full(r, "cab", W, D, H)
    F.fin(r, "f_cab", variants={"v2": {"M_cab_v1": pv[1], "M_cab_pull_v1": hv[1]},
                                "v3": {"M_cab_v1": pv[2], "M_cab_pull_v1": hv[2]}})


def b_case():
    r, m = start("case")
    W, D, H = 1.7, 0.48, 1.65
    PL = 0.08
    plinth(r, m, W - 0.04, D - 0.06, PL, y=-0.01)
    F.B(r, "back", (0, -D / 2 + 0.015, PL + (H - PL) / 2), (W - 0.04, 0.03, H - PL), m["ct"])      # koyu arka
    F.B(r, "top", (0, 0, H - 0.025), (W, D, 0.05), m["wd"], 0.006)
    for s in (-1, 1):
        F.B(r, "side%d" % s, (s * (W / 2 - 0.02), 0, PL + (H - PL - 0.05) / 2), (0.04, D, H - PL - 0.05), m["wm"])
    F.B(r, "bottom", (0, 0, PL + 0.015), (W - 0.08, D, 0.03), m["wm"])
    ZM = 0.92
    F.B(r, "mid", (0, 0, ZM), (W - 0.08, D, 0.035), m["wm"])
    F.B(r, "shelf", (0, -0.03, 1.27), (W - 0.08, D - 0.1, 0.025), m["wm"])
    # üst sergi nişi: koyu arka önünde sergilenen eşya (düz ton bloklar)
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        F.B(r, "stand%d" % i, (x, -0.05, ZM + 0.0175 + 0.03), (0.30, 0.16, 0.06), m["wd"])
        F.B(r, "blade%d" % i, (x, -0.05, ZM + 0.0175 + 0.12), (0.38, 0.025, 0.03), m["metal"], rot=(0, 0.08 * (i - 1), 0))
    for i, x in enumerate((-0.5, 0.05, 0.5)):
        K.cyl(r, "obj%d" % i, (x, -0.06, 1.2825 + 0.09), 0.06, 0.18, [m["clay"], m["ceramic"], m["clay_d"]][i], segs=10)
    # alt bölüm: iki opak sürgü panel (çift ray)
    z0, z1 = PL + 0.03, ZM - 0.0175
    for z in (z0 - 0.005, z1 - 0.01):
        F.B(r, "track%.2f" % z, (0, D / 2 - 0.035, z), (W - 0.08, 0.07, 0.02), m["wd"])
    dw = (W - 0.08) / 2 + 0.02
    for i, (x, y) in enumerate(((-(W - 0.08) / 4 - 0.005, D / 2 - 0.05), ((W - 0.08) / 4 + 0.005, D / 2 - 0.022))):
        F.B(r, "door%d_frame" % i, (x, y, (z0 + z1) / 2), (dw, 0.022, z1 - z0 - 0.02), m["wd"], 0.003)
        F.B(r, "door%d_panel" % i, (x, y + 0.004, (z0 + z1) / 2), (dw - 0.06, 0.018, z1 - z0 - 0.08), m["linen"])
        px = x + (dw / 2 - 0.08) * (-1 if i == 0 else 1)
        F.B(r, "pull%d" % i, (px, y + 0.0135, (z0 + z1) / 2), (0.025, 0.004, 0.12), m["ct"])
    # ön kenar kasası (üst niş çerçevesi)
    F.B(r, "lintel", (0, D / 2 - 0.02, H - 0.08), (W - 0.08, 0.04, 0.06), m["wm"])
    F.col_full(r, "case", W, D, H)
    F.fin(r, "f_case")


def b_chest():
    r, m = start("chest")
    W, D, H = 1.15, 0.62, 0.68
    for s in (-1, 1):   # alçak kızak ayaklar
        F.B(r, "run%d" % s, (s * 0.45, 0, 0.015 + 0.0225), (0.1, D - 0.04, 0.045), m["wd"])
        F.B(r, "run_ct%d" % s, (s * 0.45, 0, 0.0075), (0.1, D - 0.06, 0.015), m["ct"])
    LID = 0.10
    F.B(r, "body", (0, 0, 0.06 + (H - LID - 0.06) / 2), (W - 0.03, D - 0.03, H - LID - 0.06), m["wm"], 0.012)
    F.B(r, "lid", (0, 0, H - LID / 2), (W - 0.01, D - 0.01, LID - 0.006), m["wm"], 0.015)
    F.B(r, "seam", (0, 0, H - LID - 0.002), (W - 0.04, D - 0.04, 0.01), m["ct"])
    # iki dış şerit (sarar: ön - üst - arka)
    for x in (-0.33, 0.33):
        F.B(r, "band_f%.2f" % x, (x, D / 2 + 0.002 - 0.015, (0.06 + H) / 2), (0.06, 0.008, H - 0.06), m["wd"])
        F.B(r, "band_b%.2f" % x, (x, -D / 2 - 0.002 + 0.015, (0.06 + H) / 2), (0.06, 0.008, H - 0.06), m["wd"])
        F.B(r, "band_t%.2f" % x, (x, 0, H + 0.001), (0.06, D - 0.02, 0.006), m["wd"])
    # aşınmış köşeler: açık ton köşe takozları (boya aşınmış, ahşap görünüyor)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.08, H - 0.03):
                F.B(r, "corner%d%d%.2f" % (sx, sy, z), (sx * (W / 2 - 0.035), sy * (D / 2 - 0.035), z), (0.075, 0.075, 0.05), m["wl"], 0.012)
    # ön kilit dili + yan kulplar
    F.B(r, "hasp", (0, D / 2 - 0.008, H - LID - 0.02), (0.08, 0.012, 0.12), m["metal"])
    K.cyl(r, "lock", (0, D / 2, H - LID - 0.06), 0.022, 0.012, m["brass"], segs=8, axis='Y')
    for s in (-1, 1):
        F.B(r, "handle%d" % s, (s * (W / 2 - 0.008), 0, H - 0.22), (0.018, 0.20, 0.03), m["metal"])
    F.col_full(r, "chest", W, D, H)
    F.fin(r, "f_chest")


def jar_a(r, n, x, y, z, m, lab):   # uzun boyunlu şişe
    A.lathe(r, n, [(0.0, z), (0.06, z), (0.07, z + 0.12), (0.065, z + 0.2), (0.03, z + 0.25), (0.03, z + 0.29), (0.0, z + 0.29)], m, segs=8, center=(x, y, 0))
    F.B(r, n + "_lab", (x, y + 0.066, z + 0.11), (0.07, 0.006, 0.07), lab)


def jar_b(r, n, x, y, z, m, lab, mlid):   # bodur yuvarlak kavanoz + kapak
    A.lathe(r, n, [(0.0, z), (0.07, z), (0.1, z + 0.08), (0.09, z + 0.16), (0.06, z + 0.18), (0.0, z + 0.18)], m, segs=8, center=(x, y, 0))
    A.lathe(r, n + "_lid", [(0.0, z + 0.175), (0.065, z + 0.175), (0.065, z + 0.205), (0.0, z + 0.215)], mlid, segs=8, center=(x, y, 0), smooth=False)
    F.B(r, n + "_lab", (x, y + 0.095, z + 0.08), (0.08, 0.006, 0.05), lab)


def jar_c(r, n, x, y, z, m, lab, mlid):   # silindir teneke kutu
    A.lathe(r, n, [(0.0, z), (0.075, z), (0.075, z + 0.24), (0.0, z + 0.24)], m, segs=8, center=(x, y, 0), smooth=False)
    A.lathe(r, n + "_lid", [(0.0, z + 0.24), (0.079, z + 0.24), (0.079, z + 0.27), (0.0, z + 0.27)], mlid, segs=8, center=(x, y, 0), smooth=False)
    F.B(r, n + "_lab", (x, y + 0.076, z + 0.12), (0.09, 0.006, 0.09), lab)


def b_jar():
    r, m = start("jar")
    W, D, H = 1.6, 0.38, 1.85
    for s in (-1, 1):
        F.leg(r, "post%d" % s, s * (W / 2 - 0.025), 0, 0.05, D, H - 0.03, m["wm"], m["ct"])
    F.B(r, "top", (0, 0, H - 0.015), (W, D, 0.03), m["wd"], 0.004)
    F.B(r, "back", (0, -D / 2 + 0.01, H / 2 + 0.03), (W - 0.1, 0.02, H - 0.06), m["wd"])
    zs = [0.08, 0.52, 0.96, 1.40]      # dört raf
    for i, z in enumerate(zs):
        F.B(r, "shelf%d" % i, (0, 0.005, z - 0.0125), (W - 0.1, D - 0.03, 0.025), m["wm"])
        F.B(r, "lip%d" % i, (0, D / 2 - 0.01, z + 0.01), (W - 0.1, 0.012, 0.025), m["wd"])   # kayma çıtası
    rnd = random.Random(7)
    mats = [m["clay"], m["ceramic"], m["clay_d"], m["stone"]]
    for i, z in enumerate(zs):
        x = -0.68
        k = 0
        while x < 0.62:
            t = rnd.choice("abc")
            mm = rnd.choice(mats)
            if t == "a":
                jar_a(r, "j%d_%d" % (i, k), x + 0.07, 0.0, z, mm, m["paper"]); x += 0.17
            elif t == "b":
                jar_b(r, "j%d_%d" % (i, k), x + 0.1, 0.0, z, mm, m["paper"], m["wd"]); x += 0.23
            else:
                jar_c(r, "j%d_%d" % (i, k), x + 0.08, 0.0, z, mm, m["paper"], m["wd"]); x += 0.19
            x += rnd.uniform(0.01, 0.06)
            k += 1
    F.col_full(r, "jar", W, D, H)
    F.fin(r, "f_jar")


def b_scroll():
    r, m = start("scroll")
    W, D, H = 1.6, 0.46, 1.85
    T = 0.03
    for s in (-1, 1):
        F.leg(r, "side%d" % s, s * (W / 2 - T / 2), 0, T, D, H, m["wm"], m["ct"])
    for i, x in enumerate((-W / 6, W / 6)):
        F.B(r, "vdiv%d" % i, (x, 0, (0.06 + H) / 2), (0.025, D - 0.01, H - 0.06), m["wm"])
    zs = [0.06, 0.95, H - 0.02]
    for i, z in enumerate(zs):
        F.B(r, "hb%d" % i, (0, 0, z), (W, D, 0.035), m["wd"] if i != 1 else m["wm"], 0.004)
    F.B(r, "back", (0, -D / 2 + 0.01, H / 2), (W - 0.04, 0.02, H - 0.06), m["wd"])
    F.B(r, "kick_ct", (0, 0, 0.0075), (W - 0.06, D - 0.04, 0.015), m["ct"])
    F.B(r, "kick", (0, 0, 0.03), (W - 0.06, D - 0.04, 0.03), m["wd"])
    covers = [m["paper"], m["red"], m["indigo"], m["green"], m["linen"]]
    rnd = random.Random(5)
    RR, L = 0.055, 0.40
    cw = W / 3
    for c in range(3):
        for rw, zb in enumerate((0.0775, 0.9675)):
            cx = -W / 2 + cw * (c + 0.5)
            pos = [(-0.165, 0), (-0.055, 0), (0.055, 0), (0.165, 0), (-0.11, 1), (0.0, 1), (0.11, 1), (-0.055, 2), (0.055, 2)]
            nmax = rnd.choice((7, 8, 9))
            for k, (dx, lv) in enumerate(pos[:nmax]):
                x = cx + dx + rnd.uniform(-0.006, 0.006)
                z = zb + RR + lv * RR * 1.73
                y = 0.0 + rnd.uniform(-0.02, 0.0)
                cm = rnd.choice(covers)
                K.cyl(r, "sc%d%d_%d" % (c, rw, k), (x, y, z), RR, L, cm, segs=6, axis='Y', cap=False)
                K.cyl(r, "sc%d%d_%d_p" % (c, rw, k), (x, y + L / 2 - 0.004, z), RR * 0.9, 0.012, m["paper"], segs=6, axis='Y')   # kâğıt halka
                K.cyl(r, "sc%d%d_%d_c" % (c, rw, k), (x, y + L / 2 + 0.006, z), 0.014, 0.012, m["wd"], segs=4, axis='Y')      # çekirdek çubuk
    F.col_full(r, "scroll", W, D, H)
    F.fin(r, "f_scroll")


def b_shelf():
    for fill, suffix, seed in ((0.62, "", 11), (0.33, "_low", 12), (0.94, "_full", 13)):
        r, m = start("shelf" + suffix)
        W, D, H = 1.65, 0.45, 1.93
        HF = 1.80          # çerçeve; üstteki eşya düzensiz sınırla 1,93'e kadar
        T = 0.03
        for s in (-1, 1):
            F.leg(r, "side%d" % s, s * (W / 2 - T / 2), 0, T, D, HF, m["wm"], m["ct"])
        F.B(r, "back", (0, -D / 2 + 0.01, HF / 2), (W - 0.04, 0.02, HF), m["wd"])
        zs = [0.06, 0.40, 0.74, 1.08, 1.42, HF - 0.015]
        for i, z in enumerate(zs):
            F.B(r, "sh%d" % i, (0, 0, z), (W - 2 * T + (0.06 if i == len(zs) - 1 else 0), D - 0.02, 0.03), m["wd"] if i == len(zs) - 1 else m["wm"], 0.003)
        F.B(r, "kick", (0, 0.0, 0.0225), (W - 0.06, D - 0.06, 0.015), m["wd"])
        rnd = random.Random(seed)
        bm = [m["linen"], m["paper"], m["indigo"], m["wd"], m["red"], m["wl"], m["green"]]
        levels = [(zs[i] + 0.015, zs[i + 1] - 0.015) for i in range(len(zs) - 1)] + [(HF, H)]
        for li, (z0, z1) in enumerate(levels):
            top = li == len(levels) - 1
            x = -W / 2 + T + 0.01
            k = 0
            while x < W / 2 - T - 0.05:
                if rnd.random() > fill:
                    x += rnd.uniform(0.05, 0.2); continue
                kind = rnd.random()
                mm = rnd.choice(bm)
                if kind < 0.55 and not top:          # dik klasör sırası
                    n = rnd.randint(3, 7)
                    for j in range(n):
                        w = rnd.uniform(0.035, 0.07)
                        h = min(z1 - z0 - 0.02, rnd.uniform(0.24, 0.31))
                        if x + w > W / 2 - T - 0.01:
                            break
                        F.B(r, "f%d_%d_%d" % (li, k, j), (x + w / 2, 0.02, z0 + h / 2), (w - 0.004, D - 0.1, h), rnd.choice(bm) if j % 2 else mm)
                        x += w
                elif kind < 0.8:                      # yatık kâğıt yığını
                    w = rnd.uniform(0.22, 0.32)
                    h = rnd.uniform(0.04, 0.12) if not top else rnd.uniform(0.03, H - HF - 0.005)
                    if x + w > W / 2 - T - 0.01:
                        break
                    F.B(r, "p%d_%d" % (li, k), (x + w / 2, 0.03, z0 + h / 2), (w, D - 0.14, h), m["paper"], rot=(0, 0, rnd.uniform(-0.05, 0.05)))
                    if h > 0.05:
                        F.B(r, "pt%d_%d" % (li, k), (x + w / 2, 0.03, z0 + h * 0.6), (0.012, D - 0.13, 0.008), m["red"])   # bağ ipi
                    x += w + 0.01
                else:                                 # belge kutusu
                    w = rnd.uniform(0.2, 0.3)
                    h = rnd.uniform(0.14, 0.22) if not top else rnd.uniform(0.06, H - HF - 0.005)
                    if x + w > W / 2 - T - 0.01:
                        break
                    F.B(r, "b%d_%d" % (li, k), (x + w / 2, 0.02, z0 + h / 2), (w, D - 0.1, h), mm, 0.004)
                    x += w + 0.01
                k += 1
                x += rnd.uniform(0.0, 0.04)
        F.col_full(r, "shelf", W, D, HF)
        F.fin(r, "f_shelf" + suffix, render=(suffix == ""))


def b_trunk():
    r, m = start("trunk")
    W, D, H = 1.18, 0.48, 0.52
    cl = K.mat("M_ftrunk_cloth", (0.46, 0.30, 0.24))
    for s in (-1, 1):   # iki ahşap ayak (kızak)
        F.B(r, "foot%d" % s, (s * 0.42, 0, 0.015 + 0.0275), (0.09, D, 0.055), m["wd"], 0.006)
        F.B(r, "foot_ct%d" % s, (s * 0.42, 0, 0.0075), (0.09, D - 0.02, 0.015), m["ct"])
    o = F.B(r, "body", (0, -0.01, 0.07 + (H - 0.07) / 2), (W, D - 0.04, H - 0.07), cl)
    F.bv(o, 0.03, 2)
    F.B(r, "seam", (0, -0.01, H - 0.09), (W + 0.004 - 0.01, D - 0.036, 0.012), m["linen"])     # kapak dikiş bandı
    # ön (+Y) bağ: kuşak + düğüm
    F.B(r, "tie_v", (0, D / 2 - 0.026, (0.07 + H) / 2), (0.05, 0.014, H - 0.08), m["linen"])
    F.B(r, "tie_t", (0, 0, H + 0.002), (0.05, D - 0.04, 0.008), m["linen"])
    o = F.B(r, "knot", (0, D / 2 - 0.015, H - 0.13), (0.09, 0.03, 0.06), m["linen"])
    F.bv(o, 0.012, 2)
    F.col_full(r, "trunk", W, D, H)
    F.fin(r, "f_trunk")


def b_family():
    W, D, H = 0.62, 0.32, 0.45
    for stage in ("child", "student", "adult", "elder"):
        r, m = start("family_" + stage)
        # ortak yuva tablası (ders köşesindeki aynı yer, aynı ölçü)
        F.B(r, "tray", (0, 0, 0.0075 + 0.0125), (W, D, 0.025), m["wm"], 0.004)
        F.B(r, "tray_ct", (0, 0, 0.004), (W - 0.02, D - 0.02, 0.008), m["ct"])
        z = 0.025
        if stage == "child":
            # oyuncak kutusu (açık) + oyuncaklar + büyüme çizgisi çubuğu
            bx = -0.08
            F.B(r, "box_b", (bx, 0, z + 0.005), (0.40, 0.28, 0.01), m["wl"])
            for s in (-1, 1):
                F.B(r, "box_x%d" % s, (bx + s * 0.195, 0, z + 0.1), (0.01, 0.28, 0.2), m["wl"])
                F.B(r, "box_y%d" % s, (bx, s * 0.135, z + 0.1), (0.38, 0.01, 0.2), m["wl"])
            F.B(r, "box_band", (bx, 0.141, z + 0.15), (0.38, 0.004, 0.04), m["red"])
            A.lathe(r, "ball", [(0.0, z + 0.12), (0.045, z + 0.135), (0.065, z + 0.18), (0.045, z + 0.225), (0.0, z + 0.24)], m["red"], segs=8, center=(bx - 0.08, 0.02, 0))
            A.lathe(r, "top_toy", [(0.0, z + 0.14), (0.05, z + 0.2), (0.05, z + 0.215), (0.012, z + 0.23), (0.012, z + 0.27), (0.0, z + 0.27)], m["indigo"], segs=8, center=(bx + 0.07, -0.03, 0))
            F.B(r, "toy_block", (bx + 0.08, 0.06, z + 0.18), (0.08, 0.08, 0.08), m["green"], rot=(0, 0, 0.4))
            # büyüme çizgisi: çentikli boy çubuğu, çentikler farklı yükseklikte
            F.B(r, "grow", (0.24, -0.08, z + 0.21), (0.06, 0.02, 0.42), m["wl"], 0.003)
            for k, hz in enumerate((0.12, 0.19, 0.25, 0.30, 0.36, 0.40)):
                F.B(r, "notch%d" % k, (0.24 - 0.01 * (k % 2), -0.069, z + hz), (0.04 - 0.01 * (k % 2), 0.003, 0.006), m["ink"])
        elif stage == "student":
            for k in range(4):   # defter yığını
                F.B(r, "nb%d" % k, (-0.16, 0.01, z + 0.012 + k * 0.022), (0.21, 0.28, 0.02), [m["indigo"], m["paper"], m["green"], m["red"]][k], rot=(0, 0, 0.06 * (k - 1.5)))
            F.B(r, "pencil", (-0.15, 0.02, z + 0.1), (0.16, 0.01, 0.01), m["wl"], rot=(0, 0, 0.5))
            # okul çantası (yuvarlak gövde + kapak + askı)
            o = F.B(r, "bag", (0.13, -0.02, z + 0.13), (0.30, 0.13, 0.26), m["linen"]); F.bv(o, 0.03, 2)
            o = F.B(r, "flap", (0.13, 0.05, z + 0.20), (0.30, 0.02, 0.13), m["wm"]); F.bv(o, 0.008)
            F.B(r, "buckle", (0.13, 0.062, z + 0.15), (0.04, 0.006, 0.03), m["metal"])
            A.tube(r, "strap", [A.Vector((0.0 + 0.27 * t, -0.02, z + 0.26 + 0.14 * math.sin(math.pi * t))) for t in [i / 8 for i in range(9)]], 0.008, m["wm"], segs=4)
        elif stage == "adult":
            # görev evrakı: bağlı dosya yığını + rulo parşömen; hatıra: küçük çerçeve
            for k in range(5):
                F.B(r, "doc%d" % k, (-0.15, 0.0, z + 0.008 + k * 0.016), (0.24, 0.30, 0.015), [m["paper"], m["linen"]][k % 2], rot=(0, 0, 0.04 * (k - 2)))
            F.B(r, "doc_tie", (-0.15, 0.0, z + 0.045), (0.02, 0.31, 0.088), m["red"])
            K.cyl(r, "scroll", (0.02, 0.06, z + 0.04), 0.04, 0.26, m["paper"], segs=8, axis='X')
            K.cyl(r, "scroll_tie", (0.02, 0.06, z + 0.04), 0.042, 0.02, m["indigo"], segs=8, axis='X')
            F.B(r, "frame", (0.20, -0.06, z + 0.13), (0.18, 0.025, 0.24), m["wd"], 0.003, rot=(-0.18, 0, 0))
            F.B(r, "frame_pic", (0.20, -0.045, z + 0.131), (0.14, 0.01, 0.19), m["indigo"], rot=(-0.18, 0, 0))
            F.B(r, "frame_leg", (0.20, -0.12, z + 0.09), (0.03, 0.012, 0.18), m["wd"], rot=(0.35, 0, 0))
        else:
            # eski (koyu, solgun) çerçeve + ek minder + çay fincanı
            F.B(r, "oldframe", (-0.08, -0.03, z + 0.19), (0.30, 0.03, 0.38), m["wd"], 0.004, rot=(-0.15, 0, 0))
            F.B(r, "oldpic", (-0.08, -0.012, z + 0.191), (0.24, 0.01, 0.31), m["linen"], rot=(-0.15, 0, 0))
            F.B(r, "oldleg", (-0.08, -0.11, z + 0.15), (0.04, 0.015, 0.30), m["wd"], rot=(0.3, 0, 0))
            F.pillow(r, "cushion", 0.15, 0.03, z, 0.28, 0.26, 0.07, 0.008, m["indigo"], nx=4, ny=4, edge_drop=0.3)
            A.lathe(r, "cup", [(0.0, z), (0.025, z), (0.035, z + 0.06), (0.03, z + 0.06), (0.0, z + 0.01)], m["ceramic"], segs=8, center=(-0.22, 0.09, 0))
        F.fin(r, "f_family_" + stage)


F.run({"cab": b_cab, "case": b_case, "chest": b_chest, "jar": b_jar, "scroll": b_scroll, "shelf": b_shelf,
       "trunk": b_trunk, "family": b_family}, argv)
