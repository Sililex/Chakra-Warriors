# Katon: Dai Endan v2 (Katon rehberi kart 02, 2026-12-22): iki yağ kolunun tek, ağır ve alçak alev seline dönüşmesi.
# Parçalar: kese (omuz önünde kehribar yağ kesesi), yay (omuzdan yere dökülen ağır yağ yayı; sağ, solda aynalanır),
# sel (yerde yürüyen, 20 m'de 22° yarım açıyla genişleyen basık alev seli: ortası sarı, kenarları dışa devrilen diller),
# gol (yanan yağ gölü, yarıçap 1 -> oyunda 4.5 m), is (selin üstünde kalan koyu is öbekleri), damla (uçuşan yağ damlası), yanık izi.
# Köşe alfası: A = yürüme sırası (0 kaynak, 1 uç): oyunda alev bu sırayla açılır (doku sıkışmaz).
# Çıkış: godot/data/fx_katon_dai_endan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(21)


def cek(id_, acilar):
    """önizleme kameraları (yukarı ekseni doğru: Z yukarı)"""
    import datetime
    sc = bpy.context.scene
    cam = sc.camera
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        print("ONIZLEME", sc.render.filepath)
TAN = math.tan(math.radians(22.0))


def alfa(ob, fn):
    vc = ob.data.color_attributes["Col"].data
    for i, v in enumerate(ob.data.vertices):
        c = vc[i].color
        vc[i].color = (c[0], c[1], c[2], max(0.0, min(1.0, fn(v.co, c[0]))))


# ---------------------------------------------------------------- 1) kese: omuz önünde sarkan kehribar yağ kesesi (damla biçimli, altı ağır)
y = Yap()
n_, m_ = 9, 12
halka = []
for i in range(n_ + 1):
    u = i / n_                                   # 0 üst (omuza bağlı) 1 alt
    z = 0.12 - 0.42 * u
    r = 0.07 + 0.16 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8 * (0.6 + 0.4 * u)
    hk = []
    for j in range(m_):
        a = j / m_ * math.tau
        rr = r * (1.0 + 0.1 * math.sin(a * 3 + u * 4))
        hk.append(y.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr * 0.9 + 0.04 * u, z)), u, 0.2, 0.55 + 0.35 * (1 - u), (u, j / m_)))
    halka.append(hk)
for i in range(n_):
    for j in range(m_):
        y.F.append((halka[i][j], halka[i][(j + 1) % m_], halka[i + 1][(j + 1) % m_], halka[i + 1][j]))
alt = y.nokta(Vector((0, 0.03, -0.34)), 1.0, 0.2, 0.4, (1.0, 0.5))
ust = y.nokta(Vector((0, 0, 0.14)), 0.0, 0.2, 0.9, (0.0, 0.5))
for j in range(m_):
    y.F.append((halka[n_][j], halka[n_][(j + 1) % m_], alt))
    y.F.append((halka[0][(j + 1) % m_], halka[0][j], ust))
y.kur("kese")

# ---------------------------------------------------------------- 2) yay: sağ omuzdan (0,0,0) öne ve aşağı dökülen kalın yağ kolu; ucu (−0.35, 3.6, −1.45)
#     başta hafif yükselir (kusma), yerçekimiyle iner, ucunda yere yayılan yassı dil. Kalınlık kökte 0.17, düşüşte incelir, yerde yassılır.
pts = []
for i in range(17):
    u = i / 16
    pts.append(Vector((-0.35 * u ** 1.3 + 0.05 * math.sin(u * 7) * u, 3.6 * u, 0.55 * u - 2.0 * u * u)))
