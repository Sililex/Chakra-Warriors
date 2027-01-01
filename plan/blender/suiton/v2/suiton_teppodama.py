# Suiton: Teppōdama v2 (Suiton rehberi kart 041): yoğun, neredeyse yuvarlak dev su mermisi.
# Ön yüz gergin ve basık, arkası hafif uzar (balon değil); içte iki kavisli yansıma (ayrı parçalar, Godot'ta farklı hızda döner);
# ayrı kökler: gövde / iz / temas tacı. Çıkış: godot/data/fx_suiton_teppodama.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(41)


# ---------------------------------------------------------------- 1) gövde (yarıçap ~1, ön +Y basık, arka -Y'ye 1.25 uzar)
def govde(u, v):
    a = v * math.tau
    th = u * math.pi                      # 0 ön kutup, pi arka kutup
    ax = math.cos(th)
    y = ax * (0.86 if ax > 0 else 1.22)   # ön basık, arka uzar
    r = math.sin(th) ** (0.85 if ax > 0 else 1.0)
    r *= 1.0 + 0.05 * math.sin(a * 3 + u * 4) * u * u     # arkada yumuşak lob (çekilen su)
    p = Vector((math.cos(a) * r, y, math.sin(a) * r * 0.97))
    p += Vector((noise.noise(p * 1.3 + Vector((2, 0, 0))), noise.noise(p * 1.3 + Vector((0, 5, 0))), noise.noise(p * 1.3 + Vector((0, 0, 7))))) * 0.035 * u
    # köpük: yalnız arka dudakta (kopan su), ön temiz
    g = max(0.0, (u - 0.7) / 0.3) * (0.55 + 0.5 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 1.3))))
    return p, u, g, 0.3 + 0.4 * random.random() * 0, 1.0 - 0.75 * u
govde_y = yuzey(govde, 16, 22)
govde_y.kur("govde", kapali=True)


# ---------------------------------------------------------------- 2) iki kavisli yansıma (yüzeye yakın hilal şeritler, açık ton)
def hilal(ad, r0, a0, a1, egim, gen, kay):
    pts = []
    n = 14
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        # gövdenin ön yarısında (y>0) eğik yay
        th = 0.75 + 0.35 * math.sin(u * math.pi) * egim + kay
        y = math.cos(th) * 0.86 * r0
        r = math.sin(th) * r0
        pts.append(Vector((math.cos(a) * r, y, math.sin(a) * r)))
    yuz = serit(pts, lambda u: gen * math.sin(u * math.pi) ** 0.7 + 0.006, kal=0.01, ton=0.8,
                g_fn=lambda u, s: 1.0, a_fn=lambda u: 1.0, yukari=Vector((0, 1, 0)), m=2)
    yuz.kur(ad)
hilal("yansima0", 1.03, math.radians(95), math.radians(200), 1.0, 0.07, 0.0)
hilal("yansima1", 1.03, math.radians(-20), math.radians(40), -0.6, 0.045, 0.35)


# ---------------------------------------------------------------- 3) iz: arkaya akan 3 burgulu su dili (kökü gövdenin arka yarısında)
iz = Y()
for k in range(3):
    a0 = k / 3 * math.tau + 0.4
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        a = a0 + u * 1.4
        r = 0.55 * (1 - u) ** 0.6 + 0.08
        pts.append(Vector((math.cos(a) * r, -0.7 - 2.6 * u, math.sin(a) * r + 0.12 * math.sin(u * 5 + ev * 6) * u)))
    iz.ekle(serit(pts, lambda u: 0.34 * (1 - u) ** 0.8 + 0.01, kal=0.1, ton=0.5,
                  g_fn=lambda u, s: (0.75 if abs(s) > 0.7 else 0.0) * min(1, u * 2.5) + (0.7 if u > 0.75 else 0.0),
                  a_fn=lambda u: 1.0 - 0.85 * u, yukari=Vector((0, 1, 0)).cross(Vector((math.cos(a0), 0, math.sin(a0)))).normalized() if False else Vector((math.cos(a0), 0, math.sin(a0)))))
iz.kur("iz")


