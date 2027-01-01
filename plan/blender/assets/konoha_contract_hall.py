"""Konoha Kuchiyose (sözleşme) salonu (22 x 18 x 12 m).
- Çift çatı: üstte katlanmış kâğıt (akordeon) biçimli ana çatı — mahya noktaları sırayla yüksek/alçak, her eğim yüzü
  iki üçgene kırılır (keskin kat çizgileri, kat yerlerinde ince çıtalar); altta revak üstünde aynı katlı alçak çatı.
- Önde 4 m derin açık revak: taş platform + basamaklar + 6 yuvarlak dikme, revak tavanı.
- Ön duvarın ortasında yuvarlak boş arma (çerçeveli disk, işaret yok), altında büyük çift kanatlı kapı.
- Yan duvarlarda sözleşme nişleri: girintili oyuk + raflarda tomar (silindir) + üstte küçük kiremit saçak.
- Revakta iki beyaz fener (hafif sallanır, 4 sn döngü).
Kaynak: refs/konoha/_sheet (Hokage binası: katlı saçak bantları, yuvarlak arma; Naka tapınağı: ahşap dikmeli revak),
refs/konoha_kat/Konoha_New_Era (büyük çatılı kamu yapıları). Akordeon çatı biçimi görevin tarifinden (kâğıt katlama).
Orijin = ön basamak önü zemin, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_contract_hall"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.3
PZ = 0.6
X0, X1, Y0, Y1 = -10.0, 10.0, 4.0, 16.0
WZ = 8.9
roof_m = K.mat("M_roof_paper", (0.42, 0.55, 0.68))
roof_m2 = K.mat("M_roof_paper_b", (0.52, 0.66, 0.78))
crease = K.mat("M_roof_rib_blue", (0.26, 0.40, 0.53))
lac = K.mat("M_wood_lacquer", (0.62, 0.20, 0.14))

# platform + basamaklar
K.courses(root, "plat", (0, (0.9 + Y1 + 0.3) / 2, PZ / 2), (X1 - X0 + 0.6, Y1 + 0.3 - 0.9, PZ), p["stone"], p["stone_dk"], block=(0.9, 0.3), axis='X', seed=9)
K.box(root, "platC", (0, (0.9 + Y1 + 0.3) / 2, PZ / 2), (X1 - X0 + 0.6, Y1 + 0.3 - 0.9, PZ), None).name = "platC-colonly"
K.box(root, "platTop", (0, (0.9 + Y1 + 0.3) / 2, PZ - 0.02), (X1 - X0 + 0.7, Y1 + 0.3 - 0.9 + 0.1, 0.06), p["stone"])
for i in range(3):
    K.box(root, "step%d" % i, (0, 0.15 + i * 0.3 + (0.9 - (0.15 + i * 0.3)) / 2 - 0.0, PZ * (i + 1) / 3 / 2), (6.0, 0.9 - i * 0.3, PZ * (i + 1) / 3), p["stone"])
K.ramp_col(root, "sramp", -3.0, 3.0, 0.0, 0.9, 0.0, PZ)

# ---------------- gövde duvarları
DW, DH = 3.0, 3.3
hf = [(-DW / 2 - 0.2, DW / 2 + 0.2, PZ - 0.01, PZ + DH + 0.2)]
for i, x in enumerate((-6.5, 6.5)):
    hf.append(H.window(root, "fw%d" % i, 'X', Y0, -1, x, PZ + 1.8, 1.4, 1.6, p, grid=(2, 3)))
for i, x in enumerate((-7.0, -3.6, 3.6, 7.0)):
    hf.append(H.window(root, "cw%d" % i, 'X', Y0, -1, x, PZ + 7.05, 1.0, 1.0, p, grid=(2, 2)))
H.wall(root, "front", 'X', Y0 + T / 2, X0, X1, PZ, WZ, T, p["plaster_w"], holes=hf)
# büyük kapı: girinti + çift kanat + kasa
for s in (-1, 1):
    K.box(root, "dJamb%d" % s, (s * (DW / 2 + 0.1), Y0 + 0.4, PZ + DH / 2), (0.2, 0.8, DH), p["plaster_w"], col=True)
    K.box(root, "dLeaf%d" % s, (s * DW / 4, Y0 + 0.75, PZ + DH / 2), (DW / 2 - 0.02, 0.1, DH), lac, col=True)
    for j in range(4):
        K.box(root, "dStud%d_%d" % (s, j), (s * DW / 4, Y0 + 0.68, PZ + 0.5 + j * 0.9), (DW / 2 - 0.3, 0.05, 0.08), p["metal"])
    K.cyl(root, "dRing%d" % s, (s * 0.25, Y0 + 0.66, PZ + 1.6), 0.12, 0.03, p["metal"], segs=12, axis='Y')
K.box(root, "dTop", (0, Y0 + 0.4, PZ + DH + 0.1), (DW + 0.4, 0.8, 0.2), p["plaster_w"], col=True)
K.box(root, "dFrameT", (0, Y0 - 0.06, PZ + DH + 0.15), (DW + 0.8, 0.14, 0.3), p["wood_dk"])
for s in (-1, 1):
    K.box(root, "dFrame%d" % s, (s * (DW / 2 + 0.3), Y0 - 0.06, PZ + DH / 2), (0.2, 0.14, DH), p["wood_dk"])
# yuvarlak boş arma
EZ = PZ + 7.05
K.cyl(root, "emblemRim", (0, Y0 - 0.1, EZ), 1.05, 0.2, p["wood_dk"], segs=32, axis='Y')
K.cyl(root, "emblem", (0, Y0 - 0.17, EZ), 0.9, 0.1, p["paper"], segs=32, axis='Y')
K.cyl(root, "emblemRing", (0, Y0 - 0.23, EZ), 0.7, 0.03, p["plaster_dk"], segs=32, axis='Y', cap=False)

# arka + yanlar (nişler)
hb = [H.window(root, "bw%d" % i, 'X', Y1, 1, x, PZ + 3.0, 1.4, 1.8, p, grid=(2, 3)) for i, x in enumerate((-6.0, -2.0, 2.0, 6.0))]
H.wall(root, "back", 'X', Y1 - T / 2, X0, X1, PZ, WZ, T, p["plaster_w"], holes=hb)
ro, rr = H.roof_mats("blue")
for s in (-1, 1):
    xf = s * X1 if s > 0 else X0
    holes = []
    for i, y in enumerate((6.6, 10.0, 13.4)):
        NW, NH, ND = 1.6, 2.4, 0.7
        holes.append((y - NW / 2, y + NW / 2, PZ + 0.5, PZ + 0.5 + NH))
        xi = xf - s * ND
        K.box(root, "niBack%d_%d" % (s, i), (xi - s * 0.1, y, PZ + 0.5 + NH / 2), (0.2, NW, NH), p["plaster_dk"], col=True)
        for sy in (-1, 1):
            K.box(root, "niSide%d_%d_%d" % (s, i, sy), (xf - s * ND / 2, y + sy * (NW / 2 + 0.1), PZ + 0.5 + NH / 2), (ND, 0.2, NH), p["plaster_w"], col=True)
        K.box(root, "niTop%d_%d" % (s, i), (xf - s * ND / 2, y, PZ + 0.5 + NH + 0.1), (ND, NW + 0.4, 0.2), p["plaster_w"], col=True)
        K.box(root, "niBot%d_%d" % (s, i), (xf - s * ND / 2, y, PZ + 0.25), (ND, NW + 0.4, 0.5), p["stone"], col=True)
        for k, z in enumerate((PZ + 1.1, PZ + 1.9)):
            K.box(root, "niShelf%d_%d_%d" % (s, i, k), (xf - s * ND / 2, y, z), (ND - 0.05, NW, 0.05), p["wood"])
            for j in range(4):
                K.cyl(root, "scroll%d_%d_%d_%d" % (s, i, k, j), (xf - s * ND / 2, y - 0.55 + j * 0.37, z + 0.1), 0.07 + 0.02 * (j % 2), ND - 0.15, p["paper"], segs=8, axis='X')
                K.cyl(root, "scrollEnd%d_%d_%d_%d" % (s, i, k, j), (xf - s * 0.05, y - 0.55 + j * 0.37, z + 0.1), 0.05, 0.06, lac, segs=8, axis='X')
        # büyük sözleşme tomarı (alt raf yerine yere yatık)
        K.cyl(root, "bigScroll%d_%d" % (s, i), (xf - s * ND / 2, y, PZ + 0.68), 0.16, NW - 0.2, p["paper"], segs=12, axis='Y')
        # niş çerçevesi + kiremit saçak
        for sy in (-1, 1):
            K.box(root, "niFr%d_%d_%d" % (s, i, sy), (xf + s * 0.05, y + sy * (NW / 2 + 0.06), PZ + 0.5 + NH / 2), (0.12, 0.12, NH + 0.1), p["wood_dk"])
        K.box(root, "niFrT%d_%d" % (s, i), (xf + s * 0.05, y, PZ + 0.5 + NH + 0.06), (0.12, NW + 0.24, 0.12), p["wood_dk"])
        hz = PZ + 0.5 + NH + 0.35
        H.slab(root, "niHood%d_%d" % (s, i), [(xf, y - NW / 2 - 0.3, hz + 0.25), (xf, y + NW / 2 + 0.3, hz + 0.25), (xf + s * 0.6, y + NW / 2 + 0.3, hz), (xf + s * 0.6, y - NW / 2 - 0.3, hz)], 0.06, ro)
        for j in range(10):
            yy = y - NW / 2 - 0.25 + j * (NW + 0.5) / 9
            H.beam(root, "niHood%d_%d_rib%d" % (s, i, j), (xf, yy, hz + 0.29), (xf + s * 0.62, yy, hz + 0.04), 0.07, 0.05, rr)
    for i, y in enumerate((8.3, 11.7)):
        holes.append(H.window(root, "sw%d_%d" % (s, i), 'Y', xf, s, y, PZ + 5.3, 1.0, 1.2, p, grid=(1, 2)))
    H.wall(root, "side%d" % s, 'Y', xf - s * T / 2, Y0, Y1, PZ, WZ, T, p["plaster_w"], holes=holes)
# saçak altı bantları
for z, m, hh in ((PZ + 4.6, p["plaster_dk"], 0.16), (WZ - 0.12, lac, 0.24)):
    K.box(root, "bandB%d" % int(z * 10), (0, Y1 + 0.07, z), (X1 - X0 + 0.14, 0.14, hh), m)
    for s in (-1, 1):
        K.box(root, "bandS%d_%d" % (s, int(z * 10)), (s * (X1 + 0.07), (Y0 + Y1) / 2, z), (0.14, Y1 - Y0 + 0.14, hh), m)
K.box(root, "bandF", (0, Y0 - 0.07, WZ - 0.12), (X1 - X0 + 0.14, 0.14, 0.24), lac)

# ---------------- katlanmış kâğıt çatı (akordeon)
def fold_roof(name, xs, y_eave, z_eave, y_ridge, z_hi, z_lo, mats, thick=0.16, both=True, start_hi=True):
    """xs boyunca katlar; her aralıkta saçak düz, mahya noktası sırayla yüksek/alçak. Eğim yüzleri üçgenlere kırılır."""
    zr = [(z_hi if (k % 2 == 0) == start_hi else z_lo) for k in range(len(xs))]
    sides = [(y_eave[0], 1)] + ([(y_eave[1], -1)] if both else [])
    for ye, sg in sides:
        for k in range(len(xs) - 1):
            E0 = (xs[k], ye, z_eave); E1 = (xs[k + 1], ye, z_eave)
            R0 = (xs[k], y_ridge, zr[k]); R1 = (xs[k + 1], y_ridge, zr[k + 1])
            # köşegen: yüksek mahya noktasından karşı saçağa (keskin kat)
            if zr[k] > zr[k + 1]:
                tris = [(E0, E1, R0), (E1, R1, R0)]
                diag = (E1, R0)
            else:
                tris = [(E0, R1, R0), (E0, E1, R1)]
                diag = (E0, R1)
            for j, tr in enumerate(tris):
                q = tr if sg > 0 else tr[::-1]
                H.slab(root, "%s_p%d_%d_%d" % (name, sg, k, j), list(q), thick, mats[(k + j) % 2], col=True)
            H.beam(root, "%s_crease%d_%d" % (name, sg, k), (diag[0][0], diag[0][1], diag[0][2] + 0.03), (diag[1][0], diag[1][1], diag[1][2] + 0.03), 0.07, 0.05, crease)
            H.beam(root, "%s_fold%d_%d" % (name, sg, k), (E0[0], E0[1], E0[2] + 0.03), (R0[0], R0[1], R0[2] + 0.03), 0.08, 0.06, crease)
        H.beam(root, "%s_foldEnd%d" % (name, sg), (xs[-1], ye, z_eave + 0.03), (xs[-1], y_ridge, zr[-1] + 0.03), 0.08, 0.06, crease)
        H.beam(root, "%s_fas%d" % (name, sg), (xs[0], ye, z_eave - thick - 0.06), (xs[-1], ye, z_eave - thick - 0.06), 0.14, 0.16, lac)
    for k in range(len(xs) - 1):
        H.beam(root, "%s_ridge%d" % (name, k), (xs[k], y_ridge, zr[k] + 0.06), (xs[k + 1], y_ridge, zr[k + 1] + 0.06), 0.22, 0.16, crease)
    return zr

N = 8
xs = [X0 - 0.7 + (X1 - X0 + 1.4) * k / N for k in range(N + 1)]
YC = (Y0 + Y1) / 2
zr = fold_roof("roofU", xs, (Y0 - 0.7, Y1 + 0.7), WZ + 0.05, YC, WZ + 2.55, WZ + 1.85, (roof_m, roof_m2))
# alın üçgenleri (yanlarda): duvar üstünden mahyaya
for s, xe, zk in ((-1, X0, zr[0]), (1, X1, zr[-1])):
    zt = WZ + (zk - WZ) * ((YC - Y0) / (YC - Y0 + 0.7))
    H.mesh(root, "gable%d" % s, [(xe - 0.15, Y0, WZ), (xe - 0.15, Y1, WZ), (xe - 0.15, YC, zt - 0.1), (xe + 0.15, Y0, WZ), (xe + 0.15, Y1, WZ), (xe + 0.15, YC, zt - 0.1)],
           [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], p["plaster_w"], col=True)
# alt kat çatı: revak üstü, duvardan dikme hattına, aynı katlı biçim (tek yön)
LZ_W, LZ_E = PZ + 5.5, PZ + 4.15
zs = fold_roof("roofL", xs, (-0.3, None), LZ_E, Y0, LZ_W + 0.35, LZ_W - 0.15, (roof_m2, roof_m), both=False, start_hi=False)

# ---------------- revak: dikmeler + kirişler + tavan
CY = 0.9 + 0.45
cols = [-9.4, -5.6, -2.0, 2.0, 5.6, 9.4]
for i, x in enumerate(cols):
    K.cyl(root, "col%d" % i, (x, CY, (PZ + LZ_E - 0.2) / 2), 0.22, LZ_E - 0.2 - PZ, lac, segs=14, col=True)
    K.cyl(root, "colBase%d" % i, (x, CY, PZ + 0.12), 0.32, 0.24, p["stone"], segs=12)
    K.box(root, "colCap%d" % i, (x, CY, LZ_E - 0.27), (0.55, 0.55, 0.14), p["wood_dk"])
H.beam(root, "portBeam", (X0 - 0.4, CY, LZ_E - 0.42), (X1 + 0.4, CY, LZ_E - 0.42), 0.3, 0.3, p["wood_dk"])
for i, x in enumerate(cols):
    H.beam(root, "tie%d" % i, (x, CY, LZ_E - 0.42), (x, Y0, LZ_E + 0.3), 0.18, 0.2, p["wood_dk"])
# K.box(root, "portCeil", (0, (CY + Y0) / 2, LZ_E + 0.35), (X1 - X0 + 0.6, Y0 - CY, 0.08), p["wood_lt"])
# revak fenerleri
for i, x in enumerate((-3.6, 3.6)):
    H.lantern(root, "lantern%d" % i, (x, CY, LZ_E - 1.3), p, r=0.26, h=0.6, red=False, hang=0.35, phase=i * 2.1)
# yan duvar boruları yok (kamu yapısı); revak önü taş fenerler (ışıksız taş tōrō)
for s in (-1, 1):
    x = s * 4.2
    K.box(root, "toroB%d" % s, (x, 0.45, 0.1), (0.6, 0.6, 0.2), p["stone"], col=True)
    K.cyl(root, "toroP%d" % s, (x, 0.45, 0.6), 0.12, 0.8, p["stone"], segs=8, col=True)
    K.box(root, "toroL%d" % s, (x, 0.45, 1.15), (0.45, 0.45, 0.35), p["stone"])
    for sy in (-1, 1):   # ışık gözü: iç ışık (ön-arka kâğıt pencere)
        K.box(root, "toroLight%d_%d" % (s, sy), (x, 0.45 + sy * 0.23, 1.15), (0.24, 0.02, 0.2), p["lantern_w"])
    K.cyl(root, "toroR%d" % s, (x, 0.45, 1.45), 0.4, 0.25, p["stone_dk"], segs=4, r2=0.05)

H.finalize_anim(NAME)
H.bevel_some(0.015, min_dim=4.0)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