yay = tup(pts, lambda u: (0.17 * (1 - 0.45 * u) + 0.06 * u ** 6, 0.17 * (1 - 0.55 * u)), m=8, bas=0.85, ton=0.55, evre=0.1)
for k in range(4):   # koldan kopan ağır damlalar (kola yapışık, aşağı sarkar)
    u0 = 0.3 + k * 0.15
    p0 = pts[int(u0 * 16)]
    dl = [p0 + Vector((0.02 * math.sin(k + i), 0.04 * i, -0.09 * i)) for i in range(5)]
    yay.ekle(tup(dl, lambda u: (0.07 * (1 - u) + 0.01, 0.07 * (1 - u) + 0.01), m=6, bas=1.0, ton=0.35, kapa_bas=False))
ob = yay.kur("yay")
alfa(ob, lambda co, r: co.y / 3.6)

# ---------------------------------------------------------------- 3) sel: yerde yürüyen basık alev seli (y 0.6 -> 20, yarım açı 22°)
L0, L1 = 0.6, 20.0
NA, NC = 18, 10
s = Yap()
grid = []
for i in range(NA + 1):
    u = i / NA
    yy = L0 + (L1 - L0) * u
    w = 0.7 + (yy - L0) * TAN * 0.98
    sira = []
    for j in range(NC + 1):
        t = j / NC * 2 - 1
        x = t * w * (1.0 + 0.05 * math.sin(u * 13 + j))
        # kalınlık: ortası yüksek, kenarda yere iner; ön kenar basık ama küt (devrilen dalga), arkası kaynakta ince
        on = min(1.0, (1.0 - u) / 0.06) ** 0.45
        kaynak = min(1.0, u / 0.12) ** 0.6
        h = (0.35 + 0.75 * u ** 0.5) * (1 - t * t) ** 0.55 * on * kaynak
        # üst kıvrımlar: akışa dik sırtlar (yavaş dalga) + düzensiz loblar
        h *= 1.0 + 0.22 * math.sin(yy * 2.3 + t * 1.5) + 0.12 * noise.noise(Vector((x * 0.6, yy * 0.4, 2.0)))
        z = max(0.03, h) + 0.04
        sira.append(s.nokta(Vector((x, yy, z)), abs(t) ** 1.5, 0.4 + 0.3 * math.sin(yy), 0.66 - 0.2 * u ** 0.7, (u * 6.0, t * 0.5 + 0.5)))
    grid.append(sira)
