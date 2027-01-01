"""Suna Ninja Akademisi: alçak geniş kubbeli tambur bina + önünde duvarla çevrili kum avlu (antrenman direkleri, bank),
avlu kapısında topuzlu iki ayak ve rüzgârda dalgalanan bayrak.
Kaynak: plan §3.3 (geniş alçak kubbe + avlu); bina dili refs/suna/Kazekage_Residence.jpg (yastık silme, silmeler arası
gömme pencere sırası) ve refs/suna/wall/Gaara_lost_control.png (alçak geniş kubbeler). Kanonda Suna akademisinin yakın
görseli yok. Orijin = akademi kapısı eşiği önü; avlu −Y yönünde 15 m, avlu kapısı y = −15'te.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _suna_kit as S
import _pass_helpers as P
import _prop_anim as A

NAME = "suna_academy_suna"
root, G = S.setup(NAME)
M = S.mats("sand")
W, B = M["wall"], M["band"]
m_floor = S.tmat("M_sand_floor", "ground_sand", (0.82, 0.70, 0.48))
m_flag = [K.mat("M_cloth_suna_cream", (0.93, 0.88, 0.76), rough=0.95), K.mat("M_cloth_suna_brown", (0.45, 0.28, 0.16), rough=0.95)]
D = math.radians

r, h = 12.0, 4.4
cx, cy = 0.0, r + 0.6
S.drum(G, W, cx, cy, r, 0, 1.5, segs=64)
S.window_band(G, M, cx, cy, r, 1.5, 2.6, [D(-90 + k * 360 / 26) for k in range(1, 26)], 0.045, depth=0.3)
S.drum(G, W, cx, cy, r, 2.6, h, segs=64)
S.cushion(G, B, cx, cy, r, 0.2, h=0.4, out=0.16, segs=64)
S.cushion(G, B, cx, cy, r, 1.42, h=0.16, out=0.12, segs=64)
S.cushion(G, B, cx, cy, r, 2.68, h=0.16, out=0.12, segs=64)
S.cushion(G, B, cx, cy, r, h, h=0.7, out=0.5, segs=64)
zt = S.dome(G, W, cx, cy, r - 0.2, h + 0.1, 3.4, segs=64, top_r=1.3, squash=0.8)
# tepe ışıklığı: kısa tambur + delikli halka + küçük kubbe
S.drum(G, W, cx, cy, 1.4, zt - 0.2, zt + 0.9, segs=24)
for k in range(8):
    S.round_window(G, M, S.wframe(cx, cy, 1.42, D(k * 45), zt + 0.4), ri=0.22, lattice=True)
S.cushion(G, B, cx, cy, 1.4, zt + 0.9, h=0.25, out=0.15, segs=24)
zl = S.dome(G, W, cx, cy, 1.45, zt + 0.95, 0.9, segs=24)
S.knob(G, W, cx, cy, zl - 0.1, 0.22)
S.arch_door(G, M, S.wframe(cx, cy, r, D(-90), 0), w=2.4, h=3.2, depth=0.55, t=0.45)
G.box(M["dark"], (0, cy - r - 0.08, 1.4), (0.03, 0.04, 2.8))   # çift kanat derzi

# avlu: zemin, çevre duvarı (yuvarlatılmış köşeler), kapı ayakları
AX, AY0 = 10.0, -15.0
AY1 = cy - math.sqrt(r * r - (AX + 0.5) ** 2) + 0.6   # yan duvarlar binanın tamburuna gömülür
G.box(m_floor, (0, (AY0 + AY1) / 2, -0.03), (2 * AX, AY1 - AY0, 0.06), col=True)
WH, WT, RC = 1.8, 0.5, 2.0
prof = [(0, 0), (WT, 0), (WT + 0.03, WH - 0.15), (WT - 0.05, WH), (0.05, WH), (0, WH - 0.15)]
for sx in (-1, 1):
    x = sx * AX
    G.box(W, (x + sx * WT / 2, (AY0 + RC + AY1) / 2, WH / 2), (WT, AY1 - AY0 - RC, WH), col=True)   # yan duvar (binaya gömülür)
    # köşe: çeyrek halka (lathe kısmi)
    cxr, cyr = x - sx * RC, AY0 + RC
    a0, a1 = (D(180), D(270)) if sx < 0 else (D(270), D(360))
    G.lathe(W, cxr, cyr, [(RC, 0), (RC + WT, 0), (RC + WT, WH), (RC, WH)], 8, a0, a1, col=True)
    G.lathe(B, cxr, cyr, [(RC - 0.05, WH), (RC + WT + 0.05, WH), (RC + WT + 0.05, WH + 0.1), (RC - 0.05, WH + 0.1)], 8, a0, a1)
    G.box(B, (x + sx * WT / 2, (AY0 + RC + AY1) / 2, WH + 0.05), (WT + 0.1, AY1 - AY0 - RC, 0.1))
    # ön duvar (kapı açıklığı 4 m)
    xa, xb = sx * 2.0, sx * (AX - RC)
    G.box(W, ((xa + xb) / 2, AY0 - WT / 2, WH / 2), (abs(xb - xa), WT, WH), col=True)
    G.box(B, ((xa + xb) / 2, AY0 - WT / 2, WH + 0.05), (abs(xb - xa), WT + 0.1, 0.1))
    # kapı ayağı + topuz
    S.drum(G, W, sx * 2.35, AY0 - WT / 2, 0.55, 0, 2.6, segs=20)
    S.cushion(G, B, sx * 2.35, AY0 - WT / 2, 0.55, 2.6, h=0.25, out=0.12, segs=20)
    G.sphere(W, (sx * 2.35, AY0 - WT / 2, 3.05), 0.42, segs=16, rings=10)
    # tahta levha (ayakta)
G.box(M["wood"], (-2.35, AY0 - WT / 2 - 0.58, 1.6), (0.7, 0.06, 1.0))
G.box(M["dark"], (-2.35, AY0 - WT / 2 - 0.62, 1.6), (0.5, 0.02, 0.75))
# antrenman direkleri + bank + hedef tahtası
for k, (x, y) in enumerate(((-5.5, -8.0), (-3.5, -9.0), (-1.5, -8.0))):
    K.cyl(root, "nb_post%d" % k, (x, y, 0.75), 0.16, 1.5, M["wood"], segs=10, col=True)
    K.cyl(root, "nb_post%d_rope" % k, (x, y, 1.0), 0.175, 0.3, K.mat("M_rope", (0.62, 0.52, 0.36)), segs=10)
for x in (5.0, 6.6):
    for y in (-5.0,):
        G.box(M["wood"], (x, y, 0.45), (1.4, 0.4, 0.06), col=True)
        for dx in (-0.55, 0.55):
            G.box(M["wood"], (x + dx, y, 0.21), (0.08, 0.35, 0.42))
G.box(M["wood"], (6.0, -11.5, 1.1), (0.08, 0.08, 2.2))
G.cyl(M["wood"], (6.0, -11.55, 1.6), 0.55, 0.08, segs=20, axis='Y')
G.cyl(K.mat("M_target_red", (0.7, 0.2, 0.15)), (6.0, -11.6, 1.6), 0.3, 0.04, segs=16, axis='Y')
# bayrak direği (sağ kapı ayağına kenetli)
PX, PY = 2.35 + 0.62, AY0 - WT / 2
P.pipe(root, "nb_flagpole", (PX, PY, 0.0), (PX, PY, 7.0), 0.07, M["wood"], segs=8)
K.cyl(root, "nb_flagpole_cap", (PX, PY, 7.05), 0.11, 0.1, M["iron"], segs=8)
for z in (1.0, 2.2):
    G.box(M["iron"], (PX - 0.3, PY, z), (0.55, 0.05, 0.06))
G.flush()

an = S.Anim(root, NAME)
an.flag("flag", (PX + 0.07, PY, 6.85), 2.6, 1.6, m_flag, mat_fn=lambda u, v: 1 if (v < 0.18 or v > 0.82 or abs(v - 0.5) < 0.06) else 0,
        nb=5, amp=12, cyc=3)
rig = an.done()
S.box_uv(root, scale=4.0)
S.report(root)
A.finish_anim(root, NAME, rig, S.N_LOOP, check_frames=(0, 60, 120, 180), view=(20, 12), zoom=0.3, aim=(PX + 1.2, PY, 6.0))
