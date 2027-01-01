# Doton: Dorojigoku v2 (Doton rehberi kart 037, palet M): merkezi açık koyu toprak hunisi (karınca aslanı çukuru).
# Parçalar (Blender +Z yukarı, merkez hedefin ayak dibi):
#   camur_halka0..2 : içten dışa üç basamaklı halka sırtı; her biri içe eğimli, iç kenarında koyu basamak gölgesi; dış halka zeminden
#                     ~0.38 m yükselen kenar. Zemini kesmeden huni: yüzey merkeze doğru zemine iner, boğaz koyu (R düşük).
#   camur_bogaz     : boğazdaki koyu disk
#   camur_oluk      : dıştan içe kıvrılan iki koyu oluk (spiral şerit); A dıştan içe (oyunda dıştan içe çizilir)
#   camur_yaka      : hedefin bacaklarını beline kadar saran ağır çamur yakası (üstü açık), sarkan loblar
#   tas_cakil0..2   : çeperde dönüp boğazda kaybolan çakıllar
# Çıkış: godot/data/fx_doton_dorojigoku.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d33_40_yardim import *

basla(37)
ID = "doton_dorojigoku"
toplam = 0

# radyal profil: (yarıçap, yükseklik, R)  dıştan içe
HALKA = [
    [(2.65, -0.06, 0.0), (2.5, 0.12, 0.6), (2.32, 0.36, 1.0), (2.18, 0.38, 1.0), (1.95, 0.3, 0.8), (1.82, 0.26, 0.15), (1.74, 0.2, 0.05)],
    [(1.86, 0.18, 0.1), (1.78, 0.27, 1.0), (1.55, 0.23, 0.85), (1.3, 0.17, 0.6), (1.16, 0.14, 0.12), (1.08, 0.09, 0.04)],
    [(1.2, 0.08, 0.1), (1.12, 0.16, 1.0), (0.9, 0.12, 0.7), (0.68, 0.07, 0.35), (0.52, 0.035, 0.08), (0.44, 0.01, 0.0)],
]
for hi, prof in enumerate(HALKA):
    random.seed(370 + hi)
    ev = random.uniform(0, 6)
    n = len(prof) - 1

    def fn(u, w, prof=prof, ev=ev, hi=hi):
        k = u * n
        i = min(int(k), n - 1)
        t = k - i
        a, b = prof[i], prof[i + 1]
        r = a[0] + (b[0] - a[0]) * t
        z = a[1] + (b[1] - a[1]) * t
        rr = a[2] + (b[2] - a[2]) * t
        ang = w * math.tau
        # basamak kenarı hafif dalgalı (kesik, düzensiz), merkezcil kıvrım: açıya göre küçük spiral kayma
        r *= 1.0 + 0.035 * math.sin(ang * 5 + ev + r * 2.0) + 0.02 * noise.noise(Vector((math.cos(ang) * 2, math.sin(ang) * 2, hi + ev)))
        z += 0.025 * math.sin(ang * 3 + r * 4 + ev) * (1 if z > 0.05 else 0)
        return Vector((math.cos(ang) * r, math.sin(ang) * r, z)), rr, 0.0, (hi * 0.3 + w) % 1.0
    y = halka_yuzey(fn, n, 24)
    yap_kur(y, "camur_halka%d" % hi, A=lambda i, p: 0.25 + 0.75 * min(1.0, math.hypot(p.x, p.y) / 2.6))
    toplam += len(y.F) * 2 * 4

# boğaz diski
y = Yap()
m0 = y.nokta(Vector((0, 0, 0.012)), 0.0, 0.0, 0.0, (0.5, 0.5))
hk = [y.nokta(Vector((math.cos(j / 16 * math.tau) * 0.47, math.sin(j / 16 * math.tau) * 0.47, 0.012)), 0.0, 0.0, 0.0, (0.5, 0.5)) for j in range(16)]
for j in range(16):
    y.F.append((m0, hk[j], hk[(j + 1) % 16]))
yap_kur(y, "camur_bogaz")

