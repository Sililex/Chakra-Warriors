"""Su sarnıcı girişi (çanak ortası, K-1 serin oda; çölde su kıtlığı kanonu, plan §3.3).
Yerden 3,84 m inen iki kollu merdiven (12 + 2,4 m sahanlık + 12 rıht) kerpiç istinat duvarlı kuyu içinde; merdiven
başında kumu tutan kerpiç beşik tonoz sundurma; dipte kemerli ağızdan tonozlu serin odaya girilir: oda ortasında taş
kenarlı havuz (su yüzü), duvar nişlerinde yağ kandilleri (emissive), havuz başında su küpleri.
Kaynak: refs/suna (kerpiç dili, yastık silme, kalın kemer söveler). Kanonda sarnıcın yakın görseli yok.
Orijin = merdiven başı ortası (zemin); iniş +Y yönünde. Oda tonozunun üstü 0,3 m toprak + zemin döşemesi (yürünür).
Görüntüde kum zemin −4,3 m'ye indirildi (yer altı kısmı görünsün diye; glb'yi etkilemez).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P

NAME = "suna_cistern"
root, G = S.setup(NAME)
M = S.mats("sand")
W, B = M["wall"], M["band"]
m_stone = S.tmat("M_sandstone_b", "M_plaster", (0.83, 0.69, 0.47))
m_water = K.mat("M_water_cistern", (0.22, 0.52, 0.58), rough=0.05)
m_pot = K.mat("M_terracotta", (0.72, 0.38, 0.22))
m_flame = K.mat("M_lamp_flame", (1.0, 0.8, 0.45), emit=(1.0, 0.62, 0.25))

DEPTH = 3.84
R = DEPTH / 24
T = S.TREAD
SW = 2.4
WT = 0.5
L1 = 12 * T
Y2 = L1 + S.LAND
YB = Y2 + L1            # dip
YM = YB + 1.0           # oda ağzı (ön duvar iç yüzü)
RW, RL = 5.0, 6.5       # oda genişlik / boy
ZF = -DEPTH
ZS = ZF + 1.7           # tonoz üzengisi
VH = 1.5                # tonoz yüksekliği (basık)

# merdiven kolları (dolu kütle) + rampa
for fl, (y0, z0) in enumerate(((0.0, 0.0), (Y2, -12 * R))):
    for i in range(12):
        zt = z0 - (i + 1) * R
        y = y0 + i * T
        G.box(M["step"], (0, y + T / 2, (zt + ZF - 0.3) / 2), (SW, T, zt - ZF + 0.3))
        G.box(B, (0, y + 0.03, zt - 0.02), (SW, 0.06, 0.04))
    K.ramp_col(root, "ramp%d" % fl, -SW / 2, SW / 2, y0 + 12 * T, y0, z0 - 12 * R, z0)
G.box(M["step"], (0, L1 + S.LAND / 2, (-12 * R + ZF - 0.3) / 2), (SW, S.LAND, -12 * R - ZF + 0.3), col=True)
G.box(m_stone, (0, (YB + YM + RL) / 2, ZF - 0.15), (RW + 2 * WT, YM + RL - YB + 0.4, 0.3), col=True)   # dip + oda tabanı
# kuyu istinat duvarları + zemin kotunda 1,1 m korkuluk duvarı
for sx in (-1, 1):
    x = sx * (SW / 2 + WT / 2)
    G.box(W, (x, YM / 2, (ZF + 1.1) / 2), (WT, YM, 1.1 - ZF), col=True)
    G.box(B, (x, (1.6 + YM) / 2, 1.14), (WT + 0.1, YM - 1.6, 0.08))
G.box(W, (0, YM + 0.25 + 0.0, 0.55), (SW + 2 * WT, 0.5, 1.1), col=True)    # kuyu sonu korkuluğu (oda üstünde)
# oda ön duvarı: kemerli ağız
Mf = S.pframe((0, YM, 0), (0, -1, 0))
S.arch_wall(G, W, Mf, -RW / 2 - WT, RW / 2 + WT, ZF, 0.0, 1.9, ZF + 1.55, -0.5, 0.0)
for k in range(11):   # ağız kemer alnı (kalın söve halkası)
    a0 = math.pi * k / 11; a1 = math.pi * (k + 1) / 11
    ri, ro = 0.95, 1.25
    hs = ZF + 1.55
    S.oprism(G, B, Mf, [(ri * math.cos(a0), hs + ri * math.sin(a0)), (ro * math.cos(a0), hs + ro * math.sin(a0)),
                        (ro * math.cos(a1), hs + ro * math.sin(a1)), (ri * math.cos(a1), hs + ri * math.sin(a1))], 0.0, 0.12)
# oda: yan duvarlar, arka duvar, basık tonoz, üstünde toprak örtü
for sx in (-1, 1):
    G.box(W, (sx * (RW / 2 + WT / 2), YM + RL / 2, (ZF + ZS) / 2), (WT, RL, ZS - ZF), col=True)
G.box(W, (0, YM + RL + WT / 2, (ZF - 0.3) / 2), (RW + 2 * WT, WT, -ZF + 0.3), col=True)
n = 14
prof_in = [(RW / 2 * math.cos(math.pi * k / n), ZS + VH * math.sin(math.pi * k / n)) for k in range(n + 1)]
for k in range(n):
    (x0, z0), (x1, z1) = prof_in[k], prof_in[k + 1]
    t = 0.35
    P.front_prism(root, "vault%d" % k, [(x0, z0), (x1, z1), (x1 * (1 + t / (RW / 2)), z1 + t * math.sin(math.pi * (k + 1) / n) + t * 0.2),
                                        (x0 * (1 + t / (RW / 2)), z0 + t * math.sin(math.pi * k / n) + t * 0.2)], YM, YM + RL, W, col=True)
G.box(M["step"], (0, YM + RL / 2, -0.15), (RW + 2 * WT, RL + WT, 0.3), col=True)   # oda üstü zemin döşemesi (yürünür)
# tonoz ile zemin arası toprak dolgu (yanlarda) — katı kütle
for sx in (-1, 1):
    G.box(m_stone, (sx * (RW / 2 + WT / 2), YM + RL / 2, (ZS - 0.3) / 2), (WT, RL, -ZS - 0.3), col=True)
# havuz: taş kenar + su yüzü
PX, PY = 3.0, 3.2
pc = YM + RL / 2 + 0.3
for sx in (-1, 1):
    G.box(m_stone, (sx * (PX / 2 + 0.15), pc, ZF + 0.3), (0.3, PY + 0.6, 0.6), col=True)
    G.box(m_stone, (0, pc + sx * (PY / 2 + 0.15), ZF + 0.3), (PX, 0.3, 0.6), col=True)
G.box(M["dark"], (0, pc, ZF - 0.5), (PX, PY, 0.1))                      # havuz dibi (derin, koyu)
G.box(m_water, (0, pc, ZF + 0.42), (PX, PY, 0.04))                      # su yüzü (kenarın 0,18 altında)
for sx in (-1, 1):   # havuz duvar içi (su altı)
    G.box(m_stone, (sx * (PX / 2 - 0.05), pc, ZF - 0.05), (0.1, PY, 0.9))
    G.box(m_stone, (0, pc + sx * (PY / 2 - 0.05), ZF - 0.05), (PX, 0.1, 0.9))
# su küpleri + kandil nişleri
for k, (x, y) in enumerate(((-2.0, YM + 0.8), (-1.6, YM + 1.2), (2.0, YM + RL - 0.7), (1.5, YM + RL - 0.6))):
    G.lathe(m_pot, x, y, [(0, 0), (0.18, 0.02), (0.3, 0.3), (0.16, 0.65), (0.2, 0.72), (0.14, 0.72), (0, 0.6)], 12, cz=ZF)
for sx in (-1, 1):
    for yy in (YM + 1.6, YM + RL - 1.6):
        G.box(M["dark"], (sx * (RW / 2 - 0.02), yy, ZF + 1.3), (0.06, 0.4, 0.45))
        G.lathe(m_pot, sx * (RW / 2 - 0.12), yy, [(0, 0), (0.08, 0), (0.07, 0.05), (0, 0.06)], 8, cz=ZF + 1.1)
        G.cyl(m_flame, (sx * (RW / 2 - 0.12), yy, ZF + 1.22), 0.025, 0.08, segs=6)
# merdiven başı sundurma: kerpiç beşik tonoz (kuyu duvarlarına oturur)
SP = SW / 2 + WT
for sgn in (-1, 1):
    hs, ri, ro = 2.2, SW / 2, SP
    arc_i = [(sgn * ri * math.cos(math.pi / 2 * k / 8), hs + ri * math.sin(math.pi / 2 * k / 8)) for k in range(9)]
    arc_o = [(sgn * ro * math.cos(math.pi / 2 * k / 8), hs + ro * math.sin(math.pi / 2 * k / 8)) for k in range(9)]
    poly = [(sgn * ro, 0.0), (sgn * ri, 0.0)] + arc_i + list(reversed(arc_o))
    if sgn > 0:
        poly = list(reversed(poly))
    P.front_prism(root, "hood_%d" % (sgn > 0), poly, -0.7, 1.6, W, col=True)
G.box(B, (0, -0.72, 2.2 + SP + 0.02), (0.5, 0.2, 0.2))
P.front_prism(root, "hood_band", [(-SP - 0.05, 2.15), (SP + 0.05, 2.15), (SP + 0.05, 2.35), (-SP - 0.05, 2.35)], -0.78, -0.62, B)
G.flush()

S.box_uv(root, scale=3.0)
S.report(root)
P.ground_at(ZF - 0.45)
S.cam_scale(1.1)
K.finish(root, NAME, views=((35, 30), (-140, 25), (10, 70)))
S.extra_shot(NAME, "inside", (0.0, 1.0, 1.5), (0.0, YM + 2.0, ZF + 0.8))
S.extra_shot(NAME, "room", (0.0, YM + 0.4, ZF + 1.6), (0.0, YM + RL, ZF + 0.2), lens=16)
