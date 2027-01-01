# Raiden v2 (Raiton rehberi kart 045): hareket eden iki beden arasında gergin elektrik köprüsü. Palet E.
# Parçalar: el (avuçta toplanan kısa, sıkışık ışınlar: iki el soketi), ip (iki ucu sabit gergin ana kanal, 1 m, +Y; oyunda her kare
# iki el arasına boyca ölçeklenir; kısa dallar yalnız yanlardan), ip_kalin (temas anında bir an kalınlaşan ikinci omurga),
# sar (hedefi saran iki turluk kırık sarmal + bel halkası).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raiden"
basla(45)

# --- el: avuçtan çıkan 7 kısa kırık ışın + küçük çekirdek
el = Y()
for k in range(7):
    a = k / 7 * math.tau + random.random() * 0.4
    e = Vector((math.cos(a) * 0.26, 0.12 * (random.random() - 0.3), math.sin(a) * 0.26))
    pts = kirik((0, 0, 0), e, 4, 0.06, tohum=k * 1.7)
    el.ekle(kanal(pts, 0.05, 0.0, g=1.0 if k % 2 == 0 else 0.45, b=k / 7))
for k in range(3):
    a = k * 2.1
    pts = [Vector((math.cos(a + i * 0.9) * 0.07, math.sin(i * 1.3) * 0.04, math.sin(a + i * 0.9) * 0.07)) for i in range(6)]
    el.ekle(kanal(pts, 0.04, 0.04, g=0.8, b=0.9))
el.kur("el", sert=True)

# --- ip: kökten uca gergin, kırıkları küçük (gerilim), dallar yanlardan
pts = kirik((0, 0, 0), (0, 1, 0), 12, 0.035, tohum=4.0)
ip = kanal(pts, 0.05, 0.05, g=1.0, b=0.2)
ip.ekle(dal_kur(pts, 6, 0.12, 0.018, g=0.3, sapma=0.3, yon=(1.2, 0, 0), tohum=8.0, parca=3))
ip.ekle(dal_kur(pts, 5, 0.1, 0.016, g=0.3, sapma=0.3, yon=(-1.2, 0, 0), tohum=13.0, parca=3))
ip.kur("ip", sert=True)

pts = kirik((0, 0, 0), (0, 1, 0), 9, 0.05, tohum=21.0)
ipk = kanal(pts, 0.11, 0.11, g=1.0, b=0.6)
ipk.kur("ip_kalin", sert=True)

# --- sar: iki tur kırık sarmal (r 0.45, z 0.35 → 1.45) + bel halkası
pts = []
for i in range(49):
    u = i / 48
    a = u * 2 * math.tau
    r = 0.45 + 0.03 * math.sin(i * 2.9)
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.35 + 1.1 * u + 0.03 * math.sin(i * 3.7))))
sr = kanal(pts, 0.06, 0.04, g=1.0, b=0.3)
hl = [Vector((math.cos(i / 30 * math.tau) * 0.5, math.sin(i / 30 * math.tau) * 0.5, 0.95 + 0.04 * math.sin(i * 2.3))) for i in range(31)]
sr.ekle(kanal(hl, 0.03, 0.03, g=0.4, b=0.7, a0=0.6))
sr.kur("sar", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {"el": ("E", "kanal"), "ip": ("E", "kanal"), "ip_kalin": ("E", "kanal"), "sar": ("E", "kanal")}
    so["ip"].scale = (1, 3, 1); so["ip"].location = (-1.5, 0, 1)
    so["ip_kalin"].scale = (1, 3, 1); so["ip_kalin"].location = (-1.0, 0, 1)
    so["el"].location = (-2.5, 0, 1)
    so["sar"].location = (1.5, 1.5, 0)
    onizle(ID, ren, [("on", (0, -8, 1.2), (0, 1.5, 1.0), 6.0), ("ust", (0, 1.5, 8), (0, 1.5, 0), 6.0)])