# iki spiral oluk: dış kenardan boğaza, yüzeyin 1 cm üstünde, koyu (R = 0), A: dış uç yüksek (önce görünür)
def yuzey_z(r):
    for prof in HALKA:
        for (r1, z1, _), (r2, z2, _) in zip(prof, prof[1:]):
            if r2 <= r <= r1:
                return z1 + (z2 - z1) * (r1 - r) / (r1 - r2) if r1 != r2 else z1
    return 0.0


ol = Yap()
for s in range(2):
    N = 24
    sat = []
    for i in range(N + 1):
        u = i / N
        r = 2.25 - 1.8 * u
        ang = s * math.pi + u * math.pi * 1.35
        gen = 0.16 * (1 - 0.6 * u)
        c = Vector((math.cos(ang) * r, math.sin(ang) * r, 0))
        tg = Vector((-math.sin(ang), math.cos(ang), 0))
        sat.append([ol.nokta(c - tg * gen * 0.5 + Vector((0, 0, yuzey_z(r) + 0.015)), 0.0, 0.0, 0.0, (u, 0)),
                    ol.nokta(c + tg * gen * 0.5 + Vector((0, 0, yuzey_z(r) + 0.015)), 0.0, 0.0, 0.0, (u, 1))])
    for i in range(N):
        ol.F.append((sat[i][0], sat[i][1], sat[i + 1][1], sat[i + 1][0]))
ob = yap_kur(ol, "camur_oluk", A=lambda i, p: 0.05 + 0.95 * min(1.0, (math.hypot(p.x, p.y) - 0.45) / 1.8))
toplam += len(ol.F) * 2 * 4

# yaka: tabanı 0.95, belde 0.36 açık ağız; dış yüzde sarkan loblar
random.seed(379)
YAKA = [(0.98, -0.12), (0.92, 0.12), (0.75, 0.4), (0.58, 0.68), (0.45, 0.9), (0.39, 1.02), (0.36, 1.06), (0.33, 1.0), (0.31, 0.88)]


def fn_y(u, w):
    k = u * (len(YAKA) - 1)
    i = min(int(k), len(YAKA) - 2)
    t = k - i
    r = YAKA[i][0] + (YAKA[i + 1][0] - YAKA[i][0]) * t
    z = YAKA[i][1] + (YAKA[i + 1][1] - YAKA[i][1]) * t
    ang = w * math.tau
    lob = 0.08 * max(0.0, math.sin(ang * 7 + 0.6)) ** 2 * (1 - abs(u - 0.4) * 1.6)
    r *= 1.0 + lob + 0.03 * noise.noise(Vector((math.cos(ang) * 2, math.sin(ang) * 2, z * 3)))
    return Vector((math.cos(ang) * r, math.sin(ang) * r, z - lob * 0.5)), max(0.0, min(1.0, (z + 0.05) / 0.25)) * (0.4 if u > 0.8 else 1.0), 0.0, w


y = halka_yuzey(fn_y, 8, 18)
yap_kur(y, "camur_yaka", A=lambda i, p: 0.2 + 0.8 * min(1.0, max(0.0, p.z) / 1.05))
toplam += len(y.F) * 2 * 4

for v in range(3):
    random.seed(3790 + v)
    pts = tas_noktalari(0.07, 0.06, 0.05, n=8, puruz=0.25)
    toplam += ucgen_say(kaya("tas_cakil%d" % v, pts, pah=0.008))

print("TOPLAM UCGEN (yaklasik)", toplam)
disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"tas_cakil0": (1.5, 0.4, 0.3), "tas_cakil1": (-1.2, 0.9, 0.25), "tas_cakil2": (0.4, -1.4, 0.22)}
    onizle_isikli(ID, "M", yer, [("on", (0, -7, 1.6), (0, 0, 0.4), 6.5), ("yan", (7, 0, 1.0), (0, 0, 0.4), 6.5),
                                 ("ust", (0, -0.01, 8), (0, 0, 0), 6.2), ("omuz", (1.8, -5.5, 3.0), (0, 0, 0.3), -32)],
                  renkler={"tas_cakil0": "T", "tas_cakil1": "T", "tas_cakil2": "T"},
                  camurlar=("camur_halka0", "camur_halka1", "camur_halka2", "camur_bogaz", "camur_oluk", "camur_yaka"))