for i in range(NA):
    for j in range(NC):
        s.F.append((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
# kenarlara devrilen diller: kenardan çıkar, yükselir, dışa ve aşağı kıvrılır
for k in range(18):
    taraf = 1 if k % 2 else -1
    u = 0.08 + 0.88 * (k // 2) / 8 + random.uniform(-0.03, 0.03)
    yy = L0 + (L1 - L0) * u
    w = 0.7 + (yy - L0) * TAN * 0.98
    p0 = Vector((taraf * w * 0.78, yy, 0.25))
    boy = random.uniform(1.4, 2.3) * (0.7 + 0.5 * u)
    pp = []
    for i in range(8):
        v = i / 7
        pp.append(p0 + Vector((taraf * (0.15 * v + 0.9 * v * v) * boy, -0.25 * v * boy, (1.1 * v - 1.05 * v * v) * boy * 1.2)))
    kal = random.uniform(0.3, 0.45) * (0.8 + 0.4 * u)
    s.ekle(tup(pp, lambda v, kal=kal: (kal * (1 - v) ** 0.8 + 0.01, kal * (1 - v) ** 0.8 + 0.01), m=5, bas=0.5, ton=0.62, dondur=0.6))
# ortadaki yavaş, geriye kıvrılan üst kıvrımlar (akışın tersine yatar)
for k in range(9):
    u = 0.15 + 0.8 * k / 8
    yy = L0 + (L1 - L0) * u
    w = 0.7 + (yy - L0) * TAN * 0.98
    p0 = Vector((random.uniform(-0.45, 0.45) * w, yy, 0.6 + 0.5 * u ** 0.5))
    boy = random.uniform(1.0, 1.8)
    pp = [p0 + Vector((0.1 * math.sin(v * 5 + k), -0.9 * v * v * boy, (0.9 * v - 0.3 * v * v) * boy)) for v in [i / 7 for i in range(8)]]
    kal = random.uniform(0.26, 0.4)
    s.ekle(tup(pp, lambda v, kal=kal: (kal * (1 - v) ** 0.7 + 0.01, kal * 0.8 * (1 - v) ** 0.7 + 0.01), m=6, bas=0.55, ton=0.8, dondur=1.2))
# ön kenar: basık, öne devrilen küt dudak (selin cephesi)
on_k = []
for j in range(15):
    t = j / 14 * 2 - 1
    w = 0.7 + (L1 - 0.4 - L0) * TAN * 0.98
    on_k.append(Vector((t * w * 0.92, L1 - 0.5 - 0.6 * (1 - t * t) * 0 + 0.25 * math.sin(j * 1.3), 0.32 + 0.1 * math.sin(j * 2.1))))
s.ekle(tup(on_k, lambda v: (0.5 * (1 - abs(v * 2 - 1)) ** 0.4 + 0.08, 0.36 * (1 - abs(v * 2 - 1)) ** 0.4 + 0.06), m=7, bas=1.0, ton=0.5, dondur=0.0))
ob = s.kur("sel")
alfa(ob, lambda co, r: (co.y - L0) / (L1 - L0))

# ---------------------------------------------------------------- 4) gol: yanan yağ gölü (yarıçap 1): loblu yassı leke + kenarında yanan alçak diller
g = Yap()
NR, NS = 6, 28
merkez = g.nokta(Vector((0, 0, 0.05)), 0.0, 0.5, 0.95, (0.0, 0.5))
halkalar = []
for i in range(1, NR + 1):
    rr = i / NR
    hk = []
    for j in range(NS):
        a = j / NS * math.tau
        sinir = 1.0 + 0.12 * math.sin(a * 5 + 1.0) + 0.06 * math.sin(a * 11)
        p = Vector((math.cos(a) * rr * sinir, math.sin(a) * rr * sinir, 0.05 + 0.03 * (1 - rr) + 0.02 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, rr * 4)))))
        hk.append(g.nokta(p, rr ** 2 * 0.6, 0.5 + 0.2 * math.sin(a * 3), 0.95 - 0.55 * rr ** 1.5, (rr * 3, j / NS)))
    halkalar.append(hk)
for j in range(NS):
    g.F.append((merkez, halkalar[0][j], halkalar[0][(j + 1) % NS]))
for i in range(NR - 1):
    for j in range(NS):
        g.F.append((halkalar[i][j], halkalar[i + 1][j], halkalar[i + 1][(j + 1) % NS], halkalar[i][(j + 1) % NS]))
ob = g.kur("gol")
alfa(ob, lambda co, r: min(1.0, math.hypot(co.x, co.y)))
g = Yap()
for k in range(16):   # yağ ceplerinden yükselen alçak alev dilleri: kenarda sık, içte seyrek
    a = k / 16 * math.tau + random.uniform(-0.15, 0.15)
    rr = 0.92 if k % 3 else random.uniform(0.35, 0.65)
    p0 = Vector((math.cos(a) * rr, math.sin(a) * rr, 0.04))
    boy = random.uniform(0.18, 0.34) if rr > 0.8 else random.uniform(0.28, 0.42)
    dis = Vector((math.cos(a), math.sin(a), 0))
    pp = [p0 + dis * (0.08 * v * v) + Vector((0, 0, boy * v)) + Vector((-math.sin(a), math.cos(a), 0)) * 0.03 * math.sin(v * 6 + k) for v in [i / 7 for i in range(8)]]
    kal = random.uniform(0.05, 0.08)
    g.ekle(tup(pp, lambda v, kal=kal: (kal * (1 - v) ** 0.8 + 0.004, kal * (1 - v) ** 0.8 + 0.004), m=5, bas=0.55, ton=0.7))
