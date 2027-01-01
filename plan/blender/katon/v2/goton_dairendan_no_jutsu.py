# Goton Dairendan no Jutsu v2 (Katon rehberi kart 22, palet P = karma): BEŞ AYRI ELEMENT KOLUNUN buluştuğu örgü.
# Her kol kendi biçimiyle (renksiz bakınca da ayrılır): ateş SİVRİ (geriye yatan diken diller), su KÖPÜKLÜ (üst sırtta kesik beyaz
# köpük taçları), toprak KESİKLİ (aralıklı kaya / çamur parçaları zinciri), rüzgâr AÇIK (eksen çevresinde dolanan ince şeritler,
# arası boş = saydamlık yalnız biçimle), yıldırım KIRIKLI (keskin zikzak + iki dal). Kollar 10 m (+Y), Godot mesafeye ölçekler.
# Buluşma: kısa ortak beyaz-sıcak vurgu (vurgu). Dış çeperde beş artık ayrı yönlere çözülür (art_*). Klon belirme / kaybolma öbeği (pof).
# Büyük teknik ≤ 6.000 üçgen. Çıkış: godot/data/fx_goton_dairendan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from firca_kit import darbe
from k16_22_yardim import *

ID = "goton_dairendan_no_jutsu"
basla(22)
L = 10.0

# ---------------------------------------------------------------- 1) ATEŞ: sivri — gövde dili + geriye yatan diken diller
random.seed(221)
at = Yap()
gp = puruzsuz([(0, 0, 0), (0.15, L * 0.35, 0.1), (-0.1, L * 0.7, -0.05), (0, L, 0)], 14)
at.ekle(tup(gp, lambda u: (0.25 + 0.55 * math.sin(min(1.0, u * 1.15) * math.pi * 0.5) * (1 - u * 0.4), 0.25 + 0.5 * u), m=8, bas=1.0, ton=0.7, evre=0.1, kapa_bas=True))
for k in range(9):
    u0 = 0.15 + 0.08 * k
    a = k * 2.4
    p0 = Vector((math.cos(a) * 0.4, L * u0, math.sin(a) * 0.4))
    yon = Vector((math.cos(a) * 0.6, -0.8, math.sin(a) * 0.6)).normalized()
    pts = [p0, p0 + yon * 0.6, p0 + yon * 1.3 + Vector((0, -0.2, 0))]
    at.ekle(tup(pts, lambda u: (0.16 * (1 - u) + 0.004, 0.12 * (1 - u) + 0.004), m=4, ton=0.5))
at.kur("ates")

# ---------------------------------------------------------------- 2) SU: köpüklü — yuvarlak gövde + sırtta kesik beyaz köpük taçları
random.seed(222)
su = Yap()
for k in range(4):                                  # dolanan dört su şeridi: içi boş örgü, kenarı köpük
    a0 = k / 4 * math.tau
    yp = [Vector((math.cos(a0 + 4.2 * t) * (0.16 + 0.30 * math.sin(math.pi * t)), L * t, math.sin(a0 + 4.2 * t) * (0.16 + 0.30 * math.sin(math.pi * t)))) for t in [i / 17 for i in range(18)]]
    su.ekle(darbe(yp, lambda u: 0.30 * math.sin(math.pi * min(1, u * 0.9 + 0.07)) ** 0.7 + 0.01, lambda u, a0=a0: Vector((-math.sin(a0 + 4.2 * u), 0.2, math.cos(a0 + 4.2 * u))), kavis=0.45, ton=0.45 + 0.1 * (k % 2), evre=k * 0.2, r_us=1.6))
    for q in range(3):                              # sırttan kopan köpük tüyü
        c = yp[4 + q * 4]; d = Vector((c.x, 0, c.z)).normalized()
        su.ekle(darbe([c + d * (0.1 + 0.5 * t) + Vector((0, -0.9 * t, 0.25 * math.sin(3 * t))) for t in (0, .25, .5, .75, 1)], lambda u: 0.13 * (1 - u) + 0.004, lambda u, d=d: d.cross(Vector((0, 1, 0))), m=3, ton=0.95, evre=random.random()))
su.kur("su")

