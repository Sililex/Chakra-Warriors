# Uchiha Ryū Shurikenjutsu "Ikazuchi": Sanren v2 (Raiton rehberi kart 043): üç ardışık elektrikli şuriken. Palet J (silah).
# Parçalar: sert_metal (dört kollu şuriken: önce metal silüeti; sırttan kesici kenara inen temiz pahlı yüzler, ortada delik),
# kenar (kesici kenarı saran ince akım halkası), iz (kısa, incelen art iz; dünyada kalır), ucgen (isabette bağımsız üçgen kıvılcım).
# Şuriken yatay düzlemde (Blender XY = Godot XZ): mermi kendi ekseninde döner.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "uchiha_ryu_shurikenjutsu_ikazuchi_sanren"
basla(43)

N = 96          # çevre örneği (kavisli kesici kenar pürüzsüz)
R_DELIK = 0.022
R_IC = 0.05
H = 0.013       # sırt yüksekliği (yarı kalınlık)


def dis(q):
    """4 kollu kesici kenar: kollar arasında içe kavis, uçta sivri"""
    a = (q % (math.pi / 2)) / (math.pi / 2)        # 0..1 bir kol aralığı (0 ve 1 uç)
    s = abs(a - 0.5) * 2                            # 1 uçta, 0 kollar arası
    return 0.06 + 0.11 * s ** 2.2


y = Y()
ring = []
for ri, (rf, z) in enumerate([(lambda q: R_DELIK, H * 0.8), (lambda q: R_IC, H), (lambda q: R_IC + (dis(q) - R_IC) * 0.45, H * 0.55),
                               (dis, 0.0)]):
    hk_ust, hk_alt = [], []
    for j in range(N):
        q = j / N * math.tau + math.pi / 4
        r = rf(q)
        # sırt: kolun orta çizgisinde hafif yüksek (pah yüzleri kola doğru iner)
        a = (q % (math.pi / 2)) / (math.pi / 2)
        sirt = 1.0 - min(1.0, abs(a - 0.5) * 2) if ri == 2 else 1.0
        zz = z * (0.75 + 0.25 * (1 - abs(abs(a - 0.5) * 2 - 1))) if ri == 2 else z
        p = (math.cos(q) * r, math.sin(q) * r)
        g = 1.0 if ri == 3 else 0.2
        hk_ust.append(y.nokta((p[0], p[1], zz), ri / 3, g, 0.5, (ri / 3, j / N)))
        hk_alt.append(y.nokta((p[0], p[1], -zz), ri / 3, g, 0.5, (ri / 3, j / N)))
    ring.append((hk_ust, hk_alt))
for ri in range(3):
    U0, A0 = ring[ri]; U1, A1 = ring[ri + 1]
    for j in range(N):
        j2 = (j + 1) % N
        y.F.append((U0[j], U0[j2], U1[j2], U1[j]))
        y.F.append((A0[j2], A0[j], A1[j], A1[j2]))
# delik duvarı
U0, A0 = ring[0]
for j in range(N):
    j2 = (j + 1) % N
    y.F.append((A0[j], A0[j2], U0[j2], U0[j]))
y.kur("sert_metal", sert=True)

# --- kenar akımı: kesici kenarın hemen dışında kapalı kırık halka (ince), kollarda daha parlak
pts = []
for j in range(121):
    q = j / 120 * math.tau + math.pi / 4
    r = dis(q) + 0.008 + 0.004 * math.sin(j * 2.7)
    pts.append(Vector((math.cos(q) * r, math.sin(q) * r, 0.003 * math.sin(j * 1.3))))
kn = kanal(pts, 0.016, 0.016, g=0.8, b=0.3)
kn.kur("kenar", sert=True)

# --- iz: kökten (şuriken) geriye 0.8 m, kırık, incelen; ileri +Y (kök önde)
pts = kirik((0, 0, 0), (0, -0.8, 0), 7, 0.03, tohum=3.0)
iz = kanal(pts, 0.05, 0.006, g=0.6, b=0.2, a0=1.0, a1=0.25)
iz.ekle(dal_kur(pts, 2, 0.12, 0.012, g=0.2, tohum=6.0, aralik=(0.2, 0.6)))
iz.kur("iz", sert=True)

# --- üçgen kıvılcım: 120° aralı üç kırık ışın + uçlarını bağlayan ince kenar (üçgen), XY düzleminde
uc = Y()
uclar = []
for k in range(3):
    a = math.pi / 2 + k * math.tau / 3
    e = Vector((math.cos(a) * 0.42, math.sin(a) * 0.42, 0))
    uclar.append(e)
    uc.ekle(kanal(kirik((0, 0, 0), e, 4, 0.05, tohum=k * 2.0), 0.08, 0.0, g=1.0, b=0.7))
for k in range(3):
    a, b = uclar[k] * 0.8, uclar[(k + 1) % 3] * 0.8
    uc.ekle(kanal(kirik(a, b, 4, 0.04, tohum=10 + k), 0.025, 0.025, g=0.3, b=0.4, a0=0.6))
uc.kur("ucgen", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"sert_metal": ("METAL", "govde"), "kenar": ("J", "kanal"), "iz": ("J", "kanal"), "ucgen": ("J", "kanal")}
    so["ucgen"].location = (0.9, 0, 0)
    so["iz"].location = (-0.6, 0.4, 0)
    onizle(ID, ren, [("ust", (0.1, 0, 4), (0.1, 0, 0), 2.2), ("capraz", (-1.2, -1.6, 1.2), (0, 0, 0), 0.6)])
