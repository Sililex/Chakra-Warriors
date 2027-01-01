# Raikiri Issen v2 (Raiton rehberi kart 047): kavrayıp yerde sürükleyen Raikiri. Palet E.
# Parçalar: el (kavrayan pençe: avuçtan öne kıvrılan dört kalın kırık ışın), yol (dar yaklaşma izi, 1 m +Y, oyunda boya ölçeklenir),
# kavra (temas noktası: elin sabit tuttuğu küçük sıkışık düğüm + kısa çevre çatlakları), bag (el ile hedef arası kısa bağ, 1 m +Y),
# oluk (sürüklemenin bıraktığı tek kesikli oluk parçası, 1 m +Y, yerde), son (fırlatmada uçta genişleyen yelpaze oluk).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r41_50_yardim import *

ID = "raikiri_issen"
basla(47)

# --- el: pençe gibi öne kıvrılan ışınlar
el = Y()
for k in range(4):
    a = (k - 1.5) * 0.45
    pts = egri((0, 0, 0), (math.sin(a) * 0.12, 0.18, 0.06), (math.sin(a) * 0.16, 0.34, -0.02), (math.sin(a) * 0.1, 0.42, -0.12), n=6)
    pts = [p + Vector(((random.random() - 0.5) * 0.03, 0, (random.random() - 0.5) * 0.03)) for p in pts]
    pts[0] = Vector((0, 0, 0))
    el.ekle(kanal(pts, 0.07, 0.01, g=1.0 if k in (1, 2) else 0.55, b=k / 4))
for k in range(5):
    a = k / 5 * math.tau
    el.ekle(kanal(kirik((0, 0.05, 0), (math.cos(a) * 0.2, 0.0, math.sin(a) * 0.2), 3, 0.05, tohum=k), 0.03, 0.0, g=0.25, b=0.6, a0=0.6))
el.kur("el", sert=True)

# --- yol: dar, neredeyse düz yaklaşma izi
yl = kanal(kirik((0, 0, 0), (0, 1, 0), 10, 0.015, tohum=2.0), 0.03, 0.07, g=0.6, b=0.2, r0=0.0, r1=1.0, a0=0.3, a1=1.0)
yl.kur("yol", sert=True)

# --- kavra: sıkışık düğüm + çevre çatlakları (temasa dönük, XZ düzlemi)
kv = Y()
for k in range(3):
    a = k * 2.1
    pts = [Vector((math.cos(a + i * 1.1) * 0.09, math.sin(i * 1.7) * 0.05, math.sin(a + i * 1.1) * 0.09)) for i in range(6)]
    kv.ekle(kanal(pts, 0.05, 0.05, g=1.0, b=0.9))
for k in range(6):
    a = k / 6 * math.tau + 0.3
    kv.ekle(kanal(kirik((0, 0, 0), (math.cos(a) * 0.45, 0, math.sin(a) * 0.45), 4, 0.07, tohum=k * 1.9), 0.05, 0.0, g=0.4, b=0.4))
kv.kur("kavra", sert=True)

# --- bag: el ile hedef arası kısa gergin bağ
bg = kanal(kirik((0, 0, 0), (0, 1, 0), 6, 0.06, tohum=7.0), 0.06, 0.06, g=1.0, b=0.3)
bg.ekle(dal_kur(kirik((0, 0, 0), (0, 1, 0), 6, 0.06, tohum=7.0), 3, 0.12, 0.015, g=0.2, tohum=3.0))
bg.kur("bag", sert=True)

# --- oluk parçası: yerde (yukarı bakan) kesikli kazınmış iz; kenarı sıyrık
ol = Y()
pts = kirik((0, 0, 0.02), (0, 1, 0.02), 6, 0.04, tohum=11.0)
for p in pts:
    p.z = 0.02
ol.ekle(kanal(pts, 0.32, 0.26, g=0.6, b=0.3, capraz=False, egim=90.0))
for s in (-1, 1):
    pp = [p + Vector((s * 0.2, 0, 0)) for p in kirik((0, 0.1, 0.02), (0, 0.9, 0.02), 4, 0.03, tohum=12 + s)]
    for p in pp:
        p.z = 0.02
    ol.ekle(kanal(pp, 0.04, 0.02, g=0.2, b=0.5, capraz=False, egim=90.0, a0=0.5))
ol.kur("oluk", sert=True)

# --- son: uçta genişleyen yelpaze (yerde): 5 kırık kol, ileri +Y
sn = Y()
for k in range(5):
    a = (k - 2) * 0.32
    e = Vector((math.sin(a) * 1.6, math.cos(a) * 1.6, 0.02))
    pts = kirik((0, 0, 0.02), e, 5, 0.12, tohum=k * 4.0)
    for p in pts:
        p.z = 0.02
    sn.ekle(kanal(pts, 0.36 if k == 2 else 0.2, 0.04, g=1.0 if k == 2 else 0.5, b=k / 5, capraz=False, egim=90.0))
sn.kur("son", sert=True)

disa_aktar(ID)

if "--onizle" in sys.argv:
    import bpy
    so = bpy.data.objects
    ren = {n: ("E", "kanal") for n in ("el", "yol", "kavra", "bag", "oluk", "son")}
    so["el"].location = (-2, 0, 0); so["kavra"].location = (-1, 0, 0); so["bag"].location = (0, 0, 0)
    so["oluk"].location = (1, 0, 0); so["son"].location = (2.5, 0, 0); so["yol"].location = (-3, 0, 0)
    onizle(ID, ren, [("ust", (0, 0.8, 6), (0, 0.8, 0), 7.0), ("capraz", (-3, -5, 4), (0, 0.5, 0), 7.0)])