# ---------------------------------------------------------------- 3) TOPRAK: kesikli — aralıklı kaya / çamur parçaları zinciri (köşeli)
random.seed(223)
tp = Yap()
for k in range(11):                                 # öne yatık kırık levhalar: her biri düz yüzlü, sivri uçlu, boyları farklı
    u0 = 0.03 + k * 0.088; a = k * 2.35; s = random.uniform(0.7, 1.15)
    c = Vector((math.cos(a) * 0.16, L * u0, math.sin(a) * 0.16)); dy = Vector((math.cos(a) * 0.38, 1, math.sin(a) * 0.38)).normalized()
    e1 = dy.cross(Vector((0, 0, 1)) if abs(dy.z) < 0.9 else Vector((1, 0, 0))).normalized(); e2 = dy.cross(e1)
    y = Yap(); ev = random.random()
    kes_ = [(-0.35, 0.10), (0.15, 0.30), (0.75, 0.20)]
    h = [[y.nokta(c + dy * p * s + (e1 * math.cos(b) * 1.25 + e2 * math.sin(b) * 0.6) * r * s, 0.05, ev, 0.28 + 0.45 * max(0, math.sin(b)), (u0 + p * 0.1, q / 5)) for q, b in enumerate([j / 5 * math.tau + 0.3 * i for j in range(5)])] for i, (p, r) in enumerate(kes_)]
    uc = y.nokta(c + dy * 1.35 * s, 0.1, ev, 0.7, (u0 + 0.13, 0.5)); kb = y.nokta(c - dy * 0.5 * s, 0.0, ev, 0.2, (u0, 0.5))
    for i in range(2):
        for j in range(5): y.F.append((h[i][j], h[i][(j + 1) % 5], h[i + 1][(j + 1) % 5], h[i + 1][j]))
    for j in range(5): y.F.append((h[2][j], h[2][(j + 1) % 5], uc)); y.F.append((h[0][(j + 1) % 5], h[0][j], kb))
    tp.ekle(y)
tp.kur("toprak")["sert"] = 1

# ---------------------------------------------------------------- 4) RÜZGÂR: açık — eksen çevresinde dolanan 3 ince şerit (arası boş)
random.seed(224)
rz = Yap()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = []
    for i in range(26):
        u = i / 25
        a = a0 + u * math.tau * 2.2
        rr = 0.35 + 0.45 * math.sin(u * math.pi) + 0.1
        pts.append(Vector((math.cos(a) * rr, L * u, math.sin(a) * rr)))
    t_ = tup(pts, lambda u: (0.035 + 0.02 * math.sin(u * math.pi), 0.22 * math.sin(max(0.05, u) * math.pi) + 0.02), m=4, bas=1.0, ton=0.75, evre=k * 0.33)
    r_kanal(t_, lambda r, p: 0.35 + 0.5 * r)        # uçlar kesik, şerit yer yer kopuk
    rz.ekle(t_)
rz.kur("ruzgar")

# ---------------------------------------------------------------- 5) YILDIRIM: kırıklı — keskin zikzak + iki dal
random.seed(225)
sm = Yap()
pts = [Vector((0, 0, 0))]
for i in range(1, 11):
    pts.append(Vector((random.uniform(-0.55, 0.55), L * i / 10, random.uniform(-0.45, 0.45))))
pts[-1] = Vector((0, L, 0))
g = tup(pts, lambda u: (0.11, 0.11), m=5, bas=1.0, ton=0.9, evre=0.2, kapa_bas=True)   # nokta arası düz: köşeler keskin kalır
r_kanal(g, lambda r, p: 0.05)
sm.ekle(g)
for k in (3, 6):
    p0 = pts[k]
    br = [p0]
    for i in range(1, 5):
        br.append(br[-1] + Vector((random.choice((-1, 1)) * random.uniform(0.3, 0.6), random.uniform(0.3, 0.6), random.uniform(-0.3, 0.3))))
    sm.ekle(tup(br, lambda u: (0.06 * (1 - u) + 0.01, 0.06 * (1 - u) + 0.01), m=4, ton=0.85))
sm.kur("simsek")

# ---------------------------------------------------------------- 6) buluşma vurgusu: kısa ortak beyaz-sıcak çekirdek (1 m)
v_ = kutle("vurgu", 0.9, -0.9, 0.9, 1.1, loblar=5, lob_guc=0.2, kiv_guc=0.06, gurultu=0.1, basik=0.7, evre=0.4, m=14, n=9)
r_kanal(v_, lambda r, p: 0.1 + 0.3 * r)
v_.kur("vurgu")

# ---------------------------------------------------------------- 7) artıklar: beşi ayrı biçimde dışa çözülür (kök merkezde, +Y dışa)
random.seed(226)
a_ = Yap()                                         # ateş: dışa yatıp yukarı kıvrılan 4 sivri dil
for k in range(4):
    a = (k - 1.5) * 0.35
    pts = puruzsuz([(0, 0, 0), (math.sin(a) * 1.2, 1.2, 0.3), (math.sin(a) * 2.2, 2.2, 1.1), (math.sin(a) * 2.6, 2.6, 2.0)], 8)
    a_.ekle(tup(pts, lambda u: (0.3 * (1 - u) ** 0.8 + 0.01, 0.22 * (1 - u) ** 0.8 + 0.01), m=5, ton=0.6))
