# Doton: Doha no Jutsu v2 (Doton rehberi kart 053): yuvarlanarak içine alan ağır çamur dalgası.
# Parçalar: dalga gövdesi (alçak arka sırt → tepe → öne kıvrılan dudak → dudak altında KOYU kıvrım boşluğu; uçlara doğru incelir,
# tepe loblu), dönen dudak rulosu (kendi altına döner), arkada kalan loblu çamur örtüsü, bacak çevresi yığını, 2 çamur topağı.
# Organik: dışa aktarımda bir kez yumuşak alt bölüm (köşesiz). Köşe rengi R: 0 kıvrım içi / taban (koyu), 1 dış yüz.
# Eksen: Blender X = genişlik, +Y = ilerleme (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_doton_doha.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(53)
ID = "doton_doha"
W = 2.6
# kesit (Y, Z, R): arka taban → sırt → tepe → dudak → kıvrılan uç → dudak altı boşluk → ön ayak → taban
KES = [(-2.4, 0.0, 0.35), (-1.6, 0.42, 1.0), (-0.8, 1.05, 1.0), (-0.1, 1.55, 1.0), (0.5, 1.75, 1.0), (1.15, 1.6, 1.0),
       (1.55, 1.2, 1.0), (1.35, 0.84, 0.8), (0.98, 0.76, 0.0), (0.66, 0.66, 0.0), (0.55, 0.46, 0.1), (0.8, 0.22, 0.6),
       (1.12, 0.02, 0.5), (0.3, -0.06, 0.0), (-1.0, -0.06, 0.0)]


def dalga():
    y = Yap()
    NX = 18
    m = len(KES)
    sira = []
    for i in range(NX + 1):
        u = i / NX
        x = (u * 2 - 1) * W
        k = max(0.0, 1.0 - abs(u * 2 - 1) ** 3.5) ** 0.5            # uçlara doğru incelir
        lob = 1.0 + 0.13 * math.sin(u * 9.0 + 0.6) + 0.07 * noise.noise(Vector((u * 5, 0.3, 1.1)))
        ileri = 0.25 * math.sin(u * 5.3 + 1.0)                       # tepe çizgisi düz değil
        hk = []
        for j, (yy, zz, r) in enumerate(KES):
            hz = zz * max(0.02, k) * lob
            yv = yy * (0.2 + 0.8 * k) + ileri * (zz / 1.7)
            n = noise.noise(Vector((x * 0.9, yy * 0.8, zz * 0.9 + 4.0)))
            hk.append(y.nokta(Vector((x, yv + 0.06 * n, hz + 0.05 * n * (zz > 0.1))), r, 0.3, u, (u, j / m)))
        sira.append(hk)
    for i in range(NX):
        for j in range(m):
            a, b = sira[i][j], sira[i][(j + 1) % m]
            c, d = sira[i + 1][(j + 1) % m], sira[i + 1][j]
            y.F.append((a, d, c, b))
    # uç kapakları
    for hk, ters in ((sira[0], False), (sira[-1], True)):
        mrk = y.nokta(sum((y.V[q] for q in hk), Vector()) / len(hk), 0.3, 0.3, 0.0, (0.5, 0.5))
        for j in range(m):
            f = (hk[j], hk[(j + 1) % m], mrk)
            y.F.append(tuple(reversed(f)) if ters else f)
    A = [max(0.05, min(1.0, 0.15 + 0.8 * (v.y + 2.4) / 3.5)) for v in y.V]
    return y, A


y, A = dalga()
yap_nesne("govde", y, A=A)

# dudak rulosu: X boyunca loblu silindir (oyunda kendi ekseninde döner: dudak kendi altına yuvarlanır)
y = Yap()
NX, M = 16, 12
sira = []
for i in range(NX + 1):
    u = i / NX
    x = (u * 2 - 1) * W * 0.92
    k = max(0.0, 1.0 - abs(u * 2 - 1) ** 3) ** 0.5
    hk = []
    for j in range(M):
        a = j / M * math.tau
        rr = 0.36 * max(0.12, k) * (1.0 + 0.22 * math.sin(a * 3 + u * 7) + 0.1 * noise.noise(Vector((u * 6, math.cos(a), math.sin(a)))))
        hk.append(y.nokta(Vector((x, math.cos(a) * rr, math.sin(a) * rr)), 0.25 + 0.75 * (0.5 + 0.5 * math.sin(a * 3 + u * 7)), 0.3, u, (u, j / M)))
    sira.append(hk)
