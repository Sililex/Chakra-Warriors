# Doton: Doriku Gaeshi v2 (Doton rehberi kart 059): ön kenarından kaldırılan zemin siperi (dönen levha). Palet S.
# Levha çarpışma kutusuyla aynı: genişlik 3.6 (X), boy 3.0 (Z, menteşe 0'da), kalınlık 1.2 (Y ±0.6).
# Kullanıcıya bakan yüz (-Y = Godot +Z) eski zeminin üstü (ışık alan toprak), düşmana bakan yüz (+Y) koyu alt toprak;
# kalınlık boyunca katman: üstte ince açık toprak, ortada ana yüz, altta koyu kök. Üst kenar (eski uzak kenar) birkaç geniş kırıkla.
# Parçalar: tas_levha, tas_cukur (levhanın kalktığı yerde kalan dikdörtgen koyu çukur, +Y yönünde 0..3), tas_pul0..1 (pullar).
# Çıkış: godot/data/fx_doton_doriku_gaeshi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(59)

W, H, T = 3.6, 3.0, 1.2
ol = [(-W / 2, -0.35), (W / 2, -0.35), (W / 2, 1.2), (W / 2 + 0.04, 2.3)]
ol += [(W / 2 - 0.05, H - 0.1), (1.05, H + 0.02), (0.55, H - 0.22), (-0.1, H + 0.05), (-0.75, H - 0.15), (-1.35, H + 0.04), (-W / 2 + 0.03, H - 0.12)]
ol += [(-W / 2 - 0.04, 1.9), (-W / 2, 0.9)]
# kat: -Y (kullanıcı tarafı, eski üst yüz) -> +Y (düşman tarafı, eski alt yüz)
KAT = [(0.18, 1.0, 0.72), (0.62, 0.6, 0.3), (1.0, 0.1, 0.2)]
p = prizma(ol, T, 0.09, (0.1, 0.15), (0.8, 0.35), kat=KAT)
p.kur("tas_levha")

# ---- tas_cukur: levhanın yerinden kalkan zemin (koyu dip + eğimli kenar), menteşeden +Y'ye 3.0
c = Duz()
ic = [(-W / 2 + 0.15, 0.12), (W / 2 - 0.15, 0.12), (W / 2 - 0.2, H - 0.12), (-W / 2 + 0.2, H - 0.12)]
dis = [(-W / 2 - 0.12, -0.05), (W / 2 + 0.12, -0.05), (W / 2 + 0.1, H + 0.12), (-W / 2 - 0.1, H + 0.12)]
c.yuz([(x, y, 0.035) for x, y in ic], 0.02, 0.1)
for i in range(4):
    j = (i + 1) % 4
    q = [(dis[i][0], dis[i][1], 0.07), (dis[j][0], dis[j][1], 0.07), (ic[j][0], ic[j][1], 0.035), (ic[i][0], ic[i][1], 0.035)]
    c.yuz(q, 0.25, 0.3)
from d57_yardim import _yuzey_yukari
_yuzey_yukari(c)
c.kur("tas_cukur")

# ---- tas_pul: engellenen atışta yüzeyden düşen küçük pullar
for k in range(2):
    random.seed(5950 + k)
    ol2 = [(math.cos(a) * random.uniform(0.08, 0.13), math.sin(a) * random.uniform(0.06, 0.11)) for a in [i / 5 * math.tau + 0.3 for i in range(5)]]
    q = prizma(ol2, 0.05, 0.015, (1.0, 0.7), (0.1, 0.2), kat=[(1.0, 0.6, 0.3)])
    q.kur("tas_pul%d" % k)

disa_aktar("doton_doriku_gaeshi")
if "--onizle" in sys.argv:
    yer = {"tas_levha": ((0, 0, 0), (-12, 0, 0)), "tas_cukur": (0, 0.8, 0), "tas_pul0": (3.0, -1, 0.3), "tas_pul1": (3.4, -1, 0.3)}
    onizle_d("doton_doriku_gaeshi", "S", yerlesim=yer, acilar=[
        ("kullanici", (1.5, -9, 2.5), (0, 0, 1.4), 7.0),
        ("dusman", (-2.5, 10, 2.5), (0, 0, 1.4), 7.0),
        ("yan", (12, 0.5, 1.5), (0, 0.5, 1.5), 7.0),
        ("ust", (0, 1.0, 15), (0, 1.001, 0), 8.0),
    ])