ob = g.kur("gol_alev")
alfa(ob, lambda co, r: min(0.95, math.hypot(co.x, co.y)))
alfa(ob, lambda co, r: min(1.0, math.hypot(co.x, co.y)))

# ---------------------------------------------------------------- 5) is: selin üstünde kalan koyu, kesik kenarlı is öbekleri (2 çeşit)
for v in range(2):
    kutle("is%d" % v, 0.45, -0.45, 0.5, 0.45, loblar=4 + v, kivrim=7, lob_guc=0.32, kiv_guc=0.12, gurultu=0.18, basik=0.75, evre=0.2 + v * 0.37, m=14, n=10).kur("is%d" % v)

# ---------------------------------------------------------------- 6) damla: koldan uçuşan yağ damlası (uzamış)
dl = [Vector((0, -0.05 * i, -0.02 * i * i)) for i in range(6)]
tup(dl, lambda u: (0.06 * (1 - u ** 1.5) + 0.01, 0.06 * (1 - u ** 1.5) + 0.01), m=6, bas=1.0, ton=0.6).kur("damla")

# ---------------------------------------------------------------- yanık izi: selin uzun, yelpaze biçimli yağlı is izi (dokuda +V = ileri)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S        # z: 0 kaynak, 1 uç
        w = 0.1 + 0.85 * z
        n2 = noise.noise(Vector((x * 4, z * 6, 3.3)))
        i = (yy_ * S + xx) * 4
        k = abs(x) / max(0.05, w)
        uc = z < 0.96 + 0.04 * n2
        if k < 1.0 + 0.15 * n2 and uc and z > 0.02:
            ton = 0.05 if k < 0.45 + 0.2 * n2 else (0.11 if k < 0.85 else 0.18)
            px[i:i + 4] = [ton * 1.3, ton * 0.9, ton * 0.55, 0.9 if k < 0.85 else 0.65]
        elif k < 1.25 and uc and n2 > 0.15:
            px[i:i + 4] = [0.2, 0.13, 0.08, 0.5]
# göl izi: yuvarlak, loblu, ortası parlak yağ lekesi kalan koyu iz
px2 = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.8 + 0.1 * math.sin(a * 5 + 1.0) + 0.05 * math.sin(a * 11) + 0.05 * noise.noise(Vector((x * 3, z * 3, 0.7)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            n2 = noise.noise(Vector((x * 7, z * 7, 2.2)))
            if k < 0.6 and n2 > 0.25:
                px2[i:i + 4] = [0.32, 0.2, 0.08, 0.75]      # kalan yağ parıltısı
            else:
                ton = 0.06 if k < 0.8 else 0.13
                px2[i:i + 4] = [ton * 1.3, ton * 0.9, ton * 0.55, 0.92 if k < 0.85 else 0.7]
disa_aktar("katon_dai_endan", {"yanik": (S, px), "gol_iz": (S, px2)})
if "--onizle" in sys.argv:
    bpy.data.objects["gol"].scale = (4.5, 4.5, 4.5)
    bpy.data.objects["gol_alev"].scale = (4.5, 4.5, 4.5)
    bpy.data.objects["gol_alev"].location = (0, 12, 0.02)
    onizle("katon_dai_endan", "Y", yerlesim={"kese": (-0.3, 0, 1.45), "yay": (0.3, 0, 1.45), "gol": (0, 12, 0.02), "is0": (0, 6, 2.6), "is1": (1.2, 10, 2.9), "damla": (0.8, 2, 1.0)},
           renkler={"sel": "F", "is0": "K", "is1": "K"},
           acilar=[("ust", (0, 10, 30), (0, 10.01, 0), 24.0)])
    cek("katon_dai_endan", [("omuz", (0.8, -4.5, 3.2), (0, 6, 0.3), 12.0), ("yan", (24, 9, 1.5), (0, 9, 1.0), 23.0), ("capraz", (14, -6, 8), (0, 8, 0), 22.0)])
