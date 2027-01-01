"""Sandık + fıçı kümesi: 2 üst üste büyük sandık, 1 küçük sandık (kapağı aralık, içinde saman), 2 taru fıçı
(bambu çemberli, kapaklı) + biri yatık takozlu. Gerçek ayrıntı: sandık kenar çıtaları + çapraz destek, fıçı tahta
ayrımı (ince oluklar), çember, kapak tutamağı. Kaynak: refs/konoha_kat dükkân arkası / depo önü yığınları; koyu ve
açık ahşap. Orijin = kümenin zemin ortası. Çarpışma: her sandık / fıçı kendi kutusu-silindiri (-col).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "crates_barrels"
K.reset()
root = K.root(NAME)
m_crate = K.mat("M_wood_light", (0.70, 0.55, 0.36))
m_edge = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_dark = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_hoop = K.mat("M_bamboo_hoop", (0.62, 0.56, 0.34), rough=0.6)
m_straw = K.mat("M_straw", (0.85, 0.75, 0.45))
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))

def crate(name, c, s, rz=0.0, open_lid=False):
    cx, cy, cz = c
    o = K.box(root, name, c, (s[0] - 0.02, s[1] - 0.02, s[2] - 0.02), m_crate)
    o.rotation_euler = (0, 0, rz)
    objs = [o]
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    t = 0.05
    for sx in (-1, 1):            # dikey kenar çıtaları
        for sy in (-1, 1):
            objs.append(K.box(root, name + "_v%d%d" % (sx, sy), (cx + sx * (hx - t / 2), cy + sy * (hy - t / 2), cz), (t + 0.006, t + 0.006, s[2]), m_edge))
    for sz in (-1, 1):            # üst/alt çerçeve
        for sy in (-1, 1):
            objs.append(K.box(root, name + "_hx%d%d" % (sz, sy), (cx, cy + sy * (hy - t / 2), cz + sz * (hz - t / 2)), (s[0], t + 0.006, t + 0.006), m_edge))
        for sx in (-1, 1):
            objs.append(K.box(root, name + "_hy%d%d" % (sz, sx), (cx + sx * (hx - t / 2), cy, cz + sz * (hz - t / 2)), (t + 0.006, s[1], t + 0.006), m_edge))
    ang = math.atan2(s[2] - 2 * t, s[0] - 2 * t)
    for sy in (-1, 1):            # çapraz destek (ön/arka)
        objs.append(K.box(root, name + "_d%d" % sy, (cx, cy + sy * (hy - 0.01), cz), (math.hypot(s[0] - 2 * t, s[2] - 2 * t), 0.02, t * 0.9), m_edge, rot=(0, -ang * sy * 0 - ang, 0)))
    for k in range(1, 4):         # tahta aralığı (yan yüzlerde ince oluk çıtası)
        z = cz - hz + s[2] * k / 4
        for sx in (-1, 1):
            objs.append(K.box(root, name + "_g%d%d" % (k, sx), (cx + sx * (hx - 0.004), cy, z), (0.012, s[1] - 2 * t, 0.012), m_dark))
    m = A.merge(root, name + "_m", objs)
    m.name = name + "-col"
    return m

crate("crateA", (-0.55, 0.0, 0.35), (0.85, 0.7, 0.7))
crate("crateB", (-0.5, 0.05, 1.0), (0.65, 0.55, 0.6))
# küçük açık sandık: dört yan + taban + yan yatmış kapak + saman
SC = (0.35, -0.75, 0.22); S = (0.55, 0.42, 0.44)
parts = []
parts.append(K.box(root, "sc_floor", (SC[0], SC[1], 0.025), (S[0], S[1], 0.05), m_crate))
for sx in (-1, 1):
    parts.append(K.box(root, "sc_x%d" % sx, (SC[0] + sx * (S[0] / 2 - 0.015), SC[1], S[2] / 2), (0.03, S[1], S[2]), m_crate))
for sy in (-1, 1):
    parts.append(K.box(root, "sc_y%d" % sy, (SC[0], SC[1] + sy * (S[1] / 2 - 0.015), S[2] / 2), (S[0] - 0.06, 0.03, S[2]), m_crate))
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(K.box(root, "sc_e%d%d" % (sx, sy), (SC[0] + sx * (S[0] / 2 - 0.02), SC[1] + sy * (S[1] / 2 - 0.02), S[2] / 2), (0.045, 0.045, S[2]), m_edge))
for k in range(9):   # saman tutamları (ince kıvrık çubuk demeti)
    import random
    rnd = random.Random(k)
    p0 = (SC[0] + rnd.uniform(-0.2, 0.2), SC[1] + rnd.uniform(-0.14, 0.14), S[2] - 0.08)
    p1 = (p0[0] + rnd.uniform(-0.12, 0.12), p0[1] + rnd.uniform(-0.08, 0.08), S[2] + rnd.uniform(0.0, 0.06))
    parts.append(A.pipe(root, "straw%d" % k, p0, p1, 0.012, m_straw, segs=4))
parts.append(K.box(root, "straw_bed", (SC[0], SC[1], S[2] - 0.07), (S[0] - 0.07, S[1] - 0.07, 0.04), m_straw))
lid = K.box(root, "sc_lid", (SC[0] + S[0] / 2 + 0.05, SC[1], 0.24), (0.03, S[1], 0.48), m_crate, rot=(0, -0.25, 0))
parts.append(lid)
sm = A.merge(root, "crateS", parts)
K.box(root, "crateS_c", (SC[0], SC[1], S[2] / 2), S, m_crate).name = "crateS-colonly"

def barrel(name, base, r, h, lying=False):
    x, y, z = base
    prof = []
    n = 8
    for i in range(n + 1):
        t = i / n
        prof.append((r * (0.88 + 0.12 * math.sin(math.pi * t)), h * t))
    objs = [A.lathe(root, name + "_body", prof, m_crate, segs=18)]
    objs.append(A.lathe(root, name + "_lid", [(r * 0.86, h - 0.03), (r * 0.86, h + 0.005), (0.0, h + 0.005)], m_edge, segs=18))
    objs.append(K.box(root, name + "_grip", (0, 0, h + 0.03), (r * 0.9, 0.05, 0.04), m_dark))
    for hz in (0.1, 0.24, h - 0.24, h - 0.1):   # bambu çemberler (taga)
        t = hz / h
        rr = r * (0.88 + 0.12 * math.sin(math.pi * t)) + 0.012
        objs.append(A.lathe(root, name + "_hoop%d" % int(hz * 100), [(rr, hz - 0.03), (rr + 0.008, hz), (rr, hz + 0.03)], m_hoop, segs=18, cap=False))
    for k in range(18):   # tahta (kure) ayrım çizgileri
        a = 2 * math.pi * (k + 0.5) / 18
        objs.append(K.box(root, name + "_st%d" % k, (math.cos(a) * r * 0.995, math.sin(a) * r * 0.995, h / 2), (0.006, 0.008, h * 0.92), m_dark, rot=(0, 0, a)))
    m = A.merge(root, name, objs)
    if lying:
        m.rotation_euler = (math.pi / 2, 0, 0.4)
    m.location = (x, y, z)
    return m

barrel("barrelA", (0.55, 0.35, 0.0), 0.3, 0.78).name = "barrelA-col"
barrel("barrelB", (1.0, -0.25, 0.0), 0.26, 0.66).name = "barrelB-col"
bl = barrel("barrelC", (0.95, 0.95, 0.26), 0.26, 0.66, lying=True)
bl.name = "barrelC-col"
ax = Vector((math.sin(0.4), -math.cos(0.4), 0)); perp = Vector((math.cos(0.4), math.sin(0.4), 0))
ctr = Vector((0.95, 0.95, 0)) + ax * 0.33
for sx in (-1, 1):   # yatık fıçı takozları (gövdenin iki yanında, eksene paralel)
    p = ctr + perp * sx * 0.2
    K.box(root, "chock%d" % sx, (p.x, p.y, 0.04), (0.07, 0.4, 0.08), m_dark, rot=(0, 0, 0.4))
K.bevel_all(0.008)
K.finish(root, NAME)
