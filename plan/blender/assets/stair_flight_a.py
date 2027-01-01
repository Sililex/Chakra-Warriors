"""Konoha kat merdiveni A: iki kol + sahanlık, bir yanda istinat duvarı (teras tarafı), öbür yanda boru korkuluk.
Ölçü (plan kuralı): rıht 0,16, basış 0,34, kol 12 rıht, sahanlık 2,4 m, genişlik 2,8 m (yan yol), korkuluk 1,1 m.
Kaynak: Konoha sokakları (refs/konoha_kat, refs/konoha): krem sıva duvar, gri beton basamak, ince koyu boru korkuluk,
duvar dibinde taş kaide. Orijin = alt basamağın önü, ortada; merdiven +Y yönünde çıkar.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K

R, T, N, W, LAND = 0.16, 0.34, 12, 2.8, 2.4
K.reset()
root = K.root("stair_flight_a")
m_step = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_nose = K.mat("M_concrete_dark", (0.55, 0.53, 0.50))
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_base = K.mat("M_stone", (0.52, 0.49, 0.45))
m_cap = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
m_rail = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

hw = W / 2
y = 0.0
z = 0.0
# kol 1
for i in range(N):
    K.box(root, "s1_%02d" % i, (0, y + T / 2, z + R / 2), (W, T, R), m_step)
    K.box(root, "s1n_%02d" % i, (0, y + 0.03, z + R - 0.015), (W, 0.06, 0.03), m_nose)   # basamak burnu
    # basamağın altını dolu kütle (arkadan boşluk görünmesin)
    K.box(root, "s1f_%02d" % i, (0, y + T / 2, z / 2), (W, T, max(z, 0.001)), m_step) if z > 0 else None
    y += T; z += R
y1 = y
# sahanlık
K.box(root, "landing", (0, y + LAND / 2, z / 2), (W, LAND, z), m_step)
y += LAND
# kol 2
for i in range(N):
    K.box(root, "s2_%02d" % i, (0, y + T / 2, z + R / 2), (W, T, R), m_step)
    K.box(root, "s2n_%02d" % i, (0, y + 0.03, z + R - 0.015), (W, 0.06, 0.03), m_nose)
    K.box(root, "s2f_%02d" % i, (0, y + T / 2, z / 2), (W, T, z), m_step)
    y += T; z += R
top_y, top_z = y, z
# üst sahanlık (terasa bağlanan eşik)
K.box(root, "top", (0, y + 1.0, top_z / 2), (W, 2.0, top_z), m_step)

# istinat duvarı (sol, -X): taş örgü kaide (1,0 m) + sıva gövde + kiremit başlık; merdivenden 0,6 m yüksek
L = top_y + 2.0
K.courses(root, "wall_base", (-hw - 0.27, L / 2, 0.5), (0.5, L, 1.0), m_base, m_nose, block=(0.7, 0.33), axis='Y', seed=3)
K.box(root, "wall", (-hw - 0.2, L / 2, (top_z + 0.6 + 1.0) / 2), (0.4, L, top_z + 0.6 - 1.0), m_wall, col=True)
K.box(root, "wall_band", (-hw - 0.2, L / 2, 1.02), (0.46, L, 0.06), m_nose)   # kaide ile sıva arası pervaz
K.box(root, "wall_cap", (-hw - 0.2, L / 2, top_z + 0.65), (0.6, L + 0.1, 0.1), m_cap)
for k in range(int(L / 3.0)):   # sıvada dikey derz (anime duvarlarındaki panel çizgisi)
    K.box(root, "wall_joint_%d" % k, (-hw - 0.2 + 0.205, 1.5 + k * 3.0, (top_z + 1.6) / 2), (0.012, 0.03, top_z - 0.4), m_nose)
K.box(root, "wall-col", (-hw - 0.2, L / 2, (top_z + 0.6) / 2), (0.4, L, top_z + 0.6), m_wall).name = "wall_solid-colonly"

# yan yanak (sağ, +X): basamak burnu çizgisini 0,3 m üstten izleyen eğimli sıvalı yüz, korkuluk bunun üstünde
CH = 0.3
prof = [(0, 0), (0, CH), (y1, N * R + CH), (y1 + LAND, N * R + CH), (top_y, top_z + CH), (top_y + 2.0, top_z + CH), (top_y + 2.0, 0)]
K.side_prism(root, "cheek", prof, hw, hw + 0.25, m_wall, col=True)
capp = [(0, CH), (0, CH + 0.06), (y1, N * R + CH + 0.06), (y1 + LAND, N * R + CH + 0.06), (top_y, top_z + CH + 0.06), (top_y + 2.0, top_z + CH + 0.06), (top_y + 2.0, top_z + CH), (top_y, top_z + CH), (y1 + LAND, N * R + CH), (y1, N * R + CH)]
K.side_prism(root, "cheek_cap", capp, hw - 0.03, hw + 0.28, m_nose)

# boru korkuluk (sağ yanak üstünde): dikmeler + eğimli tutamak + orta boru
def rail_run(y0, z0, y_1, z1, tag):
    import math
    n = max(2, int((y_1 - y0) / 1.2) + 1)
    for k in range(n):
        t = k / (n - 1)
        yy = y0 + (y_1 - y0) * t
        zz = z0 + (z1 - z0) * t
        K.cyl(root, "post_%s_%d" % (tag, k), (hw + 0.12, yy, zz + 0.4), 0.03, 0.8, m_rail, segs=8)
    ln = ((y_1 - y0) ** 2 + (z1 - z0) ** 2) ** 0.5
    ang = math.atan2(z1 - z0, y_1 - y0)
    for h, nm in ((0.8, "top"), (0.4, "mid")):
        o = K.cyl(root, "rail_%s_%s" % (tag, nm), (0, 0, 0), 0.035, ln, m_rail, segs=8, axis='Y')
        o.location = (hw + 0.12, (y0 + y_1) / 2, (z0 + z1) / 2 + h)
        o.rotation_euler = (ang, 0, 0)

import bpy
b0 = CH + 0.06
rail_run(0.3, b0 + 0.3 * R / T, y1, N * R + b0, "a")
rail_run(y1, N * R + b0, y1 + LAND, N * R + b0, "l")
rail_run(y1 + LAND, N * R + b0, top_y, top_z + b0, "b")

# yürüme çarpışması: basamaklar yerine düz rampalar + sahanlık / üst eşik kutuları
K.ramp_col(root, "ramp1", -hw, hw, 0, y1, 0, N * R)
K.box(root, "land_c", (0, y1 + LAND / 2, N * R / 2), (W, LAND, N * R), m_step).name = "land-colonly"
K.ramp_col(root, "ramp2", -hw, hw, y1 + LAND, top_y, N * R, top_z)
K.box(root, "top_c", (0, top_y + 1.0, top_z / 2), (W, 2.0, top_z), m_step).name = "top-colonly"

K.bevel_all(0.015)
K.finish(root, "stair_flight_a")
