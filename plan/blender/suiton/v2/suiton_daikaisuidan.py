# Suiton: Daikaisuidan v2 (Suiton rehberi kart 091): uçuşta ağır, çarpınca sele açılan dev kütle. Palet W.
# Parçalar (ayrı kökler): sap (ağızdan dar boyun) · govde (önü basık, karnı sarkık, arkası uzayan asimetrik kütle; gerçek yarıçap 2.6 m = mermi)
# · kuyruk (arkadan sarkan akış dilleri) · kabuk (çarpınca yarılan alt kabuk yaprağı) · tac (temas tacı) · akinti (zemine yayılan geniş sel dili)
# · damla (kopan ağır damla) · islak dokusu. Çıkış: godot/data/fx_suiton_daikaisuidan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(91)
R0 = 2.6


# ---------------------------------------------------------------- gövde: u 0 ön (basık) → 1 arka (uzar); alt taraf ağır ve sarkık
def govde(u, v):
    a = v * math.tau
    if u < 0.16:
        pr = (u / 0.16) ** 0.42
    else:
        pr = math.cos(((u - 0.16) / 0.84) * math.pi * 0.5) ** 0.75   # yuvarlak omuz, arkası sivrilerek uzar
    y = 2.1 - 7.2 * u
    s, c = math.sin(a), math.cos(a)
    lob = 1.0 + 0.09 * math.sin(a * 3 + u * 5.0 + 0.7) * u + 0.05 * n3(c * 1.3, s * 1.3, u * 3.0)
    rr = R0 * pr * lob
    x = c * rr * 1.04
    z = s * rr * (0.92 if s > 0 else 1.12) - 0.42 * pr * u          # alt yarı ağır, arka karın sarkar
    x += 0.35 * u * u * math.sin(u * 4.0)                              # hafif asimetrik kuyruk kayması
    p = Vector((x, y, z))
    # köpük: basık ön sınırın kırılan dudağı + arka yan yüzeyde akışla geriye kayan kesik şeritler
    g = 0.0
    if 0.05 < u < 0.14:
        g = 0.74
    elif u > 0.35:
        g = 0.68 if n3(u * 5.0, c * 2.2, s * 2.2 + 4.0) > 0.28 else 0.0
    return p, u, g, 0.2, 1.0 - 0.55 * u


govde_y = yuzey(govde, 22, 22)
govde_y.kur("govde")

# ---------------------------------------------------------------- kuyruk: arka yarıdan geriye sarkan 4 akış dili (ağır, aşağı eğik)
ky = Su()
for k in range(4):
    a = (k / 4 + 0.125) * math.tau + random.uniform(-0.3, 0.3)
    pts = []
    for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):                # gövde yüzeyine yapışık başlar, arkada serbest kalıp aşağı sarkar
        u = 0.45 + 0.55 * t
        pr = math.cos(((u - 0.16) / 0.84) * math.pi * 0.5) ** 0.75 if u < 1 else 0.0
        rr = R0 * pr * 0.97 + 0.12
        yy = 2.1 - 7.2 * u - 2.6 * max(0.0, t - 0.55) / 0.45
        pts.append(Vector((math.cos(a) * rr + 0.25 * math.sin(t * 5 + k) * t, yy, math.sin(a) * rr - 1.2 * t * t)))
    kal = random.uniform(0.32, 0.45)
    ky.ekle(boru(pts, lambda u, kal=kal: kal * (1 - u) ** 0.8 + 0.03, nu=14, nv=8, foam=lambda u, v: 0.7 if u > 0.82 else 0.0,
                 alfa=lambda u, v: 1.0 - u * 0.8, faz=random.random(), bas=0.5))
ky.kur("kuyruk")

# ---------------------------------------------------------------- sap: ağızdan çıkan dar boyun (+Y, 1 m; oyunda boyu uzatılır), ucu hazneye açılır
sap = boru([Vector((0, 0, 0)), Vector((0, 0.35, 0.01)), Vector((0, 0.7, 0.0)), Vector((0, 1.0, 0.0))],
           lambda u: 0.12 + 0.05 * u + 0.25 * u ** 4, nu=12, nv=10, foam=lambda u, v: 0.65 if (v * 8 + u * 3) % 2 < 0.5 and u > 0.3 else 0.0,
           alfa=lambda u, v: 0.4 + 0.6 * u, faz=0.6, uc=True)
sap.kur("sap")


