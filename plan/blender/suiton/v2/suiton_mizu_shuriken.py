# Suiton: Mizu Shuriken v2 (Suiton rehberi kart 059): içi boş yıldız biçimli su bıçakları. Palet J.
# yildiz: 4 kollu, ortası delik, kolları dönüş yönüne kıvrık yassı su bıçağı (Ø 0.64; XY düzlemi = oyunda yatay)
# kirik: aynı yıldız, çözülme sırası (A) ilk temas eden uçtan (+Y kolu) merkeze, sonra öbür uçlara
# mercek: elde düz su merceği (Ø 0.5), sivri uçlar ondan ayrılır
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_mizu_shuriken.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(59)


def yildiz(ad, A_fn, kirik=False):
    y = Yap()
    M = 64           # çevre örneği
    RI, RO = 0.065, 0.32
    NH = 3
    ust, alt = [], []
    for h in range(NH + 1):
        s = h / NH
        ru, ra = [], []
        for j in range(M):
            th = j / M * math.tau
            # kol profili: tepe noktalarda sivri (4 kol), aralarda içe göçük
            k = abs(math.cos(2 * th))
            r_dis = 0.1 + (RO - 0.1) * k ** 7
            r = RI + (r_dis - RI) * s
            sw = th + 0.42 * (r / RO) ** 2            # kollar dönüş yönüne kıvrılır
            kal = 0.03 * (1 - 0.85 * s) + 0.004
            x, yy = math.cos(sw) * r, math.sin(sw) * r
            uu = (r - RI) / (RO - RI)
            g = 0.85 if (h == NH and k > 0.9) else 0.05
            p_u = Vector((x, yy, kal)); p_a = Vector((x, yy, -kal))
            ru.append(y.nokta(p_u, uu, g, 0.3, (uu, j / M)))
            ra.append(y.nokta(p_a, uu, g, 0.3, (uu, j / M)))
        ust.append(ru); alt.append(ra)
    for h in range(NH):
        for j in range(M):
            j2 = (j + 1) % M
            y.F.append((ust[h][j], ust[h + 1][j], ust[h + 1][j2], ust[h][j2]))
            y.F.append((alt[h][j2], alt[h + 1][j2], alt[h + 1][j], alt[h][j]))
    for j in range(M):   # iç delik ve dış kenar duvarları
        j2 = (j + 1) % M
        y.F.append((ust[0][j2], alt[0][j2], alt[0][j], ust[0][j]))
        y.F.append((ust[NH][j], alt[NH][j], alt[NH][j2], ust[NH][j2]))
    y.A = [A_fn(v, r) for v, r in zip(y.V, y.R)]
    kur(y, ad)


yildiz("yildiz", lambda v, r: 1.0 - 0.8 * r)
# ilk temas ucu: +Y yönündeki kol (dönüşle kıvrılmış; açı 0.42 rad)
uc0 = Vector((math.cos(math.pi / 2 + 0.42) * 0.32, math.sin(math.pi / 2 + 0.42) * 0.32, 0))
yildiz("kirik", lambda v, r: min(1.0, 0.05 + (Vector((v.x, v.y, 0)) - uc0).length / 0.62))

# mercek: düz, kenarı ince, ortası dolgun disk; kenarında dört sivri çıkıntı başlangıcı
m = Yap()
NR, NH = 48, 4
for i in range(NR):
    a = i / NR * math.tau
    kk = abs(math.cos(2 * a)) ** 6
    for j in range(NH + 1):
        s = j / NH
        r = (0.25 + 0.06 * kk) * s
        for z in (1, -1):
            pass
        m.nokta(Vector((math.cos(a) * r, math.sin(a) * r, 0.035 * (1 - s * s))), s, 0.8 if (j == NH and kk > 0.5) else 0.05, 0.2, (s, i / NR))
for i in range(NR):
    for j in range(NH):
        a_, b_ = i * (NH + 1) + j, ((i + 1) % NR) * (NH + 1) + j
        m.F.append((a_, b_, b_ + 1, a_ + 1))
m.A = [1.0 - 0.6 * r for r in m.R]
kur(m, "mercek")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("suiton_mizu_shuriken", seviye=1)
if "--onizle" in sys.argv:
    onizle_su("suiton_mizu_shuriken", "J", yerlesim={"yildiz": (-0.8, 0, 0), "kirik": (0, 0, 0), "mercek": (0.8, 0, 0)},
              acilar=[("ust", (0, -0.3, 4), (0, 0, 0), 2.4), ("capraz", (-1.5, -2.0, 1.4), (0, 0, 0), 2.4)])