a_.kur("art_ates")
s_ = Yap()                                         # su: sıçrayan damla taçları (yassı damla + köpük ucu)
for k in range(7):
    a = (k - 3) * 0.28
    d = Vector((math.sin(a), math.cos(a), random.uniform(0.3, 0.9))).normalized()
    pts = [d * 0.2, d * 1.0 + Vector((0, 0, 0.2)), d * 1.9 + Vector((0, 0, -0.1))]
    s_.ekle(tup(pts, lambda u: (0.16 * math.sin(max(0.1, u) * math.pi) + 0.01, 0.16 * math.sin(max(0.1, u) * math.pi) + 0.01), m=5, ton=0.6 + 0.4 * (k % 2)))
s_.kur("art_su")
t_ = Yap()                                         # toprak: köşeli kaya kıymıkları (yerde dağılır)
for k in range(6):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    ob = bpy.context.active_object
    me = ob.data
    c = Vector((random.uniform(-1.2, 1.2), random.uniform(0.4, 2.4), random.uniform(0.0, 0.5)))
    s = random.uniform(0.18, 0.35)
    y = Yap()
    for vx in me.vertices:
        y.nokta(Vector((vx.co.x * s * 1.4, vx.co.y * s, vx.co.z * s * 0.7)) + c, 0.05, random.random(), 0.3 + 0.5 * max(0.0, vx.co.z), (0.5, 0.5))
    y.F = [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(ob)
    t_.ekle(y)
t_.kur("art_toprak")
r_ = Yap()                                         # rüzgâr: dışa açılan iki kopuk sarmal halka şeridi
for k in range(2):
    pts = [Vector((math.cos(a) * (0.8 + 0.6 * a / 5 + k * 0.5), math.sin(a) * (0.8 + 0.6 * a / 5 + k * 0.5) + 1.0, 0.3 + 0.15 * k)) for a in [i / 20 * 5.0 for i in range(21)]]
    t2 = tup(pts, lambda u: (0.03, 0.18 * math.sin(max(0.05, u) * math.pi) + 0.02), m=4, ton=0.75, evre=k * 0.4)
    r_kanal(t2, lambda r, p: 0.4 + 0.5 * r)
    r_.ekle(t2)
r_.kur("art_ruzgar")
m_ = Yap()                                         # yıldırım: dışa kırılan üç kısa zikzak parçası
for k in range(3):
    a = (k - 1) * 0.6
    p = Vector((0, 0, 0.2)); pts = [p]
    for i in range(5):
        p = p + Vector((math.sin(a) * 0.5 + random.uniform(-0.35, 0.35), math.cos(a) * 0.5, random.uniform(-0.2, 0.3)))
        pts.append(p)
    m_.ekle(tup(pts, lambda u: (0.07 * (1 - u) + 0.01, 0.07 * (1 - u) + 0.01), m=4, ton=0.9))
m_.kur("art_simsek")

# ---------------------------------------------------------------- 8) klon belirme / kaybolma öbeği (gri, kesik kenarlı, kısa)
p_ = Yap()
for k in range(6):
    a0 = k / 6 * math.tau
    yp = [Vector((math.cos(a0 + 1.7 * t) * (0.25 + 0.45 * t), math.sin(a0 + 1.7 * t) * (0.25 + 0.45 * t), 0.35 + 0.9 * t + 0.15 * (k % 2))) for t in [i / 8 for i in range(9)]]
    p_.ekle(darbe(yp, lambda u: 0.17 * math.sin(math.pi * min(1, u * 0.9 + 0.06)) ** 0.8 + 0.006, lambda u, a0=a0: Vector((math.cos(a0 + 1.7 * u) * 0.5, math.sin(a0 + 1.7 * u) * 0.5, 1)), kavis=0.45, ton=0.6, evre=random.random(), r0=0.15))
p_.kur("pof")

disa_aktar(ID, {"yanik": iz_dokusu(256, 22.0)})
if "--onizle" in sys.argv:
    SU = ["F4FBFF", "63C6F2", "1A5FA8"]; TOP = ["D9B98A", "8A6640", "4A331F"]; RUZ = ["FFFFFF", "CFEBE4", "86C4B8"]; SIM = ["FFFFFF", "BFE3FF", "4C8DFF"]
    onizle2(ID, "F", yerlesim={"ates": (-6, 0, 0), "su": (-3, 0, 0), "toprak": (0, 0, 0), "ruzgar": (3, 0, 0), "simsek": (6, 0, 0), "vurgu": (0, 13, 0),
                               "art_ates": (-8, 16, 0), "art_su": (-4, 16, 0), "art_toprak": (0, 16, 0), "art_ruzgar": (4, 16, 0), "art_simsek": (8, 16, 0), "pof": (10, 2, 0)},
            renkler={"su": SU, "art_su": SU, "toprak": TOP, "art_toprak": TOP, "ruzgar": RUZ, "art_ruzgar": RUZ, "simsek": SIM, "art_simsek": SIM, "pof": "K"},
            acilar=[("ust", (0, 9, 30), (0, 9, 0), 26.0), ("capraz", (-14, -10, 9), (0, 6, 0), 24.0)])
