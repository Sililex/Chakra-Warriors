"""Konoha seyir yeri (19 x 14 x 6 m): taş örgü kaideli, taş döşeli teras; arka (+Y, manzara) kenarında taş babalı kızıl
ahşap korkuluk. Solda rüzgâr siperi: rüzgâr yanı (-X) ve arka-ön kısa duvarları sıvalı, +X yana tamamen açık, tek
eğimli yeşil kiremit çatı, içinde duvar boyu alçak taş sedir ve asılı fener (hafif sallanır, 4 sn döngü).
Terasta manzaraya dönük alçak taş sedirler (ayaklı kalın taş tabla), ön ortada basamaklar.
Kaynak: plan/DUNYA_PLANI.md (seyir terası: taş döşeme, kızıl ahşap korkuluk), refs/konoha_kat/Danzo_and_Hiruzen_as_children
(köye bakan seyir noktası), refs/konoha/_sheet (Naka tapınağı ahşap dikme + kiremit).
Orijin = ön basamak önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_lookout"
K.reset()
root = K.root(NAME)
p = H.P()
PZ = 0.6
X0, X1, Y0, Y1 = -9.5, 9.5, 0.9, 14.0
lac = K.mat("M_wood_lacquer", (0.62, 0.20, 0.14))
ro, rr = H.roof_mats("green")

# kaide + döşeme
SW = 2.0
for s in (-1, 1):
    K.courses(root, "baseF%d" % s, (s * (X1 + SW) / 2, Y0 + 0.4, PZ / 2), (X1 - SW, 0.8, PZ), p["stone"], p["stone_dk"], block=(0.8, 0.3), axis='X', seed=20 + s)
K.box(root, "baseMain", (0, (Y0 + 0.8 + Y1) / 2, PZ / 2), (X1 - X0, Y1 - Y0 - 0.8, PZ), p["stone_dk"], col=True)
K.box(root, "baseFc", (0, Y0 + 0.4, PZ / 2), (X1 - X0, 0.8, PZ), None).name = "baseFc-colonly"
for i in range(3):
    K.box(root, "step%d" % i, (0, Y0 * (i + 0.5) / 3 + 0.0, PZ * (i + 1) / 3 / 2), (2 * SW, Y0 / 3 + 0.01, PZ * (i + 1) / 3), p["stone"])
K.box(root, "stepTop", (0, Y0 + 0.4, PZ / 2), (2 * SW, 0.8, PZ), p["stone"])
K.ramp_col(root, "sramp", -SW, SW, 0.0, Y0, 0.0, PZ)
for i in range(12):
    for j in range(8):
        K.box(root, "pave%d_%d" % (i, j), (X0 + 0.8 + i * 1.58, Y0 + 0.85 + j * 1.6, PZ + 0.02), (1.52, 1.54, 0.04), p["stone"] if (i * 3 + j) % 4 else p["concrete"])
# arka kenar: taş babalar + kızıl korkuluk
for i in range(9):
    x = X0 + 0.25 + i * (X1 - X0 - 0.5) / 8
    K.box(root, "bol%d" % i, (x, Y1 - 0.25, PZ + 0.45), (0.35, 0.35, 0.9), p["stone"], col=True)
    K.box(root, "bolCap%d" % i, (x, Y1 - 0.25, PZ + 0.94), (0.45, 0.45, 0.08), p["stone_dk"])
H.beam(root, "railTop", (X0 + 0.1, Y1 - 0.25, PZ + 1.05), (X1 - 0.1, Y1 - 0.25, PZ + 1.05), 0.14, 0.12, lac)
H.beam(root, "railMid", (X0 + 0.1, Y1 - 0.25, PZ + 0.6), (X1 - 0.1, Y1 - 0.25, PZ + 0.6), 0.08, 0.08, lac)
K.box(root, "railC", (0, Y1 - 0.25, PZ + 0.55), (X1 - X0, 0.3, 1.1), None).name = "railC-colonly"
# yan kenarlar: alçak taş parapet (sağ)
K.box(root, "parR", (X1 - 0.2, (Y0 + 0.8 + Y1 - 0.5) / 2, PZ + 0.3), (0.4, Y1 - Y0 - 1.3, 0.6), p["stone"], col=True)

# rüzgâr siperi (sol)
SX0, SX1, SY0, SY1 = X0 + 0.3, X0 + 6.3, 5.0, 11.0
WZ_H, WZ_L = PZ + 4.3, PZ + 3.3    # tek eğim: rüzgâr duvarında yüksek
T = 0.3
H.wall(root, "shW", 'Y', SX0 + T / 2, SY0, SY1, PZ, WZ_H, T, p["plaster"],
       holes=[H.window(root, "shWin", 'Y', SX0, -1, (SY0 + SY1) / 2, PZ + 2.8, 1.8, 0.6, p, t=T, grid=(4, 1))])
for nm, y, out in (("shF", SY0, -1), ("shB", SY1, 1)):
    H.wall(root, nm, 'X', y - out * T / 2, SX0, SX0 + 2.6, PZ, WZ_H - 0.25, T, p["plaster"])
    K.box(root, nm + "_post", (SX1 - 0.15, y - out * 0.15, (PZ + WZ_L) / 2), (0.22, 0.22, WZ_L - PZ), p["wood"], col=True)
    K.box(root, nm + "_kasa", (SX0 + 2.6 + 0.08, y - out * T / 2, (PZ + WZ_H) / 2), (0.16, T + 0.04, WZ_H - PZ), p["wood_dk"])
K.box(root, "shPostM", (SX1 - 0.15, (SY0 + SY1) / 2, (PZ + WZ_L) / 2), (0.22, 0.22, WZ_L - PZ), p["wood"], col=True)
H.beam(root, "shBeam", (SX1 - 0.15, SY0 - 0.2, WZ_L - 0.15), (SX1 - 0.15, SY1 + 0.2, WZ_L - 0.15), 0.24, 0.28, p["wood_dk"])
for y in (SY0, (SY0 + SY1) / 2, SY1):
    H.beam(root, "shTie%d" % int(y * 10), (SX0, y, WZ_H - 0.3), (SX1 - 0.15, y, WZ_L - 0.2), 0.16, 0.2, p["wood_dk"])
K.box(root, "shBand", (SX0 - 0.05, (SY0 + SY1) / 2, PZ + 0.2), (0.1, SY1 - SY0, 0.4), p["stone_dk"])
# tek eğimli çatı
ex0, ex1, ey0, ey1 = SX0 - 0.5, SX1 + 0.8, SY0 - 0.7, SY1 + 0.7
zh, zl = WZ_H + 0.2, WZ_L + 0.15
zh_e = zh + (zh - zl) * 0.5 / (SX1 - SX0)
zl_e = zl - (zh - zl) * 0.8 / (SX1 - SX0)
H.slab(root, "shRoof", [(ex0, ey0, zh_e), (ex0, ey1, zh_e), (ex1, ey1, zl_e), (ex1, ey0, zl_e)][::-1], 0.14, ro, col=True)
nr = int((ey1 - ey0) / 0.3)
for i in range(nr + 1):
    y = ey0 + 0.1 + i * (ey1 - ey0 - 0.2) / nr
    H.beam(root, "shRoof_rib%d" % i, (ex0 + 0.05, y, zh_e + 0.04), (ex1, y, zl_e + 0.04), 0.09, 0.07, rr)
H.beam(root, "shRoof_ridge", (ex0, ey0, zh_e + 0.08), (ex0, ey1, zh_e + 0.08), 0.3, 0.2, rr)
for y in (ey0, ey1):
    H.beam(root, "shRoof_barge%d" % int(y * 10), (ex0, y, zh_e - 0.02), (ex1, y, zl_e - 0.02), 0.12, 0.24, p["wood_dk"])
H.beam(root, "shRoof_fas", (ex1, ey0, zl_e - 0.2), (ex1, ey1, zl_e - 0.2), 0.14, 0.14, p["wood_dk"])
# siper içi duvar boyu sedir
K.box(root, "shSeat", (SX0 + 0.55, (SY0 + SY1) / 2, PZ + 0.21), (0.55, SY1 - SY0 - 0.5, 0.42), p["stone"], col=True)
K.box(root, "shSeatTop", (SX0 + 0.6, (SY0 + SY1) / 2, PZ + 0.45), (0.7, SY1 - SY0 - 0.4, 0.08), p["stone_dk"], col=True)
H.lantern(root, "lantern", (SX0 + 3.0, (SY0 + SY1) / 2, WZ_L - 0.6), p, r=0.22, h=0.5, red=False, hang=0.45)

# terasta manzaraya dönük taş sedirler
def bench(nm, x, y, L, axis='X'):
    sx, sy = (L, 0.55) if axis == 'X' else (0.55, L)
    K.box(root, nm + "_top", (x, y, PZ + 0.42), (sx, sy, 0.12), p["stone"], col=True)
    for s in (-1, 1):
        lx = x + (s * (L / 2 - 0.3) if axis == 'X' else 0)
        ly = y + (s * (L / 2 - 0.3) if axis == 'Y' else 0)
        K.box(root, "%s_leg%d" % (nm, s), (lx, ly, PZ + 0.18), (0.35 if axis == 'X' else 0.45, 0.45 if axis == 'X' else 0.35, 0.36), p["stone_dk"], col=True)
bench("b0", 0.0, Y1 - 2.0, 3.2)
bench("b1", 5.5, Y1 - 2.0, 3.2)
bench("b2", 1.5, 6.5, 2.4)
bench("b3", 7.8, 7.0, 2.6, axis='Y')
# büyük dürbün (ahşap sehpa üstünde)
TX, TY = 3.2, Y1 - 1.0
for k in range(3):
    import math
    a = math.radians(90 + k * 120)
    H.beam(root, "tleg%d" % k, (TX + math.cos(a) * 0.45, TY + math.sin(a) * 0.45, PZ), (TX, TY, PZ + 1.3), 0.06, 0.06, p["wood"])
o = K.cyl(root, "scope", (0, 0, 0), 0.09, 1.1, p["metal"], segs=10, axis='Y', r2=None)
o.location = (TX, TY + 0.2, PZ + 1.42); o.rotation_euler = (math.radians(10), 0, 0)
o2 = K.cyl(root, "scopeLens", (0, 0, 0), 0.12, 0.2, p["metal_lt"], segs=10, axis='Y')
o2.location = (TX, TY + 0.75, PZ + 1.52); o2.rotation_euler = (math.radians(10), 0, 0)

H.finalize_anim(NAME)
H.bevel_some(0.015, min_dim=3.0)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