# ---------------------------------------------------------------- 4) ağız cebi: boyunlu kabaran su cebi (boyun -Y kökte, karın +Y)
def cep(u, v):
    a = v * math.tau
    # u=0 ön (+Y), u=1 boyun kökü
    y = 0.42 - 0.95 * u
    if u < 0.55:
        r = math.sin(min(1.0, u / 0.55) * math.pi * 0.5 + 0.0) ** 0.7 * 0.36
    else:
        k = (u - 0.55) / 0.45
        r = 0.36 * (1 - k) + 0.1 * k
    r *= 1.0 + 0.06 * math.sin(a * 3 + u * 6)
    p = Vector((math.cos(a) * r, y, math.sin(a) * r))
    g = 0.7 if u > 0.86 else 0.0
    return p, 1.0 - u, g, 0.5, 1.0
yuzey(cep, 10, 14).kur("agiz", kapali=True)


# ---------------------------------------------------------------- 5) temas tacı: +Z normal; kısa genişleyen duvar + geriye kıvrılan diller
tac = Y()
def duvar(u, v):
    a = v * math.tau
    h = 0.7 * (1.0 + 0.35 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5))))
    z = u * h
    r = 0.55 + 0.45 * u ** 1.4
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    g = 0.8 if u > 0.72 else 0.0
    return p, u, g, 0.5, 1.0 - 0.7 * u
tac.ekle(yuzey(duvar, 4, 22, kutup=False))
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(0.5, 0.95)
    p0 = Vector((math.cos(a) * 0.95, math.sin(a) * 0.95, 0.55))
    pts = [p0 + Vector((math.cos(a) * 0.55 * u ** 1.3, math.sin(a) * 0.55 * u ** 1.3, boy * u - 0.35 * u ** 2)) for u in [i / 5 for i in range(6)]]
    tac.ekle(serit(pts, lambda u: 0.12 * (1 - u) ** 0.8 + 0.012, kal=0.05, ton=0.5, g_fn=lambda u, s: 0.85 if u > 0.55 else 0.0,
                   a_fn=lambda u: 1.0 - 0.8 * u, yukari=Vector((-math.sin(a), math.cos(a), 0)), m=3))
tac.kur("tac")


# ---------------------------------------------------------------- 6) yer halkası dalga (yarıçap 1, alçak sırt, tepesi kesik köpüklü)
def halka(u, v):
    a = v * math.tau
    # u: kesit çevresi (iç alt → tepe → dış alt)
    s = u * math.pi
    rr = 1.0 + 0.04 * math.sin(a * 5) + 0.18 * (0.5 - math.cos(s) * 0.5)
    z = math.sin(s) * 0.22 * (1.0 + 0.3 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 2.0))))
    p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
    g = 0.8 if 0.35 < u < 0.62 else 0.0
    return p, u, g, 0.5, 1.0
yuzey(halka, 5, 30, kutup=False).kur("halka")


# ---------------------------------------------------------------- 7) birikinti: loblu düz leke (A merkezde 1, kenarda düşük: dıştan içe kurur)
def leke(u, v):
    a = v * math.tau
    rmax = 1.0 + 0.16 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.4))) + 0.06 * math.sin(a * 6)
    r = u * rmax
    p = Vector((math.cos(a) * r, math.sin(a) * r, 0.015 + 0.02 * (1 - u)))
    g = 0.65 if u > 0.93 else 0.0
    return p, u, g, 0.5, 1.0 - 0.8 * u
yuzey(leke, 4, 26, kutup=False).kur("birikinti")

disa_aktar("suiton_teppodama")
if "--onizle" in sys.argv:
    onizle_su("suiton_teppodama", "J", yerlesim={"yansima0": (0, 0, 0), "yansima1": (0, 0, 0), "iz": (0, 0, 0), "agiz": (-3.5, 0, 0),
              "tac": (3.5, 0, -0.5), "halka": (3.5, -3.5, -0.5), "birikinti": (-3.5, -3.5, -0.5)},
              acilar=[("yan", (9, 0.5, 0.6), (0, -0.5, 0), 9.0), ("capraz", (-7, 7, 5), (0, -0.8, 0), 10.0), ("on", (0.5, 9, 1.0), (0, 0, 0), 7.0)])