# ---------------------------------------------------------------- kabuk: alt kabuğun bir yaprağı (küre parçası, 120°), çarpınca yarılıp dışa açılır
def kabuk(u, v):
    el = math.radians(-85 + 95 * u)                      # alttan yana
    az = math.radians(-60 + 120 * v)
    r = R0 * (1.0 + 0.05 * n3(u * 3, v * 3, 1.2))
    kal = 0.0
    p = Vector((math.sin(az) * math.cos(el) * r, math.cos(az) * math.cos(el) * r * 0.95, math.sin(el) * r * 1.05))
    yirt = abs(v - 0.5) * 2
    g = 0.8 if u > 0.86 or yirt > 0.9 else 0.0           # yırtık kenarlar köpüklü
    return p, u, g, 0.4, 0.25 + 0.75 * (1 - u) * (1 - 0.5 * yirt)


kb = yuzey(kabuk, 10, 12, kapali=False, kutup=False)
# levhaya kalınlık: iç yüz (biraz küçük, ters)
ic = yuzey(lambda u, v: (lambda p: (p[0] * 0.9, *p[1:]))(kabuk(u, v)), 10, 12, kapali=False, kutup=False, ters=True)
kb.ekle(ic)
kb.kur("kabuk")


# ---------------------------------------------------------------- temas tacı: yerde açılan dik duvar, tepesi kesik sivri diller (yarıçap 1, oyunda ölçeklenir)
def tac(u, v):
    a = v * math.tau
    dis = max(0.0, math.cos(a * 7 + 0.8)) ** 3 * 0.9 + max(0.0, math.cos(a * 11 + 2.0)) ** 4 * 0.5
    h = (0.55 + dis + 0.12 * n3(math.cos(a) * 2, math.sin(a) * 2, 3.0)) * u
    r = 1.0 + 0.35 * u ** 1.6 + 0.1 * dis * u
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    return p, u, 0.85 if u > 0.72 else 0.0, 0.5, 1.0 - 0.7 * u


tc = yuzey(tac, 6, 44, kapali=True, kutup=False)
tc.ekle(yuzey(lambda u, v: (lambda q: (Vector((q[0].x * 0.86, q[0].y * 0.86, q[0].z)), *q[1:]))(tac(u, v)), 6, 44, kapali=True, kutup=False, ters=True))
tc.kur("tac")


# ---------------------------------------------------------------- akıntı: zemine yayılan geniş yassı sel dili (+Y boyunca 6 m), ön kıyısı köpüklü
def akinti(u, v):
    a = v * math.tau
    gen = (1.2 + 0.5 * math.sin(u * math.pi) ** 0.7) * (1.0 - 0.75 * u ** 3) * (min(1.0, u / 0.06) ** 0.5)
    x = math.cos(a) * gen
    z = max(0.0, math.sin(a)) * (0.32 * (1 - 0.6 * u)) - max(0.0, -math.sin(a)) * 0.02
    x += 0.45 * math.sin(u * 3.4 + 0.6) * u
    y = 6.0 * u
    kiy = abs(math.cos(a))
    g = 0.78 if (u > 0.82 or (kiy > 0.93 and n3(u * 8, 0.3, 1.0) > 0.0)) else 0.0
    return Vector((x, y, z)), u, g, 0.7, 1.0 - 0.8 * u


ak = yuzey(akinti, 18, 14)
ak.kur("akinti")

# ---------------------------------------------------------------- kopan ağır damla (gözyaşı, -Y ucuna incelir)
dm = yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.22 * math.sin(math.pi * u) ** 0.8 * (1.0 - 0.55 * u),
                                 0.25 - 0.75 * u,
                                 math.sin(v * math.tau) * 0.2 * math.sin(math.pi * u) ** 0.8 * (1.0 - 0.55 * u))), u, 0.7 if u < 0.15 else 0.0, 0.3, 1.0),
           8, 8)
dm.kur("damla")

disa_aktar("suiton_daikaisuidan", {"islak": islak_doku(256, 1.3, kol=5)})
if "--onizle" in sys.argv:
    onizle_su("suiton_daikaisuidan", "sW",
              yerlesim={"sap": (-5, 2, 0), "kabuk": (7, -2, 0), "tac": (7, 6, 0), "akinti": (-9, -4, -2.5), "damla": (-5, 0, 0)},
              acilar=[("yan", (30, 0, 1.5), (0, 0, 0), 22.0), ("capraz", (-14, 16, 9), (0, 0, 0), 22.0), ("ust", (0, 0, 30), (0, 0, 0), 24.0)])