for i in range(NX):
    for j in range(M):
        y.F.append((sira[i][j], sira[i + 1][j], sira[i + 1][(j + 1) % M], sira[i][(j + 1) % M]))
for hk, ters in ((sira[0], True), (sira[-1], False)):
    mrk = y.nokta(sum((y.V[q] for q in hk), Vector()) / len(hk), 0.5, 0.3, 0.0, (0.5, 0.5))
    for j in range(M):
        f = (hk[j], hk[(j + 1) % M], mrk)
        y.F.append(tuple(reversed(f)) if ters else f)
yap_nesne("dudak", y)

# arkada kalan çamur örtüsü: loblu kenarlı ince, kabarık levha (5.2 × 3.0)
y = Yap()
NR, NA = 5, 40
mrk = y.nokta(Vector((0, 0, 0.13)), 1.0, 0.3, 0.5, (0.5, 0.5))
halka = []
for i in range(1, NR + 1):
    u = i / NR
    hk = []
    for j in range(NA):
        a = j / NA * math.tau
        kenar = 1.0 + 0.16 * math.sin(a * 5 + 0.4) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 7.0)))
        px, py = math.cos(a) * 2.6 * kenar * u, math.sin(a) * 1.5 * kenar * u
        z = 0.13 * (1 - u ** 3) + 0.04 * noise.noise(Vector((px * 0.8, py * 0.8, 2.0))) * (1 - u) + 0.005
        hk.append(y.nokta(Vector((px, py, z)), 1.0 if u < 0.99 else 0.35, 0.3, (a / math.tau), (px / 6 + 0.5, py / 4 + 0.5)))
    halka.append(hk)
for j in range(NA):
    y.F.append((mrk, halka[0][j], halka[0][(j + 1) % NA]))
for i in range(NR - 1):
    for j in range(NA):
        y.F.append((halka[i][j], halka[i + 1][j], halka[i + 1][(j + 1) % NA], halka[i][(j + 1) % NA]))
A = [max(0.05, 1.0 - min(1.0, math.hypot(v.x / 2.6, v.y / 1.5)) * 0.9) for v in y.V]
yap_nesne("iz", y, A=A)

# bacak çevresi yığını: içi boş, loblu halka tümsek (iç yarıçap 0.22, dış 0.7, boy 0.5)
y = Yap()
NA, NS = 24, 10
sira = []
for i in range(NA):
    a = i / NA * math.tau
    lob = 1.0 + 0.18 * math.sin(a * 4 + 1.0)
    hk = []
    for j in range(NS + 1):
        b = j / NS * math.pi        # dış taban → tepe → iç taban
        rr = 0.46 + 0.24 * math.cos(b) * lob
        zz = 0.5 * math.sin(b) * lob * (0.85 + 0.15 * math.sin(a * 3))
        hk.append(y.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, zz - 0.04)), min(1.0, zz * 3.0), 0.3, a / math.tau, (a / math.tau, j / NS)))
    sira.append(hk)
for i in range(NA):
    for j in range(NS):
        y.F.append((sira[i][j], sira[(i + 1) % NA][j], sira[(i + 1) % NA][j + 1], sira[i][j + 1]))
yap_nesne("yigin", y, A=[0.2 + 0.8 * min(1.0, v.z / 0.5) for v in y.V])

for i in range(2):
    yap_nesne("topak%d" % i, yumru((0, 0, 0), (0.22, 0.18, 0.16), lob=0.25, tohum=i * 1.7, m=12, n=8))

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["dudak"].location = (0, 1.12, 1.18)
    bpy.data.objects["iz"].location = (0, -4.2, 0)
    bpy.data.objects["yigin"].location = (4.2, 2.5, 0)
    bpy.data.objects["topak0"].location = (-3.5, 2, 0.8)
    bpy.data.objects["topak1"].location = (-3.0, 2.6, 1.2)
    onizle_d(ID, "M", acilar=[("on", (0, 9, 2.0), (0, 0, 0.8), 9.0), ("yan", (10, 0, 1.5), (0, -1, 0.8), 10.0),
                              ("omuz", (-4, -8, 3.0), (0, 0, 0.8), -26), ("ust", (0, -1, 14), (0, -1, 0), 11.0)])
